"""Check changed files of any language, and pages, with the tools of each language.

Name the changed files, or a directory. A run without a path and without --since checks the lines changed since HEAD.
When such a run has --cleanup or --triage, the run covers the whole project. Run verify.py from the root of the project,
or pass --project DIR. Each named path is read from the current directory. The checks of a file depend on the suffix:
- `.java`: spotless, javac, Checkstyle and PMD in one Gradle run, then the checks of comments in javachecks.py. A
  directory of Java files needs a GTNHGradle project. Without a gradle.properties, a line names the directories that
  aren't checked
- `.py`: ruff, pylint, mypy and vermin, then the checks of checks.py and agentverbs.py
- C, C++, JavaScript, TypeScript, Verilog and CSS files, and a named Markdown, HTML or plain text page: the checks of
  prose only. A page below a named directory isn't checked. A path of `-` is a page read from stdin, Markdown, or the
  suffix given with --stdin-suffix

A line of the output names each file without a check, such as a .toml file, and the run checks the other files.

check.py in lang/<language>/tools/ has the steps of each language.

Before the checks, each paragraph of a comment is filled again up to the line limit, and the formatter of the language
runs. --no-fix leaves the files as they are. --prose-only is for an edit of comments, docstrings or pages only: Gradle,
ruff, pylint, mypy and vermin don't run. Make the last run after a code change a run without --prose-only. --since REF
limits the findings, the fixes and the lists to lines that the diff against merge-base(HEAD, REF) adds or changes.
--pr-body marks each named page as the body of a pull request, and NAR015 doesn't run on the page.

The review lists of Prose review go to review-lists.txt in the cache directory, .narrative_cache, or the directory given
with --cache-dir. The path of the file is on the last line of the output. Each list stops after 1000 entries, and the
last line of the list has the command or the option for the rest. --since removes the limit. The whole output goes to
verify-output.txt in the cache directory. For an output over PRINTED_OUTPUT_BYTES, verify.py prints the path of the
file, and the reader reads the whole file.

--cleanup prints the words of each named page, and the code lines, the comment words and the docstring words of each
changed source file, now and in the snapshot of the cleanup, and writes the numbers to cleanup.json in the cache
directory. The hooks of the nar plugin write the snapshot at the start of the turn of the first --cleanup run to
snapshot.json in the cache directory before each run. When the run has --since REF, a second line has the whole change
since merge-base(HEAD, REF), such as the change of a PR. --cleanup-base REF measures against the commit REF in place of
the snapshot, such as for a cleanup that started in an earlier session. When the session doesn't have a snapshot,
--cleanup measures against HEAD and names the cause. --triage FILE checks each line of the triage file of a cleanup.

When the run has --words, the run prints the names of the package with each word of the names of --files, --since or
--name, and doesn't run another check. The docstring of referents.py has the options and the ledger.

--keep FILE:LINE:CODE adds the finding of a Java file to the keep-list and doesn't run a check. A kept finding isn't
printed in later runs. The docstring of javachecks.py has the format of the keep-list.

Usage:
    $ python3 verify.py src/main/java/com/example/Scan.java tools/report.py README.md
    $ python3 verify.py                                # the lines changed since HEAD, in each language
    $ python3 verify.py . README.md --since HEAD       # and the changed lines of a page
    $ python3 verify.py --since origin/dev             # the lines changed since a base branch
    $ python3 verify.py . --no-fix                     # report only, change nothing
    $ python3 verify.py src/ --prose-only              # comments and docstrings only
    $ python3 verify.py .narrative_cache/pr-body.md --pr-body --no-fix
    $ python3 verify.py src/ --cleanup --since origin/dev
    $ python3 verify.py --project ../MyMod --cache-dir /tmp/narrative     # a project in another directory
    $ printf '%s\\n' "$DRAFT" | python3 verify.py - --cache-dir /tmp/narrative     # a page from stdin
    $ python3 verify.py --keep src/main/java/com/example/Scan.java:57:NAR142 --reason 'GT machine code'

Exit codes:
    0  every check passed. Warnings may be printed
    1  at least one finding, or the code does not compile or is not formatted
    2  a tool, a config, a report or a named file is missing, nothing was checked, git failed, or a review list could
       not be written
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CORE_TOOLS = ROOT / 'core' / 'tools'
sys.path.insert(0, str(CORE_TOOLS))

import options  # noqa: E402
import wording  # noqa: E402


# the folders of lang/, in the order of the output. `other` has the languages without a language skill, and the pages
LANGUAGES = ('java', 'python', 'other')
# Claude Code saves a shell output of more than about 30 KB to a file, and puts the path of the file in the result of
# the call. verify.py prints an output up to this size, so the output is in the result of the run
PRINTED_OUTPUT_BYTES = 25_000
# the exit codes of runlanguage.py for a language with a file of the run
LANGUAGE_CODES = frozenset({options.EXIT_SUCCESS, options.EXIT_FINDINGS, options.EXIT_NO_TOOLCHAIN})
# matches the count of referents.py for one language:
# `judged 3 of 41 words: 2 one, 1 multiple, 0 skip`
JUDGED = re.compile(rb'^judged (\d+) of (\d+) words', re.MULTILINE)
# the directory of the command, before enterProject() changes the current directory
START_DIR = Path.cwd()


def main() -> int:
    """Check the command line, run the check of each language, and print the output or the path of the output."""
    args = options.readArguments()
    options.enterProject(args)
    if args.keep:
        return keepFindings(args)

    cache_dir = options.prepareCache(args.cache_dir)
    # the hooks and the reader of the output must not take the files of an earlier run for the files of this run. A run
    # with --words writes only the output, so the lists and the measurements of the earlier run stay
    replaced = [options.OUTPUT_NAME] if args.words else [options.OUTPUT_NAME, options.LISTS_NAME, options.CLEANUP_NAME]
    for name in replaced:
        (cache_dir / name).unlink(missing_ok=True)
    if options.STDIN_PATH in args.paths:
        options.stdinPagePath(args).write_bytes(sys.stdin.buffer.read())
    try:
        code, output = runChecks(args)
    except SetupError as exc:
        code, output = options.EXIT_NO_TOOLCHAIN, f'verify.py: {exc}\n'.encode()
    finally:
        # a later run by hand must not read a snapshot of an old session
        (cache_dir / wording.SNAPSHOT_NAME).unlink(missing_ok=True)

    output_path = cache_dir / options.OUTPUT_NAME
    output_path.write_bytes(output)
    if len(output) <= PRINTED_OUTPUT_BYTES:
        sys.stdout.buffer.write(output)
        return code
    lines = output.count(b'\n')
    notice = (
        f'verify.py: the output has {lines} lines, more than the result of a shell command shows. The whole output'
        f' is in {output_path}. Read the whole file, without grep, head or tail.\n'
    )
    sys.stdout.buffer.write(notice.encode())
    return code


def runChecks(args: argparse.Namespace) -> tuple[int, bytes]:
    """Check the triage files, and run the check of each language with a file of the run.

    Returns:
        The highest exit code, and the output.

    Raises:
        SetupError: a named path or the base of the cleanup doesn't exist.
    """
    requirePaths(args)
    output = [f'narrative: {readInstalledVersion()}\n'.encode()]
    results: dict[str, int] = {}
    if args.triage:
        problems = wording.checkTriage(args.triage)
        results['triage'] = options.EXIT_FINDINGS if problems else options.EXIT_SUCCESS
        output.append('\n'.join(['triage', *(problems or ['clean']), '']).encode())
    checked = 0
    # on Windows, a Python process otherwise writes the code page of the machine
    environment = {**os.environ, 'PYTHONUTF8': '1'}
    for language in LANGUAGES:
        command = [sys.executable, str(CORE_TOOLS / 'runlanguage.py'), language, *sys.argv[1:]]
        # the child reads --project from the command line, so the child starts in the directory of the command
        child = subprocess.run(
            command,
            cwd=START_DIR,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        output.append(child.stdout)
        if child.returncode == options.EXIT_NO_FILES:
            continue
        checked += 1
        results[language] = child.returncode
        if child.returncode not in LANGUAGE_CODES:
            # a signal is a negative code on Linux, and max() below would leave the code out
            output.append(f'verify.py: the check of {language} crashed with exit code {child.returncode}\n'.encode())
            results[language] = options.EXIT_NO_TOOLCHAIN
    if not checked:
        since = (
            f' with a line changed since {args.since}. Pass --since with the commit before your edits, or name a'
            ' directory'
            if args.since
            else ''
        )
        output.append(f'verify.py: nothing to check: no source file or named page{since}\n'.encode())
        return options.EXIT_NO_TOOLCHAIN, b''.join(output)
    if len(results) > 1:
        output.append(describeResults(results, None if args.words else args.cache_dir / options.LISTS_NAME).encode())
        # the steps of --words end at a last line `judged M of M words`, and referents.py counts one language at a time
        judged = JUDGED.findall(b''.join(output))
        if len(judged) == checked:
            done, words = (sum(int(count) for count in counts) for counts in zip(*judged, strict=True))
            output.append(f'judged {done} of {words} words\n'.encode())
    return max(results.values()), b''.join(output)


def requirePaths(args: argparse.Namespace) -> None:
    """
    Raises:
        SetupError: a named path doesn't exist, or git doesn't find the commit of --since or --cleanup-base.
    """
    paths = [path for path in [*args.paths, *(args.files or [])] if path != options.STDIN_PATH]
    if missing := [str(path) for path in paths if not path.exists()]:
        hint = f'. For the words of a proposed name, pass --name {missing[0]}' if args.words else ''
        raise SetupError(f'no file or folder at {", ".join(missing)}{hint}')
    if args.since:
        try:
            wording.runGit(['rev-parse', '--verify', '--quiet', f'{args.since}^{{commit}}'], Path())
        except wording.GitError as exc:
            raise SetupError(
                f'git has no commit {args.since} in {Path.cwd()}. Name the files or a directory, without --since',
            ) from exc
    if args.cleanup_base is None:
        return
    named = paths[0] if paths else Path()
    try:
        directory = named if named.is_dir() else named.parent
        wording.runGit(['rev-parse', '--verify', '--quiet', f'{args.cleanup_base}^{{tree}}'], directory)
    except wording.GitError as exc:
        raise SetupError(f'--cleanup-base {args.cleanup_base} is not a commit or a snapshot of the repository') from exc


def describeResults(results: dict[str, int], lists_path: Path | None) -> str:
    names = {options.EXIT_SUCCESS: 'passed', options.EXIT_FINDINGS: 'findings'}
    lines = [f'{name}: {names.get(code, "could not run")}' for name, code in results.items()]
    if lists_path is not None and lists_path.is_file():
        lines.append(f'Prose review: read the review lists of every language in {lists_path}')
    return '\n'.join(['\n=== result ===', *lines, ''])


def keepFindings(args: argparse.Namespace) -> int:
    """Add the findings of --keep to the keep-list of javachecks.py."""
    if other := [keep for keep in args.keep if '.java:' not in keep]:
        print(f'verify.py: --keep {other[0]} is not a finding of a Java file. Use a noqa comment', file=sys.stderr)
        return options.EXIT_NO_TOOLCHAIN
    venv_python = (args.venv / options.VENV_PYTHON).absolute()
    if not venv_python.is_file():
        print(f'verify.py: {venv_python} is missing. Set the venv up with:', file=sys.stderr)
        print(options.setupCommands(args.venv), file=sys.stderr)
        return options.EXIT_NO_TOOLCHAIN
    java_tools = ROOT / 'lang' / 'java' / 'tools'
    reason = [f'--reason={args.reason}'] if args.reason else []
    command = [str(venv_python), str(java_tools / 'javachecks.py'), *(f'--keep={keep}' for keep in args.keep), *reason]
    environment = {**os.environ, 'PYTHONPATH': str(CORE_TOOLS), 'PYTHONUTF8': '1'}
    return subprocess.run(command, env=environment, check=False).returncode


def readInstalledVersion() -> str:
    """Name the installed version: the plugin and the plugin commit, the stamp of install.sh, or the directory.

    Each version in the plugin cache is at `<cache>/<marketplace>/<plugin>/<commit>/`.
    """
    if len(ROOT.parents) > 2 and ROOT.parents[2].name == 'cache':
        return f'plugin {ROOT.parent.name}@{ROOT.parents[1].name} at {ROOT.name}'
    try:
        return (ROOT / 'INSTALLED').read_text(encoding='utf-8').strip()
    except FileNotFoundError:
        return f'running from {ROOT}'


### vocabulary #########################################################################################################


class SetupError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
