"""Import real PR bodies as silver `pr-body` units, from the list in tests/eval/sources/pr_candidates.tsv.

The list has one PR per row, tab-separated, with a header row:

    url                                                          slot  verdict  note
    https://github.com/GTNewHorizons/GT5-Unofficial/pull/3508    T5    keep     flaw: the break is in the last paragraph

A slot is a type of tests/benchmark/PR_GOLD_CANDIDATES.md, `contrast` for a bad example, or `undecided`. The verdict is
`keep`, `rewrite`, or `none` for a unit with no label. Such a unit waits in the queue of label.py. A pick with a flaw is
a keep, with the flaw in the note.

Each PR is one unit: the title, a blank line, then the body. The unit has no context, and the PR URL is the unit's ref.
The label is silver, by `agent`. The answer of `gh pr view` for each PR is saved under raw/ next to the unit file, and a
later run reads the saved answer unless --refresh is given. The units go to the private store, because the bodies are
text of other projects.

Usage:
    $ uv run tests/eval/import_pr.py
    $ uv run tests/eval/import_pr.py --refresh

Exit codes:
    0  every PR was read and the units were written
    2  the list is malformed, or a PR could not be fetched. No unit file is written
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from schema import (
    EVAL_DIR,
    PRIVATE_DIR,
    ContextLevel,
    Kind,
    Label,
    Language,
    Origin,
    Tier,
    Unit,
    Verdict,
    makeUnitId,
    splitOf,
    writeUnits,
)


SOURCE_LIST_PATH = EVAL_DIR / 'sources' / 'pr_candidates.tsv'
UNIT_PATH = PRIVATE_DIR / 'pr' / 'pr_bodies.jsonl'
RAW_DIR = PRIVATE_DIR / 'pr' / 'raw'
DATASET = 'pr-candidates'
# the verdicts of the source list were set on this date
LABEL_DATE = '2026-11-15'
SOURCE_HEADER = ('url', 'slot', 'verdict', 'note')
ROW_VERDICTS = {'keep': Verdict.KEEP, 'rewrite': Verdict.REWRITE, 'none': None}
GH_FIELDS = 'title,body,author,createdAt,state,mergedBy,url'
# matches:
# `https://github.com/GTNewHorizons/GT5-Unofficial/pull/3508`
# rejects:
# `https://github.com/GTNewHorizons/GT5-Unofficial/issues/3508`
PR_URL = re.compile(r'https://github\.com/(?P<owner>[\w.-]+)/(?P<repo>[\w.-]+)/pull/(?P<number>\d+)')
EXIT_SUCCESS = 0
EXIT_UNUSABLE = 2


def main() -> int:
    """Read the source list, read or fetch each PR, and write one unit per PR.

    Returns:
        The exit code of the module docstring.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--sources', type=Path, default=SOURCE_LIST_PATH)
    parser.add_argument('--out', type=Path, default=UNIT_PATH)
    parser.add_argument('--raw-dir', type=Path, default=RAW_DIR)
    parser.add_argument('--refresh', action='store_true', help='fetch every PR again, over the saved answers')
    arguments = parser.parse_args()

    try:
        rows = readSourceList(arguments.sources)
    except (OSError, SourceListError) as exc:
        print(f'import_pr.py: {exc}', file=sys.stderr)
        return EXIT_UNUSABLE
    gh_path = shutil.which('gh')
    if gh_path is None:
        print('import_pr.py: no gh on PATH. Install the GitHub CLI and run `gh auth login`', file=sys.stderr)
        return EXIT_UNUSABLE

    units = []
    failures = []
    for row in rows:
        try:
            pull_request = readPullRequest(row, arguments.raw_dir, gh_path=Path(gh_path), refresh=arguments.refresh)
        except FetchError as exc:
            failures.append(str(exc))
            continue
        units.append(buildUnit(row, pull_request))
    if failures:
        print(f'import_pr.py: {len(failures)} of {len(rows)} PRs could not be read', file=sys.stderr)
        for failure in failures:
            print(f'  {failure}', file=sys.stderr)
        return EXIT_UNUSABLE

    writeUnits(arguments.out, units)
    verdicts = Counter(row.verdict.value if row.verdict else 'none' for row in rows)
    slots = Counter(row.slot for row in rows)
    print(f'{len(units)} units written to {arguments.out}')
    print('verdicts: ' + ', '.join(f'{verdict} {count}' for verdict, count in sorted(verdicts.items())))
    print('slots: ' + ', '.join(f'{slot} {count}' for slot, count in sorted(slots.items())))
    return EXIT_SUCCESS


def readSourceList(source_list_path: Path) -> list[SourceRow]:
    """Parse the source list.

    Raises:
        SourceListError: The header, a URL or a verdict is malformed, or a URL appears twice.
    """
    with source_list_path.open(encoding='utf-8', newline='') as source_file:
        records = list(csv.reader(source_file, delimiter='\t', quoting=csv.QUOTE_NONE))
    if not records or tuple(records[0]) != SOURCE_HEADER:
        raise SourceListError(f'{source_list_path}:1: bad header (expected {", ".join(SOURCE_HEADER)}, tab-separated)')

    rows = []
    seen = set()
    for number, record in enumerate(records[1:], start=2):
        where = f'{source_list_path}:{number}'
        if len(record) != len(SOURCE_HEADER):
            raise SourceListError(f'{where}: {len(record)} fields (expected {len(SOURCE_HEADER)})')
        raw_url, slot, raw_verdict, note = record
        if (match := PR_URL.fullmatch(raw_url)) is None:
            raise SourceListError(f'{where}: bad URL {raw_url!r} (expected "https://github.com/owner/repo/pull/12")')
        if raw_verdict not in ROW_VERDICTS:
            raise SourceListError(f'{where}: bad verdict {raw_verdict!r} (expected one of {", ".join(ROW_VERDICTS)})')
        if raw_url in seen:
            raise SourceListError(f'{where}: {raw_url} is listed twice')
        seen.add(raw_url)
        rows.append(
            SourceRow(
                url=raw_url,
                owner=match['owner'],
                repo=match['repo'],
                number=int(match['number']),
                slot=slot,
                verdict=ROW_VERDICTS[raw_verdict],
                note=note,
            ),
        )
    return rows


def readPullRequest(row: SourceRow, raw_dir: Path, *, gh_path: Path, refresh: bool) -> PullRequest:
    """Read the PR from the saved answer of `gh pr view`, or fetch and save the answer first.

    Raises:
        FetchError: gh failed, or the answer is not the JSON object that gh writes.
    """
    raw_path = raw_dir / f'{row.owner}_{row.repo}_{row.number}.json'
    if refresh or not raw_path.is_file():
        command = [str(gh_path), 'pr', 'view', row.url, '--json', GH_FIELDS]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise FetchError(f'{row.url}: gh exited {result.returncode}: {result.stderr.strip()}')
        raw_dir.mkdir(parents=True, exist_ok=True)
        raw_path.write_text(result.stdout, encoding='utf-8')

    try:
        answer = json.loads(raw_path.read_text(encoding='utf-8'))
        return PullRequest(
            title=answer['title'],
            body=answer['body'],
            author=answer['author']['login'],
            raw_created_at=answer['createdAt'],
            state=answer['state'],
        )
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise FetchError(f'{raw_path}: not an answer of gh pr view --json {GH_FIELDS}: {exc!r}') from exc


def buildUnit(row: SourceRow, pull_request: PullRequest) -> Unit:
    """Make the unit of one PR: the title and the body, with a silver label unless the verdict is `none`.

    The note of the label is the slot, the author, the date opened, the state, then the note of the row:
    `T5. Ruling-0, opened 2024-11-17, merged. flaw: the break is in the last paragraph`.
    """
    # a body typed in the browser has \r\n line ends in the answer of gh
    body = pull_request.body.replace('\r\n', '\n').strip()
    text = f'{pull_request.title}\n\n{body}' if body else pull_request.title
    group = f'{row.owner}/{row.repo}#{row.number}'
    facts = [
        row.slot,
        f'{pull_request.author}, opened {pull_request.raw_created_at[:10]}, {pull_request.state.lower()}',
    ]
    note = '. '.join([*facts, row.note] if row.note else facts)
    labels = (
        ()
        if row.verdict is None
        else (
            Label(
                verdict=row.verdict,
                rules=(),
                rewrite=None,
                labeller='agent',
                tier=Tier.SILVER,
                date=LABEL_DATE,
                note=note,
            ),
        )
    )
    return Unit(
        id=makeUnitId(text, row.url),
        text=text,
        context='',
        focus_line=None,
        context_level=ContextLevel.NONE,
        language=Language.MARKDOWN,
        kind=Kind.PR_BODY,
        group=group,
        origin=Origin(dataset=DATASET, file=None, line=None, arm=None, ref=row.url),
        split=splitOf(group),
        labels=labels,
    )


### vocabulary #########################################################################


@dataclass(frozen=True)
class SourceRow:
    url: str
    owner: str
    repo: str
    number: int
    slot: str
    # None for a unit with no label
    verdict: Verdict | None
    note: str


@dataclass(frozen=True)
class PullRequest:
    title: str
    body: str
    author: str
    # ISO 8601 in UTC, as gh writes the value: `2024-01-27T18:02:11Z`
    raw_created_at: str
    # OPEN, CLOSED or MERGED
    state: str


class SourceListError(RuntimeError):
    pass


class FetchError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
