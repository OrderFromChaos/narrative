"""Check the comments of C, C++, JavaScript, TypeScript, Verilog, and CSS files, and the named pages.

Python and Java have a check.py in their folder of lang/. This module checks the languages whose comments codeprose.py
in this folder reads, and each Markdown, HTML, or plain text page named on the command line. A directory expands to the
files of those languages below the directory.

The steps, in order:
1. Each paragraph of a comment is filled again up to the line limit of the file. --since limits the re-wrap to
   paragraphs with a changed line. --no-fix skips the re-wrap, and each paragraph that the re-wrap would change is a
   NAR125 finding.
2. The wording checks NAR012 to NAR016, NAR018 and NAR024 of wording.py run over the comment passages and the pages,
   NAR028 runs over the pages, and NAR030 runs over the Markdown pages. --pr-body skips NAR015 on the pages.
3. agentverbs.py runs with the interpreter of the lint venv.

The module looks for the line limit of a file in the directory of the file and in each directory above the file up to
the repository root. The limit comes from the first of these directories with one of these files:
- an `.editorconfig` section for the file with `max_line_length`
- for a C or C++ file, a `.clang-format`
- for a JavaScript or TypeScript file, a prettier config

When a `.clang-format` doesn't have `ColumnLimit`, the limit is the limit of the `BasedOnStyle` style. When a prettier
config doesn't have `printWidth`, the limit is 80, the prettier default. If the directories up to the repository root
don't have one of these files, the limit is 120.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
from collections.abc import Sequence
from pathlib import Path

import codeprose
import rewrap
import verifycore
import wording
from verifycore import Checked, Output, Result, VerifyRun
from wording import ChangedLines, Finding


### standard library only. runlanguage.py imports this module with the python3 that runs verify.py

SKIPPED = frozenset({'.git', 'node_modules', 'build', 'dist', 'out', 'vendor', 'third_party', '.narrative_cache'})
DEFAULT_WIDTH = rewrap.WIDTH
# the printWidth default of prettier
PRETTIER_WIDTH = 80
# the ColumnLimit of each BasedOnStyle of clang-format. clang-format doesn't limit lines when ColumnLimit is 0. LLVM is
# the style when the config doesn't have BasedOnStyle
CLANG_FORMAT_WIDTHS = {
    'llvm': 80,
    'google': 80,
    'chromium': 80,
    'mozilla': 80,
    'webkit': 0,
    'microsoft': 120,
    'gnu': 79,
}
C_SUFFIXES = frozenset({'.c', '.h', '.cc', '.cpp', '.cxx', '.hh', '.hpp', '.hxx', '.ipp', '.c++', '.h++'})
SCRIPT_SUFFIXES = frozenset({'.js', '.mjs', '.cjs', '.jsx', '.ts', '.mts', '.cts', '.tsx'})


def listRoots(paths: list[Path], _args: argparse.Namespace) -> list[Path]:
    """Return each directory, page and file that codeprose.py reads, and print a line for a named file without a check.

    The check.py of Java and of Python reads the named `.java` and `.py` files.
    """
    roots = [path for path in paths if path.is_dir() or wording.isPage(path) or codeprose.readable(path.suffix)]
    for path in paths:
        if path not in roots and path.suffix not in {'.py', '.java'}:
            print(f'verify.py: no check for {path}')
    return roots if paths else [Path()]


def discoverSources(roots: list[Path]) -> list[Path]:
    """Find every file at or below the roots that codeprose.py reads. Build and vendored directories are skipped."""
    found: list[Path] = []
    for root in roots:
        if root.is_dir():
            found.extend(wording.findFiles(root, *codeprose.GIT_PATTERNS, skipped=SKIPPED))
        elif codeprose.readable(root.suffix):
            found.append(root)
    return found


def checkFiles(run: VerifyRun, args: argparse.Namespace) -> Checked:
    """Re-wrap the comments unless --no-fix is given, then run the wording checks and agentverbs.py."""
    results: list[Result] = []
    if run.sources and not args.no_fix:
        results.append(rewrapSources(run.sources, run.changed))
    results.append(checkWording(run.sources, run.pages, run.changed, pr_body=args.pr_body))
    targets = [str(path) for path in [*run.sources, *run.pages]]
    since = ['--since', run.since] if run.since else []
    cache = ['--cache', str(run.cache_dir / 'prose-cache.json')]
    agent_verbs = verifycore.CORE_TOOLS / 'agentverbs.py'
    results.append(gradeAgentVerbs(verifycore.runScript(run.python, agent_verbs, *targets, *since, *cache)))
    return Checked(results)


def rewrapSources(sources: Sequence[Path], changed: ChangedLines | None) -> Result:
    """Fill the paragraphs of the comments of each file again up to the line limit of the file, and write the file."""
    rewrapped: list[str] = []
    for source_path in sources:
        source = source_path.read_text(encoding='utf-8')
        width = readLineLimit(source_path)
        blocks = codeprose.readCommentBlocks(source, source_path.suffix)
        filled = rewrap.rewrapSource(source, blocks, wording.changedLinesOf(changed, source_path), width=width)
        if filled != source:
            source_path.write_text(filled, encoding='utf-8')
            rewrapped.append(f'{source_path}: re-wrapped at column {width}')
    # the note has a line for each re-wrapped file, with the column of the file
    return Result('rewrap', True, f'{len(rewrapped)} files re-wrapped', '', note='\n'.join(rewrapped))


def checkWording(
    sources: Sequence[Path],
    pages: Sequence[Path],
    changed: ChangedLines | None,
    *,
    pr_body: bool,
) -> Result:
    """Run the wording checks and NAR125 over each file, and the wording checks over each page.

    The rule against changelog wording doesn't cover the body of a pull request, so NAR015 doesn't run on a page under
    `pr_body`.
    """
    findings: list[Finding] = []
    for source_path in sources:
        found = checkSource(source_path)
        if (changed_lines := wording.changedLinesOf(changed, source_path)) is not None:
            spans = codeprose.mapChangeSpans(source_path)
            found = [f for f in found if f.code == 'NAR000' or wording.inChange(changed_lines, spans, f.line)]
        findings.extend(found)
    for page in pages:
        found = [f for f in wording.checkPage(page) if not (pr_body and f.code == 'NAR015')]
        if (changed_lines := wording.changedLinesOf(changed, page)) is not None:
            spans = wording.pageSpans(page)
            found = [f for f in found if f.code == 'NAR000' or wording.inChange(changed_lines, spans, f.line)]
        findings.extend(found)
    findings.sort(key=lambda finding: (str(finding.checked_file), finding.line))
    detail = '\n'.join(
        f'{finding}: {wording.RULES[finding.code]}' if finding.code in wording.RULES else str(finding)
        for finding in findings
    )
    return Result('wording', not findings, 'clean' if not findings else f'{len(findings)} findings', detail)


def checkSource(source_path: Path) -> list[Finding]:
    """Flag the wording of the comment passages of one file, and each paragraph that the re-wrap would change.

    Returns:
        Every finding that no `// noqa` on the line of the finding silences, or a single NAR000 for a file that cannot
        be read.
    """
    try:
        source = source_path.read_text(encoding='utf-8')
    except OSError as exc:
        return [Finding(source_path, 0, 'NAR000', f'unreadable: {exc.strerror}')]
    except UnicodeDecodeError as exc:
        return [Finding(source_path, 0, 'NAR000', f'not UTF-8: {exc.reason}')]

    passages = codeprose.readCommentPassages(source, source_path.suffix)
    prose_lines = [line for passage in passages for line in zip(passage.lines, passage.texts, strict=True)]
    list_items = {passage.lines[0] for passage in passages if passage.list_item}
    findings = wording.wordingFindings(prose_lines, list_items, source_path)
    width = readLineLimit(source_path)
    blocks = codeprose.readCommentBlocks(source, source_path.suffix)
    detail = f'paragraph not filled up to column {width}. verify.py re-wraps the paragraph'
    findings.extend(
        Finding(source_path, number, rewrap.RULE, detail)
        for number in rewrap.unfilledLines(source, blocks, None, width=width)
    )
    silenced = silencedCodes(source)
    return [finding for finding in findings if not silenced.get(finding.line, set()) & {finding.code, 'ALL'}]


def silencedCodes(source: str) -> dict[int, set[str]]:
    """Map each line with a `// noqa` to the codes that the noqa silences, or `{'ALL'}` for a bare `// noqa`."""
    silenced: dict[int, set[str]] = {}
    for number, line in enumerate(source.splitlines(), start=1):
        if found := codeprose.NOQA.search(line):
            codes = {code.strip() for code in (found['codes'] or '').split(',') if code.strip()}
            silenced[number] = codes or {'ALL'}
    return silenced


def readLineLimit(source_path: Path) -> int:
    """Find the last column of a comment line of one file from the configs in the module docstring.

    Returns:
        The column, or DEFAULT_WIDTH when the configs up to the repository root don't have a line limit.
    """
    resolved = source_path.resolve()
    for directory in resolved.parents:
        if (width := editorconfigWidth(directory, resolved)) is not None:
            return width
        if resolved.suffix.lower() in C_SUFFIXES and (width := clangFormatWidth(directory)) is not None:
            return width
        if resolved.suffix.lower() in SCRIPT_SUFFIXES and (width := prettierWidth(directory)) is not None:
            return width
        if (directory / '.git').exists():
            break
    return DEFAULT_WIDTH


def editorconfigWidth(directory: Path, source_path: Path) -> int | None:
    """Read `max_line_length` from the last section of `directory/.editorconfig` with the key that matches the file.

    Returns:
        The width, or None when the sections for the file don't have the key or the value is `off`.
    """
    # matches:
    # `[*.{c,h}]`
    SECTION = re.compile(r'^\s*\[(?P<glob>.+)\]\s*$')
    # matches:
    # `max_line_length = 100`
    MAX_LINE = re.compile(r'^\s*max_line_length\s*=\s*(?P<value>\w+)', re.IGNORECASE)
    try:
        lines = (directory / '.editorconfig').read_text(encoding='utf-8').splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    relative = source_path.relative_to(directory).as_posix()
    width: int | None = None
    matching = False
    for line in lines:
        if section := SECTION.match(line):
            matching = editorconfigMatches(section['glob'], relative)
        elif matching and (setting := MAX_LINE.match(line)):
            value = setting['value']
            width = int(value) if value.isdigit() else None
    return width


def editorconfigMatches(glob: str, relative: str) -> bool:
    """Decide whether an `.editorconfig` section glob such as `*.{c,h}` or `src/**.js` matches `relative`.

    `relative` is the path of the source file from the directory of the `.editorconfig`.

    A glob with no `/` matches the file name in any directory below, and `{a,b}` matches either word.
    """
    # matches:
    # `{c,h}`
    BRACES = re.compile(r'\{([^{}]*,[^{}]*)\}')
    if found := BRACES.search(glob):
        return any(
            editorconfigMatches(glob[: found.start()] + word + glob[found.end() :], relative)
            for word in found[1].split(',')
        )
    pattern = glob.lstrip('/').replace('**', '*')
    if '/' not in glob:
        return fnmatch.fnmatchcase(relative.rsplit('/', 1)[-1], pattern)
    return fnmatch.fnmatchcase(relative, pattern)


def clangFormatWidth(directory: Path) -> int | None:
    """Read the line limit from `.clang-format` or `_clang-format` in `directory`.

    Returns:
        `ColumnLimit`, else the limit of `BasedOnStyle`, else the LLVM limit. None when `directory` doesn't have a
        config, or when the limit is 0. clang-format doesn't limit the line length at 0.
    """
    # matches:
    # `ColumnLimit: 100`
    COLUMN_LIMIT = re.compile(r'^ColumnLimit:\s*(?P<width>\d+)', re.MULTILINE)
    # matches:
    # `BasedOnStyle: Google`
    BASED_ON = re.compile(r'^BasedOnStyle:\s*(?P<style>\w+)', re.MULTILINE)
    for name in ('.clang-format', '_clang-format'):
        try:
            config = (directory / name).read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        if limit := COLUMN_LIMIT.search(config):
            width = int(limit['width'])
        elif style := BASED_ON.search(config):
            width = CLANG_FORMAT_WIDTHS.get(style['style'].lower(), CLANG_FORMAT_WIDTHS['llvm'])
        else:
            width = CLANG_FORMAT_WIDTHS['llvm']
        return width or None
    return None


def prettierWidth(directory: Path) -> int | None:
    """Read `printWidth` from a prettier config in `directory`, or from the `prettier` key of `package.json`.

    Returns:
        The width, PRETTIER_WIDTH for a config with no `printWidth`, or None with no config.
    """
    # matches:
    # `"printWidth": 100`
    # `printWidth: 100`
    PRINT_WIDTH = re.compile(r'["\']?printWidth["\']?\s*[:=]\s*(?P<width>\d+)')
    for name in (
        '.prettierrc',
        '.prettierrc.json',
        '.prettierrc.json5',
        '.prettierrc.yaml',
        '.prettierrc.yml',
        '.prettierrc.toml',
    ):
        try:
            config = (directory / name).read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        found = PRINT_WIDTH.search(config)
        return int(found['width']) if found else PRETTIER_WIDTH
    try:
        package = json.loads((directory / 'package.json').read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    settings = package.get('prettier') if isinstance(package, dict) else None
    if not isinstance(settings, dict):
        return None
    width = settings.get('printWidth', PRETTIER_WIDTH)
    return width if isinstance(width, int) else PRETTIER_WIDTH


def gradeAgentVerbs(output: Output) -> Result:
    found = sum(1 for line in output.text.splitlines() if re.match(r'^\S+:\d+: NAR\d{3}', line))
    return Result('agentverbs.py', output.code == 0, 'clean' if output.code == 0 else f'{found} findings', output.text)
