"""Translate Codex plugin events for the shared Narrative verification policy.

Usage:
    $ python3 codex_hooks.py user-prompt < prompt.json
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import sys
from pathlib import Path

import narrative_hooks as policy


ROOT = Path(__file__).resolve().parents[1]
MENTION = re.compile(r'(?<![\w$])\$nar:([\w-]+)')
PATCH_PATH = re.compile(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$', re.MULTILINE)
SCRIPT = re.compile(r"""(?:"([^"\n]+\.py)"|'([^'\n]+\.py)'|([^\s"';&|]+\.py))""")


def main() -> int:
    if len(sys.argv) != 2 or os.environ.get('NARRATIVE_HOOKS', '').strip().lower() in policy.OFF_VALUES:
        return 0
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(payload, dict) or policy.inNarrativeSource(Path(str(payload.get('cwd') or '.'))):
        return 0
    payload['prompt_id'] = payload.get('turn_id')
    if data := os.environ.get('PLUGIN_DATA'):
        os.environ['CLAUDE_PLUGIN_DATA'] = data
    session = policy.Session.of(payload)
    if session is None:
        return 0
    reply = handleCodexEvent(sys.argv[1], session, payload)
    if reply:
        output = reply.get('hookSpecificOutput')
        if isinstance(output, dict) and isinstance(output.get('additionalContext'), str):
            context = output['additionalContext'].replace('/nar:', '$nar:')
            output['additionalContext'] = context.replace('with the Skill tool', 'from their installed SKILL.md files')
        print(json.dumps(reply))
    return 0


def handleCodexEvent(event: str, session: policy.Session, payload: dict[str, object]) -> dict[str, object] | None:
    if event == 'user-prompt':
        return handleUserPrompt(session, payload)
    if event == 'post-tool':
        recordToolResult(session, payload)
        return None
    if event == 'pre-tool':
        return checkToolCall(session, payload)
    return policy.dispatch(event, session, payload)


def handleUserPrompt(session: policy.Session, payload: dict[str, object]) -> dict[str, object] | None:
    prompt = str(payload.get('prompt') or '')
    names = [m[1] for m in MENTION.finditer(prompt) if (ROOT / 'skills' / m[1] / 'SKILL.md').is_file()]
    if 'cleanup' in names:
        mention_only = re.fullmatch(r'\s*(?:\$nar:cleanup|\[\$nar:cleanup\]\([^)]*\))\s*', prompt)
        session.record({'event': 'cleanup-request', 'awaiting_scope': bool(mention_only)})
    elif not names:
        events = session.events()
        previous = session.lastIndex(events, 'cleanup-request', this_turn=False)
        if previous >= 0 and events[previous].get('awaiting_scope'):
            session.record({'event': 'cleanup-request', 'awaiting_scope': False})
            names = ['cleanup']
    if names:
        name = 'cleanup' if 'cleanup' in names else names[0]
        payload = {**payload, 'prompt': f'/nar:{name} {prompt}'}
    return policy.userPrompt(session, payload)


def recordToolResult(session: policy.Session, payload: dict[str, object]) -> None:
    tool = payload.get('tool_name')
    args = payload.get('tool_input')
    cwd = Path(str(payload.get('cwd') or '.'))
    if tool == 'spawn_agent':
        if toolFailed(payload.get('tool_response')):
            reservation = leadReservationPath(session)
            call = payload.get('tool_use_id')
            if call and reservation.is_file() and reservation.read_text() == call:
                reservation.unlink(missing_ok=True)
        return
    if not isinstance(args, dict):
        return
    if tool == 'Bash':
        if session.skills() and not toolFailed(payload.get('tool_response')):
            recordReviewRead(session, str(args.get('command') or ''), cwd)
        return
    if tool == 'apply_patch':
        response = payload.get('tool_response')
        if toolFailed(response):
            return
        for filename in PATCH_PATH.findall(str(args.get('command') or '')):
            path = cwd / filename.rstrip('\r')
            policy.postTool(session, {**payload, 'tool_input': {'file_path': str(path)}})


def checkToolCall(session: policy.Session, payload: dict[str, object]) -> dict[str, object] | None:
    tool = payload.get('tool_name')
    args = payload.get('tool_input')
    if not isinstance(args, dict):
        return None
    cwd = Path(str(payload.get('cwd') or '.'))
    if tool == 'Bash':
        command = str(args.get('command') or '')
        if name := parseSkillActivation(command, cwd):
            if name == 'cleanup' and not explicitlyRequested(session):
                return policy.denial('Start a code cleanup by asking the user to invoke $nar:cleanup with a scope.')
            return policy.preTool(
                session,
                {**payload, 'tool_name': 'Skill', 'tool_input': {'skill': f'nar:{name}'}},
            )
        payload = {**payload, 'tool_input': {**args, 'command': normalizePaths(command, cwd)}}
        return policy.preTool(session, payload, record_reads=False)
    if tool == 'spawn_agent':
        brief = str(args.get('message') or args.get('prompt') or '')
        if policy.CLEANUP_LEAD_SKILL in brief:
            if not explicitlyRequested(session) or session.agent:
                return policy.denial('Only an explicit $nar:cleanup request starts the cleanup lead.')
            try:
                with leadReservationPath(session).open('x') as reservation:
                    reservation.write(str(payload.get('tool_use_id') or ''))
            except FileExistsError:
                return policy.denial(policy.SECOND_LEAD_REASON)
        payload = {**payload, 'tool_name': 'Agent', 'tool_input': {'prompt': brief}}
    return policy.preTool(session, payload)


def explicitlyRequested(session: policy.Session) -> bool:
    return session.lastIndex(session.events(), 'cleanup-request', this_turn=True) >= 0


def leadReservationPath(session: policy.Session) -> Path:
    """Concurrent hooks for one turn share the reservation file."""
    turn = hashlib.sha256((session.turn or '').encode()).hexdigest()
    return session.log_path.with_suffix(f'.{turn}.lead')


def parseSkillActivation(command: str, cwd: Path) -> str | None:
    if 'assemble.py' not in command or '--codex' not in command:
        return None
    try:
        args = shlex.split(command)
    except ValueError:
        return None
    match args:
        case [_, script, name, '--codex'] if (cwd / script).resolve() == ROOT / 'assemble.py':
            if re.fullmatch(r'[a-z][\w-]*', name) and (ROOT / 'skills' / name / 'SKILL.md').is_file():
                return name
    return None


def normalizePaths(command: str, cwd: Path) -> str:
    def installedScript(match: re.Match[str]) -> str:
        token = next(value for value in match.groups() if value)
        path = (cwd / token).resolve()
        if path.parent.parent == ROOT / 'skills':
            return path.relative_to(ROOT).as_posix()
        return match[0]

    return SCRIPT.sub(installedScript, command)


def recordReviewRead(session: policy.Session, command: str, cwd: Path) -> None:
    if policy.LISTS_NAME not in command and policy.OUTPUT_NAME not in command:
        return
    try:
        args = shlex.split(command)
    except ValueError:
        return
    if not args or Path(args[0]).name not in ('cat', 'Get-Content') or any(a in ('|', '&&', '||', ';') for a in args):
        return
    events = session.events()
    verify = session.lastIndex(events, 'verify', this_turn=True)
    if verify < 0:
        return
    lists = Path(str(events[verify]['lists'])).resolve()
    for name in args[1:]:
        path = (cwd / name).resolve()
        if path == lists:
            session.record({'event': 'lists'})
        elif path == lists.with_name(policy.OUTPUT_NAME):
            session.record({'event': 'output'})


def toolFailed(response: object) -> bool:
    if isinstance(response, dict):
        metadata = response.get('metadata') or {}
        return (
            bool(response.get('error') or response.get('isError'))
            or response.get('success') is False
            or response.get('exit_code', 0) != 0
            or (isinstance(metadata, dict) and metadata.get('exit_code', 0) != 0)
            or toolFailed(response.get('output'))
        )
    if isinstance(response, str) and re.match(r'(?:Exit code:|Process exited with code)\s*[1-9]\d*', response.lstrip()):
        return True
    return isinstance(response, str) and response.lstrip().lower().startswith(
        ('failed', 'error', 'apply_patch verification failed'),
    )


if __name__ == '__main__':
    sys.exit(main())
