"""Render an HTML page and a PNG image of code and comments with the words of each fault highlighted.

A TOML spec has the text of the page, the faults of the legend, and the comments and code blocks. fault_image.py writes
SPEC.html and SPEC.png beside the spec, or in --out-dir. Chrome renders the PNG at the height of the page and at
`PIXELS_PER_CSS_PIXEL` pixels for each CSS pixel. A spec in short:

    title = "Comment faults of Opus 5.5"
    fault_header = "Fault per 100 comments"
    rate_headers = ["No skill", "Skill"]

    [[faults]]
    key = "colon"
    label = "clause joined by a colon"
    colour = "#facc15"
    sample = ":"
    rates = [11.4, 0.0]

    [[faults]]
    key = "verbless"
    label = "sentence without a main verb"
    colour = "#60a5fa"
    sample = "label"
    rates = [23.6, 1.9]
    underline = true

    [[comments]]
    text = "already on that plan: nothing switches"
    marks = [["colon", ":"], ["verbless"]]

A spec without `rate_headers` has faults without `rates`. Such a fault can have the lint code of the fault, and a code
block can be in place of the comments:

    title = "Python example"
    fault_header = "Rule"

    [[faults]]
    key = "global"
    label = "module state changed without `global`"
    colour = "#f87171"
    sample = "RATES"
    lint_code = "NAR001"

    [[blocks]]
    title = "Before"
    code = '''
    def loadRates():
        RATES.clear()
    '''
    marks = [{ line = 2, fault = "global", words = "RATES.clear()" }]

`title` is the heading above the comments and the blocks. A block without marks can have a `language`, such as
`language = "python"`, and Pygments then highlights the syntax of the block. A mark is a fault key and the words of the
fault, and a mark without words is on the whole comment, or on the whole line of a block without the indent.
fault_image.py renders a line under the words of a fault with `underline = true`, and a background behind the words of
each other fault. An underline and a highlight can be on the same words. A word of a mark matches only as a whole word:
`no` doesn't match inside `none`. Each mark and each row of the legend has the number of the fault in the spec.
fault_image.py renders a word in backticks in a fault label as code, and fills the two columns of the legend row by row.
markComments() turns a run of spaces, tabs, or newlines in a comment into one space.

Pydantic checks the spec in parseSpec() only. The rest of the program reads the frozen dataclasses that parseSpec()
returns.

Usage:
    $ cd tests/benchmark/fault_image
    $ uv run --with pydantic --with pygments python3 fault_image.py opus-5.5-no-skill.toml
    $ uv run --with pydantic --with pygments python3 fault_image.py SPEC.toml --out-dir /tmp/images --no-png

Exit codes:
    0  page and image written
    1  invalid spec
    2  Chrome missing or failed
"""

# ruff: noqa: TID251

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, ClassVar

import pygments
from pydantic import ConfigDict, Field, StrictBool, StrictFloat, StrictInt, StrictStr, TypeAdapter, ValidationError
from pygments.formatters import HtmlFormatter
from pygments.lexers import find_lexer_class_by_name, get_lexer_by_name
from pygments.util import ClassNotFound


CHROME_TIMEOUT_S = 60
WINDOW_WIDTH = 1100
CHROME_NAMES = ('google-chrome', 'chromium', 'chromium-browser')
PIXELS_PER_CSS_PIXEL = 2
WRAP_COLUMNS = 92
MAX_WRAPPED_LINES = 2
MAX_BLOCK_COLUMNS = 104
TEMPLATE_PATH = Path(__file__).with_name('template.html')
EXIT_SUCCESS = 0
EXIT_INVALID_SPEC = 1
EXIT_CHROME_FAILED = 2


def main() -> int:
    parser = argparse.ArgumentParser(description='Render code and comments with the faults highlighted.')
    parser.add_argument('spec', type=Path, help='TOML spec of the page')
    parser.add_argument(
        '--out-dir',
        type=Path,
        help='folder of SPEC.html and SPEC.png (default: the folder of the spec)',
    )
    parser.add_argument('--no-png', action='store_true', help='write the HTML page only')
    parser.add_argument('--chrome', type=Path, help='Chrome or Chromium binary (default: the first one on PATH)')
    args = parser.parse_args()

    try:
        spec = parseSpec(args.spec)
        comments, blocks = markComments(spec), markBlocks(spec)
    except SpecError as error:
        print(f'fault_image.py: {args.spec}: {error}', file=sys.stderr)
        return EXIT_INVALID_SPEC

    out_dir = args.out_dir or args.spec.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    page_path = out_dir / f'{args.spec.stem}.html'
    page_path.write_text(renderPage(spec, comments, blocks), encoding='utf-8')
    print(page_path)
    if args.no_png:
        return EXIT_SUCCESS

    try:
        image_path = renderImage(page_path, args.chrome)
    except ChromeError as error:
        print(f'fault_image.py: {error}', file=sys.stderr)
        return EXIT_CHROME_FAILED

    print(image_path)
    return EXIT_SUCCESS


def parseSpec(spec_path: Path) -> Spec:
    """
    Raises:
        SpecError: The spec is unreadable, isn't valid TOML, or doesn't have the fields of `Spec`, or only one of
            `rate_headers` and the `rates` of a fault is given.
    """
    try:
        spec = TypeAdapter(Spec).validate_python(tomllib.loads(spec_path.read_text(encoding='utf-8')))
    except OSError as error:
        raise SpecError(f'unreadable spec ({error.strerror})') from error
    except tomllib.TOMLDecodeError as error:
        raise SpecError(f'invalid TOML ({error})') from error
    except ValidationError as error:
        problems = (f'\n  {".".join(map(str, problem["loc"]))}: {problem["msg"]}' for problem in error.errors())
        raise SpecError(f'invalid fields:{"".join(problems)}') from error

    for index, fault in enumerate(spec.faults):
        if (fault.rates is None) != (spec.rate_headers is None):
            raise SpecError(f'faults.{index}.rates: a spec needs both `rates` and `rate_headers`, or neither')
    return spec


def markComments(spec: Spec) -> tuple[Comment, ...]:
    """
    Raises:
        SpecError: markPassage() rejects a mark, or a wrapped comment has more than `MAX_WRAPPED_LINES` lines.
    """
    comments = []
    for index, entry in enumerate(spec.comments):
        where = f'comments.{index}'
        text = ' '.join(entry.text.split())
        lines = textwrap.wrap(text, WRAP_COLUMNS)
        if len(lines) > MAX_WRAPPED_LINES:
            raise SpecError(f'{where}: {text!r} wraps onto more than {MAX_WRAPPED_LINES} lines')

        line_spans = []
        start = 0
        for line in lines:
            start = text.index(line, start)
            line_spans.append((start, start + len(line)))
            start += len(line)
        marks = [(key, words[0] if words else None) for key, *words in entry.marks]
        comments.append(Comment(markPassage(text, marks, spec.faults, where), tuple(line_spans)))
    return tuple(comments)


def markBlocks(spec: Spec) -> tuple[Block, ...]:
    """
    Raises:
        SpecError: markPassage() rejects a mark, the line of a mark is outside the block, a line of the block has more
            than `MAX_BLOCK_COLUMNS` characters, Pygments doesn't have the language, or a block has both marks and a
            language.
    """
    blocks = []
    for index, entry in enumerate(spec.blocks):
        where = f'blocks.{index}'
        code_lines = entry.code.strip('\n').split('\n')
        if entry.language is not None:
            if entry.marks:
                raise SpecError(f'{where}: a block has either `marks` or a `language`')
            try:
                find_lexer_class_by_name(entry.language)
            except ClassNotFound as error:
                raise SpecError(f"{where}: Pygments doesn't have the language {entry.language!r}") from error

        for number, line in enumerate(code_lines, 1):
            if len(line) > MAX_BLOCK_COLUMNS:
                raise SpecError(f'{where}: line {number} has more than {MAX_BLOCK_COLUMNS} characters')

        for mark in entry.marks:
            if not 1 <= mark.line <= len(code_lines):
                raise SpecError(f'{where}: a mark is on line {mark.line} of a block of {len(code_lines)} lines')

        passages = []
        for number, line in enumerate(code_lines, 1):
            marks = [(mark.fault, mark.words) for mark in entry.marks if mark.line == number]
            passages.append(markPassage(line, marks, spec.faults, f'{where} line {number}'))
        blocks.append(Block(entry.title, tuple(passages), entry.language))
    return tuple(blocks)


def markPassage(
    text: str,
    marks: Sequence[tuple[str, str | None]],
    faults: tuple[Fault, ...],
    where: str,
) -> Passage:
    """Return `text` with the fault of each character.

    Args:
        marks: A fault key and the words of the fault. A mark with None is on the text without the indent.
        where: The place in the spec. The message of the error starts with the place.

    Raises:
        SpecError: The fault key of a mark is unknown, `text` doesn't have the words of a mark, or two highlights
            overlap.
    """
    by_key = {fault.key: fault for fault in faults}
    highlights: list[Fault | None] = [None] * len(text)
    underlines: list[Fault | None] = [None] * len(text)
    for key, words in marks:
        if key not in by_key:
            raise SpecError(f'{where}: unknown fault {key!r} in a mark')
        span = findSpan(text, text.strip() if words is None else words)
        if span is None:
            raise SpecError(f"{where}: {text!r} doesn't have the words {words!r} of {key!r}")
        start, end = span
        layer = underlines if by_key[key].underline else highlights
        if any(layer[start:end]):
            raise SpecError(f'{where}: two highlights over {text[start:end]!r}')
        layer[start:end] = [by_key[key]] * (end - start)
    return Passage(text, tuple(highlights), tuple(underlines))


def findSpan(comment_text: str, words: str) -> tuple[int, int] | None:
    """Return the start and the end of the first match of `words` in `comment_text`, or None."""
    if not words:
        return None
    edges = ('(?<!\\w)' if words[0].isalnum() else '', '(?!\\w)' if words[-1].isalnum() else '')
    match = re.search(edges[0] + re.escape(words) + edges[1], comment_text)
    return (match.start(), match.end()) if match else None


def renderPage(spec: Spec, comments: tuple[Comment, ...], blocks: tuple[Block, ...]) -> str:
    numbers = {fault.key: number for number, fault in enumerate(spec.faults, 1)}
    head_cells = ['<span></span>', f'<span>{html.escape(spec.fault_header)}</span>']
    head_cells += [f'<span class="rate">{html.escape(header)}</span>' for header in spec.rate_headers or ('Lint code',)]
    head = f'<div class="head">{"".join(head_cells)}</div>'
    # the legend has two columns, so each column gets a head
    legend = [head, head, *(renderLegendEntry(fault, numbers) for fault in spec.faults)]
    styles = [
        f'.f-{fault.key} {{ box-shadow: 0 3px 0 {fault.colour}; }}'
        if fault.underline
        else f'.f-{fault.key} {{ background: {fault.colour}; }}'
        for fault in spec.faults
    ]

    lists = []
    if comments:
        rows = [renderRow(comment, line, numbers) for comment in comments for line in range(len(comment.line_spans))]
        lists.append('<div class="list">\n' + '\n'.join(rows) + '\n</div>')
    for block in blocks:
        rows = [f'<div class="row">{line}</div>' for line in renderLines(block, numbers)]
        lists.append(f'<h2>{html.escape(block.title)}</h2>\n<div class="list">\n' + '\n'.join(rows) + '\n</div>')

    legend_class = 'legend rated' if spec.rate_headers else 'legend'
    body = '\n'.join(
        (f'<h1>{html.escape(spec.title)}</h1>', *lists, f'<div class="{legend_class}">', *legend, '</div>'),
    )
    return (
        TEMPLATE_PATH.read_text(encoding='utf-8')
        .replace('<!--TITLE-->', html.escape(spec.title))
        .replace('/*FAULTS*/', '\n'.join(styles))
        .replace('<!--BODY-->', body)
    )


def renderLines(block: Block, numbers: Mapping[str, int]) -> list[str]:
    if block.language is None:
        return [renderSpan(line, 0, len(line.text), numbers) for line in block.lines]
    code = '\n'.join(line.text for line in block.lines)
    formatter = HtmlFormatter(nowrap=True, classprefix='syntax-')
    highlighted: str = pygments.highlight(code, get_lexer_by_name(block.language), formatter)
    return highlighted.rstrip('\n').split('\n')


def renderRow(comment: Comment, line: int, numbers: Mapping[str, int]) -> str:
    """Return the HTML row of one wrapped line of a comment. The CSS class `first` puts a `#` before a comment."""
    start, end = comment.line_spans[line]
    row_class = 'row first' if line == 0 else 'row wrapped'
    return f'<div class="{row_class}">{renderSpan(comment.passage, start, end, numbers)}</div>'


def renderSpan(
    passage: Passage,
    start: int,
    end: int,
    numbers: Mapping[str, int],
) -> str:
    runs = []
    index = start
    while index < end:
        highlight, underline = passage.highlights[index], passage.underlines[index]
        run_end = index
        while run_end < end and (passage.highlights[run_end], passage.underlines[run_end]) == (highlight, underline):
            run_end += 1

        piece = html.escape(passage.text[index:run_end])
        if highlight is not None:
            number = numberAtEnd(passage.highlights, run_end, numbers)
            piece = f'<mark class="f-{highlight.key}"{number}>{piece}</mark>'
        if underline is not None:
            number = numberAtEnd(passage.underlines, run_end, numbers)
            piece = f'<span class="f-{underline.key}"{number}>{piece}</span>'
        runs.append(piece)
        index = run_end
    return ''.join(runs)


def numberAtEnd(layer: tuple[Fault | None, ...], run_end: int, numbers: Mapping[str, int]) -> str:
    """Return the attribute with the number of a fault, or an empty string when the mark goes on after `run_end`."""
    fault = layer[run_end - 1]
    if fault is None or (run_end < len(layer) and layer[run_end] == fault):
        return ''
    return f' data-number="{numbers[fault.key]}"'


def renderLegendEntry(fault: Fault, numbers: Mapping[str, int]) -> str:
    tag = 'span' if fault.underline else 'mark'
    label = re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(fault.label))
    figures = [fault.lint_code or ''] if fault.rates is None else [f'{rate:.1f}' for rate in fault.rates]
    cells = ''.join(f'<span class="rate">{html.escape(figure)}</span>' for figure in figures)
    return (
        f'<div class="entry"><span><{tag} class="f-{fault.key}" data-number="{numbers[fault.key]}">'
        f'{html.escape(fault.sample)}</{tag}></span><span class="label">{label}</span>{cells}</div>'
    )


def renderImage(page_path: Path, chrome_path: Path | None) -> Path:
    """Write a PNG of the page beside the page. The PNG has the width `WINDOW_WIDTH` in CSS pixels.

    Raises:
        ChromeError: Chrome isn't on PATH, --chrome isn't a file, or a run of Chrome fails.
    """
    # the window height of the Chrome run that prints the height of the page. The page can be taller
    MEASURE_HEIGHT = 600
    if chrome_path and not chrome_path.is_file():
        raise ChromeError(f'--chrome {chrome_path} is not a file')
    chrome = str(chrome_path) if chrome_path else next(filter(None, map(shutil.which, CHROME_NAMES)), None)
    if chrome is None:
        raise ChromeError(f'none of {", ".join(CHROME_NAMES)} is on PATH. Pass --chrome with the path of Chrome')

    image_path = page_path.with_suffix('.png')
    with tempfile.TemporaryDirectory() as scratch:
        # a script in a copy of the page writes the height of the page into the DOM, and --dump-dom prints the DOM
        measure_path = Path(scratch) / 'measure.html'
        measure_script = '<script>document.body.dataset.height = document.documentElement.scrollHeight</script>'
        measure_path.write_text(
            page_path.read_text(encoding='utf-8').replace('</body>', f'{measure_script}</body>'),
            encoding='utf-8',
        )
        dom = readChromeOutput(
            chrome,
            f'--window-size={WINDOW_WIDTH},{MEASURE_HEIGHT}',
            '--dump-dom',
            measure_path.resolve().as_uri(),
        )

    height = re.search(r'data-height="(\d+)"', dom)
    if height is None:
        raise ChromeError(f'{chrome} printed a DOM without the height of the page')
    readChromeOutput(
        chrome,
        f'--window-size={WINDOW_WIDTH},{height.group(1)}',
        f'--force-device-scale-factor={PIXELS_PER_CSS_PIXEL}',
        f'--screenshot={image_path.resolve()}',
        page_path.resolve().as_uri(),
    )
    return image_path


def readChromeOutput(chrome: str, *arguments: str) -> str:
    """
    Raises:
        ChromeError: Chrome exits with an error or runs past `CHROME_TIMEOUT_S`.
    """
    # headless Chrome waits this long in virtual time before the dump or the screenshot
    VIRTUAL_TIME_BUDGET_MS = 8000
    STDERR_TAIL_CHARS = 300
    command = [
        chrome,
        '--headless=new',
        '--hide-scrollbars',
        f'--virtual-time-budget={VIRTUAL_TIME_BUDGET_MS}',
        *arguments,
    ]

    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=CHROME_TIMEOUT_S, check=True)
    except subprocess.CalledProcessError as error:
        raise ChromeError(
            f'{chrome} exited with {error.returncode}: {error.stderr.strip()[-STDERR_TAIL_CHARS:]}',
        ) from error
    except subprocess.TimeoutExpired as error:
        raise ChromeError(f'{chrome} ran past {CHROME_TIMEOUT_S} s') from error
    return done.stdout


### vocabulary #########################################################################################################


class SpecError(RuntimeError):
    pass


class ChromeError(RuntimeError):
    pass


# the key is part of a CSS class name
# matches:
# `free-modifier`
# rejects:
# `free modifier`
FaultKey = Annotated[StrictStr, Field(pattern=r'^[a-z0-9-]+$')]
# matches:
# `#f87171`
# rejects:
# `red`
HexColour = Annotated[StrictStr, Field(pattern=r'^#[0-9a-fA-F]{6}$')]
Mark = Annotated[tuple[StrictStr, ...], Field(min_length=1, max_length=2)]


@dataclass(frozen=True)
class Fault:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    key: FaultKey
    label: StrictStr
    colour: HexColour
    sample: StrictStr
    # the rate under each of the two `rate_headers`
    rates: tuple[StrictFloat, StrictFloat] | None = None
    lint_code: StrictStr | None = None
    underline: StrictBool = False


@dataclass(frozen=True)
class CommentEntry:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    text: StrictStr
    marks: tuple[Mark, ...] = ()


@dataclass(frozen=True)
class BlockMark:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    # the first line of the block is line 1
    line: StrictInt
    fault: FaultKey
    words: StrictStr | None = None


@dataclass(frozen=True)
class BlockEntry:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    title: StrictStr
    code: StrictStr
    marks: tuple[BlockMark, ...] = ()
    language: StrictStr | None = None


@dataclass(frozen=True)
class Spec:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    title: StrictStr
    fault_header: StrictStr
    faults: tuple[Fault, ...]
    rate_headers: tuple[StrictStr, StrictStr] | None = None
    comments: tuple[CommentEntry, ...] = ()
    blocks: tuple[BlockEntry, ...] = ()


@dataclass(frozen=True)
class Passage:
    text: str
    # `highlights` and `underlines` have the fault of each character of `text`, or None
    highlights: tuple[Fault | None, ...]
    underlines: tuple[Fault | None, ...]


@dataclass(frozen=True)
class Comment:
    passage: Passage
    # the start and the end in the text of each wrapped line
    line_spans: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class Block:
    title: str
    lines: tuple[Passage, ...]
    language: str | None


if __name__ == '__main__':
    sys.exit(main())
