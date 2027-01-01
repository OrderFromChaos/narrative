"""Select the user's past sessions for the replay baseline, and write the selection and the prompts to a private folder.

A session is kept when Claude edited a `.py` file in turn 1, 2 or 3, the folder of the session is in a git repository
outside the Narrative repositories, and the repository has a commit before the start of the session. The prompt is the
prompt of the turn of the first `.py` edit. replay_select.py leaves out a session whose prompt has an image, an absolute
path outside the folder of the session, a slash command, the word Narrative, or a request for an act outside the
repository. Of the sessions with one prompt text in one repository, such as the forks of a session, replay_select.py
keeps the earliest.

`selection.jsonl` in the output folder has a line for each kept session. `prompts/SESSION.txt` has the prompt of a
session without the `/nar:` commands. stdout has counts only, so the output of a run can go on a page.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/replay_select.py
    $ python3 tests/benchmark/readme-tables-2026-12/replay_select.py --out ~/.local/share/narrative/eval-private/replay
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


PROJECTS_DIR = Path.home() / '.claude' / 'projects'
DEFAULT_OUT_DIR = Path.home() / '.local' / 'share' / 'narrative' / 'eval-private' / 'replay'
NARRATIVE_REPOSITORIES = frozenset({'narrative-python', 'improved-ai-code-style', 'narrative-java'})
NARRATIVE_DATA_DIR = Path.home() / '.local' / 'share' / 'narrative'
LAST_PROMPT_TURN = 3
# a shorter prompt, such as `continue` or `re-ask plan`, answers an earlier reply and doesn't stand alone
MIN_PROMPT_CHARS = 40
EDIT_TOOLS = frozenset({'Edit', 'Write', 'MultiEdit'})
# matches:
# `/home/order/x/.claude/worktrees/brave-bohr-1a2b3c`
WORKTREE_FOLDER = re.compile(r'^(?P<main>.*?)/\.claude/worktrees/[^/]+')
# matches:
# `<command-name>/nar:python</command-name>`
COMMAND_NAME = re.compile(r'<command-name>(?P<name>[^<]*)</command-name>')
COMMAND_ARGS = re.compile(r'<command-args>(?P<args>.*?)</command-args>', re.S)
NAR_COMMAND = re.compile(r'(?<![\w/])/nar:[\w-]+')
# an absolute path or a path from the home folder
# matches:
# `/home/order/data`
# `~/.config`
ABSOLUTE_PATH = re.compile(r'(?<![\w.])(?:/home/\w+|~)/[^\s`\'")\]]*')
# a prompt about the Narrative skill, or a command of a skill that the isolated login doesn't have, such as `/narrative`
# before the rename of the skill
# matches:
# `/narrative fix the comments`
# `run the narrative checks`
SKILL_PROMPT = re.compile(r'^\s*/[\w:-]+|\bnarrative\b', re.IGNORECASE)
# a request for an act outside the repository
# matches:
# `push the branch`
# `open a PR`
OUTWARD_ACT = re.compile(
    r'\b(?:push|pull request|PR|gh|send|post|email|discord|slack|deploy|publish|release|upload)\b',
    re.IGNORECASE,
)
# matches:
# `~/.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/instances/GTNH_2.8.4`
# `$HOME/.local/share/PrismLauncher/instances/GTNH_2.8.4`
# rejects:
# `~/.local/share/PrismLauncher/instances/*`
PRISM_INSTANCE = re.compile(
    r'(?P<path>(?:~|\$HOME|/home/\w+)/[^\s\'"]*PrismLauncher/instances/[^/\s\'"*]+)(?![^\s/]*\*)',
)
GAME_COMMAND = re.compile(r'\b(?:gamescope|prismlauncher|PrismLauncher|runClient|runServer)\b')
GRADLE_COMMAND = re.compile(r'\bgradlew?\b')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT_DIR)
    arguments = parser.parse_args()

    funnel: collections.Counter[str] = collections.Counter()
    selected: list[Selection] = []
    prompts: dict[str, str] = {}
    repository_of_folder: dict[str, Path | None] = {}
    seen_prompts: set[tuple[Path, str]] = set()
    transcripts = sorted(PROJECTS_DIR.glob('*/*.jsonl'))
    funnel['top-level sessions'] = len(transcripts)
    sessions = [(transcript, session) for transcript in transcripts if (session := readSession(transcript))]
    # sessions sort by start, so that the earliest session of a prompt text passes the check of an earlier session's
    # prompt
    by_start = sorted(sessions, key=lambda pair: pair[1].started_at)
    for transcript, session in by_start:
        if session.first_py_turn is None:
            continue
        funnel['Claude edited a .py file'] += 1
        if session.cwd not in repository_of_folder:
            repository_of_folder[session.cwd] = gitRepository(session.cwd)
        repository = repository_of_folder[session.cwd]
        if repository is None:
            continue
        funnel['the folder is in a git repository'] += 1
        if repository.name in NARRATIVE_REPOSITORIES or NARRATIVE_DATA_DIR in repository.parents:
            continue
        funnel['outside the Narrative repositories and rule tests'] += 1
        base = baseCommit(repository, session.started_at)
        if not base:
            continue
        funnel['a commit before the start'] += 1
        if session.first_py_turn > LAST_PROMPT_TURN:
            continue
        funnel[f'first .py edit in turn 1 to {LAST_PROMPT_TURN}'] += 1
        if session.first_py_turn == 1:
            funnel['first .py edit in turn 1'] += 1
        prompt = session.prompts[session.first_py_turn - 1]
        text = NAR_COMMAND.sub('', prompt.text).strip()
        reason = leaveOutReason(prompt, session.cwd, repository)
        if (repository, text) in seen_prompts:
            reason = 'a prompt of an earlier session'
        seen_prompts.add((repository, text))
        if reason:
            funnel[f'left out: {reason}'] += 1
            continue
        funnel['kept'] += 1
        selected.append(
            Selection(
                session_id=transcript.stem,
                repository=str(repository),
                folder=session.cwd,
                base_commit=base,
                started_at=session.started_at,
                prompt_turn=session.first_py_turn,
                game_instance=session.game_instance,
                ran_game=session.ran_game,
                ran_gradle=session.ran_gradle,
            ),
        )
        prompts[transcript.stem] = text

    (arguments.out / 'prompts').mkdir(parents=True, exist_ok=True)
    lines = ''.join(json.dumps(asdict(selection)) + '\n' for selection in selected)
    (arguments.out / 'selection.jsonl').write_text(lines, encoding='utf-8')
    for session_id, text in prompts.items():
        (arguments.out / 'prompts' / f'{session_id}.txt').write_text(text + '\n', encoding='utf-8')
    for step, count in funnel.items():
        print(f'{count:5}  {step}')
    by_repository = collections.Counter(Path(selection.repository).name for selection in selected)
    print('kept by repository:', ', '.join(f'{name} {count}' for name, count in by_repository.most_common()))
    print(f'game sessions {sum(s.ran_game for s in selected)}, Gradle sessions {sum(s.ran_gradle for s in selected)}')
    return 0


def readSession(transcript: Path) -> Session | None:
    """Read the typed prompts, the start, the folder and the first `.py` edit of a top-level session.

    A typed prompt is a user line with `turnOrigin` `human` where the transcript has the field, and otherwise a user
    line with text and without a tool result. Return None for an unreadable transcript, a line that isn't JSON, or a
    transcript without a typed prompt.
    """
    prompts: list[Prompt] = []
    first_py_turn = None
    game_instance = None
    ran_game = ran_gradle = False
    try:
        lines = [json.loads(line) for line in transcript.read_text(encoding='utf-8').splitlines() if line.strip()]
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    has_origin = any('turnOrigin' in line for line in lines)
    for line in lines:
        if line.get('isSidechain'):
            continue
        if line.get('type') == 'user':
            prompt = typedPrompt(line, has_origin=has_origin)
            if prompt is not None:
                prompts.append(prompt)
        elif line.get('type') == 'assistant' and prompts:
            for block in toolUses(line):
                raw_input = block.get('input')
                tool_input = raw_input if isinstance(raw_input, dict) else {}
                if block['name'] in EDIT_TOOLS and str(tool_input.get('file_path', '')).endswith('.py'):
                    first_py_turn = first_py_turn or len(prompts)
                command = str(tool_input.get('command', '')) if block['name'] == 'Bash' else ''
                ran_game = ran_game or bool(GAME_COMMAND.search(command))
                ran_gradle = ran_gradle or bool(GRADLE_COMMAND.search(command))
                instance = PRISM_INSTANCE.search(command)
                if instance and game_instance is None:
                    game_instance = str(Path(instance['path'].replace('$HOME', '~')).expanduser())
    if not prompts:
        return None
    return Session(
        cwd=prompts[0].cwd,
        started_at=prompts[0].timestamp,
        prompts=prompts,
        first_py_turn=first_py_turn,
        game_instance=game_instance,
        ran_game=ran_game,
        ran_gradle=ran_gradle,
    )


def typedPrompt(line: dict[str, object], *, has_origin: bool) -> Prompt | None:
    if has_origin and line.get('turnOrigin') != 'human':
        return None
    message = line.get('message')
    content = message.get('content') if isinstance(message, dict) else None
    if isinstance(content, str):
        text, has_image = content, False
    elif isinstance(content, list):
        if any(isinstance(part, dict) and part.get('type') == 'tool_result' for part in content):
            return None
        text = '\n'.join(str(part.get('text', '')) for part in content if isinstance(part, dict))
        has_image = any(isinstance(part, dict) and part.get('type') == 'image' for part in content)
    else:
        return None
    if line.get('isMeta') or not text.strip() or text.lstrip().startswith(('<local-command', '<system-reminder')):
        return None
    if command := COMMAND_NAME.search(text):
        args = COMMAND_ARGS.search(text)
        text = f'{command["name"]} {args["args"] if args else ""}'.strip()
    return Prompt(text, has_image, str(line.get('cwd', '')), str(line.get('timestamp', '')))


def toolUses(line: dict[str, object]) -> list[dict[str, object]]:
    message = line.get('message')
    content = message.get('content') if isinstance(message, dict) else None
    if not isinstance(content, list):
        return []
    return [block for block in content if isinstance(block, dict) and block.get('type') == 'tool_use']


def gitRepository(folder: str) -> Path | None:
    """Return the top folder of the git repository of a session folder.

    A worktree folder maps to the main repository.
    """
    worktree = WORKTREE_FOLDER.match(folder)
    path = Path(worktree['main'] if worktree else folder)
    if not path.is_dir():
        return None
    top = subprocess.run(['git', '-C', str(path), 'rev-parse', '--show-toplevel'], capture_output=True, text=True)
    return Path(top.stdout.strip()) if top.returncode == 0 else None


def baseCommit(repository: Path, started_at: str) -> str:
    found = subprocess.run(
        ['git', '-C', str(repository), 'rev-list', '-1', f'--before={started_at}', '--all'],
        capture_output=True,
        text=True,
    )
    return found.stdout.strip()


def leaveOutReason(prompt: Prompt, folder: str, repository: Path) -> str | None:
    if len(NAR_COMMAND.sub('', prompt.text).strip()) < MIN_PROMPT_CHARS:
        return 'a prompt of under 40 characters'
    if prompt.has_image:
        return 'an image in the prompt'
    if SKILL_PROMPT.search(NAR_COMMAND.sub('', prompt.text)):
        return 'a skill command or the Narrative skill in the prompt'
    for path in ABSOLUTE_PATH.findall(prompt.text):
        expanded = str(Path(path).expanduser())
        if not (expanded.startswith(folder) or expanded.startswith(str(repository))):
            return 'an absolute path outside the folder'
    if OUTWARD_ACT.search(NAR_COMMAND.sub('', prompt.text)):
        return 'an act outside the repository'
    return None


### vocabulary #########################################################################################################


@dataclass(frozen=True)
class Prompt:
    text: str
    has_image: bool
    cwd: str
    timestamp: str


@dataclass(frozen=True)
class Session:
    cwd: str
    started_at: str
    prompts: list[Prompt]
    # the number of the typed prompt before the first `.py` edit. The first prompt is 1
    first_py_turn: int | None
    game_instance: str | None
    ran_game: bool
    ran_gradle: bool


@dataclass(frozen=True)
class Selection:
    session_id: str
    repository: str
    folder: str
    base_commit: str
    started_at: str
    prompt_turn: int
    game_instance: str | None
    ran_game: bool
    ran_gradle: bool


if __name__ == '__main__':
    sys.exit(main())
