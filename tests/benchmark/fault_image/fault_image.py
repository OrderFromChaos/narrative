"""Render an HTML page and a PNG image of code comments with the words of each fault highlighted.

A TOML spec has the text of the page, the faults of the legend, and the comments. fault_image.py writes SPEC.html and
SPEC.png beside the spec, or in --out-dir. Chrome renders the PNG at the height of the page. A spec in short:

    title = "Comment faults of Opus 5.5"
    fault_header = "Fault per 100 comments"
    rate_headers = ["No skill", "Skill"]

    [[faults]]
    key = "colon"
    label = "clause joined by a colon"
    colour = "#facc15"
    sample = ":"
    rates = [8.1, 0.0]

    [[faults]]
    key = "verbless"
    label = "sentence without a main verb"
    colour = "#60a5fa"
    sample = "label"
    rates = [26.3, 1.9]
    underline = true

    [[comments]]
    task = "P2"
    text = "already on that plan: nothing switches"
    marks = [["colon", ":"], ["verbless"]]

`title` is the heading above the list. A mark is a fault key and the words of the fault, and a mark without words is on
the whole comment. fault_image.py renders a line under the words of a fault with `underline = true`, and a background
behind the words of each other fault. An underline and a highlight can be on the same words. A word of a mark matches
only as a whole word: `no` doesn't match inside `none`. fault_image.py renders a word in backticks in a fault label as
code, and fills the two columns of the legend row by row. markComments() turns a run of spaces, tabs, or newlines in a
comment into one space.

Pydantic checks the spec in parseSpec() only. The rest of the program reads the frozen dataclasses that parseSpec()
returns.

Usage:
    $ uv run --with pydantic python3 tests/benchmark/fault_image/fault_image.py \\
        tests/benchmark/fault_image/opus-5.5-no-skill.toml
    $ uv run --with pydantic python3 tests/benchmark/fault_image/fault_image.py SPEC.toml --out-dir /tmp/images --no-png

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
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, ClassVar

from pydantic import ConfigDict, Field, StrictBool, StrictFloat, StrictStr, TypeAdapter, ValidationError


CHROME_TIMEOUT_S = 60
WINDOW_WIDTH = 1100
CHROME_NAMES = ('google-chrome', 'chromium', 'chromium-browser')
WRAP_COLUMNS = 92
MAX_WRAPPED_LINES = 2
TEMPLATE_PATH = Path(__file__).with_name('template.html')
EXIT_SUCCESS = 0
EXIT_INVALID_SPEC = 1
EXIT_CHROME_FAILED = 2


def main() -> int:
    parser = argparse.ArgumentParser(description='Render a list of code comments with the faults highlighted.')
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
        comments = markComments(spec)
    except SpecError as error:
        print(f'fault_image.py: {args.spec}: {error}', file=sys.stderr)
        return EXIT_INVALID_SPEC

    out_dir = args.out_dir or args.spec.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    page_path = out_dir / f'{args.spec.stem}.html'
    page_path.write_text(renderPage(spec, comments), encoding='utf-8')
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
        SpecError: The spec is unreadable, isn't valid TOML, or doesn't have the fields of `Spec`.
    """
    try:
        return TypeAdapter(Spec).validate_python(tomllib.loads(spec_path.read_text(encoding='utf-8')))
    except OSError as error:
        raise SpecError(f'unreadable spec ({error.strerror})') from error
    except tomllib.TOMLDecodeError as error:
        raise SpecError(f'invalid TOML ({error})') from error
    except ValidationError as error:
        problems = (f'\n  {".".join(map(str, problem["loc"]))}: {problem["msg"]}' for problem in error.errors())
        raise SpecError(f'invalid fields:{"".join(problems)}') from error


def markComments(spec: Spec) -> tuple[Comment, ...]:
    """
    Raises:
        SpecError: The fault key of a mark is unknown, a comment doesn't have the words of a mark, two highlights
            overlap, or a wrapped comment has more than `MAX_WRAPPED_LINES` lines.
    """
    by_key = {fault.key: fault for fault in spec.faults}
    comments = []
    for index, entry in enumerate(spec.comments):
        where = f'comments.{index}'
        text = ' '.join(entry.text.split())
        lines = textwrap.wrap(text, WRAP_COLUMNS)
        if len(lines) > MAX_WRAPPED_LINES:
            raise SpecError(f'{where}: {text!r} wraps onto more than {MAX_WRAPPED_LINES} lines')

        highlights: list[Fault | None] = [None] * len(text)
        underlines: list[Fault | None] = [None] * len(text)
        for key, *words in entry.marks:
            if key not in by_key:
                raise SpecError(f'{where}: unknown fault {key!r} in a mark')
            span = findSpan(text, words[0]) if words else (0, len(text))
            if span is None:
                raise SpecError(f"{where}: {text!r} doesn't have the words {words[0]!r} of {key!r}")
            start, end = span
            layer = underlines if by_key[key].underline else highlights
            if any(layer[start:end]):
                raise SpecError(f'{where}: two highlights over {text[start:end]!r}')
            layer[start:end] = [by_key[key]] * (end - start)

        line_spans = []
        start = 0
        for line in lines:
            start = text.index(line, start)
            line_spans.append((start, start + len(line)))
            start += len(line)
        comments.append(Comment(entry.task, text, tuple(line_spans), tuple(highlights), tuple(underlines)))
    return tuple(comments)


def findSpan(comment_text: str, words: str) -> tuple[int, int] | None:
    """Return the start and the end of the first match of `words` in `comment_text`, or None."""
    if not words:
        return None
    edges = ('(?<!\\w)' if words[0].isalnum() else '', '(?!\\w)' if words[-1].isalnum() else '')
    match = re.search(edges[0] + re.escape(words) + edges[1], comment_text)
    return (match.start(), match.end()) if match else None


def renderPage(spec: Spec, comments: tuple[Comment, ...]) -> str:
    rows = [renderRow(comment, number) for comment in comments for number in range(len(comment.line_spans))]
    head = (
        f'<div class="head"><span></span><span>{html.escape(spec.fault_header)}</span>'
        f'<span class="rate">{html.escape(spec.rate_headers[0])}</span>'
        f'<span class="rate">{html.escape(spec.rate_headers[1])}</span></div>'
    )
    # the legend has two columns, so each column gets a head
    legend = [head, head, *(renderLegendEntry(fault) for fault in spec.faults)]
    styles = [
        f'.f-{fault.key} {{ box-shadow: 0 3px 0 {fault.colour}; }}'
        if fault.underline
        else f'.f-{fault.key} {{ background: {fault.colour}; }}'
        for fault in spec.faults
    ]

    list_rows, legend_rows = '\n'.join(rows), '\n'.join(legend)
    body = (
        f'<h1>{html.escape(spec.title)}</h1>\n<div class="list">\n{list_rows}\n</div>\n'
        f'<div class="legend">\n{legend_rows}\n</div>'
    )
    return (
        TEMPLATE_PATH.read_text(encoding='utf-8')
        .replace('<!--TITLE-->', html.escape(spec.title))
        .replace('/*FAULTS*/', '\n'.join(styles))
        .replace('<!--BODY-->', body)
    )


def renderRow(comment: Comment, number: int) -> str:
    """Return the HTML row of one wrapped line of a comment. The first row of a comment has the task."""
    start, end = comment.line_spans[number]
    runs = []
    index = start
    while index < end:
        faults = (comment.highlights[index], comment.underlines[index])
        run_end = index
        while run_end < end and (comment.highlights[run_end], comment.underlines[run_end]) == faults:
            run_end += 1
        runs.append(renderRun(comment.text[index:run_end], *faults))
        index = run_end

    task = html.escape(comment.task) if number == 0 else ''
    return f'<div class="row"><span class="task">{task}</span><span>{"".join(runs)}</span></div>'


def renderRun(run_text: str, highlight: Fault | None, underline: Fault | None) -> str:
    piece = html.escape(run_text)
    if highlight is not None:
        piece = f'<mark class="f-{highlight.key}">{piece}</mark>'
    if underline is not None:
        piece = f'<span class="f-{underline.key}">{piece}</span>'
    return piece


def renderLegendEntry(fault: Fault) -> str:
    tag = 'span' if fault.underline else 'mark'
    label = re.sub(r'`([^`]+)`', r'<code>\1</code>', html.escape(fault.label))
    return (
        f'<div class="entry"><span><{tag} class="f-{fault.key}">{html.escape(fault.sample)}</{tag}></span>'
        f'<span class="label">{label}</span><span class="rate">{fault.rates[0]:.1f}</span>'
        f'<span class="rate">{fault.rates[1]:.1f}</span></div>'
    )


def renderImage(page_path: Path, chrome_path: Path | None) -> Path:
    """Write a PNG of the page beside the page. The PNG has the width `WINDOW_WIDTH` and the height of the page.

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
    rates: tuple[StrictFloat, StrictFloat]
    underline: StrictBool = False


@dataclass(frozen=True)
class CommentEntry:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    task: StrictStr
    text: StrictStr
    marks: tuple[Mark, ...] = ()


@dataclass(frozen=True)
class Spec:
    __pydantic_config__: ClassVar[ConfigDict] = ConfigDict(extra='forbid')
    title: StrictStr
    fault_header: StrictStr
    rate_headers: tuple[StrictStr, StrictStr]
    faults: tuple[Fault, ...]
    comments: tuple[CommentEntry, ...]


@dataclass(frozen=True)
class Comment:
    task: str
    text: str
    # the start and the end in `text` of each wrapped line
    line_spans: tuple[tuple[int, int], ...]
    # `highlights` and `underlines` have the fault of each character of `text`, or None
    highlights: tuple[Fault | None, ...]
    underlines: tuple[Fault | None, ...]


if __name__ == '__main__':
    sys.exit(main())
