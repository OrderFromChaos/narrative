r"""List the names of a package that share a word, and take a verdict for each word in a ledger.

The package is each file below the positional paths that matches a pattern of `codeprose.GIT_PATTERNS` of the skill.
When the run doesn't have a positional path, the package is the files of --files, or the directory of the run.
referents.py reads the declarations of each file through `codenames.listDeclarations()` of the skill, and the docstring
of codenames.py has the kinds of declaration of the language. Each declaration has the declared type, the parameter
types and the return type of the name, when the language has them. A method of a supertype, such as a method with the
annotation `@Override` in Java, has the mark `override` after the place of the name.

The words of a name are the parts between the capitals and the underscores, in lowercase: `getSpawnMode` has `get`,
`spawn` and `mode`. A first word on ACCESSOR_PREFIXES is left out, so the words of `getSpawnMode` are `spawn` and
`mode`. A plural word counts as the singular: `modes` has the word `mode`. A word with `ed` or `ing` counts as the stem
when the stem is a word of the package: `marked` and `marking` count as `mark`.

The words come from one of three options:
- --files PATH...: the names in the named files, and in the files below the named folders
- --since REF: the names on the lines that the diff against merge-base(HEAD, REF) adds or changes
- --name NAME...: one or more proposed names

When the run has --files or --since, the words to judge are the words with a second name in the package, other than a
word whose names in the files of the scope are all `override` names. The words without a second name are on one line.
Each run prints the next BATCH_SIZE words without a verdict in the ledger judged-words.md. For each word, the run prints
the names of the package with the word, the rows of the word in the table of --table, each name without a row in the
table, and a row of the ledger to copy. The ledger is a Markdown table `| Word | Key | Verdict | Reason |` in the folder
of --table. The key is the first 8 hex digits of the SHA-1 of the sorted names and signatures of the word in the
package. A new name with the word changes the key. After a change of the key, a verdict `one` or `skip` still counts
when the table has a row for each name of the word, and a verdict `multiple` doesn't count. A verdict is `one` or
`multiple` for a word with a row in the table for each name of the word, or `skip` with a reason that starts with
`outside`. The last line is `judged J of M words: A one, B multiple, C skip`.

The table of --table is a Markdown table `| Word | Name | Type | Quantity | Example |`. When the run has --name,
referents.py prints the words of each NAME, and then one page of BATCH_SIZE words. The page has each word of the names
once. For a word with a verdict that counts in the ledger, the page has the verdict and the rows of the word in the
table. The table has a row for each name of such a word, so the page leaves out the names. For any other word, the page
has the names of the package with the word, and the rows of the word. Pass `--page N` for page `N`. When the run has
`--open`, the pages have only the words without a verdict that counts, and a line before the pages has the words with a
verdict. --proposed names a second table with the rows of the proposed names of one agent, such as a hunt, so two agents
don't write the rows of their proposals to one table. Each row of that table has the mark `(proposed)` on the page.

The page and the batch have one line for each type and quantity of the rows of a word, with the names and the distinct
examples of those rows. The reader judges from the lines whether the word has one definition or multiple definitions. A
row of a table or of the ledger that can't be read is a finding, such as a row with a wrong number of cells, or a ledger
row with a verdict other than one, multiple and skip.

verify.py runs referents.py with the interpreter of the lint venv, because the codenames.py of a language can import a
module of the venv, such as tree-sitter for Java.

Usage:
    $ python referents.py src/main/java --files src/main/java/com/example/scan --table .narrative_cache/words.md
    $ python referents.py src/main/java --since origin/main --table .narrative_cache/words.md
    $ python referents.py src/ --name columnSpawnModes spawnMarks --table .narrative_cache/words.md
    $ python referents.py src/ --name columnSpawnModes spawnMarks --open --table .narrative_cache/words.md
    $ python referents.py src/ --name columnSpawnModes --table .narrative_cache/words.md \
          --proposed .narrative_cache/proposed-a.md

Exit codes:
    0  each word has a verdict, and each row of the table and of the ledger can be read
    1  a word doesn't have a verdict, or a row of the table or of the ledger can't be read
    2  not one of --files, --since and --name, --proposed without --name, a path that isn't a file or a folder, no
       source file of the language below the paths, a file that doesn't parse, a git failure for --since, or a page
       past the last page of --name
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import codenames
import codeprose
from refactors import Declaration, ParseError
from wording import ChangedLines, GitError, readChangedLines


# the first word of an accessor or a predicate, such as `get` in `getWidth` and `is` in `isEmpty`
ACCESSOR_PREFIXES = frozenset({'get', 'set', 'is', 'has'})
# the fewest letters of a stem that a word with `ed` or `ing` counts as, so that `string` doesn't count as `str`
MIN_STEM_LETTERS = 4
SKIPPED = frozenset(
    {
        '.git',
        'build',
        'dist',
        'out',
        'node_modules',
        'vendor',
        'third_party',
        '.narrative_cache',
        '.venv',
        'venv',
        '.lintenv',
        '__pycache__',
    },
)
# matches each word of a name: `NBT` and `Tag` in `readNBTTag`, `mode` in `glMode`, `GL` in `GL_QUADS`
WORD = re.compile(r'[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+')
# the words of one run with --files or --since
BATCH_SIZE = 40
TABLE_COLUMNS = ('word', 'name', 'type', 'quantity', 'example')
LEDGER_NAME = 'judged-words.md'
LEDGER_COLUMNS = ('word', 'key', 'verdict', 'reason')
# the first word of the reason of a `skip`
SKIP_KIND = 'outside'
# the hex digits of the SHA-1 in the key of a word
KEY_LENGTH = 8
# the text of an empty cell in the review list
EMPTY_CELL = '(empty)'
PAGE_HEADING = '--- page {page} of {pages}: {shown} of the {words} words of the names. One definition or multiple? ---'
SCOPE_MESSAGE = (
    'the words come from one of --files PATH..., --since REF and --name NAME.... In a cleanup, pass the files of the '
    'cleanup to --files'
)
EXIT_SUCCESS = 0
EXIT_FINDINGS = 1
EXIT_NO_INPUT = 2


def main() -> int:
    """List the words of the scope or of one proposed name, and the names of the package with each word."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        'paths',
        nargs='*',
        type=Path,
        help='the package (default: the files of --files, or the directory of the run)',
    )
    parser.add_argument('--files', nargs='+', type=Path, help='judge the words of the names in these files')
    parser.add_argument(
        '--since',
        help='judge the words of the names on the lines changed since merge-base(HEAD, SINCE)',
    )
    parser.add_argument('--name', nargs='+', help='list the words of these proposed names')
    parser.add_argument('--page', type=int, default=1, help='with --name, print this page of the words')
    parser.add_argument(
        '--open',
        action='store_true',
        help='with --name, print only the words without a verdict. --files and --since print only those words',
    )
    parser.add_argument('--table', type=Path, help='the words.md table. The ledger judged-words.md is in its folder')
    parser.add_argument('--proposed', type=Path, help='with --name, the table of the rows of the proposed names')
    args = parser.parse_args()

    if [args.files, args.since, args.name].count(None) != 2:
        print(f'referents.py: {SCOPE_MESSAGE}', file=sys.stderr)
        return EXIT_NO_INPUT
    if args.proposed is not None and not args.name:
        print('referents.py: --proposed goes with --name', file=sys.stderr)
        return EXIT_NO_INPUT
    package = args.paths or args.files or [Path()]
    if missing := [path for path in [*package, *(args.files or [])] if not path.exists()]:
        named = ', '.join(map(str, missing))
        message = f'no file or folder at {named}. For the words of a proposed name, pass --name {missing[0]}'
        print(f'referents.py: {message}', file=sys.stderr)
        return EXIT_NO_INPUT

    patterns = ', '.join(codeprose.GIT_PATTERNS)
    files = discoverFiles([*package, *(args.files or [])])
    if not files:
        named = ' '.join(map(str, package))
        print(f'referents.py: no {patterns} file below {named}', file=sys.stderr)
        return EXIT_NO_INPUT
    # the files of --files, or the changed lines of --since. A run with --name has neither
    scope: set[Path] = set()
    changed: ChangedLines = {}
    if args.files:
        scope = set(discoverFiles(args.files))
        if not scope:
            named = ' '.join(map(str, args.files))
            print(f'referents.py: no {patterns} file below {named}', file=sys.stderr)
            return EXIT_NO_INPUT
    elif args.since:
        try:
            changed = readChangedLines(args.since, Path.cwd(), *codeprose.GIT_PATTERNS)
        except GitError as exc:
            print(f'referents.py: {exc}', file=sys.stderr)
            return EXIT_NO_INPUT

    declarations: list[Declaration] = []
    scoped: list[Declaration] = []
    for path in files:
        try:
            read = codenames.listDeclarations(path.read_text(encoding='utf-8', errors='replace'), path.suffix)
        except ParseError as exc:
            print(f'referents.py: {path}:{exc}', file=sys.stderr)
            return EXIT_NO_INPUT
        declarations.extend(read)
        scoped.extend(item for item in read if path in scope or item.line in changed.get(path, set()))
    # the words of --name too, so that `marked` of a proposed name counts as `mark` of the package
    names = [*(declaration.name for declaration in declarations), *(args.name or [])]
    folds = foldWords({word for name in names for word in splitWords(name)})
    index: dict[str, list[Declaration]] = defaultdict(list)
    for declaration in declarations:
        for word in wordsOf(declaration.name, folds):
            index[word].append(declaration)

    table = readWordTable(args.table, folds, proposed=False)
    if args.name:
        proposed = readWordTable(args.proposed, folds, proposed=True)
        return listProposed(args.name, args.page, folds, index, [table, proposed], open_only=args.open)
    print(f'{len(files)} files, {len(declarations)} declarations, {len(scoped)} declarations in the scope')
    return judgeWords(scoped, folds, index, table)


def readWordTable(raw_path: Path | None, folds: dict[str, str], *, proposed: bool) -> WordTable:
    """Read the rows of a words.md table, or return a table without a path and rows for a missing option."""
    if raw_path is None:
        return WordTable(None, ())
    path = shortPath(raw_path)
    return WordTable(path, tuple(readTable(path, folds, proposed=proposed)) if path.is_file() else ())


def shortPath(path: Path) -> Path:
    """Return `path` below the directory of the run, such as .narrative_cache/words.md, or the absolute path."""
    absolute = path.absolute()
    return absolute.relative_to(Path.cwd()) if absolute.is_relative_to(Path.cwd()) else absolute


def discoverFiles(paths: list[Path]) -> list[Path]:
    """Return each named source file of the language, and each source file of the language below a named directory."""
    found: set[Path] = set()
    for path in paths:
        if path.is_file() and any(path.match(pattern) for pattern in codeprose.GIT_PATTERNS):
            found.add(path.resolve())
        elif path.is_dir():
            for pattern in codeprose.GIT_PATTERNS:
                found.update(
                    candidate.resolve()
                    for candidate in path.rglob(pattern)
                    if not SKIPPED.intersection(candidate.relative_to(path).parts)
                )
    return sorted(found)


def splitWords(name: str) -> list[str]:
    """Split `name` at each capital and underscore, and leave out a first word on ACCESSOR_PREFIXES.

    Each word is in lowercase and singular.
    """
    words = [singular(word.lower()) for word in WORD.findall(name)]
    return words[1:] if words and words[0] in ACCESSOR_PREFIXES else words


def foldWord(word: str, folds: dict[str, str]) -> str:
    """Return the singular of `word` in lowercase, or the stem of `folds` for a word with a stem."""
    single = singular(word.lower())
    return folds.get(single, single)


def wordsOf(name: str, folds: dict[str, str]) -> list[str]:
    return [folds.get(word, word) for word in splitWords(name)]


def foldWords(words: set[str]) -> dict[str, str]:
    """Return the stem of each word with `ed` or `ing` whose stem is a word of `words` too, such as `mark` for `marked`
    and `move` for `moving`."""
    folds: dict[str, str] = {}
    for word in words:
        for suffix in ('ed', 'ing'):
            if not word.endswith(suffix):
                continue
            base = word.removesuffix(suffix)
            # `mark` for `marked`, `move` for `moved`, and `stop` for `stopped`
            stems = [base, base + 'e', *([base[:-1]] if base[-1:] == base[-2:-1] else [])]
            if found := [stem for stem in stems if len(stem) >= MIN_STEM_LETTERS and stem in words]:
                folds[word] = found[0]
    return folds


def singular(word: str) -> str:
    """Return the singular of a plural word, and any other word unchanged.

    A word of 3 letters or fewer and a word that ends in `ss`, `us`, `is` or `as` isn't a plural, such as `pos`,
    `class`, `status`, `axis` and `alias`.
    """
    if len(word) <= 3 or word.endswith(('ss', 'us', 'is', 'as')) or not word.endswith('s'):
        return word
    if word.endswith('ies'):
        return word[:-3] + 'y'
    if word.endswith(('xes', 'ches', 'shes', 'sses', 'zes')):
        return word[:-2]
    return word[:-1]


def listProposed(
    names: list[str],
    page: int,
    folds: dict[str, str],
    index: dict[str, list[Declaration]],
    tables: list[WordTable],
    *,
    open_only: bool,
) -> int:
    """Print the words of each of `names` on page 1, and then page `page` of the words. The page has each word once.

    The first of `tables` is words.md, and the ledger is in the folder of words.md. When `open_only` is True, the pages
    leave out each word with a verdict that counts.
    """
    words_of = {name: wordsOf(name, folds) for name in names}
    words = list(dict.fromkeys(word for name_words in words_of.values() for word in name_words))
    by_word = rowsByWord([row for table in tables for row in table.rows])
    table = tables[0].path
    ledger = table.parent / LEDGER_NAME if table is not None else None
    ledger_rows = readLedger(ledger, folds) if ledger is not None and ledger.is_file() else []
    # a verdict counts only for a word with a second name, so a word with one name doesn't get a key
    keys: dict[str, str] = {}
    for word in words:
        groups = groupNames(index[word])
        if len({key.name for key in groups}) > 1:
            keys[word] = wordKey(groups)
    verdicts = countVerdicts(keys, index, by_word, ledger_rows).verdicts
    judged = [word for word in words if word in verdicts] if open_only else []
    words = [word for word in words if word not in judged]

    pages = max(1, -(-len(words) // BATCH_SIZE))
    if not 1 <= page <= pages:
        print(f'referents.py: --page {page}, and the words of the names fill {pages} pages', file=sys.stderr)
        return EXIT_NO_INPUT
    if page == 1:
        for name, name_words in words_of.items():
            print(f'words of {name}: {", ".join(name_words) or "none after the prefix"}')
        if judged:
            print(f'\nwords with a verdict in {LEDGER_NAME}, left out by --open: {", ".join(judged)}')

    for missing in [table.path for table in tables if table.path is not None and not table.path.is_file()]:
        print(f'\nno table at {missing}')
    shown = words[(page - 1) * BATCH_SIZE : page * BATCH_SIZE]
    print('\n' + PAGE_HEADING.format(page=page, pages=pages, shown=len(shown), words=len(words)))
    for word in shown:
        if word in verdicts:
            print(f'\n{word}: verdict {verdicts[word].value} in {LEDGER_NAME}, and words.md has a row for each name')
        elif groups := groupNames(index[word]):
            print(*describeNames(word, groups), sep='\n')
        else:
            print(f'\n{word}: no name of the package has the word')
        print(*(rowLines(by_word[word]) if by_word[word] else ['  no row in words.md']), sep='\n')
    if page < pages:
        print(f'\nnext page: the same command with --page {page + 1}')
    broken = sum(printBroken(table.path, table.rows) for table in tables) + printBroken(ledger, ledger_rows)
    return EXIT_FINDINGS if broken else EXIT_SUCCESS


def judgeWords(
    scoped: list[Declaration],
    folds: dict[str, str],
    index: dict[str, list[Declaration]],
    words_table: WordTable,
) -> int:
    """Print the next BATCH_SIZE words of the scope without a verdict in the ledger, and the count of verdicts."""
    scope_index: dict[str, list[Declaration]] = defaultdict(list)
    for declaration in scoped:
        for word in wordsOf(declaration.name, folds):
            scope_index[word].append(declaration)
    alone: list[str] = []
    overridden: list[str] = []
    keys: dict[str, str] = {}
    for word in sorted(scope_index):
        groups = groupNames(index[word])
        if len({key.name for key in groups}) < 2:
            alone.append(word)
        elif all(item.override for item in scope_index[word]):
            overridden.append(word)
        else:
            keys[word] = wordKey(groups)
    if alone:
        print(f'\nwords without a second name: {", ".join(alone)}')
    if overridden:
        print(f'\nwords of override names only: {", ".join(overridden)}')

    by_word = rowsByWord(words_table.rows)
    table = words_table.path
    ledger = table.parent / LEDGER_NAME if table is not None else None
    ledger_rows = readLedger(ledger, folds) if ledger is not None and ledger.is_file() else []
    counted = countVerdicts(keys, index, by_word, ledger_rows)
    verdicts, notes = counted.verdicts, counted.notes
    broken = printBroken(table, words_table.rows) + printBroken(ledger, ledger_rows)
    if open_notes := [note for word, note in notes.items() if word not in verdicts]:
        print(f'\n{ledger}: {len(open_notes)} rows without a verdict that counts')
        print(*(f'  {note}' for note in open_notes), sep='\n')

    unjudged = [word for word in keys if word not in verdicts]
    if unjudged:
        where = ledger if ledger is not None else LEDGER_NAME
        shown = min(len(unjudged), BATCH_SIZE)
        print(f'\n--- the next {shown} of {len(unjudged)} words without a verdict in {where} ---')
        print(f'Copy the row of each word to {where}, under the header | Word | Key | Verdict | Reason |')
    for word in unjudged[:BATCH_SIZE]:
        print(*describeNames(word, groupNames(index[word])), sep='\n')
        print(*(rowLines(by_word[word]) if by_word[word] else ['  no row in words.md']), sep='\n')
        if by_word[word] and (missing := namesWithoutRow(index[word], by_word[word])):
            print(f"  words.md doesn't have a row for these names: {', '.join(missing)}")
        print(f'  | {word} | {keys[word]} |  |  |')

    counts = ', '.join(f'{list(verdicts.values()).count(verdict)} {verdict.value}' for verdict in Verdict)
    print(f'\njudged {len(verdicts)} of {len(keys)} words: {counts}')
    return EXIT_FINDINGS if unjudged or broken else EXIT_SUCCESS


def countVerdicts(
    keys: dict[str, str],
    index: dict[str, list[Declaration]],
    by_word: dict[str, list[TableRow]],
    ledger_rows: list[LedgerRow | BrokenRow],
) -> CountedVerdicts:
    """Return the verdict of each word of `keys` with a ledger row that counts, and a note on each row that doesn't.

    A row counts when verdictProblem() returns an empty text, and the row has the key of the names now. A row with the
    verdict `one` or `skip` and an old key counts too when the table has a row for each name of the word.
    """
    verdicts: dict[str, Verdict] = {}
    notes: dict[str, str] = {}
    for row in ledger_rows:
        if not (isinstance(row, LedgerRow) and row.word in keys):
            continue
        missing = namesWithoutRow(index[row.word], by_word[row.word])
        if row.key != keys[row.word] and (row.verdict not in RENAME_KEPT_VERDICTS or missing):
            changed = f'the names of {row.word} changed since key {row.key}'
            notes[row.word] = f'line {row.line}: {changed}, so the word is open again'
        elif problem := verdictProblem(row, missing):
            notes[row.word] = f'line {row.line}: {problem}'
        else:
            verdicts[row.word] = row.verdict
    return CountedVerdicts(verdicts, notes)


def groupNames(declarations: list[Declaration]) -> dict[NameType, list[Declaration]]:
    """Group the declarations of a word by the name and the signature."""
    groups: dict[NameType, list[Declaration]] = defaultdict(list)
    for declaration in declarations:
        groups[NameType(declaration.name, declaration.signature())].append(declaration)
    return groups


def wordKey(groups: dict[NameType, list[Declaration]]) -> str:
    """Return the first KEY_LENGTH hex digits of the SHA-1 of the sorted names and signatures of a word."""
    text = '\n'.join(f'{key.name} {key.signature}' for key in sorted(groups))
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()[:KEY_LENGTH]


def verdictProblem(row: LedgerRow, names_without_row: list[str]) -> str:
    """Return why the verdict of a ledger row doesn't count, or an empty text for a verdict that counts."""
    if row.verdict != Verdict.SKIP and names_without_row:
        missing = ', '.join(names_without_row)
        verdict = row.verdict.value
        return f"{row.word} has the verdict {verdict}, and words.md doesn't have a row for these names: {missing}"
    if row.verdict == Verdict.SKIP and not row.reason.lower().startswith(SKIP_KIND):
        return f'{row.word} has the verdict skip, and the reason of a skip starts with {SKIP_KIND}'
    return ''


def namesWithoutRow(declarations: list[Declaration], rows: list[TableRow]) -> list[str]:
    """Return each name of `declarations` that isn't in the Name cell of a row of `rows`."""
    named = {token for row in rows for token in re.findall(r'\w+', row.name)}
    return sorted({declaration.name for declaration in declarations} - named)


def describeNames(word: str, groups: dict[NameType, list[Declaration]]) -> Iterator[str]:
    """Yield the word, and then one line for each name and signature with each place of the name."""
    yield f'\n{word}'
    for key, group in sorted(groups.items()):
        shown = '; '.join(sorted({declaration.place() for declaration in group}))
        yield f'  {key.name}  {key.signature}  {shown}'


def rowsByWord(rows: Iterable[TableRow | BrokenRow]) -> dict[str, list[TableRow]]:
    """Group the rows of the table that can be read by the word."""
    by_word: dict[str, list[TableRow]] = defaultdict(list)
    for row in rows:
        if isinstance(row, TableRow):
            by_word[row.word].append(row)
    return by_word


def printBroken(path: Path | None, rows: Iterable[object]) -> int:
    """Print each row of `path` that can't be read, and return the number of such rows."""
    broken = [row for row in rows if isinstance(row, BrokenRow)]
    if broken:
        print(f"\n{path}: {len(broken)} rows that can't be read")
        print(*(f'  line {row.line}: {row.problem}' for row in broken), sep='\n')
    return len(broken)


def rowLines(rows: list[TableRow]) -> Iterator[str]:
    """Yield one line for each type and quantity of `rows`, with the names and the distinct examples of those rows."""
    definitions: dict[Definition, list[TableRow]] = defaultdict(list)
    for row in rows:
        definitions[Definition(row.type, row.quantity)].append(row)
    for definition, group in definitions.items():
        names = '; '.join(f'{row.name} (proposed)' if row.proposed else row.name for row in group)
        examples = '; '.join(dict.fromkeys(row.example for row in group if row.example))
        yield f'  {definition.type} | {definition.quantity or EMPTY_CELL} | {names} | {examples}'


def readTable(path: Path, folds: dict[str, str], *, proposed: bool) -> list[TableRow | BrokenRow]:
    """Read the rows of the words.md table in `path`."""
    rows: list[TableRow | BrokenRow] = []
    for number, cells in readCells(path, TABLE_COLUMNS):
        if len(cells) != len(TABLE_COLUMNS):
            rows.append(BrokenRow(number, f'{len(cells)} cells, and a row has {len(TABLE_COLUMNS)}'))
            continue
        word, name, declared, quantity, example = cells
        rows.append(
            TableRow(
                line=number,
                word=foldWord(word.strip('` '), folds),
                name=name,
                type=declared,
                quantity=quantity,
                example=example,
                proposed=proposed,
            ),
        )
    return rows


def readLedger(path: Path, folds: dict[str, str]) -> list[LedgerRow | BrokenRow]:
    """Read the rows of the ledger judged-words.md in `path`."""
    rows: list[LedgerRow | BrokenRow] = []
    verdict_of_value = {verdict.value: verdict for verdict in Verdict}
    for number, cells in readCells(path, LEDGER_COLUMNS):
        if len(cells) != len(LEDGER_COLUMNS):
            rows.append(BrokenRow(number, f'{len(cells)} cells, and a row has {len(LEDGER_COLUMNS)}'))
            continue
        word, key, raw_verdict, reason = (cell.strip('` ') for cell in cells)
        if (verdict := verdict_of_value.get(raw_verdict.lower())) is None:
            problem = f'{word} has the verdict `{raw_verdict}`, and a verdict is one, multiple or skip'
            rows.append(BrokenRow(number, problem))
            continue
        rows.append(LedgerRow(line=number, word=foldWord(word, folds), key=key, verdict=verdict, reason=reason))
    return rows


def readCells(path: Path, columns: tuple[str, ...]) -> Iterator[tuple[int, list[str]]]:
    """Yield the line number and the cells of each row of the Markdown table in `path`, other than the header row and
    the separator row."""
    for number, raw_line in enumerate(path.read_text(encoding='utf-8').splitlines(), start=1):
        line = raw_line.strip()
        if not line.startswith('|'):
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if all(set(cell) <= set('-: ') for cell in cells) or [cell.lower() for cell in cells] == list(columns):
            continue
        yield number, cells


class Verdict(Enum):
    ONE = 'one'
    MULTIPLE = 'multiple'
    SKIP = 'skip'


# Before an agent adds or renames a name, the rules of nar:core require the agent to check each word of the new name for
# a second definition. So a word with the verdict `one` or `skip` stays `one` or `skip` after a rename, and a rename in
# a cleanup can split a `multiple` word into words of one definition. When a rule change drops the check of the words of
# a new name, take `ONE` and `SKIP` out of this set, so each word is open again after a rename.
RENAME_KEPT_VERDICTS = frozenset({Verdict.ONE, Verdict.SKIP})


@dataclass(frozen=True, order=True)
class NameType:
    name: str
    signature: str


@dataclass(frozen=True)
class TableRow:
    line: int
    word: str
    name: str
    type: str
    quantity: str
    example: str
    # the row is in the table of --proposed
    proposed: bool


@dataclass(frozen=True)
class Definition:
    type: str
    quantity: str


@dataclass(frozen=True)
class WordTable:
    # None when the run doesn't have the option of the table
    path: Path | None
    rows: tuple[TableRow | BrokenRow, ...]


@dataclass(frozen=True)
class LedgerRow:
    line: int
    word: str
    key: str
    verdict: Verdict
    reason: str


@dataclass(frozen=True)
class BrokenRow:
    line: int
    problem: str


@dataclass(frozen=True)
class CountedVerdicts:
    # the verdict of each word with a ledger row that counts
    verdicts: Mapping[str, Verdict]
    # the reason of each word whose ledger row doesn't count
    notes: Mapping[str, str]


if __name__ == '__main__':
    sys.exit(main())
