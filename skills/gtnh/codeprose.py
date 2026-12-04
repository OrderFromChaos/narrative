"""Read the comments and javadoc of a Java file as passages, for the prose checks of every language.

Each language of Narrative has a module named codeprose.py, and the language's skill directory has that module beside
agentverbs.py and wording.py. The prose checks read source files only through the names below, so the checks run on any
language with a codeprose.py. verifycore.py has the names and their types in `CommentReader`, and verify.py exits when a
name is missing. The second argument of each function is the suffix of the file, for a codeprose.py that reads several
languages.

- `GIT_PATTERNS`: the git pathspecs of the source files of the language
- `NOQA`: the comment that silences a finding on one line
- `readCommentPassages()`: the comments and doc comments of one source file, as passages
- `readCommentBlocks()`: the comments and doc comments of one source file, as blocks of lines for the re-wrap of
  rewrap.py
- `mapChangeSpans()`: for each line of a comment, the lines that count for --since
- `measureSource()`: the code lines, the comment words and the docstring words of one source file. The words of a
  javadoc are docstring words
- `listRepeatableSentences()`: the sentences of the comments and javadocs, for the refactor candidates of verify.py. A
  passage of a block tag, such as `@param`, isn't listed

In a Java file, a passage comes from one comment block: a run of whole-line `//` comments on consecutive lines at one
column, one trailing comment, one block comment, or one javadoc. A blank line, a pragma, a divider, a list item, `<p>`,
or a block tag starts a new passage, and a `<pre>` sample is not prose. javachecks.py reads the comments through
lexComments() and groupBlocks() too. A block for the re-wrap is a run of whole-line `//` comments at one column, or one
javadoc. A trailing comment and a `/*` block comment are never re-wrapped.

Usage, from a script in this directory:
    import codeprose
    passages = codeprose.readCommentPassages(Path('PlanReader.java').read_text(encoding='utf-8'), '.java')
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import refactors
import wording
from prose import Passage
from rewrap import Line
from wording import ProseSize, Spans


### standard library only. javachecks.py imports this, and javachecks.py runs wherever python3 does

GIT_PATTERNS = ('*.java',)
# the directories of build output and of tools, whose Java files aren't sources of the mod
SKIPPED_DIRS = frozenset({'.git', '.gradle', 'build', 'run', 'out', 'bin'})
# matches:
# `// noqa`
# `// noqa: NAR017, NAR020`
NOQA = re.compile(r'//\s*noqa(?::\s*(?P<codes>(?:[A-Z0-9]+(?:-[a-z]+)?[, ]*)+))?')
# matches:
# `NOPMD`
# `CHECKSTYLE:OFF`
# `spotless:on`
# `@formatter:off`
# `noqa: NAR017`
# `noinspection unchecked`
# rejects:
# `the plan file`
PRAGMA = re.compile(
    r'^(?:NOPMD|CHECKSTYLE:(?:ON|OFF)|spotless:(?:on|off)|@formatter:(?:on|off)|noinspection\b|noqa\b)',
)
# matches:
# `----------`
# `==========`
DIVIDER = re.compile(r'^[-=#~*/]{4,}$')
# a text block, a string or character literal, a // comment, or a /* comment. The literals are matched so that a // or
# /* inside one isn't parsed as a comment
# matches:
# `"""` then a text block then `"""`
# `"a // b"`
# `'"'`
# `// a comment`
# `/** a javadoc */`
JAVA_TOKEN = re.compile(
    r'"""(?:\\.|[^\\])*?(?:"""|\Z)'
    r'|"(?:\\.|[^"\\\n])*"?'
    r"|'(?:\\.|[^'\\\n])*'?"
    r'|//[^\n]*'
    r'|/\*.*?(?:\*/|\Z)',
    re.DOTALL,
)


def discoverJava(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for target in paths:
        candidates = wording.findFiles(target, '*.java') if target.is_dir() else [target]
        found.extend(path for path in candidates if path.suffix == '.java' and not SKIPPED_DIRS & set(path.parts))
    return found


def readCommentPassages(source: str, _suffix: str = '.java') -> list[Passage]:
    return [passage for block in groupBlocks(lexComments(source)) for passage in blockPassages(block)]


def mapChangeSpans(checked_file: Path) -> Spans:
    """Map each line of a comment passage to every line of the passage. Those lines count for --since.

    Returns:
        A map from each line to the lines of the line's passage. Empty for a file that cannot be read.
    """
    try:
        source = checked_file.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return {}
    found = readCommentPassages(source)
    return {line: frozenset(passage.lines) for passage in found for line in passage.lines}


def measureSource(source: str, _suffix: str = '.java') -> ProseSize:
    """Count the code lines, the comment words and the docstring words of one Java file.

    A code line is a line that isn't blank once each comment is replaced by spaces. The words of a javadoc are docstring
    words, and the words of the other comments are comment words.
    """
    comment_words = 0
    docstring_words = 0
    for block in groupBlocks(lexComments(source)):
        words = sum(len(passage.text.split()) for passage in blockPassages(block))
        if block[0].kind is CommentKind.JAVADOC:
            docstring_words += words
        else:
            comment_words += words
    code_lines = sum(1 for line in stripComments(source).splitlines() if line.strip())
    return ProseSize(code_lines, comment_words, docstring_words)


def stripComments(source: str) -> str:
    """Replace each comment with spaces, and keep each line break, so each line of code stays at the line."""
    return JAVA_TOKEN.sub(
        lambda token: re.sub(r'[^\n]', ' ', token[0]) if token[0].startswith('/') else token[0],
        source,
    )


def listRepeatableSentences(source: str, _suffix: str = '.java') -> list[tuple[int, str]]:
    """List the sentences of the comments and the javadocs, each with the first line of the sentence's passage.

    A passage that starts at a block tag of a javadoc, such as `@param` or `@return`, isn't listed. Two methods often
    share the text of a tag for one parameter, and the shared text isn't a refactor candidate.
    """
    tag_lines = {
        number
        for comment in lexComments(source)
        if comment.kind is CommentKind.JAVADOC
        for number, raw_text in comment.texts
        if cleanBlockLine(raw_text).startswith('@')
    }
    return [
        (passage.lines[0], sentence)
        for passage in readCommentPassages(source)
        if passage.lines[0] not in tag_lines
        for sentence in refactors.splitSentences(passage.text)
    ]


def lexComments(source: str) -> list[Comment]:
    """Find every comment, skipping string literals, character literals, and text blocks."""
    newlines = [index for index, char in enumerate(source) if char == '\n']
    comments: list[Comment] = []
    for token in JAVA_TOKEN.finditer(source):
        text = token[0]
        if not text.startswith('/'):
            continue
        start = token.start()
        line_index = bisect.bisect_left(newlines, start)
        line_start = newlines[line_index - 1] + 1 if line_index else 0
        trailing = bool(source[line_start:start].strip())
        if text.startswith('//'):
            comments.append(Comment(CommentKind.LINE, ((line_index + 1, text[2:]),), start - line_start, trailing))
            continue
        body = text[2:-2] if text.endswith('*/') and len(text) >= 4 else text[2:]
        kind = CommentKind.JAVADOC if body.startswith('*') and body.strip('*').strip() else CommentKind.BLOCK
        texts = tuple((line_index + 1 + offset, part) for offset, part in enumerate(body.removeprefix('*').split('\n')))
        comments.append(Comment(kind, texts, start - line_start, trailing))
    return comments


def groupBlocks(comments: list[Comment]) -> list[list[Comment]]:
    """Group whole-line // comments on consecutive lines at one column. Every other comment is one block."""
    blocks: list[list[Comment]] = []
    for comment in comments:
        previous = blocks[-1][-1] if blocks else None
        joins = (
            previous is not None
            and comment.kind is CommentKind.LINE
            and previous.kind is CommentKind.LINE
            and not comment.trailing
            and not previous.trailing
            and comment.column == previous.column
            and comment.first_line == previous.last_line + 1
        )
        if joins:
            blocks[-1].append(comment)
        else:
            blocks.append([comment])
    return blocks


def blockPassages(block: list[Comment]) -> list[Passage]:
    """Split one comment block into passages of prose.

    A blank line, a pragma, a divider, or a list item starts a new passage. `<p>`, `<li>`, and each block tag start one
    too in javadoc, and a `<pre>` sample is not prose.
    """
    passages: list[Passage] = []
    current: Passage | None = None
    in_sample = False
    in_tag = False
    javadoc = block[0].kind is CommentKind.JAVADOC
    for number, raw_text in (pair for comment in block for pair in comment.texts):
        text = raw_text.strip() if block[0].kind is CommentKind.LINE else cleanBlockLine(raw_text)
        if javadoc:
            in_sample, text = stripSample(in_sample, text)
            in_tag, text = closeInlineTag(in_tag, text)
        breaks, list_item, text = splitMarkup(text, javadoc=javadoc)
        if not text or PRAGMA.search(text) or DIVIDER.match(text):
            current = None
            continue
        if breaks or list_item or current is None:
            current = Passage((number,), (text,), list_item)
            passages.append(current)
        else:
            current = current.extendedBy(number, text)
            passages[-1] = current
    return passages


def cleanBlockLine(raw_text: str) -> str:
    """Remove the leading `*` of a line of a block comment or javadoc."""
    text = raw_text.strip()
    return text.removeprefix('*').strip() if text.startswith('*') else text


def stripSample(in_sample: bool, text: str) -> tuple[bool, str]:
    """Blank the lines of a `<pre>` sample, and return whether the next line is still in the sample."""
    if '<pre>' in text or in_sample:
        return '</pre>' not in text, ''
    return False, text


def closeInlineTag(in_tag: bool, text: str) -> tuple[bool, str]:
    """Turn the part of an inline tag on each line into backticks, for a tag such as `{@code ...}` over two lines.

    Returns:
        Whether a tag is still open at the end of the line, and the text with each part of the tag in backticks.
    """
    # matches:
    # `the reader of {@link PlanReader#read(Path,`
    # rejects:
    # `the reader of {@link PlanReader}`
    OPEN_TAG = re.compile(r'\{@(?:code|literal|link|linkplain|value)\b([^}]*)$')
    if in_tag:
        close = text.find('}')
        if close == -1:
            return True, f'`{text}`' if text else ''
        text = f'`{text[:close].strip()}`{text[close + 1 :]}'
    if opened := OPEN_TAG.search(text):
        part = opened[1].strip()
        return True, text[: opened.start()] + (f'`{part}`' if part else '')
    return False, text


def splitMarkup(text: str, *, javadoc: bool) -> tuple[bool, bool, str]:
    """Turn inline javadoc markup into backticks and plain text.

    Returns:
        Whether the line starts a new passage, whether the line opens a list item, and the plain text.
    """
    # matches:
    # `{@code List.copyOf}`
    # `{@link PlanReader#read(Path)}`
    # `{@linkplain PlanReader the reader}`
    INLINE_TAG = re.compile(r'\{@(code|literal|link|linkplain|value)\s+([^}]*)\}')
    # matches:
    # `@param planPath where the plan file is`
    # `@throws PlanException when the file has no machine count`
    # `@return the plans, sorted by name`
    NAMED_TAG = re.compile(r'^@(?:param|throws|exception)\s+\S+\s*|^@(?:return|deprecated)\b\s*')
    DROPPED_TAG = re.compile(r'^@(?:see|since|author|version|serial\w*|apiNote|implNote|implSpec|hidden)\b')
    list_item = bool(re.match(r'^[-*]\s', text))
    if not javadoc:
        return False, list_item, text

    if DROPPED_TAG.match(text):
        return True, False, ''
    breaks = bool(re.match(r'^<p>', text, re.IGNORECASE))
    if tag := NAMED_TAG.match(text):
        breaks = True
        text = text[tag.end() :]
    list_item = list_item or bool(re.match(r'^<li>', text, re.IGNORECASE))
    text = INLINE_TAG.sub(inlineSpan, text)
    text = re.sub(r'</?code>', '`', text)
    text = re.sub(r'<[^>]+>', ' ', text)
    return breaks, list_item, ' '.join(text.split())


def inlineSpan(inline: re.Match[str]) -> str:
    """Write an inline tag as a span in backticks.

    A name in a `{@code}`, `{@link}` or `{@linkplain}` tag is written with the tag: `` `{@link #lang}` ``. reviewPairs()
    of agentverbs.py reads the tag as the bare name. For other content, the span has the content only: `` `"/"` `` for
    `{@code "/"}`.
    """
    # matches:
    # `#lang`
    # `ModifierKind`
    # `PlanReader#read(Path) the reader`
    # rejects:
    # `"/"`
    # `-1`
    # `(a + b)`
    NAME = re.compile(r'#?[A-Za-z_$][\w$]*(?:[.#][A-Za-z_$][\w$]*)*(?:\([^)]*\))?(?:\s+[^}]+)?')
    tag, content = inline[1], inline[2].strip()
    is_name = NAME.fullmatch(content) and content not in ('null', 'true', 'false', 'this')
    if tag in ('code', 'link', 'linkplain') and is_name and (tag != 'code' or ' ' not in content):
        return f'`{{@{tag} {content}}}`'
    return f'`{content}`'


def readCommentBlocks(source: str, _suffix: str = '.java') -> list[list[Line]]:
    """Read the whole-line comments and javadoc of one Java source as blocks of lines, for the re-wrap."""
    lines = source.split('\n')
    blocks: list[list[Line]] = []
    for block in groupBlocks(lexComments(source)):
        if block[0].trailing:
            continue
        if block[0].kind is CommentKind.LINE:
            blocks.append([slashLine(lines, comment) for comment in block])
        elif block[0].kind is CommentKind.JAVADOC:
            blocks.append(javadocLines(lines, block[0]))
    return blocks


def slashLine(lines: list[str], comment: Comment) -> Line:
    """Read one whole-line `//` comment. A pragma, a divider and a line with `// noqa` are fixed."""
    raw = lines[comment.first_line - 1]
    body = raw[comment.column + 2 :]
    text = body.strip()
    margin = raw[: comment.column + 2] + body[: len(body) - len(body.lstrip())]
    fixed = bool(PRAGMA.search(text) or DIVIDER.match(text) or NOQA.search(raw))
    return Line(comment.first_line, margin, text, fixed)


def javadocLines(lines: list[str], comment: Comment) -> list[Line]:
    """Read the lines of one javadoc, each with the `*` margin.

    The lines with `/**` or `*/`, the lines of a `<pre>` sample and a line of HTML tags alone, such as `<p>` or `<ul>`,
    are fixed. A block tag opens a paragraph, in the layout of the GTNH Eclipse formatter: the names of the `@param`
    tags padded to the longest name, and the next lines of a tag under the description of the tag. An HTML tag opens a
    paragraph too.
    """
    # matches:
    # `     * the plan file`
    # rejects:
    # `    /** the plan file`
    MARGIN = re.compile(r'^\s*\*(?!/)\s*')
    # matches:
    # `<p>`
    # `</li></ul>`
    TAGS_ALONE = re.compile(r'^(?:</?\w+[^>]*>\s*)+$')
    # a block tag with a description, and the name of a `@param` or `@throws` tag
    # matches:
    # `@param planPath where the plan file is`
    # `@throws PlanException when the file has no machine count`
    # `@return the plans, sorted by name`
    # rejects:
    # `@deprecated`
    # `@param planPath`
    TAG = re.compile(r'^(?P<tag>@(?:param|throws|exception)\s+\S+|@(?!(?:param|throws|exception)\b)\w+)\s+(?=\S)')
    tags = [TAG.match(cleanBlockLine(lines[number - 1])) for number, _raw in comment.texts]
    params = [tag['tag'].split()[1] for tag in tags if tag and tag['tag'].startswith('@param')]
    name_width = max(map(len, params), default=0)
    block: list[Line] = []
    in_sample = False
    for number, _raw in comment.texts:
        raw = lines[number - 1]
        margin = MARGIN.match(raw)
        text = raw[margin.end() :].rstrip() if margin else raw.strip()
        sample = in_sample or '<pre>' in text
        in_sample = sample and '</pre>' not in text
        fixed = margin is None or '/**' in raw or '*/' in raw or sample or TAGS_ALONE.match(text) is not None
        tag = TAG.match(text) if margin and not fixed else None
        if margin is None or tag is None:
            fixed = fixed or text.startswith('@')
            hang = 0 if text.startswith('<') else None
            block.append(Line(number, margin[0] if margin else '', text, fixed, hang))
            continue
        words = tag['tag'].split()
        if words[0] == '@param':
            words[1] = words[1].ljust(name_width)
        prefix = ' '.join(words) + ' '
        continuation = margin[0] + ' ' * len(prefix)
        block.append(Line(number, margin[0] + prefix, text[tag.end() :], hang=0, continuation=continuation))
    return block


### vocabulary #########################################################################################


class CommentKind(Enum):
    LINE = 'line'
    BLOCK = 'block'
    JAVADOC = 'javadoc'


@dataclass(frozen=True)
class Comment:
    """A `Comment` is one comment as written. `texts` has the line number and the text of each line of the comment."""

    kind: CommentKind
    texts: tuple[tuple[int, str], ...]
    column: int
    trailing: bool

    @property
    def first_line(self) -> int:
        return self.texts[0][0]

    @property
    def last_line(self) -> int:
        return self.texts[-1][0]
