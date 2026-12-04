"""Check the invariants of the code shapes and of the code lines of verify.py --cleanup, with hypothesis.

The invariants, for each language of the skill folders:
- computeCodeShape() of a source returns the same shape after an edit of the text of a comment
- measureSource() of a source returns the same code lines after a new whole-line comment
- computeBraceShape() of refactors.py returns the same shape after a rename of each name of a body to another name

The modules of each language have the same names, so the script runs the tests of each skill folder in a separate
process, with `--skill-folder`. Build skills/ with build_skills.py first.

Run the script with the interpreter of the lint venv, which has hypothesis:
    $ ~/.local/share/narrative/lintenv/bin/python core/tests/run_shapes.py

Exit codes:
    0  hypothesis found no counterexample
    1  hypothesis found a counterexample
"""

from __future__ import annotations

import argparse
import functools
import importlib
import string
import subprocess
import sys
import traceback
from collections.abc import Callable
from pathlib import Path


SKILLS_DIR = Path(__file__).resolve().parents[2] / 'skills'
# the source of each suffix, with `{comment}` in a whole-line comment and `{comment}` in a trailing comment
SAMPLES = {
    '.py': (
        'def total(lines: list[int]) -> int:\n'
        '    """Add the lines."""\n'
        '    # {comment}\n'
        '    count = 0  # {comment}\n'
        '    for line in lines:\n'
        "        count += line + len('a { b')\n"
        '    return count\n'
    ),
    '.java': (
        'class Plan {\n'
        '    /** Add the lines. */\n'
        '    int total(int[] lines) {\n'
        '        // {comment}\n'
        '        int count = 0; // {comment}\n'
        '        for (int line : lines) {\n'
        '            count += line + "a { b".length();\n'
        '        }\n'
        '        return count;\n'
        '    }\n'
        '}\n'
    ),
    '.cpp': (
        'int total(const int* lines, int size) {\n'
        '    // {comment}\n'
        '    int count = 0; // {comment}\n'
        '    for (int i = 0; i < size; ++i) {\n'
        '        count += lines[i];\n'
        '    }\n'
        '    return count;\n'
        '}\n'
    ),
    '.ts': (
        'export class Plan {\n'
        '  total(lines: number[]): number {\n'
        '    // {comment}\n'
        '    let count = 0; // {comment}\n'
        '    for (const line of lines) { count += line; }\n'
        "    return count + 'a { b'.length;\n"
        '  }\n'
        '}\n'
    ),
}
# the suffixes of the sources that the language of each skill folder reads
SUFFIXES = {'python': ('.py',), 'page': ('.py',), 'gtnh': ('.java',), 'core': ('.cpp', '.ts')}
# the characters of a generated comment: printable ASCII without a backslash. A backslash at the end of a C++ comment
# joins the comment to the next line
COMMENT_CHARACTERS = ''.join(sorted(set(string.printable) - set('\\\t\n\r\x0b\x0c')))
EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main() -> int:
    """Run the tests of each skill folder in a separate process, or the tests of one folder with --skill-folder."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--skill-folder', type=Path, help='run the tests of the modules of this skill folder')
    args = parser.parse_args()
    if args.skill_folder is not None:
        return runFolderTests(args.skill_folder)

    failed = 0
    folders = sorted(path.parent for path in SKILLS_DIR.glob('*/codeshape.py'))
    for folder in folders:
        command = [sys.executable, str(Path(__file__).resolve()), '--skill-folder', str(folder)]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        print(completed.stdout, end='')
        print(completed.stderr, end='', file=sys.stderr)
        failed += completed.returncode != EXIT_SUCCESS
    print(f'{failed} of {len(folders)} skill folders failed')
    return EXIT_FAILURE if failed else EXIT_SUCCESS


def runFolderTests(folder: Path) -> int:
    """Run each test on the modules of one skill folder, and print one line for each test."""
    from hypothesis.errors import HypothesisException

    sys.path.insert(0, str(folder))
    tests: list[tuple[str, Callable[[], None]]] = []
    for suffix in SUFFIXES[folder.name]:
        for test in (testCodeShapeIgnoresComments, testCodeLinesIgnoreNewComment):
            tests.append((f'{test.__name__} {suffix}', functools.partial(test, suffix)))
    tests.append(('testBraceShapeIgnoresNames', testBraceShapeIgnoresNames))
    failures = 0
    for name, test in tests:
        try:
            test()
        # hypothesis raises the AssertionError of a counterexample, and a HypothesisException for a failed health check
        except (AssertionError, HypothesisException):
            failures += 1
            print(f'{folder.name}: {name} FAILED\n{traceback.format_exc()}')
        else:
            print(f'{folder.name}: {name} ok')
    return EXIT_FAILURE if failures else EXIT_SUCCESS


def testCodeShapeIgnoresComments(suffix: str) -> None:
    from hypothesis import given, settings
    from hypothesis import strategies as st

    codeshape = importlib.import_module('codeshape')
    comments = st.text(alphabet=COMMENT_CHARACTERS, max_size=40)

    @settings(max_examples=60, deadline=None)
    @given(comments, comments)
    def check(first: str, second: str) -> None:
        source = SAMPLES[suffix]
        before = codeshape.computeCodeShape(source.replace('{comment}', first), suffix)
        after = codeshape.computeCodeShape(source.replace('{comment}', second), suffix)
        assert before == after, (first, second)

    check()


def testCodeLinesIgnoreNewComment(suffix: str) -> None:
    from hypothesis import given, settings
    from hypothesis import strategies as st

    codeprose = importlib.import_module('codeprose')
    source = SAMPLES[suffix].replace('{comment}', 'the count of the lines')
    lines = source.splitlines(keepends=True)
    marker = '#' if suffix == '.py' else '//'

    @settings(max_examples=60, deadline=None)
    @given(st.integers(min_value=0, max_value=len(lines)), st.text(alphabet=COMMENT_CHARACTERS, max_size=40))
    def check(position: int, comment: str) -> None:
        commented = ''.join([*lines[:position], f'{marker} {comment}\n', *lines[position:]])
        before = codeprose.measureSource(source, suffix).code_lines
        after = codeprose.measureSource(commented, suffix).code_lines
        assert before == after, (position, comment)

    check()


def testBraceShapeIgnoresNames() -> None:
    from hypothesis import assume, given, settings
    from hypothesis import strategies as st

    refactors = importlib.import_module('refactors')
    body = (
        'int {a} = 0; for (int {b} = 0; {b} < {c}.size(); {b}++) {{ {a} += {c}.get({b}); }} '
        'if ({a} > 10) {{ return {a}; }} return {c}.size();'
    )
    names = st.from_regex(r'[a-z][a-z0-9]{0,6}', fullmatch=True).filter(
        lambda name: name not in refactors.KEYWORDS and not refactors.VALUE_LITERAL.fullmatch(name) and name != 'int',
    )

    @settings(max_examples=60, deadline=None)
    @given(st.lists(names, min_size=6, max_size=6, unique=True))
    def check(chosen: list[str]) -> None:
        first = body.format(a=chosen[0], b=chosen[1], c=chosen[2])
        second = body.format(a=chosen[3], b=chosen[4], c=chosen[5])
        shape = refactors.computeBraceShape(first)
        assume(shape is not None)
        assert shape == refactors.computeBraceShape(second), chosen

    check()


if __name__ == '__main__':
    sys.exit(main())
