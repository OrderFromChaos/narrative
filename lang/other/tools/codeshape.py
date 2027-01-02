"""Read the structure of the code of a C, C++, JavaScript, TypeScript, Verilog, or CSS file: the shape of the code, the
function bodies, and the field comments.

Each language of Narrative has a module named codeshape.py beside codeprose.py. verify.py reads the structure of the
code only through the names below. verifycore.py has the names and their types in `ShapeReader`, and verify.py exits
when a name is missing.

- `computeCodeShape()`: the code of one source file without the comments, the text of each literal, and the layout, for
  the cleanup of verify.py. Two files with one shape differ only in comments, literals and layout
- `computeFunctionShapes()`: the shape of each function body of one source file, for the refactor candidates
- `findFieldComments()`: the comment of each field of one source file, for the refactor candidates
- `listFieldUses()`: the lines that use each field, under the entry of the field

The functions read the blocks of a file with the scan of braces of refactors.py, and the words that open the body of a
type come from `type_keywords` of the language in slashcomments.py. Verilog and CSS don't have such a word, so a Verilog
or CSS file doesn't have a function shape or a field comment.

Usage, from a script in this directory:
    import codeshape
    shapes = codeshape.computeFunctionShapes(Path('engine.cpp').read_text(encoding='utf-8'), '.cpp')
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import codeprose
import refactors
import slashcomments
from refactors import FieldComment, FunctionShape, Place


### this module imports only the standard library. verify.py imports this module, and verify.py runs wherever python3
### does


def computeCodeShape(source: str, suffix: str) -> str:
    """Write the code of one source file without the comments, with each literal emptied, and with single spaces."""
    stripped = slashcomments.strippedSource(source, codeprose.languageOf(suffix))
    emptied = refactors.LITERAL.sub(lambda literal: literal[0][0] * 2, stripped)
    return ' '.join(emptied.split())


def computeFunctionShapes(source: str, suffix: str) -> list[FunctionShape]:
    language = codeprose.languageOf(suffix)
    if not language.type_keywords:
        return []
    code = slashcomments.strippedSource(source, language)
    return refactors.findBraceFunctions(code, refactors.scanBraceBlocks(code, language.type_keywords))


def findFieldComments(source: str, suffix: str) -> list[FieldComment]:
    language = codeprose.languageOf(suffix)
    if not language.type_keywords:
        return []
    code = slashcomments.strippedSource(source, language)
    blocks = refactors.scanBraceBlocks(code, language.type_keywords)
    passages = codeprose.readCommentPassages(source, suffix)
    comment_lines = refactors.readCommentLines(passages, slashcomments.readComments(source, language))
    return refactors.findBraceFieldComments(code, blocks, comment_lines)


def listFieldUses(fields: Mapping[Path, Sequence[FieldComment]], /) -> dict[Place, tuple[str, ...]]:
    codes = {
        path: slashcomments.strippedSource(
            path.read_text(encoding='utf-8', errors='replace'),
            codeprose.languageOf(path.suffix),
        )
        for path in fields
    }
    return refactors.findNameUses(fields, codes)
