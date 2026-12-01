"""Report Narrative style violations that ruff, pylint, and mypy do not implement.

Each rule is one check. NAR001 and NAR006 cover module state. NAR002 covers class attributes. NAR003 covers layout.
NAR004, NAR009, and NAR011 cover documentation, --declarations prints the NAR116 review list, --summaries prints each
docstring summary line with only the words of the code, and --refactor-candidates prints each field comment, each
sentence at two or more places, and each function body with the shape of another body. NAR005 covers annotation
complexity. NAR007 covers boolean grouping. NAR010 covers FIXME reachability. NAR012 to NAR016 and NAR018 cover the
wording of comments and docstrings. NAR019 covers a return contract written as a comment. NAR023 covers a docstring on a
function of one line. NAR027 covers the value of a constant in a comment. NAR125 covers a paragraph of a comment or
docstring that is not filled up to column 120.

--rewrap runs rewrap.py and doesn't run a check. rewrap.py fills each paragraph of comments and docstrings again up to
column 120, and rewrites the file. --since limits the re-wrap to paragraphs with a changed line.

A Markdown, HTML or plain text file named on the command line gets the wording checks only, on the passages that
prose.py reads from the file. A directory expands to its Python files.

--since REF reports only findings on lines that the diff against merge-base(HEAD, REF) adds or changes. The lines of a
finding in a comment, docstring or page are the lines of the passage, and the lines of a finding on a `def` or `class`
line are the lines of the definition. A named page without a changed line doesn't have a finding or a sentence in the
list.

--prose lists every sentence of every comment, docstring, and page. The list stops after 1000 sentences, and the last
line is the command for the next 1000. --since removes the limit.

--pr-body marks each named page as the body of a pull request. The content of a PR body is a change, so NAR015 doesn't
run on the page.

tooling.md has the job of each other tool.

Usage:
    $ python3 checks.py src/
    $ python3 checks.py src/loader.py src/report.py
    $ python3 checks.py README.md docs/report.html
    $ python3 checks.py src/ --select NAR001 --select NAR006
    $ python3 checks.py pr-body.md --pr-body
    $ python3 checks.py src/ --since origin/main
    $ python3 checks.py src/ README.md --prose --from-sentence 1001
    $ python3 checks.py src/ --rewrap --since origin/main

Exit codes:
    0  nothing found
    1  at least one finding
    2  git failed for --since, or REF isn't a commit
"""

from __future__ import annotations

import argparse
import ast
import copy
import re
import sys
import tokenize
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import codeprose
import prose
import rewrap
from wording import RULES as WORDING_RULES
from wording import (
    Finding,
    GitError,
    changedLinesOf,
    checkPage,
    findFiles,
    inChange,
    isPage,
    listPage,
    pageSpans,
    readChangedLines,
    wordingFindings,
)


### standard library only. checks.py runs wherever python3 does

# a function without a docstring is on the NAR116 review list when the function has more body lines than this
LONG_FUNCTION_LINES = 20
MAX_ARGS_ON_ONE_LINE = 3
# matches:
# `    """Raises:`
# rejects:
# `    """Read the rate table.`
OPENING_SECTION = re.compile(
    r'(?P<quote>[rRuU]?(?:"""|\'\'\'))(?P<header>(?:Args|Arguments|Returns|Yields|Raises|Attributes|Notes?):)[ \t]*$',
)
# the words that a summary line can have beside the words of the code, without a fact that the code doesn't have
SUMMARY_FILLER = frozenset(
    {
        'a', 'an', 'and', 'as', 'at', 'by', 'each', 'for', 'from', 'in', 'into', 'is', 'it', 'its', 'of', 'on', 'one',
        'or', 'the', 'this', 'to', 'with',
    },
)  # fmt: skip
# the verbs that a summary line uses for a verb of the code. Each set is one verb
SUMMARY_SYNONYMS = (
    frozenset({'read', 'load', 'get', 'fetch', 'parse', 'open'}),
    frozenset({'write', 'save', 'store', 'dump', 'put'}),
    frozenset({'compute', 'calculate', 'calc', 'make', 'build', 'create'}),
    frozenset({'return', 'give'}),
    frozenset({'check', 'validate', 'verify', 'enforce'}),
)
MAX_ANNOTATION_THINGS = 4

RULES = {
    'NAR001': 'module-level object mutated in a function without a `global` declaration',
    'NAR006': 'assignment shadows a module-level name. Add `global`, or rename the local',
    'NAR002': 'hasattr(self, ...). Attributes must not be conditionally defined',
    'NAR003': f'def signature with more than {MAX_ARGS_ON_ONE_LINE} POSITIONAL args on one line',
    'NAR004': 'docstring without Raises: on a function that raises',
    'NAR005': f'annotation naming more than {MAX_ANNOTATION_THINGS} things: give it a name',
    'NAR007': '`and` inside `or` without parentheses. Do not make the reader apply precedence',
    'NAR009': 'module docstring missing, or runnable module without a usage example',
    'NAR010': 'FIXME in reachable code. A merge blocker, not a danger sign',
    'NAR011': 'docstring body is entirely indented. `ruff format` will flatten the sample',
    'NAR019': 'return contract as a comment at the top of a function body. Move it to the docstring, or cut it',
    'NAR023': 'docstring on a function of one line. Cut the docstring',
    'NAR027': 'value of a constant in a comment. Write what the value means, or nothing',
    'NAR125': rewrap.DETAIL,
    **WORDING_RULES,
}

### withdrawn codes. They stay listed so a code cited in a document still resolves, and are never reported

RETIRED = {
    'NAR008': 'withdrawn: blank lines inside a function are review judgement',
}


TYPE_FACTORY_CALLS = frozenset({'NewType', 'TypeVar', 'ParamSpec', 'TypeVarTuple', 'NamedTuple', 'TypedDict'})
# matches:
# `vocabulary #####`, a divider between sections of a file
DIVIDER = re.compile(r'[-=#~*]{4,}$')
# a shorter sentence at two places, such as `the file is missing`, is usually a fact of two functions
REPEATED_SENTENCE_WORDS = 5
# a body of two statements, such as a read and a return, has the shape of many unrelated bodies
SHAPE_STATEMENTS = 3
CONTEXT_LINES = 5


def main() -> int:
    """Check every file named on the command line and print the findings.

    Returns:
        1 if anything was found, 0 otherwise, so this can gate a commit.
    """
    parser = argparse.ArgumentParser(description='Style checks that ruff, pylint and mypy do not implement.')
    parser.add_argument('paths', nargs='+', type=Path)
    parser.add_argument('--select', action='append', choices=sorted(RULES), help='only report these rules')
    parser.add_argument('--prose', action='store_true', help='list every sentence of every comment, docstring and page')
    parser.add_argument('--from-sentence', type=int, default=1, help='with --prose, start at this sentence')
    parser.add_argument('--all-sentences', action='store_true', help='with --prose, list every sentence')
    parser.add_argument('--since', help='report only lines changed since merge-base(HEAD, SINCE)')
    parser.add_argument('--rewrap', action='store_true', help='fill the comments and docstrings again, in place')
    parser.add_argument('--pr-body', action='store_true', help='skip NAR015 on the pages, as PR bodies')
    parser.add_argument(
        '--summaries',
        action='store_true',
        help='list each docstring summary line whose words are all in the name, the parameters or the first body line',
    )
    parser.add_argument(
        '--refactor-candidates',
        action='store_true',
        help='list each comment on a class field, and each sentence of a comment or docstring at two or more places',
    )
    parser.add_argument(
        '--declarations',
        action='store_true',
        help='list each declaration with a docstring or a comment, and each function over 20 body lines (NAR116)',
    )
    args = parser.parse_args()

    targets: list[Path] = []
    for target in args.paths:
        targets.extend(sorted(discoverPython(target)) if target.is_dir() else [target])
    try:
        changed = readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS) if args.since else None
    except GitError as exc:
        print(f'checks.py: {exc}', file=sys.stderr)
        return 2

    if changed is not None:
        targets = [target for target in targets if isPage(target) or target.resolve() in changed]

    if args.rewrap:
        for checked_file in targets:
            if isPage(checked_file):
                continue
            original = checked_file.read_text(encoding='utf-8')
            source = liftOpeningSections(original, changedLinesOf(changed, checked_file))
            blocks = codeprose.commentBlocks(source)
            rewrapped = rewrap.rewrapSource(source, blocks, changedLinesOf(changed, checked_file))
            if rewrapped != original:
                checked_file.write_text(rewrapped, encoding='utf-8')
                print(f'{checked_file}: re-wrapped')
        return 0

    if args.summaries:
        for checked_file in targets:
            shown = checked_file.relative_to(Path.cwd()) if checked_file.is_relative_to(Path.cwd()) else checked_file
            for number, summary in summaryList(checked_file, changedLinesOf(changed, checked_file)):
                print(f'{shown}:{number}: {summary}')
        return 0

    if args.refactor_candidates:
        python_files = [target for target in targets if not isPage(target)]
        for candidate in refactorCandidates(python_files, changed):
            path = candidate.path
            shown = path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path
            print(f'{shown}:{candidate.line}: {candidate.text}')
            for line in candidate.context:
                print(f'    {line}')
        return 0

    if args.declarations:
        uses = indexUses(parseFiles([target for target in targets if not isPage(target)]))
        for checked_file in targets:
            shown = checked_file.relative_to(Path.cwd()) if checked_file.is_relative_to(Path.cwd()) else checked_file
            for declared in declarationList(checked_file, changedLinesOf(changed, checked_file), uses):
                print(f'{shown}:{declared.line}: {declared.declaration} ({declared.detail})')
                for line in declared.context:
                    print(f'    {line}')
        return 0

    if args.prose:
        listed: list[str] = []
        for checked_file in targets:
            shown = checked_file.relative_to(Path.cwd()) if checked_file.is_relative_to(Path.cwd()) else checked_file
            inventory = proseInventory(checked_file, changedLinesOf(changed, checked_file))
            listed.extend(f'{shown}:{number}: {text}' for number, text in inventory)
        if changed is None and not args.all_sentences:
            option = ['checks.py', '--prose', '--from-sentence']
            listed = listPage(listed, args.from_sentence, unit='sentences', option=option, arguments=args.paths)
        for entry in listed:
            print(entry)
        return 0

    findings: list[Finding] = []
    for checked_file in targets:
        found = checkFile(checked_file)
        if (changed_lines := changedLinesOf(changed, checked_file)) is not None:
            spans = pageSpans(checked_file) if isPage(checked_file) else codeprose.changeSpans(checked_file)
            found = [f for f in found if f.code == 'NAR000' or inChange(changed_lines, spans, f.line)]
        findings.extend(found)
    if args.select:
        findings = [f for f in findings if f.code in args.select]
    if args.pr_body:
        findings = [f for f in findings if not (f.code == 'NAR015' and isPage(f.checked_file))]

    for finding in sorted(findings, key=lambda f: (str(f.checked_file), f.line)):
        print(f'{finding}: {RULES.get(finding.code, "")}')

    if targets:
        scanned = 0
        for checked_file in targets:
            try:
                scanned += len(checked_file.read_text(encoding='utf-8').splitlines())
            except (OSError, UnicodeDecodeError):
                continue

        rate = len(findings) / max(scanned, 1) * 100
        print(f'\n{len(findings)} findings over {len(targets)} files ({rate:.2f} per 100 lines)')

    return 1 if findings else 0


def bindsAType(value: ast.expr) -> bool:
    # `ScanId = NewType('ScanId', int)` and `Outcome = Literal['a', 'b']` parse as Assign nodes
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        return value.func.id in TYPE_FACTORY_CALLS
    if isinstance(value, ast.Subscript):
        return True
    return isinstance(value, ast.BinOp) and isinstance(value.op, ast.BitOr)


def moduleLevelVariables(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and not bindsAType(node.value):
            for target in node.targets:
                names.update(n.id for n in ast.walk(target) if isinstance(n, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)

    return names


# fmt: off
MUTATING_METHODS = frozenset({
    'append', 'extend', 'insert', 'remove', 'pop', 'clear', 'sort', 'reverse',
    'update', 'setdefault', 'popitem', 'add', 'discard',
    '__setitem__', '__delitem__', '__iadd__',
})
# Configuration calls mutate module state too, e.g. `LOG.addHandler(...)`. 'write' and 'load' are not listed.
# `LOG_PATH.write_text(...)` writes a file and doesn't mutate module state.
MUTATING_PREFIXES = (
    'set', 'add', 'remove', 'register', 'unregister', 'reset', 'delete', 'insert',
    'enable', 'disable', 'configure', 'install', 'attach', 'detach',
    'bind', 'unbind', 'truncate', 'flush', 'commit', 'rollback', 'execute', 'close',
)
# fmt: on


def mutatesByName(method: str) -> bool:
    """Decide whether a method name reads as a mutation.

    Exact names first, then a prefix sweep for the configuration verbs. This can only be a heuristic. An arbitrary
    domain method may mutate without saying so in its name, so a mutation hidden behind another name is not flagged.
    """
    if method in MUTATING_METHODS:
        return True
    return any(
        method.startswith(prefix) and (len(method) == len(prefix) or not method[len(prefix)].islower())
        for prefix in MUTATING_PREFIXES
    )


def mutatedModuleNames(func: ast.FunctionDef | ast.AsyncFunctionDef, module_vars: set[str]) -> set[str]:
    """Find module-level names this function changes in place.

    Detects mutating method calls, augmented assignment, `del`, and assignment through a subscript or attribute. A plain
    `NAME = x` rebind is not counted. A rebind in a function without a `global` declaration binds a local, and NAR006
    reports that case.

    Args:
        module_vars: Names bound by a plain assignment at module level.

    Returns:
        The subset of module_vars this function mutates.
    """
    mutated: set[str] = set()

    def rootName(node: ast.expr) -> str | None:
        while isinstance(node, (ast.Attribute, ast.Subscript)):
            node = node.value
        return node.id if isinstance(node, ast.Name) else None

    for node in ast.walk(func):
        target: ast.expr | None = None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if mutatesByName(node.func.attr):
                target = node.func.value
        elif isinstance(node, ast.AugAssign):
            target = node.target
        elif isinstance(node, ast.Delete):
            for item in node.targets:
                name = rootName(item)
                if name in module_vars and isinstance(item, (ast.Subscript, ast.Attribute)):
                    mutated.add(name)

            continue
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for item in targets:
                if isinstance(item, (ast.Subscript, ast.Attribute)):
                    name = rootName(item)
                    if name in module_vars:
                        mutated.add(name)

            continue

        if target is not None:
            name = rootName(target)
            if name in module_vars:
                mutated.add(name)

    return mutated


def namesUsedInAnnotations(func: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    annotations: list[ast.expr] = [a.annotation for a in ast.walk(func.args) if isinstance(a, ast.arg) and a.annotation]
    if func.returns:
        annotations.append(func.returns)
    annotations.extend(n.annotation for n in ast.walk(func) if isinstance(n, ast.AnnAssign) and n.annotation)

    used: set[str] = set()
    for annotation in annotations:
        used.update(n.id for n in ast.walk(annotation) if isinstance(n, ast.Name))
    return used


def locallyBoundNames(func: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    bound = {a.arg for a in func.args.args + func.args.kwonlyargs + func.args.posonlyargs}
    if func.args.vararg:
        bound.add(func.args.vararg.arg)
    if func.args.kwarg:
        bound.add(func.args.kwarg.arg)

    for node in ast.walk(func):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound.update(a.asname or a.name.split('.')[0] for a in node.names)
        # Keep two branches. Merging them, even with explicit parentheses, widens `node` back to a union, and mypy then
        # types `node.name` as `str | None`.
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node is not func:
            bound.add(node.name)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)

    return bound


def checkGlobalDeclarations(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag undeclared writes to module state.

    NAR001 is in-place mutation with no `global`, which neither ruff nor pylint reports at any setting. NAR006 is a bare
    assignment that shadows a module-level name, so the module value silently never changes.

    Reads aren't flagged: `global` marks a side effect.
    """
    module_vars = moduleLevelVariables(tree)
    findings: list[Finding] = []

    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        declared: set[str] = set()
        for node in ast.walk(func):
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                declared.update(node.names)

        # names bound in the function are locals, covered by NAR006
        shadowed = locallyBoundNames(func) - declared
        mutated = sorted(mutatedModuleNames(func, module_vars) - declared - shadowed)
        if mutated:
            detail = f'{func.name} mutates {", ".join(mutated)}'
            findings.append(Finding(checked_file, func.lineno, 'NAR001', detail))

        rebound = {n.id for n in ast.walk(func) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        shadowing = sorted((rebound & module_vars) - declared)
        if shadowing:
            detail = f'{func.name} assigns {", ".join(shadowing)} without `global`'
            findings.append(Finding(checked_file, func.lineno, 'NAR006', detail))

    return findings


def checkHasattrSelf(tree: ast.Module, checked_file: Path) -> list[Finding]:
    findings: list[Finding] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
            continue
        if node.func.id != 'hasattr' or not node.args:
            continue
        first = node.args[0]
        if isinstance(first, ast.Name) and first.id == 'self':
            findings.append(Finding(checked_file, node.lineno, 'NAR002', 'declare the attribute in __init__ instead'))

    return findings


def checkArgsPerLine(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag `def` signatures with more than three arguments on one line.

    Calls are exempt.

    The formatter cannot do this. `ruff format` leaves a four-argument signature alone while the signature fits in 120
    columns, and COM812 only fires once a construct has already been split.

    Only positional parameters count. Keyword-only parameters, after `*`, don't, so a function may have any number of
    those. Marking the optional parameters keyword-only documents them and stops them counting.
    """
    findings: list[Finding] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        args = node.args
        positional = args.posonlyargs + args.args
        count = len(positional) - (1 if args.args and args.args[0].arg in ('self', 'cls') else 0)
        end_line = max((a.lineno for a in positional + args.kwonlyargs), default=node.lineno)

        if count > MAX_ARGS_ON_ONE_LINE and end_line == node.lineno:
            detail = f'def {node.name} has {count} positional args on one line'
            findings.append(Finding(checked_file, node.lineno, 'NAR003', detail))

    return findings


def checkRaisesSection(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag a function whose docstring doesn't have a `Raises:` section, when a `raise` is in the function.

    The docstring of a function is a decision of the NAR116 review list of `--declarations`, and isn't a finding.
    """
    findings: list[Finding] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        docstring = ast.get_docstring(node)
        if docstring is None or 'Raises:' in docstring:
            continue
        if any(isinstance(child, ast.Raise) for child in ast.walk(node)):
            findings.append(Finding(checked_file, node.lineno, 'NAR004', node.name))
    return findings


def annotationThings(node: ast.expr) -> int:
    """Count every name in an annotation, except the outermost one.

    An annotation is impossible to say out loud when it has too many names in it, at any nesting. Counting names rather
    than depth or width catches both `Callable[[Callable[[Job], Result]], Callable[[Job], Result]]`, which is deep and
    narrow, and `tuple[dict[str, str], list[str]]`, which is wide and shallow.

    The outermost name is free because it is the thing being described. `Car` costs 0, and
    `dict[str, list[tuple[float, float]]]` costs 5.
    """
    names = [n for n in ast.walk(node) if isinstance(n, (ast.Name, ast.Attribute, ast.Constant))]
    return max(0, len(names) - 1)


def checkAnnotationComplexity(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag an annotation too complex to say out loud.

    The measure is the number of names in the annotation below the outermost name, at any nesting. The count is high for
    `dict[str, list[tuple[float, float]]]`, which is deep and narrow, and `tuple[a, b, c, d, e, f, g, h, i, j]`, which
    is one level deep and still unnameable.

    The remedy depends on the type. A callable becomes a Protocol, and anything else becomes a dataclass.

    Returns:
        One finding per annotation over the threshold, with the remedy for that annotation.
    """
    findings: list[Finding] = []
    for node in ast.walk(tree):
        annotations: list[ast.expr] = []
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            annotations = [a.annotation for a in ast.walk(node.args) if isinstance(a, ast.arg) and a.annotation]
            if node.returns:
                annotations.append(node.returns)
        elif isinstance(node, ast.AnnAssign):
            annotations = [node.annotation]

        for annotation in annotations:
            count = annotationThings(annotation)
            if count <= MAX_ANNOTATION_THINGS:
                continue

            rendered = ast.unparse(annotation)
            remedy = 'a Protocol' if 'Callable' in rendered else 'a dataclass'
            detail = f'{count} things: {rendered} -> {remedy}'
            findings.append(Finding(checked_file, annotation.lineno, 'NAR005', detail))

    return findings


def checkBoolOpParens(tree: ast.Module, source: str, checked_file: Path) -> list[Finding]:
    """Flag an `and` group inside an `or` that is not parenthesised.

    `and` binds tighter, so `A and B or C and D` is correct. A reader still has to look up the precedence. Merging
    branches that share a body is fine. Merging them by precedence isn't.

    Parentheses are not in the AST, so this check reads the source. Both sides must be checked: a trailing `)` alone is
    ambiguous, because the last operand of a parenthesised multi-line expression is also followed by `)` without being
    grouped itself.
    """
    lines = source.splitlines()
    findings: list[Finding] = []

    def charBefore(row: int, column: int) -> str:
        while row >= 1:
            head = lines[row - 1][:column].rstrip()
            if head:
                return head[-1]
            row, column = row - 1, len(lines[row - 2]) if row >= 2 else 0

        return ''

    def charAfter(row: int, column: int) -> str:
        while row <= len(lines):
            tail = lines[row - 1][column:].lstrip()
            if tail:
                return tail[0]
            row, column = row + 1, 0

        return ''

    for node in ast.walk(tree):
        if not isinstance(node, ast.BoolOp) or not isinstance(node.op, ast.Or):
            continue

        for operand in node.values:
            if not isinstance(operand, ast.BoolOp) or not isinstance(operand.op, ast.And):
                continue

            opens = charBefore(operand.lineno, operand.col_offset) == '('
            closes = charAfter(operand.end_lineno or operand.lineno, operand.end_col_offset or 0) == ')'
            if not (opens and closes):
                detail = f'`{ast.unparse(operand)}` needs its own parentheses'
                findings.append(Finding(checked_file, operand.lineno, 'NAR007', detail))

    return findings


def calleeName(node: ast.stmt) -> str | None:
    if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
        return None

    func = node.value.func
    if isinstance(func, ast.Attribute):
        return func.attr
    return func.id if isinstance(func, ast.Name) else None


def checkModuleDocstring(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Require a module docstring, and a usage example on anything runnable.

    The docstring is the first thing a reader meets, before `main()`. A runnable module's docstring has an example
    invocation: invocation varies per program, and a reader shouldn't reconstruct the invocation from `argparse` calls
    further down.

    Returns:
        One finding for a missing docstring, or one for a runnable module with no example invocation in the module
        docstring.
    """
    runnable = any(isinstance(node, ast.If) and '__main__' in ast.unparse(node.test) for node in tree.body)

    docstring = ast.get_docstring(tree)
    if docstring is None:
        definitions = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        exempt = (checked_file.name == '__init__.py' and not tree.body) or (len(definitions) == 1 and not runnable)
        if exempt:
            return []

        return [Finding(checked_file, 1, 'NAR009', 'module has no docstring')]

    if not runnable:
        return []

    shows_usage = any(line.lstrip().startswith(('$', '>>>', 'python3 ', 'python ')) for line in docstring.splitlines())
    if not shows_usage:
        return [Finding(checked_file, 1, 'NAR009', 'runnable module: docstring shows no example invocation')]

    return []


# fmt: off
SKIPPED_DIRECTORIES = frozenset({
    '.venv', 'venv', '.lintenv', '.git', '.tox', 'build', 'dist',
    '__pycache__', 'node_modules', '.mypy_cache', '.ruff_cache',
})
# fmt: on


def discoverPython(root: Path) -> list[Path]:
    # ruff excludes a virtual environment. Skip the same trees, so `checks.py .` doesn't report a finding in installed
    # third-party code
    return [found for found in findFiles(root, '*.py') if not SKIPPED_DIRECTORIES & set(found.parts)]


def calledNames(node: ast.AST) -> set[str]:
    called: set[str] = set()
    for inner in ast.walk(node):
        if not isinstance(inner, ast.Call):
            continue

        target = inner.func
        if isinstance(target, ast.Name):
            called.add(target.id)
        elif isinstance(target, ast.Attribute):
            called.add(target.attr)

    return called


def reachableFunctions(tree: ast.Module) -> set[str]:
    """Find every function reachable from module level or from `main`.

    Names are matched without scope analysis, so a method and a function that share a name are one node. That
    over-approximates reachability. A false NAR010 finding on an orphan is safer than a missed live FIXME.

    A module without a `main` or a `__main__` block is a library module. Its callers are in files outside this check, so
    every function in the module counts as reachable.
    """
    defined = {node.name: node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}

    # The callers of a library module (no main, no __main__ block) are in other files. This check doesn't read them, so
    # every function counts as reachable.
    entry = {name for name in defined if name == 'main'}
    runnable = any(isinstance(node, ast.If) and '__main__' in ast.unparse(node.test) for node in tree.body)
    if not entry and not runnable:
        return set(defined)

    frontier = set(entry)
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            frontier |= calledNames(node) & set(defined)

    reachable: set[str] = set()
    while frontier:
        name = frontier.pop()
        if name in reachable:
            continue

        reachable.add(name)
        frontier |= calledNames(defined[name]) & set(defined)

    return reachable


def enclosingFunction(tree: ast.Module, line: int) -> str | None:
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.lineno <= line <= (node.end_lineno or node.lineno):
            return node.name

    return None


def checkDocstringSample(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag a docstring whose body is entirely indented.

    `ruff format` strips the common leading indent from a docstring body, so a body that is all sample loses the
    alignment and the pasted table, log line or conversion becomes prose. One line at column 0 anchors the block.
    """
    findings: list[Finding] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        docstring = ast.get_docstring(node, clean=False)
        if docstring is None:
            continue

        body = [line for line in docstring.splitlines()[1:] if line.strip()]
        if not body:
            continue

        literal = node.body[0]
        base = literal.col_offset
        if min(len(line) - len(line.lstrip()) for line in body) > base:
            detail = f'add one body line at column {base}, or ruff format will flatten the sample'
            findings.append(Finding(checked_file, literal.lineno, 'NAR011', detail))

    return findings


def checkFixmeReachability(tree: ast.Module, source: str, checked_file: Path) -> list[Finding]:
    """Flag a FIXME sitting in code that runs.

    The two markers mean different things. A TODO is deferred work and never blocks. A FIXME is either a merge blocker,
    or a known correctness problem parked in a function that isn't called, left as a danger sign for whoever next
    considers wiring that code into the hot loop.

    Only the first kind is a defect. Reachability separates the two.

    Returns:
        One finding per FIXME inside a function reachable from an entry point.
    """
    reachable = reachableFunctions(tree)
    findings: list[Finding] = []

    for number, text in enumerate(source.splitlines(), start=1):
        if 'FIXME' not in text or not text.lstrip().startswith('#'):
            continue

        owner = enclosingFunction(tree, number)
        if owner is None or owner in reachable:
            where = f'in {owner}' if owner else 'at module level'
            findings.append(Finding(checked_file, number, 'NAR010', f'FIXME {where}, which runs'))

    return findings


def checkProseWording(tree: ast.Module, source: str, checked_file: Path) -> list[Finding]:
    return proseWording([*commentLines(source), *docstringLines(tree)], checked_file)


def proseWording(prose_lines: list[tuple[int, str]], checked_file: Path) -> list[Finding]:
    list_items = {number for number, text in prose_lines if re.match(r'[*-]\s', text)}
    return wordingFindings(prose_lines, list_items, checked_file)


def checkOneLineDocstring(tree: ast.Module, checked_file: Path) -> list[Finding]:
    """Flag a docstring on a function whose body, below the docstring, is one statement on one line.

    A stub is exempt: a body of `...`, `pass` or `raise NotImplementedError`, and a function under `@abstractmethod` or
    `@overload`. A stub doesn't have an implementation to read, and the docstring of a stub is the contract of an
    interface.

    Returns:
        One finding per function, at the `def` line.
    """
    STUB_DECORATORS = {'abstractmethod', 'overload'}
    findings: list[Finding] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or ast.get_docstring(node) is None:
            continue
        decorators = {ast.unparse(decorator).rsplit('.', 1)[-1] for decorator in node.decorator_list}
        if oneLineBody(node) and not isStub(node.body[1]) and not decorators & STUB_DECORATORS:
            findings.append(Finding(checked_file, node.lineno, 'NAR023', node.name))
    return findings


def oneLineBody(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = node.body[1:] if ast.get_docstring(node) is not None else node.body
    return len(body) == 1 and body[0].lineno == body[0].end_lineno


def isStub(statement: ast.stmt) -> bool:
    if isinstance(statement, ast.Pass):
        return True
    if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant):
        return statement.value.value is Ellipsis
    if isinstance(statement, ast.Raise) and statement.exc is not None:
        raised = statement.exc.func if isinstance(statement.exc, ast.Call) else statement.exc
        return isinstance(raised, ast.Name) and raised.id == 'NotImplementedError'
    return False


def checkConstantValues(tree: ast.Module, source: str, checked_file: Path) -> list[Finding]:
    """Flag a number in a comment that is the value of a constant the comment names, or of a constant just below.

    A constant is an assignment of a number literal to an UPPER_CASE name, at any level. Just below is on the line of
    the comment or on the 3 lines after the comment. 0 and 1 are left out, and so is a number in backticks.

    Returns:
        One finding per comment line and constant.
    """
    # matches:
    # `10` and `0.25`
    # rejects:
    # `v2` and `1.2.0`
    NUMBER = re.compile(r'(?<![\w.])\d+(?:\.\d+)?(?![\w.])')
    CONSTANT_NAME = re.compile(r'[A-Z][A-Z0-9_]*')
    constants = [
        (node.lineno, node.targets[0].id, float(node.value.value))
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and CONSTANT_NAME.fullmatch(node.targets[0].id)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, (int, float))
        and not isinstance(node.value.value, bool)
        and node.value.value not in {0, 1}
    ]
    # comment lines on consecutive lines are one block, so a name and a value on two lines of one comment match
    blocks: list[list[tuple[int, str]]] = []
    for number, text in commentLines(source):
        if blocks and blocks[-1][-1][0] == number - 1:
            blocks[-1].append((number, text))
        else:
            blocks.append([(number, text)])
    findings: list[Finding] = []
    for block in blocks:
        block_text = '\n'.join(text for _number, text in block)
        # a backtick span can wrap onto the next line. Blank the span and keep each newline
        masked = re.sub(r'`[^`]*`', lambda span: re.sub(r'[^\n]', ' ', span.group(0)), block_text).split('\n')
        for (number, _text), masked_text in zip(block, masked, strict=True):
            values = {float(value) for value in NUMBER.findall(masked_text)}
            for declared, name, value in constants:
                is_below = block[0][0] <= declared <= block[-1][0] + 3
                if value in values and (is_below or re.search(rf'\b{name}\b', block_text)):
                    findings.append(Finding(checked_file, number, 'NAR027', name))
    return findings


def checkReturnContract(tree: ast.Module, source: str, checked_file: Path) -> list[Finding]:
    """Flag a function whose body opens with a comment about what the function returns.

    The contract belongs in the docstring, and only when the return type leaves the contract unclear. The comment is the
    block of full-line comments directly above the first statement after the docstring. The comment counts when it opens
    with `returns`, `None when`, `None unless`, or `the result`.

    Returns:
        One finding per function, at the first line of the comment.
    """
    CONTRACT = re.compile(r'(?:returns?\b|none (?:when|unless|if)\b|the result\b|a returned\b)', re.IGNORECASE)
    lines = source.splitlines()
    findings: list[Finding] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = node.body[1:] if ast.get_docstring(node) is not None else node.body
        if not body:
            continue
        first = body[0].lineno
        above = first - 1
        while above >= 1 and lines[above - 1].lstrip().startswith('#'):
            above -= 1
        if above + 1 == first:
            continue
        # `None when` can wrap onto the second line of the comment
        opening = ' '.join(line.strip().lstrip('#').strip() for line in lines[above : first - 1])
        if CONTRACT.match(opening):
            findings.append(Finding(checked_file, above + 1, 'NAR019', repr(opening[:40])))
    return findings


def proseInventory(checked_file: Path, changed_lines: set[int] | None = None) -> list[tuple[int, str]]:
    """List every sentence of every comment and docstring in one file, or of one page, in line order.

    A Markdown, HTML or plain text page is prose throughout, so every sentence of the page is listed. The lines of a
    comment, a docstring, or a paragraph are joined first, so a sentence wrapped over several lines is listed whole, on
    the line where the sentence starts. `changed_lines` limits the list to passages with a changed line.

    Returns:
        Line number and sentence, or nothing for a file that cannot be read or parsed.
    """
    try:
        if checked_file.suffix.lower() in prose.PROSE_SUFFIXES:
            passages = prose.readPassages(checked_file)
        else:
            source = checked_file.read_text(encoding='utf-8')
            passages = codeprose.passages(source)
    except (OSError, UnicodeDecodeError, SyntaxError):
        return []

    kept = [passage for passage in passages if changed_lines is None or changed_lines & set(passage.lines)]
    sentences = [pair for passage in kept for pair in passage.sentences()]
    # sorted() is stable, so with the line as the key, two sentences on one line are listed in reading order
    return sorted((pair for pair in sentences if not DIVIDER.search(pair[1])), key=lambda pair: pair[0])


def declarationList(
    checked_file: Path,
    changed_lines: set[int] | None = None,
    uses: UseIndex | None = None,
) -> list[Declaration]:
    """List the NAR116 review list of one Python file, in line order.

    The list has each function, class, module constant and class field with a docstring or a comment, and each function
    over LONG_FUNCTION_LINES body lines without a docstring. A function with a body of one line is NAR023. A comment is
    a block of whole-line comments that ends on the line above the declaration and the decorators, or a comment on the
    line of the declaration. `changed_lines` limits the list to declarations with a changed line in the first line, the
    docstring, or the comment.

    The context of an entry is the code that a reader sees beside the docstring or the comment. For a function, the
    context is the body below the docstring. For a class, a field or a constant, the context is the lines of `uses` with
    the name, and for a class without such a line, the body below the docstring.

    Returns:
        The entries, or nothing for a file that cannot be read or parsed.
    """
    try:
        source = checked_file.read_text(encoding='utf-8')
        tree = ast.parse(source)
    except (OSError, UnicodeDecodeError, SyntaxError):
        return []

    lines = source.splitlines()
    whole_line = {token.start[0] for token in codeprose.commentTokens(source) if token.line.strip().startswith('#')}
    beside = {token.start[0] for token in codeprose.commentTokens(source) if not token.line.strip().startswith('#')}
    owners = {id(field): node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef) for field in node.body}
    entries: list[Declaration] = []
    for node in declarationNodes(tree):
        first = min([node.lineno, *(decorator.lineno for decorator in getattr(node, 'decorator_list', []))])
        comment = set()
        above = first - 1
        while above in whole_line:
            comment.add(above)
            above -= 1
        if node.lineno in beside:
            comment.add(node.lineno)
        docstring_lines: set[int] = set()
        detail = ''
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and ast.get_docstring(node):
            docstring = node.body[0]
            docstring_lines = set(range(docstring.lineno, (docstring.end_lineno or docstring.lineno) + 1))
            detail = 'with a docstring'
        elif comment:
            detail = 'with a comment'
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if oneLineBody(node):
                continue
            body = node.body[1:] if docstring_lines and len(node.body) > 1 else node.body
            body_end = max((getattr(child, 'end_lineno', None) or 0) for child in ast.walk(node))
            if not detail and body_end - body[0].lineno + 1 > LONG_FUNCTION_LINES:
                detail = 'without a docstring'
        if not detail:
            continue
        if changed_lines is not None and not changed_lines & ({node.lineno} | comment | docstring_lines):
            continue
        context: tuple[str, ...] = ()
        if detail != 'without a docstring':
            context = declarationContext(node, checked_file, lines, uses, owner=owners.get(id(node)))
        entries.append(Declaration(node.lineno, lines[node.lineno - 1].strip(), detail, context))
    return sorted(entries, key=lambda entry: entry.line)


def declarationContext(
    node: ast.stmt,
    checked_file: Path,
    lines: list[str],
    uses: UseIndex | None,
    *,
    owner: str | None,
) -> tuple[str, ...]:
    """Pick the code that declarationList() lists below a declaration: the code beside the docstring or the comment.

    `owner` is the name of the class of a field, and None for a declaration outside a class body.
    """
    here = Place(checked_file.resolve(), node.lineno)
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        body = node.body[1:] if ast.get_docstring(node) else node.body
        code = bodyContext(body, node.end_lineno or node.lineno, lines)
        if isinstance(node, ast.ClassDef) and uses is not None:
            return uses.listNameUses(node.name, here) or code
        return code
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign):
        targets = [node.target]
    else:
        return ()
    names = [target.id for target in targets if isinstance(target, ast.Name)]
    if uses is None or not names:
        return ()
    if owner is None:
        return uses.listNameUses(names[0], here)
    return uses.listFieldUses(names[0], owner, here)


def bodyContext(body: list[ast.stmt], end: int, lines: list[str]) -> tuple[str, ...]:
    if not body:
        return ()
    numbers = [number for number in range(body[0].lineno, end + 1) if lines[number - 1].strip()]
    return tuple(f'{number}: {lines[number - 1].strip()}' for number in numbers[:CONTEXT_LINES])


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


def liftOpeningSections(source: str, changed_lines: set[int] | None) -> str:
    """Move a section header such as `Raises:` from the opening line of a docstring to the margin of the next line.

    When `Raises:` is on the line of the opening quotes, `ruff format` strips the common indent of the lines below, so
    the entries of the section lose their indent. When the opening quotes are on a line by themselves, `ruff format`
    leaves the indent of the entries. An entry that an earlier `ruff format` moved to the margin gets the indent back.
    `changed_lines` limits the move to docstrings with a changed line.

    Returns:
        The source with each such docstring moved, or the source as given when the source doesn't parse.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    lines = source.splitlines(keepends=True)
    for literal in sorted(codeprose.docstringLiterals(tree), key=lambda found: -found.lineno):
        end = literal.end_lineno or literal.lineno
        if changed_lines is not None and not changed_lines & set(range(literal.lineno, end + 1)):
            continue
        opening = lines[literal.lineno - 1]
        quoted = OPENING_SECTION.match(opening, literal.col_offset)
        if quoted is None:
            continue
        margin = opening[: literal.col_offset]
        # a line at the margin, other than the closing quotes, is an entry that lost the indent of the section
        body = [
            f'    {line}' if line.startswith(margin) and line[len(margin) :][:1] not in {' ', '\n', '"', "'"} else line
            for line in lines[literal.lineno : end]
        ]
        lines[literal.lineno - 1 : end] = [f'{margin}{quoted["quote"]}\n', f'{margin}{quoted["header"]}\n', *body]
    return ''.join(lines)


def refactorCandidates(
    checked_files: list[Path],
    changed: dict[Path, set[int]] | None = None,
) -> list[Candidate]:
    """List the comments and the code that a code change often makes simpler: each comment on a class field, each
    sentence of a comment or docstring at two or more places, and each function body with the shape of another body.

    A field comment can often be a name or a type. A sentence at two or more places, or two bodies of one shape, can
    often be a shared function or a constant. `changed`, with --since, limits the list to a field comment with a changed
    line, and to a repeated sentence or a shape with a changed copy.

    Returns:
        The entries are in file and line order. The entry of a repeated sentence or a shape is at the first place of the
        sentence or the shape, and has the other places in the text. The context of a field comment is the lines of
        indexUses() that read, set or pass the field.
    """
    parsed = parseFiles(checked_files)
    uses = indexUses(parsed)
    entries: list[Candidate] = []
    for parsed_file in parsed:
        changed_lines = changedLinesOf(changed, parsed_file.path)
        comments = {token.start[0]: token for token in codeprose.commentTokens(parsed_file.source)}
        for field in fieldComments(parsed_file.tree, comments):
            if changed_lines is None or changed_lines & field.lines:
                here = Place(parsed_file.path.resolve(), field.line)
                context = uses.listFieldUses(field.name, field.owner, here)
                entries.append(Candidate(parsed_file.path, field.line, f'field comment: {field.text}', context))
    others = [*repeatedSentences(parsed, changed), *sameShapes(parsed, changed)]
    entries.extend(Candidate(path, line, text, ()) for path, line, text in others)
    return sorted(entries, key=lambda entry: (str(entry.path), entry.line))


def repeatedSentences(
    parsed: list[ParsedFile],
    changed: dict[Path, set[int]] | None,
) -> list[tuple[Path, int, str]]:
    """List each sentence at two or more places. A sentence counts from REPEATED_SENTENCE_WORDS words, and the sections
    of a docstring, such as a `Raises:` entry, are left out. Sentences with the same places are one entry, such as the
    shared Args: text of two functions.
    """
    # the key of both maps is the sentence in lower case with single spaces
    places: dict[str, list[Place]] = {}
    first_wording: dict[str, str] = {}
    for parsed_file in parsed:
        for number, sentence in repeatableSentences(parsed_file.tree, codeprose.commentPassages(parsed_file.source)):
            key = ' '.join(sentence.lower().split())
            places.setdefault(key, []).append(Place(parsed_file.path, number))
            first_wording.setdefault(key, sentence)
    groups: dict[PlaceGroup, list[str]] = {}
    for key, copies in places.items():
        spots = PlaceGroup(tuple(sorted(set(copies))))
        if len(spots.places) < 2:
            continue
        if changed is not None and not any(spot.line in changed.get(spot.path.resolve(), ()) for spot in spots.places):
            continue
        groups.setdefault(spots, []).append(first_wording[key])
    entries: list[tuple[Path, int, str]] = []
    for group, sentences in groups.items():
        first, *others = group.places
        also = ', '.join(f'{other.path.name}:{other.line}' for other in others)
        shown = sentences[0] if len(sentences) == 1 else f'{sentences[0]} (and {len(sentences) - 1} more sentences)'
        entries.append((first.path, first.line, f'at {len(others) + 1} places (also {also}): {shown}'))
    return entries


def sameShapes(
    parsed: list[ParsedFile],
    changed: dict[Path, set[int]] | None,
) -> list[tuple[Path, int, str]]:
    """List each function whose body has the shape of the body of another function, by bodyShape().

    `readTablePositiveInt()` and `_readPositiveInt()` have one shape when each function reads a value, rejects a bool or
    a value under 1, and returns the value, with another exception and another message.
    """
    shapes: dict[str, list[ShapedFunction]] = {}
    for parsed_file in parsed:
        for node in ast.walk(parsed_file.tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (shape := bodyShape(node)):
                lines = range(node.lineno, (node.end_lineno or node.lineno) + 1)
                place = Place(parsed_file.path, node.lineno)
                shapes.setdefault(shape, []).append(ShapedFunction(place, node.name, lines))
    entries: list[tuple[Path, int, str]] = []
    for functions in shapes.values():
        if len(functions) < 2:
            continue
        if changed is not None and not any(
            changed.get(function.place.path.resolve(), set()) & set(function.lines) for function in functions
        ):
            continue
        first, *others = sorted(functions, key=lambda function: function.place)
        also = ', '.join(f'{other.place.path.name}:{other.place.line} {other.name}()' for other in others)
        entries.append((first.place.path, first.place.line, f'same shape as {also}: {first.name}()'))
    return entries


def bodyShape(function: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    """Write the body of a function without the docstring, with each name, string and number blanked. Two bodies that
    differ only in names and literals have the same shape.

    Returns:
        The shape, or None for a body under SHAPE_STATEMENTS statements.
    """
    body = function.body[1:] if ast.get_docstring(function) is not None else function.body
    if len(body) < SHAPE_STATEMENTS:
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


def fieldComments(tree: ast.Module, comments: dict[int, tokenize.TokenInfo]) -> list[FieldComment]:
    """Find the comment of each annotated field in a class body: a comment on the line of the field, or a block of
    whole-line comments that ends on the line above the field.
    """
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


def repeatableSentences(tree: ast.Module, passages: list[prose.Passage]) -> list[tuple[int, str]]:
    """List the sentences of the comment passages and of the docstrings outside a section such as `Raises:`, with the
    first line of the passage or the docstring. A sentence has at least REPEATED_SENTENCE_WORDS words.
    """
    found: list[tuple[int, str]] = []
    for passage in passages:
        found.extend((passage.lines[0], sentence) for sentence in splitSentences(' '.join(passage.texts)))
    for literal in codeprose.docstringLiterals(tree):
        for paragraph in str(literal.value).split('\n\n'):
            if codeprose.SECTION_HEADER.match(paragraph.strip().split('\n')[0]):
                continue
            found.extend((literal.lineno, sentence) for sentence in splitSentences(paragraph))
    return [(number, sentence) for number, sentence in found if len(sentence.split()) >= REPEATED_SENTENCE_WORDS]


def splitSentences(text: str) -> list[str]:
    return [sentence for sentence in re.split(r'(?<=[.!?])\s+', ' '.join(text.split())) if sentence]


def wholeLine(token: tokenize.TokenInfo) -> bool:
    return token.line[: token.start[1]].strip() == ''


def summaryList(checked_file: Path, changed_lines: set[int] | None = None) -> list[tuple[int, str]]:
    """List each docstring summary line of a function whose words are all in the code: the name of the function, the
    parameters, and the names and strings of the first line of the body.

    `Read preferences.json.` above `return self._loadJson(PREFERENCES_FILE)` is on the list. A word matches the code
    when the word and a word of the code are one verb of SUMMARY_SYNONYMS, or are equal after a plural ending comes off.
    A word of SUMMARY_FILLER doesn't count. `changed_lines` limits the list to docstrings with a changed line.

    Returns:
        The line number and the text of each summary line, or nothing for a file that can't be read or parsed.
    """
    try:
        tree = ast.parse(checked_file.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, SyntaxError):
        return []
    entries: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or len(node.body) < 2:
            continue
        docstring = ast.get_docstring(node)
        if not docstring:
            continue
        literal = node.body[0]
        summary = docstring.split('\n\n')[0].replace('\n', ' ').strip()
        if changed_lines is not None and not changed_lines & set(range(literal.lineno, (literal.end_lineno or 0) + 1)):
            continue
        summary_words = {word for word in splitWords(summary) if word not in SUMMARY_FILLER}
        first = node.body[1]
        code_words = splitWords(node.name)
        for argument in [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]:
            code_words |= splitWords(argument.arg)
        for child in ast.walk(first):
            if getattr(child, 'lineno', None) != first.lineno:
                continue
            if isinstance(child, ast.Name):
                code_words |= splitWords(child.id)
            elif isinstance(child, ast.Attribute):
                code_words |= splitWords(child.attr)
            elif isinstance(child, ast.Constant) and isinstance(child.value, str):
                code_words |= splitWords(child.value)
        if summary_words and all(summaryWordInCode(word, code_words) for word in summary_words):
            entries.append((literal.lineno, summary))
    return sorted(entries)


def splitWords(text: str) -> set[str]:
    """Split a name or a sentence into lower-case words: `_loadJson` → load and json, `PREFERENCES_FILE` → preferences
    and file."""
    spaced = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', text)
    return {word.lower() for word in re.findall(r'[A-Za-z][A-Za-z0-9]*', spaced)}


def summaryWordInCode(word: str, code_words: set[str]) -> bool:
    stems = {stemOf(code_word) for code_word in code_words}
    if stemOf(word) in stems:
        return True
    return any(word in verbs and verbs & code_words for verbs in SUMMARY_SYNONYMS)


def stemOf(word: str) -> str:
    for ending in ('ies', 'es', 's'):
        if word.endswith(ending) and len(word) > len(ending) + 2:
            return word[: -len(ending)] + ('y' if ending == 'ies' else '')
    return word


def declarationNodes(tree: ast.Module) -> list[ast.stmt]:
    """List each function and class at any depth, and each assignment in the body of the module or of a class."""
    found: list[ast.stmt] = []
    pending: list[ast.AST] = [tree]
    while pending:
        parent = pending.pop()
        for child in ast.iter_child_nodes(parent):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                found.append(child)
                pending.append(child)
            elif isinstance(child, (ast.Assign, ast.AnnAssign)) and isinstance(parent, (ast.Module, ast.ClassDef)):
                found.append(child)
            elif not isinstance(child, ast.expr):
                pending.append(child)
    return found


def commentLines(source: str) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    for token in codeprose.commentTokens(source):
        text = token.string.lstrip('#').strip()
        pragma = codeprose.PRAGMA.match(text)
        divider = DIVIDER.search(text)
        if text and not pragma and not divider:
            lines.append((token.start[0], text))

    return lines


def docstringLines(tree: ast.Module) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if ast.get_docstring(node) is None:
            continue

        literal = node.body[0]
        if not isinstance(literal, ast.Expr) or not isinstance(literal.value, ast.Constant):
            continue

        for offset, text in enumerate(str(literal.value.value).splitlines()):
            stripped = text.strip()
            if stripped and not stripped.startswith(('$', '>>>')):
                lines.append((literal.lineno + offset, stripped))

    return lines


def suppressedLines(source: str) -> dict[int, set[str]]:
    """Map each line with a `# noqa: NARxxx` comment to the codes that the comment silences.

    Every check here is a heuristic over syntax, so each one can be wrong. A suppression clears a false positive with no
    change to correct code.

    Returns:
        Line number to the set of codes suppressed on that line, or `{'ALL'}` for a bare `# noqa`.
    """
    suppressed: dict[int, set[str]] = {}
    for number, text in enumerate(source.splitlines(), start=1):
        found = codeprose.NOQA.search(text)
        if not found:
            continue

        codes = found.group('codes')
        suppressed[number] = {c.strip() for c in codes.split(',') if c.strip()} if codes else {'ALL'}

    return suppressed


def checkFile(checked_file: Path) -> list[Finding]:
    """Run every check against one file.

    An unreadable file is reported like any other finding, so a run over a directory doesn't stop at the first bad path.

    Returns:
        Every finding for this file. For a file that cannot be read, a single NAR000. For a file that does not parse, a
        NAR000 and the wording findings of the comments.
    """
    if checked_file.suffix.lower() in prose.PROSE_SUFFIXES:
        return checkPage(checked_file)
    try:
        source = checked_file.read_text(encoding='utf-8')
    except OSError as exc:
        return [Finding(checked_file, 0, 'NAR000', f'unreadable: {exc.strerror}')]
    except UnicodeDecodeError as exc:
        return [Finding(checked_file, 0, 'NAR000', f'not UTF-8: {exc.reason}')]

    suppressed = suppressedLines(source)
    try:
        tree = ast.parse(source, filename=str(checked_file))
    except SyntaxError as exc:
        # the comments of a file that does not parse, such as a file in the middle of an edit, still get the wording
        # checks
        syntax = Finding(checked_file, exc.lineno or 0, 'NAR000', f'syntax error: {exc.msg}')
        worded = proseWording(commentLines(source), checked_file)
        return [syntax, *(f for f in worded if not (suppressed.get(f.line, set()) & {f.code, 'ALL'}))]

    findings = [
        *checkGlobalDeclarations(tree, checked_file),
        *checkHasattrSelf(tree, checked_file),
        *checkArgsPerLine(tree, checked_file),
        *checkRaisesSection(tree, checked_file),
        *checkAnnotationComplexity(tree, checked_file),
        *checkBoolOpParens(tree, source, checked_file),
        *checkModuleDocstring(tree, checked_file),
        *checkFixmeReachability(tree, source, checked_file),
        *checkDocstringSample(tree, checked_file),
        *checkProseWording(tree, source, checked_file),
        *checkReturnContract(tree, source, checked_file),
        *checkOneLineDocstring(tree, checked_file),
        *checkConstantValues(tree, source, checked_file),
    ]
    blocks = codeprose.commentBlocks(source)
    unfilled = rewrap.unfilledLines(source, blocks, None)
    findings.extend(Finding(checked_file, number, 'NAR125', 'comment') for number in unfilled)

    return [f for f in findings if not (suppressed.get(f.line, set()) & {f.code, 'ALL'})]


### vocabulary #########################################################################################################


@dataclass(frozen=True)
class ParsedFile:
    path: Path
    source: str
    tree: ast.Module


@dataclass(frozen=True, order=True)
class Place:
    path: Path
    line: int


@dataclass(frozen=True)
class PlaceGroup:
    # in file and line order
    places: tuple[Place, ...]


@dataclass(frozen=True)
class ShapedFunction:
    place: Place
    name: str
    # the lines of the function, from the def line
    lines: range


@dataclass(frozen=True)
class FieldComment:
    # the line of the field
    line: int
    # the class of the field
    owner: str
    name: str
    text: str
    # the lines of the field and of the comment
    lines: frozenset[int]


@dataclass(frozen=True)
class Candidate:
    path: Path
    line: int
    text: str
    # the code below the entry in the review list
    context: tuple[str, ...]


@dataclass(frozen=True)
class Declaration:
    line: int
    # the first line of the declaration
    declaration: str
    detail: str
    # the code that declarationContext() picks for the review list
    context: tuple[str, ...]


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
            for place in places[:CONTEXT_LINES]
        )


if __name__ == '__main__':
    sys.exit(main())
