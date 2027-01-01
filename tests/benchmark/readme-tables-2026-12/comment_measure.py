"""Measure the package of one comment-table session: the `#` comment blocks for review, and the code lines.

The copy of a session has the TASK.md and the fixture/ of the task. The package is the folder of the copy that the agent
made, or for P10 and P20 the package of fixture/ that the change request names. cycles/review.py writes the comment
blocks of the package to review.md beside the copy, in the format that claudish_table.py reads. For P10 and P20,
review.md has only the blocks that the package of the task folder doesn't have. review.py wrote cycle14_review.md and
cycle15_review.md by the same rule. The JSON line on stdout has the package and the code lines of the package.
`classifyLines()` of tests/experiment/length/measure.py counts the code lines. For P10 and P20, `base_code_lines` has
the code lines of the package of the task folder.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/comment_measure.py P1 \\
        ~/.cache/narrative-eval/cleanup/readme-P1-nar/repo
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
TASKS_DIR = REPO_ROOT / 'tests' / 'benchmark' / 'round10' / 'tasks'
REVIEW_SCRIPT = REPO_ROOT / 'tests' / 'benchmark' / 'round10' / 'cycles' / 'review.py'
# the package of fixture/ that the agent changes for each change request
CHANGED_PACKAGES = {'P10': 'midi_report', 'P20': 'snapshot_pruner'}
NOT_PACKAGES = {'fixture', 'tests', 'test', '.git', '__pycache__', '.venv', '.narrative_cache', '.mypy_cache'}


def main() -> int:
    task, copy = sys.argv[1], Path(sys.argv[2]).resolve()
    if task in CHANGED_PACKAGES:
        package = copy / 'fixture' / CHANGED_PACKAGES[task]
        base = TASKS_DIR / task / 'fixture' / CHANGED_PACKAGES[task]
        run_argument = f'{package}::{base}'
    else:
        package = newPackage(copy)
        base = None
        run_argument = str(package)
    review_path = copy.parent / 'review.md'
    blocks = subprocess.run(
        [sys.executable, str(REVIEW_SCRIPT), str(review_path), run_argument],
        capture_output=True,
        text=True,
        check=True,
    )
    result = {
        'task': task,
        'package': str(package.relative_to(copy)),
        'blocks': int(blocks.stdout.strip()),
        'code_lines': codeLines(package),
        'base_code_lines': codeLines(base) if base is not None else None,
    }
    print(json.dumps(result))
    return 0


def newPackage(copy: Path) -> Path:
    """Return the folder of the copy with an `__init__.py` or a `__main__.py`, the package that the agent wrote.

    Raises:
        SystemExit: The copy doesn't have one such folder.
    """
    candidates = [
        folder
        for folder in sorted(copy.iterdir())
        if folder.is_dir()
        and folder.name not in NOT_PACKAGES
        and ((folder / '__init__.py').is_file() or (folder / '__main__.py').is_file())
    ]
    if len(candidates) != 1:
        names = ', '.join(folder.name for folder in candidates)
        raise SystemExit(
            f'comment_measure.py: {copy} has {len(candidates)} package folders ({names}), and the task has one',
        )
    return candidates[0]


def codeLines(package: Path) -> int:
    measure_path = REPO_ROOT / 'tests' / 'experiment' / 'length' / 'measure.py'
    spec = importlib.util.spec_from_file_location('length_measure', measure_path)
    if spec is None or spec.loader is None:
        raise SystemExit('comment_measure.py: cannot import tests/experiment/length/measure.py')
    length = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(length)
    sources = [path for path in package.rglob('*.py') if '__pycache__' not in path.parts]
    return sum(length.classifyLines(path.read_text(encoding='utf-8'))['code'] for path in sources)


if __name__ == '__main__':
    sys.exit(main())
