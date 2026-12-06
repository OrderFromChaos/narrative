"""Find the refactor candidates of Prose review in nar:core, in the code of every language of Narrative.

A refactor candidate is a comment or a piece of code that a code change often makes simpler:
- a comment on a field, which can often be a name or a type
- a sentence of a comment or a docstring at two or more places, which can often be a shared function or a constant
- a function body with the shape of another body, which can often be a shared function

In each language, `findFieldComments()` and `computeFunctionShapes()` of codeshape.py find the fields and the function
bodies of a file, and `listRepeatableSentences()` of codeprose.py returns the sentences. `groupRepeatedSentences()` and
`groupShapes()` group the sentences and the shapes of all the files. `scanBraceBlocks()` and the functions after it read
the blocks of Java, C, C++, JavaScript, and TypeScript. Entries of the list, with the lines that use a field below a
field comment:

    src/billing/invoice.py:14: field comment: the invoice that this credit note was issued for
        invoice.py:40: return note.credit_for
    src/billing/export.py:22: at 2 places (also report.py:31): Amounts are in cents of the currency of the invoice.
    src/billing/export.py:57: same shape as report.py:88 writeTotals(): writeLines()

Usage, from a script in this directory:
    import refactors
    blocks = refactors.scanBraceBlocks(code, frozenset({'class', 'interface', 'enum', 'record'}))
    entries = refactors.groupShapes([(path, shape) for shape in refactors.findBraceFunctions(code, blocks)], None)
"""

from __future__ import annotations

import itertools
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from enum import Enum
from pathlib import Path
from typing import Protocol

from prose import Passage


### this module imports only the standard library. The verify.py of each language imports this module, and verify.py
### runs wherever python3 does

# a shorter sentence at two places, such as `the file is missing`, is usually a fact of two functions
REPEATED_SENTENCE_WORDS = 5
# a body of two statements, such as a read and a return, has the shape of many unrelated bodies
SHAPE_STATEMENTS = 3
CONTEXT_LINES = 5
# a string, a character, or a template literal, so a brace inside one isn't read as a brace of a block. matches: `"""`
# then a text block then `"""`
# `"a { b"`
# `'{'`
# `` `total: ${total}` ``
LITERAL = re.compile(
    r'"""(?:\\.|[^\\])*?(?:"""|\Z)'
    r'|"(?:\\.|[^"\\\n])*"?'
    r"|'(?:\\.|[^'\\\n])*'?"
    r'|`(?:\\.|[^`\\])*`?',
    re.DOTALL,
)
# the literals that computeBraceShape() blanks beside the strings. matches:
# `42`
# `0x1F`
# `3.5e-2f`
# `null`
VALUE_LITERAL = re.compile(r'\b(?:\d[\w.]*(?:[eE][-+]?\d+)?|true|false|null|nullptr)\b')
# an identifier and the character before the identifier, so a name after `.` stays in a shape
NAME = re.compile(r'(?P<before>\.?)(?P<name>\b[A-Za-z_$][\w$]*)')
# a function name before the parenthesis of the parameters. matches: `total(` in
# `public int total(List<Line> lines) throws IOException` `bar(` in `int Foo::bar() const`
CALLED = re.compile(r'(?P<name>[A-Za-z_$][\w$]*)\s*\(')
# an annotation or a decorator, such as `@SerializedName("id")`, so the parentheses of the annotation don't make a field
# look like a method
ANNOTATION = re.compile(r'@[\w.]+(?:\([^()]*\))?')
# a label of the members of a C++ class. matches:
# `public:`
# rejects:
# `public::`
ACCESS_LABEL = re.compile(r'\b(?:public|private|protected)\s*:(?!:)')
# the words that open a block whose functions are at the top level, such as `namespace billing {`
CONTAINER_WORDS = frozenset({'namespace', 'extern'})
# the first word of a declaration other than a field in the body of a type
NOT_FIELD = frozenset({'using', 'typedef', 'friend', 'static_assert', 'import', 'package', 'export'})
# the end of the type and the name of a field. matches: `=` in `int count = 0;` `:` in `count: number;` and in
# `int bits : 3;` `[` in `int rows[4];`
# rejects:
# `==` in `bool operator==(const Plan& rhs) const;`
# `::` in `std::vector<int> lines;`
DECLARATION_END = re.compile(r'(?<![=!<>])=(?!=)|;|(?<!:):(?!:)|\[')
# the words before `(` of a block that isn't a function, such as `if (ready) {`
CONTROL_WORDS = frozenset({'if', 'for', 'while', 'switch', 'catch', 'synchronized', 'foreach', 'try', 'do', 'with'})
# the keywords of the languages with braces, which stay in a shape
# fmt: off
KEYWORDS = frozenset({
    'abstract', 'async', 'await', 'break', 'case', 'catch', 'class', 'const', 'continue', 'default', 'delete', 'do',
    'else', 'enum', 'export', 'extends', 'final', 'finally', 'for', 'function', 'goto', 'if', 'implements', 'import',
    'in', 'instanceof', 'interface', 'let', 'new', 'of', 'package', 'private', 'protected', 'public', 'record',
    'return', 'sizeof', 'static', 'struct', 'super', 'switch', 'synchronized', 'this', 'throw', 'throws', 'try',
    'typeof', 'union', 'var', 'void', 'volatile', 'while', 'yield',
})
# fmt: on


def groupRepeatedSentences(
    found: Sequence[tuple[Place, str]],
    changed: Mapping[Path, set[int]] | None,
) -> list[Candidate]:
    """List each sentence of REPEATED_SENTENCE_WORDS or more words at two or more places. Sentences with the same places
    are one entry, such as the shared Args: text of two functions.

    `found` has each sentence of each file with the place of the sentence, in file order and then in the order of
    `listRepeatableSentences()`. `changed`, with --since, keeps a group with a changed copy.

    Returns:
        One entry for each group, at the first place of the group, with the other places in the text.
    """
    # the key of both maps is the sentence in lower case with single spaces
    places: dict[str, list[Place]] = {}
    first_wording: dict[str, str] = {}
    for place, sentence in found:
        if len(sentence.split()) < REPEATED_SENTENCE_WORDS:
            continue
        key = ' '.join(sentence.lower().split())
        places.setdefault(key, []).append(place)
        first_wording.setdefault(key, sentence)
    # `order` is the place of the first sentence of a group in `found`, and the entries are in that order. sorted() is
    # stable, so the sentences of a group are in the order of `found` too
    repeated = sorted(
        ((tuple(sorted(set(copies))), order, first_wording[key]) for order, (key, copies) in enumerate(places.items())),
        key=lambda item: item[0],
    )
    ordered: list[tuple[int, Candidate]] = []
    for spots, grouped in itertools.groupby(repeated, key=lambda item: item[0]):
        if len(spots) < 2:
            continue
        if changed is not None and not any(spot.line in changed.get(spot.path.resolve(), ()) for spot in spots):
            continue
        members = list(grouped)
        sentences = [sentence for _, _, sentence in members]
        first, *others = spots
        also = ', '.join(f'{other.path.name}:{other.line}' for other in others)
        shown = sentences[0] if len(sentences) == 1 else f'{sentences[0]} (and {len(sentences) - 1} more sentences)'
        text = f'at {len(others) + 1} places (also {also}): {shown}'
        ordered.append((members[0][1], Candidate(first.path, first.line, text, ())))
    entries = [entry for _, entry in sorted(ordered, key=lambda pair: pair[0])]
    return entries


def groupShapes(
    found: Sequence[tuple[Path, FunctionShape]],
    changed: Mapping[Path, set[int]] | None,
) -> list[Candidate]:
    """List each function whose body has the shape of the body of another function.

    `changed`, with --since, keeps a group with a changed line in one of the functions.

    Returns:
        One entry for each shape, at the first function of the shape, with the other functions in the text.
    """
    placed = sorted(
        ((Place(path, function.line), function) for path, function in found),
        key=lambda pair: pair[1].shape,
    )
    entries: list[Candidate] = []
    for _, grouped in itertools.groupby(placed, key=lambda pair: pair[1].shape):
        functions = list(grouped)
        if len(functions) < 2:
            continue
        if changed is not None and not any(
            changed.get(place.path.resolve(), set()) & set(function.lines) for place, function in functions
        ):
            continue
        (first_place, first), *others = sorted(functions, key=lambda pair: pair[0])
        also = ', '.join(f'{place.path.name}:{place.line} {function.name}()' for place, function in others)
        entries.append(Candidate(first_place.path, first_place.line, f'same shape as {also}: {first.name}()', ()))
    return entries


def splitSentences(text: str) -> list[str]:
    return [sentence for sentence in re.split(r'(?<=[.!?])\s+', ' '.join(text.split())) if sentence]


def scanBraceBlocks(code: str, type_keywords: frozenset[str]) -> list[BraceBlock]:
    """Find each block between braces of a source without comments, and mark the body of each type and each function.

    A block is the body of a type when a word of `type_keywords`, such as `class` or `struct`, comes before the first
    `(` of the header. A block is the body of a function when the block is in the body of a type or at the top level,
    and the header has `name(`, and doesn't have `=` or `->` outside parentheses. So a lambda and an `if` aren't
    functions. The functions in a `namespace` block are at the top level. A brace in a literal isn't a brace of a block.

    Returns:
        The blocks in the order of the opening braces.
    """
    blocks: list[BraceBlock] = []
    # the index of each open block in `blocks`
    open_blocks: list[int] = []
    header_start = 0
    position = 0
    while position < len(code):
        if literal := LITERAL.match(code, position):
            position = literal.end()
            continue
        char = code[position]
        if char == '{':
            parent = blocks[open_blocks[-1]] if open_blocks else None
            in_type_or_top = parent is None or parent.kind in {BlockKind.TYPE, BlockKind.CONTAINER}
            kind = classifyBlock(code[header_start:position], type_keywords, in_type_or_top=in_type_or_top)
            parent_index = open_blocks[-1] if open_blocks else None
            blocks.append(BraceBlock(kind, header_start, position, len(code), parent_index))
            open_blocks.append(len(blocks) - 1)
            header_start = position + 1
        elif char == '}':
            if open_blocks:
                index = open_blocks.pop()
                blocks[index] = replace(blocks[index], closing=position)
            header_start = position + 1
        elif char == ';':
            header_start = position + 1
        position += 1
    return blocks


def classifyBlock(header: str, type_keywords: frozenset[str], *, in_type_or_top: bool) -> BlockKind:
    """Decide whether the block after `header` is the body of a type, of a function, a namespace, or another block."""
    plain = blankMatches(ANNOTATION, LITERAL.sub(' ', header))
    before_parameters = plain.split('(', 1)[0]
    if set(re.findall(r'[A-Za-z_]\w*', before_parameters)) & type_keywords:
        return BlockKind.TYPE
    if set(re.findall(r'[A-Za-z_]\w*', plain)) & CONTAINER_WORDS and '(' not in plain:
        return BlockKind.CONTAINER
    called = CALLED.search(plain)
    if not (in_type_or_top and called is not None and called['name'] not in CONTROL_WORDS):
        return BlockKind.OTHER
    outside = plain
    while (inner := re.sub(r'\([^()]*\)', '', outside)) != outside:
        outside = inner
    if '=' in outside or '->' in outside:
        return BlockKind.OTHER
    return BlockKind.FUNCTION


def findBraceFunctions(code: str, blocks: Sequence[BraceBlock]) -> list[FunctionShape]:
    """Write the shape of each function body that `scanBraceBlocks()` found, by computeBraceShape().

    Returns:
        The functions with a shape, in source order. The line of a function is the line of the function's name.
    """
    functions: list[FunctionShape] = []
    for block in blocks:
        if block.kind is not BlockKind.FUNCTION:
            continue
        shape = computeBraceShape(code[block.opening + 1 : block.closing])
        called = CALLED.search(blankMatches(ANNOTATION, code[block.header_start : block.opening]))
        if shape is None or called is None:
            continue
        line = code.count('\n', 0, block.header_start + called.start('name')) + 1
        last = code.count('\n', 0, block.closing) + 1
        functions.append(FunctionShape(line, called['name'], range(line, last + 1), shape))
    return functions


def computeBraceShape(body: str) -> str | None:
    """Write the body of a function with each literal and each name blanked, and with single spaces. A keyword of the
    language and a name after `.` stay. Two bodies that differ only in names and literals have the same shape.

    Returns:
        The shape, or None for a body of fewer than SHAPE_STATEMENTS statements at the top level.
    """
    if countStatements(body) < SHAPE_STATEMENTS:
        return None
    blanked = VALUE_LITERAL.sub(' # ', LITERAL.sub(' # ', body))
    blanked = NAME.sub(
        lambda match: match[0] if match['before'] or match['name'] in KEYWORDS else '_',
        blanked,
    )
    return ' '.join(blanked.split())


def countStatements(body: str) -> int:
    """Count the statements at the top level of a body: each `;` and each closed block at depth 0."""
    count = 0
    depth = 0
    position = 0
    while position < len(body):
        if literal := LITERAL.match(body, position):
            position = literal.end()
            continue
        char = body[position]
        if char == '{':
            depth += 1
        elif char == '}':
            depth -= 1
            count += depth == 0
        elif char == ';' and depth == 0:
            count += 1
        position += 1
    return count


def readCommentLines(passages: Iterable[Passage], comments: Iterable[WrittenComment]) -> dict[int, CommentLine]:
    """Read the prose of each line of a comment, by line, and whether the comment has the whole line.

    The prose of a line is the text of the line's passage. A line of a comment without prose, such as `/**` or a pragma,
    has empty text, so a block of comments above a field doesn't end at the line.
    """
    prose_of_line = {
        number: text for passage in passages for number, text in zip(passage.lines, passage.texts, strict=True)
    }
    lines: dict[int, CommentLine] = {}
    for comment in comments:
        for number, _raw in comment.texts:
            # the second line of a block comment after code starts at the margin
            whole_line = not comment.trailing or number != comment.first_line
            lines[number] = CommentLine(prose_of_line.get(number, ''), whole_line)
    return lines


def findBraceFieldComments(
    code: str,
    blocks: Sequence[BraceBlock],
    comment_lines: Mapping[int, CommentLine],
) -> list[FieldComment]:
    """Find the comment of each field in the body of a type: a block of whole-line comments that ends on the line above
    the field and the annotations of the field, or a comment on a line of the field.

    A field is a statement in the body of a type that ends with `;`, once the annotations are left out. The name of the
    field is the last identifier before `DECLARATION_END`, so the name fits `int count;`, `count: number;`,
    `count = 0;`, `int bits : 3;`, and `std::vector<int> lines;`. A statement with `(` or `operator` before the name
    isn't a field. The first statement of the body of an enum has the constants of the enum, and isn't a field.

    Args:
        code: The source without comments, with each line at the line of the source.
        comment_lines: The text of each line of a comment, by line, and whether the comment has the whole line.
    """
    fields: list[FieldComment] = []
    for index, block in enumerate(blocks):
        if block.kind is not BlockKind.TYPE:
            continue
        header = code[block.header_start : block.opening]
        owner_match = re.search(r'\b(?:class|struct|interface|enum|record|union)\s+([A-Za-z_$][\w$]*)', header)
        owner = owner_match[1] if owner_match else ''
        statements = typeBodyStatements(code, index, blocks)
        if re.search(r'\benum\b', header) and statements:
            statements = statements[1:]
        for start, statement in statements:
            named = fieldName(statement)
            if named is None:
                continue
            name, name_offset = named
            first = code.count('\n', 0, start + len(statement) - len(statement.lstrip())) + 1
            line = code.count('\n', 0, start + name_offset) + 1
            lines = set(range(first, line + 1))
            texts: list[str] = []
            above = first - 1
            while above in comment_lines and comment_lines[above].whole_line:
                texts.insert(0, comment_lines[above].text)
                lines.add(above)
                above -= 1
            texts.extend(
                comment_lines[number].text
                for number in range(first, line + 1)
                if number in comment_lines and not comment_lines[number].whole_line
            )
            text = ' '.join(text for text in texts if text)
            if text:
                fields.append(FieldComment(line, owner, name, text, frozenset(lines)))
    return fields


def typeBodyStatements(code: str, type_index: int, blocks: Sequence[BraceBlock]) -> list[tuple[int, str]]:
    """List each statement of the body of a type that ends with `;` at the depth of the body, with the offset of the
    statement. A nested block, such as a method body, ends the statement before the block.
    """
    block = blocks[type_index]
    nested = {child.opening: child.closing for child in blocks if child.parent == type_index}
    statements: list[tuple[int, str]] = []
    start = block.opening + 1
    position = start
    while position < block.closing:
        if position in nested:
            position = nested[position] + 1
            start = position
            continue
        if literal := LITERAL.match(code, position):
            position = literal.end()
            continue
        if code[position] == ';':
            statements.append((start, code[start : position + 1]))
            start = position + 1
        position += 1
    return statements


def fieldName(statement: str) -> tuple[str, int] | None:
    """Find the name of the field of a statement in the body of a type.

    Returns:
        The name and the offset of the name in the statement, or None for a statement that isn't a field.
    """
    plain = blankMatches(ACCESS_LABEL, blankMatches(ANNOTATION, blankMatches(LITERAL, statement)))
    words = plain.split()
    if not words or words[0] in NOT_FIELD:
        return None
    declared_end = DECLARATION_END.search(plain)
    declared = plain[: declared_end.start() if declared_end else len(plain)]
    if '(' in declared or re.search(r'\boperator\b', declared):
        return None
    names = list(re.finditer(r'[A-Za-z_$][\w$]*', declared))
    return (names[-1][0], names[-1].start()) if names else None


def blankMatches(pattern: re.Pattern[str], text: str) -> str:
    return pattern.sub(lambda match: re.sub(r'[^\n]', ' ', match[0]), text)


def findNameUses(
    fields: Mapping[Path, Sequence[FieldComment]],
    codes: Mapping[Path, str],
) -> dict[Place, tuple[str, ...]]:
    """List up to CONTEXT_LINES lines that use each field: the lines with the name in the file of the field, then the
    lines with `.name` in the other files. A line of a comment isn't a use.

    Args:
        fields: The field comments of each file.
        codes: The source of each file without comments, with each line at the line of the source.

    Returns:
        The lines of each field, as `File.java:40: return creditFor;`, by the place of the field.
    """
    # the places of each name, and the places of each name after `.`
    names: dict[str, list[Place]] = {}
    members: dict[str, list[Place]] = {}
    for path, code in codes.items():
        for number, line in enumerate(code.splitlines(), start=1):
            for match in NAME.finditer(blankMatches(LITERAL, line)):
                names.setdefault(match['name'], []).append(Place(path, number))
                if match['before']:
                    members.setdefault(match['name'], []).append(Place(path, number))
    sources = {path: path.read_text(encoding='utf-8', errors='replace').splitlines() for path in codes}
    uses: dict[Place, tuple[str, ...]] = {}
    for field_path, file_fields in fields.items():
        for field in file_fields:
            own = [
                place
                for place in dict.fromkeys(names.get(field.name, []))
                if place.path == field_path and place.line not in field.lines
            ]
            other = [place for place in dict.fromkeys(members.get(field.name, [])) if place.path != field_path]
            shown = [
                f'{place.path.name}:{place.line}: {sources[place.path][place.line - 1].strip()}'
                for place in [*own, *other]
            ]
            uses[Place(field_path.resolve(), field.line)] = tuple(shown[:CONTEXT_LINES])
    return uses


### vocabulary #########################################################################################################


@dataclass(frozen=True, order=True)
class Place:
    path: Path
    line: int


@dataclass(frozen=True)
class Candidate:
    path: Path
    line: int
    text: str
    # the code below the entry in the review list
    context: tuple[str, ...]


@dataclass(frozen=True)
class FieldComment:
    # the line of the name of the field
    line: int
    # the class of the field
    owner: str
    name: str
    text: str
    # the lines of the field and of the comment
    lines: frozenset[int]


@dataclass(frozen=True)
class FunctionShape:
    # the line of the name of the function
    line: int
    name: str
    lines: range
    shape: str


@dataclass(frozen=True)
class Declaration:
    name: str
    kind: DeclarationKind
    # the class, and the method of a parameter or a local, such as `MobOverlayScan.update()`
    owner: str
    # the declared type, or the return type of a method. Empty for a name without a declared type or an annotation
    type: str
    parameter_types: tuple[str, ...]
    line: int
    # a method with `@Override`, or a function with the decorator `override`
    override: bool = False

    def signature(self) -> str:
        match self.kind:
            case DeclarationKind.METHOD | DeclarationKind.FUNCTION:
                return f'({", ".join(item or "?" for item in self.parameter_types)}) -> {self.type or "?"}'
            case DeclarationKind.CLASS:
                return 'class'
            case (
                DeclarationKind.FIELD
                | DeclarationKind.CONSTANT
                | DeclarationKind.PARAMETER
                | DeclarationKind.LOCAL
                | DeclarationKind.RECORD_COMPONENT
                | DeclarationKind.LAMBDA_PARAMETER
            ):
                return self.type or '?'

    def place(self) -> str:
        place = f'{self.kind.value} in {self.owner}' if self.owner else self.kind.value
        return f'{place} override' if self.override else place


@dataclass(frozen=True)
class Scope:
    """A Scope has the classes and the function around a declaration."""

    # the classes from the outermost, such as ('MobOverlayScan', 'Column')
    classes: tuple[str, ...]
    # the method or the function, such as `update()`, or an empty text in a class body or a module
    function: str
    in_lambda: bool = False

    def declare(
        self,
        name: str,
        declared: str,
        parameter_types: tuple[str, ...] = (),
        *,
        kind: DeclarationKind,
        line: int,
        override: bool = False,
    ) -> Declaration:
        """Return the declaration of `name` here. A method, a class and a field belong to the class around them."""
        class_members = {DeclarationKind.METHOD, DeclarationKind.FUNCTION, DeclarationKind.CLASS, DeclarationKind.FIELD}
        in_function = self.function and kind not in class_members
        owner = '.'.join([*self.classes, self.function] if in_function else self.classes)
        return Declaration(name, kind, owner, declared, parameter_types, line, override)


class WrittenComment(Protocol):
    """readCommentLines() reads these properties of a `Comment` of slashcomments.py and of the codeprose.py of Java."""

    @property
    def texts(self) -> tuple[tuple[int, str], ...]: ...

    @property
    def trailing(self) -> bool: ...

    @property
    def first_line(self) -> int: ...


@dataclass(frozen=True)
class CommentLine:
    text: str
    # True for a comment on a line without code, and False for a comment after code
    whole_line: bool


class BlockKind(Enum):
    TYPE = 'type'
    FUNCTION = 'function'
    # a block whose functions are at the top level, such as a `namespace` of C++
    CONTAINER = 'container'
    OTHER = 'other'


class DeclarationKind(Enum):
    CLASS = 'class'
    FIELD = 'field'
    CONSTANT = 'constant'
    METHOD = 'method'
    FUNCTION = 'function'
    PARAMETER = 'parameter'
    LOCAL = 'local'
    RECORD_COMPONENT = 'record component'
    LAMBDA_PARAMETER = 'lambda parameter'


@dataclass(frozen=True)
class BraceBlock:
    kind: BlockKind
    # the offset of the text before the opening brace, from the end of the statement or the block before
    header_start: int
    # the offsets of the braces in the code
    opening: int
    closing: int
    # the index of the enclosing block in the list of scanBraceBlocks(), or None at the top level
    parent: int | None


class ParseError(RuntimeError):
    pass
