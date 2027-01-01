"""Compute the V5 code table of the re-run from results/sessions.jsonl and results/august_rescore.jsonl.

For each count, the table has the mean of the sessions of each arm with a 95% t-interval, and the value of each session.
Format and the non-UTF-8 traceback are shares of sessions. Each share has a Wilson interval. The difference of the mean
code lines of the two arms has Welch's 95% interval. results/v5_table.md has the tables.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/v5_table.py
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
COUNTS = ('modules', 'lines', 'code_lines', 'ruff', 'pylint', 'mypy', 'checks', 'conformance_passed', 'report_keys')
# the 97.5th percentile of Student's t for 1 to 10 degrees of freedom
T_975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228}
Z = 1.96
ARM_LABELS = {'none': 'V5 `base` (no skill)', 'nar': 'V5 `full` (/narrative)'}


def main() -> int:
    sessions = [json.loads(line) for line in (RESULTS / 'sessions.jsonl').read_text(encoding='utf-8').splitlines()]
    by_arm = {arm: [s['measure'] for s in sessions if s['task'] == 'v5' and s['arm'] == arm] for arm in ARM_LABELS}
    august = [json.loads(line) for line in (RESULTS / 'august_rescore.jsonl').read_text(encoding='utf-8').splitlines()]
    out = ['| | n | ' + ' | '.join(COUNTS) + ' | format ok | non-UTF-8 traceback |']
    out.append('|---|---:|' + '---:|' * (len(COUNTS) + 2))
    for arm, measures in by_arm.items():
        if not measures:
            continue
        cells = [meanCell([m[count] for m in measures]) for count in COUNTS]
        cells.append(shareCell(sum(m['format_clean'] for m in measures), len(measures)))
        cells.append(shareCell(sum(m['non_utf8_traceback'] for m in measures), len(measures)))
        out.append(f'| {ARM_LABELS[arm]} | {len(measures)} | ' + ' | '.join(cells) + ' |')
    for measure in august:
        arm = 'base' if measure['arm'].endswith('base') else 'full'
        cells = [str(measure[count]) for count in COUNTS]
        cells += ['ok' if measure['format_clean'] else 'FAIL', 'yes' if measure['non_utf8_traceback'] else 'no']
        out.append(f"| August `{arm}`, today's tools | 1 | " + ' | '.join(cells) + ' |')
    out += ['', '## Each session', '', '| arm | ' + ' | '.join(COUNTS) + ' | format ok | non-UTF-8 traceback |']
    out.append('|---|' + '---:|' * (len(COUNTS) + 2))
    for arm, measures in by_arm.items():
        for m in measures:
            cells = [str(m[count]) for count in COUNTS]
            cells += ['ok' if m['format_clean'] else 'FAIL', 'yes' if m['non_utf8_traceback'] else 'no']
            out.append(f'| {arm} | ' + ' | '.join(cells) + ' |')
    if all(len(measures) > 1 for measures in by_arm.values()):
        nar_lines = [m['code_lines'] for m in by_arm['nar']]
        none_lines = [m['code_lines'] for m in by_arm['none']]
        low, high, difference = welch(nar_lines, none_lines)
        ratio = statistics.mean(nar_lines) / statistics.mean(none_lines)
        out += [
            '',
            f'Code lines, `full` − `base`: {difference:+.0f} [{low:+.0f}, {high:+.0f}] (Welch, 95%). '
            f'Ratio of the means: {ratio:.2f}.',
        ]
    markdown = '\n'.join(out) + '\n'
    (RESULTS / 'v5_table.md').write_text(markdown, encoding='utf-8')
    print(markdown)
    return 0


def meanCell(raw_values: list[float | None]) -> str:
    """Return the mean and the 95% t-interval, or the value when each session has the same value.

    A session without the value, such as a session whose program didn't write a JSON report, is left out. The cell then
    ends in the count of sessions with the value.
    """
    values = [value for value in raw_values if value is not None]
    if not values:
        return 'none found'
    missing = f' (n={len(values)})' if len(values) < len(raw_values) else ''
    if len(set(values)) == 1:
        return f'{values[0]}{missing}'
    mean = statistics.mean(values)
    half = T_975[len(values) - 1] * statistics.stdev(values) / math.sqrt(len(values))
    return f'{mean:.1f} [{max(0.0, mean - half):.1f}, {mean + half:.1f}]{missing}'


def shareCell(hits: int, total: int) -> str:
    share = hits / total
    centre = (share + Z**2 / (2 * total)) / (1 + Z**2 / total)
    half = Z * math.sqrt(share * (1 - share) / total + Z**2 / (4 * total**2)) / (1 + Z**2 / total)
    return f'{hits}/{total} [{max(0.0, centre - half) * 100:.0f}%, {min(1.0, centre + half) * 100:.0f}%]'


def welch(first: list[float], second: list[float]) -> tuple[float, float, float]:
    """Return Welch's 95% interval on mean(first) − mean(second), and the difference."""
    var_first = statistics.variance(first) / len(first)
    var_second = statistics.variance(second) / len(second)
    difference = statistics.mean(first) - statistics.mean(second)
    freedom = (var_first + var_second) ** 2 / (var_first**2 / (len(first) - 1) + var_second**2 / (len(second) - 1))
    t = T_975[max(1, min(10, math.floor(freedom)))]
    half = t * math.sqrt(var_first + var_second)
    return (difference - half, difference + half, difference)


if __name__ == '__main__':
    sys.exit(main())
