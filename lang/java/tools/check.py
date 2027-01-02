"""Check the Java sources of a GTNH mod with one Gradle run and javachecks.py.

The project is the current directory, a Gradle build with GTNHGradle. The Java level of the project comes from
enableModernJavaSyntax in gradle.properties: Java 25 for jvmDowngrader or modern, Java 17 syntax with the Java 8 library
for jabel or true, and Java 8 for false or no value. First, javachecks.py --rewrap fills each paragraph of the javadoc
and the whole-line // comments again up to column 120, unless --no-fix is given. --since limits the re-wrap to
paragraphs with a changed line. Then, in one Gradle run, the code is formatted (spotlessApply, or spotlessCheck with
--no-fix), compiled with the raw-type and unchecked warnings of javac, and checked with Checkstyle and PMD and the
configs beside this script. javac comes from the JDK of the project's toolchain, and Checkstyle and PMD run on a JDK 25
at every level. Those tasks come from the init script narrative.init.gradle, so the run doesn't change a project file.
javachecks.py then reads the comments, runs the prose checks, and merges the three reports into one list of findings.

When the command doesn't have a path, the sources are each src/*/java of the project. --prose-only skips the Gradle run,
so spotless, javac, Checkstyle, and PMD don't run, and a Gradle project isn't required. A run after an edit of comments
only takes seconds instead of a Gradle run. The checks of Gradle still have to pass in a run without --prose-only before
the change is done.

The module returns two review lists of Java from the PMD and the Checkstyle reports: every declaration with a javadoc or
a comment and every method over 20 body lines (NAR116), and every method and constructor with more than 3 parameters
(NAR131). A run with --prose-only or after a Gradle failure doesn't have the two lists.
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
import options
import verifycore
from verifycore import Checked, Result, ReviewList, ToolchainError, VerifyRun


TOOLS_DIR = Path(__file__).resolve().parent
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


def listRoots(paths: list[Path], args: argparse.Namespace) -> list[Path]:
    """Return each named Java file and each directory, or each `src/*/java` of the project without a path.

    Without a gradle.properties, the full check can't run, so a directory with Java files is left out with a line of
    output. A named Java file stays, and the check of the file then fails.
    """
    named = [path for path in paths if path.is_dir() or path.suffix == '.java']
    roots = named if paths else sorted(Path('src').glob('*/java')) or [Path()]
    if args.prose_only or args.words or Path('gradle.properties').is_file():
        return roots
    directories = [root for root in roots if root.is_dir()]
    if codeprose.discoverJava(directories):
        print(f'java: no gradle.properties in {Path.cwd()}, so the Java files below a directory are not checked.')
        print('  --prose-only checks their comments')
    return [root for root in roots if root not in directories]


def discoverSources(roots: list[Path]) -> list[Path]:
    return codeprose.discoverJava(roots)


def checkFiles(run: VerifyRun, args: argparse.Namespace) -> Checked:
    """Re-wrap the comments unless --no-fix is given, run Gradle unless --prose-only is given, and run javachecks.py.

    After a Gradle failure, javachecks.py doesn't run.

    Raises:
        ToolchainError: the project, a JDK or a report is missing, or javachecks.py stopped before the count line.
    """
    if args.prose_only:
        rewrapped = [] if args.no_fix else [rewrapComments(run)]
        note = 'not run: --prose-only. Run verify.py without --prose-only before the change is done'
        return Checked([*rewrapped, Result('gradle', True, note, ''), runJavachecks(run, [])])

    project_dir = Path.cwd()
    settings = readGradleProperties(project_dir / 'gradle.properties')
    gradle_command = args.gradle.split() if args.gradle else findGradlew(project_dir)
    print(f'level          {settings.level.summary}', flush=True)
    report_dir = project_dir / REPORT_DIR
    changed_files = None if run.changed is None else sorted(path for path in run.changed if path.suffix == '.java')
    # before Gradle, because splitting a // comment moves every later line of the file, and Gradle must read the final
    # lines
    results = [] if args.no_fix else [rewrapComments(run)]
    ruleset_path = writeRuleset(list(run.roots), report_dir, settings.level)
    gradle_run = runGradle(
        gradle_command,
        settings,
        report_dir,
        ruleset_path,
        changed_files,
        fix=not args.no_fix,
        max_workers=args.max_workers,
    )
    if gradle_run.missing_jdk:
        raise ToolchainError(f'Gradle found no JDK for the build: {gradle_run.missing_jdk}')
    if gradle_run.failed_tasks:
        failed = Result('gradle', False, f'failed: {", ".join(gradle_run.failed_tasks)}', gradle_run.output_tail)
        return Checked([*results, failed])
    if gradle_run.missing_tasks:
        raise ToolchainError(f'Gradle did not run {", ".join(gradle_run.missing_tasks)}\n{gradle_run.output_tail}')
    reports = [report_dir / 'pmd.xml', report_dir / 'checkstyle.xml', report_dir / 'javac.log']
    if missing_reports := [str(report) for report in reports if not report.is_file()]:
        raise ToolchainError(f'Gradle wrote no {", ".join(missing_reports)}')

    results.append(Result('gradle', True, 'spotless, compileJava, narrativeCheckstyle and narrativePmd ran', ''))
    methods_path = run.cache_dir / METHODS_NAME
    parameters_path = run.cache_dir / PARAMETERS_NAME
    report_arguments = [
        *('--pmd', str(reports[0]), '--checkstyle', str(reports[1]), '--javac', str(reports[2])),
        *('--method-list', str(methods_path), '--parameter-list', str(parameters_path)),
    ]
    results.append(runJavachecks(run, report_arguments))
    extra_lists = [
        ReviewList('declarations', METHODS_HEADING, readListFile(methods_path)),
        ReviewList('methods with more than 3 parameters', PARAMETERS_HEADING, readListFile(parameters_path)),
    ]
    return Checked(results, extra_lists)


def runJavachecks(run: VerifyRun, report_arguments: list[str]) -> Result:
    """Run the prose checks and the merge of the reports of javachecks.py.

    Returns:
        The result of javachecks.py, with the count line as the summary.

    Raises:
        ToolchainError: javachecks.py exits 2, or stops before the count line, as after a Python exception.
    """
    since = ['--since', run.since] if run.since else []
    cache = ['--cache', str(run.cache_dir / 'prose-cache.json')]
    command = [
        *(str(run.python), str(TOOLS_DIR / 'javachecks.py'), *map(str, run.roots)),
        *(*report_arguments, *since, *cache),
    ]
    checked = subprocess.run(
        command,
        env=verifycore.scriptEnvironment(),
        stdout=subprocess.PIPE,
        text=True,
        check=False,
    )
    # matches:
    # `4 findings, 0 warnings, 1 kept over 226 files`
    COUNT_LINE = re.compile(r'^\d+ findings, \d+ warnings, \d+ kept over \d+ files$', re.MULTILINE)
    count_line = COUNT_LINE.search(checked.stdout)
    if count_line is None:
        raise ToolchainError(f'javachecks.py stopped before the count line of its findings\n{checked.stdout}')

    findings = checked.stdout[: count_line.start()].rstrip()
    if checked.returncode == options.EXIT_SUCCESS:
        # a warning of a passing run is in the note, because the detail of a check is printed only on a failure
        return Result('javachecks.py', True, count_line[0], '', note=findings)
    return Result('javachecks.py', False, count_line[0], findings)


def rewrapComments(run: VerifyRun) -> Result:
    """Fill the javadoc and // comments again up to column 120 in place, with javachecks.py --rewrap."""
    since = ['--since', run.since] if run.since else []
    output = verifycore.runScript(run.python, TOOLS_DIR / 'javachecks.py', '--rewrap', *map(str, run.roots), *since)
    if output.code != options.EXIT_SUCCESS:
        return Result('rewrap', False, 'not run', output.text.strip())
    return Result('rewrap', True, f'{len(output.text.splitlines())} files re-wrapped', '')


def readListFile(list_path: Path) -> tuple[str, ...]:
    return tuple(list_path.read_text(encoding='utf-8').splitlines()) if list_path.is_file() else ()


def readGradleProperties(properties_path: Path) -> GradleSettings:
    """Read the GTNHGradle settings for the Java level and the formatter.

    GTNHGradle reads `true` and `false` with any case, and the other values of enableModernJavaSyntax exactly.

    Raises:
        ToolchainError: the file does not exist, enableModernJavaSyntax has an unknown value, or forceToolchainVersion
            is a JDK other than the toolchain of the level.
    """
    if not properties_path.is_file():
        raise ToolchainError(f'no {properties_path}. Run verify.py from the root of a GTNHGradle project')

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
        raise ToolchainError(
            f'enableModernJavaSyntax = {syntax} in {properties_path} (expected jvmDowngrader, modern, jabel, true, '
            'false or no value)',
        )

    forced = values.get('forceToolchainVersion', '-1')
    if forced not in {'-1', str(level.toolchain)}:
        raise ToolchainError(
            f'forceToolchainVersion = {forced} in {properties_path} (expected -1 or {level.toolchain}, the toolchain '
            f'of enableModernJavaSyntax = {syntax}). The rules are tested on that toolchain only',
        )
    return GradleSettings(spotless=values.get('disableSpotless', 'false') != 'true', level=level)


def findGradlew(project_dir: Path) -> list[str]:
    """Return the command that runs the Gradle wrapper of the project.

    A wrapper without an executable bit runs through sh on Linux and macOS. A repository that stores gradlew with mode
    644 has such a wrapper in each checkout.

    Raises:
        ToolchainError: the project doesn't have a Gradle wrapper.
    """
    wrapper = project_dir / GRADLEW
    if not wrapper.is_file():
        raise ToolchainError(f'no {wrapper}. Pass --gradle to name another Gradle command')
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
        (TOOLS_DIR / 'pmd-ruleset.xml')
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
        str(TOOLS_DIR / 'narrative.init.gradle'),
        '--console=plain',
        '--continue',
        '--no-configuration-cache',
        f'--max-workers={max_workers}',
        f'-Pnarrative.skillDir={TOOLS_DIR}',
        f'-Pnarrative.reportDir={report_dir}',
        f'-Pnarrative.pmdRuleset={ruleset_path}',
        *files_property,
    ]
    result = verifycore.runTool([*base_command, *spotless, 'compileJava', 'narrativeCheck'])
    output = result.text
    (report_dir / 'gradle.log').write_text(output, encoding='utf-8')
    # matches:
    # `> Task :compileJava`
    # rejects:
    # `> Task :compileJava UP-TO-DATE`
    if re.search(r'^> Task \S*:compileJava$', output, re.MULTILINE):
        (report_dir / 'javac.log').write_text(output, encoding='utf-8')
    elif not (report_dir / 'javac.log').is_file():
        # up to date, with no log of the run that compiled. Compile once more for the warnings
        rerun = verifycore.runTool([*base_command, 'compileJava', '--rerun'])
        (report_dir / 'javac.log').write_text(rerun.text, encoding='utf-8')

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
        result.code,
        failed,
        sorted(set(CHECK_TASKS) - ran),
        tail,
        missing_jdk[0] if missing_jdk else '',
    )


### vocabulary #########################################################################################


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
