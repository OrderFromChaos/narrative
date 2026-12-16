"""Read the declarations of a Java file for `verify.py --words`. A declaration is a class, a field, a constant, a
method, a parameter, a local, a record component or a lambda parameter, and has the declared type, the parameter types
and the return type.

Each language of Narrative has a module named codenames.py beside codeshape.py. referents.py reads the names of the code
only through the names below. verifycore.py has the names and their types in `NameReader`.

- `REQUIRED_MODULES`: the modules of the lint venv for `listDeclarations()`
- `listDeclarations()`: the declarations of one source file. A method with the annotation `@Override` has the mark
  `override`

The grammar tree-sitter-java reads the file.

Usage, from a script in this directory:
    import codenames
    declarations = codenames.listDeclarations(Path('PlanReader.java').read_text(encoding='utf-8'), '.java')
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import TYPE_CHECKING

from refactors import Declaration, DeclarationKind, ParseError, Scope


if TYPE_CHECKING:
    import tree_sitter


### this module imports only the standard library at the top. verify.py imports this module, and verify.py runs
### wherever python3 does. listDeclarations() runs in referents.py under the lint venv, and imports tree-sitter there

REQUIRED_MODULES: tuple[str, ...] = ('tree_sitter', 'tree_sitter_java')
# matches an annotation before a Java type, such as `@Nullable ` in `@Nullable String`
ANNOTATION = re.compile(r'@[\w.]+(?:\([^)]*\))?\s*')
# the node types of a class, an interface, an enum, a record and an annotation type declaration
TYPE_DECLARATIONS = frozenset(
    {
        'class_declaration',
        'interface_declaration',
        'enum_declaration',
        'record_declaration',
        'annotation_type_declaration',
    },
)


def listDeclarations(source: str, suffix: str, /) -> list[Declaration]:
    """Read each declaration of a Java file. Each Java file has the suffix `.java`, so `suffix` is unused.

    Raises:
        ParseError: the grammar has an ERROR node or a missing node in the file.
    """
    import tree_sitter  # noqa: PLC0415
    import tree_sitter_java  # noqa: PLC0415

    language = tree_sitter.Language(tree_sitter_java.language())
    root = tree_sitter.Parser(language).parse(source.encode('utf-8')).root_node
    if root.has_error:
        line = next(node.start_point[0] + 1 for node in walk(root) if node.is_error or node.is_missing)
        raise ParseError(f"{line}: tree-sitter-java doesn't parse the file")

    declarations: list[Declaration] = []
    visit(root, Scope((), ''), declarations)
    return declarations


def walk(node: tree_sitter.Node) -> Iterator[tree_sitter.Node]:
    yield node
    for child in node.children:
        yield from walk(child)


def visit(node: tree_sitter.Node, scope: Scope, declarations: list[Declaration]) -> None:
    """Add the declarations in the tree of `node`. `scope` has the class and the method around `node`."""
    line = node.start_point[0] + 1
    # the node of a class or a method with an annotation starts at the first annotation, and the declaration has the
    # line of the name
    name_line = lineOf(node.child_by_field_name('name'))
    inner = scope
    if node.type in TYPE_DECLARATIONS:
        name = nodeText(node.child_by_field_name('name'))
        declarations.append(scope.declare(name, '', kind=DeclarationKind.CLASS, line=name_line))
        inner = Scope((*scope.classes, name), '')
        if node.type == 'record_declaration':
            for component in childrenOfType(node.child_by_field_name('parameters'), 'formal_parameter'):
                declarations.append(declareParameter(component, inner, kind=DeclarationKind.RECORD_COMPONENT))
    elif node.type in {'method_declaration', 'constructor_declaration'}:
        name = nodeText(node.child_by_field_name('name'))
        parameters = childrenOfType(node.child_by_field_name('parameters'), 'formal_parameter', 'spread_parameter')
        parameter_types = tuple(parameterType(parameter) for parameter in parameters)
        if node.type == 'method_declaration':
            return_type = cleanType(nodeText(node.child_by_field_name('type')))
            overrides = hasOverride(node)
            declarations.append(
                scope.declare(
                    name,
                    return_type,
                    parameter_types,
                    kind=DeclarationKind.METHOD,
                    line=name_line,
                    override=overrides,
                ),
            )
        inner = Scope(scope.classes, f'{name}()')
    elif node.type in {'field_declaration', 'constant_declaration', 'local_variable_declaration'}:
        kind = DeclarationKind.LOCAL if node.type == 'local_variable_declaration' else DeclarationKind.FIELD
        declared = cleanType(nodeText(node.child_by_field_name('type')))
        for declarator in node.children_by_field_name('declarator'):
            declarations.append(declareVariable(declarator, declared, scope, kind=kind))
    elif node.type in {'formal_parameter', 'spread_parameter', 'catch_formal_parameter'}:
        if node.parent is None or node.parent.parent is None or node.parent.parent.type != 'record_declaration':
            kind = DeclarationKind.LAMBDA_PARAMETER if scope.in_lambda else DeclarationKind.PARAMETER
            declarations.append(declareParameter(node, scope, kind=kind))
    elif node.type == 'enum_constant':
        name = nodeText(node.child_by_field_name('name'))
        declarations.append(scope.declare(name, scope.classes[-1], kind=DeclarationKind.CONSTANT, line=line))
    elif node.type in {'enhanced_for_statement', 'resource', 'instanceof_expression'}:
        type_field = 'right' if node.type == 'instanceof_expression' else 'type'
        if (name_node := node.child_by_field_name('name')) is not None:
            declared = cleanType(nodeText(node.child_by_field_name(type_field)))
            declarations.append(scope.declare(nodeText(name_node), declared, kind=DeclarationKind.LOCAL, line=line))
    elif node.type == 'lambda_expression':
        inner = Scope(scope.classes, scope.function, in_lambda=True)
        lambda_parameters = node.child_by_field_name('parameters')
        if lambda_parameters is not None and lambda_parameters.type == 'identifier':
            declarations.append(
                scope.declare(nodeText(lambda_parameters), '', kind=DeclarationKind.LAMBDA_PARAMETER, line=line),
            )
        for identifier in childrenOfType(lambda_parameters, 'identifier'):
            declarations.append(
                scope.declare(nodeText(identifier), '', kind=DeclarationKind.LAMBDA_PARAMETER, line=line),
            )
    for child in node.named_children:
        visit(child, inner, declarations)


def lineOf(node: tree_sitter.Node | None) -> int:
    return node.start_point[0] + 1 if node is not None else 0


def hasOverride(method: tree_sitter.Node) -> bool:
    """Return whether the modifiers of a method have the annotation `@Override` or `@java.lang.Override`."""
    modifiers = next(childrenOfType(method, 'modifiers'), None)
    annotations = childrenOfType(modifiers, 'marker_annotation')
    return any(nodeText(item.child_by_field_name('name')) in {'Override', 'java.lang.Override'} for item in annotations)


def declareParameter(node: tree_sitter.Node, scope: Scope, *, kind: DeclarationKind) -> Declaration:
    """Return the declaration of a formal, spread or catch parameter."""
    if node.type == 'spread_parameter':
        declarator = next(childrenOfType(node, 'variable_declarator'))
        return declareVariable(declarator, parameterType(node), scope, kind=kind)
    name = nodeText(node.child_by_field_name('name'))
    return scope.declare(name, parameterType(node), kind=kind, line=node.start_point[0] + 1)


def parameterType(parameter: tree_sitter.Node) -> str:
    """Return the type of a parameter, and `[]` for each dimension after the name and for a varargs parameter."""
    type_node = parameter.child_by_field_name('type') or next(childrenOfType(parameter, 'catch_type'), None)
    declared = cleanType(nodeText(type_node)) + dimensionsText(parameter)
    return f'{declared}[]' if parameter.type == 'spread_parameter' else declared


def declareVariable(declarator: tree_sitter.Node, declared: str, scope: Scope, *, kind: DeclarationKind) -> Declaration:
    """Return the declaration of one variable of a field or a local, such as `y` of `int x, y[];`."""
    name = nodeText(declarator.child_by_field_name('name'))
    return scope.declare(name, declared + dimensionsText(declarator), kind=kind, line=declarator.start_point[0] + 1)


def dimensionsText(node: tree_sitter.Node) -> str:
    return nodeText(node.child_by_field_name('dimensions')).replace(' ', '')


def childrenOfType(node: tree_sitter.Node | None, *node_types: str) -> Iterator[tree_sitter.Node]:
    return (child for child in (node.named_children if node else []) if child.type in node_types)


def nodeText(node: tree_sitter.Node | None) -> str:
    return node.text.decode('utf-8') if node is not None and node.text is not None else ''


# `@Nullable Map<K,V>` → `Map<K, V>`
def cleanType(text: str) -> str:
    return re.sub(r'\s*,\s*', ', ', re.sub(r'\s+', ' ', ANNOTATION.sub('', text))).strip()
