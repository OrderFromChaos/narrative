"""Read the declarations of a Python file for `verify.py --words`. A declaration is a class, a function, a method, a
parameter, a constant, a field, a local or a lambda parameter, and has the annotated type, the parameter types and the
return type.

Each language of Narrative has a module named codenames.py beside codeshape.py. referents.py reads the names of the code
only through the names below. verifycore.py has the names and their types in `NameReader`.

- `REQUIRED_MODULES`: the modules of the lint venv for `listDeclarations()`. `ast` reads Python, so the tuple is empty
- `listDeclarations()`: the declarations of one source file. A function with the decorator `override` or
  `typing.override` has the mark `override`. A name without an annotation has the type of a literal or of a call to a
  class, such as `dict` for `{}`

Usage, from a script in this directory:
    import codenames
    declarations = codenames.listDeclarations(Path('loader.py').read_text(encoding='utf-8'), '.py')
"""

from __future__ import annotations

import ast

from refactors import Declaration, DeclarationKind, ParseError, Scope


### this module imports only the standard library. verify.py imports this module, and verify.py runs wherever python3
### does

REQUIRED_MODULES: tuple[str, ...] = ()


def listDeclarations(source: str, suffix: str, /) -> list[Declaration]:
    """Read each declaration of a Python file. Each Python file has the suffix `.py`, so `suffix` is unused.

    Raises:
        ParseError: `ast` doesn't parse the file.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ParseError(f"{exc.lineno}: ast doesn't parse the file: {exc.msg}") from exc
    declarations: list[Declaration] = []
    visit(tree, Scope((), ''), declarations)
    return declarations


def visit(node: ast.AST, scope: Scope, declarations: list[Declaration]) -> None:
    """Add the declarations in the tree of `node`. `scope` has the class and the function around `node`."""
    inner = scope
    match node:
        case ast.ClassDef(name=name, lineno=line):
            declarations.append(scope.declare(name, '', kind=DeclarationKind.CLASS, line=line))
            inner = Scope((*scope.classes, name), '')
        case (
            ast.FunctionDef(name=name, args=arguments, returns=returns, decorator_list=decorators, lineno=line)
            | ast.AsyncFunctionDef(
                name=name,
                args=arguments,
                returns=returns,
                decorator_list=decorators,
                lineno=line,
            )
        ):
            parameters = [item for item in allParameters(arguments) if item.arg not in {'self', 'cls'}]
            parameter_types = tuple(annotationText(item.annotation) for item in parameters)
            kind = DeclarationKind.METHOD if scope.classes and not scope.function else DeclarationKind.FUNCTION
            overrides = any(isOverride(decorator) for decorator in decorators)
            returned = annotationText(returns)
            declarations.append(
                scope.declare(name, returned, parameter_types, kind=kind, line=line, override=overrides),
            )
            inner = Scope(scope.classes, f'{name}()')
            for item in parameters:
                parameter_type = annotationText(item.annotation)
                declarations.append(
                    inner.declare(item.arg, parameter_type, kind=DeclarationKind.PARAMETER, line=item.lineno),
                )
        case ast.Lambda(args=arguments, lineno=line):
            for item in allParameters(arguments):
                declarations.append(scope.declare(item.arg, '', kind=DeclarationKind.LAMBDA_PARAMETER, line=line))
        case ast.Assign(targets=targets, value=value, lineno=line):
            for target in targets:
                declarations.extend(declareTargets(target, scope, declared=inferType(value), line=line))
        case ast.AnnAssign(target=target, annotation=annotation, lineno=line):
            declarations.extend(declareTargets(target, scope, declared=annotationText(annotation), line=line))
        case ast.NamedExpr(target=target, value=value, lineno=line):
            declarations.extend(declareTargets(target, scope, declared=inferType(value), line=line))
        case ast.For(target=target) | ast.AsyncFor(target=target) | ast.comprehension(target=target):
            declarations.extend(declareTargets(target, scope, declared='', line=target.lineno))
        case ast.withitem(optional_vars=ast.expr() as bound):
            declarations.extend(declareTargets(bound, scope, declared='', line=bound.lineno))
        case ast.ExceptHandler(name=str() as name, type=caught, lineno=line):
            declarations.append(scope.declare(name, annotationText(caught), kind=DeclarationKind.LOCAL, line=line))
        case _:
            # the other node types don't have a declaration
            pass
    for child in ast.iter_child_nodes(node):
        visit(child, inner, declarations)


def isOverride(decorator: ast.expr) -> bool:
    """Return whether a decorator is `override`, `typing.override` or `typing_extensions.override`."""
    match decorator:
        case ast.Name(id='override'):
            return True
        case ast.Attribute(attr='override', value=ast.Name(id='typing' | 'typing_extensions')):
            return True
        case _:
            return False


def allParameters(arguments: ast.arguments) -> list[ast.arg]:
    starred = [item for item in (arguments.vararg, arguments.kwarg) if item is not None]
    return [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs, *starred]


def declareTargets(target: ast.expr, scope: Scope, *, declared: str, line: int) -> list[Declaration]:
    """Return a declaration for each name that an assignment target binds. `self.x` in a method is a field."""
    match target:
        case ast.Name(id=name):
            if scope.function:
                kind = DeclarationKind.LOCAL
            elif scope.classes:
                kind = DeclarationKind.FIELD
            else:
                kind = DeclarationKind.CONSTANT
            return [scope.declare(name, declared, kind=kind, line=line)]
        case ast.Attribute(value=ast.Name(id='self'), attr=name) if scope.classes:
            return [Scope(scope.classes, '').declare(name, declared, kind=DeclarationKind.FIELD, line=line)]
        case ast.Tuple(elts=elements) | ast.List(elts=elements):
            return [item for element in elements for item in declareTargets(element, scope, declared='', line=line)]
        case ast.Starred(value=value):
            return declareTargets(value, scope, declared='', line=line)
        case _:
            # a subscript or an attribute of another object doesn't bind a new name
            return []


def annotationText(annotation: ast.expr | None) -> str:
    return ast.unparse(annotation) if annotation is not None else ''


def inferType(value: ast.expr) -> str:
    """Return the type of a literal or of a call to a class, and an empty text for any other value."""
    match value:
        case ast.Constant(value=constant):
            return type(constant).__name__
        case ast.List():
            return 'list'
        case ast.Dict():
            return 'dict'
        case ast.Set():
            return 'set'
        case ast.Tuple():
            return 'tuple'
        case ast.Call(func=ast.Name(id=called)) if called[:1].isupper() or called in {'list', 'dict', 'set', 'int'}:
            return called
        case _:
            return ''
