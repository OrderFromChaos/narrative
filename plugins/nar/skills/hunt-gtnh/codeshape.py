"""Read the structure of the code of a Java file: the shape of the code, the function bodies, and the field comments.

Each language of Narrative has a module named codeshape.py beside codeprose.py. verify.py reads the structure of the
code only through the names below. verifycore.py has the names and their types in `ShapeReader`, and verify.py exits
when a name is missing.

- `computeCodeShape()`: the code of one source file without the comments, the text of each literal, and the layout, for
  the cleanup of verify.py. Two files with one shape differ only in comments, literals and layout
- `computeFunctionShapes()`: the shape of each method body of one source file, for the refactor candidates
- `findFieldComments()`: the comment of each field of one source file, for the refactor candidates
- `listFieldUses()`: the lines that use each field, under the entry of the field

The functions read the blocks of a Java file with the scan of braces of refactors.py.

Usage, from a script in this directory:
    import codeshape
    shapes = codeshape.computeFunctionShapes(Path('PlanReader.java').read_text(encoding='utf-8'), '.java')
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import codeprose
import refactors
from refactors import FieldComment, FunctionShape, Place


### this module imports only the standard library. verify.py imports this module, and verify.py runs wherever python3
### does

TYPE_KEYWORDS = frozenset({'class', 'interface', 'enum', 'record'})


def computeCodeShape(source: str, _suffix: str = '.java') -> str:
    """Write the code of one Java file without the comments, with each string, char and text block emptied, and with
    single spaces.
    """
    stripped = codeprose.stripComments(source)
    emptied = refactors.LITERAL.sub(lambda literal: literal[0][0] * 2, stripped)
    return ' '.join(emptied.split())


def computeFunctionShapes(source: str, _suffix: str = '.java') -> list[FunctionShape]:
    code = codeprose.stripComments(source)
    return refactors.findBraceFunctions(code, refactors.scanBraceBlocks(code, TYPE_KEYWORDS))


def findFieldComments(source: str, _suffix: str = '.java') -> list[FieldComment]:
    code = codeprose.stripComments(source)
    blocks = refactors.scanBraceBlocks(code, TYPE_KEYWORDS)
    comment_lines = refactors.readCommentLines(codeprose.readCommentPassages(source), codeprose.lexComments(source))
    return refactors.findBraceFieldComments(code, blocks, comment_lines)


def listFieldUses(fields: Mapping[Path, Sequence[FieldComment]], /) -> dict[Place, tuple[str, ...]]:
    codes = {path: codeprose.stripComments(path.read_text(encoding='utf-8', errors='replace')) for path in fields}
    return refactors.findNameUses(fields, codes)
