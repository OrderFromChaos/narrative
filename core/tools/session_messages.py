"""Print each message that the user typed in one Claude Code session, with the agent text before the message.

`/nar:flag` runs the script to list the corrections of a session. A message is one of these:
- text typed in the prompt box, also while the agent works
- the reason that the user typed for the rejection of a tool call, such as a comment on a plan
- an answer that the user typed to a question of the agent

The script leaves out a pick of an offered answer, a command of Claude Code such as `/model`, a skill command without a
request, and `/nar:flag`.

Usage:
    $ python3 session_messages.py 5d2f0c1e-8a47-4b6c-9e31-7f0a2c4d6b18
    $ python3 session_messages.py ~/.claude/projects/-home-user-billing/5d2f0c1e-8a47-4b6c-9e31-7f0a2c4d6b18.jsonl

This is a sample of the output:

    transcript: /home/user/.claude/projects/-home-user-billing/5d2f0c1e-8a47-4b6c-9e31-7f0a2c4d6b18.jsonl
    messages: 2

    ## Message 1

    - at: transcript line 4
    - Narrative: not loaded

    User:

    > Plan a late fee for overdue invoices, with /nar:python

    ## Message 2

    - at: transcript line 41
    - Narrative: nar:python 53dfbe05b3ad, from transcript line 9
    - comment on: ExitPlanMode
    - edited since the last message:
      - /home/user/.claude/plans/late-fee.md

    Agent, the last 57 of 57 characters before the message:

    > The plan charges a late fee of 2% with `chargeLateFee()`.

    User:

    > A disputed invoice doesn't get the fee.

Exit codes:
    0  the messages were printed
    2  the transcript doesn't exist, can't be read, or doesn't have a message of the user
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path


MAX_AGENT_CHARS = 1500
EXIT_SUCCESS = 0
EXIT_UNUSABLE = 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('session', help='id of the session, or the path of a transcript')
    arguments = parser.parse_args()

    try:
        transcript_path = findTranscript(arguments.session)
        messages = readMessages(transcript_path)
    except (OSError, TranscriptError) as exc:
        print(f'session_messages.py: {exc}', file=sys.stderr)
        return EXIT_UNUSABLE

    print(f'transcript: {transcript_path}')
    print(f'messages: {len(messages)}')
    for number, message in enumerate(messages, start=1):
        print('\n'.join(renderMessage(number, message)))
    return EXIT_SUCCESS


def findTranscript(raw_session: str) -> Path:
    """
    Raises:
        TranscriptError: The project folders don't have a transcript of the session.
    """
    if raw_session.endswith('.jsonl'):
        return Path(raw_session).expanduser()
    config_dir = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')
    # a resumed session can have a transcript in two project folders
    found = sorted((config_dir / 'projects').glob(f'*/{raw_session}.jsonl'), key=lambda path: path.stat().st_size)
    if not found:
        raise TranscriptError(f'{config_dir}/projects does not have a transcript of session {raw_session!r}')
    return found[-1]


def readMessages(transcript_path: Path) -> list[Message]:
    """
    Raises:
        OSError: The transcript can't be read.
        TranscriptError: The transcript doesn't have a message of the user.
    """
    messages: list[Message] = []
    tool_names: dict[str, str] = {}
    skills: dict[str, LoadedSkill] = {}
    edited_paths: list[str] = []
    agent_text = ''
    with transcript_path.open(encoding='utf-8', errors='replace') as transcript_file:
        for line_number, raw_line in enumerate(transcript_file, start=1):
            record = parseRecord(raw_line)
            # an `api-request-blob` record has a second copy of a message
            if record.get('type') not in {'assistant', 'user', 'attachment'}:
                continue
            blocks = listBlocks(asObject(record.get('message')).get('content'))
            if record.get('type') == 'assistant':
                agent_text = joinTexts(blocks) or agent_text
                edited_paths += listEditedPaths(blocks)
                tool_names |= mapToolNames(blocks)
                continue

            for typed in [*listPromptTexts(record, blocks), *listToolAnswers(record, blocks, tool_names)]:
                messages.append(
                    Message(
                        line_number=line_number,
                        text=typed.text,
                        answered=typed.answered,
                        agent_text=agent_text,
                        edited_paths=tuple(dict.fromkeys(edited_paths)),
                        skills=tuple(skills.values()),
                    ),
                )
                edited_paths = []
            # a skill that loads after a message didn't change the agent text before the message
            for skill in listLoadedSkills(blocks, line_number, loaded_at=str(record.get('timestamp') or '')):
                skills.setdefault(skill.name, skill)
    if not messages:
        raise TranscriptError(f'{transcript_path} does not have a message of the user')
    return messages


def parseRecord(raw_line: str) -> Mapping[str, object]:
    try:
        return asObject(json.loads(raw_line))
    except json.JSONDecodeError:
        # Claude Code can stop in the middle of a write, and the last line is then cut
        return {}


def listEditedPaths(blocks: Iterable[Mapping[str, object]]) -> list[str]:
    EDIT_TOOLS = frozenset({'Edit', 'Write', 'NotebookEdit'})
    inputs = [asObject(block.get('input')) for block in blocks if block.get('name') in EDIT_TOOLS]
    paths = [tool_input.get('file_path') or tool_input.get('notebook_path') for tool_input in inputs]
    return [path for path in paths if isinstance(path, str)]


def mapToolNames(blocks: Iterable[Mapping[str, object]]) -> dict[str, str]:
    return {str(block.get('id')): str(block.get('name')) for block in blocks if block.get('type') == 'tool_use'}


def listPromptTexts(record: Mapping[str, object], blocks: Sequence[Mapping[str, object]]) -> list[TypedText]:
    """List the text that the user typed in the prompt box.

    Claude Code writes a message sent while the agent works as a `queued_command` attachment. The desktop app writes the
    origin `human` to a typed message, and `claude -p` doesn't write an origin.
    """
    attachment = asObject(record.get('attachment'))
    origin = record.get('origin')
    if attachment.get('type') == 'queued_command':
        origin, blocks = attachment.get('origin'), listBlocks(attachment.get('prompt'))
    elif record.get('type') != 'user' or record.get('isMeta') or record.get('isCompactSummary'):
        return []
    if asObject(origin).get('kind', 'human') != 'human' or record.get('promptSource') == 'system':
        return []

    text = APP_PREFIX.sub('', joinTexts(blocks), count=1).strip()
    command = SLASH_COMMAND.match(text)
    if command:
        request = (command['request'] or '').strip()
        text = f'{command["name"]} {request}' if request and command['name'] != FLAG_COMMAND else ''
    elif text.startswith((*APP_TEXTS, FLAG_COMMAND)):
        return []
    return [TypedText(text=text, answered=None)] if text else []


def listToolAnswers(
    record: Mapping[str, object],
    blocks: Iterable[Mapping[str, object]],
    tool_names: Mapping[str, str],
) -> list[TypedText]:
    """List the text that the user typed in reply to a tool call."""
    REJECTION_START = "The user doesn't want to proceed with this tool use."
    REASON_MARK = 'To tell you how to proceed, the user said:'
    typed = []
    for block in blocks:
        if block.get('type') != 'tool_result':
            continue
        tool_name = tool_names.get(str(block.get('tool_use_id')), 'a tool call')
        result, mark, reason = joinTexts(listBlocks(block.get('content'))).partition(REASON_MARK)
        if block.get('is_error') and mark and result.startswith(REJECTION_START):
            typed.append(TypedText(text=reason.strip(), answered=tool_name))
        elif tool_name == 'AskUserQuestion':
            typed += listTypedAnswers(asObject(record.get('toolUseResult')))
    return [answer for answer in typed if answer.text]


def listTypedAnswers(question_result: Mapping[str, object]) -> list[TypedText]:
    # Claude Code writes `[No preference]` and `[User did not answer this question…]` in place of an answer
    APP_ANSWERS = ('[No preference]', '[User did not answer this question')
    answers = asObject(question_result.get('answers'))
    typed = []
    for question in listBlocks(question_result.get('questions')):
        labels = {option.get('label') for option in listBlocks(question.get('options'))}
        raw_answer = answers.get(str(question.get('question')))
        raw_items = raw_answer if isinstance(raw_answer, list) else [raw_answer]
        items = [item for item in raw_items if isinstance(item, str)]
        text = '\n'.join(item for item in items if item not in labels and not item.startswith(APP_ANSWERS))
        typed.append(TypedText(text=text, answered=f'the question {str(question.get("question"))!r}'))
    return typed


def listLoadedSkills(
    blocks: Iterable[Mapping[str, object]],
    line_number: int,
    *,
    loaded_at: str,
) -> list[LoadedSkill]:
    """List the Narrative skills whose text is in one record.

    Returns:
        A skill from a folder without a version and without a matching `INSTALLED` file has the version None, such as a
        skill of `--plugin-dir`.
    """
    skills = []
    for block in blocks:
        folder = SKILL_FOLDER.match(str(block.get('text') or ''))
        if folder and folder['plugin_skill'] not in SKILLS_WITHOUT_RULES:
            name = f'nar:{folder["plugin_skill"]}' if folder['plugin_skill'] else folder['name']
            version = folder['version'] or readInstalledVersion(Path(folder['path']), loaded_at)
            skills.append(LoadedSkill(name=name, version=version, line_number=line_number))
    return skills


def readInstalledVersion(skill_dir: Path, loaded_at: str) -> str | None:
    """Read the commit that install.sh wrote to the `INSTALLED` file of a skill.

    Returns:
        None when the file is absent, or when the install is newer than the load of the skill.
    """
    installed_path = skill_dir / 'INSTALLED'
    installed = INSTALLED_LINE.match(installed_path.read_text(encoding='utf-8')) if installed_path.is_file() else None
    # both times are ISO 8601 in UTC, so the order of the strings is the order of the times
    if installed and installed['installed_at'] <= loaded_at[: len(installed['installed_at'])]:
        return installed['version']
    return None


def renderMessage(number: int, message: Message) -> list[str]:
    lines = ['', f'## Message {number}', '', f'- at: transcript line {message.line_number}']
    if message.skills:
        names = ', '.join(f'{skill.name} {skill.version or "of unknown version"}' for skill in message.skills)
        lines.append(f'- Narrative: {names}, from transcript line {message.skills[0].line_number}')
    else:
        lines.append('- Narrative: not loaded')
    if message.answered:
        lines.append(f'- comment on: {message.answered}')
    if message.edited_paths:
        lines += ['- edited since the last message:', *(f'  - {path}' for path in message.edited_paths)]

    if message.agent_text:
        shown = message.agent_text[-MAX_AGENT_CHARS:]
        count = f'the last {len(shown):,} of {len(message.agent_text):,} characters'
        lines += ['', f'Agent, {count} before the message:', '', *quoteLines(shown)]
    return [*lines, '', 'User:', '', *quoteLines(message.text)]


def quoteLines(text: str) -> list[str]:
    return [f'> {line}'.rstrip() for line in text.splitlines()]


def joinTexts(blocks: Iterable[Mapping[str, object]]) -> str:
    texts = [block.get('text') for block in blocks if block.get('type') == 'text']
    return '\n\n'.join(text.strip() for text in texts if isinstance(text, str)).strip()


def listBlocks(content: object) -> list[Mapping[str, object]]:
    if isinstance(content, str):
        return [{'type': 'text', 'text': content}]
    return [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []


def asObject(value: object) -> Mapping[str, object]:
    return value if isinstance(value, dict) else {}


### vocabulary #########################################################################

FLAG_COMMAND = '/nar:flag'
# the start of a `user` record that Claude Code writes without a mark of the app
APP_TEXTS = (
    '[Request interrupted by user',
    '<bash-',
    '<ci-monitor-event>',
    '<command-',
    '<local-command-',
    '<side-sessions-event>',
    '<task-notification>',
)
# matches:
# `<system-reminder>\nToday is Monday.\n</system-reminder>\n\n`
APP_PREFIX = re.compile(r'\A\s*(?:<(system-reminder|artifact-view-context)\b[^>]*>.*?</\1>\s*)+', re.DOTALL)
# matches:
# `<command-message>nar:pr</command-message>\n<command-name>/nar:pr</command-name>\n<command-args>draft</command-args>`
# rejects:
# `<command-name>/model</command-name>\n<command-message>model</command-message>\n<command-args>opus</command-args>`
SLASH_COMMAND = re.compile(
    r'<command-message>[^<]*</command-message>\s*<command-name>(?P<name>/[^<]+)</command-name>'
    r'(?:\s*<command-args>(?P<request>.*?)</command-args>)?',
    re.DOTALL,
)
SKILLS_WITHOUT_RULES = frozenset({'cleanup', 'flag', 'rule-critic'})
# matches:
# `Base directory for this skill: /home/user/.claude/plugins/cache/narrative/nar/53dfbe05b3ad/skills/core`
# `Base directory for this skill: /home/user/code/nar/skills/python`
# `Base directory for this skill: /home/user/.claude/skills/narrative-python`
# rejects:
# `Base directory for this skill: /home/user/.claude/skills/pdf`
# `Base directory for this skill: /home/user/code/narrative/.claude/skills/new-narrative-rule`
SKILL_FOLDER = re.compile(
    r'Base directory for this skill: (?=\S*(?:narrative|/nar/))(?P<path>\S*?'
    r'(?:(?:/nar/(?P<version>[0-9a-f]{7,}))?(?<!/\.claude)/skills/(?P<plugin_skill>[a-z-]+)'
    r'|/\.claude/skills/(?P<name>narrative[a-z-]*)))\s',
)
# matches:
# `d6670a7, installed 2027-01-01T21:55Z`
# `d6670a7 with uncommitted changes, installed 2027-01-01T21:55Z`
INSTALLED_LINE = re.compile(r'(?P<version>[0-9a-f]{7,}[\w ]*), installed (?P<installed_at>\d{4}-\d\d-\d\dT\d\d:\d\d)Z')


@dataclass(frozen=True)
class LoadedSkill:
    name: str
    version: str | None
    line_number: int


@dataclass(frozen=True)
class TypedText:
    text: str
    # the tool or the question that the user replied to, or None for text from the prompt box
    answered: str | None


@dataclass(frozen=True)
class Message:
    line_number: int
    text: str
    answered: str | None
    agent_text: str
    edited_paths: tuple[str, ...]
    skills: tuple[LoadedSkill, ...]


class TranscriptError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
