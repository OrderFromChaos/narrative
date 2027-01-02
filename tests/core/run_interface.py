"""Check that the tools of each language have the interface of verifycore.py.

For each folder of lang/ with a check.py, the script imports verifycore.py and check.py in a separate process, and fails
on each name of `LanguageCheck`, `CommentReader`, `ShapeReader` or `NameReader` that check.py, codeprose.py,
codeshape.py or codenames.py of the language doesn't have. The script imports the modules twice: with the interpreter of
the lint venv, and with the python3 on PATH, which runs verify.py in the command of each skill. A module that imports a
package of the lint venv at the top, such as tree-sitter, fails the second import. Then `mypy --strict` checks the
modules, so a function with the wrong signature fails too.

Run the script with the interpreter of the lint venv, which has mypy:
    $ ~/.local/share/narrative/lintenv/bin/python tests/core/run_interface.py

Exit codes:
    0  each language has the interface
    1  a language misses a name, or a function has the wrong signature
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CORE_TOOLS = ROOT / 'core' / 'tools'
# prints each missing name, and exits 1 when codeprose isn't a CommentReader, codeshape isn't a ShapeReader, or
# codenames isn't a NameReader
PROBE = (
    'import sys, check, codenames, codeprose, codeshape, verifycore\n'
    'print(*verifycore.findMissingInterface(check), sep="\\n")\n'
    'readers = [(codeprose, verifycore.CommentReader), (codeshape, verifycore.ShapeReader),'
    ' (codenames, verifycore.NameReader)]\n'
    'sys.exit(not all(isinstance(module, protocol) for module, protocol in readers))'
)
# mypy checks each module against the protocol in the assignment
TYPED_CHECK = """
import check, codenames, codeprose, codeshape, verifycore

language_check: verifycore.LanguageCheck = check
comment_reader: verifycore.CommentReader = codeprose
shape_reader: verifycore.ShapeReader = codeshape
name_reader: verifycore.NameReader = codenames
"""
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Print each language that fails the probe or mypy --strict."""
    folders = sorted(path.parent for path in ROOT.glob('lang/*/tools/check.py'))
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as mypy_cache:
        for folder in folders:
            language = folder.parent.name
            search_path = os.pathsep.join([str(folder), str(CORE_TOOLS)])
            environment = {**os.environ, 'PYTHONPATH': search_path, 'MYPYPATH': search_path}
            for interpreter in (sys.executable, shutil.which('python3') or 'python3'):
                probe = [interpreter, '-s', '-c', PROBE]
                probed = subprocess.run(probe, env=environment, capture_output=True, text=True, check=False)
                if probed.returncode != 0 or probed.stdout.strip():
                    failures.append(f'{language}: names missing under {interpreter}\n{probed.stdout}{probed.stderr}')
            mypy = [
                *(sys.executable, '-m', 'mypy', '--strict', '--follow-imports=silent', '--no-error-summary'),
                *('--cache-dir', str(Path(mypy_cache) / language), '-c', TYPED_CHECK, '--no-warn-unused-ignores'),
            ]
            typed = subprocess.run(mypy, env=environment, capture_output=True, text=True, check=False)
            if typed.returncode != 0:
                failures.append(f'{language}: mypy --strict\n{typed.stdout}{typed.stderr}')
    for failure in failures:
        print(failure)
    print(f'{len(failures)} problems over {len(folders)} languages')
    return EXIT_MISMATCH if failures else EXIT_SUCCESS


if __name__ == '__main__':
    sys.exit(main())
