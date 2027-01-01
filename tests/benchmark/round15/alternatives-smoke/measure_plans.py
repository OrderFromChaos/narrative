"""Measure the plan of each run of run_all.sh, and write compare.md with the plans of each task one after the other.

The name of a run directory is TASK-ARM. TASK is the name of a prompt file in tasks/. ARM is `baseline` for the plugin
of master, or `rule` for the plugin with the alternatives rule. A suffix such as `-v2` marks a later wording of the
rule. The run directories and compare.md are in ~/.cache/narrative-eval/alternatives-smoke. measure_plans.py prints one
row for each run:

    run                        words  alternatives  weakness comparisons   cost
    failed-only-baseline         479             -                     0   1.28
    failed-only-rule             532             2                     0   1.32

`alternatives` is the count of top-level bullets in the alternatives section, `none weighed` for the line of the rule
for a plan without an alternative, or `-` for a plan without the section. `weakness comparisons` counts the lines of the
weaknesses section with `alternative`, `instead`, or `rather than`. `cost` is the list price of the session in USD.

Usage:
    $ python3 tests/benchmark/round15/alternatives-smoke/measure_plans.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


RUNS_DIR = Path.home() / '.cache' / 'narrative-eval' / 'alternatives-smoke'
COMPARE_PATH = RUNS_DIR / 'compare.md'
TASKS_DIR = Path(__file__).resolve().parent / 'tasks'
NONE_WEIGHED_LINE = "I didn't weigh an alternative."
EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main() -> int:
    run_dirs = sorted(path for path in RUNS_DIR.iterdir() if (path / 'summary.json').is_file())
    print(f'{"run":<26}{"words":>6}{"alternatives":>14}{"weakness comparisons":>22}{"cost":>7}')
    missing = []
    for run_dir in run_dirs:
        plan_path = run_dir / 'plan.md'
        if not plan_path.is_file():
            missing.append(run_dir.name)
            continue
        plan_text = plan_path.read_text(encoding='utf-8')
        alternatives = sectionText(plan_text, 'Alternatives')
        weaknesses = sectionText(plan_text, 'Weaknesses') or ''
        comparisons = sum(
            1 for line in weaknesses.splitlines() if re.search(r'alternative|instead|rather than', line, re.IGNORECASE)
        )
        print(
            f'{run_dir.name:<26}{len(plan_text.split()):>6}{countAlternatives(alternatives):>14}{comparisons:>22}'
            f'{sessionCost(run_dir):>7}',
        )
    writeComparison(run_dirs)
    if missing:
        print(f'no plan.md: {", ".join(missing)}', file=sys.stderr)
        return EXIT_FAILURE
    return EXIT_SUCCESS


def sectionText(plan_text: str, heading: str) -> str | None:
    """Return the lines under the first heading of any level that starts with `heading`. The lines end at the next
    heading or divider. Return None when the plan doesn't have the heading.
    """
    match = re.search(rf'^#+ {heading}[^\n]*\n(.*?)(?=^#|^---|\Z)', plan_text, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else None


def countAlternatives(alternatives: str | None) -> str:
    if alternatives is None:
        return '-'
    if NONE_WEIGHED_LINE in alternatives:
        return 'none weighed'
    return str(sum(1 for line in alternatives.splitlines() if line.startswith(('- ', '* ', '1', '2', '3', '4'))))


def sessionCost(run_dir: Path) -> str:
    summary = json.loads((run_dir / 'summary.json').read_text(encoding='utf-8'))
    result = summary.get('result') or {}
    cost = result.get('total_cost_usd')
    return f'{cost:.2f}' if isinstance(cost, float) else '?'


def writeComparison(run_dirs: list[Path]) -> None:
    parts = ['# Plans of the alternatives smoke test', '']
    for prompt_path in sorted(TASKS_DIR.glob('*.txt')):
        task = prompt_path.stem
        parts += [f'## {task}', '', prompt_path.read_text(encoding='utf-8').strip(), '']
        for run_dir in run_dirs:
            if not run_dir.name.startswith(f'{task}-'):
                continue
            plan_path = run_dir / 'plan.md'
            plan_text = plan_path.read_text(encoding='utf-8') if plan_path.is_file() else '(no plan)'
            demoted = re.sub(r'^(#+) ', r'\1### ', plan_text, flags=re.MULTILINE)
            parts += [f'### {task}, {run_dir.name.removeprefix(f"{task}-")} arm', '', demoted.strip(), '', '---', '']
    COMPARE_PATH.write_text('\n'.join(parts), encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
