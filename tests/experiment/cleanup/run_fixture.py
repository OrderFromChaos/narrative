"""Run one `claude -p` session on a fresh copy of a fixture repository. The session has the nar plugin of one version.

The plugin has the skills and the hooks of the version, so a trial is a test of the hooks too. The session uses the
isolated login of tests/experiment/bugfind/run.py and runs in a directory outside this repository. So the user's
CLAUDE.md, memory and plugins don't reach the session. After the session, the fixture's `measure.sh` runs on the copy.

Usage:
    $ python3 tests/experiment/cleanup/run_fixture.py FIXTURE_DIR --source master --name baseline --prompt-file PROMPT
    $ python3 tests/experiment/cleanup/run_fixture.py FIXTURE_DIR --source worktree --name test --prompt-file PROMPT
    $ python3 tests/experiment/cleanup/run_fixture.py FIXTURE_DIR --source master --name plan-a --plan \\
        --prompt-file PROMPT
    $ python3 tests/experiment/cleanup/run_fixture.py FIXTURE_DIR --source none --name control --prompt-file PROMPT

FIXTURE_DIR has `new_run.sh DEST`, which makes DEST a git repository with one commit of the base, and `measure.sh DEST`,
which prints the measurements of a copy. `--source` is a git ref of this repository, or `worktree` for the files of the
working tree. The skills of `worktree` are the skills that build_skills.py wrote. A session of `none` doesn't have a
plugin or the Skill tool. The output directory OUT/NAME has:

    repo/              the copy of the fixture after the session
    prompt.txt         the prompt of the session
    transcript.jsonl   the stream-json output of `claude -p`
    diff.patch         the change of the session against the base commit, with new files
    measure.txt        the output of measure.sh
    summary.json       the source, the minutes, the cost and the token counts of the session
    plan.md            with --plan, the last plan file that the session wrote

When --plan is given, the session runs in plan mode. Claude Code then refuses a write of each file but the plan file, so
the prompt leaves out the sentence on writes inside the copy.

Exit codes:
    0  the session ended, and measure.sh ran
    1  the session failed or timed out. The copy and the logs stay for a look
    2  the fixture, the source or the login was unusable
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType


REPO_ROOT = Path(__file__).resolve().parents[3]
EVAL_RUN_PATH = REPO_ROOT / 'tests' / 'eval' / 'run.py'
DEFAULT_OUT_DIR = Path.home() / '.cache' / 'narrative-eval' / 'cleanup'
WORKTREE_SOURCE = 'worktree'
NO_PLUGIN_SOURCE = 'none'
PLUGIN_PARTS = ('skills', 'hooks', 'agents', 'verify.py', 'core', 'lang')
DEFAULT_TIMEOUT_MINUTES = 180
PLAN_MODE_EDIT_TOOLS = ('Edit', 'Write', 'NotebookEdit')
# the confinement sentence of tests/eval/run.py, less the folders of the skill and the lint venv
CONFINEMENT_WITHOUT_PLUGIN = 'Read and write files only inside this directory, and put any scratch file here.'
EXIT_SUCCESS = 0
EXIT_FAILURE = 1
EXIT_UNUSABLE = 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('fixture_dir', type=Path)
    parser.add_argument(
        '--source',
        required=True,
        help=f'a git ref of this repository, {WORKTREE_SOURCE}, or {NO_PLUGIN_SOURCE}',
    )
    parser.add_argument('--name', required=True, help='the name of the trial, and of its output directory')
    parser.add_argument('--prompt-file', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument('--timeout-minutes', type=int, default=DEFAULT_TIMEOUT_MINUTES)
    parser.add_argument('--dry-run', action='store_true', help='build the plugin and the copy, and call no model')
    parser.add_argument('--plan', action='store_true', help='run the session in plan mode, and save the plan file')
    parser.add_argument(
        '--allow-dir',
        action='append',
        default=[],
        type=Path,
        metavar='DIR',
        help='a folder outside the copy that the session may read and write, such as a build cache',
    )
    parser.add_argument(
        '--env',
        action='append',
        default=[],
        metavar='NAME=VALUE',
        help='a variable for the environment of the session, such as CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1',
    )
    parser.add_argument(
        '--no-confinement',
        action='store_true',
        help='leave the sentences on the folders that the session may use out of the prompt, as in a sandbox',
    )
    parser.add_argument(
        '--wrapper',
        type=Path,
        help='a program that runs the `claude -p` command given as its arguments, such as a sandbox',
    )
    arguments = parser.parse_args()

    trial_dir: Path = arguments.out / arguments.name
    if trial_dir.exists():
        print(f'run_fixture.py: {trial_dir} exists already. Give a new --name', file=sys.stderr)
        return EXIT_UNUSABLE
    try:
        eval_run = loadEvalRunner()
        bugfind = eval_run.loadBugfindRunner()
        plugin_dir = None
        if arguments.source != NO_PLUGIN_SOURCE:
            plugin_dir = buildPlugin(arguments.source, arguments.out / 'plugins')
        session = prepareSession(eval_run, bugfind, plugin_dir, arguments, trial_dir)
    except SetupError as exc:
        print(f'run_fixture.py: {exc}', file=sys.stderr)
        return EXIT_UNUSABLE
    if arguments.dry_run:
        print(f'{trial_dir}: plugin {plugin_dir}, copy ready, no session')
        return EXIT_SUCCESS

    outcome = runSession(session, arguments.timeout_minutes)
    writeDiff(session.repo_dir, trial_dir / 'diff.patch')
    measure = subprocess.run(
        [str(arguments.fixture_dir / 'measure.sh'), str(session.repo_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    (trial_dir / 'measure.txt').write_text(measure.stdout + measure.stderr, encoding='utf-8')
    plan_path = lastPlanPath(session.transcript_path) if arguments.plan else None
    if plan_path is not None and plan_path.is_file():
        shutil.copyfile(plan_path, trial_dir / 'plan.md')
    summary = {
        'name': arguments.name,
        'source': arguments.source,
        'plugin_dir': str(plugin_dir) if plugin_dir is not None else None,
        'exit_code': outcome.exit_code,
        'timed_out': outcome.timed_out,
        'plan_path': str(plan_path) if plan_path is not None else None,
        'minutes': round(outcome.seconds / 60, 1),
        'result': outcome.result,
    }
    (trial_dir / 'summary.json').write_text(json.dumps(summary, indent=1) + '\n', encoding='utf-8')
    print(measure.stdout, end='')
    print(f'{trial_dir}: {summary["minutes"]} minutes, exit {outcome.exit_code}')
    return EXIT_SUCCESS if outcome.exit_code == 0 and not outcome.timed_out else EXIT_FAILURE


def loadEvalRunner() -> ModuleType:
    """Import tests/eval/run.py by path as the module eval_run.

    The runner uses the session settings and the bugfind loader.

    Raises:
        SetupError: tests/eval/run.py can't be imported.
    """
    # tests/eval/run.py imports the modules beside tests/eval/run.py by bare name
    sys.path.insert(0, str(EVAL_RUN_PATH.parent))
    spec = importlib.util.spec_from_file_location('eval_run', EVAL_RUN_PATH)
    if spec is None or spec.loader is None:
        raise SetupError(f'cannot import {EVAL_RUN_PATH}')
    module = importlib.util.module_from_spec(spec)
    # dataclass() reads the module of each class from sys.modules while the class is created
    sys.modules['eval_run'] = module
    spec.loader.exec_module(module)
    return module


def buildPlugin(source: str, plugins_dir: Path) -> Path:
    """Build a plugin named nar from the skills and the hooks of a git ref, or of the working tree.

    A skill whose SKILL.md runs a command at load, such as `code`, needs the whole repository, so the plugin leaves the
    skill out. A plugin directory that already exists for the same files is reused.

    Raises:
        SetupError: The ref doesn't resolve, or the skills of the working tree differ from what build_skills.py writes.
    """
    # a staging directory for each process, so trials that start together don't share one
    staging = plugins_dir / f'nar-{source.replace("/", "-")}.{os.getpid()}.partial'
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)
    if source == WORKTREE_SOURCE:
        check = subprocess.run(
            [sys.executable, str(REPO_ROOT / 'build_skills.py'), '--check'],
            capture_output=True,
            text=True,
            check=False,
        )
        if check.returncode != 0:
            raise SetupError(f'skills/ is stale. Run build_skills.py first: {check.stdout.strip()}')
        for part in PLUGIN_PARTS:
            if (REPO_ROOT / part).is_dir():
                shutil.copytree(REPO_ROOT / part, staging / part, ignore=shutil.ignore_patterns('__pycache__', 'tests'))
            elif (REPO_ROOT / part).is_file():
                shutil.copyfile(REPO_ROOT / part, staging / part)
    else:
        # a ref from before the agent types doesn't have agents/, and git archive fails on a missing path
        parts = [part for part in PLUGIN_PARTS if refHasPath(source, part)]
        archive = subprocess.run(
            ['git', '-C', str(REPO_ROOT), 'archive', '--format=tar', source, *parts],
            capture_output=True,
            check=False,
        )
        if archive.returncode != 0:
            raise SetupError(f'git archive {source}: {archive.stderr.decode(errors="replace").strip()}')
        archive_path = staging / 'source.tar'
        archive_path.write_bytes(archive.stdout)
        with tarfile.open(archive_path) as source_tar:
            source_tar.extractall(staging, filter='data')
        archive_path.unlink()
    for skill_file in sorted((staging / 'skills').glob('*/SKILL.md')):
        if '!`' in skill_file.read_text(encoding='utf-8'):
            shutil.rmtree(skill_file.parent)
    (staging / '.claude-plugin').mkdir()
    (staging / '.claude-plugin' / 'plugin.json').write_text('{"name": "nar"}\n', encoding='utf-8')
    plugin_dir = plugins_dir / f'nar-{source.replace("/", "-")}-{hashTree(staging)}'
    try:
        staging.rename(plugin_dir)
    except OSError:
        # another trial built the same plugin first
        shutil.rmtree(staging)
    return plugin_dir


def refHasPath(ref: str, path: str) -> bool:
    probe = subprocess.run(
        ['git', '-C', str(REPO_ROOT), 'cat-file', '-e', f'{ref}:{path}'],
        capture_output=True,
        check=False,
    )
    return probe.returncode == 0


def hashTree(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob('*')):
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode() + b'\0' + path.read_bytes())
    return digest.hexdigest()[:12]


def prepareSession(
    eval_run: ModuleType,
    bugfind: ModuleType,
    plugin_dir: Path | None,
    arguments: argparse.Namespace,
    trial_dir: Path,
) -> Session:
    """Make the copy of the fixture, write the prompt, and build the `claude -p` command and the environment of the
    command.

    Raises:
        SetupError: The login, the fixture script or the prompt file is missing, or the fixture script failed.
    """
    config_dir: Path = bugfind.DEFAULT_CONFIG_DIR
    if not arguments.dry_run and not bugfind.loggedIn(config_dir):
        raise SetupError(f'no login in {config_dir}')
    new_run = arguments.fixture_dir / 'new_run.sh'
    if not (new_run.is_file() and (arguments.fixture_dir / 'measure.sh').is_file()):
        raise SetupError(f'{arguments.fixture_dir} needs new_run.sh and measure.sh')
    if not arguments.prompt_file.is_file():
        raise SetupError(f'no prompt file {arguments.prompt_file}')
    trial_dir.mkdir(parents=True)
    repo_dir = trial_dir / 'repo'
    made = subprocess.run([str(new_run), str(repo_dir)], capture_output=True, text=True, check=False)
    if made.returncode != 0:
        raise SetupError(f'{new_run} failed: {made.stderr.strip()}')

    prompt = arguments.prompt_file.read_text(encoding='utf-8').strip()
    tools = [*eval_run.EDIT_TOOLS] if plugin_dir is None else [*eval_run.EDIT_TOOLS, 'Skill']
    allowed_tools = tools
    permission_mode = 'acceptEdits'
    if arguments.plan:
        tools.append('ExitPlanMode')
        # Claude Code doesn't document whether Claude Code checks an edit tool with an allow rule in plan mode, a skip
        # of the check assumed
        allowed_tools = [tool for tool in tools if tool not in PLAN_MODE_EDIT_TOOLS]
        permission_mode = 'plan'
    elif not arguments.no_confinement:
        confinement = CONFINEMENT_WITHOUT_PLUGIN
        if plugin_dir is not None:
            confinement = eval_run.EDIT_CONFINEMENT.format(
                plugin_dir=plugin_dir,
                lint_venv=eval_run.LINT_VENV,
            )
        prompt = f'{prompt} {confinement}'
    if arguments.allow_dir and not (arguments.plan or arguments.no_confinement):
        prompt = f'{prompt} You may also read and write files in {", ".join(map(str, arguments.allow_dir))}.'
    (trial_dir / 'prompt.txt').write_text(prompt + '\n', encoding='utf-8')
    claude_binary: Path = bugfind.findNewestClaude() if not arguments.dry_run else Path('claude')
    command = [
        str(claude_binary), '-p', prompt,
        '--model', bugfind.MODEL,
        '--effort', bugfind.EFFORT,
        '--restricted',
        '--tools', ','.join(tools),
        '--allowedTools', *allowed_tools,
        '--permission-mode', permission_mode,
        '--strict-mcp-config',
        '--permission-prompts', 'none',
        '--output-format', 'stream-json',
        '--verbose',
    ]  # fmt: skip
    if plugin_dir is not None:
        command += ['--plugin-dir', str(plugin_dir), '--add-dir', str(plugin_dir / 'skills')]
    for allowed_dir in arguments.allow_dir:
        command += ['--add-dir', str(allowed_dir)]
    if arguments.wrapper is not None:
        command = [str(arguments.wrapper), *command]
    environment: dict[str, str] = bugfind.buildClaudeEnvironment(config_dir)
    # uv, ruff and the other tools of the user are in ~/.local/bin. A normal session has the folder on PATH too
    environment['PATH'] = f'{Path.home() / ".local" / "bin"}:{environment["PATH"]}'
    # claude -p kills a background subagent after 10 minutes in which the lead agent doesn't take a turn. A trial whose
    # lead agent starts the hunt subagents in the background and then ends the turn stops without a change. claude runs
    # each subagent in the foreground when the variable is set, so the lead agent waits for each report
    environment['CLAUDE_CODE_DISABLE_BACKGROUND_TASKS'] = '1'
    for setting in arguments.env:
        name, separator, value = setting.partition('=')
        if not (name and separator):
            raise SetupError(f'--env {setting}: give NAME=VALUE')
        environment[name] = value
    return Session(
        command=command,
        environment=environment,
        repo_dir=repo_dir,
        transcript_path=trial_dir / 'transcript.jsonl',
    )


def runSession(session: Session, timeout_minutes: int) -> Outcome:
    """Run the session at nice 10, and write the stream-json output to the transcript file.

    Returns:
        The exit code, the time, and the `result` event of the stream, or None when the stream doesn't have one.
    """
    started = time.monotonic()
    with session.transcript_path.open('wb') as transcript:
        process = subprocess.Popen(  # noqa: S603 - the command is built from constants and the arguments
            ['nice', '-n', '10', *session.command],
            cwd=session.repo_dir,
            env=session.environment,
            stdout=transcript,
            stderr=subprocess.STDOUT,
        )
        try:
            exit_code = process.wait(timeout=timeout_minutes * 60)
            timed_out = False
        except subprocess.TimeoutExpired:
            process.kill()
            exit_code = process.wait()
            timed_out = True
    result = None
    for line in session.transcript_path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('{') and '"type":"result"' in line.replace(' ', ''):
            result = json.loads(line)
    return Outcome(exit_code=exit_code, timed_out=timed_out, seconds=time.monotonic() - started, result=result)


def lastPlanPath(transcript_path: Path) -> Path | None:
    """Find the file of the last Write or Edit of the session into a `plans` directory.

    Claude Code puts the path of the plan file in the prompt of plan mode. The plan file is in the `plans` directory of
    the config directory.
    """
    plan_path = None
    for line in transcript_path.read_text(encoding='utf-8', errors='replace').splitlines():
        if not line.startswith('{'):
            continue
        event = json.loads(line)
        if event.get('type') != 'assistant':
            continue
        for block in event['message']['content']:
            if block.get('type') == 'tool_use' and block['name'] in PLAN_MODE_EDIT_TOOLS:
                file_path = Path(block['input'].get('file_path', ''))
                if file_path.parent.name == 'plans':
                    plan_path = file_path
    return plan_path


def writeDiff(repo_dir: Path, diff_path: Path) -> None:
    # intent-to-add puts each new file of the session in the diff against the base commit
    subprocess.run(['git', '-C', str(repo_dir), 'add', '-A', '-N'], check=True, capture_output=True)
    diff = subprocess.run(['git', '-C', str(repo_dir), 'diff', 'HEAD'], check=True, capture_output=True)
    diff_path.write_bytes(diff.stdout)


### vocabulary #########################################################################################################


@dataclass(frozen=True)
class Session:
    command: list[str]
    environment: dict[str, str]
    repo_dir: Path
    transcript_path: Path


@dataclass(frozen=True)
class Outcome:
    exit_code: int
    timed_out: bool
    seconds: float
    result: dict[str, object] | None


class SetupError(RuntimeError):
    pass


if __name__ == '__main__':
    sys.exit(main())
