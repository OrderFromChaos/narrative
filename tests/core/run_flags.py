"""Check session_messages.py on a fixture transcript, and the round trip of a flag through an issue.

- `session_messages.py flags/session.jsonl` must print the text of `flags/session.expected`. The transcript has one
  record of each kind that Claude Code writes a typed message to, and records without a typed message.
- session_messages.py must read the version of a skill that install.sh installed.
- flag_link.py must accept the sample of the input in flag-command.md.
- flag_link.py must print the privacy risks in place of a link, until the command has --approved.
- hypothesis makes flags. flag_link.py puts the flags in a link, and import_flags.py reads the flags back from the issue
  body of the link.

Run the script with the interpreter of the lint venv, which has hypothesis:
    $ ~/.local/share/narrative/lintenv/bin/python tests/core/run_flags.py
    $ ~/.local/share/narrative/lintenv/bin/python tests/core/run_flags.py --update

Exit codes:
    0  each check passed
    1  at least one check failed
"""

from __future__ import annotations

import argparse
import difflib
import json
import subprocess
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from hypothesis import given, settings
from hypothesis import strategies as st


TESTS_DIR = Path(__file__).resolve().parent
TOOLS_DIR = TESTS_DIR.parents[1] / 'core' / 'tools'
COMMAND_PATH = TESTS_DIR.parents[1] / 'core' / 'rules' / 'flag-command.md'
TRANSCRIPT_PATH = TESTS_DIR / 'flags' / 'session.jsonl'
EXPECTED_PATH = TESTS_DIR / 'flags' / 'session.expected'
sys.path[:0] = [str(TOOLS_DIR), str(TESTS_DIR.parent / 'eval')]

import flag_link  # noqa: E402
import import_flags  # noqa: E402
import session_messages  # noqa: E402


EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--update', action='store_true', help='write the expected file from the current output')
    arguments = parser.parse_args()

    printed = printMessages()
    if arguments.update:
        EXPECTED_PATH.write_text(printed, encoding='utf-8')
    expected = EXPECTED_PATH.read_text(encoding='utf-8')
    diff = difflib.unified_diff(expected.splitlines(), printed.splitlines(), 'expected', 'actual', lineterm='')
    print('\n'.join(diff) or 'ok   session.jsonl')

    testInstalledVersion()
    print('ok   version of an installed skill')

    _, _, after_start = COMMAND_PATH.read_text(encoding='utf-8').partition('```json\n')
    flag_link.parseReport(json.loads(after_start.partition('```')[0]))
    print('ok   sample of flag-command.md')

    testPrivacyRisks()
    print('ok   privacy risks')

    testFlagsRoundTrip()
    print('ok   round trip of flags')
    return EXIT_SUCCESS if printed == expected else EXIT_FAILURE


def printMessages() -> str:
    command = [sys.executable, str(TOOLS_DIR / 'session_messages.py'), str(TRANSCRIPT_PATH)]
    printed = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    return printed.replace(str(TRANSCRIPT_PATH), TRANSCRIPT_PATH.name)


def testInstalledVersion() -> None:
    with tempfile.TemporaryDirectory() as home:
        skill_dir = Path(home) / '.claude' / 'skills' / 'narrative-python'
        skill_dir.mkdir(parents=True)
        block = {'type': 'text', 'text': f'Base directory for this skill: {skill_dir}\n\n# Rules'}
        (skill_dir / 'INSTALLED').write_text('d6670a7 with uncommitted changes, installed 2027-01-01T21:55Z\n')
        for loaded_at, version in (
            ('2027-01-01T21:55:30.000Z', 'd6670a7 with uncommitted changes'),
            ('2027-01-01T21:54:59.000Z', None),
        ):
            [skill] = session_messages.listLoadedSkills([block], 1, loaded_at=loaded_at)
            assert (skill.name, skill.version) == ('narrative-python', version)


def testPrivacyRisks() -> None:
    flag = {
        'agent_wrote': '@param mod for 1.7.10',
        'user_said': 'what?',
        'faults': [],
        'kind': 'code',
        'language': 'java',
    }
    report = {'title': 't', 'source': 's', 'visibility': 'public', 'private_data': [], 'model': 'm', 'judged': '1 of 1'}
    assert printsLink(report, flag)
    for visibility in ('private', 'unknown'):
        assert not printsLink({**report, 'visibility': visibility}, flag)
        assert printsLink({**report, 'visibility': visibility}, flag, '--approved')
    assert not printsLink({**report, 'private_data': ['the customer Acme']}, flag)
    for private_text in ('sam@example.com', '/home/sam/fee.py', r'C:\Users\sam', '10.0.12.7', 'ghp_' + 'a1' * 18):
        assert not printsLink(report, {**flag, 'agent_wrote': f'see {private_text} first'})


def printsLink(report: Mapping[str, object], flag: Mapping[str, object], *options: str) -> bool:
    command = [sys.executable, str(TOOLS_DIR / 'flag_link.py'), *options]
    stdin = json.dumps({**report, 'flags': [flag]})
    run = subprocess.run(command, input=stdin, capture_output=True, text=True, check=False)
    assert run.returncode in {flag_link.EXIT_SUCCESS, flag_link.EXIT_PRIVACY_RISK}, run.stderr
    has_link = flag_link.FORM_URL in run.stdout
    assert has_link == (run.returncode == flag_link.EXIT_SUCCESS)
    return has_link


# a transcript doesn't have control characters in a text, except the line feed
TEXT = st.text(st.characters(exclude_categories=('C', 'Zl', 'Zp')) | st.just('\n'), min_size=1).map(str.strip)
LINE = TEXT.map(lambda text: ' '.join(text.split()))
FLAGS = st.builds(
    flag_link.Flag,
    agent_wrote=TEXT.filter(bool),
    user_said=TEXT.filter(bool),
    wanted=st.none() | TEXT.filter(bool),
    faults=st.lists(LINE.filter(bool), max_size=3).map(tuple),
    context=st.none() | TEXT.filter(bool),
    kind=st.sampled_from(flag_link.KINDS),
    language=st.sampled_from(('python', 'java', 'markdown', 'go')),
    narrative=st.none() | st.just('nar:core 53dfbe05b3ad'),
)


@settings(max_examples=300, deadline=None)
@given(st.lists(FLAGS, min_size=1, max_size=4))
def testFlagsRoundTrip(flags: list[flag_link.Flag]) -> None:
    report = flag_link.Report(
        title='flags',
        source='chat',
        visibility=flag_link.Visibility.PUBLIC,
        private_data=(),
        model='claude',
        scope=None,
        judged='2 of 2 messages',
        flags=tuple(flags),
    )
    link = flag_link.makeLink(report.title, flag_link.renderIssue(report))
    filled_in = parse_qs(urlsplit(link).query)['flags'][0]
    body = f'### Flags\n\n{filled_in}\n\n### Permission\n\n- [X] This text may be public.'
    ticked_body = body.replace('- [ ] accept\n- Kind: ', '- [x] accept\n- Kind: ').replace('\n', '\r\n')
    issue = import_flags.Issue(url='https://example.com/1', body=ticked_body, created_on='2027-01-01')

    with_narrative_first = sorted(flags, key=lambda flag: flag.narrative is None)
    assert import_flags.parseTickedFlags(issue) == with_narrative_first
    assert import_flags.parseTickedFlags(import_flags.Issue(issue.url, body, issue.created_on)) == []


if __name__ == '__main__':
    sys.exit(main())
