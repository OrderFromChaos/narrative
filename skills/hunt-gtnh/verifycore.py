"""Run the steps of verify.py that are the same in every language: the cache directory, a page from stdin, --since,
--cleanup, --triage, --words, and the review lists.

The verify.py of each language checks the code with the tools of the language, such as ruff or Gradle, and then calls
finishRun() with one result for each tool. This module reads the source files of the language only through codeprose.py,
codeshape.py and codenames.py of the skill folder. `CommentReader`, `ShapeReader` and `NameReader` below have the names
of the three modules. prepareRun() raises RunSetupError for each name that the three modules don't have, so a language
without a part of the interface doesn't skip the part.

--words runs referents.py of the skill folder with the interpreter of the lint venv. referents.py reads the names of the
code through codenames.py, and the docstring of referents.py has the options, the ledger and the exit codes.

The review lists, in this order, go to review-lists.txt in the cache directory:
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

verify.py runs again in a child process, and runRecordingOutput() writes the whole output of the child to
verify-output.txt in the cache directory. A short output is printed too. For a longer output, verify.py prints the path
of the file, and the reader reads the whole file.

Usage, from the verify.py of a language:
    import verifycore
    run = verifycore.prepareRun(args, venv_python, discoverJava, page_command=['verify.py', '--prose-only', '--no-fix'])
    return verifycore.finishRun(run, results, extra_lists=[methods, parameters])
    ...
    sys.exit(verifycore.runRecordingOutput(main))
"""

from __future__ import annotations

import argparse
import inspect
import os
import re
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

import codenames
import codeprose
import codeshape
import prose
import refactors
import wording
from prose import Passage
from refactors import Candidate, Declaration, FieldComment, FunctionShape, Place
from rewrap import Line
from wording import ChangedLines, CleanupBase, GitError, ProseSize, Spans


### this module imports only the standard library. The verify.py of each language imports this module, and verify.py
### runs wherever python3 does

# %LOCALAPPDATA% on Windows. $XDG_DATA_HOME, or ~/.local/share, on Linux and macOS
DATA_HOME = Path(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share')
# the lint venv of every language skill, one per machine
SHARED_VENV = DATA_HOME / 'narrative' / 'lintenv'
# a Windows venv has its executables in Scripts, with an .exe suffix
VENV_BIN = Path('Scripts') if sys.platform == 'win32' else Path('bin')
VENV_PYTHON = VENV_BIN / ('python.exe' if sys.platform == 'win32' else 'python')
# agentverbs.py imports these, so the interpreter of the lint venv must import them
PARSER_MODULES = ('spacy', 'en_core_web_md')
PYTHON_FLOOR = '3.11'
# the default cache directory: the spaCy results of agentverbs.py, a page read from stdin, the review lists of the last
# run, and cleanup.json
CACHE_DIR = Path('.narrative_cache')
LISTS_NAME = 'review-lists.txt'
# the whole output of the last run, beside the review lists. The hooks of the nar plugin block a filter on the file
OUTPUT_NAME = 'verify-output.txt'
# Claude Code saves a shell output of more than about 30 KB to a file, and puts the path of the file in the result of
# the call. verify.py prints an output up to this size, so the output is in the result of the run
PRINTED_OUTPUT_BYTES = 25_000
# set in the environment of the child process of runRecordingOutput()
CHILD_RUN_VARIABLE = 'NARRATIVE_VERIFY_CHILD'
# the measurements of the last --cleanup run. The file is beside the review lists, and the hooks of the nar plugin read
# the file
CLEANUP_NAME = 'cleanup.json'
# the Markdown table of --words in the cache directory. Each row is a name of a word
WORDS_NAME = 'words.md'
# the command-line path of a page read from stdin
STDIN_PATH = Path('-')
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
EXIT_SUCCESS = 0
EXIT_FINDINGS = 1
EXIT_NO_TOOLCHAIN = 2


def prepareRun(
    args: argparse.Namespace,
    venv_python: Path,
    discover: Callable[[list[Path]], list[Path]],
    *,
    page_command: Sequence[str],
) -> VerifyRun:
    """Read the options of addArguments() and the files of the run.

    The cache directory gets a .gitignore, and a path of `-` becomes the page on stdin. `discover()` returns the source
    files of the language below the paths. When the run has --since, prepareRun() keeps the source files with a changed
    line. prepareRun() reads the base of --cleanup, because readCleanupBase() deletes snapshot.json.

    Args:
        venv_python: The interpreter of the lint venv, for agentverbs.py.
        discover: The source files of the language at or below the named paths.
        page_command: The program and the options of the command for the next sentences of a list cut at LIST_PAGE, such
            as `['verify.py', '--no-fix']`.

    Raises:
        RunSetupError: The language doesn't have a name of the interface, git fails for --since, or the run doesn't have
            a source file or a page.
    """
    if missing := findMissingInterface():
        raise RunSetupError(f'the language of this skill misses {", ".join(missing)} of the interface of verifycore.py')

    cache_dir = prepareCache(args.cache_dir)
    paths = [readStdinPage(cache_dir, args.stdin_suffix) if path == STDIN_PATH else path for path in args.paths]
    pages = [path for path in paths if path.is_file() and wording.isPage(path)]
    sources = discover(paths)
    try:
        changed = wording.readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS) if args.since else None
    except GitError as exc:
        raise RunSetupError(str(exc)) from exc

    if changed is not None:
        sources = [path for path in sources if path.resolve() in changed]
    if not sources and not pages:
        patterns = ', '.join(codeprose.GIT_PATTERNS)
        since = f'. Under --since, a source file is checked only when a line changed since {args.since}'
        since = since if changed else ''
        raise RunSetupError(f'nothing to check: no {patterns} file, and no .md, .html or .txt file named{since}')

    is_cleanup = args.cleanup or args.prose_cleanup
    base = wording.readCleanupBase(cache_dir, args.cleanup_base) if is_cleanup else None
    return VerifyRun(
        paths=tuple(paths),
        sources=tuple(sources),
        pages=tuple(pages),
        changed=changed,
        cache_dir=cache_dir,
        python=venv_python,
        since=args.since,
        all_sentences=args.all_sentences,
        from_sentence=args.from_sentence,
        base=base,
        triage=tuple(args.triage),
        page_command=tuple(page_command),
    )


def finishRun(run: VerifyRun, results: Sequence[Result], *, extra_lists: Sequence[ReviewList] = ()) -> int:
    """Print the line of each check, check the triage files, measure the cleanup, and write the review lists.

    `results` has one result for each tool of the language, in the order that the tools ran. The output of each failed
    tool follows the lines of the checks, so a developer doesn't run the tool by hand to learn why the tool failed.

    Returns:
        0 when each check passed, 1 on a finding, and 2 when a review list could not be written.
    """
    results = [*results, gradeTriage(wording.checkTriage(list(run.triage)))] if run.triage else list(results)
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

    lists_path = run.cache_dir / LISTS_NAME
    counts = writeReviewLists(run, extra_lists, lists_path)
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


def runRecordingOutput(main: Callable[[], int]) -> int:
    """Run verify.py again in a child process, write the whole output of the child to OUTPUT_NAME in the cache
    directory, and return the exit code of the child.

    An output up to PRINTED_OUTPUT_BYTES is printed whole. For a longer output, the run prints the path of the file. The
    output of a filter such as `tail` has part of the findings, so the hooks of the nar plugin block a pipe of verify.py
    and a filter on the file. The child runs `main`, and the tools of the child write to the pipe of the child too.
    """
    if os.environ.get(CHILD_RUN_VARIABLE):
        return main()
    cache_option = argparse.ArgumentParser(add_help=False)
    cache_option.add_argument('--cache-dir', type=Path, default=CACHE_DIR)
    cache_dir = cache_option.parse_known_args()[0].cache_dir
    child = subprocess.run(
        [sys.executable, *sys.argv],
        env={**os.environ, CHILD_RUN_VARIABLE: '1'},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    output_path = prepareCache(cache_dir) / OUTPUT_NAME
    output_path.write_bytes(child.stdout)
    if len(child.stdout) <= PRINTED_OUTPUT_BYTES:
        sys.stdout.buffer.write(child.stdout)
    else:
        lines = child.stdout.count(b'\n')
        print(
            f'verify.py: the output has {lines} lines, more than the result of a shell command shows. The whole output'
            f' is in {output_path}. Read the whole file, without grep, head or tail.',
        )
    return child.returncode


def addArguments(parser: argparse.ArgumentParser) -> None:
    """Add the options that every verify.py has. The verify.py of the language adds the paths and the options of the
    language.
    """
    parser.add_argument('--venv', type=Path, default=SHARED_VENV, help=f'the lint venv (default: {SHARED_VENV})')
    parser.add_argument('--since', help='report only lines changed since merge-base(HEAD, SINCE)')
    parser.add_argument('--cache-dir', type=Path, default=CACHE_DIR, help=f'the cache directory (default: {CACHE_DIR})')
    parser.add_argument('--stdin-suffix', default='.md', help='the suffix of a page read from stdin (default: .md)')
    parser.add_argument(
        '--all-sentences',
        action='store_true',
        help='list every entry of the review lists, not the first 1000 of each',
    )
    parser.add_argument('--from-sentence', type=int, default=1, help='start the list of sentences at this sentence')
    parser.add_argument(
        '--cleanup',
        action='store_true',
        help=(
            'compare the words of each page, and the code lines and the prose of each source file, with the snapshot '
            'of the session'
        ),
    )
    parser.add_argument(
        '--prose-cleanup',
        action='store_true',
        help='for the cleanup of a page: compare the words of each page with the snapshot of the turn',
    )
    parser.add_argument(
        '--cleanup-base',
        metavar='REF',
        help=(
            'with --cleanup or --prose-cleanup, compare with the commit or the snapshot REF in place of the snapshot '
            'of the turn'
        ),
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
    parser.add_argument(
        '--words',
        action='store_true',
        help=(
            'list the words of --files, --since or --name against the names of the package, take the verdicts of '
            'judged-words.md in the cache directory, and exit'
        ),
    )
    parser.add_argument('--files', nargs='+', type=Path, help='with --words, judge the words of these files')
    parser.add_argument(
        '--name',
        nargs='+',
        help='with --words, list the words of these proposed names. Name the package before --name',
    )
    parser.add_argument('--page', type=int, default=1, help='with --words and --name, print this page of the words')
    parser.add_argument(
        '--proposed',
        type=Path,
        help=(
            'with --words and --name, the table of the rows of the proposed names, such as '
            '.narrative_cache/proposed-a.md'
        ),
    )
    parser.add_argument(
        '--open',
        action='store_true',
        help=(
            'with --words and --name, print only the words without a verdict in judged-words.md. --files and --since '
            'print only those words'
        ),
    )


def parseArguments(parser: argparse.ArgumentParser, *, paths_required: bool) -> argparse.Namespace:
    """Parse the options of the parser of a verify.py. The parser has the positional `paths` and the options of
    addArguments().

    The parser of each verify.py has `paths` with nargs='*', because a run with --words can be without a path. When
    `paths_required` is True, parseArguments() stops a run without a path and without --words.
    """
    args = parser.parse_args()
    if paths_required and not (args.paths or args.words):
        parser.error('the following arguments are required: paths')
    if (args.files or args.name) and not args.words:
        parser.error('--files and --name go with --words')
    if (args.page != 1 or args.proposed) and not args.name:
        parser.error('--page and --proposed go with --words and --name')
    if args.open and not args.words:
        parser.error('--open goes with --words')
    return args


def runWords(args: argparse.Namespace, package: Sequence[Path]) -> int:
    """Run referents.py on the words of --files, --since or --name against the names of `package`, and return the exit
    code of referents.py."""
    venv_python = (args.venv / VENV_PYTHON).absolute()
    if missing := findMissingModules(venv_python, codenames.REQUIRED_MODULES):
        locks = ' '.join(f'-r {lock}' for lock in sorted(Path(__file__).resolve().parent.glob('requirements-*.txt')))
        print(f'toolchain incomplete: {" and ".join(missing)} not found for {venv_python}', file=sys.stderr)
        print(
            f'  fix: uv venv --python {PYTHON_FLOOR} {args.venv} && uv pip install --python {venv_python} {locks}',
            file=sys.stderr,
        )
        return EXIT_NO_TOOLCHAIN
    cache_dir = prepareCache(args.cache_dir)
    scope = [
        *(['--files', *map(str, args.files)] if args.files else []),
        *(['--since', args.since] if args.since else []),
        *(['--name', *args.name, '--page', str(args.page)] if args.name else []),
        *(['--proposed', str(args.proposed)] if args.proposed else []),
        *(['--open'] if args.open else []),
    ]
    referents = Path(__file__).resolve().parent / 'referents.py'
    command = [str(venv_python), str(referents), *map(str, package), *scope, '--table', str(cache_dir / WORDS_NAME)]
    sys.stdout.flush()
    return subprocess.run(command, check=False).returncode


def findMissingInterface() -> list[str]:
    """List each name of `CommentReader`, `ShapeReader` and `NameReader` that codeprose.py, codeshape.py or codenames.py
    of this skill doesn't have.

    mypy checks the three assignments below against the interface, and the list checks the names at run time.
    """
    comment_reader: CommentReader = codeprose
    shape_reader: ShapeReader = codeshape
    name_reader: NameReader = codenames
    return [
        *(f'codeprose.{name}' for name in listInterfaceNames(CommentReader) if not hasattr(comment_reader, name)),
        *(f'codeshape.{name}' for name in listInterfaceNames(ShapeReader) if not hasattr(shape_reader, name)),
        *(f'codenames.{name}' for name in listInterfaceNames(NameReader) if not hasattr(name_reader, name)),
    ]


def listInterfaceNames(protocol: type) -> list[str]:
    """List the functions and the constants of `protocol`. A constant, such as `REQUIRED_MODULES`, has only an
    annotation in the class body, so the constant is in the annotations and not in the class namespace."""
    names = dict.fromkeys([*vars(protocol), *inspect.get_annotations(protocol)])
    return [name for name in names if not name.startswith('_')]


def prepareCache(cache_dir: Path) -> Path:
    """Create the cache directory with a .gitignore of `*`, so git leaves the cache out.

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


def measureCleanup(run: VerifyRun, base: CleanupBase) -> list[str]:
    """For --cleanup, compare the words of each page, and the code lines and the prose of the source files, with the
    base, and write the measurements to cleanup.json for the hooks. When the run has --since, add the line of the whole
    change since merge-base(HEAD, since).

    Returns:
        The lines to print. The line of the source files has the reason when the files don't have a base to compare.
    """
    comparison_path = run.cache_dir / CLEANUP_NAME
    lines = wording.describeMissing(base) if run.pages and not run.sources else []
    lines.extend(wording.pageSize(page, base) for page in run.pages)
    later = (
        [f'To measure a later turn of this cleanup from the same base, pass --cleanup-base {base.ref}.']
        if base.name == wording.SNAPSHOT_BASE_NAME
        else []
    )
    if not run.sources:
        wording.writePagesComparison(base, comparison_path)
        return [*lines, *later]

    measure, shape, patterns = codeprose.measureSource, codeshape.computeCodeShape, codeprose.GIT_PATTERNS
    try:
        comparison = wording.compareProse(run.sources, run.paths, base, measure, shape, *patterns)
        since_base = None if run.since is None else wording.sinceBase(run.since, run.sources[0])
        whole = (
            None
            if since_base is None
            else wording.compareProse(run.sources, run.paths, since_base, measure, shape, *patterns)
        )
    except GitError as exc:
        return [*lines, f"cleanup: the source files don't have a base to compare: {exc}"]
    wording.writeComparison(comparison, comparison_path)
    since_lines = [] if whole is None else [wording.describeSince(whole)]
    return [*lines, *wording.describeComparison(comparison), *since_lines, *later]


def writeReviewLists(run: VerifyRun, extra_lists: Sequence[ReviewList], lists_path: Path) -> str | None:
    """Write the review lists of the module docstring to `lists_path`.

    Returns:
        The number of entries in each list, such as `12 sentences, 3 pairs, … and 2 refactor candidates`. None when a
        command of agentverbs.py exits nonzero.
    """
    agent_verbs = Path(__file__).resolve().parent / 'agentverbs.py'
    targets = [str(path) for path in [*run.sources, *run.pages]]
    options = [
        *(['--all-sentences'] if run.all_sentences else []),
        *targets,
        *(['--since', run.since] if run.since else []),
        '--cache',
        str(run.cache_dir / 'prose-cache.json'),
    ]
    listed_by_agentverbs = [
        ('pairs', PAIRS_HEADING, runTool([str(run.python), str(agent_verbs), '--review', *options])),
        ('pronoun sentences', PRONOUNS_HEADING, runTool([str(run.python), str(agent_verbs), '--pronouns', *options])),
        (
            'free modifier sentences',
            MODIFIERS_HEADING,
            runTool([str(run.python), str(agent_verbs), '--free-modifiers', *options]),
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
    written: list[str] = []
    counts: list[str] = []
    for review_list in review_lists:
        written.extend([review_list.heading, '\n'.join(review_list.entries).rstrip() or '(none)', ''])
        counts.append(f'{wording.countEntries(list(review_list.entries))} {review_list.unit}')
    lists_path.write_text('\n'.join(written), encoding='utf-8')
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
    option = [*run.page_command, '--from-sentence']
    return wording.listPage(listed, run.from_sentence, unit='sentences', option=option, arguments=targets)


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


def findMissingModules(venv_python: Path, modules: Sequence[str]) -> list[str]:
    """List `modules` when the interpreter of the lint venv doesn't import one of them, or the interpreter when the
    interpreter is missing."""
    if not venv_python.is_file():
        return [str(venv_python)]
    probe = 'import importlib.util, sys; sys.exit(any(importlib.util.find_spec(m) is None for m in sys.argv[1:]))'
    if runTool([str(venv_python), '-c', probe, *modules]).code == 0:
        return []
    return list(modules)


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


def runTool(command: list[str]) -> Output:
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    return Output(completed.returncode, completed.stdout + completed.stderr)


def gradeTriage(problems: list[str]) -> Result:
    summary = wording.plural(len(problems), 'finding') if problems else 'clean'
    return Result('triage', not problems, summary, '\n'.join(problems))


### vocabulary #########################################################################################################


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


class RunSetupError(RuntimeError):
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
class VerifyRun:
    paths: tuple[Path, ...]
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
    triage: tuple[Path, ...]
    page_command: tuple[str, ...]
