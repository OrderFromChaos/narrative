"""Check the parse, the render, the errors of a bad spec, and the command line of fault_image.py.

The test of the PNG runs Chrome, and pytest skips the test on a machine without Chrome.

Usage:
    $ uv run --with pydantic --with pytest --with hypothesis pytest tests/benchmark/fault_image
"""

from __future__ import annotations

import html
import re
import shutil
import struct
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

import fault_image
from hypothesis import assume, given
from hypothesis import strategies as st


SCRIPT_PATH = Path(fault_image.__file__)
SHIPPED_SPEC_PATH = SCRIPT_PATH.with_name('opus-5.5-no-skill.toml')
HIGHLIGHT = fault_image.Fault('colon', 'clause joined by a colon', '#facc15', ':', (8.1, 0.0), underline=False)
UNDERLINE = fault_image.Fault(
    'verbless',
    'sentence without a main verb',
    '#60a5fa',
    'label',
    (26.3, 1.9),
    underline=True,
)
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
task = "P2"
text = "already on that plan: nothing switches"
marks = [["colon", ":"]]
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
)


@given(WORDS, st.data())
def testMarkCoversWholeWordsOfTheMark(words: list[str], data: st.DataObject) -> None:
    text = ' '.join(words)
    assume(len(textwrap.wrap(text, fault_image.WRAP_COLUMNS)) <= fault_image.MAX_WRAPPED_LINES)
    first = data.draw(st.integers(0, len(words) - 1))
    last = data.draw(st.integers(first + 1, len(words)))
    mark_words = ' '.join(words[first:last])

    comment = markComment(text, (('colon', mark_words),))
    marked = [index for index, fault in enumerate(comment.highlights) if fault is HIGHLIGHT]
    assert text[marked[0] : marked[-1] + 1] == mark_words
    assert marked == list(range(marked[0], marked[-1] + 1))
    assert marked[0] == 0 or not text[marked[0] - 1].isalnum()
    assert marked[-1] == len(text) - 1 or not text[marked[-1] + 1].isalnum()


@given(RAW_TEXTS)
def testRowsRejoinToTheComment(raw_text: str) -> None:
    text = ' '.join(raw_text.split())
    assume(text and len(textwrap.wrap(text, fault_image.WRAP_COLUMNS)) <= fault_image.MAX_WRAPPED_LINES)

    comment = markComment(raw_text, (('verbless',),))
    rows = [fault_image.renderRow(comment, number) for number in range(len(comment.line_spans))]
    lines = [html.unescape(re.sub(r'<[^>]*>', '', row)).removeprefix('P1') for row in rows]
    assert ' '.join(lines) == text
    assert all(fault is UNDERLINE for fault in comment.underlines)


def testShippedPageMatchesTheShippedSpec() -> None:
    assert renderSpecPage(SHIPPED_SPEC_PATH) == SHIPPED_SPEC_PATH.with_suffix('.html').read_text(encoding='utf-8')


def testBadSpecRaisesSpecError(tmp_path: Path) -> None:
    spec_path = tmp_path / 'spec.toml'
    for old, new, message in BAD_SPECS:
        assert old in VALID_SPEC
        spec_path.write_text(VALID_SPEC.replace(old, new), encoding='utf-8')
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


def testImageHasTheWindowWidth(tmp_path: Path) -> None:
    if not any(map(shutil.which, fault_image.CHROME_NAMES)):
        # pytest skips a test that raises unittest.SkipTest
        raise unittest.SkipTest('Chrome is not on PATH')
    page_path = tmp_path / 'page.html'
    page_path.write_text(renderSpecPage(SHIPPED_SPEC_PATH), encoding='utf-8')

    image_path = fault_image.renderImage(page_path, None)
    # a PNG starts with an 8-byte signature and the IHDR chunk, whose data opens with the width and the height
    width, height = struct.unpack('>II', image_path.read_bytes()[16:24])
    assert width == fault_image.WINDOW_WIDTH
    assert height > 0


def markComment(text: str, marks: tuple[tuple[str, ...], ...]) -> fault_image.Comment:
    entry = fault_image.CommentEntry('P1', text, marks)
    spec = fault_image.Spec('Comment faults', 'Fault', ('No skill', 'Skill'), (HIGHLIGHT, UNDERLINE), (entry,))
    return fault_image.markComments(spec)[0]


def renderSpecPage(spec_path: Path) -> str:
    spec = fault_image.parseSpec(spec_path)
    return fault_image.renderPage(spec, fault_image.markComments(spec))
