"""Check that codeprose.py and codeshape.py of each skill folder have the interface of verifycore.py.

For each folder of skills/ with a verifycore.py, the script imports the folder's verifycore.py in a separate process,
and fails on each name of `CommentReader` or `ShapeReader` that the folder's codeprose.py or codeshape.py doesn't have.
Then `mypy --strict` checks verifycore.py in the folder, so a function with the wrong signature fails too. Build skills/
with build_skills.py first.

Run the script with the interpreter of the lint venv, which has mypy:
    $ ~/.local/share/narrative/lintenv/bin/python core/tests/run_interface.py

Exit codes:
    0  each language has the interface
    1  a language misses a name, or a function has the wrong signature
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path


SKILLS_DIR = Path(__file__).resolve().parents[2] / 'skills'
# prints each missing name, and exits 1 when codeprose isn't a CommentReader or codeshape isn't a ShapeReader
PROBE = (
    'import sys, codeprose, codeshape, verifycore\n'
    'print(*verifycore.findMissingInterface(), sep="\\n")\n'
    'sys.exit(not (isinstance(codeprose, verifycore.CommentReader) and isinstance(codeshape, verifycore.ShapeReader)))'
)
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Print each skill folder that fails the probe or mypy --strict."""
    folders = sorted(path.parent for path in SKILLS_DIR.glob('*/verifycore.py'))
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as mypy_cache:
        for folder in folders:
            probe = [sys.executable, '-c', PROBE]
            probed = subprocess.run(probe, cwd=folder, capture_output=True, text=True, check=False)
            if probed.returncode != 0 or probed.stdout.strip():
                failures.append(f'{folder.name}: names missing\n{probed.stdout}{probed.stderr}')
            mypy = [
                *(sys.executable, '-m', 'mypy', '--strict', '--follow-imports=silent', '--no-error-summary'),
                *('--cache-dir', mypy_cache, 'verifycore.py'),
            ]
            typed = subprocess.run(mypy, cwd=folder, capture_output=True, text=True, check=False)
            if typed.returncode != 0:
                failures.append(f'{folder.name}: mypy --strict\n{typed.stdout}{typed.stderr}')
    for failure in failures:
        print(failure)
    print(f'{len(failures)} problems over {len(folders)} skill folders')
    return EXIT_MISMATCH if failures else EXIT_SUCCESS


if __name__ == '__main__':
    sys.exit(main())
