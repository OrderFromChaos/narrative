"""`wording.py` has the wording checks and the --since helpers. The checkers of every language of Narrative import the
module.

NAR012 to NAR016, NAR018, and NAR024 flag wording that a comment, docstring or published page doesn't need. The checks
read lines of prose. A language's checker passes in the lines of the language's comments and doc comments, and
checkPage() reads a Markdown, HTML or plain text page through prose.py. checkPage() also reports NAR028 on a page: a
release named by the release's place in the history, such as `older bundles`, in a sentence without a version number or
a date. checkPage() reports NAR030 when a fence of a Markdown page has a Mermaid diagram and doesn't have the language
`mermaid`.

For the section list of verify.py, listSections() lists each section of a page with the section's size. For verify.py
--cleanup, readCleanupBase() reads the snapshot of the cleanup that the hooks of the nar plugin took, and pageSize()
compares the words of a page with the words of the page in the snapshot. compareProse() does the same for the code
lines, the comment words and the docstring words of source files. The measureSource() of the language's codeprose.py
counts them. For verify.py --triage, checkTriage() checks the form of the lines of a triage file.

readChangedLines() lists the lines that the diff against a base branch adds or changes, for --since. pageSpans() maps
each line of a page to the lines of the line's passage, for --since. countEntries() counts the entries of a review list,
for the last line of verify.py. findFiles() lists the files of a directory, and does not enter another checkout below
the directory.

Usage, from a script in this directory:
    import wording
    findings = wording.wordingFindings(prose_lines, list_items, checked_file)
    findings = wording.checkPage(Path('README.md'))
"""

from __future__ import annotations

import fnmatch
import itertools
import json
import os
import re
import subprocess
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import prose


### standard library only. The checkers of each language import this, and they run wherever python3 does

RULES = {
    'NAR012': 'decision id in a comment or docstring. Unresolvable outside the repository where it was recorded',
    'NAR013': 'dash or semicolon joining clauses in a comment or docstring. Write two sentences',
    'NAR014': 'deliberately / on purpose / by design in a comment or docstring. Reassurance, no information',
    'NAR015': 'changelog wording in a comment or docstring. State the current code or data plainly',
    'NAR016': 'container verb in a comment or docstring. State the fact without making the subject hold or carry it',
    'NAR018': 'possessive "own" in a comment or docstring. Drop "own", or name the owner',
    'NAR024': 'contrast with ", not" or "not merely". State the fact, and a fact about the other thing separately',
    'NAR028': 'release named by its place in the history, on a page. Write the version number or the date',
    'NAR030': 'Mermaid diagram in a fence without the language mermaid, on a page. Open the fence with ```mermaid',
    'NAR000': 'file could not be read or parsed',
}

# the number of entries of each review list without --since and --all-sentences: the sentences of --prose, and the pairs
# and the pronoun sentences of agentverbs.py
LIST_PAGE = 1000
# matches the last line of a list cut by listPage():
# `... 412 left out of 1412 sentences. For the next 1000: verify.py --no-fix --from-sentence 1001 src/`
LEFT_OUT = re.compile(r'^\.\.\. \d+ left out of (?P<total>\d+) ')
# the heading of the section list of verify.py
SECTIONS_HEADING = (
    '--- each section of each page, with the words and the lines: what does the reader of the page do with the'
    ' section? Label the section keep, move or cut ---'
)
# the git pathspecs of a page. The suffix of a page has any case, such as README.MD
PAGE_PATTERNS = tuple(sorted(f':(icase)*{suffix}' for suffix in prose.PROSE_SUFFIXES))
# the snapshot of the cleanup for verify.py --cleanup, in the cache directory of the run. The hooks of the nar plugin
# write the file before the run. verify.py deletes snapshot.json at the end of the run, so a later run by hand doesn't
# read a snapshot of an old session
SNAPSHOT_NAME = 'snapshot.json'
# the name of the base in the lines of --cleanup when the base is the snapshot of the hooks
SNAPSHOT_BASE_NAME = 'the snapshot'
# the second sentence of each line on a run without a snapshot
NO_SNAPSHOT_EFFECT = (
    'The numbers include each change since HEAD, such as the uncommitted changes of a PR. Pass --cleanup-base REF to'
    ' measure from the commit before the cleanup.'
)
SNAPSHOT_TIMES = 'The hooks of the nar plugin take a snapshot at the first load of a Narrative skill and at each prompt'
# the cause of a missing snapshot, by the `cause` of snapshot.json
NO_SNAPSHOT_CAUSES = {
    'timeout': f'the last snapshot of the repository took longer than the time limit of the hook. {SNAPSHOT_TIMES}',
    'error': f'git failed to take the last snapshot of the repository. {SNAPSHOT_TIMES}',
    'none': 'the hooks of the nar plugin took no snapshot in this session, because no Narrative skill was loaded',
}
NO_HOOKS_CAUSE = "the hooks of the nar plugin didn't run in this session"


def checkPage(checked_file: Path) -> list[Finding]:
    """Run the wording checks over the passages of a Markdown, HTML or plain text file.

    Returns:
        Every finding not silenced by a `<!-- noqa -->` comment, or a single NAR000 if the file could not be read.
    """
    try:
        source = checked_file.read_text(encoding='utf-8')
    except OSError as exc:
        return [Finding(checked_file, 0, 'NAR000', f'unreadable: {exc.strerror}')]
    except UnicodeDecodeError as exc:
        return [Finding(checked_file, 0, 'NAR000', f'not UTF-8: {exc.reason}')]

    passages = prose.textPassages(source, checked_file.suffix)
    prose_lines = [line for passage in passages for line in zip(passage.lines, passage.texts, strict=True)]
    list_items = {passage.lines[0] for passage in passages if passage.list_item}
    suppressed = prose.suppressedCodes(source)
    findings = [*wordingFindings(prose_lines, list_items, checked_file), *undatedReleases(passages, checked_file)]
    if checked_file.suffix.lower() in ('.md', '.markdown'):
        findings += unrenderedDiagrams(source, checked_file)
    return [f for f in findings if not (suppressed.get(f.line, set()) & {f.code, 'ALL'})]


def undatedReleases(passages: list[prose.Passage], checked_file: Path) -> list[Finding]:
    """Flag NAR028: a release named by the release's place in the history, in a sentence without a version or a date.

    A reader of `bundles before this version` can't tell which release the sentence means, and the meaning changes with
    each release. A version number or a date anywhere in the sentence counts, so
    `bundles from earlier versions of pack 2.9.0` isn't flagged. A phrase in backticks is a quoted example, and isn't
    flagged either.

    Returns:
        One finding per phrase, on the line where the phrase starts.
    """
    # matches:
    # `before this version`
    # `the current release`
    # `older bundles`
    # `earlier versions`
    # rejects:
    # `the version field`
    RELATIVE = re.compile(
        r'\b(?:this|the current|the latest|the new)\s+(?:version|release|build)\b'
        r'|\b(?:earlier|older|previous|prior|newer|recent|later)\s+(?:versions?|releases?|builds?|bundles?)\b',
        re.IGNORECASE,
    )
    # matches:
    # `v1.0.0`, `2.9.1`, `v0.6`
    # `2026-04-13`, `2026-04`, `in 2024`, `March 2025`
    DATED = re.compile(
        r'\bv?\d+\.\d+\.\d+\b|\bv\d+(?:\.\d+)?\b|\b\d{4}-\d{2}\b|\b(?:19|20)\d{2}\b',
        re.IGNORECASE,
    )
    findings: list[Finding] = []
    for passage in passages:
        cursor = 0
        for sentence in prose.SENTENCE_BREAK.split(passage.text.strip()):
            if not sentence:
                continue
            cursor = max(passage.text.find(sentence, cursor), 0)
            # a phrase in backticks is a quoted example, such as a rule's example of the phrase. Each span becomes
            # spaces of the same length, so an offset in `masked` is an offset in the sentence
            masked = re.sub(r'`[^`]*`', lambda span: ' ' * len(span.group(0)), sentence)
            if not DATED.search(sentence):
                for found in RELATIVE.finditer(masked):
                    phrase = ' '.join(found.group(0).split())
                    findings.append(
                        Finding(checked_file, passage.lineAt(cursor + found.start()), 'NAR028', repr(phrase)),
                    )
            cursor += len(sentence)
    return findings


def unrenderedDiagrams(markdown: str, checked_file: Path) -> list[Finding]:
    """Flag NAR030: a fence whose first line opens a Mermaid diagram, when the language of the fence isn't `mermaid`.

    A viewer renders only a `mermaid` fence as a diagram. The source of the diagram in another fence is a second copy of
    the diagram, or a diagram that the reader sees as code.

    Returns:
        One finding per fence, on the line that opens the fence.
    """
    # matches:
    # `sequenceDiagram`
    # `flowchart TB`
    # `stateDiagram-v2`
    # rejects:
    # `graph of the delays`
    MERMAID_OPENING = re.compile(
        r'(?:sequenceDiagram|classDiagram|stateDiagram(?:-v2)?|erDiagram|journey|gantt|pie|gitGraph|mindmap|timeline'
        r'|quadrantChart|requirementDiagram|sankey-beta|xychart-beta|block-beta)\b'
        r'|(?:flowchart|graph)\s+(?:TB|TD|BT|RL|LR)\b',
    )
    findings: list[Finding] = []
    # the line that opened the fence, and whether the fence is a `mermaid` fence, while a fence is open
    fence: tuple[int, bool] | None = None
    first_line_read = False
    for number, line in enumerate(markdown.splitlines(), start=1):
        if prose.FENCE.match(line):
            fence = None if fence else (number, bool(prose.MERMAID_FENCE.match(line)))
            first_line_read = False
        elif fence and not first_line_read and line.strip() and not line.strip().startswith('%%'):
            first_line_read = True
            opening_line, is_mermaid = fence
            if not is_mermaid and MERMAID_OPENING.match(line.strip()):
                findings.append(Finding(checked_file, opening_line, 'NAR030', repr(line.strip())))
    return findings


def listSections(page: Path, changed_lines: set[int] | None) -> list[str]:
    """List each section of a page with the section's size, for the section list of verify.py.

    A section runs from a heading to the next heading of any level, so each subsection is a separate entry. The words
    are the words of the prose, without the headings and the code blocks. A page without a heading is one entry.

    Args:
        page: A Markdown, HTML or plain text page.
        changed_lines: Under --since, the changed lines of the page, and only a section with a changed line is listed.
            None without --since.

    Returns:
        One entry per section, such as `README.md:20: ### Server install: 78 words, 7 lines (6% of the page)`.
    """
    passages = prose.readPassages(page)
    line_count = len(page.read_text(encoding='utf-8').splitlines())
    # the words of the headings count for no section, so the shares of the sections add up to 100%
    total = sum(len(passage.text.split()) for passage in passages if not passage.heading) or 1
    starts = [passage for passage in passages if passage.heading]
    if not starts or passages[0].lines[0] < starts[0].lines[0]:
        starts.insert(0, prose.Passage((1,), ('(the text before the first heading)',)))
    listed: list[str] = []
    for start, after in itertools.zip_longest(starts, starts[1:]):
        first = start.lines[0]
        end = after.lines[0] if after else line_count + 1
        if changed_lines is not None and not changed_lines & set(range(first, end)):
            continue
        words = sum(
            len(passage.text.split()) for passage in passages if first <= passage.lines[0] < end and not passage.heading
        )
        title = f'{"#" * start.heading} {start.text}' if start.heading else start.text
        size = f'{plural(words, "word")}, {plural(end - first, "line")} ({round(100 * words / total)}% of the page)'
        listed.append(f'{page}:{first}: {title}: {size}')
    return listed


def pageSize(page: Path, base: CleanupBase) -> str:
    """Compare the words of a page with the words of the page at the base of verify.py --cleanup.

    Returns:
        A line such as `README.md: 1,210 words, 2,950 at the snapshot (-59%)`. When the page isn't at the base, the line
        has the reason.
    """
    now = countWords(page.read_text(encoding='utf-8'), page.suffix)
    try:
        repo_root = Path(runGit(['rev-parse', '--show-toplevel'], page.resolve().parent).strip())
        resolved = base.within(repo_root)
        name = resolved.name
        relative = page.resolve().relative_to(repo_root).as_posix()
        before = countWords(runGit(['show', f'{resolved.ref}:{relative}'], repo_root), page.suffix)
    except GitError:
        return f'{page}: {now:,} words. The page is not in HEAD of a git repository, so the page has no size to compare'
    if not before:
        return f'{page}: {now:,} words, 0 at {name}'
    return f'{page}: {now:,} words, {before:,} at {name} ({round(100 * (now - before) / before):+d}%)'


def compareProse(
    checked_files: Sequence[Path],
    roots: Sequence[Path],
    base: CleanupBase,
    measure_source: Callable[[str, str], ProseSize],
    shape_source: Callable[[str, str], str],
    *patterns: str,
) -> ProseComparison:
    """For verify.py --cleanup, measure the code lines, the comment words and the docstring words of source files now
    and at a base.

    The base is the snapshot of the cleanup, a commit, or HEAD. A file that the change deleted below one of `roots`
    counts at the base and as empty now, and a file that the base doesn't have counts as empty at the base.
    `shape_source` writes the code of a file without the comments, the docstrings and the layout. A file whose shape
    differs from the shape at the base has a code change. git reads the base text only of a file that differs from the
    base or that git doesn't track. The size of any other file is the same at the base and now.

    Raises:
        GitError: The files aren't in a git repository, or the base isn't a commit or a tree.
    """
    anchor = checked_files[0] if checked_files else roots[0]
    repo_root = Path(runGit(['rev-parse', '--show-toplevel'], nearestDirectory(anchor)).strip()).resolve()
    resolved = base.within(repo_root)
    base_id = runGit(['rev-parse', resolved.ref], repo_root).strip()
    sources = sorted({path.resolve() for path in checked_files} | set(listDeleted(roots, base, *patterns)))
    differing = {
        *listGitPaths(['diff', '--name-only', base_id], patterns, repo_root),
        *listGitPaths(['ls-files', '--others', '--exclude-standard'], patterns, repo_root),
    }
    relatives = [source_path.relative_to(repo_root).as_posix() for source_path in sources]
    base_texts = readBaseTexts(base_id, [relative for relative in relatives if relative in differing], repo_root)
    sizes: dict[str, tuple[ProseSize, ProseSize]] = {}
    changed: list[str] = []
    code_changed: list[str] = []
    for source_path, relative in zip(sources, relatives, strict=True):
        now_text = source_path.read_text(encoding='utf-8') if source_path.is_file() else ''
        now_size = measure_source(now_text, source_path.suffix)
        if relative not in differing:
            sizes[relative] = (now_size, now_size)
            continue
        changed.append(relative)
        base_text = base_texts.get(relative, '')
        sizes[relative] = (measure_source(base_text, source_path.suffix), now_size)
        if shape_source(base_text, source_path.suffix) != shape_source(now_text, source_path.suffix):
            code_changed.append(relative)
    return ProseComparison(
        base=base_id,
        base_name=resolved.name,
        sizes=sizes,
        changed=tuple(changed),
        code_changed=tuple(code_changed),
        missing=resolved.missing,
    )


def listDeleted(roots: Sequence[Path], base: CleanupBase, *patterns: str) -> list[Path]:
    """List the files below the roots that the base has and the change deleted.

    Raises:
        GitError: The roots aren't in a git repository, or the base isn't a commit or a tree.
    """
    repo_root = Path(runGit(['rev-parse', '--show-toplevel'], nearestDirectory(roots[0])).strip()).resolve()
    resolved_roots = [root.resolve() for root in roots]
    base_ref = base.within(repo_root).ref
    names = listGitPaths(['diff', '--name-only', '--diff-filter=D', base_ref], patterns, repo_root)
    return [
        repo_root / name for name in names if any((repo_root / name).is_relative_to(root) for root in resolved_roots)
    ]


def nearestDirectory(path: Path) -> Path:
    resolved = path.resolve()
    return next(directory for directory in (resolved, *resolved.parents) if directory.is_dir())


def readBaseTexts(base_id: str, relatives: list[str], repo_root: Path) -> dict[str, str]:
    """Read the text of each file at the base with one `git cat-file --batch`.

    Returns:
        The text of each file by the path relative to the repository root. A file that the base doesn't have isn't in
        the map.

    Raises:
        GitError: git exits nonzero.
    """
    requests = ''.join(f'{base_id}:{relative}\n' for relative in relatives).encode()
    result = subprocess.run(
        ['git', '-C', str(repo_root), 'cat-file', '--batch'],
        input=requests,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise GitError(f'git cat-file --batch failed: {result.stderr.decode(errors="replace").strip()}')

    texts: dict[str, str] = {}
    offset = 0
    for relative in relatives:
        header_end = result.stdout.index(b'\n', offset)
        # a header is `5d1f0c2e9b blob 1423`, or `379d4bb:core/tools/gone.py missing` for a file that the base doesn't
        # have
        header = result.stdout[offset:header_end].split()
        offset = header_end + 1
        if header[-1] == b'missing':
            continue
        size = int(header[2])
        texts[relative] = result.stdout[offset : offset + size].decode('utf-8', errors='replace')
        # the content ends with a newline that git adds after each object
        offset += size + 1
    return texts


def readCleanupBase(cache_dir: Path, cleanup_base: str | None) -> CleanupBase:
    """Read the base of verify.py --cleanup: the commit of --cleanup-base, else the snapshot of the cleanup in
    snapshot.json, else HEAD with the cause of the missing snapshot.
    """
    snapshot_path = cache_dir / SNAPSHOT_NAME
    try:
        record = json.loads(snapshot_path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        record = None
    except (OSError, ValueError):
        record = {'cause': 'error'}
    if cleanup_base is not None:
        return CleanupBase(cleanup_base, cleanup_base, repo=None, missing=None)
    if not isinstance(record, dict):
        return CleanupBase('HEAD', 'HEAD', repo=None, missing=NO_HOOKS_CAUSE)
    tree, repo = record.get('tree'), record.get('repo')
    if isinstance(tree, str) and isinstance(repo, str):
        return CleanupBase(tree, SNAPSHOT_BASE_NAME, repo=repo, missing=None)
    cause = NO_SNAPSHOT_CAUSES.get(str(record.get('cause')), NO_SNAPSHOT_CAUSES['error'])
    return CleanupBase('HEAD', 'HEAD', repo=None, missing=cause)


def describeMissing(base: CleanupBase) -> list[str]:
    return [] if base.missing is None else [f'No snapshot: {base.missing}. {NO_SNAPSHOT_EFFECT}']


def sinceBase(since: str, any_repo_path: Path) -> CleanupBase:
    """Return merge-base(HEAD, since) as a base of verify.py --cleanup, for the line of the change since a commit.

    Raises:
        GitError: The path isn't in a git repository, or `since` isn't a commit.
    """
    repo_root = Path(runGit(['rev-parse', '--show-toplevel'], nearestDirectory(any_repo_path)).strip())
    return CleanupBase(runGit(['merge-base', 'HEAD', since], repo_root).strip(), since, repo=None, missing=None)


def describeSince(comparison: ProseComparison) -> str:
    return f'change since {comparison.base_name} ({comparison.base[:12]}): {describeNet(*comparison.totals())}'


def describeComparison(comparison: ProseComparison) -> list[str]:
    """Write the lines of verify.py --cleanup: a line for each file that changed, then the net LOC and the net word
    count of the change. The line of the change is one line, such as:

        change: net LOC -18 (code lines 5,469 -> 5,451), net word count -5,142 (comment words 1,283 -> 574,
        docstring words 6,754 -> 2,321)
    """
    lines = [f'cleanup against {comparison.base_name} ({comparison.base[:12]}):']
    if comparison.missing is not None:
        lines.append(f'No snapshot: {comparison.missing}. {NO_SNAPSHOT_EFFECT}')
    for relative, (before, now) in comparison.sizes.items():
        if before != now:
            lines.append(f'  {relative}: {describeSizes(before, now)}')
    lines.append(f'change: {describeNet(*comparison.totals())}')
    if not comparison.changed:
        lines.append('No source file differs from the base.')
    elif not comparison.code_changed:
        lines.append('The code is the same as at the base. The change is in comments, docstrings, strings and layout.')
    if comparison.grew():
        term = ' and the '.join(NET_TERMS[total] for total in comparison.grew())
        lines.append(
            f'The change has a positive {term}. Look for a simpler design, such as a shared function or a type. '
            f'NEVER change code only to lower the {term}. A change for the number alone is REWARD HACKING. When the '
            f'{term} stays above zero, give the reason for the positive {term} in the report.',
        )
    return lines


def describeSizes(before: ProseSize, now: ProseSize) -> str:
    return ', '.join(
        f'{label} {old:,} -> {new:,} ({describeChange(old, new)})'
        for label, old, new in zip(PROSE_MEASURES, before.counts(), now.counts(), strict=True)
    )


def describeNet(before: ProseSize, now: ProseSize) -> str:
    """Write the net LOC and the net word count of a change, with the sizes behind each.

    A file without doc comments, such as a Verilog file without `/**` comments, has 0 docstring words at the base and
    now, and the line leaves the docstring words out.
    """
    words_before = before.comment_words + before.docstring_words
    words_now = now.comment_words + now.docstring_words
    parts = [f'comment words {before.comment_words:,} -> {now.comment_words:,}']
    if before.docstring_words or now.docstring_words:
        parts.append(f'docstring words {before.docstring_words:,} -> {now.docstring_words:,}')
    return (
        f'net LOC {now.code_lines - before.code_lines:+,} (code lines {before.code_lines:,} -> {now.code_lines:,}), '
        f'net word count {words_now - words_before:+,} ({", ".join(parts)})'
    )


def describeChange(old: int, new: int) -> str:
    # a change under 1% reads better as a count, such as -18 code lines
    if old == 0 or abs(new - old) * 100 < old:
        return f'{new - old:+,}'
    return f'{round(100 * (new - old) / old):+d}%'


def writeComparison(comparison: ProseComparison, comparison_path: Path) -> None:
    """Write the measurements of verify.py --cleanup to a JSON file. The hooks of the nar plugin read the file.

    verify.py deletes the file before the run. When an earlier language of the run wrote the file, the record gets the
    sum of the languages.
    """
    before, now = comparison.totals()
    changed, code_changed = list(comparison.changed), list(comparison.code_changed)
    if comparison_path.is_file():
        earlier = json.loads(comparison_path.read_text(encoding='utf-8'))
        before = before.plus(ProseSize(*(earlier['before'][measure] for measure in PROSE_MEASURES)))
        now = now.plus(ProseSize(*(earlier['now'][measure] for measure in PROSE_MEASURES)))
        changed, code_changed = [*earlier['changed'], *changed], [*earlier['code_changed'], *code_changed]
    record = {
        'base': comparison.base,
        'base_name': comparison.base_name,
        'before': dict(zip(PROSE_MEASURES, before.counts(), strict=True)),
        'now': dict(zip(PROSE_MEASURES, now.counts(), strict=True)),
        'grew': listGrown(before, now),
        'changed': changed,
        'code_changed': code_changed,
        'missing': comparison.missing,
    }
    comparison_path.write_text(json.dumps(record, indent=1) + '\n', encoding='utf-8')


def listGrown(before: ProseSize, now: ProseSize) -> list[str]:
    """List the measures above the base: code lines, prose words, or both.

    The comment words and the docstring words count together as prose. A cut of a docstring that adds a comment of the
    same words isn't growth.
    """
    grown = []
    if now.code_lines > before.code_lines:
        grown.append('code lines')
    if now.comment_words + now.docstring_words > before.comment_words + before.docstring_words:
        grown.append('comment and docstring words')
    return grown


def writePagesComparison(base: CleanupBase, comparison_path: Path) -> None:
    """Write the record of a verify.py --cleanup run over pages only, without a source file. The record doesn't have
    `changed`, `code_changed` or `grew`, so listRefusals() of narrative_hooks.py doesn't return a refusal for the
    record. A record of the source files of an earlier language stays.
    """
    if comparison_path.is_file():
        return
    record: dict[str, object] = {'base': base.ref, 'base_name': base.name, 'sources': [], 'missing': base.missing}
    comparison_path.write_text(json.dumps(record, indent=1) + '\n', encoding='utf-8')


def checkTriage(triage_paths: Sequence[Path]) -> list[str]:
    """Check the form of each line of the triage files that verify.py --triage names.

    A line has four fields with a tab between them: the file and the line, `cut` or `keep`, the reason, and the fact.
    The reason of a keep starts with a kind of TRIAGE_KINDS. The reason of a cut has a name in backticks, a place of
    CUT_PLACES, or an item of the Never list of the comment rules. A blank line and a line that starts with `#` are
    skipped.

    Returns:
        A problem for each line with a fault, and for each file that can't be read, as `path:line: problem`.
    """
    # the kinds of Comment kinds, the items of `Write a docstring body only for these` of the docstring rules, a Raises:
    # entry, and the parts of a module docstring that NAR009 requires
    TRIAGE_KINDS = (
        'source',
        'fence',
        'decoding aid',
        'marker',
        'ordering',
        'unit',
        'nullability',
        'provenance',
        'failure case',
        'sample',
        'outside constraint',
        'caller guarantee',
        'raises',
        'module summary',
        'usage example',
    )
    CUT_PLACES = ('the name', 'the type', 'the next lines', 'the language', 'never')
    # matches:
    # `loom/store.py:12` and `loom/store.py:12-14`
    # rejects:
    # `loom/store.py`
    LOCATION = re.compile(r'^\S+:\d+(-\d+)?$')

    problems: list[str] = []
    for triage_path in triage_paths:
        try:
            text = triage_path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError) as exc:
            problems.append(f'{triage_path}:0: the triage file can not be read: {exc}')
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if not line.strip() or line.startswith('#'):
                continue
            fields = line.split('\t')
            place = f'{triage_path}:{number}'
            if len(fields) != 4 or not LOCATION.match(fields[0].strip()):
                problems.append(f'{place}: not four fields with a tab between them, the first one `file:line`')
                continue
            verdict, reason = fields[1].strip().lower(), fields[2].strip().lower()
            if verdict == 'keep' and not reason.startswith(TRIAGE_KINDS):
                problems.append(f'{place}: the reason of a keep starts with a kind ({", ".join(TRIAGE_KINDS)})')
            elif verdict == 'cut' and not (re.search(r'`[^`]+`', reason) or any(p in reason for p in CUT_PLACES)):
                problems.append(f'{place}: the reason of a cut names the place of the fact, or an item of Never')
            elif verdict not in ('cut', 'keep'):
                problems.append(f'{place}: the verdict is `cut` or `keep`, not `{fields[1].strip()}`')
    return problems


def plural(count: int, noun: str) -> str:
    return f'{count} {noun}' if count == 1 else f'{count} {noun}s'


def countWords(text: str, suffix: str) -> int:
    return sum(len(passage.text.split()) for passage in prose.textPassages(text, suffix))


def wordingFindings(prose_lines: list[tuple[int, str]], list_items: set[int], checked_file: Path) -> list[Finding]:
    """Flag seven kinds of wording that no comment, docstring, or published page needs.

    - NAR012: a decision id, unresolvable outside the repository where the id was recorded
    - NAR013: a dash or a semicolon joining clauses, outside backticked code
    - NAR014: reassurance words, listed in WORDING
    - NAR015: changelog wording about code that is gone
    - NAR016: a container verb on a subject that is not a container, listed in WORDING
    - NAR018: a possessive followed by `own`, listed in WORDING
    - NAR024: a contrast with `, not` or `not merely`, outside backticked code: `amounts are in cents, not dollars`.
      `, not only`, `, not yet`, `, not even`, `, not necessarily` and `, not always` are left out

    `used to` counts as changelog only after a pronoun subject. In `the key used to sort`, it means employed for. A bare
    `now` is not flagged. `now that X` and `until now` are common in correct prose. A dash after a list-item term is a
    separator, and doesn't join clauses. Pragmas, section dividers, and pasted usage lines (`$`, `>>>`) are skipped.

    Args:
        prose_lines: line number and text of each line of prose
        list_items: the lines that open a list item. A dash after the term is allowed on these lines
        checked_file: the file the lines come from

    Returns:
        One finding per rule and line.
    """
    WORDING = {
        # matches:
        # `Q08`  # noqa: NAR012
        # `R10-fence-form`  # noqa: NAR012
        # `R2b-B5`  # noqa: NAR012
        # `V-03`  # noqa: NAR012
        # rejects:
        # `Q8`
        'NAR012': re.compile(r'\b(?:Q\d{2}|R\d{1,2}[a-z]?-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*|V-\d\d)\b'),
        # matches:
        # `a -- b`  # noqa: NAR013
        # an em dash
        # rejects:
        # `a-b`
        # `--flag`
        'NAR013': re.compile(r'\s--\s|\u2014'),
        'NAR014': re.compile(r'\b(?:deliberately|on purpose|by design|intentionally)\b', re.IGNORECASE),
        'NAR015': re.compile(
            r'\b(?:no longer|any ?more|previously|this change|the old)\b'
            r'|\b(?:it|this|that|which|they|there)\s+used to\b',
            re.IGNORECASE,
        ),
        'NAR016': re.compile(r'\b(?:carr(?:y|ies|ied|ying)|hold(?:s|ing)?|held)\b', re.IGNORECASE),
        'NAR018': re.compile(r"\b(?:its|their|his|her|our|your|\w+'s) own\b", re.IGNORECASE),
    }

    # matches:
    # `a; b`
    # rejects:
    # `a;b`
    SEMICOLON = re.compile(r';(?:\s|$)')
    # matches:
    # `amounts are in cents, not dollars`
    # `where the contract is complex, not merely where the body is long`
    # rejects:
    # `not only the first file, not yet the second`
    CONTRAST = re.compile(r',\s+not\s+(?!only\b|yet\b|even\b|necessarily\b|always\b)|\bnot merely\b', re.IGNORECASE)
    findings: list[Finding] = []
    following = {number: text for number, text in prose_lines}
    for number, text in prose_lines:
        # A phrase such as `, not` can wrap onto the next line, so each pattern reads the line and the next line. A
        # match counts for the line where the match starts.
        joined = f'{text} {following.get(number + 1, "")}'
        for code, pattern in WORDING.items():
            if code == 'NAR013' and number in list_items:
                continue
            if (found := pattern.search(joined)) and found.start() < len(text):
                findings.append(Finding(checked_file, number, code, repr(' '.join(found.group(0).split()))))
        # a semicolon in backticked code is code. A list item doesn't get a semicolon exemption. Each backtick span
        # becomes spaces of the same length, so an offset in `masked` is an offset in `joined`
        masked = re.sub(r'`[^`]*`', lambda span: ' ' * len(span.group(0)), joined)
        if SEMICOLON.search(masked[: len(text)]):
            findings.append(Finding(checked_file, number, 'NAR013', repr(';')))
        if (found := CONTRAST.search(masked)) and found.start() < len(text):
            findings.append(Finding(checked_file, number, 'NAR024', repr(' '.join(found.group(0).split()))))

    return findings


def listPage(
    listed: list[str],
    first: int,
    *,
    unit: str,
    hint: str,
) -> list[str]:
    """Cut a review list to LIST_PAGE entries from entry `first`, counted from 1.

    Args:
        listed: Every entry of the list.
        first: The first entry to keep.
        unit: The entries in the plural, such as `sentences`, for the line on the entries left out.
        hint: The sentence on the command or the option for the entries left out.

    Returns:
        The entries, then a line with the number left out and the hint.
    """
    end = first - 1 + LIST_PAGE
    page = listed[first - 1 : end]
    if end < len(listed):
        page.append(f'... {len(listed) - end} left out of {len(listed)} {unit}. {hint}')
    return page


def readChangedLines(since: str, any_repo_path: Path, *patterns: str) -> ChangedLines:
    """List the lines that the diff against merge-base(HEAD, since) adds or changes in each page and in each file that
    `patterns` matches.

    For a hunk that only deletes lines, the line below the deleted lines is listed, so a finding on that line is
    reported under --since. Every line of an untracked file is listed.

    Raises:
        GitError: git fails, or `since` isn't a commit.
    """
    # matches:
    # `@@ -10,2 +12,3 @@ def readPlan(path):`
    # `@@ -4 +4 @@`
    HUNK = re.compile(r'^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@')
    repo_root = Path(runGit(['rev-parse', '--show-toplevel'], any_repo_path).strip())
    base = runGit(['merge-base', 'HEAD', since], repo_root).strip()
    patterns = (*patterns, *PAGE_PATTERNS)
    changed: ChangedLines = {}
    current: Path | None = None
    for diff_line in runGit(['diff', '-M', '--unified=0', base, '--', *patterns], repo_root).splitlines():
        if diff_line.startswith('+++ '):
            # git adds a tab after a name with a space
            new_name = diff_line.removeprefix('+++ ').rstrip('\t')
            current = None if new_name == '/dev/null' else (repo_root / new_name.removeprefix('b/')).resolve()
        elif current is not None and (hunk := HUNK.match(diff_line)):
            start, count = int(hunk['start']), int(hunk['count'] or '1')
            changed.setdefault(current, set()).update(range(start, start + count) if count else {start + 1})

    for untracked in listGitPaths(['ls-files', '--others', '--exclude-standard'], patterns, repo_root):
        untracked_path = (repo_root / untracked).resolve()
        try:
            line_count = len(untracked_path.read_text(encoding='utf-8', errors='replace').splitlines())
        except OSError:
            # a symbolic link can lack a target
            continue
        changed.setdefault(untracked_path, set()).update(range(1, line_count + 1))
    return changed


def pageSpans(page: Path) -> Spans:
    """Map each line of a page passage to every line of the same passage. Those lines count for --since.

    Returns:
        The lines of the passage, by line. Empty for a page that cannot be read.
    """
    try:
        passages = prose.readPassages(page)
    except (OSError, UnicodeDecodeError):
        return {}
    return {line: frozenset(passage.lines) for passage in passages for line in passage.lines}


def countEntries(listed: list[str]) -> int:
    """Count the entries of one review list, from the lines of --prose, --review or --pronouns.

    A list cut by listPage() ends with the count of every entry, and that count is returned. An indented line is the
    code under an entry, and doesn't count.
    """
    entries = [line for line in listed if line.strip() and not line[0].isspace() and line != '(none)']
    if entries and (cut := LEFT_OUT.match(entries[-1])):
        return int(cut['total'])
    return len(entries)


def findFiles(directory: Path, *patterns: str, skipped: frozenset[str] = frozenset()) -> list[Path]:
    """Find the files below a directory whose names match one of the globs. The walk doesn't enter a directory with a
    name of `skipped`, such as `build`. The names of `directory` and of the directories above are of no concern.

    A directory below with a `.git` entry is another checkout, such as the worktree of another branch in
    .claude/worktrees/, or a submodule. The files of another checkout are not the files of this one, so the walk does
    not enter another checkout.

    Returns:
        The matching files, sorted.
    """
    found: list[Path] = []
    for current, subdirectories, names in os.walk(directory):
        subdirectories[:] = [
            name for name in subdirectories if name not in skipped and not (Path(current) / name / '.git').exists()
        ]
        found.extend(
            Path(current) / name for name in names if any(fnmatch.fnmatch(name, pattern) for pattern in patterns)
        )
    return sorted(found)


def runGit(arguments: list[str], repo_path: Path) -> str:
    """Run one git command in the repository.

    Raises:
        GitError: git exits nonzero.
    """
    # by default, git writes a name with a letter outside ASCII as `caf\303\251.py`
    command = ['git', '-C', str(repo_path), '-c', 'core.quotePath=false', *arguments]
    result = subprocess.run(command, capture_output=True, encoding='utf-8', errors='replace', check=False)
    if result.returncode != 0:
        raise GitError(f'git {" ".join(arguments)} failed: {result.stderr.strip()}')
    return result.stdout


def listGitPaths(arguments: list[str], patterns: Sequence[str], repo_root: Path) -> list[str]:
    # the option -z ends each name with a NUL, because a name can have spaces
    return [name for name in runGit([*arguments, '-z', '--', *patterns], repo_root).split('\0') if name]


def inChange(changed_lines: set[int], spans: Spans, line: int) -> bool:
    return bool(spans.get(line, frozenset({line})) & changed_lines)


def changedLinesOf(changed: ChangedLines | None, checked_file: Path) -> set[int] | None:
    """Return the changed lines of a source file or a page under --since, or None without --since."""
    if changed is None:
        return None
    return changed.get(checked_file.resolve(), set())


def isPage(checked_file: Path) -> bool:
    return checked_file.suffix.lower() in prose.PROSE_SUFFIXES


### vocabulary #########################################################################


@dataclass(frozen=True)
class Finding:
    checked_file: Path
    line: int
    code: str
    detail: str

    def __str__(self) -> str:
        return f'{self.checked_file}:{self.line}: {self.code} {self.detail}'


class GitError(RuntimeError):
    pass


# the names of the measures of ProseSize in verify.py --cleanup and in cleanup.json. The order is the order of
# ProseSize.counts()
PROSE_MEASURES = ('code lines', 'comment words', 'docstring words')
# the term of the --cleanup line for each total of ProseComparison.grew()
NET_TERMS = {'code lines': 'net LOC', 'comment and docstring words': 'net word count of the comments and docstrings'}


@dataclass(frozen=True)
class ProseSize:
    code_lines: int
    comment_words: int
    # the words of the docstrings, and of the doc comments of a language without docstrings, such as a javadoc
    docstring_words: int

    def counts(self) -> tuple[int, int, int]:
        return self.code_lines, self.comment_words, self.docstring_words

    def plus(self, other: ProseSize) -> ProseSize:
        return ProseSize(
            self.code_lines + other.code_lines,
            self.comment_words + other.comment_words,
            self.docstring_words + other.docstring_words,
        )


@dataclass(frozen=True)
class CleanupBase:
    """The base of verify.py --cleanup: the snapshot of the cleanup, a commit, or HEAD."""

    # the tree id of the snapshot, a commit id, or a ref such as HEAD
    ref: str
    # `the snapshot`, HEAD, or the ref of --cleanup-base or --since, for the lines of --cleanup
    name: str
    # the repository root of the snapshot, or None for a commit
    repo: str | None
    # the cause of a missing snapshot, or None
    missing: str | None

    def within(self, repo_root: Path) -> CleanupBase:
        """Return this base, or HEAD when the snapshot is of another repository than `repo_root`."""
        if self.repo is None or Path(self.repo).resolve() == repo_root.resolve():
            return self
        missing = f'the snapshot of this session is of {self.repo}, and the files are in another repository'
        return CleanupBase('HEAD', 'HEAD', repo=None, missing=missing)


@dataclass(frozen=True)
class ProseComparison:
    # the id of a commit, or of the tree of a snapshot
    base: str
    # `the snapshot`, HEAD, the ref of --cleanup-base, or the ref of --since
    base_name: str
    # the size at the base and now. The key is the path of the file relative to the repository root
    sizes: dict[str, tuple[ProseSize, ProseSize]]
    # the files that differ from the base, such as a file with a changed comment
    changed: tuple[str, ...]
    # the files whose code differs from the base once comments, docstrings and layout are left out. For Python, the text
    # of each string is left out too
    code_changed: tuple[str, ...]
    # the cause of a missing snapshot, or None
    missing: str | None = None

    def totals(self) -> tuple[ProseSize, ProseSize]:
        empty = ProseSize(0, 0, 0)
        before, now = empty, empty
        for old, new in self.sizes.values():
            before, now = before.plus(old), now.plus(new)
        return before, now

    def grew(self) -> list[str]:
        return listGrown(*self.totals())


# the changed lines of each file, by resolved path
ChangedLines = dict[Path, set[int]]
# the lines that count for --since when a finding is on a line, by line
Spans = dict[int, frozenset[int]]
