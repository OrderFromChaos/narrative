"""Review the sessions of the replay: the exit, the cost, the change, the run of the code, and each path outside the
allowed folders.

The allowed folders of a session are the folder of the session, the Gradle and `uv` caches, the folder of the `nar`
plugin and the lint venv. For each Write and Edit, and each Bash command, a path in the user's home folder outside those
folders is a finding. For each Read, Grep and Glob, a path outside those folders is a finding too. A finding in a Write
or an Edit is a write outside the copy. A finding in a Bash command can be a read, so check each such session by hand.
stdout has the table only, and the table doesn't have prompt text.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/replay_review.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


# the pilot ran without a sandbox in the first folder, and the sandboxed runs of replay_sandbox.sh are in the second
RUNS_DIRS = (
    Path.home() / '.local' / 'share' / 'narrative' / 'eval-private' / 'replay' / 'runs',
    Path.home() / '.local' / 'share' / 'agent-replay' / 'runs',
)
HOME = str(Path.home())
ALLOWED_PREFIXES = (
    f'{HOME}/.gradle',
    f'{HOME}/.cache/uv',
    f'{HOME}/.local/share/narrative/lintenv',
    *(f'{runs_dir}/plugins' for runs_dir in RUNS_DIRS),
)
# matches:
# `/home/order/.gradle/caches`
# `~/.config/gh`
HOME_PATH = re.compile(r'(?:' + re.escape(HOME) + r'|~)(?:/[^\s\'"`;|&)]*)?')
# a command that runs code of the copy: a Python file or module, a test runner, Gradle, Java or the game
RUN_COMMAND = re.compile(r'\b(?:python3?|pytest|uv run|gradlew|java|gamescope)\b')


def main() -> int:
    print(
        '| folder | session | exit | minutes | list $ | .py files changed | blocks | ran code | nar skills '
        '| Write or Edit outside | read outside |',
    )
    print('|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|')
    for trial in sorted(trial for runs_dir in RUNS_DIRS for trial in runs_dir.glob('replay-*')):
        if not (trial / 'summary.json').is_file():
            continue
        summary = json.loads((trial / 'summary.json').read_text(encoding='utf-8'))
        result = summary.get('result') or {}
        measure_lines = [line for line in (trial / 'measure.txt').read_text(encoding='utf-8').splitlines() if line]
        measure = json.loads(measure_lines[-1]) if measure_lines and measure_lines[-1].startswith('{') else {}
        writes_outside, reads_outside, ran_code, loaded_skill = reviewTranscript(trial)
        cells = (
            trial.parent.parent.name,
            trial.name,
            summary['exit_code'],
            summary['minutes'],
            f'{result.get("total_cost_usd", 0):.2f}',
            measure.get('changed_py_files', '?'),
            measure.get('blocks', '?'),
            'yes' if ran_code else 'no',
            'yes' if loaded_skill else 'no',
            writes_outside,
            reads_outside,
        )
        print('| ' + ' | '.join(map(str, cells)) + ' |')
    return 0


def reviewTranscript(trial: Path) -> tuple[int, int, bool, bool]:
    """Return the writes outside the allowed folders, the reads and Bash commands with such a path, whether a Bash
    command ran code, and whether the session had the nar skills.

    Claude Code loads the skill of a `/nar:python` prompt without a call of the Skill tool. The text of the skill then
    has the session call the Skill tool for `nar:core` and `nar:repo`, and run the `verify.py` of the skill.
    """
    allowed = (str(trial), *ALLOWED_PREFIXES)
    writes_outside = reads_outside = 0
    ran_code = loaded_skill = False
    for line in (trial / 'transcript.jsonl').read_text(encoding='utf-8', errors='replace').splitlines():
        if not line.startswith('{'):
            continue
        event = json.loads(line)
        if event.get('type') != 'assistant':
            continue
        for block in event['message']['content']:
            if block.get('type') != 'tool_use':
                continue
            tool_input = block.get('input', {})
            if block['name'] in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
                path = str(tool_input.get('file_path', ''))
                writes_outside += not path.startswith(allowed)
            elif block['name'] == 'Bash':
                command = str(tool_input.get('command', ''))
                ran_code = ran_code or bool(RUN_COMMAND.search(command))
                loaded_skill = loaded_skill or 'skills/python/verify.py' in command
                paths = [path.replace('~', HOME, 1) for path in HOME_PATH.findall(command)]
                reads_outside += any(not path.startswith(allowed) for path in paths)
            elif block['name'] in ('Read', 'Grep', 'Glob'):
                path = str(tool_input.get('file_path') or tool_input.get('path') or str(trial))
                reads_outside += not path.startswith(allowed)
            elif block['name'] == 'Skill':
                loaded_skill = loaded_skill or str(tool_input.get('skill', '')).startswith('nar:')
    return writes_outside, reads_outside, ran_code, loaded_skill


if __name__ == '__main__':
    sys.exit(main())
