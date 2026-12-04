"""Read the comments and docstrings of a Python file as passages, for the prose checks of every language.

Each language of Narrative has a module named codeprose.py, and the language's skill directory has that module beside
agentverbs.py and wording.py. The prose checks read source files only through the names below, so the checks run on any
language with a codeprose.py. verifycore.py has the names and their types in `CommentReader`, and verify.py exits when a
name is missing. The second argument of each function is the suffix of the file, for a codeprose.py that reads several
languages.

- `GIT_PATTERNS`: the git pathspecs of the source files of the language
- `NOQA`: the comment that silences a finding on one line
- `readCommentPassages()`: the comments and docstrings of one source file, as passages
- `readCommentBlocks()`: the comments and docstrings of one source file, as blocks of lines for the re-wrap of rewrap.py
- `mapChangeSpans()`: the lines that count for --since, by line
- `measureSource()`: the code lines, the comment words and the docstring words of one source file
- `listRepeatableSentences()`: the sentences of the comments and docstrings, for the refactor candidates of verify.py. A
  section of a docstring, such as `Args:`, isn't listed

In a Python file, a passage is a run of whole-line comments at one column, one trailing comment, or a run of docstring
lines. A block for the re-wrap is a run of whole-line comments at one column, or one docstring. A trailing comment is
never re-wrapped.

Usage, from a script in this directory:
    import codeprose
    passages = codeprose.readCommentPassages(Path('loader.py').read_text(encoding='utf-8'), '.py')
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
from pathlib import Path

import refactors
from prose import Passage
from rewrap import Line
from wording import ProseSize, Spans


### standard library only. checks.py imports this, and checks.py runs wherever python3 does

GIT_PATTERNS = ('*.py',)
# the tokens of the layout of a line, which don't make the line a code line
LAYOUT_TOKENS = frozenset(
    {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER},
)
# matches:
# `# noqa`
# `# noqa: NAR017, NAR020`
NOQA = re.compile(r'#\s*noqa(?::\s*(?P<codes>(?:[A-Z0-9]+(?:-[a-z]+)?[, ]*)+))?')
PRAGMA = re.compile(r'(?:noqa|type:|pragma|fmt:|ruff:|pylint:|mypy:)')
# Google-style docstring sections, whose indented entries are prose
SECTION_HEADER = re.compile(r'(?:Args|Arguments|Returns|Yields|Raises|Attributes|Notes?):$')
# the sections whose entries open with a name, such as `plan_path: where the plan file is`. Each entry is a paragraph,
# and the next lines of an entry hang by 4 columns
NAMED_SECTION = re.compile(r'(?:Args|Arguments|Raises|Attributes):$')


def readCommentPassages(source: str, _suffix: str = '.py') -> list[Passage]:
    """Read every comment passage and every docstring passage of one Python file.

    For a file that does not parse, such as a file in the middle of an edit, the list has only the comment passages.
    """
    comments = commentPassages(source)
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return comments
    return [*comments, *docstringPassages(tree)]


def measureSource(source: str, _suffix: str = '.py') -> ProseSize:
    """Count the code lines, the comment words and the docstring words of one Python file.

    A code line is a line outside a docstring with a token other than a comment. A word is a run of characters between
    spaces. The `#` of a comment isn't a word. For a file that doesn't parse, such as a file in the middle of an edit,
    the code lines are the lines that aren't blank or a comment, and the docstring words are 0.
    """
    comment_words = sum(len(token.string.lstrip('#').split()) for token in commentTokens(source))
    try:
        literals = docstringLiterals(ast.parse(source))
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (SyntaxError, tokenize.TokenError):
        rough_lines = sum(1 for line in source.splitlines() if line.strip() and not line.lstrip().startswith('#'))
        return ProseSize(rough_lines, comment_words, 0)
    docstring_lines = {line for literal in literals for line in range(literal.lineno, (literal.end_lineno or 0) + 1)}
    code_lines = {
        line
        for token in tokens
        if token.type not in LAYOUT_TOKENS
        for line in range(token.start[0], token.end[0] + 1)
        if line not in docstring_lines
    }
    docstring_words = sum(len(str(literal.value).split()) for literal in literals)
    return ProseSize(len(code_lines), comment_words, docstring_words)


def listRepeatableSentences(source: str, _suffix: str = '.py') -> list[tuple[int, str]]:
    """List the sentences of the comment passages, and of the docstrings outside a section such as `Raises:`. A sentence
    of a comment has the first line of the passage, and a sentence of a docstring has the first line of the docstring.

    Returns:
        The sentences, the comments first, or nothing for a file that doesn't parse.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    found: list[tuple[int, str]] = []
    for passage in commentPassages(source):
        found.extend((passage.lines[0], sentence) for sentence in refactors.splitSentences(' '.join(passage.texts)))
    for literal in docstringLiterals(tree):
        for paragraph in str(literal.value).split('\n\n'):
            if SECTION_HEADER.match(paragraph.strip().split('\n')[0]):
                continue
            found.extend((literal.lineno, sentence) for sentence in refactors.splitSentences(paragraph))
    return found


def commentPassages(source: str) -> list[Passage]:
    """Group comments into passages: a run of whole-line comments at one column, or one trailing comment.

    Returns:
        The passages in line order.
    """
    passages: list[Passage] = []
    run_column = -1
    for token in commentTokens(source):
        text = token.string.lstrip('#').strip()
        whole_line = token.line[: token.start[1]].strip() == ''
        if not text or PRAGMA.match(text):
            run_column = -1
            continue
        joins_run = (
            whole_line and passages and run_column == token.start[1] and passages[-1].lines[-1] == token.start[0] - 1
        )
        if joins_run:
            passages[-1] = passages[-1].extendedBy(token.start[0], text)
        else:
            passages.append(Passage((token.start[0],), (text,)))
        run_column = token.start[1] if whole_line else -1
    return passages


def commentTokens(source: str) -> list[tokenize.TokenInfo]:
    """List the comment tokens of a Python file, in line order.

    A file that does not tokenize, such as an excerpt cut inside a block, is read one line at a time. A line inside a
    triple-quoted string can then be read as a comment.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, SyntaxError):
        lines = enumerate(source.splitlines(keepends=True), start=1)
        return [token for number, line in lines for token in lineComments(number, line)]
    return [token for token in tokens if token.type == tokenize.COMMENT]


def lineComments(number: int, line: str) -> list[tokenize.TokenInfo]:
    """Read the comment of one line alone, numbered as line `number` of the file."""
    found: list[tokenize.TokenInfo] = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(line).readline):
            if token.type == tokenize.COMMENT:
                found.append(token._replace(start=(number, token.start[1]), end=(number, token.end[1])))
    except (tokenize.TokenError, SyntaxError):
        # the tokens end early on a line that opens a bracket or a string. The comments found before that point are kept
        pass
    return found


def docstringPassages(tree: ast.Module) -> list[Passage]:
    passages: list[Passage] = []
    for literal in docstringLiterals(tree):
        previous_offset = -2
        for offset, text in proseLines(str(literal.value)):
            number = literal.lineno + offset
            if offset == previous_offset + 1:
                passages[-1] = passages[-1].extendedBy(number, text)
            else:
                passages.append(Passage((number,), (text,)))
            previous_offset = offset
    return passages


def docstringLiterals(tree: ast.Module) -> list[ast.Constant]:
    """Find the string literal of the docstring of each module, class, and function."""
    literals: list[ast.Constant] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if ast.get_docstring(node) is None or not isinstance(node.body[0], ast.Expr):
            continue
        literal = node.body[0].value
        if isinstance(literal, ast.Constant) and isinstance(literal.value, str):
            literals.append(literal)
    return literals


def proseLines(docstring: str) -> list[tuple[int, str]]:
    """Pick the sentences out of a docstring, leaving out pasted samples.

    A line indented past the body is a sample, such as a table or program output, unless the line is an entry under a
    section header such as `Returns:`.

    Returns:
        Line offset within the docstring, and the stripped line.
    """
    raw_lines = docstring.splitlines()
    body = [line for line in raw_lines[1:] if line.strip()]
    margin = min((len(line) - len(line.lstrip()) for line in body), default=0)
    picked: list[tuple[int, str]] = []
    in_section = False
    for offset, line in enumerate(raw_lines):
        stripped = line.strip()
        if not stripped or stripped.startswith(('$', '>>>')):
            continue
        indent = len(line) - len(line.lstrip())
        if offset == 0 or indent <= margin:
            in_section = SECTION_HEADER.match(stripped) is not None
            picked.append((offset, stripped))
        elif in_section:
            picked.append((offset, stripped))
    return picked


def mapChangeSpans(checked_file: Path) -> Spans:
    """Map a line of a Python file to the lines that count for --since when a finding is on that line.

    A finding on the line of a `def` or `class` counts for every line of the definition. A finding on a line of a
    comment or docstring passage counts for every line of the passage. Any other line counts for itself, and is not in
    the map.

    Returns:
        The lines of the definition or the passage, by line. Empty for a file that cannot be read or parsed.
    """
    try:
        source = checked_file.read_text(encoding='utf-8')
        tree = ast.parse(source)
    except (OSError, UnicodeDecodeError, SyntaxError):
        return {}

    spans: Spans = {}
    for passage in [*commentPassages(source), *docstringPassages(tree)]:
        spans.update(dict.fromkeys(passage.lines, frozenset(passage.lines)))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) and node.end_lineno is not None:
            spans[node.lineno] = frozenset(range(node.lineno, node.end_lineno + 1))
    return spans


def readCommentBlocks(source: str, _suffix: str = '.py') -> list[list[Line]]:
    """Read the comments and docstrings of one Python file as blocks of lines, for the re-wrap.

    For a file that does not parse, the list has only the comment blocks.
    """
    lines = source.split('\n')
    blocks = hashBlocks(lines, commentTokens(source))
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return blocks
    return [*blocks, *(docstringBlock(lines, literal) for literal in docstringLiterals(tree))]


def hashBlocks(lines: list[str], tokens: list[tokenize.TokenInfo]) -> list[list[Line]]:
    """Group the whole-line `#` comments on consecutive lines at one column into blocks.

    A divider such as `### vocabulary ###`, a shebang, a pragma, and a line with `# noqa` are fixed.
    """
    # matches:
    # `### vocabulary ####`
    # `#!/usr/bin/env python3`
    # rejects:
    # `# the plan file`
    FIXED_START = re.compile(r'^#[#!]')
    blocks: list[list[Line]] = []
    columns: list[int] = []
    for token in tokens:
        row, column = token.start
        if lines[row - 1][:column].strip():
            continue
        body = token.string[1:]
        text = body.strip()
        margin = lines[row - 1][:column] + '#' + body[: len(body) - len(body.lstrip())]
        fixed = bool(FIXED_START.match(token.string) or PRAGMA.match(text) or NOQA.search(token.string))
        line = Line(row, margin, text, fixed)
        if blocks and columns[-1] == column and blocks[-1][-1].number == row - 1:
            blocks[-1].append(line)
        else:
            blocks.append([line])
            columns.append(column)
    return blocks


def docstringBlock(lines: list[str], literal: ast.Constant) -> list[Line]:
    """Read the lines of one docstring as a block, from the line of the opening quotes.

    The opening quotes stay on the first word, and closing quotes after text stay on the last word. The quotes alone on
    a line, a one-line docstring, a section header such as `Returns:`, and a line of a doctest or a shell command are
    fixed. An entry of a section opens a paragraph: in `Args:` each entry, and in `Returns:` the first line after the
    header or after a blank line.
    """
    QUOTES = ('"""', "'''")
    first_row, column = literal.lineno, literal.col_offset
    last_row = literal.end_lineno if literal.end_lineno is not None else first_row
    body = [line for line in lines[first_row:last_row] if line.strip()]
    margin_width = min((len(line) - len(line.lstrip()) for line in body), default=column)
    opening = lines[first_row - 1][column:].rstrip()
    one_line = first_row == last_row or opening.endswith(QUOTES)
    block = [Line(first_row, lines[first_row - 1][:column], opening, fixed=one_line)]
    entry_indent: int | None = None
    named = False
    opens_entry = False
    for row in range(first_row + 1, last_row + 1):
        raw = lines[row - 1]
        text = raw.strip()
        margin = raw[: len(raw) - len(raw.lstrip())]
        fixed = text in QUOTES or text.startswith(('$', '>>>', '...')) or NOQA.search(raw) is not None
        hang: int | None = None
        if not text:
            opens_entry = True
        elif len(margin) <= margin_width:
            entry_indent = None
            if SECTION_HEADER.match(text):
                fixed, entry_indent, opens_entry = True, -1, True
                named = NAMED_SECTION.match(text) is not None
        elif entry_indent is not None:
            entry_indent = len(margin) if entry_indent == -1 else entry_indent
            if len(margin) == entry_indent and (named or opens_entry):
                hang = 4 if named else 0
            opens_entry = False
        block.append(Line(row, margin, text, fixed, hang))
    return block
