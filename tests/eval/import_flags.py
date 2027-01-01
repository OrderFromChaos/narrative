"""Write the accepted flags of `/nar:flag` issues on GitHub to tests/eval/units/community_inbox.jsonl.

An issue has the format of core/tools/flag_link.py. import_flags.py reads the issues with the labels `flag` and
`accepted`, and writes a unit for each flag with a tick at `accept`. The tick of the maintainer is the ruling on the
text, so each label is gold. `origin.arm` is `nar` for a text that the agent wrote with a Narrative skill loaded, and
`base` for another text. `origin.ref` is the URL of the issue.

Each run writes the file again from all accepted issues. A flag stays out of the file when the kind is `code` or the
language isn't in `schema.Language`.

Usage:
    $ uv run tests/eval/import_flags.py
    $ gh issue list -R OrderFromChaos/narrative --label flag --label accepted --state all --limit 1000 \
        --json url,body,createdAt > issues.json
    $ uv run tests/eval/import_flags.py --issues issues.json --out units.jsonl

Exit codes:
    0  the units were written
    2  gh failed, or an issue is malformed. The unit file is unchanged
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from schema import (
    REPO_ROOT,
    UNITS_DIR,
    ContextLevel,
    Kind,
    Label,
    Language,
    Origin,
    Tier,
    Unit,
    Verdict,
    makeUnitId,
    mergeUnits,
    splitOf,
    writeUnits,
)


sys.path.insert(0, str(REPO_ROOT / 'core' / 'tools'))

import flag_link  # noqa: E402


REPOSITORY = 'OrderFromChaos/narrative'
UNIT_PATH = UNITS_DIR / 'community_inbox.jsonl'
MAX_ISSUES = 1000
EXIT_SUCCESS = 0
EXIT_UNUSABLE = 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--issues', type=Path, help='JSON output of gh issue list, in place of a call of gh')
    parser.add_argument('--out', type=Path, default=UNIT_PATH, help=f'the unit file (default: {UNIT_PATH})')
    arguments = parser.parse_args()

    try:
        raw_issues = arguments.issues.read_text(encoding='utf-8') if arguments.issues else fetchIssues()
        issues = parseIssues(raw_issues)
        ticked = [(issue, flag) for issue in issues for flag in parseTickedFlags(issue)]
    except (OSError, IssueError) as exc:
        print(f'import_flags.py: {exc}', file=sys.stderr)
        return EXIT_UNUSABLE

    units = [buildUnit(issue, flag) for issue, flag in ticked if flag.kind != 'code' and flag.language in LANGUAGES]
    writeUnits(arguments.out, mergeUnits(units))
    print(f'{len(issues)} issues, {len(ticked)} ticked flags, {len(units)} units written to {arguments.out}')
    return EXIT_SUCCESS


def fetchIssues() -> str:
    """
    Raises:
        IssueError: gh isn't installed, or gh failed.
    """
    command = ['gh', 'issue', 'list', '-R', REPOSITORY, '--label', 'flag', '--label', 'accepted', '--state', 'all']
    command += ['--limit', str(MAX_ISSUES), '--json', 'url,body,createdAt']
    try:
        return subprocess.run(command, capture_output=True, text=True, check=True).stdout
    except FileNotFoundError as exc:
        raise IssueError('gh is not installed. Pass --issues with saved output of gh issue list') from exc
    except subprocess.CalledProcessError as exc:
        raise IssueError(f'gh issue list failed: {exc.stderr.strip()}') from exc


def parseIssues(raw_issues: str) -> list[Issue]:
    """
    Raises:
        IssueError: The text isn't the JSON output of `gh issue list --json url,body,createdAt`.
    """
    try:
        return [
            Issue(url=record['url'], body=record['body'], created_on=record['createdAt'][:10])
            for record in json.loads(raw_issues)
        ]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise IssueError(f'malformed issue list: {exc!r} (expected --json url,body,createdAt)') from exc


def parseTickedFlags(issue: Issue) -> list[flag_link.Flag]:
    """
    Raises:
        IssueError: A ticked flag lacks a required field, or has an unknown kind.
    """
    _, *raw_flags = FLAG_HEADING.split(issue.body.replace('\r\n', '\n') + '\n')
    flags = []
    for raw_flag in raw_flags:
        if not TICK.search(readHeader(raw_flag)):
            continue
        try:
            flag = parseIssueFlag(raw_flag)
        except KeyError as exc:
            raise IssueError(f'{issue.url}: a ticked flag does not have {exc}') from exc
        if flag.kind not in flag_link.KINDS:
            raise IssueError(f'{issue.url}: bad kind {flag.kind!r} (expected one of {", ".join(flag_link.KINDS)})')
        flags.append(flag)
    return flags


def readHeader(raw_flag: str) -> str:
    return raw_flag.partition('\n**')[0]


def parseIssueFlag(raw_flag: str) -> flag_link.Flag:
    """
    Raises:
        KeyError: The flag doesn't have a required field.
    """
    fields = {match['name']: match['value'].strip() for match in FIELD.finditer(readHeader(raw_flag))}
    sections = {match['heading']: match['text'] for match in SECTION.finditer(raw_flag)}
    texts = {heading: readQuote(text) for heading, text in sections.items()}
    fault_lines = sections.get(flag_link.LIKELY_FAULT, '').splitlines()
    return flag_link.Flag(
        agent_wrote=texts[flag_link.AGENT_WROTE],
        user_said=texts[flag_link.USER_SAID],
        wanted=texts.get(flag_link.WANTED_TEXT),
        faults=tuple(line.removeprefix('- ') for line in fault_lines if line.startswith('- ')),
        context=texts.get(flag_link.CONTEXT),
        kind=fields['Kind'],
        language=fields['Language'],
        narrative=fields.get('Narrative'),
    )


def readQuote(quoted_text: str) -> str:
    lines = [line.removeprefix('>').removeprefix(' ') for line in quoted_text.split('\n') if line]
    return '\n'.join(lines).replace(f'@{flag_link.ZERO_WIDTH_SPACE}', '@')


def buildUnit(issue: Issue, flag: flag_link.Flag) -> Unit:
    context = flag.context or ''
    first_line = flag.agent_wrote.splitlines()[0]
    focus_line = next((n for n, line in enumerate(context.splitlines(), start=1) if first_line in line), None)
    faults = ''.join(f' {fault}' for fault in flag.faults)
    return Unit(
        id=makeUnitId(flag.agent_wrote, issue.url),
        text=flag.agent_wrote,
        context=context,
        focus_line=focus_line,
        context_level=ContextLevel.WINDOW if context else ContextLevel.NONE,
        language=LANGUAGES[flag.language],
        kind=Kind(flag.kind),
        group=issue.url,
        origin=Origin(
            dataset='community-inbox',
            file=None,
            line=None,
            arm='nar' if flag.narrative else 'base',
            ref=issue.url,
        ),
        split=splitOf(issue.url),
        labels=(
            Label(
                verdict=Verdict.REWRITE,
                rules=(),
                rewrite=flag.wanted,
                labeller='community',
                tier=Tier.GOLD,
                date=issue.created_on,
                note=f'The contributor said: {flag.user_said!r}.{" [written by an agent]" if faults else ""}{faults}',
            ),
        ),
    )


### vocabulary #########################################################################

LANGUAGES = {language.value: language for language in Language}
FLAG_HEADING = re.compile(r'^## Flag \d+$', re.MULTILINE)
TICK = re.compile(r'^- \[[xX]\] accept', re.MULTILINE)
# matches:
# `- Kind: comment`
# `- Narrative: nar:core 53dfbe05b3ad`
FIELD = re.compile(r'^- (?P<name>Kind|Language|Narrative): (?P<value>.+)$', re.MULTILINE)
# matches:
# `**User said**\n\n> what does this mean?\n`
SECTION = re.compile(r'^(?P<heading>\*\*.+\*\*)\n\n(?P<text>(?:(?:>|- ).*\n|>\n)+)', re.MULTILINE)


@dataclass(frozen=True)
class Issue:
    url: str
    body: str
    # YYYY-MM-DD
    created_on: str


class IssueError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
