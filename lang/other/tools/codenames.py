"""Read the names of a C, C++, JavaScript, TypeScript, Verilog, or CSS file for `verify.py --words`: each function, and
each field with a comment.

Each language of Narrative has a module named codenames.py beside codeshape.py. referents.py reads the names of the code
only through the names below. verifycore.py has the names and their types in `NameReader`.

- `REQUIRED_MODULES`: the modules of the lint venv for `listDeclarations()`. The scan of braces of refactors.py reads
  the files, so the tuple is empty
- `listDeclarations()`: the names of the functions and the commented fields of one source file

The scan of braces doesn't read types or parameters, so the type of each name is empty. A field without a comment isn't
a name, because only findFieldComments() of codeshape.py finds fields. Verilog and CSS don't have a word that opens the
body of a type, so a Verilog or CSS file doesn't have a name.

Usage, from a script in this directory:
    import codenames
    declarations = codenames.listDeclarations(Path('engine.cpp').read_text(encoding='utf-8'), '.cpp')
"""

from __future__ import annotations

import codeshape
from refactors import Declaration, DeclarationKind


### this module imports only the standard library. verify.py imports this module, and verify.py runs wherever python3
### does

REQUIRED_MODULES: tuple[str, ...] = ()


def listDeclarations(source: str, suffix: str, /) -> list[Declaration]:
    functions = [
        Declaration(shape.name, DeclarationKind.FUNCTION, '', '', (), shape.line)
        for shape in codeshape.computeFunctionShapes(source, suffix)
    ]
    fields = [
        Declaration(field.name, DeclarationKind.FIELD, field.owner, '', (), field.line)
        for field in codeshape.findFieldComments(source, suffix)
    ]
    return [*functions, *fields]
