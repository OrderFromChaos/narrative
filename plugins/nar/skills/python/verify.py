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

When a file or a page was checked, verifycore.py writes seven review lists of the Python files and the pages to
review-lists.txt in the cache directory. The cache directory is .narrative_cache, or the directory given with
--cache-dir. The lists have every sentence, every subject that cannot act paired with the subject's verb, every sentence
with a pronoun, every sentence with a free modifier, each declaration with a docstring or a comment and each function
over 20 body lines (NAR116), each docstring summary line whose words are all in the name of the function, the parameters
or the first line of the body, and the refactor candidates: each comment on a class field, each sentence at two or more
places, and each function body with the shape of another body. When a page was named, an eighth list has each section of
each page with the section's words and lines. The path of the file and the number of entries in each list are on the
last line of the output, so `tail -1` shows them. Each list stops after 1000 entries, and the last line of the list is
the command for the next 1000. --since removes the limit.

--cleanup prints the words of each named page, and the words of the page in the snapshot of the cleanup. The hooks of
the nar plugin take a snapshot at the first load of a Narrative skill and at each prompt, and write the snapshot at the
start of the turn of the first --cleanup run of the cleanup to snapshot.json in the cache directory before each run. For
the source files, --cleanup prints the code lines, the comment words and the docstring words of each changed file and of
the change against the snapshot, marks each total that grew, and writes the numbers to cleanup.json in the cache
directory. When the run has --since REF, a second line has the whole change since merge-base(HEAD, REF), such as the
change of a PR. --cleanup-base REF measures against the commit REF in place of the snapshot, such as for a cleanup that
started in an earlier session. When the session doesn't have a snapshot, --cleanup measures against HEAD and names the
cause. Pass --cleanup when the user asks for a cleanup of a page or of comments. --triage FILE checks each line of the
triage file of a cleanup, and a line with a fault is a finding of the check `triage`.

When the run has --words, the run prints the names of the package with each word of the names of --files, --since or
--name, and doesn't run another check. The run exits with the exit code of referents.py, and the docstring of
referents.py has the options and the ledger.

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
import re
import shutil
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import codeprose
import verifycore
from prose import PROSE_SUFFIXES
from verifycore import Output, Result, ReviewList, VerifyRun
from wording import ChangedLines, GitError, Spans, findFiles, inChange, readChangedLines


TOOLS = ('ruff', 'pylint', 'mypy', 'vermin')
SKIPPED = frozenset({'.venv', 'venv', '.lintenv', '.git', 'build', 'dist', '__pycache__'})
# the most rounds of fixes on one file under --since. A fix that overlaps another fix is applied in the next round
FIX_ROUNDS = 10
DECLARATIONS_HEADING = (
    '--- each docstring and member comment, and each function over 20 body lines (NAR116). A function without a'
    ' docstring: can a reader learn from the name and the comments of the body what the function does? A'
    ' docstring or a comment: where does a reader of the code get the fact? Name the place, or the kind of'
    ' Comment kinds that the fact passes.'
    ' Under an entry are up to 5 lines of the code: the body, or the lines that use the name. The fact can be'
    ' further away, so open the file when the lines do not settle the question ---'
)
SUMMARIES_HEADING = (
    '--- each docstring summary line whose words are all in the name of the function, the parameters or the'
    ' first line of the body: what does a reader learn from the summary, and not from the code? ---'
)


def main() -> int:
    """Resolve the toolchain, run every check, and print one line per tool.

    Returns:
        0 when everything passed, 1 on findings, 2 when a tool could not be found.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('paths', nargs='*', type=Path)
    parser.add_argument('--config', type=Path, default=Path('pyproject.toml'))
    parser.add_argument('--no-fix', action='store_true', help='report only, do not rewrite files')
    parser.add_argument('--pr-body', action='store_true', help='skip NAR015 on the pages, as PR bodies')
    verifycore.addArguments(parser)
    args = verifycore.parseArguments(parser, paths_required=True)
    print(f'narrative skill: {verifycore.readInstalledVersion()}')

    toolchain = resolveToolchain(args.venv)
    if toolchain.missing:
        lock = Path(__file__).resolve().parent / 'requirements-lock.txt'
        venv_python = args.venv / verifycore.VENV_PYTHON
        install = f'uv pip install --python {venv_python} -r {lock}'
        print(f'toolchain incomplete: {", ".join(toolchain.missing)} not found', file=sys.stderr)
        print(f'  looked in {args.venv / verifycore.VENV_BIN} and on PATH', file=sys.stderr)
        print(f'  fix: uv venv --python {verifycore.PYTHON_FLOOR} {args.venv} && {install}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN
    if args.words:
        return verifycore.runWords(args, args.paths)

    try:
        page_command = ['verify.py', '--no-fix']
        run = verifycore.prepareRun(args, Path(toolchain.python), discoverPython, page_command=page_command)
    except verifycore.RunSetupError as exc:
        print(f'verify.py: {exc}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    if run.sources and (config_problem := checkConfig(args.config)) is not None:
        return config_problem
    try:
        results = checkRun(run, toolchain, args.config, fix=not args.no_fix, pr_body=args.pr_body)
    except GitError as exc:
        print(f'verify.py: {exc}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN

    extra_lists = listPythonReviews(run)
    if extra_lists is None:
        print("verify.py: checks.py failed, so verify.py didn't write the review lists", file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN
    return verifycore.finishRun(run, results, extra_lists=extra_lists)


def checkRun(
    run: VerifyRun,
    toolchain: Toolchain,
    config: Path,
    *,
    fix: bool,
    pr_body: bool,
) -> list[Result]:
    """Run the tools in the order of the module docstring over the Python files, and the prose checks over the pages.

    Returns:
        One result for each tool, in the order the tools ran.

    Raises:
        GitError: git fails when the changed lines are read again after a fix.
    """
    checker = Path(__file__).resolve().parent / 'checks.py'
    code_targets = [str(path) for path in run.sources]
    since = ['--since', run.since] if run.since else []
    results: list[Result] = []
    if run.sources:
        if fix:
            rewrap = [sys.executable, str(checker), '--rewrap', *code_targets, *since]
            results.append(gradeRewrap(verifycore.runTool(rewrap)))
        results.extend(runCodeTools(toolchain, config, code_targets, fix=fix, since=run.since))

    prose_targets = [str(path) for path in [*run.sources, *run.pages]]
    pr_body_option = ['--pr-body'] if pr_body else []
    checks = [sys.executable, str(checker), *prose_targets, *since, *pr_body_option]
    results.append(gradeChecks(verifycore.runTool(checks)))
    if run.sources:
        vermin_cmd = [toolchain.paths['vermin'], '--no-tips', f'-t={verifycore.PYTHON_FLOOR}-', '--violations']
        results.append(gradeVermin(verifycore.runTool([*vermin_cmd, *code_targets])))
    agent_verbs = Path(__file__).resolve().parent / 'agentverbs.py'
    cache = ['--cache', str(run.cache_dir / 'prose-cache.json')]
    agent_verbs_command = [toolchain.python, str(agent_verbs), *prose_targets, *since, *cache]
    results.append(gradeAgentVerbs(verifycore.runTool(agent_verbs_command)))
    return results


def listPythonReviews(run: VerifyRun) -> list[ReviewList] | None:
    """List the two review lists of Python with checks.py: the NAR116 declarations, and the summary lines.

    Returns:
        The two lists, or None when checks.py exits nonzero.
    """
    checker = Path(__file__).resolve().parent / 'checks.py'
    arguments = [*(str(path) for path in [*run.sources, *run.pages]), *(['--since', run.since] if run.since else [])]
    declarations = verifycore.runTool([sys.executable, str(checker), '--declarations', *arguments])
    summaries = verifycore.runTool([sys.executable, str(checker), '--summaries', *arguments])
    if declarations.code != 0 or summaries.code != 0:
        return None
    return [
        ReviewList('declarations', DECLARATIONS_HEADING, tuple(declarations.text.splitlines())),
        ReviewList('summaries', SUMMARIES_HEADING, tuple(summaries.text.splitlines())),
    ]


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
        return verifycore.EXIT_NO_TOOLCHAIN

    absent = missingConfigSections(config)
    if absent:
        print(f'config at {config} is not a Narrative config', file=sys.stderr)
        print(f'  missing: {", ".join(absent)}', file=sys.stderr)
        print('  the tools would fall back to their defaults and report a clean run', file=sys.stderr)
        print(f'  fix: merge {snippet} into {config}', file=sys.stderr)
        return verifycore.EXIT_NO_TOOLCHAIN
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
        verifycore.runTool([toolchain.paths['ruff'], 'check', *ruff_config, '--fix', '-q', *targets])
        verifycore.runTool([toolchain.paths['ruff'], 'format', *ruff_config, '-q', *targets])
    elif fix and since is not None and changed is not None:
        fixChangedLines(toolchain.paths['ruff'], ruff_config, targets, changed=changed)
        # a fix or ruff format can add or remove lines, so the changed lines are read again after each
        changed = readChangedLines(since, Path.cwd(), '*.py')
        formatRanges(toolchain.paths['ruff'], ruff_config, targets, changed, check=False)
        changed = readChangedLines(since, Path.cwd(), '*.py')

    check_cmd = [toolchain.paths['ruff'], 'check', *ruff_config, '--output-format=concise']
    mypy_cmd = [toolchain.paths['mypy'], '--config-file', str(config), '--strict', '--no-error-summary']
    if changed is None:
        format_output = verifycore.runTool([toolchain.paths['ruff'], 'format', *ruff_config, '--check', *targets])
    else:
        format_output = formatRanges(toolchain.paths['ruff'], ruff_config, targets, changed, check=True)
    results = [
        gradeRuffCheck(verifycore.runTool([*check_cmd, *targets])),
        gradeFormat(format_output),
        gradePylint(verifycore.runTool([toolchain.paths['pylint'], f'--rcfile={config}', *targets])),
        gradeMypy(verifycore.runTool([*mypy_cmd, *targets])),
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
            outputs.append(verifycore.runTool([ruff, 'format', *ruff_config, *mode, f'--range={first}-{last}', target]))
    return Output(max((output.code for output in outputs), default=0), ''.join(output.text for output in outputs))


def keepChangedLines(result: Result, changed: ChangedLines) -> Result:
    """Keep each line of a tool's output with a finding on a changed line.

    The lines of a finding come from codeprose.mapChangeSpans(). An output with no line of the form `path.py:line:`,
    such as the error of a tool that did not start, is kept whole.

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
        spans_of_file = spans.setdefault(path, codeprose.mapChangeSpans(path))
        if inChange(changed.get(path, set()), spans_of_file, int(match['line'])):
            kept.append(text)
    summary = f'{len(kept)} findings on changed lines' if kept else 'clean on changed lines'
    return Result(result.tool, not kept, summary, '\n'.join(kept))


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
        in_venv = shutil.which(tool, path=str(venv / verifycore.VENV_BIN))
        if in_venv:
            resolved[tool] = str(Path(in_venv).resolve())
            continue

        on_path = shutil.which(tool)
        if on_path:
            resolved[tool] = on_path
            continue

        missing.append(tool)

    # not resolved. The symlink's target runs without the venv's packages
    venv_python = (venv / verifycore.VENV_PYTHON).absolute()
    python = str(venv_python) if venv_python.is_file() else sys.executable
    if verifycore.findMissingModules(Path(python), verifycore.PARSER_MODULES):
        missing.append(' and '.join(verifycore.PARSER_MODULES))

    return Toolchain(resolved, python, tuple(missing))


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


def gradeVermin(output: Output) -> Result:
    # Vermin fails a file with no minimum version unless given `--violations`. A file with no version-specific syntax
    # shows as `~2, ~3` and counts as target-not-met.
    if output.code == 0:
        return Result('vermin', True, f'{verifycore.PYTHON_FLOOR} or lower', output.text)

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


@dataclass(frozen=True, slots=True)
class Toolchain:
    paths: Mapping[str, str]
    python: str
    missing: tuple[str, ...]


if __name__ == '__main__':
    sys.exit(verifycore.runRecordingOutput(main))
