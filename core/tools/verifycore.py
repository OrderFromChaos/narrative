"""Run the steps of verify.py that are the same in every language: the files of the run, --since, --cleanup, --words,
and the review lists.

runLanguage() checks the files of one language. check.py of the language has the functions for the files and the tools,
such as ruff or Gradle. This module reads the source files only through codeprose.py, codeshape.py and codenames.py of
the language. `LanguageCheck`, `CommentReader`, `ShapeReader` and `NameReader` below have the names of the four modules.
runLanguage() exits 2 for each name that the modules don't have, so a language without a part of the interface doesn't
skip the part.

--words runs referents.py with the interpreter of the lint venv. referents.py reads the names of the code through
codenames.py, and the docstring of referents.py has the options, the ledger and the exit codes.

The review lists, in this order, go to review-lists.txt in the cache directory, under a heading for the language:
- every sentence of every comment, docstring and page
- every subject that cannot act, with the subject's verb, from agentverbs.py
- every sentence with a pronoun, from agentverbs.py
- every sentence with a free modifier, from agentverbs.py
- the lists of the language, such as the NAR116 list
- the refactor candidates of Prose review in nar:core
- each section of each named page

The refactor candidates have each comment on a field with the lines that use the field, each sentence at two or more
places, and each function body with the shape of another body. A sample of the list:

    src/billing/invoice.py:14: field comment: the invoice that this credit note was issued for
        invoice.py:40: return note.credit_for
    src/billing/export.py:57: same shape as report.py:88 writeTotals(): writeLines()

Usage, from runlanguage.py:
    code = verifycore.runLanguage('java', check, args)
"""

from __future__ import annotations

import argparse
import inspect
import os
import re
import shlex
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

import codenames
import codeprose
import codeshape
import options
import prose
import refactors
import referents
import wording
from prose import Passage
from refactors import Candidate, Declaration, FieldComment, FunctionShape, Place
from rewrap import Line
from wording import ChangedLines, CleanupBase, GitError, ProseSize, Spans


### this module imports only the standard library. The verify.py of each language imports this module, and verify.py
### runs wherever python3 does

# agentverbs.py imports these, so the interpreter of the lint venv must import them
PARSER_MODULES = ('spacy', 'en_core_web_md')
# the Markdown table of --words in the cache directory. Each row is a name of a word
WORDS_NAME = 'words.md'
CORE_TOOLS = options.ROOT / 'core' / 'tools'
# the folder of codeprose.py and the other modules of the language of this process
LANGUAGE_TOOLS = Path(codeprose.__file__).resolve().parent
PASS_NOTE = 'These lint checks cover only some of the rules. Check the other rules by hand.'
# a divider between sections of a file, such as `vocabulary #####`, isn't a sentence of the list
DIVIDER = re.compile(r'[-=#~*]{4,}$')
SENTENCES_HEADING = '--- every sentence of every comment, docstring and page: read each against nar:core, Comments ---'
PAIRS_HEADING = '--- every subject that cannot act, with its verb: can that subject perform that verb? ---'
PRONOUNS_HEADING = (
    '--- every sentence with a pronoun, after the one before it: which noun does each pronoun stand for? ---'
)
MODIFIERS_HEADING = (
    '--- every sentence with a free modifier, a phrase without a verb after a comma: write the phrase as a clause or a'
    ' separate sentence, or cut the phrase ---'
)
REFACTORS_HEADING = (
    '--- each comment on a field, each sentence of a comment or docstring at two or more places, and each function body'
    ' with the shape of another body: which code change makes the comment unnecessary, or the code simpler? A field'
    ' comment can often be a name or a type, such as a separate type for each case of None or null. Under a field'
    ' comment are up to 5 lines that read, set or pass the field: where does a reader of the code get the fact of the'
    ' comment? A sentence at two or more places, or two bodies of one shape, can often be a shared function or a'
    ' constant ---'
)


def runLanguage(language: str, check: LanguageCheck, args: argparse.Namespace) -> int:
    """Check the files of one language, and write the review lists.

    Returns:
        0 when each check passed, 1 on a finding, 2 when the language could not be checked, and 3 when the run doesn't
        have a file of the language.
    """
    if missing := findMissingInterface(check):
        print(f'verify.py: the language {language} misses {", ".join(missing)} of the interface')
        return options.EXIT_NO_TOOLCHAIN
    python = findInterpreter(args.venv)
    try:
        if args.words:
            return runWords(language, check, args, python)
        run = prepareRun(check, args, python)
        if run is None:
            return options.EXIT_NO_FILES
        print(f'\n=== {language} ===', flush=True)
        if not run.sources and not run.pages:
            return finishDeletion(run)
        requireModules(args.venv, python, PARSER_MODULES)
        return finishRun(language, run, check.checkFiles(run, args))
    except (ToolchainError, GitError) as exc:
        print(f'verify.py: {exc}')
        return options.EXIT_NO_TOOLCHAIN


def prepareRun(check: LanguageCheck, args: argparse.Namespace, python: Path) -> VerifyRun | None:
    """Choose the files of the run. When the run has --since, prepareRun() keeps the files with a changed line.

    Returns:
        None when the run doesn't have a file of the language, and the change of a cleanup didn't delete one.

    Raises:
        GitError: git fails for --since.
    """
    paths = [options.stdinPagePath(args) if path == options.STDIN_PATH else path for path in args.paths]
    roots = check.listRoots(paths, args)
    sources = check.discoverSources(roots)
    pages = [path for path in roots if path.is_file() and wording.isPage(path)]
    changed = wording.readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS) if args.since else None
    if changed is not None:
        sources = [path for path in sources if path.resolve() in changed]
        pages = [path for path in pages if path.resolve() in changed]
    is_cleanup = args.cleanup or args.prose_cleanup
    base = wording.readCleanupBase(args.cache_dir, args.cleanup_base) if is_cleanup else None
    if not sources and not pages and not (base and hasDeletedSource(roots, base)):
        return None
    return VerifyRun(
        roots=tuple(roots),
        sources=tuple(sources),
        pages=tuple(pages),
        changed=changed,
        cache_dir=args.cache_dir,
        python=python,
        since=args.since,
        all_sentences=args.all_sentences,
        from_sentence=args.from_sentence,
        base=base,
    )


def hasDeletedSource(roots: Sequence[Path], base: CleanupBase) -> bool:
    try:
        return bool(roots and wording.listDeleted(roots, base, *codeprose.GIT_PATTERNS))
    except GitError:
        # when the directory isn't in a repository, the run doesn't have a base with a deleted file
        return False


def finishDeletion(run: VerifyRun) -> int:
    """Measure a cleanup that deleted each source file of the language."""
    if run.base is not None:
        print(*measureCleanup(run, run.base), sep='\n')
    return options.EXIT_SUCCESS


def finishRun(language: str, run: VerifyRun, checked: Checked) -> int:
    """Print the line of each check, measure the cleanup, and write the review lists.

    The output of each failed tool follows the lines of the checks, so a developer doesn't run the tool by hand to learn
    why the tool failed.

    Returns:
        0 when each check passed, 1 on a finding, and 2 when a review list could not be written.
    """
    results = checked.results
    width = max(len(result.tool) for result in results)
    for result in results:
        print(f'{result.tool:<{width}}  {result.summary}')
    for result in results:
        if result.note:
            print(result.note)
    failed = [result for result in results if not result.passed]
    for result in failed:
        print(f'\n--- {result.tool} ---')
        print(result.detail.rstrip() or '(no output)')
    if failed:
        print(f'\n{len(failed)} of {len(results)} checks failed')
    else:
        print(f'\nall {len(results)} checks passed')
        print(PASS_NOTE)

    if run.base is not None:
        print()
        print(*measureCleanup(run, run.base), sep='\n')

    lists_path = run.cache_dir / options.LISTS_NAME
    counts = writeReviewLists(language, run, checked.extra_lists, lists_path)
    if counts is None:
        print("verify.py: a review list command failed, so verify.py didn't write the review lists")
        return options.EXIT_NO_TOOLCHAIN
    if failed:
        # the lists are the same with or without findings. After the fix of a finding, the sentences and the lists
        # differ
        print(f'Review lists of this failing run: {counts} in {lists_path}. Take Prose review from the next run.')
        return options.EXIT_FINDINGS

    print(f'Prose review: read the {counts} in {lists_path}')
    return options.EXIT_SUCCESS


def runWords(
    language: str,
    check: LanguageCheck,
    args: argparse.Namespace,
    python: Path,
) -> int:
    """Run referents.py on the words of --files, --since or --name against the names of the package.

    When the run has --files and no path, the package is the files of --files.

    Returns:
        The exit code of referents.py, or 3 when --files, --since or the package doesn't have a file of the language.

    Raises:
        GitError: git fails for --since.
        ToolchainError: the lint venv doesn't have a module of REQUIRED_MODULES in codenames.py.
    """
    # referents.py takes directories, so the command line stays short for a directory with many files
    files = check.listRoots(args.files, args) if args.files else []
    package = check.listRoots(args.paths, args) if args.paths or not args.files else []
    scope = referents.discoverFiles(files if args.files else package)
    if args.since:
        changed = wording.readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS)
        scope = [path for path in scope if path.resolve() in changed]
    if not scope:
        return options.EXIT_NO_FILES
    print(f'\n=== {language} ===', flush=True)
    requireModules(args.venv, python, codenames.REQUIRED_MODULES)
    arguments = [
        *(['--files', *map(str, files)] if files else []),
        *(['--since', args.since] if args.since else []),
        *(['--name', *args.name, '--page', str(args.page)] if args.name else []),
        *(['--proposed', str(args.proposed)] if args.proposed else []),
        *(['--open'] if args.open else []),
        *('--table', str(args.cache_dir / WORDS_NAME)),
    ]
    command = [str(python), str(CORE_TOOLS / 'referents.py'), *map(str, package), *arguments]
    return subprocess.run(command, env=scriptEnvironment(), check=False).returncode


def findMissingInterface(check: LanguageCheck) -> list[str]:
    """List each name of the four interfaces that check.py, codeprose.py, codeshape.py or codenames.py of the language
    doesn't have.

    mypy checks the three assignments below against the interface, and the list checks the names at run time.
    """
    comment_reader: CommentReader = codeprose
    shape_reader: ShapeReader = codeshape
    name_reader: NameReader = codenames
    return [
        *(f'check.{name}' for name in listInterfaceNames(LanguageCheck) if not hasattr(check, name)),
        *(f'codeprose.{name}' for name in listInterfaceNames(CommentReader) if not hasattr(comment_reader, name)),
        *(f'codeshape.{name}' for name in listInterfaceNames(ShapeReader) if not hasattr(shape_reader, name)),
        *(f'codenames.{name}' for name in listInterfaceNames(NameReader) if not hasattr(name_reader, name)),
    ]


def listInterfaceNames(protocol: type) -> list[str]:
    """List the functions and the constants of `protocol`. A constant, such as `REQUIRED_MODULES`, has only an
    annotation in the class body, so the constant is in the annotations and not in the class namespace."""
    names = dict.fromkeys([*vars(protocol), *inspect.get_annotations(protocol)])
    return [name for name in names if not name.startswith('_')]


def measureCleanup(run: VerifyRun, base: CleanupBase) -> list[str]:
    """For --cleanup, compare the words of each page, and the code lines and the prose of the source files, with the
    base, and write the measurements to cleanup.json for the hooks. When the run has --since, add the line of the whole
    change since merge-base(HEAD, since).

    Returns:
        The lines to print. The line of the source files has the reason when the files don't have a base to compare.
    """
    comparison_path = run.cache_dir / options.CLEANUP_NAME
    lines = wording.describeMissing(base) if run.pages and not run.sources else []
    lines.extend(wording.pageSize(page, base) for page in run.pages)
    later = (
        [f'To measure a later turn of this cleanup from the same base, pass --cleanup-base {base.ref}.']
        if base.name == wording.SNAPSHOT_BASE_NAME
        else []
    )
    if run.pages and not run.sources and not hasDeletedSource(run.roots, base):
        wording.writePagesComparison(base, comparison_path)
        return [*lines, *later]

    measure, shape, patterns = codeprose.measureSource, codeshape.computeCodeShape, codeprose.GIT_PATTERNS
    try:
        comparison = wording.compareProse(run.sources, run.roots, base, measure, shape, *patterns)
        since_base = None if run.since is None else wording.sinceBase(run.since, Path.cwd())
        whole = (
            None
            if since_base is None
            else wording.compareProse(run.sources, run.roots, since_base, measure, shape, *patterns)
        )
    except GitError as exc:
        return [*lines, f"cleanup: the source files don't have a base to compare: {exc}"]
    wording.writeComparison(comparison, comparison_path)
    since_lines = [] if whole is None else [wording.describeSince(whole)]
    return [*lines, *wording.describeComparison(comparison), *since_lines, *later]


def writeReviewLists(
    language: str,
    run: VerifyRun,
    extra_lists: Sequence[ReviewList],
    lists_path: Path,
) -> str | None:
    """Add the review lists of the module docstring to `lists_path`, after the lists of an earlier language of the run.

    Returns:
        The number of entries in each list, such as `12 sentences, 3 pairs, … and 2 refactor candidates`. None when a
        command of agentverbs.py exits nonzero.
    """
    agent_verbs = CORE_TOOLS / 'agentverbs.py'
    targets = [str(path) for path in [*run.sources, *run.pages]]
    arguments = [
        *(['--all-sentences'] if run.all_sentences else []),
        *targets,
        *(['--since', run.since] if run.since else []),
        '--cache',
        str(run.cache_dir / 'prose-cache.json'),
    ]
    listed_by_agentverbs = [
        ('pairs', PAIRS_HEADING, runScript(run.python, agent_verbs, '--review', *arguments)),
        ('pronoun sentences', PRONOUNS_HEADING, runScript(run.python, agent_verbs, '--pronouns', *arguments)),
        (
            'free modifier sentences',
            MODIFIERS_HEADING,
            runScript(run.python, agent_verbs, '--free-modifiers', *arguments),
        ),
    ]
    if any(output.code != 0 for _unit, _heading, output in listed_by_agentverbs):
        return None

    review_lists = [
        ReviewList('sentences', SENTENCES_HEADING, tuple(listSentences(run))),
        *(ReviewList(unit, heading, tuple(output.text.splitlines())) for unit, heading, output in listed_by_agentverbs),
        *extra_lists,
        ReviewList('refactor candidates', REFACTORS_HEADING, tuple(listRefactorCandidates(run))),
    ]
    if run.pages:
        sections = [
            entry
            for page in run.pages
            for entry in wording.listSections(page, wording.changedLinesOf(run.changed, page))
        ]
        review_lists.append(ReviewList('sections', wording.SECTIONS_HEADING, tuple(sections)))
    written = [f'=== {language} ===']
    counts: list[str] = []
    for review_list in review_lists:
        written.extend([review_list.heading, '\n'.join(review_list.entries).rstrip() or '(none)', ''])
        counts.append(f'{wording.countEntries(list(review_list.entries))} {review_list.unit}')
    with lists_path.open('a', encoding='utf-8') as lists_file:
        lists_file.write('\n'.join([*written, '']))
    return f'{", ".join(counts[:-1])} and {counts[-1]}'


def listSentences(run: VerifyRun) -> list[str]:
    """List every sentence of every comment, docstring and page as `path:line: sentence`, in line order in each file.

    When the run has --since, the list has only the passages with a changed line. When the run doesn't have --since, the
    list stops after LIST_PAGE sentences, and the last line is the command for the next sentences.
    """
    listed: list[str] = []
    for checked_path in [*run.sources, *run.pages]:
        try:
            passages = readPassages(checked_path)
        except (OSError, UnicodeDecodeError):
            continue
        changed_lines = wording.changedLinesOf(run.changed, checked_path)
        kept = [passage for passage in passages if changed_lines is None or changed_lines & set(passage.lines)]
        # sorted() is stable, so with the line as the key, two sentences on one line are listed in reading order
        sentences = sorted((pair for passage in kept for pair in passage.sentences()), key=lambda pair: pair[0])
        listed.extend(
            f'{checked_path}:{line}: {sentence}' for line, sentence in sentences if not DIVIDER.search(sentence)
        )
    if run.changed is not None or run.all_sentences:
        return listed
    targets = [str(path) for path in [*run.sources, *run.pages]]
    following = str(run.from_sentence + wording.LIST_PAGE)
    # --prose-only, because the list of sentences doesn't depend on Gradle or the linters
    command = shlex.join(['verify.py', '--prose-only', '--no-fix', '--from-sentence', following, *targets])
    hint = f'For the next {wording.LIST_PAGE}: {command}'
    return wording.listPage(listed, run.from_sentence, unit='sentences', hint=hint)


def readPassages(checked_path: Path) -> list[Passage]:
    if wording.isPage(checked_path):
        return prose.readPassages(checked_path)
    return codeprose.readCommentPassages(checked_path.read_text(encoding='utf-8'), checked_path.suffix)


def listRefactorCandidates(run: VerifyRun) -> list[str]:
    """List the refactor candidates of the source files of the run, in file and line order.

    When the run has --since, the list has a field comment with a changed line, and a repeated sentence or a shape with
    a changed copy.

    Returns:
        One line for each entry, and an indented line for each line that uses a field under a field comment.
    """
    sentences: list[tuple[Place, str]] = []
    shapes: list[tuple[Path, FunctionShape]] = []
    fields: dict[Path, list[FieldComment]] = {}
    for source_path in run.sources:
        try:
            source = source_path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        sentences.extend(
            (Place(source_path, line), sentence)
            for line, sentence in codeprose.listRepeatableSentences(source, source_path.suffix)
        )
        shapes.extend((source_path, shape) for shape in codeshape.computeFunctionShapes(source, source_path.suffix))
        fields[source_path] = codeshape.findFieldComments(source, source_path.suffix)
    uses = codeshape.listFieldUses(fields)
    entries: list[Candidate] = []
    for source_path, file_fields in fields.items():
        changed_lines = wording.changedLinesOf(run.changed, source_path)
        entries.extend(
            Candidate(
                source_path,
                found.line,
                f'field comment: {found.text}',
                uses[Place(source_path.resolve(), found.line)],
            )
            for found in file_fields
            if changed_lines is None or changed_lines & found.lines
        )
    entries.extend(refactors.groupRepeatedSentences(sentences, run.changed))
    entries.extend(refactors.groupShapes(shapes, run.changed))
    listed: list[str] = []
    for entry in sorted(entries, key=lambda entry: (str(entry.path), entry.line)):
        listed.append(f'{entry.path}:{entry.line}: {entry.text}')
        listed.extend(f'    {line}' for line in entry.context)
    return listed


def findInterpreter(venv: Path) -> Path:
    """Return the interpreter of the lint venv, or the interpreter of this process when the venv doesn't have one."""
    # not resolved. The symlink's target runs without the venv's packages
    venv_python = (venv / options.VENV_PYTHON).absolute()
    return venv_python if venv_python.is_file() else Path(sys.executable)


def requireModules(venv: Path, python: Path, modules: Sequence[str]) -> None:
    """
    Raises:
        ToolchainError: `python` doesn't import one of the modules. The message has the commands of the setup.
    """
    probe = 'import importlib.util, sys; sys.exit(any(importlib.util.find_spec(m) is None for m in sys.argv[1:]))'
    if runTool([str(python), '-c', probe, *modules]).code != 0:
        setup = f'Set the venv up with:\n{options.setupCommands(venv)}'
        raise ToolchainError(f'toolchain incomplete: {" and ".join(modules)} not found in {venv}. {setup}')


def runScript(python: Path, script: Path, *arguments: str) -> Output:
    return runTool([str(python), str(script), *arguments], scriptEnvironment())


def scriptEnvironment() -> dict[str, str]:
    # only the scripts of Narrative get PYTHONPATH. mypy and pylint would read the modules as modules of the project
    return {**os.environ, 'PYTHONPATH': os.pathsep.join([str(LANGUAGE_TOOLS), str(CORE_TOOLS)])}


def runTool(command: list[str], environment: dict[str, str] | None = None) -> Output:
    completed = subprocess.run(
        command,
        env=environment,
        capture_output=True,
        encoding='utf-8',
        # a tool can write the code page of Windows
        errors='replace',
        check=False,
    )
    return Output(completed.returncode, completed.stdout + completed.stderr)


### vocabulary #########################################################################################################


class LanguageCheck(Protocol):
    """check.py of each language has these names."""

    def listRoots(self, paths: list[Path], args: argparse.Namespace, /) -> list[Path]:
        """Choose the named files of the language, and each directory. When the command doesn't have a path, the roots
        are the sources of the project."""

    def discoverSources(self, roots: list[Path], /) -> list[Path]:
        """List the source files of the language at or below the roots."""

    def checkFiles(self, run: VerifyRun, args: argparse.Namespace, /) -> Checked:
        """Run the tools of the language. ToolchainError is for a tool that could not run."""


@runtime_checkable
class CommentReader(Protocol):
    """codeprose.py of each language has these functions. The second argument of each function is the suffix of the
    file.
    """

    def readCommentPassages(self, source: str, suffix: str, /) -> list[Passage]: ...

    def readCommentBlocks(self, source: str, suffix: str, /) -> list[list[Line]]: ...

    def mapChangeSpans(self, checked_file: Path, /) -> Spans: ...

    def measureSource(self, source: str, suffix: str, /) -> ProseSize: ...

    def listRepeatableSentences(self, source: str, suffix: str, /) -> list[tuple[int, str]]: ...


@runtime_checkable
class ShapeReader(Protocol):
    """codeshape.py of each language has these functions. The second argument of each function is the suffix of the
    file.
    """

    def computeCodeShape(self, source: str, suffix: str, /) -> str: ...

    def computeFunctionShapes(self, source: str, suffix: str, /) -> list[FunctionShape]: ...

    def findFieldComments(self, source: str, suffix: str, /) -> list[FieldComment]: ...

    def listFieldUses(self, fields: Mapping[Path, Sequence[FieldComment]], /) -> dict[Place, tuple[str, ...]]: ...


@runtime_checkable
class NameReader(Protocol):
    """codenames.py of each language has these names. `REQUIRED_MODULES` has the modules of the lint venv that
    listDeclarations() imports, and listDeclarations() raises `refactors.ParseError` for a file that doesn't parse.
    """

    REQUIRED_MODULES: tuple[str, ...]

    def listDeclarations(self, source: str, suffix: str, /) -> list[Declaration]: ...


class ToolchainError(RuntimeError):
    pass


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
    # lines printed under the lines of the checks, also for a check that passed, such as the files that a re-wrap
    # changed
    note: str = ''


@dataclass(frozen=True)
class ReviewList:
    # the entries in the plural, for the last line of verify.py, such as `declarations`
    unit: str
    heading: str
    entries: tuple[str, ...]


@dataclass(frozen=True)
class Checked:
    # one result for each tool, in the order that the tools ran
    results: Sequence[Result]
    extra_lists: Sequence[ReviewList] = ()


@dataclass(frozen=True)
class VerifyRun:
    # the named paths of the language, or the source directories of the project
    roots: tuple[Path, ...]
    sources: tuple[Path, ...]
    pages: tuple[Path, ...]
    changed: ChangedLines | None
    cache_dir: Path
    # the interpreter of the lint venv, for agentverbs.py
    python: Path
    since: str | None
    all_sentences: bool
    from_sentence: int
    # the base of --cleanup, or None without --cleanup
    base: CleanupBase | None
