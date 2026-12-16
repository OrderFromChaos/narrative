"""Run the narrative-gtnh toolchain over a GTNH mod, or the prose checks over pages.

Use this instead of calling the tools by hand. A missing tool, report, or JDK is exit 2, so a pass means every check
ran.

The project is the current directory, a Gradle build with GTNHGradle. The Java level of the project comes from
enableModernJavaSyntax in gradle.properties: Java 25 for jvmDowngrader or modern, Java 17 syntax with the Java 8 library
for jabel or true, and Java 8 for false or no value. First, javachecks.py --rewrap fills each paragraph of the javadoc
and the whole-line // comments again up to column 120, unless --no-fix is given. --since limits the re-wrap to
paragraphs with a changed line. Then, in one Gradle run, the code is formatted (spotlessApply, or spotlessCheck with
--no-fix), compiled with the raw-type and unchecked warnings of javac, and checked with Checkstyle and PMD and the
configs beside this script. javac comes from the JDK of the project's toolchain, and Checkstyle and PMD run on a JDK 25
at every level. Those tasks come from the init script narrative.init.gradle, so verify.py doesn't change a project file.
javachecks.py then reads the comments, runs the prose checks, and merges the three reports into one list of findings.

A Markdown, HTML or plain text file named on the command line gets the prose checks of javachecks.py, in the same list
of findings as the Java sources. A Gradle project is required only when Java sources are checked. When only pages are
named, verify.py doesn't check a Java source. In a Gradle project, verify.py then prints a warning. A path of `-` is a
page read from stdin, Markdown, or the suffix given with --stdin-suffix. The page is saved in the cache directory as
`stdin` with that suffix, and each finding is reported at the path of the saved page.

--prose-only skips the Gradle run, so spotless, javac, Checkstyle, and PMD don't run. After a re-wrap, javachecks.py
checks the comments and the pages, and verifycore.py writes the review lists. A run after an edit of comments only takes
seconds instead of a Gradle run. The checks of Gradle still have to pass in a run without --prose-only before the change
is done.

--project DIR is the project directory. Each named path is read from the current directory.

After the checks, verifycore.py writes the review lists over the Java sources and the pages to review-lists.txt in the
cache directory, .narrative_cache, or the directory given with --cache-dir:
- every sentence
- every subject that cannot act, paired with the subject's verb
- every sentence with a pronoun
- every sentence with a free modifier
- every declaration with a javadoc or a comment, and every method over 20 body lines (NAR116)
- every method and constructor with more than 3 parameters (NAR131)
- the refactor candidates: each comment on a field, each sentence at two or more places, and each method body with the
  shape of another body
- when a page was named, each section of each page with the section's words and lines

The NAR116 and NAR131 lists are from the PMD and the Checkstyle reports, so a run with --prose-only, with pages only, or
after a Gradle failure doesn't have them. The path of the file and the number of entries in each list are on the last
line of the output, so `tail -1` shows them. verify.py doesn't write the lists on exit 2. Each list stops after 1000
entries, and the last line of the list is the command for the next 1000. --since removes the limit. --since also limits
the checks and the lists to passages with a changed line.

--cleanup prints the words of each named page, and the words of the page in the snapshot of the cleanup. For the Java
sources, --cleanup prints the code lines, the comment words and the docstring words of each changed file and of the
change against the snapshot, marks each total that grew, and writes the numbers to cleanup.json in the cache directory.
The words of a javadoc are docstring words. The snapshot of the cleanup is the files at the start of the turn of the
first --cleanup run of the cleanup. When the run has --since REF, a second line has the whole change since
merge-base(HEAD, REF), such as the change of a PR. --cleanup-base REF measures against the commit REF in place of the
snapshot. When the session doesn't have a snapshot, --cleanup measures against HEAD and names the cause. --triage FILE
checks each line of the triage file of a cleanup, and a line with a fault is a finding of the check `triage`.

When the run has --words, the run prints the names of the package with each word of the names of --files, --since or
--name, and doesn't run another check. The package is the named paths, or each src/*/java of the project. The run exits
with the exit code of referents.py, and the docstring of referents.py has the options and the ledger.

--keep FILE:LINE:CODE adds the finding to the keep-list and doesn't run a check. A kept finding isn't printed in later
runs. The keep-list is described in the docstring of javachecks.py.

Usage:
    $ python3 verify.py                          # every src/*/java of the mod in the current directory
    $ python3 verify.py --since origin/dev       # only lines changed since merge-base(HEAD, origin/dev)
    $ python3 verify.py --no-fix                 # no re-wrap, and spotlessCheck in place of spotlessApply
    $ python3 verify.py src/main/java/com/example/gui
    $ python3 verify.py README.md docs/page.html
    $ python3 verify.py README.md --cleanup                 # and the words of README.md against the snapshot
    $ python3 verify.py --cleanup --since origin/dev        # and the code lines and the words against the snapshot
    $ python3 verify.py --prose-only --since origin/dev     # comments and pages only, with no Gradle run
    $ python3 verify.py --project ../MyMod --cache-dir /tmp/narrative     # a mod in another directory
    $ printf '%s\\n' "$DRAFT" | python3 verify.py - --cache-dir /tmp/narrative      # a page from stdin
    $ python3 verify.py --keep src/main/java/com/example/Scan.java:57:NAR142 --reason 'GT machine code'

Exit codes:
    0  every check passed. Warnings may be printed
    1  at least one finding, or the code does not compile or is not formatted
    2  the toolchain, gradle.properties, gradlew or a report is missing, enableModernJavaSyntax or
       forceToolchainVersion has a value without a level in Scope of SKILL.md, verify.py didn't check a file,
       javachecks.py stopped before its count line, or a review list could not be written
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import codeprose
import verifycore
from prose import PROSE_SUFFIXES
from verifycore import Result, ReviewList, VerifyRun


SKILL_DIR = Path(__file__).resolve().parent
GRADLEW = 'gradlew.bat' if sys.platform == 'win32' else 'gradlew'
REPORT_DIR = Path('build/narrative')
CHECK_TASKS = ('narrativeCheckstyle', 'narrativePmd')
# the NAR116 review list that javachecks.py writes: each declaration with a javadoc or a comment, and each method over
# 20 body lines
METHODS_NAME = 'methods.txt'
METHODS_HEADING = (
    '--- each javadoc and member comment, and each method over 20 body lines (NAR116). A method without a javadoc: can'
    ' a reader learn from the name and the comments of the body what the method does? A javadoc or a comment: what does'
    ' a reader learn from the javadoc or the comment, and not from the name and the code? ---'
)
# the NAR131 review list that javachecks.py writes, of each method and constructor with more than 3 parameters
PARAMETERS_NAME = 'parameters.txt'
PARAMETERS_HEADING = (
    '--- each method and constructor with more than 3 parameters (NAR131). Is this a group of values that belongs in a'
    " record or a builder, or are these the method's real inputs? ---"
)


def main() -> int:
    """Check the prerequisites, run Gradle with the init script, and run javachecks.py on Gradle's reports."""
    parser = argparse.ArgumentParser(description='Run the narrative-gtnh toolchain.')
    parser.add_argument(
        'paths',
        nargs='*',
        type=Path,
        help='Java source dirs or files (default: every src/*/java), or pages for the prose checks',
    )
    parser.add_argument('--no-fix', action='store_true', help='no re-wrap, and spotlessCheck in place of spotlessApply')
    parser.add_argument('--gradle', help='the Gradle command, in place of ./gradlew')
    parser.add_argument('--max-workers', type=int, default=2, help='the Gradle worker limit (default: 2)')
    parser.add_argument('--prose-only', action='store_true', help='check comments and pages only, with no Gradle run')
    parser.add_argument('--project', type=Path, help='the mod directory (default: the current directory)')
    parser.add_argument(
        '--keep',
        action='append',
        metavar='FILE:LINE:CODE',
        help='add a finding that the user chose to keep to the keep-list, check nothing, and exit',
    )
    parser.add_argument('--reason', help='with --keep, the reason, as a # line above the entry')
    verifycore.addArguments(parser)
    args = verifycore.parseArguments(parser, paths_required=False)
    print(f'narrative-gtnh skill: {verifycore.readInstalledVersion()}', flush=True)

    venv_python = (args.venv / verifycore.VENV_PYTHON).absolute()
    if missing := verifycore.findMissingModules(venv_python, verifycore.PARSER_MODULES):
        print(f'verify.py: {", ".join(missing)} missing from {args.venv}. Set the venv up with:', file=sys.stderr)
        print(setupCommands(args.venv), file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    if args.keep:
        keep_arguments = [f'--keep={keep}' for keep in args.keep]
        reason = [f'--reason={args.reason}'] if args.reason else []
        command = [str(venv_python), str(SKILL_DIR / 'javachecks.py'), *keep_arguments, *reason]
        return subprocess.run(command, check=False).returncode

    if args.project is not None:
        # the named paths are relative to the directory of the command, and the project is the directory of the run
        args.cache_dir = args.cache_dir.absolute()
        args.paths = [path if path == verifycore.STDIN_PATH else path.absolute() for path in args.paths]
        args.files = [path.absolute() for path in args.files] if args.files else None
        os.chdir(args.project)
    if args.words:
        # when the run names only --files, referents.py takes the files of --files as the package
        package = listSourceRoots(args.paths) if args.paths or not args.files else []
        return verifycore.runWords(args, package)
    page_command = ['verify.py', '--prose-only', '--no-fix']
    try:
        run = verifycore.prepareRun(args, venv_python, discoverSources, page_command=page_command)
    except verifycore.RunSetupError as exc:
        print(f'verify.py: {exc}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    if not run.sources:
        if Path('gradle.properties').is_file():
            print('verify.py: only pages are named, so no Java source is checked. Name src/main/java too', flush=True)
        checked = runJavachecks(run, [str(page) for page in run.pages])
        return checked if isinstance(checked, int) else verifycore.finishRun(run, [checked])
    roots = listSourceRoots(list(run.paths))
    if args.prose_only:
        return checkProse(run, roots, fix=not args.no_fix)
    return checkProject(run, roots, gradle=args.gradle, max_workers=args.max_workers, fix=not args.no_fix)


def discoverSources(paths: list[Path]) -> list[Path]:
    return codeprose.discoverJava(listSourceRoots(paths))


def listSourceRoots(paths: list[Path]) -> list[Path]:
    """List the Java sources and the source directories of the named paths: each path that isn't a page, or each
    `src/*/java` of the project. When only pages are named, the list is empty.
    """
    named = [path for path in paths if path != verifycore.STDIN_PATH and path.suffix.lower() not in PROSE_SUFFIXES]
    if named or paths:
        return named
    project_dir = Path.cwd()
    return sorted((project_dir / 'src').glob('*/java')) or [project_dir / 'src' / 'main' / 'java']


def checkProse(run: VerifyRun, roots: list[Path], *, fix: bool) -> int:
    """Re-wrap the comments unless `fix` is False, run javachecks.py without the reports of Gradle, and finish the run.

    Returns:
        The exit code of the run.
    """
    results: list[Result] = []
    if fix:
        results.append(rewrapComments(run, roots))
    note = 'not run: --prose-only. Run verify.py without --prose-only before the change is done'
    results.append(Result('gradle', True, note, ''))
    checked = runJavachecks(run, [str(path) for path in [*roots, *run.pages]])
    if isinstance(checked, int):
        return checked
    return verifycore.finishRun(run, [*results, checked])


def checkProject(run: VerifyRun, roots: list[Path], *, gradle: str | None, max_workers: int, fix: bool) -> int:
    """Re-wrap the comments, run Gradle with the init script, run javachecks.py on Gradle's reports, and finish the run.

    After a Gradle failure, the run writes the review lists without the NAR116 and NAR131 lists, and javachecks.py
    doesn't run.

    Returns:
        The exit code of the run.
    """
    project_dir = Path.cwd()
    try:
        settings = readGradleProperties(project_dir / 'gradle.properties')
        gradle_command = gradle.split() if gradle else findGradlew(project_dir)
    except PrerequisiteError as exc:
        print(f'verify.py: {exc}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    print(f'level          {settings.level.summary}', flush=True)
    report_dir = project_dir / REPORT_DIR
    changed_files = None if run.changed is None else sorted(path for path in run.changed if path.suffix == '.java')
    results: list[Result] = []
    # before Gradle, because splitting a // comment moves every later line of the file, and Gradle must read the final
    # lines
    if fix:
        results.append(rewrapComments(run, roots))

    ruleset_path = writeRuleset(roots, report_dir, settings.level)
    gradle_run = runGradle(
        gradle_command,
        settings,
        report_dir,
        ruleset_path,
        changed_files,
        fix=fix,
        max_workers=max_workers,
    )
    if gradle_run.missing_jdk:
        print(f'verify.py: Gradle found no JDK for the build: {gradle_run.missing_jdk}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    if gradle_run.failed_tasks:
        failed = Result('gradle', False, f'failed: {", ".join(gradle_run.failed_tasks)}', gradle_run.output_tail)
        return verifycore.finishRun(run, [*results, failed])

    if gradle_run.missing_tasks:
        print(f'verify.py: Gradle did not run {", ".join(gradle_run.missing_tasks)}', file=sys.stderr)
        print(gradle_run.output_tail, file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    reports = [report_dir / 'pmd.xml', report_dir / 'checkstyle.xml', report_dir / 'javac.log']
    if missing_reports := [str(report) for report in reports if not report.is_file()]:
        print(f'verify.py: Gradle wrote no {", ".join(missing_reports)}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    results.append(Result('gradle', True, 'spotless, compileJava, narrativeCheckstyle and narrativePmd ran', ''))
    methods_path = run.cache_dir / METHODS_NAME
    parameters_path = run.cache_dir / PARAMETERS_NAME
    report_arguments = [
        *('--pmd', str(reports[0]), '--checkstyle', str(reports[1]), '--javac', str(reports[2])),
        *('--method-list', str(methods_path), '--parameter-list', str(parameters_path)),
    ]
    checked = runJavachecks(run, [*(str(path) for path in [*roots, *run.pages]), *report_arguments])
    if isinstance(checked, int):
        return checked
    extra_lists = [
        ReviewList('declarations', METHODS_HEADING, readListFile(methods_path)),
        ReviewList('methods with more than 3 parameters', PARAMETERS_HEADING, readListFile(parameters_path)),
    ]
    return verifycore.finishRun(run, [*results, checked], extra_lists=extra_lists)


def runJavachecks(run: VerifyRun, arguments: list[str]) -> Result | int:
    """Run the prose checks and the merge of the reports of javachecks.py.

    Returns:
        The result of javachecks.py, with the count line as the summary. The exit code of javachecks.py when the code is
        2, or 2 when javachecks.py didn't print a count line, as after a Python exception.
    """
    since = ['--since', run.since] if run.since else []
    cache = ['--cache', str(run.cache_dir / 'prose-cache.json')]
    command = [str(run.python), str(SKILL_DIR / 'javachecks.py'), *arguments, *since, *cache]
    checked = subprocess.run(command, stdout=subprocess.PIPE, text=True, check=False)
    if checked.returncode not in {verifycore.EXIT_SUCCESS, verifycore.EXIT_FINDINGS}:
        print(checked.stdout, end='')
        return checked.returncode

    # javachecks.py prints the count line last in every run that checked. A Python exception is also exit 1, but with no
    # count line
    # matches:
    # `4 findings, 0 warnings, 1 kept over 226 files`
    COUNT_LINE = re.compile(r'^\d+ findings, \d+ warnings, \d+ kept over \d+ files$', re.MULTILINE)
    count_line = COUNT_LINE.search(checked.stdout)
    if count_line is None:
        print(checked.stdout, end='')
        print('verify.py: javachecks.py stopped before the count line of its findings', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    findings = checked.stdout[: count_line.start()].rstrip()
    if checked.returncode == verifycore.EXIT_SUCCESS:
        # a warning of a passing run is in the note, because the detail of a check is printed only on a failure
        return Result('javachecks.py', True, count_line[0], '', note=findings)
    return Result('javachecks.py', False, count_line[0], findings)


def rewrapComments(run: VerifyRun, roots: list[Path]) -> Result:
    """Fill the javadoc and // comments again up to column 120 in place, with javachecks.py --rewrap."""
    since = ['--since', run.since] if run.since else []
    command = [str(run.python), str(SKILL_DIR / 'javachecks.py'), '--rewrap', *map(str, roots), *since]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != verifycore.EXIT_SUCCESS:
        return Result('rewrap', False, 'not run', result.stderr.strip())
    return Result('rewrap', True, f'{len(result.stdout.splitlines())} files re-wrapped', '')


def readListFile(list_path: Path) -> tuple[str, ...]:
    return tuple(list_path.read_text(encoding='utf-8').splitlines()) if list_path.is_file() else ()


def setupCommands(venv: Path) -> str:
    # requirements-names.txt has the modules of --words
    locks = ' '.join(f'-r {SKILL_DIR / name}' for name in ('requirements-lock.txt', 'requirements-names.txt'))
    install = f'uv pip install --python {venv / verifycore.VENV_PYTHON} {locks}'
    return f'    uv venv --python {verifycore.PYTHON_FLOOR} {venv}\n    {install}'


def readGradleProperties(properties_path: Path) -> GradleSettings:
    """Read the GTNHGradle settings for the Java level and the formatter.

    GTNHGradle reads `true` and `false` with any case, and the other values of enableModernJavaSyntax exactly.

    Raises:
        PrerequisiteError: the file does not exist, enableModernJavaSyntax has an unknown value, or
            forceToolchainVersion is a JDK other than the toolchain of the level.
    """
    if not properties_path.is_file():
        raise PrerequisiteError(f'no {properties_path}. Run verify.py from the root of a GTNHGradle project')

    values: dict[str, str] = {}
    for raw_line in properties_path.read_text(encoding='utf-8').splitlines():
        if (line := raw_line.strip()) and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            values[key.strip()] = value.strip()

    syntax = values.get('enableModernJavaSyntax', '')
    # GTNHGradle ModernJavaSyntaxMode.fromString: an empty value is false, and true and false match with any case
    named = syntax.lower() if syntax.lower() in {'true', 'false'} else syntax
    level = next((level for level in JavaLevel if named in level.syntax_values), None)
    if level is None:
        raise PrerequisiteError(
            f'enableModernJavaSyntax = {syntax} in {properties_path} (expected jvmDowngrader, modern, jabel, true, '
            'false or no value)',
        )

    forced = values.get('forceToolchainVersion', '-1')
    if forced not in {'-1', str(level.toolchain)}:
        raise PrerequisiteError(
            f'forceToolchainVersion = {forced} in {properties_path} (expected -1 or {level.toolchain}, the toolchain '
            f'of enableModernJavaSyntax = {syntax}). The rules are tested on that toolchain only',
        )
    return GradleSettings(spotless=values.get('disableSpotless', 'false') != 'true', level=level)


def findGradlew(project_dir: Path) -> list[str]:
    """Return the command that runs the Gradle wrapper of the project.

    A wrapper without an executable bit runs through sh on Linux and macOS. A repository that stores gradlew with mode
    644 has such a wrapper in each checkout.

    Raises:
        PrerequisiteError: the project doesn't have a Gradle wrapper.
    """
    wrapper = project_dir / GRADLEW
    if not wrapper.is_file():
        raise PrerequisiteError(f'no {wrapper}. Pass --gradle to name another Gradle command')
    if sys.platform != 'win32' and not os.access(wrapper, os.X_OK):
        return ['sh', str(wrapper.absolute())]
    return [str(wrapper.absolute())]


def writeRuleset(source_paths: list[Path], report_dir: Path, level: JavaLevel) -> Path:
    """Write the PMD ruleset for NAR107: one typeIs test per sealed type of the project, and the message of the level.

    A typeIs() test is by qualified name. The name of a nested sealed type is taken as the name of the file, a dot, and
    the simple name of the type, so a sealed type nested two levels deep is not tested.
    """
    # matches:
    # `public sealed interface Settlement permits Solved, Stalled {`
    # `    sealed interface Line permits Line.Text, Line.Rule {`
    # rejects:
    # `non-sealed class Stalled implements Settlement {`
    SEALED = re.compile(
        r'^(?P<indent>\s*)(?:\w+\s+)*(?<!non-)sealed\s+(?:\w+\s+)*(?:interface|class)\s+(?P<name>\w+)',
        re.MULTILINE,
    )
    PACKAGE = re.compile(r'^package\s+([\w.]+);', re.MULTILINE)
    names: list[str] = []
    java_paths = (sorted(path.rglob('*.java')) if path.is_dir() else [path] for path in source_paths)
    for java_path in (found for group in java_paths for found in group):
        source = java_path.read_text(encoding='utf-8', errors='replace')
        package = PACKAGE.search(source)
        prefix = f'{package[1]}.' if package else ''
        for declaration in SEALED.finditer(source):
            nested = bool(declaration['indent'])
            names.append(
                f'{prefix}{java_path.stem}.{declaration["name"]}' if nested else f'{prefix}{declaration["name"]}',
            )

    tests = ''.join(f" or pmd-java:typeIs('{name}')" for name in names)
    ruleset = (
        (SKILL_DIR / 'pmd-ruleset.xml')
        .read_text(encoding='utf-8')
        .replace('(: SEALED_TYPES :)', tests)
        .replace('NAR107_MESSAGE', level.nar107_message)
    )
    report_dir.mkdir(parents=True, exist_ok=True)
    ruleset_path = report_dir / 'pmd-ruleset.xml'
    ruleset_path.write_text(ruleset, encoding='utf-8')
    return ruleset_path


def runGradle(
    gradle_command: list[str],
    settings: GradleSettings,
    report_dir: Path,
    ruleset_path: Path,
    changed_files: list[Path] | None,
    *,
    fix: bool,
    max_workers: int,
) -> GradleRun:
    """Run spotless, compileJava, and narrativeCheck in one Gradle invocation, and keep the invocation's output.

    The reports and caches of earlier runs stay, so a task whose inputs did not change is up to date. Incremental
    compilation is off in the init script, so compileJava compiles every file or is up to date. Its output is written to
    javac.log only in a run where compileJava compiled. `changed_files` limits Checkstyle and PMD to the files of
    changed-files.txt.
    """
    report_dir.mkdir(parents=True, exist_ok=True)
    files_property: list[str] = []
    if changed_files is not None:
        files_path = report_dir / 'changed-files.txt'
        files_path.write_text(''.join(f'{path}\n' for path in changed_files), encoding='utf-8')
        files_property = [f'-Pnarrative.files={files_path}']

    spotless = (['spotlessApply'] if fix else ['spotlessCheck']) if settings.spotless else []
    base_command = [
        *gradle_command,
        '--init-script',
        str(SKILL_DIR / 'narrative.init.gradle'),
        '--console=plain',
        '--continue',
        '--no-configuration-cache',
        f'--max-workers={max_workers}',
        f'-Pnarrative.skillDir={SKILL_DIR}',
        f'-Pnarrative.reportDir={report_dir}',
        f'-Pnarrative.pmdRuleset={ruleset_path}',
        *files_property,
    ]
    result = subprocess.run(
        [*base_command, *spotless, 'compileJava', 'narrativeCheck'],
        capture_output=True,
        text=True,
        check=False,
    )
    output = result.stdout + result.stderr
    (report_dir / 'gradle.log').write_text(output, encoding='utf-8')
    # matches:
    # `> Task :compileJava`
    # rejects:
    # `> Task :compileJava UP-TO-DATE`
    if re.search(r'^> Task \S*:compileJava$', output, re.MULTILINE):
        (report_dir / 'javac.log').write_text(output, encoding='utf-8')
    elif not (report_dir / 'javac.log').is_file():
        # up to date, with no log of the run that compiled. Compile once more for the warnings
        rerun = subprocess.run([*base_command, 'compileJava', '--rerun'], capture_output=True, text=True, check=False)
        (report_dir / 'javac.log').write_text(rerun.stdout + rerun.stderr, encoding='utf-8')

    failed = sorted(
        set(re.findall(r"Execution failed for task '([^']+)'", output))
        | set(re.findall(r'^> Task (\S+) FAILED$', output, re.MULTILINE)),
    )
    ran = {task for task in CHECK_TASKS if re.search(rf'^> Task \S*:{task}(?: UP-TO-DATE)?$', output, re.MULTILINE)}
    # matches:
    # `> Cannot find a Java installation on your machine (Linux amd64) matching: {languageVersion=8, ...}`
    missing_jdk = re.search(r'Cannot find a Java installation on your machine.*', output)
    tail = '\n'.join(output.splitlines()[-40:])
    return GradleRun(
        result.returncode,
        failed,
        sorted(set(CHECK_TASKS) - ran),
        tail,
        missing_jdk[0] if missing_jdk else '',
    )


### vocabulary #########################################################################################


class PrerequisiteError(RuntimeError):
    pass


class JavaLevel(Enum):
    """A Java level of GTNHGradle: the values of enableModernJavaSyntax, the toolchain, and the level's NAR107 message.

    The values and toolchains are those of ToolchainModule.computeToolchainVersion in GTNHGradle 2.0.34. A jabel build
    compiles with --release 8, so the library is that of Java 8.
    """

    JAVA_25 = (
        frozenset({'jvmDowngrader', 'modern'}),
        25,
        'Java 25',
        'default arm in a switch over an enum or sealed type. List every constant, so a missing one is a compile error',
    )
    JABEL = (
        frozenset({'jabel', 'true'}),
        17,
        'jabel: Java 17 syntax, Java 8 library',
        'default arm in a switch over an enum. List every constant, so a missing one is a compile error',
    )
    JAVA_8 = (
        frozenset({'false', ''}),
        8,
        'Java 8',
        'default arm in a switch over an enum. List every constant, and throw after the switch',
    )

    def __init__(
        self,
        syntax_values: frozenset[str],
        toolchain: int,
        summary: str,
        nar107_message: str,
    ) -> None:
        self.syntax_values = syntax_values
        self.toolchain = toolchain
        self.summary = summary
        self.nar107_message = nar107_message


@dataclass(frozen=True)
class GradleSettings:
    spotless: bool
    level: JavaLevel


@dataclass(frozen=True)
class GradleRun:
    exit_code: int
    failed_tasks: list[str]
    missing_tasks: list[str]
    output_tail: str
    missing_jdk: str


if __name__ == '__main__':
    sys.exit(verifycore.runRecordingOutput(main))
