"""Print the prompt of the rule critic for a draft rule.

The script fills the template `new-narrative-rule/prompts/critic.md` with the checklist `new-narrative-rule/critic.md`,
the Claudish inbox of the repository, the draft, and the review lists of `verify.py`. The session agent sends the prompt
to the critic in one `claude -p` call, and the critic answers with a JSON object of findings.

Usage:
    $ python3 critic_prompt.py --fault 'a docstring that restates the signature' --diff rule.diff \
        --proposal proposal.md --review .narrative_cache/review-lists.txt > critic-prompt.md

Each label of the inbox is one line of the prompt:

    - 'The file has no times, and the first run becomes the Personal Best.'. Flagged by the user as Claudish: ...

From the review lists, the script copies the free modifiers and the subjects that can't act into the prompt, when the
entry is on a line that the diff adds or on the proposal page. Run the script from the root of the repository of the
draft. The script resolves each path of the diff and of the review lists from the current directory:

    core/rules/cleanup.md:10: subject that cannot act: 'program saves'

When the inbox file doesn't exist, the inbox part of the prompt is `none yet`. Exit code 2 is for a missing --diff,
--proposal, or --review file, and for a call with neither --diff nor --proposal.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from string import Template


SKILLS_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = SKILLS_DIR / 'new-narrative-rule' / 'prompts' / 'critic.md'
CHECKLIST_PATH = SKILLS_DIR / 'new-narrative-rule' / 'critic.md'
INBOX_PATH = SKILLS_DIR.parents[1] / 'eval' / 'units' / 'claudish_inbox.jsonl'
NOTE_CHARS = 400
EXIT_SUCCESS = 0
EXIT_BAD_INPUT = 2


def main() -> int:
    parser = argparse.ArgumentParser(description='Print the prompt of the rule critic for a draft rule.')
    parser.add_argument('--fault', required=True, help='the fault of agent output that the draft rule is for')
    parser.add_argument('--diff', type=Path, help='diff of the changed rule files')
    parser.add_argument('--proposal', type=Path, help='proposal page of the draft rule')
    parser.add_argument('--review', type=Path, help='review lists of the verify.py run on the draft')
    parser.add_argument('--inbox', type=Path, default=INBOX_PATH, help=f'Claudish inbox (default: {INBOX_PATH})')
    arguments = parser.parse_args()
    if arguments.diff is None and arguments.proposal is None:
        print('critic_prompt.py: pass --diff, --proposal, or both', file=sys.stderr)
        return EXIT_BAD_INPUT
    for path in (arguments.diff, arguments.proposal, arguments.review):
        if path is not None and not path.is_file():
            print(f"critic_prompt.py: {path} doesn't exist", file=sys.stderr)
            return EXIT_BAD_INPUT

    prompt = Template(TEMPLATE_PATH.read_text(encoding='utf-8')).substitute(
        fault=arguments.fault,
        checklist=CHECKLIST_PATH.read_text(encoding='utf-8'),
        inbox=summariseInbox(arguments.inbox) if arguments.inbox.is_file() else 'none yet',
        rule_diff=readPart(arguments.diff, absent=''),
        proposal=readPart(arguments.proposal, absent='missing'),
        review=keepReviewEntries(arguments.review, diff_path=arguments.diff, proposal_path=arguments.proposal)
        if arguments.review
        else 'none',
    )
    sys.stdout.write(prompt)
    return EXIT_SUCCESS


def summariseInbox(inbox_path: Path) -> str:
    rows = []
    for line in inbox_path.read_text(encoding='utf-8').splitlines():
        record = json.loads(line)
        for label in record.get('labels', []):
            rewrite = f' -> {label["rewrite"]!r}' if label.get('rewrite') else ''
            note = (label.get('note') or '')[:NOTE_CHARS]
            rows.append(f'- {record["text"]!r}{rewrite}. {note}')
    return '\n'.join(rows)


def keepReviewEntries(review_path: Path, *, diff_path: Path | None, proposal_path: Path | None) -> str:
    # a word of the heading of each review list for the section `## Review lists` of the template, and the name of the
    # list in the prompt
    REVIEW_LISTS = {'free modifier': 'free modifier', 'cannot act': 'subject that cannot act'}
    # matches:
    # `core/rules/cleanup.md:10: 'program saves'`
    # rejects:
    # `--- every subject that cannot act ---`
    REVIEW_ENTRY = re.compile(r'([^\s:]+):(\d+): (.*)')
    added = addedLines(diff_path.read_text(encoding='utf-8')) if diff_path else {}
    proposal = proposal_path.resolve() if proposal_path else None
    kept = []
    list_name = None
    for line in review_path.read_text(encoding='utf-8').splitlines():
        if line.startswith('--- '):
            list_name = next((name for word, name in REVIEW_LISTS.items() if word in line), None)
            continue
        entry = REVIEW_ENTRY.match(line)
        if list_name is None or entry is None:
            continue
        path = Path(entry.group(1)).resolve()
        if path == proposal or int(entry.group(2)) in added.get(path, set()):
            kept.append(f'{entry.group(1)}:{entry.group(2)}: {list_name}: {entry.group(3)}')
    return '\n'.join(kept) or 'none'


def addedLines(diff_text: str) -> dict[Path, set[int]]:
    # matches:
    # `+++ b/core/rules/names.md`
    # rejects:
    # `+++ /dev/null`
    NEW_FILE = re.compile(r'\+\+\+ b/(.+)')
    # matches:
    # `@@ -48,19 +48,20 @@ for an act`
    # `@@ -0,0 +1,104 @@`
    HUNK = re.compile(r'@@ -\d+(?:,\d+)? \+(\d+)')
    added: dict[Path, set[int]] = {}
    file_lines: set[int] = set()
    line_number = 0
    previous = ''
    for line in diff_text.splitlines():
        if previous.startswith('--- ') and line.startswith('+++ '):
            new_file = NEW_FILE.match(line)
            file_lines = added.setdefault(Path(new_file.group(1)).resolve(), set()) if new_file else set()
        elif hunk := HUNK.match(line):
            line_number = int(hunk.group(1))
        elif line.startswith('+'):
            file_lines.add(line_number)
            line_number += 1
        elif line.startswith(' '):
            line_number += 1
        previous = line
    return added


def readPart(path: Path | None, *, absent: str) -> str:
    return absent if path is None else path.read_text(encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
