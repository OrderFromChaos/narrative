"""Refuse a tool call or a turn end when the agent skips a step of the Narrative procedures, with Claude Code hooks.

The skill text asks for the steps of Procedures. After a Narrative skill is loaded in the session, these calls and turn
ends are refused:

- before a shell command: `verify.py` output piped to `grep`, `head`, `tail`, `sed`, `awk` or a similar filter,
  `grep -v` over finding codes, and a check run by hand that `verify.py` also runs: `checks.py`, `javachecks.py`,
  `agentverbs.py`, `ruff check`, `ruff format`, `mypy`, `pylint`, `vermin`, and the spotless, Checkstyle and PMD tasks
  of Gradle. The skill prescribes `javachecks.py --rewrap` and `checks.py --rewrap`, so both are allowed, and so is
  `--help`
- at the end of a turn: a source file of the project edited in this turn after the last `verify.py` run for the language
  of the file, or the review lists of a run of this turn never opened. For a `.py` file, only a run of nar:python
  counts. For a `.java` file, only a run of nar:gtnh without --prose-only counts. For a C, C++, JavaScript, TypeScript,
  Verilog, or SystemVerilog file, only a run of nar:core counts. A run of nar:page checks no source file. Lists that the
  run did not write, such as after an exit 2 or during a run in the background, need no read
- at the end of a cleanup: in a cleanup, an edit counts as checked only after a later run with --cleanup, so a run
  without the flag doesn't skip the measurement. When the totals of the last --cleanup run of the turn grew, or a file
  differs from the base and the code of each file is the same as at the base, the end of the turn is refused, with the
  background of the rule. The agent can keep a growth and give the reason in the report. When the last --cleanup run of
  the turn wrote the review lists and didn't write cleanup.json, the run didn't measure the cleanup, and the end of the
  turn is refused too
- at a prompt of the user with `/nar:cleanup-off`: the end of the cleanup of the session. Claude can't run the command,
  because the skill `cleanup-off` has `disable-model-invocation`
- at the end of a subagent: the same tests, over the events of that subagent only
- each refusal at the end of a turn: once in the turn, so the agent can stop a turn to ask the user a question. A
  refusal of another Stop hook doesn't stop the tests of this hook. A cleanup with the same code as the base gets one
  refusal for each base, and a growth gets a new refusal only for a new base or a larger total
- after nar:pr is loaded, before `gh pr create` or `gh pr edit`: a body given inline with --body, and a --body-file
  without a `verify.py` run on the file after the last edit of the file. verify.py reads a file, so an inline body is
  never checked
- after compaction: a reminder to load the Narrative skills again, because the summary has no rules

A `verify.py` run is a Python run of the `verify.py` in the folder of a Narrative skill. A script of the project named
verify.py, and a read of a file named verify.py, are neither a run nor a refusal. The same rule covers `checks.py`,
`javachecks.py` and `agentverbs.py`.

Every hook does nothing until the session loads a skill of the plugin `nar`, or a skill installed by install.sh. The
tests and the self-consistency passes of the narrative repository run the tools by hand, so in a checkout of the
narrative repository every hook does nothing. With the environment variable `NARRATIVE_HOOKS=off`, every hook does
nothing too.

A hook takes a snapshot of the files of the repository when a session loads the first Narrative skill, and at each
prompt of the user after that. The snapshot is the tree of the tracked and the untracked files. A hook builds the tree
in a temporary index with `git write-tree`. A branch, the stash list, the index and the files stay the same.

A cleanup starts at the first `verify.py --cleanup` run of the session, and at the first --cleanup run after
`/nar:cleanup-off` or after a move of `HEAD`, such as a commit of the user after a review. The base of the cleanup is
the snapshot at the start of the turn of that run, so a feature from an earlier turn stays out of the totals. Before
each --cleanup run, a hook writes the tree id of the base to snapshot.json in the cache directory of the run.
`verify.py` measures the cleanup against the tree.

The log of each session is in the plugin data directory, and has one JSON line for each of these events:
- a skill load
- a snapshot
- an edit
- a `verify.py` run
- a read of the review lists
- a `/nar:cleanup-off`
- the start of a cleanup
- a refusal at the end of a turn

A hook appends to the log, so the hooks of parallel tool calls don't share a file.

Usage, from hooks/hooks.json through the launcher run.sh, with the hook input on stdin. The interpreter is the first
Python 3.11 on PATH:
    $ python3 narrative_hooks.py pre-tool
    $ python3 narrative_hooks.py post-tool
    $ python3 narrative_hooks.py stop
    $ python3 narrative_hooks.py subagent-stop
    $ python3 narrative_hooks.py user-prompt
    $ python3 narrative_hooks.py session-start

Exit codes:
    0  always. A refusal is JSON on stdout
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path


### standard library only. Claude Code runs this script with the python3 of the machine

# the skill names of the plugin `nar` and of install.sh
NARRATIVE_SKILL = re.compile(
    r'^(?:nar:(?:python|gtnh|core|code|repo|page|proposal|brief|runbook|pr)'
    r'|narrative-(?:python|java|gtnh|core|repo|page|proposal|brief|runbook|pr))$',
)
# the suffixes of the source files that the verify.py of each skill folder checks. The suffixes of `core` are the keys
# of LANGUAGE_OF_SUFFIX in codeprose.py of nar:core, and hooks/tests/run_hooks.py fails when the two lists differ
# fmt: off
CHECKED_SUFFIXES_OF_FOLDER = {
    'python': ('.py',),
    'gtnh': ('.java',),
    'java': ('.java',),
    'core': (
        '.c', '.C', '.c++', '.cc', '.cpp', '.cppm', '.cu', '.cuh', '.cxx', '.h', '.h++', '.hh', '.hpp', '.hxx', '.inl',
        '.ipp', '.ixx', '.tcc', '.tpp',
        '.cjs', '.js', '.jsx', '.mjs', '.cts', '.mts', '.ts', '.tsx',
        '.sv', '.svh', '.v', '.vh',
    ),
    # the verify.py of nar:page checks pages, so a run of nar:page doesn't check a source file
    'page': (),
}
# fmt: on
CHECKED_SUFFIXES = frozenset(suffix for suffixes in CHECKED_SUFFIXES_OF_FOLDER.values() for suffix in suffixes)
# skill names of nar:pr
PR_SKILL = re.compile(r'^(?:nar:pr|narrative-pr)$')
# suffixes of a page that the verify.py of nar:page checks
PAGE_SUFFIXES = frozenset({'.md', '.html', '.htm', '.txt'})
# the files at the root of the narrative repository
NARRATIVE_SOURCE_FILES = ('skills.toml', 'assemble.py', 'build_skills.py')
# the data directory when Claude Code sets no CLAUDE_PLUGIN_DATA, such as a hook in settings.json
FALLBACK_DATA_DIR = Path.home() / '.cache' / 'narrative-hooks'
LISTS_NAME = 'review-lists.txt'
# the cache directory of verify.py in the directory of the run, when the command passes no --cache-dir
DEFAULT_CACHE_DIR = '.narrative_cache'
# the measurements of the last verify.py --cleanup run. The file is beside the review lists
CLEANUP_NAME = 'cleanup.json'
# the snapshot of the cleanup for a verify.py --cleanup run, beside the review lists. verify.py deletes the file
SNAPSHOT_NAME = 'snapshot.json'
# the time limit of the git commands of the snapshot. The timeout of the hook in hooks.json is 10 s, so the hook writes
# the timeout to the log before Claude Code stops the hook
SNAPSHOT_SECONDS = 8.0
OFF_VALUES = frozenset({'off', '0', 'false', 'no'})
# a path argument: in double quotes, in single quotes, or with no space
PATH_ARGUMENT = r'("[^"]+"|\'[^\']+\'|[^\s;&|]+)'
# matches:
# `cd mod && python3 skills/gtnh/verify.py`
CD = re.compile(r'(?:^|[;&]\s*)cd\s+' + PATH_ARGUMENT)
# matches:
# `--cache-dir /tmp/narrative`
# `--cache-dir="build/narrative cache"`
CACHE_DIR = re.compile(r'--cache-dir[\s=]+' + PATH_ARGUMENT)

# a redirect of one stream into another, such as `2>&1`. The `&` of such a redirect is not a command separator
STREAM_REDIRECT = re.compile(r'\d*>&\d+')
# a Python interpreter, then a script in the folder of a Narrative skill: skills/python, skills/gtnh, skills/core, or
# skills/page of the plugin and of the repository, a folder of install.sh, or the skill folder variable of SKILL.md.
# `${CLAUDE_SKILL_DIR}` is the folder of nar:python, nar:gtnh, nar:core, or nar:page, so a run through
# `${CLAUDE_SKILL_DIR}` counts for every suffix of CHECKED_SUFFIXES
SKILL_SCRIPT = (
    r'\bpython[\d.]*(?:\.exe)?\s+(?:-\w+\s+)*["\']?\S*?'
    r'(?P<folder>skills[/\\](?:python|gtnh|core|page)|narrative-(?:python|java|gtnh|core|page)'
    r'|\$\{?CLAUDE_SKILL_DIR\}?)[/\\]'
)
# the option of the verify.py of nar:gtnh that skips Gradle. The verify.py of nar:python doesn't have the option
PROSE_ONLY = re.compile(r'--prose-only\b')
# matches:
# `python3 "${CLAUDE_SKILL_DIR}/verify.py" .`
# `~/.local/share/narrative/lintenv/bin/python ~/.claude/plugins/cache/narrative/nar/1a2b/skills/python/verify.py`
# rejects:
# `cat skills/python/verify.py`
# `python3 tools/verify.py --all`
VERIFY_RUN = re.compile(SKILL_SCRIPT + r'verify\.py\b')
# matches:
# `python3 skills/python/verify.py . | tail -5`
# `python3 skills/gtnh/verify.py --since HEAD |& grep NAR`
# rejects:
# `python3 skills/python/verify.py . > out.txt; tail out.txt`
# `python3 skills/python/verify.py . || echo failed`
VERIFY_PIPE = re.compile(
    SKILL_SCRIPT + r'verify\.py\b[^;&|\n]*\|&?(?!\|)\s*(?:\S*/)?'
    r'(?:grep|egrep|fgrep|rg|head|tail|sed|awk|cut|sort|uniq|wc|less|more)\b',
)
# matches:
# `grep -v NAR101`
# `grep -Ev 'NAR1(01|16)'`
GREP_OUT_CODES = re.compile(r'\b[ef]?grep\b[^|;&\n]*\s-[A-Za-z]*v[A-Za-z]*\b[^|;&\n]*NAR')
# matches:
# `python3 skills/gtnh/javachecks.py src/`
# `~/.local/share/narrative/lintenv/bin/python skills/python/agentverbs.py src/`
# rejects:
# `cat skills/python/checks.py`
# `python3 scripts/checks.py`
SKILL_CHECK = re.compile(SKILL_SCRIPT + r'(?:checks|javachecks|agentverbs)\.py\b(?P<rest>[^;&|\n]*)')
# matches:
# `ruff check src/`
# `PATH=venv/bin:$PATH mypy --strict .`
# `uv run pylint src`
# rejects:
# `pip install mypy`
# `cat mypy.ini`
LINTER = re.compile(
    r'(?:^|[;&|(]\s*)(?:\w+=\S*\s+)*(?:(?:uv\s+run|\S*python[\d.]*\s+-m)\s+)?(?:\S*/)?'
    r'(?P<tool>ruff\s+(?:check|format)|mypy|pylint|vermin)\b',
)
# matches:
# `./gradlew spotlessApply`
# `./gradlew --offline checkstyleMain pmdMain`
GRADLE_CHECK = re.compile(r'gradlew\S*\s[^;&|\n]*\b(?P<task>spotless\w*|checkstyle\w*|pmd\w*)\b')
ALLOWED_FLAGS = re.compile(r'--(?:rewrap|help)\b')
CLEANUP_FLAG = re.compile(r'--cleanup\b')
# the events that start or end a cleanup for the main session and each subagent
CLEANUP_BOUNDS = frozenset({'cleanup-off', 'cleanup-start'})
# matches:
# `/nar:cleanup-off`
# `fix the test, then /nar:cleanup-off`
# rejects:
# `/nar:cleanup-offline`
# `docs/nar:cleanup-off`
CLEANUP_OFF_COMMAND = re.compile(r'(?:^|\s)/nar:cleanup-off(?![\w-])')
# matches:
# `gh pr create --title "Fix the harvester" --body-file .narrative_cache/pr-body.md`
# `cd mod && gh pr edit 12 --body "text"`
# rejects:
# `gh pr view 12`
GH_PR_WRITE = re.compile(r'\bgh\s+pr\s+(?:create|edit)\b(?P<rest>[^;&|\n]*)')
# matches:
# `--body "text"`
# `--body=text`
# `-b text`
# rejects:
# `--body-file pr-body.md`
INLINE_BODY = re.compile(r'(?:^|\s)(?:--body(?:=|\s)|-b\s)')
# matches:
# `--body-file .narrative_cache/pr-body.md`
# `-F "pr body.md"`
BODY_FILE = re.compile(r'(?:^|\s)(?:--body-file[\s=]+|-F\s+)' + PATH_ARGUMENT)

PIPE_REASON = (
    'Narrative: run verify.py without a pipe. The findings are on stdout, and the file of the three review lists is'
    ' named on the last line of the output. To keep the output, write the output to a file and read the whole file.'
    ' (R11-no-filter, R11-steps-summary)'
)
GREP_REASON = (
    'Narrative: keep every finding in the output. A finding that you take for a tool error goes in your report with'
    ' the file and line, and a finding that the user keeps is kept for one pass only. (R11-no-filter)'
)
BY_HAND_REASON = (
    'Narrative: run verify.py, not {tool} by hand. verify.py runs every check in the order that converges, and a'
    ' missing tool is exit 2 there, not a silent pass. After an edit of comments or pages only in a GTNH mod, pass'
    ' --prose-only to verify.py.'
)
EDIT_REASON = (
    'Narrative: {path} changed after the last verify.py run that checks {suffix} files. Run the verify.py of {skill}'
    ' once for the batch of edits, as in Procedures, then read the review lists. If you stop this turn to ask the user'
    ' a question before the work is done, say so in one line and end the turn again.'
)
PROSE_ONLY_REASON = (
    'Narrative: {path} changed after the last verify.py run without --prose-only. A run with --prose-only checks no'
    ' Java source with Gradle. Run verify.py without --prose-only once before the turn ends, then read the review'
    ' lists. If you stop this turn to ask the user a question before the work is done, say so in one line and end the'
    ' turn again.'
)
CLEANUP_EDIT_REASON = (
    'Narrative: {path} changed after the last verify.py --cleanup run. This session cleans up comments, so run'
    ' verify.py with --cleanup once for the batch of edits, and put the line of the totals in the report.'
    ' (R15-refactor-first)'
)
GROWTH_REASON = (
    'Narrative: in the last verify.py --cleanup run against {base}, the change has {sizes}. The author of Narrative'
    ' wrote: "in 95% of cases, if a major refactor leads to more LOC, something is seriously wrong", and "a'
    ' professional programmer often is responsible for negative lines of code (when they clean up ridiculous and'
    ' inelegant code that previous teams added)". The goal of a cleanup is code whose reviewers say "wow" for elegance'
    ' and ease of understanding. Read the {term} as a question about the design of the change. Ask whether a reviewer'
    ' would call the code simpler than at the base, and whether a larger change, such as a shared function or a type,'
    ' would make the code simpler still. Make that change when you find one. NEVER change code only to lower the'
    ' {term}. A change for the number alone is REWARD HACKING. The {term} goes down, and the code is harder to read,'
    ' for example when a named helper function is inlined or a loop is packed into a comprehension. When the {term}'
    ' stays above zero, give the reason for the positive {term} in the report, in a paragraph that starts with the'
    ' totals line of verify.py, and end the turn again.'
    ' (R15-refactor-first, R15-net-loc)'
)
# for each total of `grew` in cleanup.json: the term of the growth messages, the measures that the total adds up, and
# the place of the words
GROWTH_TERMS = {
    'code lines': ('net LOC', ('code lines',), ''),
    'comment and docstring words': (
        'net word count',
        ('comment words', 'docstring words'),
        ' in the comments and docstrings',
    ),
}
UNCHANGED_CODE_REASON = (
    'Narrative: in the last verify.py --cleanup run, the code is the same as at {base}, and the change is in comments,'
    ' docstrings, strings and layout. A cleanup changes the code first. For each comment, name the code change that'
    ' makes the comment unnecessary, such as a rename, a type or an enum, a class, a shared function, or the fix of a'
    ' defect that the comment names, by step 1 of Cleaning up comments in nar:core. The goal of a cleanup is code'
    ' whose reviewers say "wow" for elegance and ease of understanding. In the cleanup of an AI-written task planner,'
    ' agents that changed only the comments left the comment and docstring words at the size of the base. The cleanup'
    ' that changed the code cut the comment words 55% and the docstring words 66%. Make the code changes, or give the'
    ' reason for each change that you left out in the report, and end the turn again. (R15-refactor-first)'
)
UNMEASURED_REASON = (
    "Narrative: the last verify.py --cleanup run{skill} wrote the review lists and didn't write cleanup.json, so the"
    " run didn't measure the code lines and the words of the cleanup. Find the cause on the cleanup line of the output,"
    ' such as source files outside a git repository, fix the cause, and run verify.py with --cleanup again. When the'
    " verify.py of the skill doesn't measure source files, say so in the report, and end the turn again."
    ' (R15-refactor-first)'
)
LISTS_REASON = (
    'Narrative: the review lists of the last verify.py run are not read. Read the review-lists.txt file named on the'
    ' last line of the output, take the steps of Prose review, and say in your report how many entries of each list'
    ' you read.'
)
INLINE_BODY_REASON = (
    'Narrative: write the PR body into a file, such as .narrative_cache/pr-body.md, run the verify.py of nar:page on'
    ' the file with --pr-body, and pass the file with --body-file. verify.py reads a file, so an inline --body is'
    ' never checked.'
)
UNVERIFIED_BODY_REASON = (
    'Narrative: {path} changed after the last verify.py run on the file, or verify.py never ran on the file. Run the'
    ' verify.py of nar:page on {path} with --pr-body, read the review lists, then run this command again.'
)
CLEANUP_OFF_CONTEXT = (
    'The user ended the cleanup of this session with /nar:cleanup-off, and the hooks of the nar plugin turned off the'
    ' cleanup checks. Say in one line of the reply that the cleanup checks of this session are off. Run verify.py'
    ' without --cleanup from now on. A later verify.py --cleanup run starts a new cleanup, measured against the files'
    ' at the start of the turn of that run.'
)
COMPACT_CONTEXT = (
    'Before compaction, this session loaded the Narrative skills {skills}. The summary has no rules of those skills.'
    ' Load each skill again with the Skill tool before the next edit or verify.py run.'
)


def main() -> int:
    """Read the hook input of one event, record the event, and print a refusal or added context.

    Input that is not JSON, or has no session id, gets no reply. After a change of the hook input format, the hooks do
    nothing, and no session is blocked.
    """
    event = sys.argv[1] if len(sys.argv) > 1 else ''
    if os.environ.get('NARRATIVE_HOOKS', '').strip().lower() in OFF_VALUES:
        return 0
    try:
        hook_input = json.loads(sys.stdin.read() or '{}')
    except json.JSONDecodeError:
        return 0
    session = Session.of(hook_input)
    if session is None or inNarrativeSource(Path(hook_input.get('cwd') or '.')):
        return 0
    match event:
        case 'pre-tool':
            reply = preTool(session, hook_input)
        case 'post-tool':
            postTool(session, hook_input)
            reply = None
        case 'stop':
            reply = stop(session, hook_input)
        case 'subagent-stop':
            reply = stop(session, hook_input, agent=str(hook_input.get('agent_id') or ''))
        case 'user-prompt':
            reply = userPrompt(session, hook_input)
        case 'session-start':
            reply = sessionStart(session)
        case _:
            reply = None
    if reply is not None:
        print(json.dumps(reply))
    return 0


def preTool(session: Session, hook_input: dict[str, object]) -> dict[str, object] | None:
    """Record a skill load, a `verify.py` run and a read of the review lists, and refuse a skipped step.

    Returns:
        A PreToolUse refusal, or None to let the call run.
    """
    tool = hook_input.get('tool_name')
    tool_input = hook_input.get('tool_input')
    if not isinstance(tool_input, dict):
        return None
    if tool == 'Skill':
        name = str(tool_input.get('skill', ''))
        if NARRATIVE_SKILL.match(name):
            session.record({'event': 'skill', 'name': name})
            if session.lastIndex(session.events(), 'snapshot-started', this_turn=False) < 0:
                takeSnapshot(session, Path(str(hook_input.get('cwd') or '.')))
        return None
    if not session.skills():
        return None
    if tool == 'Read' and str(tool_input.get('file_path', '')).endswith(LISTS_NAME):
        session.record({'event': 'lists'})
        return None
    if tool != 'Bash':
        return None
    command = str(tool_input.get('command', ''))
    cwd = Path(str(hook_input.get('cwd') or '.'))
    reason = refusalOf(command)
    if reason is None and any(PR_SKILL.match(name) for name in session.skills()):
        reason = bodyRefusalOf(session, command, cwd)
    if reason is not None:
        return {
            'hookSpecificOutput': {
                'hookEventName': 'PreToolUse',
                'permissionDecision': 'deny',
                'permissionDecisionReason': reason,
            },
        }
    joined = STREAM_REDIRECT.sub(' ', command)
    run = VERIFY_RUN.search(joined)
    if run is not None:
        directory = runDirectoryOf(joined, run.start(), cwd)
        lists_path = listsPathOf(joined, run.start(), cwd)
        arguments = re.match(r'[^;&|\n]*', joined[run.end() :])
        prose_only = bool(arguments and PROSE_ONLY.search(arguments.group(0)))
        cleanup = bool(arguments and CLEANUP_FLAG.search(arguments.group(0)))
        if cleanup:
            writeSnapshot(startCleanup(session, directory), lists_path.parent)
        session.record(
            {
                'event': 'verify',
                'started': time.time(),
                'lists': str(lists_path),
                'checks': [] if prose_only else checkedSuffixesOf(run.group('folder')),
                'skill': skillOfFolder(run.group('folder')),
                'prose_only': prose_only,
                'cleanup': cleanup,
                'pages': pagesOf(arguments.group(0) if arguments else '', directory),
            },
        )
    if LISTS_NAME in command:
        session.record({'event': 'lists'})
    return None


def takeSnapshot(session: Session, cwd: Path) -> None:
    """Record the tree of the tracked and the untracked files of the repository at `cwd` as a snapshot of the session.

    The tree is built in a temporary index, from a copy of the index of the repository, so `git add -A` hashes only the
    changed files. The objects of the tree stay in the repository until `git gc` deletes them.
    """
    session.record({'event': 'snapshot-started'})
    deadline = time.monotonic() + SNAPSHOT_SECONDS
    index_path = session.log_path.with_suffix('.index')
    try:
        root = Path(runSnapshotGit(['rev-parse', '--show-toplevel'], cwd, deadline).strip())
        repository_index = root / runSnapshotGit(['rev-parse', '--git-path', 'index'], root, deadline).strip()
        if repository_index.is_file():
            shutil.copyfile(repository_index, index_path)
        runSnapshotGit(['add', '-A'], root, deadline, index_path=index_path)
        tree = runSnapshotGit(['write-tree'], root, deadline, index_path=index_path).strip()
        session.record({'event': 'snapshot', 'tree': tree, 'repo': str(root)})
    except subprocess.TimeoutExpired:
        session.record({'event': 'snapshot', 'cause': 'timeout'})
    except (subprocess.CalledProcessError, OSError) as exc:
        session.record({'event': 'snapshot', 'cause': 'error', 'detail': str(exc)[:200]})
    finally:
        index_path.unlink(missing_ok=True)


def runSnapshotGit(arguments: list[str], directory: Path, deadline: float, *, index_path: Path | None = None) -> str:
    """Run one git command of the snapshot, in the time that is left before `deadline`.

    Raises:
        subprocess.TimeoutExpired: The command ran past `deadline`.
        subprocess.CalledProcessError: git exits nonzero.
    """
    environment = os.environ if index_path is None else {**os.environ, 'GIT_INDEX_FILE': str(index_path)}
    return subprocess.run(
        ['git', '-C', str(directory), *arguments],
        capture_output=True,
        text=True,
        check=True,
        env=environment,
        timeout=max(deadline - time.monotonic(), 0.1),
    ).stdout


def startCleanup(session: Session, directory: Path) -> dict[str, object]:
    """Return the base of the cleanup of a `verify.py --cleanup` run, and start a new cleanup when the session doesn't
    have one.

    A cleanup starts at the first --cleanup run after the last `/nar:cleanup-off`, and at the first --cleanup run after
    a move of `HEAD`, such as a commit of the user after a review. The base of a new cleanup is the snapshot at the
    start of the turn of the run. The start goes to the log as a `cleanup-start` event, with the base and `HEAD`.

    Returns:
        The base for snapshot.json: the tree and the repository of the snapshot, or the cause of a missing snapshot.
    """
    events = session.events()
    start = session.lastIndex(events, 'cleanup-start', this_turn=False)
    head = readHead(directory)
    if start > session.lastIndex(events, 'cleanup-off', this_turn=False) and events[start].get('head') == head:
        return {key: events[start][key] for key in ('tree', 'repo', 'cause') if key in events[start]}
    base = turnSnapshotOf(session, events)
    session.record({'event': 'cleanup-start', 'head': head, **base})
    return base


def turnSnapshotOf(session: Session, events: list[dict[str, object]]) -> dict[str, object]:
    """Return the last snapshot of the turn, or the last snapshot of the session when the turn doesn't have one.

    When the log has the start of a snapshot without a result after the start, Claude Code stopped the hook before the
    hook wrote the timeout. When the log doesn't have a start, the session didn't load a Narrative skill through the
    Skill tool.
    """
    started = session.lastIndex(events, 'snapshot-started', this_turn=True)
    if started < 0:
        started = session.lastIndex(events, 'snapshot-started', this_turn=False)
    if started < 0:
        return {'cause': 'none'}
    taken = next((index for index in range(started + 1, len(events)) if events[index].get('event') == 'snapshot'), -1)
    if taken < 0:
        return {'cause': 'timeout'}
    return {key: events[taken][key] for key in ('tree', 'repo', 'cause') if key in events[taken]}


def readHead(directory: Path) -> str | None:
    """Return the commit id of `HEAD` of the repository at `directory`, or None outside a repository."""
    try:
        return runSnapshotGit(['rev-parse', 'HEAD'], directory, time.monotonic() + SNAPSHOT_SECONDS).strip()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return None


def writeSnapshot(record: dict[str, object], cache_dir: Path) -> None:
    """Write the base of a cleanup to snapshot.json in the cache directory of a `verify.py --cleanup` run."""
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        ignore_path = cache_dir / '.gitignore'
        if not ignore_path.exists():
            ignore_path.write_text('*\n', encoding='utf-8')
        (cache_dir / SNAPSHOT_NAME).write_text(json.dumps(record) + '\n', encoding='utf-8')
    except OSError:
        return


def refusalOf(command: str) -> str | None:
    """Return the reason to refuse a shell command, or None for a command with no skipped step."""
    joined = STREAM_REDIRECT.sub(' ', command)
    if VERIFY_PIPE.search(joined):
        return PIPE_REASON
    if GREP_OUT_CODES.search(joined):
        return GREP_REASON
    for found in SKILL_CHECK.finditer(joined):
        if not ALLOWED_FLAGS.search(found.group('rest')):
            script = re.search(r'\w+\.py', found.group(0))
            return BY_HAND_REASON.format(tool=script.group(0) if script else 'a check')
    linter = LINTER.search(joined)
    if linter is not None:
        return BY_HAND_REASON.format(tool=' '.join(linter.group('tool').split()))
    gradle = GRADLE_CHECK.search(joined)
    if gradle is not None:
        return BY_HAND_REASON.format(tool=f'gradlew {gradle.group("task")}')
    return None


def bodyRefusalOf(session: Session, command: str, cwd: Path) -> str | None:
    """Return the reason to refuse `gh pr create` or `gh pr edit` with an unchecked body, or None.

    A body given inline is never checked. A --body-file passes when a `verify.py` run after the last edit of the file
    had the file as an argument. The log has an edit of the file only from Edit, Write, MultiEdit and NotebookEdit. For
    a body from a shell command, such as a heredoc, any earlier run on the file counts.
    """
    joined = STREAM_REDIRECT.sub(' ', command)
    gh = GH_PR_WRITE.search(joined)
    if gh is None:
        return None
    if INLINE_BODY.search(gh.group('rest')):
        return INLINE_BODY_REASON
    body = BODY_FILE.search(gh.group('rest'))
    if body is None:
        return None
    shown = body.group(1).strip('"\'')
    body_path = str((runDirectoryOf(joined, gh.start(), cwd) / Path(shown).expanduser()).resolve())
    events = session.events()
    runs = [
        index for index, entry in enumerate(events) if entry.get('event') == 'verify' and namesPage(entry, body_path)
    ]
    edits = [
        index
        for index, entry in enumerate(events)
        if entry.get('event') == 'page-edit' and entry.get('path') == body_path
    ]
    if not runs or (edits and edits[-1] > runs[-1]):
        return UNVERIFIED_BODY_REASON.format(path=shown)
    return None


def namesPage(verify: dict[str, object], page_path: str) -> bool:
    """Decide whether a `verify.py` run had a page as an argument. The record of the run has the resolved page paths."""
    pages = verify.get('pages')
    return isinstance(pages, list) and page_path in pages


def pagesOf(arguments: str, directory: Path) -> list[str]:
    """Return the resolved path of each page among the arguments of a `verify.py` run."""
    try:
        words = shlex.split(arguments)
    except ValueError:
        words = arguments.split()
    return [
        str((directory / Path(word).expanduser()).resolve())
        for word in words
        if not word.startswith('-') and Path(word).suffix.lower() in PAGE_SUFFIXES
    ]


def runDirectoryOf(command: str, start: int, cwd: Path) -> Path:
    """Return the directory of a command at an offset of a shell line: the last `cd` before the offset, else `cwd`."""
    directory = cwd
    for found in CD.finditer(command[:start]):
        directory = directory / Path(found.group(1).strip('"\'')).expanduser()
    return directory


def listsPathOf(command: str, run_start: int, cwd: Path) -> Path:
    """Find the review-lists.txt that a `verify.py` run writes: in the cache directory, in the directory of the run.

    The directory of the run is the last `cd` before the run, else the session's directory. The cache directory is the
    argument of --cache-dir, else `.narrative_cache`.
    """
    directory = runDirectoryOf(command, run_start, cwd)
    cache = CACHE_DIR.search(command[run_start:])
    cache_dir = Path(cache.group(1).strip('"\'')).expanduser() if cache else Path(DEFAULT_CACHE_DIR)
    return directory / cache_dir / LISTS_NAME


def checkedSuffixesOf(folder: str) -> list[str]:
    """Return the suffixes of the source files that a `verify.py` run checks, from the skill folder of the script."""
    language = re.split(r'[/\\-]', folder)[-1]
    return list(CHECKED_SUFFIXES_OF_FOLDER.get(language, sorted(CHECKED_SUFFIXES)))


def skillOfFolder(folder: str) -> str | None:
    """Return the name in the plugin `nar` of the skill of a script folder, or None for `${CLAUDE_SKILL_DIR}`."""
    language = re.split(r'[/\\-]', folder)[-1]
    # install.sh installs nar:gtnh as narrative-java
    if language == 'java':
        return 'gtnh'
    return language if language in CHECKED_SUFFIXES_OF_FOLDER else None


def userPrompt(session: Session, hook_input: dict[str, object]) -> dict[str, object] | None:
    """Take a snapshot at each prompt of a session with a Narrative skill, as the base of a cleanup that starts in the
    turn. A prompt with /nar:cleanup-off ends the cleanup of the session.

    Returns:
        The note to Claude for /nar:cleanup-off, or None for another prompt.
    """
    if not session.skills():
        return None
    off = bool(CLEANUP_OFF_COMMAND.search(str(hook_input.get('prompt') or '')))
    if off:
        session.record({'event': 'cleanup-off'})
    takeSnapshot(session, Path(str(hook_input.get('cwd') or '.')))
    if not off:
        return None
    return {
        'hookSpecificOutput': {
            'hookEventName': 'UserPromptSubmit',
            'additionalContext': CLEANUP_OFF_CONTEXT,
        },
    }


def postTool(session: Session, hook_input: dict[str, object]) -> None:
    """Record an edit of a checked source file of the project, or of a page, after the edit succeeded."""
    tool_input = hook_input.get('tool_input')
    if not session.skills() or not isinstance(tool_input, dict):
        return
    edited = tool_input.get('file_path') or tool_input.get('notebook_path')
    if not isinstance(edited, str):
        return
    path = Path(edited)
    project = Path(os.environ.get('CLAUDE_PROJECT_DIR') or str(hook_input.get('cwd') or '.'))
    if path.suffix in CHECKED_SUFFIXES and path.resolve().is_relative_to(project.resolve()):
        session.record({'event': 'edit', 'path': edited})
    elif path.suffix.lower() in PAGE_SUFFIXES:
        session.record({'event': 'page-edit', 'path': str(path.resolve())})


def stop(session: Session, hook_input: dict[str, object], *, agent: str | None = None) -> dict[str, object] | None:
    """Refuse the end of a turn once for each reason of `listRefusals()` that this turn hasn't had yet.

    Only an edit or a `verify.py` run of the turn that ends counts, so a later turn in which the agent only answers a
    question ends with no refusal. The turn is the `prompt_id` of the hook input. When the hook input doesn't have a
    `prompt_id`, every event counts. A refusal of one kind comes once in a turn. So a turn can still stop to ask the
    user a question, and an agent can keep a growth or a code without changes that the agent gives a reason for. The
    hook reads the refusals of the turn from the log. After a refusal by another Stop hook, Claude Code sets
    `stop_hook_active` too, so the hook doesn't read `stop_hook_active`, and the checks of this hook still run.

    Args:
        agent: The `agent_id` of a subagent for SubagentStop. Only the events of that subagent count.

    Returns:
        A Stop or SubagentStop refusal, or None to let the turn end.
    """
    if not session.skills():
        return None
    # the user's /nar:cleanup-off, and the start of a cleanup by any agent, are the same for each agent
    events = [
        entry
        for entry in session.events()
        if agent is None or entry.get('agent') == agent or entry.get('event') in CLEANUP_BOUNDS
    ]
    refused = {
        entry.get('kind')
        for entry in events
        if entry.get('event') == 'refusal' and session.inTurn(entry) and entry.get('agent') == agent
    }
    for refusal in listRefusals(session, events):
        if refusal.kind not in refused:
            session.record({'event': 'refusal', 'kind': refusal.kind, **refusal.measured})
            return {'decision': 'block', 'reason': refusal.reason}
    return None


def listRefusals(session: Session, events: list[dict[str, object]]) -> list[Refusal]:
    """List the refusals of the end of the turn, in the order of the refusals: an edit of this turn after the last
    `verify.py` run for the language of the file, unread review lists, and a last `verify.py --cleanup` run without
    cleanup.json, with the same code as the base, or with grown totals.

    A cleanup with the same code as the base gets one refusal for each base. A growth gets a refusal when the base is
    new, or when a total is larger than at the last refusal of a growth from the base, so the agent doesn't give the
    reason for the same totals in each turn.
    """
    refusals = []
    cleanup_start = max(
        session.lastIndex(events, 'cleanup-off', this_turn=False) + 1,
        session.lastIndex(events, 'cleanup-start', this_turn=False),
    )
    edit = uncheckedEdit(session, events, cleanup_start)
    if edit >= 0:
        path = Path(str(events[edit].get('path')))
        later_runs = [entry for entry in events[edit + 1 :] if entry.get('event') == 'verify']
        cleaning = cleanupSession(events[cleanup_start:edit])
        if cleaning and any(checksSuffix(entry, path.suffix) for entry in later_runs):
            reason = CLEANUP_EDIT_REASON
        elif any(entry.get('prose_only') for entry in later_runs):
            reason = PROSE_ONLY_REASON
        else:
            reason = EDIT_REASON
        refusals.append(Refusal('edit', reason.format(path=path, suffix=path.suffix, skill=skillOf(path.suffix))))
    verify = session.lastIndex(events, 'verify', this_turn=True)
    if verify > session.lastIndex(events, 'lists', this_turn=False) and wroteLists(events[verify]):
        refusals.append(Refusal('lists', LISTS_REASON))
    cleanup = [
        index
        for index, entry in enumerate(events)
        if index >= cleanup_start and entry.get('cleanup') and session.inTurn(entry)
    ]
    record = readCleanup(events[cleanup[-1]]) if cleanup else None
    if record is None:
        # finishRun() of verify.py writes cleanup.json before the review lists, so new lists without cleanup.json come
        # from a run where measureCleanup() failed
        if cleanup and wroteLists(events[cleanup[-1]]):
            skill = events[cleanup[-1]].get('skill')
            named = f' of nar:{skill}' if isinstance(skill, str) else ''
            refusals.append(Refusal('unmeasured', UNMEASURED_REASON.format(skill=named)))
        return refusals
    base = str(record.get('base_name', 'the base'))
    missing = record.get('missing')
    cause = f' No snapshot: {missing}, so the base is HEAD.' if isinstance(missing, str) else ''
    base_id = record.get('base')
    earlier = [entry for entry in events[cleanup_start:] if entry.get('event') == 'refusal']
    # when the test of `changed` is gone, a --cleanup run before the first edit gets the refusal of a comment-only
    # cleanup
    refused_base = any(entry.get('kind') == 'unchanged' and entry.get('base') == base_id for entry in earlier)
    if record.get('changed') and record.get('code_changed') == [] and not refused_base:
        reason = UNCHANGED_CODE_REASON.format(base=base) + cause
        refusals.append(Refusal('unchanged', reason, {'base': base_id}))
    grown = record.get('grew')
    if isinstance(grown, list) and grown:
        totals = [str(total) for total in grown if total in GROWTH_TERMS]
        sizes = sumTotals(record, totals)
        last = next(
            (entry for entry in reversed(earlier) if entry.get('kind') == 'growth' and entry.get('base') == base_id),
            None,
        )
        last_sizes = last.get('totals') if last is not None else None
        if not isinstance(last_sizes, dict) or any(
            size > int(last_sizes.get(total, -1)) for total, size in sizes.items()
        ):
            term = ' and the '.join(GROWTH_TERMS[total][0] for total in totals)
            reason = GROWTH_REASON.format(base=base, sizes=describeGrowth(record, totals), term=term)
            refusals.append(Refusal('growth', reason + cause, {'base': base_id, 'totals': sizes}))
    return refusals


def sumTotals(record: dict[str, object], totals: list[str]) -> dict[str, int]:
    """Add up the measures of each total of cleanup.json at the time of the run, such as the comment words and the
    docstring words of `comment and docstring words`.

    Returns:
        Each total and the sum, or an empty dict when cleanup.json doesn't have the sizes.
    """
    now = record.get('now')
    if not isinstance(now, dict):
        return {}
    return {total: sum(int(now.get(measure, 0)) for measure in GROWTH_TERMS[total][1]) for total in totals}


def describeGrowth(record: dict[str, object], totals: list[str]) -> str:
    """Write each total that grew as a net change with the sizes, such as `a net LOC of +23 (5,469 -> 5,492)`.

    Returns:
        The net changes, or `a positive net LOC` for each total when cleanup.json doesn't have the sizes.
    """
    before, now = record.get('before'), record.get('now')
    sizes = []
    for total in totals:
        term, measures, place = GROWTH_TERMS[total]
        if not (isinstance(before, dict) and isinstance(now, dict)):
            sizes.append(f'a positive {term}{place}')
            continue
        old = sum(int(before.get(measure, 0)) for measure in measures)
        new = sum(int(now.get(measure, 0)) for measure in measures)
        sizes.append(f'a {term} of {new - old:+,} ({old:,} -> {new:,}){place}')
    return ' and '.join(sizes)


def uncheckedEdit(session: Session, events: list[dict[str, object]], cleanup_start: int) -> int:
    """Return the index of the last edit of this turn with no later `verify.py` run that checks the file, or -1.

    A run of nar:python checks `.py` files, a run of nar:gtnh without --prose-only checks `.java` files, and a run of
    nar:core checks the files of CHECKED_SUFFIXES_OF_FOLDER['core']. A run that an older version of this script recorded
    doesn't have a list of checked suffixes, and counts for every suffix. After a --cleanup run at `cleanup_start` or
    later, only a later run with --cleanup checks an edit.
    """
    unchecked = -1
    for index, entry in enumerate(events):
        if entry.get('event') != 'edit' or not session.inTurn(entry):
            continue
        suffix = Path(str(entry.get('path'))).suffix
        cleaning = cleanupSession(events[cleanup_start:index])
        later = [run for run in events[index + 1 :] if not cleaning or run.get('cleanup')]
        if not any(checksSuffix(run, suffix) for run in later):
            unchecked = index
    return unchecked


def cleanupSession(events: list[dict[str, object]]) -> bool:
    return any(entry.get('event') == 'verify' and entry.get('cleanup') for entry in events)


def readCleanup(verify: dict[str, object]) -> dict[str, object] | None:
    """Read the cleanup.json of a `verify.py --cleanup` run. The file is beside the review lists of the run.

    Returns:
        The record of the run, or None when the run didn't write a cleanup.json, such as a run with exit 2 or a run
        still in the background.
    """
    started = verify.get('started')
    lists = verify.get('lists')
    if not isinstance(started, (int, float)) or not isinstance(lists, str):
        return None
    comparison_path = Path(lists).with_name(CLEANUP_NAME)
    try:
        if comparison_path.stat().st_mtime < started:
            return None
        record = json.loads(comparison_path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return None
    return record if isinstance(record, dict) else None


def checksSuffix(entry: dict[str, object], suffix: str) -> bool:
    """Decide whether an event is a `verify.py` run that checks the source files with a suffix."""
    checks = entry.get('checks', sorted(CHECKED_SUFFIXES))
    return entry.get('event') == 'verify' and isinstance(checks, list) and suffix in checks


def skillOf(suffix: str) -> str:
    """Return the name in the plugin `nar` of the skill whose `verify.py` checks the source files with a suffix."""
    folder = next(folder for folder, suffixes in CHECKED_SUFFIXES_OF_FOLDER.items() if suffix in suffixes)
    return f'nar:{folder}'


def wroteLists(verify: dict[str, object]) -> bool:
    """Decide whether a `verify.py` run wrote a review-lists.txt: the file changed after the run started.

    A run with exit 2 and a run still in the background don't leave new lists.
    """
    started = verify.get('started')
    lists = verify.get('lists')
    if not isinstance(started, (int, float)) or not isinstance(lists, str):
        return False
    try:
        return Path(lists).stat().st_mtime >= started
    except OSError:
        return False


def sessionStart(session: Session) -> dict[str, object] | None:
    """After compaction, name the Narrative skills that the session loaded, so the agent loads them again."""
    skills = session.skills()
    if not skills:
        return None
    return {
        'hookSpecificOutput': {
            'hookEventName': 'SessionStart',
            'additionalContext': COMPACT_CONTEXT.format(skills=', '.join(skills)),
        },
    }


def inNarrativeSource(directory: Path) -> bool:
    """Decide whether a directory is in a checkout of the narrative repository, by the files at the checkout root."""
    for candidate in (directory.resolve(), *directory.resolve().parents):
        if all((candidate / name).is_file() for name in NARRATIVE_SOURCE_FILES):
            return True
    return False


### vocabulary


@dataclass(frozen=True)
class Refusal:
    """A refusal of the end of a turn, with the measures that the log keeps for a later turn."""

    # `edit`, `lists`, `unmeasured`, `unchanged` or `growth`
    kind: str
    reason: str
    # the base of a cleanup, and the totals of a growth
    measured: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class Session:
    """The event log of one Claude Code session, in the plugin data directory, and the turn of the hook call."""

    log_path: Path
    # the `prompt_id` of the hook input, or None when Claude Code passes none
    turn: str | None
    # the `agent_id` of the hook input in a subagent, or None in the main session
    agent: str | None

    @classmethod
    def of(cls, hook_input: dict[str, object]) -> Session | None:
        session_id = hook_input.get('session_id')
        if not isinstance(session_id, str) or not re.fullmatch(r'[\w-]+', session_id):
            return None
        data_dir = Path(os.environ.get('CLAUDE_PLUGIN_DATA') or FALLBACK_DATA_DIR)
        turn = hook_input.get('prompt_id')
        agent = hook_input.get('agent_id')
        return cls(
            data_dir / 'sessions' / f'{session_id}.jsonl',
            turn if isinstance(turn, str) else None,
            agent if isinstance(agent, str) else None,
        )

    def record(self, entry: dict[str, object]) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open('a', encoding='utf-8') as log_file:
            log_file.write(json.dumps({**entry, 'turn': self.turn, 'agent': self.agent}) + '\n')

    def lastIndex(self, events: list[dict[str, object]], kind: str, *, this_turn: bool) -> int:
        """Return the index of the last event of a kind, of this turn only or of any turn, or -1 for none."""
        indexes = [
            index
            for index, entry in enumerate(events)
            if entry.get('event') == kind and (not this_turn or self.inTurn(entry))
        ]
        return indexes[-1] if indexes else -1

    def inTurn(self, entry: dict[str, object]) -> bool:
        """Decide whether an event belongs to the turn of the hook call. With no `prompt_id`, every event belongs."""
        return self.turn is None or entry.get('turn') == self.turn

    def events(self) -> list[dict[str, object]]:
        try:
            lines = self.log_path.read_text(encoding='utf-8').splitlines()
        except FileNotFoundError:
            return []
        return [json.loads(line) for line in lines if line.strip()]

    def skills(self) -> list[str]:
        names = [str(entry.get('name')) for entry in self.events() if entry.get('event') == 'skill']
        return sorted(set(names))


if __name__ == '__main__':
    sys.exit(main())
