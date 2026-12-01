"""Run the whole Narrative toolchain over a path and report one line per tool.

Use this instead of calling the tools by hand. A hand-rolled loop counts findings by grepping tool output, so a missing
or misresolved binary produces empty output and reads as a pass. This script resolves every tool to an absolute path and
exits 2 if any one of them is absent, so a green result means the tools ran.

This is the whole pipeline. Give it any path, and every Python file below the path is checked, so the caller doesn't
choose a workflow at run time. A Markdown, HTML, or plain text file named on the command line, such as a README or a
published page, gets the two prose checks only: the wording checks of checks.py and agentverbs.py. pyproject.toml is
required only when Python files are checked. A path of `-` is a page read from stdin, Markdown, or the suffix given with
--stdin-suffix. The page is saved in the cache directory as `stdin` with that suffix, and each finding is reported at
the path of the saved page.

When a file or a page was checked, verify.py writes seven review lists of the Python files and the pages to
review-lists.txt in the cache directory. The cache directory is .narrative_cache, or the directory given with
--cache-dir. The lists have every sentence, every subject that cannot act paired with the subject's verb, every sentence
with a pronoun, every sentence with a free modifier, each declaration with a docstring or a comment and each function
over 20 body lines (NAR116), each docstring summary line whose words are all in the name of the function, the parameters
or the first line of the body, each comment on a class field, each sentence at two or more places, and each function
body with the shape of another body. When a page was named, an eighth list has each section of each page with the
section's words and lines. The path of the file and the number of entries in each list are on the last line of the
output, so `tail -1` shows them. Each list stops after 1000 entries, and the last line of the list is the command for
the next 1000. --since removes the limit.

--cleanup prints the words of each named page, and the words of the page in the snapshot of the session. The hooks of
the nar plugin take the snapshot at the first load of a Narrative skill, and write the snapshot to snapshot.json in the
cache directory before the run. For the source files, --cleanup prints the code lines, the comment words and the
docstring words of each changed file and of the change against the snapshot, marks each total that grew, and writes the
numbers to cleanup.json in the cache directory. When the run has --since REF, a second line has the whole change since
merge-base(HEAD, REF), such as the change of a PR. --cleanup-base REF measures against the commit REF in place of the
snapshot, such as for a cleanup that started in an earlier session. When the session doesn't have a snapshot, --cleanup
measures against HEAD and names the cause. Pass --cleanup when the user asks for a cleanup of a page or of comments.
--triage FILE checks each line of the triage file of a cleanup, and a line with a fault is a finding of the check
`triage`.

--pr-body marks each named page as the body of a pull request, and checks.py doesn't run NAR015 on the page.

--since REF limits the findings and the list entries to lines that the diff against merge-base(HEAD, REF) adds or
changes. A finding on a `def` or `class` line counts for every line of the definition, and a finding in a comment,
docstring or page counts for every line of the passage. --since also limits the fixes of `ruff check` to fixes that edit
a changed line, and `ruff format` to changed lines.

The spaCy results of each passage are kept in the cache directory, so a run after a small change parses only the changed
passages.

First, checks.py --rewrap fills each paragraph of comments and docstrings again up to column 120. --since limits the
re-wrap to paragraphs with a changed line. --no-fix skips the re-wrap, and each paragraph that the re-wrap would change
is a NAR125 finding of checks.py.

Order matters. `ruff check --fix` and `ruff format` converge in that order and not the other.

Usage:
    $ python3 verify.py src/                 # every .py below src/
    $ python3 verify.py src/loader.py src/report.py
    $ python3 verify.py . --no-fix           # report only, change nothing
    $ python3 verify.py . --venv .lintenv    # a venv other than the shared one (SHARED_VENV)
    $ python3 verify.py README.md docs/report.html
    $ python3 verify.py README.md --no-fix --cleanup     # and the words of README.md against HEAD
    $ python3 verify.py .narrative_cache/pr-body.md --pr-body --no-fix
    $ python3 verify.py README.md --no-fix --cleanup     # and the words of README.md against the snapshot
    $ python3 verify.py . --since origin/main     # only lines changed since merge-base(HEAD, origin/main)
    $ printf '%s\n' "$DRAFT" | python3 verify.py - --cache-dir /tmp/narrative     # a page from stdin

Exit codes:
    0  every tool passed
    1  at least one tool had a finding
    2  the toolchain or the config is missing, so nothing was checked, or a review list could not be written
"""

from __future__ import annotations

import argparse
import difflib
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from codeprose import GIT_PATTERNS, changeSpans, codeShape, proseSize
from prose import PROSE_SUFFIXES
from wording import (
    SECTIONS_HEADING,
    ChangedLines,
    CleanupBase,
    GitError,
    Spans,
    changedLinesOf,
    checkTriage,
    compareProse,
    countEntries,
    describeComparison,
    describeMissing,
    describeSince,
    findFiles,
    inChange,
    listSections,
    pageSize,
    readChangedLines,
    readCleanupBase,
    sinceBase,
    writeComparison,
)


TOOLS = ('ruff', 'pylint', 'mypy', 'vermin')
# agentverbs.py imports these, so they must be importable by the venv's interpreter
PARSER_MODULES = ('spacy', 'en_core_web_md')
PYTHON_FLOOR = '3.11'
# %LOCALAPPDATA% on Windows. $XDG_DATA_HOME, or ~/.local/share, on Linux and macOS
DATA_HOME = Path(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share')
# the venv that the Setup step of SKILL.md creates, one per machine
SHARED_VENV = DATA_HOME / 'narrative' / 'lintenv'
# a Windows venv has its executables in Scripts, with an .exe suffix
VENV_BIN = 'Scripts' if sys.platform == 'win32' else 'bin'
VENV_PYTHON = 'python.exe' if sys.platform == 'win32' else 'python'
SKIPPED = frozenset({'.venv', 'venv', '.lintenv', '.git', 'build', 'dist', '__pycache__'})
# the default cache directory: the spaCy results of agentverbs.py, a page read from stdin, and the review lists of the
# last run, for Prose review. .ruff_cache and .mypy_cache are in the directory of the run
CACHE_DIR = Path('.narrative_cache')
LISTS_NAME = 'review-lists.txt'
# the measurements of the last --cleanup run. The file is beside the review lists, and the hooks of the nar plugin read
# the file
CLEANUP_NAME = 'cleanup.json'
# the command-line path of a page read from stdin
STDIN_PATH = Path('-')
# the most rounds of fixes on one file under --since. A fix that overlaps another fix is applied in the next round
FIX_ROUNDS = 10
EXIT_SUCCESS = 0
EXIT_FINDINGS = 1
EXIT_NO_TOOLCHAIN = 2


def main() -> int:
    """Resolve the toolchain, run every check, and print one line per tool.

    Returns:
        0 when everything passed, 1 on findings, 2 when a tool could not be found.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('paths', nargs='+', type=Path)
    parser.add_argument('--venv', type=Path, default=SHARED_VENV)
    parser.add_argument('--config', type=Path, default=Path('pyproject.toml'))
    parser.add_argument('--no-fix', action='store_true', help='report only, do not rewrite files')
    parser.add_argument(
        '--all-sentences',
        action='store_true',
        help='list every entry of the review lists, not the first 1000 of each',
    )
    parser.add_argument('--since', help='report only lines changed since merge-base(HEAD, SINCE)')
    parser.add_argument('--cache-dir', type=Path, default=CACHE_DIR, help=f'the cache directory (default: {CACHE_DIR})')
    parser.add_argument('--pr-body', action='store_true', help='skip NAR015 on the pages, as PR bodies')
    parser.add_argument('--stdin-suffix', default='.md', help='the suffix of a page read from stdin (default: .md)')
    parser.add_argument(
        '--cleanup',
        action='store_true',
        help=(
            'compare the words of each page, and the code lines and the prose of each source file, with the snapshot '
            'of the session'
        ),
    )
    parser.add_argument(
        '--cleanup-base',
        metavar='REF',
        help='with --cleanup, compare with the commit REF in place of the snapshot of the session',
    )
    parser.add_argument(
        '--triage',
        type=Path,
        action='append',
        default=[],
        help=(
            'check the lines of this triage file of a cleanup. A line has four fields with a tab between them: '
            'file:line, cut or keep, the reason, and the fact. The reason of a keep starts with a kind, and the reason '
            'of a cut names a place or an item of Never. Give --triage once for each file'
        ),
    )
    args = parser.parse_args()
    print(f'narrative skill: {readInstalledVersion()}')

    toolchain = resolveToolchain(args.venv)
    if toolchain.missing:
        lock = Path(__file__).resolve().parent / 'requirements-lock.txt'
        install = f'uv pip install --python {args.venv / VENV_BIN / VENV_PYTHON} -r {lock}'
        print(f'toolchain incomplete: {", ".join(toolchain.missing)} not found', file=sys.stderr)
        print(f'  looked in {args.venv / VENV_BIN} and on PATH', file=sys.stderr)
        print(f'  fix: uv venv --python {PYTHON_FLOOR} {args.venv} && {install}', file=sys.stderr)
        return EXIT_NO_TOOLCHAIN

    cache_dir = prepareCache(args.cache_dir)
    paths = [readStdinPage(cache_dir, args.stdin_suffix) if path == STDIN_PATH else path for path in args.paths]
    code = discoverPython(paths)
    pages = [target for target in paths if target.is_file() and target.suffix.lower() in PROSE_SUFFIXES]
    try:
        changed = readChangedLines(args.since, Path.cwd(), '*.py') if args.since else None
    except GitError as exc:
        print(f'verify.py: {exc}', file=sys.stderr)
        return EXIT_NO_TOOLCHAIN

    if changed is not None:
        code = [path for path in code if path.resolve() in changed]
    if not code and not pages:
        print('nothing to check: no .py files found, and no .md, .html or .txt file named', file=sys.stderr)
        if changed is not None:
            print(
                f'  under --since, a .py file is checked only when a line changed since {args.since}',
                file=sys.stderr,
            )
        return EXIT_NO_TOOLCHAIN

    checker = Path(__file__).resolve().parent / 'checks.py'
    since = ['--since', args.since] if args.since else []
    results: list[Result] = []
    if code:
        if (config_problem := checkConfig(args.config)) is not None:
            return config_problem
        code_targets = [str(p) for p in code]
        if not args.no_fix:
            results.append(gradeRewrap(run([sys.executable, str(checker), '--rewrap', *code_targets, *since])))
        try:
            results.extend(runCodeTools(toolchain, args.config, code_targets, fix=not args.no_fix, since=args.since))
        except GitError as exc:
            print(f'verify.py: {exc}', file=sys.stderr)
            return EXIT_NO_TOOLCHAIN

    prose_targets = [str(p) for p in [*code, *pages]]
    pr_body = ['--pr-body'] if args.pr_body else []
    results.append(gradeChecks(run([sys.executable, str(checker), *prose_targets, *since, *pr_body])))
    if code:
        vermin_cmd = [toolchain.paths['vermin'], '--no-tips', f'-t={PYTHON_FLOOR}-', '--violations']
        results.append(gradeVermin(run([*vermin_cmd, *[str(p) for p in code]])))
    agent_verbs = Path(__file__).resolve().parent / 'agentverbs.py'
    cache = ['--cache', str(cache_dir / 'prose-cache.json')]
    results.append(gradeAgentVerbs(run([toolchain.python, str(agent_verbs), *prose_targets, *since, *cache])))
    if args.triage:
        results.append(gradeTriage(checkTriage(args.triage)))

    width = max(len(r.tool) for r in results)
    for result in results:
        print(f'{result.tool:<{width}}  {result.summary}')

    failed = [r for r in results if not r.passed]
    if failed:
        # print the output of each failed tool, so a developer doesn't re-run the tool by hand to learn why the tool
        # failed
        for result in failed:
            print(f'\n--- {result.tool} ---')
            print(result.detail.rstrip() or '(no output)')

        print(f'\n{len(failed)} of {len(results)} checks failed')
    else:
        print(f'\nall {len(results)} checks passed')
        print('These lint checks cover only some of the rules. Check the other rules by hand.')

    if args.cleanup:
        print()
        base = readCleanupBase(cache_dir, args.cleanup_base)
        if pages and not code:
            print(*describeMissing(base), sep='\n')
        for page in pages:
            print(pageSize(page, base))
        if code:
            print(*compareSources(code, paths, base, args.since, cache_dir / CLEANUP_NAME), sep='\n')

    lists_path = cache_dir / LISTS_NAME
    review_arguments = [*prose_targets, *since]
    sections = (
        [entry for page in pages for entry in listSections(page, changedLinesOf(changed, page))] if pages else None
    )
    counts = writeReviewLists(
        toolchain.python,
        review_arguments,
        cache,
        lists_path,
        sections=sections,
        all_sentences=args.all_sentences,
    )
    if counts is None:
        print("verify.py: a review list command failed, so verify.py didn't write the review lists", file=sys.stderr)
        return EXIT_NO_TOOLCHAIN
    if failed:
        # the lists are the same with or without findings. After the fix of a finding, the sentences and the lists
        # differ
        print(f'Review lists of this failing run: {counts} in {lists_path}. Take Prose review from the next run.')
        return EXIT_FINDINGS

    print(f'Prose review: read the {counts} in {lists_path}')
    return EXIT_SUCCESS


def compareSources(
    code: list[Path],
    roots: list[Path],
    base: CleanupBase,
    since: str | None,
    comparison_path: Path,
) -> list[str]:
    """For --cleanup, compare the code lines, the comment words and the docstring words of the Python files with the
    base, and write the measurements to `comparison_path` for the hooks. When `since` is a ref, add the line of the
    whole change since merge-base(HEAD, since).

    Returns:
        The lines to print, or one line with the reason when the files don't have a base to compare.
    """
    try:
        comparison = compareProse(code, roots, base, proseSize, codeShape, *GIT_PATTERNS)
        whole = (
            None
            if since is None
            else compareProse(code, roots, sinceBase(since, code[0]), proseSize, codeShape, *GIT_PATTERNS)
        )
    except GitError as exc:
        return [f"cleanup: the Python files don't have a base to compare: {exc}"]
    writeComparison(comparison, comparison_path)
    return describeComparison(comparison) + ([] if whole is None else [describeSince(whole)])


def writeReviewLists(
    python: str,
    arguments: list[str],
    cache: list[str],
    lists_path: Path,
    *,
    sections: list[str] | None,
    all_sentences: bool,
) -> str | None:
    """Write the lists for Prose review in SKILL.md to `lists_path`: sentences, agent verbs, pronouns, free modifiers,
    declarations, summaries, refactor candidates, and the sections of the pages.

    Args:
        python: The interpreter with the parser modules installed, for agentverbs.py.
        arguments: Every Python file and every page checked in this run, then the --since option.
        cache: The --cache option of agentverbs.py.
        lists_path: The file for the lists, in the cache directory.
        sections: The section list of the named pages, or None without a page.
        all_sentences: List every entry, not only the first 1000 of each list.

    Returns:
        The number of entries in each list, such as `12 sentences, 3 pairs, … 1 summaries and 2 refactor candidates`.
        None when the command of a list exits nonzero.
    """
    checker = Path(__file__).resolve().parent / 'checks.py'
    agent_verbs = Path(__file__).resolve().parent / 'agentverbs.py'
    every = ['--all-sentences'] if all_sentences else []
    review_lists = [
        (
            'sentences',
            '--- every sentence of every comment, docstring and page: read each against SKILL.md, Comments ---',
            run([sys.executable, str(checker), '--prose', *every, *arguments]),
        ),
        (
            'pairs',
            '--- every subject that cannot act, with its verb: can that subject perform that verb? ---',
            run([python, str(agent_verbs), '--review', *every, *arguments, *cache]),
        ),
        (
            'pronoun sentences',
            '--- every sentence with a pronoun, after the one before it: which noun does each pronoun stand for? ---',
            run([python, str(agent_verbs), '--pronouns', *every, *arguments, *cache]),
        ),
        (
            'free modifier sentences',
            '--- every sentence with a free modifier, a phrase without a verb after a comma: write the phrase as a'
            ' clause or a separate sentence, or cut the phrase ---',
            run([python, str(agent_verbs), '--free-modifiers', *every, *arguments, *cache]),
        ),
        (
            'declarations',
            '--- each docstring and member comment, and each function over 20 body lines (NAR116). A function without a'
            ' docstring: can a reader learn from the name and the comments of the body what the function does? A'
            ' docstring or a comment: where does a reader of the code get the fact? Name the place, or the kind of'
            ' Comment kinds that the fact passes.'
            ' Under an entry are up to 5 lines of the code: the body, or the lines that use the name. The fact can be'
            ' further away, so open the file when the lines do not settle the question ---',
            run([sys.executable, str(checker), '--declarations', *arguments]),
        ),
        (
            'summaries',
            '--- each docstring summary line whose words are all in the name of the function, the parameters or the'
            ' first line of the body: what does a reader learn from the summary, and not from the code? ---',
            run([sys.executable, str(checker), '--summaries', *arguments]),
        ),
        (
            'refactor candidates',
            '--- each comment on a class field, each sentence of a comment or docstring at two or more places, and'
            ' each function body with the shape of another body: which code change makes the comment unnecessary, or'
            ' the code simpler? A field comment can often be a name or a type, such as a separate type for each case of'
            ' None. Under a field comment are up to 5 lines that read, set or pass the field: where does a reader of'
            ' the code get the fact of the comment? A sentence at two or more places, or two bodies of one shape, can'
            ' often be a shared function or a constant ---',
            run([sys.executable, str(checker), '--refactor-candidates', *arguments]),
        ),
    ]
    if sections is not None:
        review_lists.append(('sections', SECTIONS_HEADING, Output(0, '\n'.join(sections))))
    if any(listed.code != 0 for _unit, _heading, listed in review_lists):
        return None

    written: list[str] = []
    counts: list[str] = []
    for unit, heading, listed in review_lists:
        written.extend([heading, listed.text.rstrip() or '(none)', ''])
        counts.append(f'{countEntries(listed.text.splitlines())} {unit}')
    lists_path.write_text('\n'.join(written), encoding='utf-8')
    return f'{", ".join(counts[:-1])} and {counts[-1]}'


def checkConfig(config: Path) -> int | None:
    """Check that the config is a pyproject.toml with every Narrative section, and print the fix if not.

    Presence is not enough. Every real project already has a pyproject.toml, so present-but-wrong is the usual state. A
    tool with no Narrative section runs with the tool's defaults, and then double quotes and snake_case functions pass.

    Returns:
        None when the config is usable, otherwise the exit code for a missing toolchain.
    """
    snippet = Path(__file__).resolve().parent / 'pyproject-snippet.toml'
    # ruff reads any other file name as a ruff.toml, with the keys at the top level instead of under [tool.ruff]
    if config.name != 'pyproject.toml':
        print(f'config at {config} is not named pyproject.toml', file=sys.stderr)
        print(f'  fix: copy or merge {snippet} into a file named pyproject.toml', file=sys.stderr)
        return EXIT_NO_TOOLCHAIN

    absent = missingConfigSections(config)
    if absent:
        print(f'config at {config} is not a Narrative config', file=sys.stderr)
        print(f'  missing: {", ".join(absent)}', file=sys.stderr)
        print('  the tools would fall back to their defaults and report a clean run', file=sys.stderr)
        print(f'  fix: merge {snippet} into {config}', file=sys.stderr)
        return EXIT_NO_TOOLCHAIN
    return None


def runCodeTools(
    toolchain: Toolchain,
    config: Path,
    targets: list[str],
    *,
    fix: bool,
    since: str | None,
) -> list[Result]:
    """Fix and format the Python files unless told not to, then run ruff, pylint, and mypy.

    Order matters. `ruff check --fix` and `ruff format` converge in that order and not the other. `since` limits the
    fixes to fixes that edit a changed line, and limits formatting, the format check, and the findings of ruff check,
    pylint, and mypy to changed lines.

    Returns:
        One result per tool, in the order they ran.

    Raises:
        GitError: git fails when the changed lines are read again after a fix.
    """
    ruff_config = ['--config', str(config)]
    changed = readChangedLines(since, Path.cwd(), '*.py') if since else None
    if fix and since is None:
        run([toolchain.paths['ruff'], 'check', *ruff_config, '--fix', '-q', *targets])
        run([toolchain.paths['ruff'], 'format', *ruff_config, '-q', *targets])
    elif fix and since is not None and changed is not None:
        fixChangedLines(toolchain.paths['ruff'], ruff_config, targets, changed=changed)
        # a fix or ruff format can add or remove lines, so the changed lines are read again after each
        changed = readChangedLines(since, Path.cwd(), '*.py')
        formatRanges(toolchain.paths['ruff'], ruff_config, targets, changed, check=False)
        changed = readChangedLines(since, Path.cwd(), '*.py')

    check_cmd = [toolchain.paths['ruff'], 'check', *ruff_config, '--output-format=concise']
    mypy_cmd = [toolchain.paths['mypy'], '--config-file', str(config), '--strict', '--no-error-summary']
    if changed is None:
        format_output = run([toolchain.paths['ruff'], 'format', *ruff_config, '--check', *targets])
    else:
        format_output = formatRanges(toolchain.paths['ruff'], ruff_config, targets, changed, check=True)
    results = [
        gradeRuffCheck(run([*check_cmd, *targets])),
        gradeFormat(format_output),
        gradePylint(run([toolchain.paths['pylint'], f'--rcfile={config}', *targets])),
        gradeMypy(run([*mypy_cmd, *targets])),
    ]
    if changed is None:
        return results
    return [result if result.tool == 'ruff format' else keepChangedLines(result, changed) for result in results]


def fixChangedLines(ruff: str, ruff_config: list[str], targets: list[str], *, changed: ChangedLines) -> None:
    """Apply each safe fix of `ruff check` that edits a changed line, and no other fix.

    `ruff check --fix` doesn't take a line range. So each file is checked through stdin, and each fix of the JSON output
    is applied whole or not at all, the same as with `ruff check --fix`. A fix can leave a new finding with a fix, so
    the check runs again, up to FIX_ROUNDS times.
    """
    for target in targets:
        path = Path(target)
        source = path.read_text(encoding='utf-8')
        text = source
        lines = set(changed.get(path.resolve(), set()))
        for _ in range(FIX_ROUNDS):
            command = [ruff, 'check', *ruff_config, '--output-format=json', '--stdin-filename', target, '-']
            checked = subprocess.run(command, input=text, capture_output=True, text=True, check=False)
            if checked.returncode not in {0, 1}:
                break

            edits = changedLineEdits([RuffFix.parse(entry) for entry in json.loads(checked.stdout)], lines)
            if not edits:
                break

            fixed = applyEdits(text, edits)
            lines = movedLines(text, fixed, lines)
            text = fixed
        if text != source:
            path.write_text(text, encoding='utf-8')


def changedLineEdits(fixes: list[RuffFix | None], lines: set[int]) -> list[RuffEdit]:
    """Choose the edits of each safe fix with an edit on a changed line, leaving out a fix that overlaps a chosen one.

    Returns:
        The edits of the chosen fixes. The fixes left out are offered again on the next round.
    """
    chosen: list[RuffEdit] = []
    for fix in fixes:
        if fix is None or fix.applicability != 'safe' or not any(edit.rows() & lines for edit in fix.edits):
            continue
        if any(edit.overlaps(other) for edit in fix.edits for other in chosen):
            continue
        chosen.extend(fix.edits)
    return chosen


def applyEdits(text: str, edits: list[RuffEdit]) -> str:
    """Replace the text of each edit, from the last edit to the first, so an earlier position stays valid."""
    starts = [0, *itertools.accumulate(len(line) for line in text.splitlines(keepends=True))]
    for edit in sorted(edits, key=lambda edit: edit.start, reverse=True):
        first = starts[edit.start[0] - 1] + edit.start[1] - 1
        last = starts[edit.end[0] - 1] + edit.end[1] - 1
        text = text[:first] + edit.content + text[last:]
    return text


def movedLines(old_text: str, new_text: str, lines: set[int]) -> set[int]:
    """Map changed lines from the text before a round of fixes to the text after the round.

    A line that a fix wrote is a changed line too, because a fix is applied only on a changed line.
    """
    moved: set[int] = set()
    matcher = difflib.SequenceMatcher(a=old_text.splitlines(), b=new_text.splitlines(), autojunk=False)
    for tag, old_first, old_end, new_first, new_end in matcher.get_opcodes():
        if tag == 'equal':
            moved.update(
                new_first + 1 + offset for offset, old in enumerate(range(old_first + 1, old_end + 1)) if old in lines
            )
        else:
            moved.update(range(new_first + 1, new_end + 1))
    return moved


def formatRanges(
    ruff: str,
    ruff_config: list[str],
    targets: list[str],
    changed: ChangedLines,
    *,
    check: bool,
) -> Output:
    """Run `ruff format --range` once per run of changed lines in each file, to format or to check.

    Returns:
        The output of every run, with the highest exit code.
    """
    outputs: list[Output] = []
    for target in targets:
        lines = sorted(changed.get(Path(target).resolve(), set()))
        # a new range starts at each line that does not follow the line before
        starts = [line for index, line in enumerate(lines) if index == 0 or lines[index - 1] != line - 1]
        ends = [line for index, line in enumerate(lines) if index == len(lines) - 1 or lines[index + 1] != line + 1]
        for first, last in zip(starts, ends, strict=True):
            mode = ['--check'] if check else ['-q']
            outputs.append(run([ruff, 'format', *ruff_config, *mode, f'--range={first}-{last}', target]))
    return Output(max((output.code for output in outputs), default=0), ''.join(output.text for output in outputs))


def keepChangedLines(result: Result, changed: ChangedLines) -> Result:
    """Keep each line of a tool's output with a finding on a changed line.

    The lines of a finding come from codeprose.changeSpans(). An output with no line of the form `path.py:line:`, such
    as the error of a tool that did not start, is kept whole.

    Returns:
        The result with the kept lines, failed when a line is kept.
    """
    # matches:
    # `src/plan.py:12:5: E501 Line too long (121 > 120)`
    # `src/plan.py:30: error: Missing return statement  [return]`
    LOCATED = re.compile(r'^(?P<path>.+?\.py):(?P<line>\d+):')
    located = [(text, match) for text in result.detail.splitlines() if (match := LOCATED.match(text))]
    if not located:
        return result

    spans: dict[Path, Spans] = {}
    kept: list[str] = []
    for text, match in located:
        path = Path(match['path']).resolve()
        spans_of_file = spans.setdefault(path, changeSpans(path))
        if inChange(changed.get(path, set()), spans_of_file, int(match['line'])):
            kept.append(text)
    summary = f'{len(kept)} findings on changed lines' if kept else 'clean on changed lines'
    return Result(result.tool, not kept, summary, '\n'.join(kept))


def prepareCache(cache_dir: Path) -> Path:
    """Create the cache directory with a .gitignore of `*`, so git leaves the cache out. ruff and mypy do the same.

    Returns:
        The cache directory.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    ignore_path = cache_dir / '.gitignore'
    if not ignore_path.exists():
        ignore_path.write_text('*\n', encoding='utf-8')
    return cache_dir


def readStdinPage(cache_dir: Path, suffix: str) -> Path:
    """Save the page on stdin in the cache directory, so the checks can read the page as a file.

    Returns:
        The path of the saved page.
    """
    page_path = cache_dir / f'stdin{suffix}'
    page_path.write_text(sys.stdin.read(), encoding='utf-8')
    return page_path


def discoverPython(paths: list[Path]) -> list[Path]:
    """Find every Python file at or below the given paths.

    A directory expands to everything below the directory, so one command covers a whole project. The worktrees of other
    branches below the directory are left out.
    """
    code: list[Path] = []
    for target in paths:
        found = findFiles(target, '*.py') if target.is_dir() else [target]
        code.extend(f for f in found if f.suffix == '.py' and not SKIPPED & set(f.parts))

    return code


def missingConfigSections(pyproject_path: Path) -> list[str]:
    """List the Narrative config sections missing from this file.

    Returns:
        Human-readable descriptions of what is absent. Empty when the config is usable.
    """
    if not pyproject_path.is_file():
        return [f'{pyproject_path} does not exist']

    try:
        text = pyproject_path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        return [f'unreadable: {exc}']

    # TODO: parse with tomllib. A pattern can match inside a comment or under another table.
    required = (
        (r'\[tool\.ruff\]', '[tool.ruff]'),
        (r'\[tool\.ruff\.lint\]', '[tool.ruff.lint]'),
        (r'function-naming-style', '[tool.pylint.basic] function-naming-style'),
        (r'strict\s*=\s*true', '[tool.mypy] strict = true'),
    )

    return [label for pattern, label in required if not re.search(pattern, text)]


def readInstalledVersion() -> str:
    """Name the installed version: the plugin and the plugin commit, the stamp of install.sh, or the directory.

    Each version in the plugin cache is at `<cache>/<marketplace>/<plugin>/<commit>/skills/<skill>/`.
    """
    skill_dir = Path(__file__).resolve().parent
    in_cache = len(skill_dir.parents) > 4 and skill_dir.parents[4].name == 'cache' and skill_dir.parent.name == 'skills'
    if in_cache:
        plugin_root = skill_dir.parents[1]
        return f'plugin {plugin_root.parent.name}@{plugin_root.parents[1].name} at {plugin_root.name}'
    try:
        return (skill_dir / 'INSTALLED').read_text(encoding='utf-8').strip()
    except FileNotFoundError:
        return f'running from {skill_dir}'


def resolveToolchain(venv: Path) -> Toolchain:
    """Find every tool as an absolute path.

    A relative path breaks the moment anything changes directory, and then a missing binary looks like a clean run. The
    venv comes first, then PATH, and anything absent is reported.

    Args:
        venv: Directory of a virtual environment, searched before PATH.

    Returns:
        The resolved absolute paths, the interpreter that runs agentverbs.py, and the names of any tool or module that
        could not be found.
    """
    resolved: dict[str, str] = {}
    missing: list[str] = []

    for tool in TOOLS:
        # which() adds the .exe suffix on Windows
        in_venv = shutil.which(tool, path=str(venv / VENV_BIN))
        if in_venv:
            resolved[tool] = str(Path(in_venv).resolve())
            continue

        on_path = shutil.which(tool)
        if on_path:
            resolved[tool] = on_path
            continue

        missing.append(tool)

    # not resolved. The symlink's target runs without the venv's packages
    venv_python = (venv / VENV_BIN / VENV_PYTHON).absolute()
    python = str(venv_python) if venv_python.is_file() else sys.executable
    probe = 'import importlib.util, sys; sys.exit(any(importlib.util.find_spec(m) is None for m in sys.argv[1:]))'
    if run([python, '-c', probe, *PARSER_MODULES]).code != 0:
        missing.append(' and '.join(PARSER_MODULES))

    return Toolchain(resolved, python, tuple(missing))


def run(command: list[str]) -> Output:
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    return Output(completed.returncode, completed.stdout + completed.stderr)


def countFindingLines(output: Output) -> int:
    suffixes = ('.py', *PROSE_SUFFIXES)
    return sum(1 for line in output.text.splitlines() if any(f'{suffix}:' in line for suffix in suffixes))


def gradeRewrap(output: Output) -> Result:
    if output.code != 0:
        return Result('rewrap', False, 'not run', output.text)
    return Result('rewrap', True, f'{len(output.text.splitlines())} files re-wrapped', output.text)


def gradeRuffCheck(output: Output) -> Result:
    found = countFindingLines(output)
    return Result('ruff check', output.code == 0, 'clean' if output.code == 0 else f'{found} findings', output.text)


def gradeFormat(output: Output) -> Result:
    return Result('ruff format', output.code == 0, 'clean' if output.code == 0 else 'would reformat', output.text)


def gradePylint(output: Output) -> Result:
    found = countFindingLines(output)
    return Result('pylint', output.code == 0, 'clean' if output.code == 0 else f'{found} findings', output.text)


def gradeMypy(output: Output) -> Result:
    found = countFindingLines(output)
    return Result('mypy --strict', output.code == 0, 'clean' if output.code == 0 else f'{found} errors', output.text)


def gradeChecks(output: Output) -> Result:
    found = countFindingLines(output)
    return Result('checks.py', output.code == 0, 'clean' if output.code == 0 else f'{found} findings', output.text)


def gradeAgentVerbs(output: Output) -> Result:
    found = countFindingLines(output)
    return Result('agentverbs.py', output.code == 0, 'clean' if output.code == 0 else f'{found} findings', output.text)


def gradeTriage(problems: list[str]) -> Result:
    summary = f'{len(problems)} findings' if problems else 'clean'
    return Result('triage', not problems, summary, '\n'.join(problems))


def gradeVermin(output: Output) -> Result:
    # Vermin fails a file with no minimum version unless given `--violations`. A file with no version-specific syntax
    # shows as `~2, ~3` and counts as target-not-met.
    if output.code == 0:
        return Result('vermin', True, f'{PYTHON_FLOOR} or lower', output.text)

    lines = output.text.strip().splitlines()
    return Result('vermin', False, lines[-1] if lines else 'failed', output.text)


### vocabulary #########################################################################################


@dataclass(frozen=True)
class RuffEdit:
    """A `RuffEdit` is one edit of a ruff fix. A position is a row and a column, counted from 1, and the end is not part
    of the edit.
    """

    start: tuple[int, int]
    end: tuple[int, int]
    content: str

    def rows(self) -> set[int]:
        """Return the rows the edit covers. An end at column 1 ends at the row before, unless the edit inserts there."""
        last = self.end[0] - 1 if self.end[1] == 1 and self.end[0] > self.start[0] else self.end[0]
        return set(range(self.start[0], last + 1))

    def overlaps(self, other: RuffEdit) -> bool:
        # two edits that touch at one position overlap too, so their order never matters
        return self.start <= other.end and other.start <= self.end


@dataclass(frozen=True)
class RuffFix:
    applicability: str
    edits: list[RuffEdit]

    @classmethod
    def parse(cls, diagnostic: dict[str, Any]) -> RuffFix | None:
        """Read the fix of one diagnostic of `ruff check --output-format=json`, or None for no fix."""
        fix = diagnostic.get('fix')
        if not fix:
            return None
        edits = [
            RuffEdit(
                (edit['location']['row'], edit['location']['column']),
                (edit['end_location']['row'], edit['end_location']['column']),
                edit['content'],
            )
            for edit in fix['edits']
        ]
        return cls(fix['applicability'], edits)


@dataclass(frozen=True)
class Output:
    code: int
    text: str


@dataclass(frozen=True)
class Result:
    tool: str
    passed: bool
    summary: str
    detail: str


@dataclass(frozen=True, slots=True)
class Toolchain:
    paths: Mapping[str, str]
    python: str
    missing: tuple[str, ...]


if __name__ == '__main__':
    sys.exit(main())
