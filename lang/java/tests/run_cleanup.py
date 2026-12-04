"""Check verify.py --cleanup of nar:gtnh on a temporary git repository with one Java file, with no Gradle run.

Each step edits the committed file, runs `verify.py --prose-only --cleanup --cleanup-base HEAD`, reads cleanup.json, and
restores the file. The steps:
1. Before an edit, `changed` and `code_changed` are empty, and the output doesn't have the line on the same code.
2. After an edit of a comment, `changed` has the file, `code_changed` is empty, and the output has the line on the same
   code.
3. After an edit of the code, `changed` and `code_changed` have the file.
4. After an edit of a string, `changed` has the file, and `code_changed` is empty.

Run the script with the interpreter of the lint venv, because verify.py runs the prose checks with spaCy from that venv:
    $ ~/.local/share/narrative/lintenv/bin/python lang/java/tests/run_cleanup.py

Exit codes:
    0  every step gave its expected output
    1  at least one step did not
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


VERIFY_PATH = Path(__file__).resolve().parents[3] / 'skills' / 'gtnh' / 'verify.py'
JAVA_NAME = 'Plan.java'
SOURCE = (
    'package plan;\n'
    '\n'
    '/** The plans of the machines. */\n'
    'public class Plan {\n'
    '\n'
    '    // the number of machines in the plan\n'
    '    private int machines;\n'
    '\n'
    '    String describe() {\n'
    '        return "machines: " + machines;\n'
    '    }\n'
    '}\n'
)
SAME_CODE_LINE = 'The code is the same as at the base.'
# each step: the name, the text to replace, the replacement, and whether the code changes
STEPS = (
    ('no edit', '', '', False),
    ('comment edit', '// the number of machines in the plan', '// the count of the machines of the plan', False),
    ('code edit', 'private int machines;', 'private long machines;', True),
    ('string edit', '"machines: "', '"machine count: "', False),
)
EXIT_SUCCESS = 0
EXIT_MISMATCH = 1


def main() -> int:
    """Run each step in a temporary repository, then print each step whose cleanup.json or output is wrong."""
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as repo_name, tempfile.TemporaryDirectory() as cache_name:
        repo_dir = Path(repo_name)
        java_path = repo_dir / JAVA_NAME
        java_path.write_text(SOURCE, encoding='utf-8')
        git(repo_dir, 'init', '--quiet')
        git(repo_dir, 'add', JAVA_NAME)
        identity = ['-c', 'user.name=test', '-c', 'user.email=test@example.invalid']
        git(repo_dir, *identity, 'commit', '--quiet', '-m', 'base')

        for name, before, after, code_changes in STEPS:
            java_path.write_text(SOURCE.replace(before, after), encoding='utf-8')
            command = [
                *(sys.executable, str(VERIFY_PATH), JAVA_NAME, '--prose-only', '--no-fix'),
                *('--cleanup', '--cleanup-base', 'HEAD', '--cache-dir', cache_name),
            ]
            completed = subprocess.run(command, cwd=repo_dir, capture_output=True, text=True, check=False)
            git(repo_dir, 'checkout', '--quiet', '--', JAVA_NAME)
            output = completed.stdout + completed.stderr
            cleanup_path = Path(cache_name) / 'cleanup.json'
            if not cleanup_path.is_file():
                failures.append(f'{name}: no cleanup.json\n{output}')
                continue

            record = json.loads(cleanup_path.read_text(encoding='utf-8'))
            cleanup_path.unlink()
            changed = [JAVA_NAME] if before else []
            if record['changed'] != changed or record['code_changed'] != ([JAVA_NAME] if code_changes else []):
                found = f'changed is {record["changed"]}, code_changed is {record["code_changed"]}'
                failures.append(f'{name}: {found}\n{output}')
            if (SAME_CODE_LINE in output) != (bool(changed) and not code_changes):
                failures.append(f'{name}: the line on the same code is wrong\n{output}')
    for failure in failures:
        print(failure)
    print(f'{len(failures)} of {len(STEPS)} steps wrong')
    return EXIT_MISMATCH if failures else EXIT_SUCCESS


def git(repo_dir: Path, *arguments: str) -> None:
    subprocess.run(['git', *arguments], cwd=repo_dir, check=True)


if __name__ == '__main__':
    sys.exit(main())
