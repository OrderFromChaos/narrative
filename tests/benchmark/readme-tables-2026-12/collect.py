"""Copy the results of each finished session of the re-run into this folder.

collect.py writes a line to results/sessions.jsonl for each session folder `~/.cache/narrative-eval/cleanup/readme-*`.
The line has these fields:
- the name of the session folder, the task, and the arm
- the minutes, the cost at list rates, and the exit code
- the measurements of measure.sh
- whether the session called the Skill tool for nar:python

The review.md of a comment-table session goes to reviews/ARM/TASK.md. collect.py skips a session with `smoke` or `dry`
in the name of the session folder.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/collect.py
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
SESSIONS_DIR = Path.home() / '.cache' / 'narrative-eval' / 'cleanup'
NAME = re.compile(r'^readme-(?P<task>P\d+|v5)-(?P<arm>nar|none)(?:-(?P<k>\w+))?$')


def main() -> int:
    rows = []
    for folder in sorted(SESSIONS_DIR.glob('readme-*')):
        name = NAME.match(folder.name)
        if name is None or name['k'] in ('smoke', 'dry') or not (folder / 'summary.json').is_file():
            continue
        summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
        result = summary.get('result') or {}
        measure_lines = [line for line in (folder / 'measure.txt').read_text(encoding='utf-8').splitlines() if line]
        try:
            measure = json.loads(measure_lines[-1])
        except (IndexError, json.JSONDecodeError):
            measure = {'error': '\n'.join(measure_lines[-5:])}
        transcript = (folder / 'transcript.jsonl').read_text(encoding='utf-8', errors='replace')
        rows.append(
            {
                'name': folder.name,
                'task': name['task'],
                'arm': name['arm'],
                'k': name['k'],
                'minutes': summary['minutes'],
                'cost_usd': result.get('total_cost_usd'),
                'exit_code': summary['exit_code'],
                'timed_out': summary['timed_out'],
                'loaded_nar_python': '"skill":"nar:python"' in transcript,
                'measure': measure,
            },
        )
        if name['task'] != 'v5' and (folder / 'review.md').is_file():
            target = HERE / 'reviews' / name['arm'] / f'{name["task"]}.md'
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / 'review.md', target)
    results = HERE / 'results'
    results.mkdir(exist_ok=True)
    (results / 'sessions.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows), encoding='utf-8')
    print(f'{len(rows)} sessions in {results / "sessions.jsonl"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
