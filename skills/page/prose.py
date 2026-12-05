"""Read the prose of a page as passages for the prose checks, and split a passage into sentences.

In a Markdown, HTML, or plain text file, a passage is one paragraph, heading, list item, or table cell, with the line
number of each of the passage's lines. Code is left out: fenced blocks in Markdown, and `pre`, `script` and `style` in
HTML. Inline code stays in backticks, so it is read as code and not as a sentence. A Mermaid diagram is the exception. A
Mermaid diagram is a fence with the language `mermaid`, or a `pre` or `div` element with the class `mermaid`, and the
text of each node, participant, arrow, note, and group of the diagram is a passage, as a table cell is. The comments and
doc comments of a source file are read by the codeprose.py of the file's language, into the same Passage type.

A finding in a page is silenced with an HTML comment on the same line, `<!-- noqa: NAR017 -->`, or `<!-- noqa -->` for
every code. Markdown doesn't render an HTML comment.

Usage, from a script in this directory:
    from prose import PROSE_SUFFIXES, readPassages
    passages = readPassages(Path('README.md'))
"""

from __future__ import annotations

import bisect
import itertools
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path


### standard library only. The checkers of each language import this, and they run wherever python3 does

PROSE_SUFFIXES = frozenset({'.md', '.markdown', '.html', '.htm', '.txt'})
# matches:
# `<!-- noqa -->`
# `<!-- noqa: NAR017, NAR013 -->`
NOQA_COMMENT = re.compile(r'<!--\s*noqa(?::\s*(?P<codes>(?:[A-Z0-9]+(?:-[a-z]+)?[, ]*)+?))?\s*-->')
# matches:
# a fence of three or more backticks or tildes, with or without a language
FENCE = re.compile(r'\s*(?:```|~~~)')
# matches:
# `` ```mermaid ``
MERMAID_FENCE = re.compile(r'\s*(?:```|~~~)\s*mermaid\b', re.IGNORECASE)
# the group `text` is the text after the colon
# matches:
# `A->>B: brief of the task`
# `B-->>-A: report`
SEQUENCE_MESSAGE = re.compile(r'[^:]*?-{1,2}(?:>>|>|x|\))[^:]*:(?P<text>.*)')
# the first word of a line of a sequence diagram whose text follows the word, such as `loop each scene`
SEQUENCE_GROUPS = frozenset({'loop', 'alt', 'else', 'opt', 'par', 'and', 'critical', 'break', 'option'})
# the first word of a line of a flowchart without diagram text, such as `classDef done fill:#2a2`
FLOWCHART_DIRECTIVES = frozenset({'classdef', 'class', 'style', 'linkstyle', 'click', 'direction', 'end'})
# the group `text` is the text between the pipes
# matches:
# `-->|yes|`
LINK_PIPE_TEXT = re.compile(r'\|(?P<text>[^|]*)\|')
# the group `text` is the text between the two halves of the link
# matches:
# `-- yes -->`
# `== yes ==>`
# `-. yes .->`
LINK_INLINE_TEXT = re.compile(r'(?<![-=.])(?:--|==|-\.)\s+(?P<text>(?:(?!--|==|\.-).)+?)\s+(?:-{2,}>?|={2,}>?|\.-+>?)')
# the group `quoted` or `plain` is the text between the brackets
# matches:
# `A[Main agent]`
# `B("report")`
# `C{next name?}`
# `D[/input/]`
NODE_TEXT = re.compile(r'\b\w[\w.]*\s*[\[({>]+(?:"(?P<quoted>[^"]*)"|(?P<plain>[^\])}"]*?))[\])}]+')
# matches:
# `"Before the fix"`
QUOTED_TEXT = re.compile(r'"(?P<text>[^"]+)"')
# matches:
# `<br/>`, `<br>` and `<b>`, the HTML of a Mermaid label
LABEL_HTML = re.compile(r'<br\s*/?>|<[^>]+>', re.IGNORECASE)
# matches:
# `rgb(33, 66, 99)`, the colour of a `box` of a sequence diagram
BOX_COLOUR = re.compile(r'rgba?\([^)]*\)|\btransparent\b', re.IGNORECASE)
# matches:
# `## Usage`
HEADING = re.compile(r'#{1,6}\s+')
# matches:
# `- item`
# `* item`
# `12. item`
LIST_MARKER = re.compile(r'(?:[-*+]|\d+[.)])\s+')
# matches:
# `|---|:--:|`
TABLE_RULE = re.compile(r'\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?')
# matches:
# `![diagram](flow.svg)`, dropped
# `[the guide](guide.md)`, kept as `the guide`
IMAGE = re.compile(r'!\[[^\]]*\]\([^)]*\)')
LINK = re.compile(r'\[([^\]]*)\]\([^)]*\)')
# matches:
# `**bold**` and `__bold__`, whose markers the parser reads as words
EMPHASIS = re.compile(r'\*\*|__')
# matches:
# the `*` of `*added*`, `<ins>` and `</ins>` around added words, and the `~~` of `~~deleted~~`. EMPHASIS runs
# first, so a `*` here is a single `*`
CHANGE_MARK = re.compile(r'</?(?:ins|del|u|s)>|~~|\*')
# elements whose text is not prose
SKIPPED_ELEMENTS = frozenset({'pre', 'script', 'style', 'template', 'head', 'noscript'})
# elements that sit inside a sentence. Every other element ends one passage and starts the next
INLINE_ELEMENTS = frozenset({
    'a', 'abbr', 'b', 'cite', 'code', 'data', 'dfn', 'em', 'i', 'kbd', 'mark', 'q', 's', 'samp',
    'small', 'span', 'strong', 'sub', 'sup', 'time', 'tspan', 'u', 'var', 'wbr',
})  # fmt: skip
# matches:
# `h2`
HTML_HEADING = re.compile(r'h[1-6]')
# inline elements whose text is code, kept in backticks
CODE_ELEMENTS = frozenset({'code', 'kbd', 'samp', 'var'})
# matches:
# the space between two sentences, after `ends.` or `ends?`
SENTENCE_BREAK = re.compile(r'(?<=[.!?])\s+')


def readPassages(prose_file: Path) -> list[Passage]:
    return textPassages(prose_file.read_text(encoding='utf-8'), prose_file.suffix)


def textPassages(text: str, suffix: str) -> list[Passage]:
    """Read the text of a Markdown, HTML or plain text page into passages, chosen by the suffix of the page.

    Returns:
        The passages in line order.
    """
    suffix = suffix.lower()
    if suffix in ('.html', '.htm'):
        return htmlPassages(text)
    if suffix in ('.md', '.markdown'):
        return markdownPassages(text)
    return paragraphPassages(text)


def suppressedCodes(source: str) -> dict[int, set[str]]:
    """Map each line with a `<!-- noqa -->` comment to the codes that the comment silences.

    Returns:
        Line number to the set of codes, or `{'ALL'}` for a bare `<!-- noqa -->`.
    """
    suppressed: dict[int, set[str]] = {}
    for number, line in enumerate(source.splitlines(), start=1):
        for pragma in NOQA_COMMENT.finditer(line):
            codes = {code.strip() for code in (pragma['codes'] or '').split(',') if code.strip()}
            suppressed.setdefault(number, set()).update(codes or {'ALL'})
    return suppressed


def markdownPassages(markdown: str) -> list[Passage]:
    """Split Markdown into paragraphs, headings, list items, quotes, and table cells.

    A line indented under a list item continues the item. Front matter, fenced code, table rules, and HTML comments are
    left out. Each text of a Mermaid diagram in a fence is a passage.

    Returns:
        The passages in line order.
    """
    passages: list[Passage] = []
    open_passage = False
    in_fence = False
    # the lines of the open fence when the fence is a Mermaid diagram, else None
    diagram_lines: list[tuple[int, str]] | None = None
    lines = markdown.splitlines()
    front_matter_end = frontMatterEnd(lines)
    for number, raw in enumerate(lines, start=1):
        if number <= front_matter_end:
            continue
        if FENCE.match(raw):
            if in_fence and diagram_lines is not None:
                passages.extend(mermaidPassages(diagram_lines))
            diagram_lines = [] if not in_fence and MERMAID_FENCE.match(raw) else None
            in_fence = not in_fence
            open_passage = False
            continue
        if diagram_lines is not None:
            diagram_lines.append((number, raw))
            continue
        line = NOQA_COMMENT.sub('', raw).strip()
        if in_fence or not line or line.startswith('<!--'):
            open_passage = False
            continue
        line = line.lstrip('>').strip()
        if line.startswith('|') or TABLE_RULE.fullmatch(line):
            if not TABLE_RULE.fullmatch(line):
                cells = (cell.strip() for cell in line.strip('|').split('|'))
                passages.extend(Passage((number,), (inlineText(cell),)) for cell in cells if cell)
            open_passage = False
            continue
        if start := HEADING.match(line) or LIST_MARKER.match(line):
            list_item = start.re is LIST_MARKER
            level = 0 if list_item else len(start.group(0).strip())
            passages.append(Passage((number,), (inlineText(line[start.end() :]),), list_item, level))
            # a heading is one line, and a list item takes the indented lines after the item
            open_passage = list_item
            continue
        if open_passage:
            passages[-1] = passages[-1].extendedBy(number, inlineText(line))
        else:
            passages.append(Passage((number,), (inlineText(line),)))
            open_passage = True
    return passages


def frontMatterEnd(lines: list[str]) -> int:
    """Find the closing `---` of YAML front matter at the top of a Markdown file.

    Returns:
        Its line number, or 0 when the file opens with no front matter.
    """
    if not lines or lines[0].strip() != '---':
        return 0
    return next((number for number, line in enumerate(lines[1:], start=2) if line.strip() == '---'), 0)


def inlineText(markdown: str) -> str:
    return CHANGE_MARK.sub('', EMPHASIS.sub('', LINK.sub(r'\1', IMAGE.sub('', markdown)))).strip()


def mermaidPassages(diagram_lines: list[tuple[int, str]]) -> list[Passage]:
    """Read each text of a Mermaid diagram as a passage.

    The first line of the diagram names the kind of diagram, such as `sequenceDiagram` or `flowchart TB`. A sequence
    diagram has text after the `:` of a message or a note, after `as` in a participant, and after the keyword of a
    group, such as `loop`. A flowchart has text in the brackets of a node, in the label of a link, and in the title of a
    subgraph. In other kinds of diagram, the text is each quoted string and the text after a `:`.

    Returns:
        The passages in line order.
    """
    passages: list[Passage] = []
    kind = ''
    for number, raw in diagram_lines:
        line = raw.strip()
        if not line or line.startswith('%%'):
            continue
        if not kind:
            kind = line.split()[0]
            continue
        if kind == 'sequenceDiagram':
            texts = sequenceTexts(line)
        elif kind in ('flowchart', 'graph'):
            texts = flowchartTexts(line)
        else:
            texts = [match['text'] for match in QUOTED_TEXT.finditer(line)] + line.split(':', 1)[1:]
        passages.extend(Passage((number,), (text,)) for raw_text in texts if (text := diagramText(raw_text)))
    return passages


def sequenceTexts(line: str) -> list[str]:
    first_word, _, rest = line.partition(' ')
    match first_word.lower():
        case 'participant' | 'actor':
            return [rest.partition(' as ')[2] or rest]
        case 'note':
            return [rest.partition(':')[2]]
        case 'box':
            return [BOX_COLOUR.sub('', rest)]
        case keyword if keyword in SEQUENCE_GROUPS:
            return [rest]
    message = SEQUENCE_MESSAGE.fullmatch(line)
    return [message['text']] if message else []


def flowchartTexts(line: str) -> list[str]:
    first_word, _, rest = line.partition(' ')
    if first_word.lower() in FLOWCHART_DIRECTIVES:
        return []
    if first_word.lower() == 'subgraph':
        titles = [match['quoted'] or match['plain'] for match in NODE_TEXT.finditer(rest)]
        return titles or [rest]
    texts = [match['text'] for match in LINK_PIPE_TEXT.finditer(line)]
    line = LINK_PIPE_TEXT.sub(' ', line)
    texts += [match['text'] for match in LINK_INLINE_TEXT.finditer(line)]
    line = LINK_INLINE_TEXT.sub(' --> ', line)
    return texts + [match['quoted'] or match['plain'] for match in NODE_TEXT.finditer(line)]


def diagramText(raw_text: str) -> str:
    """Replace each line break of a Mermaid label with a space, and cut the other HTML and the quotes of the label."""
    text = LABEL_HTML.sub(' ', raw_text).replace('#quot;', '"')
    return ' '.join(text.split()).strip('"`/\\ ')


def htmlPassages(html: str) -> list[Passage]:
    """Split HTML into the text of the block elements, such as `p`, `li`, `td`, and `figcaption`.

    Returns:
        The passages in line order.
    """
    reader = HtmlProse()
    reader.feed(html)
    reader.close()
    return reader.passages()


def paragraphPassages(text: str) -> list[Passage]:
    """Split plain text into paragraphs, one passage per run of lines without a blank line.

    Returns:
        The passages in line order.
    """
    passages: list[Passage] = []
    open_passage = False
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            open_passage = False
        elif open_passage:
            passages[-1] = passages[-1].extendedBy(number, line)
        else:
            passages.append(Passage((number,), (line,)))
            open_passage = True
    return passages


def addLines(lines: dict[int, str], data: str, first_line: int) -> None:
    """Append the text of each line of `data` to `lines`. `data` starts on `first_line`."""
    for offset, part in enumerate(data.split('\n')):
        number = first_line + offset
        lines[number] = lines.get(number, '') + part


### vocabulary #########################################################################################


@dataclass(frozen=True)
class Passage:
    """Consecutive lines of prose, read as one text.

    A list item can open with a term and a dash, so the dash check of wording.py skips the item. `heading` is the level
    of a heading, from 1 for `#` or `h1` to 6, and 0 for a passage that isn't a heading.
    """

    lines: tuple[int, ...]
    texts: tuple[str, ...]
    list_item: bool = False
    heading: int = 0

    @property
    def text(self) -> str:
        return ' '.join(self.texts)

    def extendedBy(self, number: int, text: str) -> Passage:
        return Passage((*self.lines, number), (*self.texts, text), self.list_item, self.heading)

    def sentences(self) -> list[tuple[int, str]]:
        """Split the passage into sentences, each with the line on which the sentence starts.

        Returns:
            The line and the text of each sentence, in order.
        """
        found: list[tuple[int, str]] = []
        cursor = 0
        for sentence in SENTENCE_BREAK.split(self.text.strip()):
            if not sentence:
                continue
            cursor = max(self.text.find(sentence, cursor), 0)
            found.append((self.lineAt(cursor), sentence))
            cursor += len(sentence)
        return found

    def lineAt(self, offset: int) -> int:
        """Find the line of the character at `offset` in Passage.text."""
        # Passage.text is the lines joined by single spaces. ends is the offset after each line, for bisect_right()
        ends = list(itertools.accumulate(len(text) + 1 for text in self.texts))
        return self.lines[min(bisect.bisect_right(ends, offset), len(self.lines) - 1)]

    def lineOf(self, hit: str) -> int:
        """Find the line of a hit such as `summary shows`.

        A hit can be split over two lines, so a line with the last word stands in for a line with every word.

        Returns:
            The first line with every word of the hit, else the first line with the hit's last word, else the first line
            of the passage.
        """
        words = hit.split()
        lines = list(zip(self.lines, self.texts, strict=True))
        for wanted in (words, words[-1:]):
            for number, text in lines:
                if all(re.search(rf'\b{re.escape(word)}\b', text) for word in wanted):
                    return number
        return self.lines[0]


class HtmlProse(HTMLParser):
    """Collect the text of each block element of an HTML document, with the element's line numbers.

    The source of a `pre` or `div` element with the class `mermaid` is a Mermaid diagram, and mermaidPassages() reads
    the source.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        # the tag of the Mermaid element being read, or '', and the depth of that tag inside the element
        self.diagram_tag = ''
        self.diagram_depth = 0
        # line number to source, for the Mermaid element being read
        self.diagram_lines: dict[int, str] = {}
        self.list_depth = 0
        # line number to text, for the passage being read
        self.pending: dict[int, str] = {}
        self.pending_list_item = False
        # the level of the heading being read, or 0
        self.pending_heading = 0
        self.done: list[Passage] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.diagram_tag:
            self.diagram_depth += tag == self.diagram_tag
            # Mermaid reads <br/> in a label as a line break
            if tag == 'br':
                addLines(self.diagram_lines, ' ', self.getpos()[0])
        elif tag in ('pre', 'div') and not self.skip_depth and 'mermaid' in (dict(attrs).get('class') or '').split():
            self.endPassage()
            self.diagram_tag = tag
            self.diagram_depth = 1
        elif tag in SKIPPED_ELEMENTS:
            self.skip_depth += 1
        elif tag in CODE_ELEMENTS and not self.skip_depth:
            self.handle_data('`')
        elif tag not in INLINE_ELEMENTS:
            self.endPassage()
            self.pending_list_item = tag == 'li'
            self.pending_heading = int(tag[1]) if HTML_HEADING.fullmatch(tag) else 0

    def handle_endtag(self, tag: str) -> None:
        if self.diagram_tag:
            self.diagram_depth -= tag == self.diagram_tag
            if not self.diagram_depth:
                self.done.extend(mermaidPassages(sorted(self.diagram_lines.items())))
                self.diagram_tag = ''
                self.diagram_lines = {}
        elif tag in SKIPPED_ELEMENTS:
            self.skip_depth = max(self.skip_depth - 1, 0)
        elif tag in CODE_ELEMENTS and not self.skip_depth:
            self.handle_data('`')
        elif tag not in INLINE_ELEMENTS:
            self.endPassage()

    def handle_data(self, data: str) -> None:
        if self.diagram_tag:
            addLines(self.diagram_lines, data, self.getpos()[0])
        elif not self.skip_depth:
            addLines(self.pending, data, self.getpos()[0])

    def endPassage(self) -> None:
        lines = [(number, ' '.join(text.split())) for number, text in sorted(self.pending.items())]
        lines = [(number, text) for number, text in lines if text]
        if lines:
            numbers, texts = zip(*lines, strict=True)
            self.done.append(Passage(tuple(numbers), tuple(texts), self.pending_list_item, self.pending_heading))
        self.pending = {}
        self.pending_list_item = False
        self.pending_heading = 0

    def passages(self) -> list[Passage]:
        self.endPassage()
        return self.done
