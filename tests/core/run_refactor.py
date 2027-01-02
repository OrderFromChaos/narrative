"""Run the list of refactor candidates of verifycore.py on the case files of each language, and compare the list with
the expected file.

The files of each case folder are in one language. `expected.candidates` in the folder is the expected list, with each
path cut to the file name. The modules of each language have the same names, so the script runs a separate process for
each folder, with `--language` and `--cases`.

    $ ~/.local/share/narrative/lintenv/bin/python tests/core/run_refactor.py

Exit codes:
    0  each folder gave its expected list
    1  at least one folder did not
"""

from __future__ import annotations

import argparse
import difflib
import importlib
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_DIR = Path(__file__).resolve().parents[2]
# the folder in lang/ of each case folder
CASES = {
    REPO_DIR / 'tests' / 'python' / 'refactor': 'python',
    REPO_DIR / 'tests' / 'java' / 'refactor': 'java',
    REPO_DIR / 'tests' / 'core' / 'refactor': 'other',
}
EXPECTED_NAME = 'expected.candidates'
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Print each case folder whose list differs from the expected file, or the list of one folder with --cases."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--language', help='list the candidates with the modules of this language')
    parser.add_argument('--cases', type=Path, help='with --language, the case folder to list')
    args = parser.parse_args()
    if args.language is not None:
        print(*listCandidates(args.language, args.cases), sep='\n')
        return EXIT_SUCCESS

    failures: list[str] = []
    for cases, language in CASES.items():
        command = [sys.executable, str(Path(__file__).resolve()), '--language', language]
        command.extend(['--cases', str(cases)])
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        result = completed.stdout.splitlines()
        expected = (cases / EXPECTED_NAME).read_text(encoding='utf-8').splitlines()
        if completed.returncode != 0 or result != expected:
            diff = difflib.unified_diff(expected, result, 'expected', 'result', lineterm='')
            failures.append(f'{cases.relative_to(REPO_DIR)}: the list differs\n' + '\n'.join(diff) + completed.stderr)
    for failure in failures:
        print(failure)
    print(f'{len(failures)} of {len(CASES)} case folders wrong')
    return EXIT_MISMATCH if failures else EXIT_SUCCESS


def listCandidates(language: str, cases: Path) -> list[str]:
    """List the refactor candidates of each source file of `cases` with the modules of one language.

    Returns:
        The lines of the list, with each path cut to the file name.
    """
    sys.path[:0] = [str(REPO_DIR / 'lang' / language / 'tools'), str(REPO_DIR / 'core' / 'tools')]
    verifycore = importlib.import_module('verifycore')
    codeprose = importlib.import_module('codeprose')
    sources = sorted(path for pattern in codeprose.GIT_PATTERNS for path in cases.glob(pattern))
    with tempfile.TemporaryDirectory() as cache_dir:
        run = verifycore.VerifyRun(
            roots=(cases,),
            sources=tuple(sources),
            pages=(),
            changed=None,
            cache_dir=Path(cache_dir),
            python=Path(sys.executable),
            since=None,
            all_sentences=False,
            from_sentence=1,
            base=None,
        )
        listed: list[str] = verifycore.listRefactorCandidates(run)
    return [line.replace(f'{cases}/', '') for line in listed]


if __name__ == '__main__':
    sys.exit(main())
