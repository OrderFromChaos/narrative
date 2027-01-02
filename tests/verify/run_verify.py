"""Run verify.py on small projects with several languages, and compare the findings and the exit code of each run.

Each case runs in a temporary git repository outside the narrative repository. The project has one Java, Python, C and
Markdown file, and each file breaks one rule. The Java cases pass --prose-only, because Gradle runs only in a whole GTNH
mod. tests/java/run_fixtures.py has the Gradle run.

Run the script with the interpreter of the lint venv:
    $ ~/.local/share/narrative/lintenv/bin/python tests/verify/run_verify.py
    $ ~/.local/share/narrative/lintenv/bin/python tests/verify/run_verify.py --only testSince

Exit codes:
    0  every check passed
    1  at least one check failed
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
VERIFY_PATH = ROOT / 'verify.py'
VENV = Path(sys.prefix)
JAVA_PATH = 'src/main/java/com/example/Scan.java'
PYTHON_PATH = 'tools/report.py'
C_PATH = 'native/engine.c'
PAGE_PATH = 'docs/report.md'
JAVA_SOURCE = """package com.example;

/** Measures one column. */
public class Scan {

    // the height deliberately stays fixed
    private final int height = 3;

    int getHeight() {
        return height;
    }
}
"""
PYTHON_SOURCE = '''"""Count the lines of a report."""


def countLines(text: str) -> int:
    # the list deliberately has every line
    return len(text.splitlines())
'''
C_SOURCE = """int readTable(int size) {
    // the size deliberately stays an int
    return size;
}
"""
PAGE_SOURCE = """# Report

This used to be a wide table.
"""
# the word `deliberately` in a comment breaks NAR014, and `This used to` on a page breaks NAR015  # noqa: NAR014, NAR015
JAVA_FINDING = (JAVA_PATH, 6, 'NAR014')
PYTHON_FINDING = (PYTHON_PATH, 5, 'NAR014')
C_FINDING = (C_PATH, 2, 'NAR014')
PAGE_FINDING = (PAGE_PATH, 3, 'NAR015')
# a comment that the re-wrap fills to one line
RAGGED = '// the height of the scan\n    // stays fixed\n'
RAGGED_SOURCES = {
    JAVA_PATH: JAVA_SOURCE.replace('// the height deliberately stays fixed\n', RAGGED),
    PYTHON_PATH: PYTHON_SOURCE.replace('the list deliberately has every line', 'the count has the\n    # empty lines'),
    C_PATH: C_SOURCE.replace('// the size deliberately stays an int\n', RAGGED),
}
EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main() -> int:
    """Run the cases in parallel, and print a line for each check."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--only', help='run only the case with this name, such as testSince')
    args = parser.parse_args()
    cases: list[Callable[[Path], list[Check]]] = [
        testMixedRun,
        testLists,
        testPaths,
        testFix,
        testDefaultScope,
        testSince,
        testSinceUntracked,
        testRefusals,
        testCleanup,
        testCleanupDeletion,
        testCleanupBase,
        testWords,
        testCrash,
        testLongList,
        testPage,
        testStdin,
        testLinters,
        testToolchain,
        testOutput,
        testTriage,
        testProject,
        testKeep,
    ]
    cases = [case for case in cases if args.only in {None, case.__name__}]
    with tempfile.TemporaryDirectory() as temporary, ThreadPoolExecutor(max_workers=6) as pool:
        directories = [makeProject(Path(temporary).resolve() / case.__name__) for case in cases]
        results = pool.map(runCase, cases, directories)
        checks = [check for found in results for check in found]
    for check in checks:
        print(f'{"ok  " if check.passed else "FAIL"} {check.name}')
        if not check.passed:
            print(check.detail)
    failures = sum(not check.passed for check in checks)
    print(f'\n{failures} of {len(checks)} checks failed')
    return EXIT_FAILURE if failures or not checks else EXIT_SUCCESS


def runCase(case: Callable[[Path], list[Check]], project: Path) -> list[Check]:
    started = time.monotonic()
    checks = case(project)
    print(f'{case.__name__}: {time.monotonic() - started:.0f} s', file=sys.stderr)
    return checks


def testMixedRun(project: Path) -> list[Check]:
    write(project / 'build' / 'Generated.java', JAVA_SOURCE)
    write(project / 'native' / 'vendor' / 'zip.c', C_SOURCE)
    write(project / '.venv' / 'site.py', PYTHON_SOURCE)
    prose = runVerify(project, '.', PAGE_PATH, '--prose-only', '--no-fix')
    whole = runVerify(project, '.', '--prose-only')
    return [
        *expect('mixed', prose, 1, JAVA_FINDING, PYTHON_FINDING, C_FINDING, PAGE_FINDING),
        Check('mixed: the result of each language', readResults(prose) == dict.fromkeys(LANGUAGES, 'findings')),
        Check('mixed: a page below a directory is left out', PAGE_FINDING not in readFindings(whole), whole.stdout),
    ]


def testLists(project: Path) -> list[Check]:
    runVerify(project, 'src', 'native', PYTHON_PATH, PAGE_PATH, '--prose-only', '--no-fix')
    lists = readLists(project)
    sections = re.findall(r'^=== (\w+) ===$', lists, re.MULTILINE)
    sentences = [
        f'{Path(JAVA_PATH)}:3: Measures one column.',
        f'{Path(PYTHON_PATH)}:1: Count the lines of a report.',
        f'{Path(C_PATH)}:2: the size deliberately stays an int',
        f'{Path(PAGE_PATH)}:3: This used to be a wide table.',
    ]
    missing = [sentence for sentence in sentences if sentence not in lists]
    runVerify(project, C_PATH)
    return [
        Check('lists: a heading for each language', sections == list(LANGUAGES), lists),
        Check('lists: a sentence of each file', not missing, f'{missing}\n{lists}'),
        Check('lists: the next run starts a new file', str(Path(JAVA_PATH)) not in readLists(project)),
    ]


def testPaths(project: Path) -> list[Check]:
    """Name a file or a directory that a run on the whole project leaves out."""
    write(project / 'build' / 'generated' / 'Made.java', JAVA_SOURCE)
    write(project / 'node_modules' / 'zip' / 'zip.c', C_SOURCE)
    write(project / 'native' / 'Table.Cpp', C_SOURCE)
    write(project / 'READ.MD', PAGE_SOURCE)
    return [
        *expect(
            'a skipped directory by name',
            runVerify(project, 'build/generated', '--prose-only', '--no-fix'),
            1,
            ('build/generated/Made.java', 6, 'NAR014'),
        ),
        *expect(
            'a file in a skipped directory',
            runVerify(project, 'node_modules/zip/zip.c'),
            1,
            ('node_modules/zip/zip.c', 2, 'NAR014'),
        ),
        *expect(
            'suffixes in upper case',
            runVerify(project, 'native/Table.Cpp', 'READ.MD'),
            1,
            ('native/Table.Cpp', 2, 'NAR014'),
            ('READ.MD', 3, 'NAR015'),
        ),
    ]


def testFix(project: Path) -> list[Check]:
    """Fill a ragged comment of each language, and leave the files as they are with --no-fix."""
    for name, source in RAGGED_SOURCES.items():
        write(project / name, source)
    report = runVerify(project, *RAGGED_SOURCES, '--prose-only', '--no-fix')
    untouched = all((project / name).read_text(encoding='utf-8') == source for name, source in RAGGED_SOURCES.items())
    fixed = runVerify(project, *RAGGED_SOURCES, '--prose-only')
    filled = [
        '// the height of the scan stays fixed\n' in (project / JAVA_PATH).read_text(encoding='utf-8'),
        '# the count has the empty lines\n' in (project / PYTHON_PATH).read_text(encoding='utf-8'),
        '// the height of the scan stays fixed\n' in (project / C_PATH).read_text(encoding='utf-8'),
    ]
    return [
        *expect('--no-fix', report, 1, (JAVA_PATH, 6, 'NAR125'), (PYTHON_PATH, 5, 'NAR125'), (C_PATH, 2, 'NAR125')),
        Check('--no-fix: the files stay the same', untouched),
        *expect('fix', fixed, 0),
        Check('fix: each comment is filled', all(filled), str(filled)),
    ]


def testDefaultScope(project: Path) -> list[Check]:
    """Run without a path after an edit of one file, and check the files of every language in one run."""
    for name, source in RAGGED_SOURCES.items():
        write(project / name, source)
    commitAll(project)
    clean = runVerify(project, '--prose-only')
    write(project.parent / 'no-git' / PYTHON_PATH, PYTHON_SOURCE)
    no_git = runVerify(project.parent / 'no-git', '--prose-only')

    new_comment = '        // the height is\n        // in blocks\n'
    write(project / JAVA_PATH, RAGGED_SOURCES[JAVA_PATH].replace('        return', f'{new_comment}        return'))
    runVerify(project, '--prose-only')
    changed = runGit(project, 'diff', '--name-only').splitlines()
    java = (project / JAVA_PATH).read_text(encoding='utf-8')

    write(project / PYTHON_PATH, f'{PYTHON_SOURCE}\n\nLIMIT = 3  # deliberately low\n')
    write(project / C_PATH, f'{RAGGED_SOURCES[C_PATH]}\n// the limit is an int on purpose\nint limit;\n')
    write(project / PAGE_PATH, f'{PAGE_SOURCE}\nIt used to be longer.\n')
    combined = runVerify(project, '.', PAGE_PATH, '--since', 'HEAD', '--prose-only', '--no-fix')
    return [
        Check('no path: a clean tree is exit 2', clean.returncode == 2, clean.stdout),
        Check('no path: the message names a directory', 'name a directory' in clean.stdout, clean.stdout),
        Check('no path: outside git, exit 2', no_git.returncode == 2, no_git.stdout),
        Check('no path: outside git, one message', no_git.stdout.count('Name the files') == 1, no_git.stdout),
        Check('no path: only the edited file changes', changed == [JAVA_PATH], str(changed)),
        Check('no path: the changed comment is filled', '        // the height is in blocks\n' in java, java),
        Check('no path: an old comment of the edited file stays', RAGGED in java, java),
        Check(
            'one run: a finding of each language with an edit and of the page',
            {(PYTHON_PATH, 9, 'NAR014'), (C_PATH, 7, 'NAR014'), (PAGE_PATH, 5, 'NAR015')} <= readFindings(combined),
            combined.stdout,
        ),
    ]


def testSince(project: Path) -> list[Check]:
    unchanged = runVerify(project, '--since', 'HEAD')
    unchanged_page = runVerify(project, PAGE_PATH, '--since', 'HEAD')
    write(project / C_PATH, f'{C_SOURCE}\n// the limit is an int on purpose\nint limit;\n')
    write(project / PAGE_PATH, f'{PAGE_SOURCE}\nIt used to be longer.\n')
    changed = runVerify(project, '.', PAGE_PATH, '--since', 'HEAD', '--no-fix')
    unknown = runVerify(project, '--since', 'no-such-commit')
    return [
        Check('since: no changed file is exit 2', unchanged.returncode == 2, unchanged.stdout),
        Check('since: a page without a change is exit 2', unchanged_page.returncode == 2, unchanged_page.stdout),
        *expect('since: only the changed lines', changed, 1, (C_PATH, 6, 'NAR014'), (PAGE_PATH, 5, 'NAR015')),
        Check('since: an unknown commit is exit 2', unknown.returncode == 2, unknown.stdout),
    ]


def testSinceUntracked(project: Path) -> list[Check]:
    write(project / 'native' / 'größe.c', C_SOURCE)
    write(project / 'native' / 'two words.c', C_SOURCE)
    if sys.platform != 'win32':
        (project / 'native' / 'gone.c').symlink_to(project / 'missing.c')
    run = runVerify(project, 'native', '--since', 'HEAD', '--no-fix')
    return expect('untracked files', run, 1, ('native/größe.c', 2, 'NAR014'), ('native/two words.c', 2, 'NAR014'))


def testRefusals(project: Path) -> list[Check]:
    """Refuse each command line that can't check a file, and check the other files beside a file without a check."""
    write(project / 'notes.rs', 'fn main() {}\n')
    write(project / 'empty' / 'notes.rs', 'fn main() {}\n')
    refused = {
        'a missing file': ['tools/missing.py', PYTHON_PATH],
        'only a file without a check': ['notes.rs'],
        'a directory without a source file': ['empty'],
        '--keep of a Python finding': ['--keep', f'{PYTHON_PATH}:3:NAR012'],
        '--files without --words': ['--files', PYTHON_PATH],
    }
    runs = {name: runVerify(project, *arguments) for name, arguments in refused.items()}
    beside = runVerify(project, 'notes.rs', C_PATH)
    return [
        *(Check(f'refused: {name}', run.returncode == 2, run.stdout + run.stderr) for name, run in runs.items()),
        *expect('beside a file without a check', beside, 1, C_FINDING),
        Check('beside a file without a check: the message', 'no check for notes.rs' in beside.stdout, beside.stdout),
    ]


def testCleanup(project: Path) -> list[Check]:
    """Measure a cleanup from the snapshot of the hooks. The project has an uncommitted feature before the cleanup."""
    write(project / PYTHON_PATH, f'{PYTHON_SOURCE}\n\nFEATURE = 1\n')
    runGit(project, 'add', '-A')
    tree = runGit(project, 'write-tree').strip()
    cache_dir = project / '.narrative_cache'
    write(cache_dir / 'snapshot.json', json.dumps({'tree': tree, 'repo': str(project)}))
    write(project / PYTHON_PATH, PYTHON_SOURCE.replace('    # the list deliberately has every line\n', ''))
    write(project / C_PATH, C_SOURCE.replace('    // the size deliberately stays an int\n', ''))
    run = runVerify(project, 'tools', 'native', '--prose-only', '--no-fix', '--cleanup')
    record = json.loads((cache_dir / 'cleanup.json').read_text(encoding='utf-8'))
    prose = runVerify(project, PAGE_PATH, '--prose-cleanup', '--cleanup-base', 'HEAD')
    return [
        *expect('cleanup', run, 0),
        Check(
            'cleanup: the change of both languages from the snapshot',
            sorted(Path(path).as_posix() for path in record['changed']) == [C_PATH, PYTHON_PATH],
            str(record),
        ),
        Check(
            'cleanup: the code of the feature is gone',
            [Path(path).as_posix() for path in record['code_changed']] == [PYTHON_PATH],
            str(record),
        ),
        Check('cleanup: the snapshot is deleted', not (cache_dir / 'snapshot.json').exists()),
        Check('cleanup: the words of a page', f'{Path(PAGE_PATH)}' in prose.stdout, prose.stdout),
    ]


def testCleanupDeletion(project: Path) -> list[Check]:
    (project / C_PATH).unlink()
    (project / PYTHON_PATH).unlink()
    run = runVerify(
        project,
        'native',
        'tools',
        'src',
        '--prose-only',
        '--no-fix',
        '--cleanup',
        '--cleanup-base',
        'HEAD',
    )
    record = json.loads((project / '.narrative_cache' / 'cleanup.json').read_text(encoding='utf-8'))
    changed = sorted(Path(path).as_posix() for path in record['changed'])
    return [
        *expect('deleted files', run, 1, JAVA_FINDING),
        Check('deleted files: the files count as changed', changed == [C_PATH, PYTHON_PATH], str(record)),
    ]


def testCleanupBase(project: Path) -> list[Check]:
    cache_dir = project / '.narrative_cache'
    write(cache_dir / 'cleanup.json', '{}')
    write(cache_dir / 'snapshot.json', '{}')
    run = runVerify(project, C_PATH, '--cleanup', '--cleanup-base', 'no-such-commit')
    has_old_record = (cache_dir / 'cleanup.json').exists()
    # the project is the root of the repository, and the one changed file is gone
    (project / C_PATH).unlink()
    since = runVerify(project, 'native', '--cleanup', '--since', 'HEAD')
    return [
        Check(
            'cleanup with --since: the deletion is measured',
            C_PATH in readCleanup(project)['changed'],
            since.stdout,
        ),
        Check('cleanup base: no record of an earlier run', not has_old_record),
        Check('cleanup base: an unknown commit is exit 2', run.returncode == 2, run.stdout),
        Check('cleanup base: no snapshot of an earlier session', not (cache_dir / 'snapshot.json').exists()),
    ]


def testWords(project: Path) -> list[Check]:
    write(project / 'tools' / 'other.py', '"""Hold a limit."""\n\nROW_LIMIT = 1\n')
    write(project / 'tools' / 'vendor' / 'zip.py', 'vendored_limit = vendored_row = 1\n')
    record = project / '.narrative_cache' / 'cleanup.json'
    write(record, '{}')
    files = runVerify(project, '--words', '--files', 'tools')
    write(project / 'vendored' / 'limit.c', 'int rowCount;\nint rowLimit;\n')
    write(project / 'vendored' / 'vendor' / 'made.py', 'limit = 1\n')
    vendored = runVerify(project, '--words', '--files', 'vendored')
    write(project / 'bad.py', 'def broken(:\n')
    broken = runVerify(project, '--words', '--files', 'bad.py', 'vendored/limit.c')
    write(project / 'native' / 'limit.c', 'int rowCount;\nint rowLimit;\n')
    both = runVerify(project, '--words', '--files', 'tools', 'native')
    counts = [
        tuple(map(int, found)) for found in re.findall(r'^judged (\d+) of (\d+) words', both.stdout, re.MULTILINE)
    ]
    package = runVerify(project, 'tools', 'src', '--words', '--files', JAVA_PATH)
    name = runVerify(project, '--words', '--name', 'countRows')
    missing = runVerify(project, 'countRows', '--words')
    return [
        Check('words: --files with a directory', {'row', 'text'} <= readNames(files), files.stdout),
        Check('words: a vendored file is left out', 'vendored' not in files.stdout, files.stdout),
        Check('words: a language with only vendored files', readLanguages(vendored) == ['other'], vendored.stdout),
        Check(
            'words: a total only when every language has a count',
            broken.returncode == 2 and broken.stdout.count('judged ') < 2,
            broken.stdout,
        ),
        Check('words: the record of a cleanup stays', record.is_file()),
        Check(
            'words: the last line counts the words of every language',
            len(counts) == 3
            and counts[2] == (counts[0][0] + counts[1][0], counts[0][1] + counts[1][1])
            and both.stdout.splitlines()[-1].startswith('judged '),
            both.stdout,
        ),
        Check('words: only the language of --files', readLanguages(package) == ['java'], package.stdout),
        Check('words: --name for each language', readLanguages(name) == list(LANGUAGES), name.stdout),
        Check('words: no review lists', not (project / '.narrative_cache' / 'review-lists.txt').exists()),
        Check(
            'words: a name as a path',
            missing.returncode == 2 and '--name countRows' in missing.stdout,
            missing.stdout,
        ),
    ]


def testCrash(project: Path) -> list[Check]:
    """Run a copy of the tools whose Python check ends the process, and whose C check can't be imported."""
    tools = project.parent / 'broken-tools'
    shutil.copytree(ROOT / 'core' / 'tools', tools / 'core' / 'tools')
    shutil.copytree(ROOT / 'lang', tools / 'lang')
    shutil.copy(VERIFY_PATH, tools)
    (tools / 'lang/python/tools/check.py').write_text('import os\nos._exit(77)\n', encoding='utf-8')
    (tools / 'lang/other/tools/codeshape.py').write_text('import no_such_module\n', encoding='utf-8')
    command = [str(tools / 'verify.py'), JAVA_PATH, PYTHON_PATH, C_PATH, '--prose-only', '--venv', str(VENV)]
    run = runScript(project, command)
    expected = {'java': 'findings', 'python': 'could not run', 'other': 'could not run'}
    return [Check('crash: exit 2', run.returncode == 2 and readResults(run) == expected, run.stdout)]


def testLongList(project: Path) -> list[Check]:
    """Run the command on the last line of a cut list, for a file with a space in the name."""
    write(project / 'native' / 'two words.c', ''.join(f'// limit {number}\nint a{number};\n' for number in range(1100)))
    runVerify(project, 'native/two words.c', '--no-fix')
    write(project / 'tools' / 'long.py', ''.join(f'# limit {number}\na{number} = 1\n' for number in range(1100)))
    runVerify(project, 'tools/long.py', '--no-fix', '--prose-only', '--cache-dir', 'python')
    python_lists = (project / 'python' / 'review-lists.txt').read_text(encoding='utf-8')
    command = re.search(r'left out of 1100 sentences\. For the next 1000: verify\.py (.*)', readLists(project))
    if command is None:
        return [Check('long list: a command for the next sentences', passed=False, detail=readLists(project)[:500])]
    runVerify(project, *shlex.split(command.group(1)))
    return [
        Check('long list: the next sentences need no linter', 'verify.py --prose-only' in python_lists),
        Check(
            'long list: the next sentences',
            'limit 1099' in readLists(project) and 'limit 5\n' not in readLists(project),
        ),
    ]


def testPage(project: Path) -> list[Check]:
    return [
        *expect('page', runVerify(project, PAGE_PATH), 1, PAGE_FINDING),
        *expect('page with --pr-body', runVerify(project, PAGE_PATH, '--pr-body'), 0),
    ]


def testStdin(project: Path) -> list[Check]:
    html = '<p>This used to be a wide table.</p>\n'
    polish = runVerify(project, '-', stdin='# Zażółć\n\nThe gęś used to be 💧 blue.\n')
    polish_lists = readLists(project)
    saved = '.narrative_cache/stdin'
    return [
        Check('stdin: letters outside ASCII', 'gęś used to be 💧 blue' in polish_lists, polish.stdout),
        *expect('stdin', runVerify(project, '-', stdin=PAGE_SOURCE), 1, (f'{saved}.md', 3, 'NAR015')),
        *expect(
            'stdin with a suffix',
            runVerify(project, '-', '--stdin-suffix', '.html', stdin=html),
            1,
            (f'{saved}.html', 1, 'NAR015'),
        ),
        Check(
            'stdin: refused with --since',
            runVerify(project, '-', '--since', 'HEAD', stdin=PAGE_SOURCE).returncode == 2,
        ),
    ]


def testLinters(project: Path) -> list[Check]:
    """Run the linters of Python, and leave out a directory of Java files without a GTNHGradle project."""
    write(project / PYTHON_PATH, PYTHON_SOURCE.replace('\n\n\ndef', '\n\nimport os\n\n\ndef'))
    linted = runVerify(project, '.', '--no-fix')
    prose = runVerify(project, 'tools', '--no-fix', '--prose-only')
    write(project / 'gradle.properties', 'modId = scan\n')
    broken = runVerify(project, '.', '--no-fix')
    return [
        Check('linters: ruff runs', 'F401' in linted.stdout, linted.stdout),
        Check('linters: --prose-only leaves ruff out', 'F401' not in prose.stdout, prose.stdout),
        Check(
            'java without Gradle: the other languages run',
            readLanguages(linted) == ['python', 'other'],
            linted.stdout,
        ),
        Check('java without Gradle: a line names the directory', 'gradle.properties' in linted.stdout, linted.stdout),
        Check('a language that could not run is exit 2', broken.returncode == 2, broken.stdout),
        Check('a language that could not run: the other languages run', 'F401' in broken.stdout, broken.stdout),
    ]


def testToolchain(project: Path) -> list[Check]:
    """Run with a lint venv that has the modules of the parser and doesn't have the linters."""
    if sys.platform == 'win32':
        return []
    venv = project.parent / 'parser-venv'
    write(venv / 'bin' / 'python', f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
    (venv / 'bin' / 'python').chmod(0o755)
    whole = runVerify(project, PYTHON_PATH, '--no-fix', venv=venv)
    return [
        Check('toolchain: a missing linter is exit 2', whole.returncode == 2 and 'ruff' in whole.stdout, whole.stdout),
        *expect(
            'toolchain',
            runVerify(project, 'tools', PAGE_PATH, '--prose-only', venv=venv),
            1,
            PYTHON_FINDING,
            PAGE_FINDING,
        ),
    ]


def testOutput(project: Path) -> list[Check]:
    """Print the path of an output that is too long for the result of a shell command."""
    faults = ''.join(f'// the value deliberately stays {number}\nint value{number};\n' for number in range(400))
    write(project / C_PATH, faults)
    run = runVerify(project, C_PATH, '--cache-dir', 'out/💧')
    output_path = project / 'out' / '💧' / 'verify-output.txt'
    output = output_path.read_text(encoding='utf-8')
    return [
        Check('long output: exit 1', run.returncode == 1, run.stdout),
        Check('long output: the path is printed', str(Path('out/💧/verify-output.txt')) in run.stdout, run.stdout),
        Check('long output: the findings are in the file', output.count('NAR014') >= 400 > run.stdout.count('NAR014')),
        Check('long output: the lists are beside the file', output_path.with_name('review-lists.txt').is_file()),
    ]


def testTriage(project: Path) -> list[Check]:
    write(project / 'triage.tsv', f'{PYTHON_PATH}:5\tmaybe\tno reason\tno fact\n')
    clean = {name: '// the value stays fixed\n' for name in ('native/a.c', 'native/b.c')}
    for name, source in clean.items():
        write(project / name, source)
    write(project / 'tools' / 'clean.py', '"""Read one limit."""\n')
    run = runVerify(project, *clean, 'tools/clean.py', '--prose-only', '--triage', 'triage.tsv')
    single = runVerify(project, 'native/a.c', '--triage', 'triage.tsv')
    return [
        Check('triage: the result with one language', readResults(single) == {'triage': 'findings', 'other': 'passed'}),
        Check('triage: a wrong line is exit 1', run.returncode == 1, run.stdout),
        Check('triage: one check for every language', run.stdout.count('triage.tsv:1') == 1, run.stdout),
        Check(
            'triage: the languages pass',
            readResults(run) == {'triage': 'findings', 'python': 'passed', 'other': 'passed'},
        ),
    ]


def testProject(project: Path) -> list[Check]:
    """Name paths below the directory of the command, and the project with --project."""
    write(project / 'native' / '.editorconfig', '[*.c]\nmax_line_length = 100\n')
    run = runPython(project / 'native', 'engine.c', '--project', str(project), '--cache-dir', 'nc', '--venv', str(VENV))
    java_dir = project / Path(JAVA_PATH).parent
    options = ('--project', str(project), '--venv', str(VENV))
    # line 6 of a file with the same name at the root of the project is another line
    write(project / 'Scan.java', 'class Scan {\n}\n')
    kept = runPython(java_dir, '--keep', 'Scan.java:6:NAR014', *options)
    write(project / 'tools' / 'pyproject.toml', '[tool.ruff]\n')
    config = runPython(project / 'tools', 'report.py', '--config', 'pyproject.toml', '--no-fix', *options)
    return [
        Check('--project: the finding', run.returncode == 1 and 'engine.c:2: NAR014' in run.stdout, run.stdout),
        Check('--project: --keep of a path below the command', kept.returncode == 0, kept.stdout + kept.stderr),
        Check('--project: --config below the command', 'is not a Narrative config' in config.stdout, config.stdout),
        Check('config: the message for a PR to another project', 'pass --config' in config.stdout, config.stdout),
        Check('--project: the cache below the command', (project / 'native' / 'nc' / 'review-lists.txt').is_file()),
    ]


def testKeep(project: Path) -> list[Check]:
    contract = '    // returns 0 for an empty list\n    int getHeight() {'
    write(project / JAVA_PATH, JAVA_SOURCE.replace('    int getHeight() {', contract).replace('deliberately ', ''))
    before = runVerify(project, JAVA_PATH, '--prose-only', '--no-fix')
    found = sorted(readFindings(before))
    keeps = [argument for path, line, code in found for argument in ('--keep', f'{path}:{line}:{code}')]
    kept = runVerify(project, *keeps, '--reason', 'kept by the test')
    after = runVerify(project, JAVA_PATH, '--prose-only', '--no-fix')
    return [
        Check('keep: a finding to keep', before.returncode == 1 and bool(found), before.stdout),
        Check('keep: the entry is added', kept.returncode == 0, kept.stdout + kept.stderr),
        *expect('keep', after, 0),
    ]


def expect(
    name: str,
    run: subprocess.CompletedProcess[str],
    code: int,
    *findings: tuple[str, int, str],
) -> list[Check]:
    """Compare the exit code and every NAR finding of a run with the expected ones."""
    found = readFindings(run)
    return [
        Check(f'{name}: exit {code}', run.returncode == code, run.stdout + run.stderr),
        Check(
            f'{name}: the findings',
            found == set(findings),
            f'missing {set(findings) - found}, extra {found - set(findings)}',
        ),
    ]


def readFindings(run: subprocess.CompletedProcess[str]) -> set[tuple[str, int, str]]:
    # matches:
    # `native/engine.c:2: NAR125 paragraph not filled`
    # `native/two words.c:2: warning NAR119 FIXME in a comment`  # noqa: NAR010
    FINDING = re.compile(r'^(?P<path>\S.*?):(?P<line>\d+): (?:warning )?(?P<code>NAR\d{3})\b', re.MULTILINE)
    return {
        (Path(found['path']).as_posix(), int(found['line']), found['code']) for found in FINDING.finditer(run.stdout)
    }


def readResults(run: subprocess.CompletedProcess[str]) -> dict[str, str]:
    """Map the name of each check in the last lines of verify.py to the result, such as `passed`."""
    _, _, results = run.stdout.partition('=== result ===\n')
    return dict(re.findall(r'^(\w+): (passed|findings|could not run)', results, re.MULTILINE))


def readLanguages(run: subprocess.CompletedProcess[str]) -> list[str]:
    return [name for name in re.findall(r'^=== (\w+) ===$', run.stdout, re.MULTILINE) if name in LANGUAGES]


def readNames(run: subprocess.CompletedProcess[str]) -> set[str]:
    return set(re.findall(r'\w+', run.stdout))


def readCleanup(project: Path) -> dict[str, Any]:
    record: dict[str, Any] = json.loads((project / '.narrative_cache' / 'cleanup.json').read_text(encoding='utf-8'))
    return record


def readLists(project: Path) -> str:
    return (project / '.narrative_cache' / 'review-lists.txt').read_text(encoding='utf-8')


def makeProject(project: Path) -> Path:
    sources = {
        JAVA_PATH: JAVA_SOURCE,
        PYTHON_PATH: PYTHON_SOURCE,
        C_PATH: C_SOURCE,
        PAGE_PATH: PAGE_SOURCE,
        'pyproject.toml': (ROOT / 'lang/python/tools/pyproject-snippet.toml').read_text(encoding='utf-8'),
    }
    for name, source in sources.items():
        write(project / name, source)
    runGit(project, 'init', '-q')
    # the ignore file of the machine can have a folder of the project, such as docs/
    runGit(project, 'config', 'core.excludesFile', '')
    commitAll(project)
    return project


def commitAll(project: Path) -> None:
    runGit(project, 'add', '-A')
    runGit(project, '-c', 'user.name=test', '-c', 'user.email=test@example.com', 'commit', '-qm', 'start')


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def runVerify(
    project: Path,
    *arguments: str,
    stdin: str = '',
    venv: Path = VENV,
) -> subprocess.CompletedProcess[str]:
    return runPython(project, *arguments, '--venv', str(venv), stdin=stdin)


def runPython(directory: Path, *arguments: str, stdin: str = '') -> subprocess.CompletedProcess[str]:
    return runScript(directory, [str(VERIFY_PATH), *arguments], stdin=stdin)


def runScript(directory: Path, command: list[str], stdin: str = '') -> subprocess.CompletedProcess[str]:
    # the PATH of the machine can have ruff, and testToolchain() runs without ruff. The output is UTF-8 without
    # PYTHONUTF8 too
    environment = {name: value for name, value in os.environ.items() if name not in {'PYTHONUTF8', 'PYTHONIOENCODING'}}
    environment['PATH'] = listPathWithoutVenv()
    return subprocess.run(
        [sys.executable, *command],
        cwd=directory,
        env=environment,
        input=stdin,
        capture_output=True,
        text=True,
        encoding='utf-8',
        check=False,
    )


def listPathWithoutVenv() -> str:
    venv_bin = Path(sys.executable).parent
    return os.pathsep.join(folder for folder in os.environ['PATH'].split(os.pathsep) if Path(folder) != venv_bin)


def runGit(project: Path, *arguments: str) -> str:
    command = ['git', '-C', str(project), *arguments]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


### vocabulary #########################################################################################################


# the folders of lang/, in the order of the output
LANGUAGES = ('java', 'python', 'other')


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str = ''


if __name__ == '__main__':
    sys.exit(main())
