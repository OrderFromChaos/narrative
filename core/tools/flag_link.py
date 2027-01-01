"""Print an issue for GitHub with the flags of one session, and a link to the issue form with the issue filled in.

A flag is a text of an agent that the user corrected. `/nar:flag` passes the flags as JSON on stdin. The script doesn't
open a network connection. GitHub gets the text when the user opens the link.

A GitHub issue is public. When the source isn't public, or a text has private data, the script prints the privacy risks
in place of the link. Private data is each item of `private_data` in the input, and each match of `PRIVATE_DATA`. Pass
--approved only after the user has read the risks and agreed to share the issue.

Usage:
    $ python3 flag_link.py < flags.json
    $ python3 flag_link.py --approved < flags.json

flag-command.md has a sample of the input. `scope`, `narrative`, `wanted` and `context` can be null.

The script prints a flag in this form:

    ## Flag 1

    - [ ] accept
    - Kind: comment
    - Language: python
    - Narrative: nar:python 53dfbe05b3ad

    **Agent wrote**

    > Send the invoice before it is due.

    **User said**

    > what is due?

    **Likely fault (agent's guess)**

    - `it` can stand for the invoice or for the payment.

The flags with Narrative come first. When the link is longer than `MAX_LINK_CHARS`, the script writes the issue to a
temporary file, and prints the path of the file and a link to the empty form.

Exit codes:
    0  the issue and the link were printed
    2  stdin isn't JSON, or a field is missing or malformed
    3  the issue has a privacy risk, and the command doesn't have --approved. The script didn't print a link
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from urllib.parse import quote, urlencode


FORM_URL = 'https://github.com/OrderFromChaos/narrative/issues/new'
FORM_TEMPLATE = 'flag.yml'
# GitHub drops the filled-in text of a longer link when the user has to sign in first
MAX_LINK_CHARS = 4000
KINDS = ('comment', 'docstring', 'javadoc', 'page', 'pr-body', 'chat', 'code')
EXIT_SUCCESS = 0
EXIT_BAD_INPUT = 2
EXIT_PRIVACY_RISK = 3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--approved', action='store_true', help='the user read the privacy risks and agreed to share')
    arguments = parser.parse_args()
    try:
        report = parseReport(json.load(sys.stdin))
    except (json.JSONDecodeError, FlagError) as exc:
        print(f'flag_link.py: {exc}', file=sys.stderr)
        return EXIT_BAD_INPUT

    issue = renderIssue(report)
    print(f'# {report.title}\n\n{issue}')
    risks = listPrivacyRisks(report, f'{report.title}\n{issue}')
    if risks and not arguments.approved:
        print('NO LINK YET. A GitHub issue is public, and this issue has these privacy risks:\n')
        print('\n'.join(f'- {risk}' for risk in risks))
        return EXIT_PRIVACY_RISK

    link = makeLink(report.title, issue)
    if len(link) > MAX_LINK_CHARS:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', prefix='nar-flag-', suffix='.md', delete=False) as file:
            file.write(issue)
        print(f'The issue is too long for a link. Paste the text of {file.name} into the form:')
        link = makeLink(report.title, '')
    print(link)
    return EXIT_SUCCESS


def parseReport(raw_report: object) -> Report:
    """
    Raises:
        FlagError: A flag or a field has the wrong type, or is absent.
    """
    fields = parseObject(raw_report, 'the report')
    raw_flags = fields.get('flags')
    if not isinstance(raw_flags, list) or not raw_flags:
        raise FlagError('`flags` must be a list with one flag or more')
    return Report(
        title=parseText(fields, 'title'),
        source=parseText(fields, 'source'),
        visibility=parseVisibility(fields),
        private_data=parseTexts(fields, 'private_data'),
        model=parseText(fields, 'model'),
        scope=parseOptionalText(fields, 'scope'),
        judged=parseText(fields, 'judged'),
        flags=tuple(parseFlag(raw_flag) for raw_flag in raw_flags),
    )


def parseFlag(raw_flag: object) -> Flag:
    """
    Raises:
        FlagError: A flag or a field has the wrong type, or is absent.
    """
    fields = parseObject(raw_flag, 'a flag')
    kind = parseText(fields, 'kind')
    if kind not in KINDS:
        raise FlagError(f'bad `kind` {kind!r} (expected one of {", ".join(KINDS)})')
    return Flag(
        agent_wrote=parseText(fields, 'agent_wrote'),
        user_said=parseText(fields, 'user_said'),
        wanted=parseOptionalText(fields, 'wanted'),
        faults=parseTexts(fields, 'faults'),
        context=parseOptionalText(fields, 'context'),
        kind=kind,
        language=parseText(fields, 'language'),
        narrative=parseOptionalText(fields, 'narrative'),
    )


def parseObject(value: object, name: str) -> Mapping[str, object]:
    """
    Raises:
        FlagError: The value isn't a JSON object.
    """
    if not isinstance(value, dict):
        raise FlagError(f'{name} must be a JSON object')
    return value


def parseText(fields: Mapping[str, object], name: str) -> str:
    """
    Raises:
        FlagError: The field is missing, empty, or not a string.
    """
    value = fields.get(name)
    if not isinstance(value, str) or not value.strip():
        raise FlagError(f'`{name}` must be a string with text')
    return value.strip()


def parseTexts(fields: Mapping[str, object], name: str) -> tuple[str, ...]:
    """
    Raises:
        FlagError: The field isn't a list of strings.
    """
    texts = fields.get(name)
    if not isinstance(texts, list) or not all(isinstance(text, str) for text in texts):
        raise FlagError(f'`{name}` must be a list of strings')
    return tuple(texts)


def parseVisibility(fields: Mapping[str, object]) -> Visibility:
    """
    Raises:
        FlagError: The field isn't a value of `Visibility`.
    """
    raw_visibility = parseText(fields, 'visibility')
    try:
        return Visibility(raw_visibility)
    except ValueError as exc:
        expected = ', '.join(visibility.value for visibility in Visibility)
        raise FlagError(f'bad `visibility` {raw_visibility!r} (expected one of {expected})') from exc


def parseOptionalText(fields: Mapping[str, object], name: str) -> str | None:
    return None if fields.get(name) is None else parseText(fields, name)


def renderIssue(report: Report) -> str:
    lines = [f'- Source: {report.source}', f'- Model: {report.model}']
    if report.scope:
        lines.append(f'- Scope: {report.scope}')
    lines.append(f'- Judged: {report.judged}')

    number = 0
    with_narrative = [flag for flag in report.flags if flag.narrative]
    without_narrative = [flag for flag in report.flags if not flag.narrative]
    for heading, flags in (('With Narrative', with_narrative), ('Without Narrative', without_narrative)):
        if flags:
            lines += ['', f'# {heading}']
        for flag in flags:
            number += 1
            lines += ['', f'## Flag {number}', '', *renderFlag(flag)]
    return '\n'.join(lines) + '\n'


def renderFlag(flag: Flag) -> list[str]:
    lines = ['- [ ] accept', f'- Kind: {flag.kind}', f'- Language: {flag.language}']
    if flag.narrative:
        lines.append(f'- Narrative: {flag.narrative}')
    sections = (
        (AGENT_WROTE, flag.agent_wrote),
        (USER_SAID, flag.user_said),
        (WANTED_TEXT, flag.wanted),
        (CONTEXT, flag.context),
    )
    for heading, text in sections:
        if text:
            lines += ['', heading, '', *quoteForIssue(text)]
    if flag.faults:
        lines += ['', LIKELY_FAULT, '', *(f'- {" ".join(fault.split())}' for fault in flag.faults)]
    return lines


def quoteForIssue(text: str) -> Sequence[str]:
    # GitHub notifies the owner of each name after `@`, such as `@param` in a javadoc
    lines = text.replace('@', f'@{ZERO_WIDTH_SPACE}').split('\n')
    return [f'> {line}' if line else '>' for line in lines]


def listPrivacyRisks(report: Report, issue_text: str) -> list[str]:
    risks = [f'private data: {text}' for text in report.private_data]
    for name, pattern in PRIVATE_DATA.items():
        matches = dict.fromkeys(match[0] for match in pattern.finditer(issue_text.replace(ZERO_WIDTH_SPACE, '')))
        risks += [f'{name}: `{match}`' for match in matches]
    match report.visibility:
        case Visibility.PUBLIC:
            return risks
        case Visibility.PRIVATE:
            return ['the source is private', *risks]
        case Visibility.UNKNOWN:
            return ['the source may be private', *risks]


def makeLink(title: str, issue: str) -> str:
    fields = {'template': FORM_TEMPLATE, 'title': title}
    if issue:
        fields['flags'] = issue
    return f'{FORM_URL}?{urlencode(fields, quote_via=quote)}'


### vocabulary #########################################################################

ZERO_WIDTH_SPACE = '\u200b'
AGENT_WROTE = '**Agent wrote**'
USER_SAID = '**User said**'
WANTED_TEXT = '**Wanted text**'
CONTEXT = '**Lines around the text**'
LIKELY_FAULT = "**Likely fault (agent's guess)**"
PRIVATE_DATA = {
    # matches:
    # `sam@example.com`
    'email address': re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+'),
    # matches:
    # `/home/sam`
    # `C:\Users\sam`
    'home folder': re.compile(r'(?:/home/|/Users/|[A-Za-z]:\\Users\\)[\w.-]+'),
    # matches:
    # `10.0.12.7`
    # rejects:
    # `1.7.10`
    'IP address': re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])'),
    # matches:
    # `ghp_16C7e42F292c6912E7710c838347Ae178B4a`
    # `AKIAIOSFODNN7EXAMPLE`
    # `-----BEGIN RSA PRIVATE KEY-----`
    'secret key': re.compile(
        r'\b(?:gh[pousr]_|github_pat_|glpat-|sk-|xox[abprs]-)[\w-]{16,}|\bAKIA[0-9A-Z]{16}\b'
        r'|-----BEGIN [A-Z ]*PRIVATE KEY-----',
    ),
}


class Visibility(Enum):
    PUBLIC = 'public'
    PRIVATE = 'private'
    UNKNOWN = 'unknown'


@dataclass(frozen=True)
class Flag:
    agent_wrote: str
    user_said: str
    wanted: str | None
    faults: tuple[str, ...]
    context: str | None
    kind: str
    language: str
    # the loaded Narrative skills and the version, or None for a text from before the first load
    narrative: str | None


@dataclass(frozen=True)
class Report:
    title: str
    source: str
    visibility: Visibility
    private_data: tuple[str, ...]
    model: str
    scope: str | None
    judged: str
    flags: tuple[Flag, ...]


class FlagError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
