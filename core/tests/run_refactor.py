"""Run the list of refactor candidates of verifycore.py on the case files of each language, and compare the list with
the expected file.

The files of each case folder are in one language. `expected.candidates` in the folder is the expected list, with each
path cut to the file name. The modules of each language have the same names, so the script runs a separate process for
each folder, with `--skill-folder` and `--cases`. Build skills/ with build_skills.py first.

    $ ~/.local/share/narrative/lintenv/bin/python core/tests/run_refactor.py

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
# the skill folder of each case folder
CASES = {
    REPO_DIR / 'lang' / 'python' / 'tests' / 'refactor': REPO_DIR / 'skills' / 'python',
    REPO_DIR / 'lang' / 'java' / 'tests' / 'refactor': REPO_DIR / 'skills' / 'gtnh',
    REPO_DIR / 'core' / 'tests' / 'refactor': REPO_DIR / 'skills' / 'core',
}
EXPECTED_NAME = 'expected.candidates'
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Print each case folder whose list differs from the expected file, or the list of one folder with --cases."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--skill-folder', type=Path, help='list the candidates with the modules of this skill folder')
    parser.add_argument('--cases', type=Path, help='with --skill-folder, the case folder to list')
    args = parser.parse_args()
    if args.skill_folder is not None:
        print(*listCandidates(args.skill_folder, args.cases), sep='\n')
        return EXIT_SUCCESS

    failures: list[str] = []
    for cases, skill_folder in CASES.items():
        command = [sys.executable, str(Path(__file__).resolve()), '--skill-folder', str(skill_folder)]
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


def listCandidates(skill_folder: Path, cases: Path) -> list[str]:
    """List the refactor candidates of each source file of `cases` with the verifycore.py of `skill_folder`.

    Returns:
        The lines of the list, with each path cut to the file name.
    """
    sys.path.insert(0, str(skill_folder))
    verifycore = importlib.import_module('verifycore')
    codeprose = importlib.import_module('codeprose')
    sources = sorted(path for pattern in codeprose.GIT_PATTERNS for path in cases.glob(pattern))
    with tempfile.TemporaryDirectory() as cache_dir:
        run = verifycore.VerifyRun(
            paths=(cases,),
            sources=tuple(sources),
            pages=(),
            changed=None,
            cache_dir=Path(cache_dir),
            python=Path(sys.executable),
            since=None,
            all_sentences=False,
            from_sentence=1,
            base=None,
            triage=(),
            page_command=(),
        )
        listed: list[str] = verifycore.listRefactorCandidates(run)
    return [line.replace(f'{cases}/', '') for line in listed]


if __name__ == '__main__':
    sys.exit(main())
