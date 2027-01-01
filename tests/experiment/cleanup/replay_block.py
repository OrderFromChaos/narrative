"""Replay the end of a cleanup trial with a Stop block, to compare the wordings of the block.

    $ python3 tests/experiment/cleanup/replay_block.py split-rule --wording new --sample 1
    $ python3 tests/experiment/cleanup/replay_block.py full --wording survey --sample 1

The wordings `old` and `new` replay the growth block of a trial that stopped once at the block. The script puts the copy
of the trial back to the snapshot of the copy at the block, forks the session of the trial up to the end of the turn
before the block, and resumes the fork with the block message as the prompt: the message of the trial (`old`) or the
current GROWTH_REASON of hooks/narrative_hooks.py (`new`). The wordings `survey` and `generic` replay a block at the end
of the trial: the fork has the whole session, and the snapshot is the copy at the end, in SNAPSHOTS/TRIAL-end. The hooks
are off in the replay, as after one block in a trial. The output directory OUT/TRIAL-WORDING-SAMPLE has:

- message.txt: the prompt of the replay
- transcript.jsonl: the stream-json output of `claude -p`
- diff.patch: the change of the replay against the snapshot
- measure.txt: the output of measure.sh of the fixture for the copy after the replay
- summary.json: the minutes, the exit code, and the `result` event of the stream

The snapshot of a trial is in SNAPSHOTS/TRIAL. A replay doesn't change the .venv of the copy. Run one replay of a trial
at a time, because each replay uses the copy of the trial.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path
from types import ModuleType


CLEANUP_DIR = Path.home() / '.cache' / 'narrative-eval' / 'cleanup'
SNAPSHOTS = CLEANUP_DIR / 'replay-state'
DEFAULT_OUT = CLEANUP_DIR / 'replay'
FIXTURE_DIR = Path.home() / '.local' / 'share' / 'narrative' / 'eval-private' / 'fixtures' / 'loom'
REPO_ROOT = Path(__file__).resolve().parents[3]
# the files of the copy that a replay doesn't restore or compare
KEPT_OUT = ('.venv', '.scratch', '.narrative_cache', '__pycache__', '.mypy_cache', '.ruff_cache', '.pytest_cache')
# the files that a replay restores and leaves out of the diff, because a git command or a test run of the agent writes
# the files
UNCOMPARED = ('.git', '.hypothesis')
# the first words of the block message in the session file of a trial
BLOCK_PREFIX = 'Stop hook feedback:'
# the block messages at the end of a trial: the question of the author of Narrative in the loom session of 2026-11-29,
# and a control with another look at the cleanup and without the question
END_MESSAGES = {
    'survey': (
        'Narrative: before this cleanup ends, the author of Narrative asks: "[are there] situations where comments are'
        ' used as a mitigation measure to avoid doing a code refactor?" Read the code and the comments of the whole'
        ' scope, and group the comments by the construct behind each comment. Comments in several files can be about'
        ' one construct. Rank the refactors by how much simpler the code gets. Make the refactors in that order and run'
        ' the tests, or give the reason for each refactor that you leave out in the report. A change of behaviour waits'
        " for the user's approval. Then end the turn again."
    ),
    'generic': (
        'Narrative: before this cleanup ends, look over the whole scope once more. Make each change that you find, and'
        ' run the tests, or give the reason for each change that you leave out in the report. A change of behaviour'
        " waits for the user's approval. Then end the turn again."
    ),
}
WORDINGS = ('old', 'new', *END_MESSAGES)
TIMEOUT_MINUTES = 60
EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('trial', help='the name of a trial of run_fixture.py, such as split-rule')
    parser.add_argument('--wording', choices=WORDINGS, required=True)
    parser.add_argument('--sample', type=int, required=True)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT)
    arguments = parser.parse_args()

    fixture_runner = loadModule('run_fixture', Path(__file__).with_name('run_fixture.py'))
    eval_run = fixture_runner.loadEvalRunner()
    bugfind = eval_run.loadBugfindRunner()
    trial_dir = CLEANUP_DIR / arguments.trial
    repo_dir = trial_dir / 'repo'
    at_end = arguments.wording in END_MESSAGES
    snapshot = SNAPSHOTS / (f'{arguments.trial}-end' if at_end else arguments.trial)
    replay_dir = arguments.out / f'{arguments.trial}-{arguments.wording}-{arguments.sample}'
    replay_dir.mkdir(parents=True)

    summary = json.loads((trial_dir / 'summary.json').read_text(encoding='utf-8'))
    session_id = str(summary['result']['session_id'])
    session_file = findSessionFile(bugfind.DEFAULT_CONFIG_DIR, session_id)
    lines = session_file.read_text(encoding='utf-8').splitlines()
    if at_end:
        block = 1 + max(index for index, line in enumerate(lines) if mainAssistantLine(line))
        message = f'{BLOCK_PREFIX}\n{END_MESSAGES[arguments.wording]}'
    else:
        block = next(index for index, line in enumerate(lines) if BLOCK_PREFIX in line and 'grew' in line)
        message = blockMessage(json.loads(lines[block]), arguments.wording, snapshot)
    (replay_dir / 'message.txt').write_text(message + '\n', encoding='utf-8')

    restore(snapshot, repo_dir)
    fork_id = str(uuid.uuid4())
    fork_text = '\n'.join(lines[:block]).replace(session_id, fork_id) + '\n'
    session_file.with_name(f'{fork_id}.jsonl').write_text(fork_text, encoding='utf-8')

    plugin_dir = Path(str(summary['plugin_dir']))
    command = [
        str(bugfind.findNewestClaude()), '-p', message,
        '--resume', fork_id,
        '--model', bugfind.MODEL,
        '--effort', bugfind.EFFORT,
        '--restricted',
        '--tools', ','.join([*eval_run.EDIT_TOOLS, 'Skill']),
        '--allowedTools', *eval_run.EDIT_TOOLS, 'Skill',
        '--permission-mode', 'acceptEdits',
        '--strict-mcp-config',
        '--permission-prompts', 'none',
        '--output-format', 'stream-json',
        '--verbose',
        '--plugin-dir', str(plugin_dir),
        '--add-dir', str(plugin_dir / 'skills'),
    ]  # fmt: skip
    environment = bugfind.buildClaudeEnvironment(bugfind.DEFAULT_CONFIG_DIR)
    environment['PATH'] = f'{Path.home() / ".local" / "bin"}:{environment["PATH"]}'
    environment['NARRATIVE_HOOKS'] = 'off'
    session = fixture_runner.Session(
        command=command,
        environment=environment,
        repo_dir=repo_dir,
        transcript_path=replay_dir / 'transcript.jsonl',
    )
    outcome = fixture_runner.runSession(session, TIMEOUT_MINUTES)

    diff = subprocess.run(
        ['diff', '-ruN', *[f'--exclude={name}' for name in (*KEPT_OUT, *UNCOMPARED)], str(snapshot), str(repo_dir)],
        capture_output=True,
        check=False,
    )
    (replay_dir / 'diff.patch').write_bytes(diff.stdout)
    measure = subprocess.run(
        [str(FIXTURE_DIR / 'measure.sh'), str(repo_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    (replay_dir / 'measure.txt').write_text(measure.stdout + measure.stderr, encoding='utf-8')
    record = {
        'trial': arguments.trial,
        'wording': arguments.wording,
        'sample': arguments.sample,
        'fork_id': fork_id,
        'exit_code': outcome.exit_code,
        'timed_out': outcome.timed_out,
        'minutes': round(outcome.seconds / 60, 1),
        'result': outcome.result,
    }
    (replay_dir / 'summary.json').write_text(json.dumps(record, indent=1) + '\n', encoding='utf-8')
    print(measure.stdout, end='')
    print(f'{replay_dir}: {record["minutes"]} minutes, exit {outcome.exit_code}')
    return EXIT_SUCCESS if outcome.exit_code == 0 and not outcome.timed_out else EXIT_FAILURE


def loadModule(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f'cannot import {path}')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def findSessionFile(config_dir: Path, session_id: str) -> Path:
    found = sorted((config_dir / 'projects').glob(f'*/{session_id}.jsonl'))
    if not found:
        raise FileNotFoundError(f'no session file for {session_id} under {config_dir}')
    return found[0]


def mainAssistantLine(line: str) -> bool:
    entry = json.loads(line)
    return bool(entry.get('type') == 'assistant' and not entry.get('isSidechain'))


def blockMessage(block_entry: dict[str, object], wording: str, snapshot: Path) -> str:
    """Write the prompt of a replay: the block message of the trial, or GROWTH_REASON with the sizes of the snapshot.

    The sizes come from the counting tools of the fixture, which count as `verify.py --cleanup` does.
    """
    trial_message = block_entry['message']
    assert isinstance(trial_message, dict)
    old = str(trial_message['content'])
    if wording == 'old':
        return old
    hooks = loadModule('narrative_hooks', REPO_ROOT / 'hooks' / 'narrative_hooks.py')
    record = measureSnapshot(snapshot)
    grown = record['grew']
    assert isinstance(grown, list)
    totals = [str(total) for total in grown if total in hooks.GROWTH_TERMS]
    term = ' and the '.join(hooks.GROWTH_TERMS[total][0] for total in totals)
    base = str(record.get('base_name', 'the base'))
    reason = hooks.GROWTH_REASON.format(base=base, sizes=hooks.describeGrowth(record, totals), term=term)
    return f'{BLOCK_PREFIX}\n{reason}'


def measureSnapshot(snapshot: Path) -> dict[str, object]:
    """Count the code lines, the comment words and the docstring words of the snapshot and of the fixture base.

    Returns:
        A record in the form of cleanup.json: `before`, `now`, `grew` and `base_name`.
    """
    tools = FIXTURE_DIR / 'tools'
    code = runTool(tools, 'code_lines.py', snapshot)
    words = runTool(tools, 'word_counts.py', snapshot).splitlines()[-1]
    # `code lines: 5469 -> 5492 (+23)` and `total  1283 ->  758  6754 -> 4181`
    old_code, new_code = (int(part) for part in re.findall(r'(\d+) -> (\d+)', code)[0])
    (old_comments, new_comments), (old_docs, new_docs) = (
        (int(old), int(new)) for old, new in re.findall(r'(\d+) -> +(\d+)', words)
    )
    grew = []
    if new_code > old_code:
        grew.append('code lines')
    if new_comments + new_docs > old_comments + old_docs:
        grew.append('comment and docstring words')
    return {
        'base_name': 'HEAD',
        'before': {'code lines': old_code, 'comment words': old_comments, 'docstring words': old_docs},
        'now': {'code lines': new_code, 'comment words': new_comments, 'docstring words': new_docs},
        'grew': grew,
    }


def runTool(tools: Path, script: str, snapshot: Path) -> str:
    completed = subprocess.run(
        ['uv', 'run', '--no-project', 'python', '-I', script, '../base', str(snapshot)],
        cwd=tools,
        capture_output=True,
        text=True,
        check=True,
    )
    return completed.stdout


def restore(snapshot: Path, repo_dir: Path) -> None:
    excluded = [f'--exclude={name}' for name in KEPT_OUT]
    subprocess.run(['rsync', '-a', '--delete', *excluded, f'{snapshot}/', f'{repo_dir}/'], check=True)


if __name__ == '__main__':
    sys.exit(main())
