"""Run verify.py --prose-only on each case file and compare the subject-verb pairs of the review lists with the expected
file.

For tests/java/review/<Name>.java the expected pairs are in tests/java/review/<Name>.pairs, one `File.java:line: 'subject verb'`
per line.

Run the script with the interpreter of the lint venv. verify.py runs the tools of the lint venv at the default path:
    $ ~/.local/share/narrative/lintenv/bin/python tests/java/run_review.py

Exit codes:
    0  every case gave its expected pairs
    1  at least one case did not
"""

from __future__ import annotations

import difflib
import subprocess
import sys
import tempfile
from pathlib import Path


TESTS_DIR = Path(__file__).resolve().parent
VERIFY_PATH = TESTS_DIR.parents[1] / 'skills' / 'gtnh' / 'verify.py'
PAIRS_HEADER = '--- every subject that cannot act'
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Print each case whose pairs differ from the expected file."""
    cases = sorted((TESTS_DIR / 'review').glob('*.java'))
    failures: list[str] = []
    for case_path in cases:
        expected = case_path.with_suffix('.pairs').read_text(encoding='utf-8').splitlines()
        result = reviewPairs(case_path)
        if result != expected:
            diff = difflib.unified_diff(expected, result, 'expected', 'result', lineterm='')
            failures.append(f'{case_path.name}: the pairs differ from the expected file\n' + '\n'.join(diff))
    for failure in failures:
        print(failure)
    print(f'{len(failures)} of {len(cases)} cases wrong')
    return EXIT_MISMATCH if failures else EXIT_SUCCESS


def reviewPairs(java_path: Path) -> list[str]:
    """Run verify.py --prose-only on one file, and read the list of pairs, with the path cut to the file name.

    Returns:
        The lines of the pair list, or an empty list for `(none)`.
    """
    with tempfile.TemporaryDirectory() as cache_dir:
        command = [
            sys.executable,
            str(VERIFY_PATH),
            str(java_path),
            '--prose-only',
            '--no-fix',
            '--all-sentences',
            '--cache-dir',
            cache_dir,
        ]
        subprocess.run(command, check=False, capture_output=True, text=True)
        lists_path = Path(cache_dir) / 'review-lists.txt'
        lines = lists_path.read_text(encoding='utf-8').splitlines() if lists_path.is_file() else []
    start = next(index for index, line in enumerate(lines) if line.startswith(PAIRS_HEADER)) + 1
    end = next(index for index in range(start, len(lines)) if lines[index].startswith('---'))
    return [line.replace(f'{java_path.parent}/', '') for line in lines[start:end] if line and line != '(none)']


if __name__ == '__main__':
    sys.exit(main())
