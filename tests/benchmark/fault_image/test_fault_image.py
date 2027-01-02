"""Check the parse, the render, the errors of a bad spec, and the command line of fault_image.py.

The test of the PNG runs Chrome, and pytest skips the test on a machine without Chrome.

Usage:
    $ PACKAGES=pydantic,pygments,coloraide,pytest,hypothesis
    $ uv run --with "$PACKAGES" pytest tests/benchmark/fault_image
"""

from __future__ import annotations

import html
import itertools
import re
import shutil
import struct
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

import fault_image
from coloraide import Color
from hypothesis import assume, given
from hypothesis import strategies as st


SCRIPT_PATH = Path(fault_image.__file__)
SHIPPED_SPEC_PATHS = sorted(SCRIPT_PATH.parent.glob('*.toml'))
HIGHLIGHT = fault_image.Fault('colon', 'clause joined by a colon', '#facc15', ':', (8.1, 0.0), underline=False)
UNDERLINE = fault_image.Fault(
    'verbless',
    'sentence without a main verb',
    '#60a5fa',
    'label',
    (23.6, 1.9),
    underline=True,
)
# a reader can confuse two swatches of the legend at a CIEDE2000 distance of 16
MIN_COLOUR_DISTANCE = 23
# the limit of WCAG level AA for the contrast of text on a background
MIN_TEXT_CONTRAST = 4.5
TEXT_COLOUR = '#111'
NUMBERS = {HIGHLIGHT.key: 1, UNDERLINE.key: 2}
WORDS = st.lists(st.text(alphabet='abcxyz019', min_size=1, max_size=9), min_size=1, max_size=30)
# text with the characters that `html.escape()` replaces, and with runs of whitespace that the parse turns into one
# space
RAW_TEXTS = st.text(alphabet='ab <>&"\'\t\n-', min_size=1, max_size=180)
VALID_SPEC = """
title = "Comment faults"
fault_header = "Fault per 100 comments"
rate_headers = ["No skill", "Skill"]

[[faults]]
key = "colon"
label = "clause joined by a colon"
colour = "#facc15"
sample = ":"
rates = [8.1, 0.0]

[[comments]]
text = "already on that plan: nothing switches"
marks = [["colon", ":"]]
"""

VALID_BLOCK_SPEC = """
title = "Python example"
fault_header = "Rule"

[[faults]]
key = "global"
label = "module state changed without `global`"
colour = "#f87171"
sample = "RATES"
lint_code = "NAR001"

[[blocks]]
title = "billing.py"
code = '''
def loadRates():
    RATES.clear()
'''
marks = [{ line = 2, fault = "global", words = "RATES.clear()" }]
"""

# each bad spec has a line of VALID_SPEC, a replacement line, and a part of the message of the SpecError
BAD_SPECS = (
    ('rates = [8.1, 0.0]', 'rates = [8.1]', 'faults.0.rates.1: Field required'),
    ('rates = [8.1, 0.0]', 'rates = [true, 0.0]', 'faults.0.rates.0: Input should be a valid number'),
    ('rates = [8.1, 0.0]', 'rates = ["8.1", 0.0]', 'faults.0.rates.0: Input should be a valid number'),
    (
        'rates = [8.1, 0.0]',
        'rates = [8.1, 0.0]\nunderline = "yes"',
        'faults.0.underline: Input should be a valid boolean',
    ),
    ('colour = "#facc15"', 'colour = "yellow"', 'faults.0.colour: String should match pattern'),
    ('colour = "#facc15"', 'color = "#facc15"', 'faults.0.color: Unexpected keyword argument'),
    ('key = "colon"', 'key = "colon joint"', 'faults.0.key: String should match pattern'),
    ('label = "clause joined by a colon"\n', '', 'faults.0.label: Field required'),
    ('rate_headers = ["No skill", "Skill"]', 'rate_headers = ["No skill"]', 'rate_headers.1: Field required'),
    ('marks = [["colon", ":"]]', 'marks = [["semicolon", ";"]]', "unknown fault 'semicolon'"),
    ('marks = [["colon", ":"]]', 'marks = [["colon", "plan :"]]', "doesn't have the words"),
    ('marks = [["colon", ":"]]', 'marks = [["colon", ":"], ["colon", "plan:"]]', 'two highlights'),
    ('marks = [["colon", ":"]]', 'marks = ["colon"]', 'comments.0.marks.0: Input should be a valid tuple'),
    ('text = "already on that plan: nothing switches"', f'text = "{"word " * 60}"', 'wraps onto more than'),
    ('[[comments]]', '[comments]', 'comments: Input should be a valid tuple'),
    ('title = "Comment faults"', 'title = "Comment faults', 'invalid TOML'),
    ('rates = [8.1, 0.0]\n', '', 'needs both `rates` and `rate_headers`'),
    ('rate_headers = ["No skill", "Skill"]\n', '', 'needs both `rates` and `rate_headers`'),
)
BAD_BLOCK_SPECS = (
    ('line = 2', 'line = 3', 'on line 3 of a block of 2 lines'),
    ('line = 2', 'line = 0', 'on line 0 of a block of 2 lines'),
    ('line = 2', 'line = "2"', 'blocks.0.marks.0.line: Input should be a valid integer'),
    ('line = 2', 'line = 1', "blocks.0 line 1: 'def loadRates():' doesn't have the words"),
    ('fault = "global"', 'fault = "state"', "unknown fault 'state'"),
    ('title = "billing.py"', 'title = "billing.py"\nlanguage = "python"', 'either `marks` or a `language`'),
    ('marks = [{ line = 2, fault = "global", words = "RATES.clear()" }]', 'language = "pyton"', "language 'pyton'"),
    ('def loadRates():', f'def {"load" * 30}():', 'blocks.0: line 1 has more than'),
)


@given(WORDS, st.data())
def testMarkCoversWholeWordsOfTheMark(words: list[str], data: st.DataObject) -> None:
    text = ' '.join(words)
    assume(len(textwrap.wrap(text, fault_image.WRAP_COLUMNS)) <= fault_image.MAX_WRAPPED_LINES)
    first = data.draw(st.integers(0, len(words) - 1))
    last = data.draw(st.integers(first + 1, len(words)))
    mark_words = ' '.join(words[first:last])

    comment = markComment(text, (('colon', mark_words),))
    marked = [index for index, fault in enumerate(comment.passage.highlights) if fault is HIGHLIGHT]
    assert text[marked[0] : marked[-1] + 1] == mark_words
    assert marked == list(range(marked[0], marked[-1] + 1))
    assert marked[0] == 0 or not text[marked[0] - 1].isalnum()
    assert marked[-1] == len(text) - 1 or not text[marked[-1] + 1].isalnum()


@given(RAW_TEXTS)
def testRowsRejoinToTheComment(raw_text: str) -> None:
    text = ' '.join(raw_text.split())
    assume(text and len(textwrap.wrap(text, fault_image.WRAP_COLUMNS)) <= fault_image.MAX_WRAPPED_LINES)

    comment = markComment(raw_text, (('verbless',),))
    rows = [fault_image.renderRow(comment, number, NUMBERS) for number in range(len(comment.line_spans))]
    lines = [html.unescape(re.sub(r'<[^>]*>', '', row)) for row in rows]
    assert ' '.join(lines) == text
    assert all(fault is UNDERLINE for fault in comment.passage.underlines)


@given(st.integers(0, 8), st.text(alphabet='ab <>&"', min_size=1, max_size=40))
def testBlockKeepsTheIndentOutsideTheMark(indent: int, raw_code: str) -> None:
    code = raw_code.strip()
    assume(code)
    line = ' ' * indent + code
    entry = fault_image.BlockEntry('billing.py', f'\n{line}\n', (fault_image.BlockMark(1, 'colon'),))
    spec = fault_image.Spec('Python example', 'Rule', (HIGHLIGHT,), blocks=(entry,))

    passage = fault_image.markBlocks(spec)[0].lines[0]
    assert passage.text == line
    assert passage.highlights == (None,) * indent + (HIGHLIGHT,) * len(code)


def testNumberFollowsTheLastRunOfTheFault() -> None:
    comment = markComment('each line, parsed once', (('verbless',), ('colon', ', parsed once')))
    row = fault_image.renderRow(comment, 0, NUMBERS)
    assert row.count('data-number="2"') == 1
    assert row.endswith('<mark class="f-colon" data-number="1">, parsed once</mark></span></div>')


def testShippedPagesMatchTheShippedSpecs() -> None:
    assert SHIPPED_SPEC_PATHS
    for spec_path in SHIPPED_SPEC_PATHS:
        assert renderSpecPage(spec_path) == spec_path.with_suffix('.html').read_text(encoding='utf-8'), spec_path


def testShippedColoursAreFarApart() -> None:
    for spec_path in SHIPPED_SPEC_PATHS:
        faults = fault_image.parseSpec(spec_path).faults
        for first, second in itertools.combinations(faults, 2):
            distance = Color(first.colour).delta_e(second.colour, method='2000')
            assert distance >= MIN_COLOUR_DISTANCE, (spec_path.name, first.key, second.key, distance)
        for fault in faults:
            contrast = Color(fault.colour).contrast(TEXT_COLOUR, method='wcag21')
            assert contrast >= MIN_TEXT_CONTRAST, (spec_path.name, fault.key, contrast)


def testSyntaxHighlightKeepsTheCode() -> None:
    code = 'def total(a: int) -> int:\n    """Add 1.\n\n    Example: <a & b>\n    """\n    return a + 1'
    entry = fault_image.BlockEntry('After', f'\n{code}\n', language='python')
    spec = fault_image.Spec('Python example', 'Rule', (HIGHLIGHT,), blocks=(entry,))

    rows = fault_image.renderLines(fault_image.markBlocks(spec)[0], NUMBERS)
    assert '\n'.join(html.unescape(re.sub(r'<[^>]*>', '', row)) for row in rows) == code
    assert rows[0].startswith('<span class="syntax-k">def</span>')


def testBadSpecRaisesSpecError(tmp_path: Path) -> None:
    spec_path = tmp_path / 'spec.toml'
    cases = [(VALID_SPEC, *case) for case in BAD_SPECS] + [(VALID_BLOCK_SPEC, *case) for case in BAD_BLOCK_SPECS]
    for valid_spec, old, new, message in cases:
        assert old in valid_spec
        spec_path.write_text(valid_spec.replace(old, new), encoding='utf-8')
        try:
            renderSpecPage(spec_path)
        except fault_image.SpecError as error:
            assert message in str(error), (new, str(error))
        else:
            raise AssertionError(f'fault_image.py accepts a spec with {new!r}')


def testCommandLineExitCodes(tmp_path: Path) -> None:
    spec_path = tmp_path / 'spec.toml'
    spec_path.write_text(VALID_SPEC, encoding='utf-8')
    bad_spec_path = tmp_path / 'bad.toml'
    bad_spec_path.write_text(VALID_SPEC.replace('[8.1, 0.0]', '[8.1]'), encoding='utf-8')
    command = [sys.executable, str(SCRIPT_PATH)]

    written = subprocess.run([*command, str(spec_path), '--no-png'], capture_output=True, text=True, check=False)
    assert written.returncode == fault_image.EXIT_SUCCESS
    assert (tmp_path / 'spec.html').read_text(encoding='utf-8') == renderSpecPage(spec_path)

    rejected = subprocess.run([*command, str(bad_spec_path)], capture_output=True, text=True, check=False)
    assert rejected.returncode == fault_image.EXIT_INVALID_SPEC
    assert 'faults.0.rates.1: Field required' in rejected.stderr

    no_chrome = [*command, str(spec_path), '--chrome', str(tmp_path / 'missing')]
    assert subprocess.run(no_chrome, capture_output=True, check=False).returncode == fault_image.EXIT_CHROME_FAILED


def testImageHasTwoPixelsPerCssPixel(tmp_path: Path) -> None:
    if not any(map(shutil.which, fault_image.CHROME_NAMES)):
        # pytest skips a test that raises unittest.SkipTest
        raise unittest.SkipTest('Chrome is not on PATH')
    page_path = tmp_path / 'page.html'
    page_path.write_text(renderSpecPage(SHIPPED_SPEC_PATHS[0]), encoding='utf-8')

    image_path = fault_image.renderImage(page_path, None)
    # a PNG starts with an 8-byte signature and the IHDR chunk, whose data opens with the width and the height
    width, height = struct.unpack('>II', image_path.read_bytes()[16:24])
    assert width == fault_image.WINDOW_WIDTH * fault_image.PIXELS_PER_CSS_PIXEL
    assert height > 0


def markComment(text: str, marks: tuple[tuple[str, ...], ...]) -> fault_image.Comment:
    entry = fault_image.CommentEntry(text, marks)
    spec = fault_image.Spec('Comment faults', 'Fault', (HIGHLIGHT, UNDERLINE), ('No skill', 'Skill'), (entry,))
    return fault_image.markComments(spec)[0]


def renderSpecPage(spec_path: Path) -> str:
    spec = fault_image.parseSpec(spec_path)
    return fault_image.renderPage(spec, fault_image.markComments(spec), fault_image.markBlocks(spec))
