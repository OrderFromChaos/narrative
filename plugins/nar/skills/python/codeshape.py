"""Read the structure of the code of a Python file: the shape of the code, the function bodies, and the field comments.

Each language of Narrative has a module named codeshape.py beside codeprose.py. verify.py reads the structure of the
code only through the names below. verifycore.py has the names and their types in `ShapeReader`, and verify.py exits
when a name is missing.

- `computeCodeShape()`: the syntax tree of one source file without the docstrings and the text of each string, for the
  cleanup of verify.py
- `computeFunctionShapes()`: the shape of each function body of one source file, for the refactor candidates
- `findFieldComments()`: the comment of each annotated field of a class, for the refactor candidates
- `listFieldUses()`: the lines that read, set or pass each field, under the entry of the field

checks.py reads the lines that use a name through indexUses() too, for the NAR116 review list.

Usage, from a script in this directory:
    import codeshape
    shapes = codeshape.computeFunctionShapes(Path('loader.py').read_text(encoding='utf-8'), '.py')
"""

from __future__ import annotations

import ast
import copy
import tokenize
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import codeprose
import refactors
from refactors import FieldComment, FunctionShape, Place


### this module imports only the standard library. verify.py and checks.py import this module, and both run wherever
### python3 does


def computeCodeShape(source: str, _suffix: str = '.py') -> str:
    """Write the syntax tree of one Python file without the docstrings and the text of each string. Two files with the
    same shape differ only in comments, docstrings, strings and layout. A string is prose for the rules of nar:core,
    such as an error message or help text. The shape of a file that doesn't parse is the source of the file.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    literals = {id(literal) for literal in codeprose.docstringLiterals(tree)}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            node.body = [
                statement
                for statement in node.body
                if not (isinstance(statement, ast.Expr) and id(statement.value) in literals)
            ]
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            node.value = ''
    return ast.dump(tree)


def computeFunctionShapes(source: str, _suffix: str = '.py') -> list[FunctionShape]:
    """Write the shape of each function body of one Python file by computeBodyShape(), in the order of ast.walk().

    Returns:
        The functions with a shape, or nothing for a file that doesn't parse.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    return [
        FunctionShape(node.lineno, node.name, range(node.lineno, (node.end_lineno or node.lineno) + 1), shape)
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (shape := computeBodyShape(node))
    ]


def findFieldComments(source: str, _suffix: str = '.py') -> list[FieldComment]:
    """Find the comment of each annotated field in a class body: a comment on the line of the field, or a block of
    whole-line comments that ends on the line above the field.

    Returns:
        The field comments, or nothing for a file that doesn't parse.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    comments = {token.start[0]: token for token in codeprose.commentTokens(source)}
    found: list[FieldComment] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for field in node.body:
            if not isinstance(field, ast.AnnAssign):
                continue
            texts: list[str] = []
            lines = {field.lineno}
            above = field.lineno - 1
            while above in comments and wholeLine(comments[above]):
                texts.insert(0, comments[above].string.lstrip('#').strip())
                lines.add(above)
                above -= 1
            if field.lineno in comments and not wholeLine(comments[field.lineno]):
                texts.append(comments[field.lineno].string.lstrip('#').strip())
            text = ' '.join(text for text in texts if text and not codeprose.PRAGMA.match(text))
            if text:
                name = field.target.id if isinstance(field.target, ast.Name) else ''
                found.append(FieldComment(field.lineno, node.name, name, text, frozenset(lines)))
    return found


def listFieldUses(fields: Mapping[Path, Sequence[FieldComment]], /) -> dict[Place, tuple[str, ...]]:
    """List the lines that read, set or pass each field, by UseIndex.listFieldUses(), for each field of `fields`.

    Returns:
        The lines of each field, by the place of the field with the resolved path.
    """
    uses = indexUses(parseFiles(list(fields)))
    listed: dict[Place, tuple[str, ...]] = {}
    for path, file_fields in fields.items():
        for field in file_fields:
            here = Place(path.resolve(), field.line)
            listed[here] = uses.listFieldUses(field.name, field.owner, here)
    return listed


def parseFiles(checked_files: list[Path]) -> list[ParsedFile]:
    """Parse each Python file, and leave out a file that cannot be read or parsed."""
    parsed: list[ParsedFile] = []
    for checked_file in checked_files:
        try:
            source = checked_file.read_text(encoding='utf-8')
            parsed.append(ParsedFile(checked_file, source, ast.parse(source)))
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
    return parsed


def indexUses(parsed: list[ParsedFile]) -> UseIndex:
    """Index each line that uses a name.

    A field has three kinds of use: a keyword argument of a call to the class of the field, a keyword of a class pattern
    of `match`, and an attribute read on any object. A class or a constant has a bare name.
    """
    index = UseIndex({}, {}, {})
    for parsed_file in parsed:
        path = parsed_file.path.resolve()
        index.sources[path] = parsed_file.source.splitlines()
        for node in ast.walk(parsed_file.tree):
            match node:
                case ast.Call(func=ast.Name(id=owner) | ast.Attribute(attr=owner)):
                    for keyword in node.keywords:
                        if keyword.arg is not None:
                            place = Place(path, keyword.value.lineno)
                            index.fields.setdefault(keyword.arg, []).append(FieldUse(place, owner, FieldUseKind.CALL))
                case ast.MatchClass(cls=ast.Name(id=owner) | ast.Attribute(attr=owner)):
                    for attribute in node.kwd_attrs:
                        use = FieldUse(Place(path, node.lineno), owner, FieldUseKind.PATTERN)
                        index.fields.setdefault(attribute, []).append(use)
                case ast.Attribute():
                    use = FieldUse(Place(path, node.lineno), None, FieldUseKind.READ)
                    index.fields.setdefault(node.attr, []).append(use)
                case ast.Name():
                    index.names.setdefault(node.id, []).append(Place(path, node.lineno))
    return index


def computeBodyShape(function: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    """Write the body of a function without the docstring, with each name, string and number blanked. Two bodies that
    differ only in names and literals have the same shape.

    Returns:
        The shape, or None for a body under refactors.SHAPE_STATEMENTS statements.
    """
    body = function.body[1:] if ast.get_docstring(function) is not None else function.body
    if len(body) < refactors.SHAPE_STATEMENTS:
        return None
    blanked = ast.Module(body=copy.deepcopy(body), type_ignores=[])
    for node in ast.walk(blanked):
        if isinstance(node, ast.Name):
            node.id = '_'
        elif isinstance(node, ast.arg):
            node.arg = '_'
        elif isinstance(node, ast.Constant):
            node.value = '_'
        elif isinstance(node, ast.JoinedStr):
            node.values = []
    return ast.dump(blanked)


def wholeLine(token: tokenize.TokenInfo) -> bool:
    return token.line[: token.start[1]].strip() == ''


### vocabulary #########################################################################################################


@dataclass(frozen=True)
class ParsedFile:
    path: Path
    source: str
    tree: ast.Module


class FieldUseKind(Enum):
    CALL = 'call'
    PATTERN = 'pattern'
    READ = 'read'


@dataclass(frozen=True)
class FieldUse:
    place: Place
    # the class of the call or the pattern, and None for an attribute read
    owner: str | None
    kind: FieldUseKind


@dataclass(frozen=True)
class UseIndex:
    fields: dict[str, list[FieldUse]]
    names: dict[str, list[Place]]
    sources: dict[Path, list[str]]

    def listFieldUses(self, name: str, owner: str, declared: Place) -> tuple[str, ...]:
        """List up to CONTEXT_LINES uses of the field `name` of the class `owner`: the calls of the class first, then
        the patterns of the class, then the attribute reads. A keyword of a call to another class isn't a use.
        """
        uses = [use for use in self.fields.get(name, []) if use.owner in {owner, None}]
        # a value of a field is usually checked just above the call that builds the class
        ranked = sorted(uses, key=lambda use: (list(FieldUseKind).index(use.kind), use.place))
        places = [use.place for use in ranked if use.place != declared]
        return self.formatPlaces(list(dict.fromkeys(places)))

    def listNameUses(self, name: str, declared: Place) -> tuple[str, ...]:
        return self.formatPlaces(sorted({place for place in self.names.get(name, []) if place != declared}))

    def formatPlaces(self, places: list[Place]) -> tuple[str, ...]:
        return tuple(
            f'{place.path.name}:{place.line}: {self.sources[place.path][place.line - 1].strip()}'
            for place in places[: refactors.CONTEXT_LINES]
        )
