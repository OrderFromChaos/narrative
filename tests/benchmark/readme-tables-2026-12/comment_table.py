"""Compute each row of the Claudish table of README.md and each new row in each column of the re-run.

The table has these columns:
- `published`: the no-skill column of README.md, 2,962 blocks from the user's sessions before 2026-10-01. The column has
  a value only for the rows of README.md.
- `none` and `nar`: the sessions of the re-run without a plugin and with the nar plugin of master, from reviews/.
- `human`: the comment blocks of the CPython stdlib, mypy, pylint and astroid, by `humanBlocks()` of claudish_table.py.

A rate is the percentage of blocks with at least one match. The rate pools the blocks of the tasks of the column. One
agent often writes one form in many blocks of one package, so the 95% interval of a rate of a session column is the
wider of two intervals: the bootstrap interval of 10,000 draws of the tasks of the column with replacement, and the
Wilson interval of claudish_table.py. The bootstrap interval of a median or a p90 stands alone. The human column has the
Wilson interval. results/comment_table.md has the tables, and results/comment_table.json has each value.

The human blocks come from the stdlib of the Python that runs the script, so run the script with the python3 that
computed the human column of README.md (3.14). detect.py runs in the lint venv.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/comment_table.py
"""

from __future__ import annotations

import dataclasses
import functools
import hashlib
import importlib
import io
import json
import random
import re
import subprocess
import sys
import sysconfig
import tokenize
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
CYCLES_DIR = REPO_ROOT / 'tests' / 'benchmark' / 'round10' / 'cycles'
sys.path.insert(0, str(CYCLES_DIR))
claudish_table = importlib.import_module('claudish_table')


LINT_PYTHON = Path.home() / '.local' / 'share' / 'narrative' / 'lintenv' / 'bin' / 'python'
CACHE_DIR = Path.home() / '.cache' / 'narrative-eval' / 'readme-tables'
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_SEED = 'readme-tables-2026-12'
HELD_OUT_FIRST = 11
# matches:
# `retries: three times`
# rejects:
# `TODO: cut`
# `matches: `18``
COLON_JOIN = re.compile(r'\b(?!(?:TODO|NOTE|FIXME|XXX|HACK)\b)[A-Za-z_]\w*:\s+[A-Za-z]')
# the label of each new row, and the mark of the row on a block: a code of detect.py, or `colon`
NEW_ROWS = (
    ('free modifier', 'free-modifier'),
    ('`it` or `its` after two singular nouns (`NAR022`)', 'NAR022'),
    ('clause joined by `as` or `, where` (`NAR021`)', 'NAR021'),
    ('`no`, `nothing` or `none` on a subject or an object (`NAR025`)', 'NAR025'),
    ('condition as a phrase before a comma (`NAR026`)', 'NAR026'),
    ("negated verb: `not`, `n't` or `never` on a verb", 'negated-verb'),
    ('sentence without a verb (`NAR029`)', 'NAR029'),
    ('agent verb on a subject that cannot act, e.g. `the parser knows`, `the dict holds` (`NAR017`)', 'NAR017'),
    ('passive voice, e.g. `is parsed`, `was built`', 'passive'),
    ('clause joined by a colon', 'colon'),
)
# rows of claudish_table.py with the name of a kind of fault, and a regex for a short list of words of that kind. A
# reader takes such a row for the rate of the whole kind
WORD_LIST_ROWS = frozenset(
    {
        'agentive verb: finds, knows, wants, sees, asks, decides, owns',
        'container verb, tagged as a verb: holds, carries, lives, keeps, names, states',
        'intensifier: genuine, real, actually, really, truly',
        'article before a backticked identifier',
        'passive (`is`/`are`/`was`/`be` + `-ed`)',
        'changelog: now, no longer, used to, the old',
        'hedge: usually, likely, probably, might, seems',
    },
)
SESSION_COLUMNS = ('none', 'nar')
PAGE_COLUMNS = ('published', 'none', 'nar', 'human')
QUANTILES = (('median words', 0.5), ('p90 words', 0.9))


def main() -> int:
    blocks_by_column = {
        'none': sessionBlocks('none'),
        'nar': sessionBlocks('nar'),
        'human': humanBlocks(),
    }
    rows = rowNames()
    columns = {'published': publishedColumn()}
    for name, blocks in blocks_by_column.items():
        if blocks:
            markRows(name, blocks)
            columns[name] = summariseColumn(blocks, rows, bootstrap=name in SESSION_COLUMNS)
        else:
            columns[name] = Column(blocks=0, tasks=0)
    code_lines = codeLinesRow()
    results = HERE / 'results'
    results.mkdir(exist_ok=True)
    saved = {
        'columns': {name: dataclasses.asdict(column) for name, column in columns.items()},
        'code_lines': dataclasses.asdict(code_lines) if code_lines else None,
    }
    (results / 'comment_table.json').write_text(json.dumps(saved, indent=1) + '\n', encoding='utf-8')
    markdown = renderTables(columns, rows, code_lines)
    (results / 'comment_table.md').write_text(markdown, encoding='utf-8')
    print(markdown)
    return 0


def sessionBlocks(arm: str) -> list[Block]:
    blocks: list[Block] = []
    paths = sorted((HERE / 'reviews' / arm).glob('P*.md'), key=lambda path: int(path.stem[1:]))
    for path in paths:
        blocks += reviewBlocks(path.read_text(encoding='utf-8'), path.stem)
    return blocks


def reviewBlocks(review: str, task: str) -> list[Block]:
    """Read the blocks of a review file of cycles/review.py by the rule of `recentBlocks()` of claudish_table.py.

    In a review file, each line of a block starts with `>>`. The line below a block is the first line after the block
    that isn't blank or a comment.
    """
    blocks: list[Block] = []
    for item in re.split(r'\n### ', review)[1:]:
        code = re.search(r'```python\n(.*?)```', item, re.S)
        if code is None:
            continue
        numbered = code.group(1).splitlines()
        marked = [line[8:] for line in numbered if line.startswith('>>')]
        texts = [line.split('#', 1)[1].strip() for line in marked if '#' in line]
        if not ' '.join(texts):
            continue
        last = max(index for index, line in enumerate(numbered) if line.startswith('>>'))
        following = (line[8:] for line in numbered[last + 1 :])
        below = next((line for line in following if line.strip() and not line.lstrip().startswith('#')), '')
        eol = len(marked) == 1 and not marked[0].lstrip().startswith('#')
        blocks.append(Block(task, texts, eol=eol, below=below))
    return blocks


def humanBlocks() -> list[Block]:
    """Read the comment blocks of the human code by the rules of `humanBlocks()` of claudish_table.py.

    Raises:
        SystemExit: The blocks differ from the blocks of `humanBlocks()`.
    """
    stdlib = Path(sysconfig.get_paths()['stdlib'])
    skipped = {'encodings', 'idlelib', 'site-packages', 'test', 'tests'}
    files = [path for path in stdlib.rglob('*.py') if not skipped & set(path.relative_to(stdlib).parts)]
    for package in ('mypy', 'pylint', 'astroid'):
        files += list((claudish_table.SITE / package).rglob('*.py'))
    blocks: list[Block] = []
    for path in files:
        try:
            blocks += sourceBlocks(path.read_text(encoding='utf-8'), path.name)
        except (UnicodeDecodeError, SyntaxError, tokenize.TokenError, IndentationError):
            continue
    published = claudish_table.humanBlocks()
    if [block.text for block in blocks] != published:
        raise SystemExit(f'comment_table.py: the human blocks differ from the {len(published)} of claudish_table.py')
    return blocks


def sourceBlocks(source: str, task: str) -> list[Block]:
    """Group the comments of a source file by the rule of `commentBlocks()` of claudish_table.py."""
    lines = source.splitlines()
    blocks: list[Block] = []
    last_lines: list[int] = []
    previous_full_line = -2
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT or claudish_table.PRAGMA.match(token.string):
            continue
        text = token.string.lstrip('#').strip()
        if claudish_table.DIVIDER.match(token.string) or not text:
            continue
        full_line = token.line[: token.start[1]].strip() == ''
        if full_line and blocks and previous_full_line == token.start[0] - 1 and not blocks[-1].eol:
            blocks[-1].lines.append(text)
            last_lines[-1] = token.start[0]
        else:
            blocks.append(Block(task, [text], eol=not full_line, below=''))
            last_lines.append(token.start[0])
        previous_full_line = token.start[0] if full_line else -2
    for block, last_line in zip(blocks, last_lines, strict=True):
        if not block.eol:
            below = (line for line in lines[last_line:] if line.strip() and not line.lstrip().startswith('#'))
            block.below = next(below, '')
    return blocks


def markRows(column: str, blocks: list[Block]) -> None:
    """Set the mark of each row on each block: the regex rows of claudish_table.py, then the codes of detect.py."""
    texts = [block.text for block in blocks]
    for label, pattern in claudish_table.FEATURES:
        flags = 0 if label in claudish_table.CASE_SENSITIVE else re.IGNORECASE
        matcher = re.compile(pattern, flags)
        hits = [bool(matcher.search(text)) for text in texts]
        if label in claudish_table.VERB_ONLY:
            hits = verbHits(texts, hits, claudish_table.VERB_ONLY[label])
        for block, hit in zip(blocks, hits, strict=True):
            block.marks[label] = hit
    for block in blocks:
        block.marks['more than one sentence'] = claudish_table.sentenceCount(block.text) > 1
        block.marks['colon'] = bool(COLON_JOIN.search(block.text))
    for block, codes in zip(blocks, detectedCodes(column, blocks), strict=True):
        for _label, mark in NEW_ROWS:
            if mark != 'colon':
                block.marks[mark] = mark in codes


def verbHits(texts: list[str], hits: list[bool], words: tuple[str, ...]) -> list[bool]:
    """Keep a hit only where the tagger of claudish_table.py tags one of the words as a verb."""
    indexes = [index for index, hit in enumerate(hits) if hit]
    if not indexes:
        return hits
    tagged = subprocess.run(
        [str(claudish_table.TAGGER_PYTHON), '-c', claudish_table.TAGGER, *words],
        input=json.dumps([texts[index] for index in indexes]),
        capture_output=True,
        text=True,
        check=True,
    )
    kept = list(hits)
    for index, verb in zip(indexes, json.loads(tagged.stdout), strict=True):
        kept[index] = bool(verb)
    return kept


def detectedCodes(column: str, blocks: list[Block]) -> list[list[str]]:
    """Run detect.py on the blocks, or read the result of a run on the same blocks with the same detectors."""
    payload = json.dumps([{'lines': block.lines, 'eol': block.eol, 'below': block.below} for block in blocks])
    tool_dirs = (REPO_ROOT / 'lang' / 'python' / 'tools', REPO_ROOT / 'core' / 'tools')
    detectors = b''.join(path.read_bytes() for folder in tool_dirs for path in sorted(folder.glob('*.py')))
    digest = hashlib.sha256(payload.encode() + detectors + (HERE / 'detect.py').read_bytes()).hexdigest()[:16]
    cached = CACHE_DIR / f'codes-{column}-{digest}.json'
    if not cached.is_file():
        detected = subprocess.run(
            ['nice', '-n', '19', str(LINT_PYTHON), str(HERE / 'detect.py')],
            input=payload,
            capture_output=True,
            text=True,
            check=True,
        )
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cached.write_text(detected.stdout, encoding='utf-8')
    return [[str(code) for code in codes] for codes in json.loads(cached.read_text(encoding='utf-8'))]


def rowNames() -> list[tuple[str, str]]:
    """List the rate rows in the order of the page. Each row has the label on the page and the mark on a block."""
    rows = [('more than one sentence (%)', 'more than one sentence')]
    rows += [(label, label) for label, _pattern in claudish_table.FEATURES if label not in WORD_LIST_ROWS]
    rows += list(NEW_ROWS)
    return rows


def summariseColumn(blocks: list[Block], rows: list[tuple[str, str]], *, bootstrap: bool) -> Column:
    by_task: dict[str, list[Block]] = {}
    for block in blocks:
        by_task.setdefault(block.task, []).append(block)
    column = Column(blocks=len(blocks), tasks=len(by_task) if bootstrap else 0)
    words = sorted(len(block.text.split()) for block in blocks)
    for label, quantile in QUANTILES:
        cell = Cell(value=quantileValue(words, quantile))
        if bootstrap:
            cell.interval = bootstrapInterval(by_task, functools.partial(quantileOfDraw, quantile=quantile))
        column.cells[label] = cell
    for label, mark in rows:
        column.cells[label] = rateCell(by_task, mark, bootstrap=bootstrap)
        if bootstrap:
            tuning = {task: group for task, group in by_task.items() if int(task[1:]) < HELD_OUT_FIRST}
            held_out = {task: group for task, group in by_task.items() if int(task[1:]) >= HELD_OUT_FIRST}
            column.cells[label].tuning = rateCell(tuning, mark, bootstrap=True) if tuning else None
            column.cells[label].held_out = rateCell(held_out, mark, bootstrap=True) if held_out else None
    return column


def rateCell(by_task: dict[str, list[Block]], mark: str, *, bootstrap: bool) -> Cell:
    """Return the rate of the mark with the Wilson interval, or for a session column with the wider of the bootstrap
    interval and the Wilson interval.

    A draw of the tasks of a mark without a hit has a rate of 0 each time, and the bootstrap interval is then [0, 0].
    """
    blocks = [block for group in by_task.values() for block in group]
    hits = sum(block.marks[mark] for block in blocks)
    wilson = claudish_table.wilson(hits, len(blocks))
    interval = wilson
    if bootstrap:
        low, high = bootstrapInterval(by_task, lambda drawn: rateOfDraw(drawn, mark))
        interval = (min(low, wilson[0]), max(high, wilson[1]))
    return Cell(value=100 * hits / len(blocks), interval=interval, wilson=wilson)


def bootstrapInterval(
    by_task: dict[str, list[Block]],
    statistic: Callable[[list[Block]], float],
) -> tuple[float, float]:
    """Return the 2.5 and 97.5 percentiles of the statistic over draws of the tasks with replacement.

    A draw without a block, such as a draw of tasks with no comments, is left out.
    """
    rng = random.Random(BOOTSTRAP_SEED)
    tasks = list(by_task.values())
    values = []
    for _ in range(BOOTSTRAP_DRAWS):
        drawn = [block for _ in tasks for block in rng.choice(tasks)]
        if drawn:
            values.append(statistic(drawn))
    values.sort()
    return (values[int(0.025 * len(values))], values[min(len(values) - 1, int(0.975 * len(values)))])


def rateOfDraw(drawn: list[Block], mark: str) -> float:
    return 100 * sum(block.marks[mark] for block in drawn) / len(drawn)


def quantileOfDraw(drawn: list[Block], quantile: float) -> float:
    return quantileValue(sorted(len(block.text.split()) for block in drawn), quantile)


def quantileValue(sorted_values: list[int], quantile: float) -> float:
    # quantileCell() of claudish_table.py takes the value at this index
    return sorted_values[min(len(sorted_values) - 1, int(len(sorted_values) * quantile))]


def publishedColumn() -> Column:
    column = Column(blocks=claudish_table.CLAUDE_BLOCKS, tasks=0)
    for label, rate in claudish_table.CLAUDE_RATES.items():
        if label in dict(QUANTILES):
            column.cells[label] = Cell(value=rate)
            continue
        hits = round(rate * claudish_table.CLAUDE_BLOCKS / 100)
        key = 'more than one sentence (%)' if label == 'blocks of more than one sentence' else label
        column.cells[key] = Cell(value=rate, interval=claudish_table.wilson(hits, claudish_table.CLAUDE_BLOCKS))
    return column


def codeLinesRow() -> CodeLines | None:
    """Pair the two sessions of each task, and bootstrap two ratios over tasks: the ratio of the code lines, and the
    ratio of the comment blocks per 100 code lines.

    For P10 and P20 the code lines are the net code lines of the change, and the blocks are the added blocks. None
    before collect.py has written a session.
    """
    sessions_path = HERE / 'results' / 'sessions.jsonl'
    if not sessions_path.is_file():
        return None
    by_task: dict[str, dict[str, TaskSize]] = {}
    for line in sessions_path.read_text(encoding='utf-8').splitlines():
        session = json.loads(line)
        measure = session['measure']
        if session['task'] == 'v5' or 'code_lines' not in measure:
            continue
        code_lines = measure['code_lines'] - (measure['base_code_lines'] or 0)
        by_task.setdefault(session['task'], {})[session['arm']] = TaskSize(code_lines, measure['blocks'])
    pairs = [arms for arms in by_task.values() if {'nar', 'none'} <= arms.keys()]
    if not pairs:
        return None
    rng = random.Random(BOOTSTRAP_SEED)
    line_ratios = []
    density_ratios = []
    for _ in range(BOOTSTRAP_DRAWS):
        drawn = [rng.choice(pairs) for _ in pairs]
        line_ratios.append(totalOf(drawn, 'nar').code_lines / totalOf(drawn, 'none').code_lines)
        density_ratios.append(totalOf(drawn, 'nar').blocks_per_100_lines / totalOf(drawn, 'none').blocks_per_100_lines)
    nar = totalOf(pairs, 'nar')
    none = totalOf(pairs, 'none')
    return CodeLines(
        tasks=len(pairs),
        nar=nar,
        none=none,
        line_ratio=nar.code_lines / none.code_lines,
        line_ratio_interval=percentileInterval(line_ratios),
        density_ratio=nar.blocks_per_100_lines / none.blocks_per_100_lines,
        density_ratio_interval=percentileInterval(density_ratios),
        tasks_shorter_with_nar=sum(pair['nar'].code_lines < pair['none'].code_lines for pair in pairs),
    )


def totalOf(pairs: list[dict[str, TaskSize]], arm: str) -> TaskSize:
    return TaskSize(sum(pair[arm].code_lines for pair in pairs), sum(pair[arm].blocks for pair in pairs))


def percentileInterval(values: list[float]) -> tuple[float, float]:
    ordered = sorted(values)
    return (ordered[int(0.025 * len(ordered))], ordered[int(0.975 * len(ordered))])


def renderTables(columns: dict[str, Column], rows: list[tuple[str, str]], code_lines: CodeLines | None) -> str:
    out = ['## All tasks', '']
    out.append('| | Claude, no skill (published) | Claude, no skill | /narrative | Human code |')
    out.append('|---|---:|---:|---:|---:|')
    out.append('| comment blocks (n=) | ' + ' | '.join(f'{columns[name].blocks:,}' for name in PAGE_COLUMNS) + ' |')
    out.append('| tasks | | ' + ' | '.join(str(columns[name].tasks) for name in SESSION_COLUMNS) + ' | |')
    for label, _quantile in QUANTILES:
        cells = [cellText(columns[name].cells.get(label), digits=0) for name in PAGE_COLUMNS]
        out.append(f'| {label} | ' + ' | '.join(cells) + ' |')
    for label, _mark in rows:
        out.append(
            f'| {label} | ' + ' | '.join(cellText(columns[name].cells.get(label)) for name in PAGE_COLUMNS) + ' |',
        )
    out += ['', '## Tuning tasks P1 to P10 and held-out tasks P11 to P20', '']
    out.append(
        '| | no skill P1–P10 | no skill P11–P20 | /narrative P1–P10 | /narrative P11–P20 |',
    )
    out.append('|---|---:|---:|---:|---:|')
    for label, _mark in rows:
        cells = []
        for name in SESSION_COLUMNS:
            cell = columns[name].cells.get(label)
            cells += [cellText(cell.tuning if cell else None), cellText(cell.held_out if cell else None)]
        out.append(f'| {label} | ' + ' | '.join(cells) + ' |')
    if code_lines is not None:
        line_low, line_high = code_lines.line_ratio_interval
        density_low, density_high = code_lines.density_ratio_interval
        out += [
            '',
            '## Code lines and comment density',
            '',
            '| | Claude, no skill | /narrative | ratio |',
            '|---|---:|---:|---:|',
            f'| code lines, {code_lines.tasks} tasks | {code_lines.none.code_lines:,} | {code_lines.nar.code_lines:,} '
            f'| {code_lines.line_ratio:.2f} [{line_low:.2f}, {line_high:.2f}] |',
            f'| comment blocks per 100 code lines | {code_lines.none.blocks_per_100_lines:.2f} '
            f'| {code_lines.nar.blocks_per_100_lines:.2f} '
            f'| {code_lines.density_ratio:.2f} [{density_low:.2f}, {density_high:.2f}] |',
            '',
            f'Shorter with /narrative on {code_lines.tasks_shorter_with_nar} of {code_lines.tasks} tasks.',
        ]
    return '\n'.join(out) + '\n'


def cellText(cell: Cell | None, digits: int = 1) -> str:
    if cell is None:
        return ''
    if cell.interval is None:
        return f'{cell.value:.{digits}f}'
    low, high = cell.interval
    return f'{cell.value:.{digits}f} [{low:.{digits}f}, {high:.{digits}f}]'


### vocabulary #########################################################################################################


@dataclass
class Block:
    task: str
    lines: list[str]
    eol: bool
    # the first line of code below a block of whole-line comments, and empty for a comment at the end of a line
    below: str
    marks: dict[str, bool] = field(default_factory=dict)

    @property
    def text(self) -> str:
        return ' '.join(self.lines)


@dataclass
class Cell:
    value: float
    interval: tuple[float, float] | None = None
    wilson: tuple[float, float] | None = None
    tuning: Cell | None = None
    held_out: Cell | None = None


@dataclass
class Column:
    blocks: int
    # the count of tasks of a session column, and 0 for a column without tasks
    tasks: int
    cells: dict[str, Cell] = field(default_factory=dict)


@dataclass(frozen=True)
class TaskSize:
    code_lines: int
    blocks: int

    @property
    def blocks_per_100_lines(self) -> float:
        return 100 * self.blocks / self.code_lines


@dataclass(frozen=True)
class CodeLines:
    tasks: int
    nar: TaskSize
    none: TaskSize
    line_ratio: float
    line_ratio_interval: tuple[float, float]
    density_ratio: float
    density_ratio_interval: tuple[float, float]
    tasks_shorter_with_nar: int


if __name__ == '__main__':
    sys.exit(main())
