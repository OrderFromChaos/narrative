"""Refuse a tool call or a turn end when the agent skips a step of the Narrative procedures, with Claude Code hooks.

The skill text asks for the steps of Procedures. After a Narrative skill is loaded in the session, these calls and turn
ends are refused:

- before a shell command: `verify.py` output piped to `grep`, `head`, `tail`, `sed`, `awk` or a similar filter, or
  redirected to a file, a filter of that kind on verify-output.txt, `grep -v` over finding codes, and a check run by
  hand that `verify.py` also runs: `checks.py`, `javachecks.py`, `agentverbs.py`, `ruff check`, `ruff format`, `mypy`,
  `pylint`, `vermin`, and the spotless, Checkstyle and PMD tasks of Gradle. The skill prescribes
  `javachecks.py --rewrap` and `checks.py --rewrap`, so both are allowed, and so is `--help`
- at the end of a turn: a source file of the project edited in this turn after the last `verify.py` run that checks the
  file, the review lists of a run of this turn never opened, or the verify-output.txt of a run of this turn never opened
  when the output was too long to print. A run with a directory checks the files below the directory, and a run without
  a path checks the files of the project. For a `.py` or a `.java` file, a run with --prose-only doesn't count, because
  the linters and Gradle don't run. A file in `.narrative_cache`, such as a scratch script of an agent, isn't a source
  file of the project. Lists that the run did not write, such as after an exit 2 or during a run in the background, need
  no read
- at the end of a cleanup: in a cleanup, an edit counts as checked only after a later run with --cleanup, so a run
  without the flag doesn't skip the measurement. When a file of the last --cleanup run of the turn differs from the base
  and the code of each file is the same as at the base, the end of the turn is refused, with the background of the rule.
  When the last --cleanup run of the turn wrote the review lists and didn't write cleanup.json, the run didn't measure
  the cleanup, and the end of the turn is refused too
- at the end of a subagent: the same tests, over the events of that subagent only
- before the load of nar:cleanup-lead: a load when another agent loaded nar:cleanup-lead in the turn. Before the start
  of a subagent: a brief with nar:cleanup-lead from a subagent. Only the user's session starts the lead of a cleanup,
  with the command `/nar:cleanup`
- each refusal at the end of a turn: once in the turn, so the agent can stop a turn to ask the user a question. A
  refusal of another Stop hook doesn't stop the tests of this hook. A cleanup with the same code as the base gets one
  refusal for each base
- after nar:pr is loaded, before `gh pr create` or `gh pr edit`: a body given inline with --body, and a --body-file
  without a `verify.py` run on the file after the last edit of the file. verify.py reads a file, so an inline body is
  never checked
- after compaction: a reminder to load the Narrative skills again, because the summary doesn't have the rules of the
  skills
- in plan mode: at each prompt, a note to load nar:proposal, and before a Write or an Edit, a refusal until the main
  session loads nar:proposal. In plan mode, the plan file is the only file that Claude can write

A `verify.py` run is a Python run of the `verify.py` at the root of the plugin, or in the folder `narrative-tools` of
install.sh. A script of the project named verify.py, and a read of a file named verify.py, are neither a run nor a
refusal. The rule is the same for `checks.py`, `javachecks.py` and `agentverbs.py` in the tools of Narrative.

Until the session loads a skill of the plugin `nar` or a skill installed by install.sh, or the user asks for a cleanup
with the name of a skill for code, only the plan-mode hooks run. The tests and the self-consistency passes of the
narrative repository run the tools by hand, so in a checkout of the narrative repository only the plan-mode hooks run.
When `NARRATIVE_HOOKS` is `off`, or the plugin option `all_hooks` is `false`, each hook exits before the hook reads the
input.

Each group of checks has a boolean option in the `userConfig` of the plugin: `plan_proposal`, `verify_output`,
`checks_by_hand`, `turn_end`, `cleanup`, `pr_body`, and `compaction_reminder`. Claude Code passes each option to the
hook as the variable `CLAUDE_PLUGIN_OPTION_<KEY>`, and an unset variable counts as on. When a group is off, the hook
still writes the events of the session to the log.

A hook takes a snapshot of the files of the repository when a session loads the first Narrative skill, and at each
prompt of the user after that. The snapshot is the tree of the tracked and the untracked files. A hook builds the tree
in a temporary index with `git write-tree`. A branch, the stash list, the index and the files stay the same.

A cleanup starts at a `verify.py --cleanup` or `--prose-cleanup` run when the session doesn't have a cleanup, or after a
move of `HEAD`, such as a commit of the user after a review. A cleanup ends at the end of the lead subagent of
`/nar:cleanup`, or at the end of the turn of the user's session, after the tests of the end of the turn. The base of the
cleanup is the snapshot at the start of the turn of the first run, so a feature from an earlier turn stays out of the
totals. Before each --cleanup run, a hook writes the tree id of the base to snapshot.json in the cache directory of the
run. `verify.py` measures the cleanup against the tree.

The log of each session is in the plugin data directory, and has one JSON line for each of these events:
- a skill load
- a snapshot
- an edit
- a `verify.py` run
- a read of the review lists
- a read of verify-output.txt
- the start and the end of a cleanup
- a refusal at the end of a turn

When a prompt of the user has the word of a suggestion, such as `clean up`, a hook adds the note of the suggestion for
Claude, such as the note to suggest `/nar:cleanup`. The notes are in PROMPT_SUGGESTIONS.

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

import argparse
import contextlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


### standard library only. Claude Code runs this script with the python3 of the machine

# the root of the plugin that has this script
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
# the root in the path that started the hook. absolute() doesn't resolve a symlink, such as a symlinked ~/.claude
STARTED_ROOT = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT / 'core' / 'tools'))

import options  # noqa: E402


# the skill names of the plugin `nar` and of install.sh
NARRATIVE_SKILL = re.compile(
    r'^(?:nar:(?:python|gtnh|core|code|repo|page|proposal|brief|runbook|pr|words|hunt-gtnh|cleanup|cleanup-lead)'
    r'|narrative-(?:python|java|gtnh|core|repo|page|proposal|brief|runbook|pr))$',
)
# the suffixes of the source files that linters or Gradle check too. A --prose-only run leaves those tools out
CODE_TOOL_SUFFIXES = frozenset({'.py', '.java'})
# the suffixes of the source files whose comments only verify.py checks: the keys of LANGUAGE_OF_SUFFIX in
# lang/other/tools/codeprose.py. tests/hooks/run_hooks.py fails when the two lists differ
# fmt: off
PROSE_TOOL_SUFFIXES = frozenset({
    '.c', '.C', '.c++', '.cc', '.cpp', '.cppm', '.cu', '.cuh', '.cxx', '.h', '.h++', '.hh', '.hpp', '.hxx', '.inl',
    '.ipp', '.ixx', '.tcc', '.tpp',
    '.cjs', '.js', '.jsx', '.mjs', '.cts', '.mts', '.ts', '.tsx',
    '.sv', '.svh', '.v', '.vh',
    '.css',
})
# fmt: on
CHECKED_SUFFIXES = CODE_TOOL_SUFFIXES | PROSE_TOOL_SUFFIXES
# skill names of nar:pr
PR_SKILL = re.compile(r'^(?:nar:pr|narrative-pr)$')
PROPOSAL_SKILL = re.compile(r'^(?:nar:proposal|narrative-proposal)$')
PLAN_WRITE_TOOLS = frozenset({'Write', 'Edit'})
# suffixes of a page that verify.py checks
PAGE_SUFFIXES = frozenset({'.md', '.markdown', '.html', '.htm', '.txt'})
# the files at the root of the narrative repository
NARRATIVE_SOURCE_FILES = ('skills.toml', 'assemble.py', 'build_skills.py')
# the data directory when Claude Code sets no CLAUDE_PLUGIN_DATA, such as a hook in settings.json
FALLBACK_DATA_DIR = Path.home() / '.cache' / 'narrative-hooks'
LISTS_NAME = 'review-lists.txt'
# the whole output of the last verify.py run, beside the review lists. OUTPUT_NAME and PRINTED_OUTPUT_BYTES are the
# constants of options.py and verify.py
OUTPUT_NAME = 'verify-output.txt'
PRINTED_OUTPUT_BYTES = 25_000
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
# `cd mod && python3 narrative-tools/verify.py`
CD = re.compile(r'(?:^|[;&(\n]\s*)cd\s+' + PATH_ARGUMENT)

# a redirect of one stream into another, such as `2>&1`. The `&` of such a redirect is not a command separator
STREAM_REDIRECT = re.compile(r'\d*>&\d+')
# matches:
# `V=/x/narrative-tools/verify.py; `
# `export VERIFY="/x/narrative-tools/verify.py" && `
SHELL_ASSIGNMENT = re.compile(
    r'(?:^|(?<=[;&|\n\s]))(?:export\s+)?(?P<name>[A-Za-z_]\w*)=(?P<value>"[^"]*"|\'[^\']*\'|[^\s;&|]+)'
)
# a Python interpreter with the options of the interpreter
INTERPRETER = r'(?<![\w.-])(?:python[\d.]*|py)(?:\.exe)?["\']?\s+(?:-X\s+\S+\s+|-[\w.]+\s+)*'
# the root of the plugin, or the folder of install.sh. joinedOf() writes each root of pluginRoots() as the variable
TOOLS_FOLDER = r'(?:\$\{?CLAUDE_PLUGIN_ROOT\}?|narrative-tools)["\']?[/\\]'
# matches:
# `/1a2b` in `~/.claude/plugins/cache/narrative/nar/1a2b/verify.py`
VERSION_FOLDER = r'[/\\][^/\\\s"\';&|]+(?=[/\\])'
# an interpreter, then a path into the folder of the tools. Only a path in quotes has a space
TOOLS_ROOT = INTERPRETER + r'(?:"(?:[^"\n]*[/\\])?|\'(?:[^\'\n]*[/\\])?|(?:[^\s"\';&|]*[/\\])?)' + TOOLS_FOLDER
# the characters of a path that only the shell can expand, such as `$FILES` and `src/*.py`
SHELL_EXPANSION = re.compile(r'[$*?\[{]')
# matches:
# `$(git diff --name-only)`
# `` `git diff --name-only | sort` ``
SUBSTITUTION = re.compile(r'\$\([^()]*\)|`[^`]*`')
# the text up to the end of a command: a separator outside quotes, or the `)` of a subshell
# matches:
# `--cache-dir "A & B" src`
RUN_ARGUMENTS = re.compile(r'(?:"(?:\\.|[^"\\])*"|\'[^\']*\'|\\.|[^;&|\n()"\'\\])*')
# matches:
# `2> errors.txt`
# `<<'EOF'`
REDIRECT = re.compile(r'\d*(?:<<-?|>>?|<)\s*(?:"[^"]*"|\'[^\']*\'|[^\s;&|]+)')
# matches:
# `python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" .`
# `~/.local/share/narrative/lintenv/bin/python ~/.claude/skills/narrative-tools/verify.py`
# rejects:
# `cat narrative-tools/verify.py`
# `python3 tools/verify.py --all`
VERIFY_RUN = re.compile(TOOLS_ROOT + r'verify\.py\b["\']?')
# matches:
# `python3 narrative-tools/verify.py . | tail -5`
# `python3 narrative-tools/verify.py --since HEAD |& grep NAR`
# rejects:
# `python3 narrative-tools/verify.py . > out.txt; tail out.txt`
# `python3 narrative-tools/verify.py . || echo failed`
VERIFY_PIPE = re.compile(
    TOOLS_ROOT + r'verify\.py\b[^;&|\n]*\|&?(?!\|)\s*(?:\S*/)?'
    r'(?:grep|egrep|fgrep|rg|head|tail|sed|awk|cut|sort|uniq|wc|less|more)\b',
)
# matches:
# `python3 narrative-tools/verify.py . > out.txt`
# `python3 narrative-tools/verify.py --words --files a.java &> words.txt`
# rejects:
# `python3 narrative-tools/verify.py . 2> errors.txt`
# `python3 narrative-tools/verify.py . || echo failed`
VERIFY_REDIRECT = re.compile(TOOLS_ROOT + r'verify\.py\b[^;&|\n]*(?:(?<![\d>])>|&>)')
# a command that prints part of a file
FILTER = r'(?:grep|egrep|fgrep|rg|head|tail|sed|awk|cut|sort|uniq|less|more)'
# matches:
# `tail -40 .narrative_cache/verify-output.txt`
# `cat .narrative_cache/verify-output.txt | grep NAR`
# rejects:
# `cat .narrative_cache/verify-output.txt`
OUTPUT_FILTER = re.compile(
    rf'\b{FILTER}\b[^;&|\n]*{re.escape(OUTPUT_NAME)}|{re.escape(OUTPUT_NAME)}[^;&|\n]*\|&?\s*(?:\S*/)?{FILTER}\b',
)
# matches:
# `grep -v NAR101`
# `grep -Ev 'NAR1(01|16)'`
GREP_OUT_CODES = re.compile(r'\b[ef]?grep\b[^|;&\n]*\s-[A-Za-z]*v[A-Za-z]*\b[^|;&\n]*NAR')
# matches:
# `python3 narrative-tools/lang/java/tools/javachecks.py src/`
# `~/.local/share/narrative/lintenv/bin/python narrative-tools/core/tools/agentverbs.py src/`
# rejects:
# `cat narrative-tools/lang/python/tools/checks.py`
# `python3 scripts/checks.py`
SKILL_CHECK = re.compile(TOOLS_ROOT + r'(?:\w+[/\\])*(?:checks|javachecks|agentverbs)\.py\b(?P<rest>[^;&|\n]*)')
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
# the events that start or end a cleanup for the main session and each subagent
CLEANUP_BOUNDS = frozenset({'cleanup-end', 'cleanup-start'})
# a skill that the user starts with a slash command at the start of a prompt. The skill doesn't go through the Skill
# tool
# matches:
# `/nar:cleanup moboverlay`
# `/nar:gtnh clean up the overlay`
# rejects:
# `run /nar:cleanup on moboverlay`
SLASH_SKILL = re.compile(r'^\s*/(?P<name>nar:[a-z][\w-]*)(?![\w-])')
# the skill of the lead of a cleanup. Only the user's session starts the lead, and one agent of a turn loads the skill
CLEANUP_LEAD_SKILL = 'nar:cleanup-lead'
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
    'Narrative: run verify.py without a pipe or a redirect. The findings are on stdout, and the file of the three'
    ' review lists is named on the last line of the output. verify.py writes the whole output to verify-output.txt'
    ' beside the review lists. When stdout has only the path of verify-output.txt, read the whole file.'
    ' (R11-no-filter, R11-steps-summary)'
)
REDIRECT_REASON = (
    'Narrative: run verify.py without a redirect to a file. verify.py writes the whole output to verify-output.txt'
    ' beside the review lists, and prints an output that fits in the result of the run, so the findings are in that'
    ' result. (R11-no-filter, R15-verify-output)'
)
OUTPUT_FILTER_REASON = (
    'Narrative: read the whole verify-output.txt with the Read tool or cat, without grep, head, tail or another filter.'
    ' A filter leaves findings out. (R11-no-filter, R15-verify-output)'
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
    'Narrative: {path} changed after the last verify.py run that checks {suffix} files. Run verify.py on the changed'
    ' files once for the batch of edits, as in Procedures, then read the review lists. If you stop this turn to ask the'
    ' user a question before the work is done, say so in one line and end the turn again.'
)
PROSE_ONLY_REASON = (
    'Narrative: {path} changed after the last verify.py run without --prose-only. A run with --prose-only leaves out'
    ' the linters and Gradle. Run verify.py without --prose-only once before the turn ends, then read the review'
    ' lists. If you stop this turn to ask the user a question before the work is done, say so in one line and end the'
    ' turn again.'
)
CLEANUP_EDIT_REASON = (
    'Narrative: {path} changed after the last verify.py --cleanup run. This session cleans up comments, so run'
    ' verify.py with --cleanup once for the batch of edits, and put the line of the totals in the report.'
    ' (R15-refactor-first)'
)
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
    "Narrative: the last verify.py --cleanup run wrote the review lists and didn't write cleanup.json, so the"
    " run didn't measure the code lines and the words of the cleanup. Find the cause on the cleanup line of the output,"
    ' such as source files outside a git repository, fix the cause, and run verify.py with --cleanup again. When the'
    ' files are not in a git repository, say so in the report, and end the turn again.'
    ' (R15-refactor-first)'
)
OUTPUT_REASON = (
    'Narrative: the output of the last verify.py run was too long to print, and verify-output.txt beside the review'
    ' lists is not read. Read the whole file, take the steps for the findings, and end the turn again.'
    ' (R15-verify-output)'
)
LISTS_REASON = (
    'Narrative: the review lists of the last verify.py run are not read. Read the review-lists.txt file named on the'
    ' last line of the output, take the steps of Prose review, and say in your report how many entries of each list'
    ' you read.'
)
INLINE_BODY_REASON = (
    'Narrative: write the PR body into a file, such as .narrative_cache/pr-body.md, run verify.py on the'
    ' file with --pr-body, and pass the file with --body-file. verify.py reads a file, so an inline --body is'
    ' never checked.'
)
UNVERIFIED_BODY_REASON = (
    'Narrative: {path} changed after the last verify.py run on the file, or verify.py never ran on the file. Run'
    ' verify.py on {path} with --pr-body, read the review lists, then run this command again.'
)
CLEANUP_SUGGESTION = (
    'The user asked for a cleanup. A cleanup of code runs as the command /nar:cleanup. A lead subagent runs the'
    " cleanup, so this session's context stays small. Only the user can start the command. Before you"
    ' clean up code, ask the user whether to run `/nar:cleanup SCOPE`. Replace SCOPE with the files or the package of'
    ' the request. Clean up a page or other prose in this session with nar:page and verify.py --prose-cleanup.'
)
SECOND_LEAD_REASON = (
    "Narrative: this cleanup's lead runs already. You are a subagent of the cleanup. Take only your brief's step, and"
    " return the step's report."
)
COMPACT_CONTEXT = (
    'Before compaction, this session loaded the Narrative skills {skills}. The summary has no rules of those skills.'
    ' Load each skill again with the Skill tool before the next edit or verify.py run.'
)
PLAN_MODE_NOTE = 'Plan mode is on. Load nar:proposal with the Skill tool before you write the plan file.'
PLAN_WRITE_REASON = (
    'Narrative: in plan mode, load nar:proposal with the Skill tool before you write the plan file, then write the plan'
    ' by the rules of nar:proposal.'
)


def main() -> int:
    """Read the hook input of one event, record the event, and print a refusal or added context.

    Input that is not JSON, or has no session id, gets no reply. After a change of the hook input format, the hooks do
    nothing, and no session is blocked.
    """
    event = sys.argv[1] if len(sys.argv) > 1 else ''
    if os.environ.get('NARRATIVE_HOOKS', '').strip().lower() in OFF_VALUES or not optionOn(HookOption.ALL_HOOKS):
        return 0
    try:
        hook_input = json.loads(sys.stdin.read() or '{}')
    except json.JSONDecodeError:
        return 0
    session = Session.of(hook_input)
    if session is None:
        return 0
    in_narrative_source = inNarrativeSource(Path(hook_input.get('cwd') or '.'))
    if in_narrative_source:
        recordProposalLoad(session, event, hook_input)
    match event:
        case 'pre-tool':
            reply = planWriteDenial(session, hook_input)
            if reply is None and not in_narrative_source:
                reply = preTool(session, hook_input)
        case 'user-prompt':
            notes = [] if in_narrative_source else userPrompt(session, hook_input)
            if planWithoutProposal(session, hook_input):
                notes.append(PLAN_MODE_NOTE)
            reply = promptReply(notes)
        case _ if in_narrative_source:
            reply = None
        case 'post-tool':
            postTool(session, hook_input)
            reply = None
        case 'stop':
            reply = stop(session, hook_input)
        case 'subagent-stop':
            reply = stop(session, hook_input, agent=str(hook_input.get('agent_id') or ''))
        case 'session-start':
            reply = sessionStart(session)
        case _:
            reply = None
    if reply is not None:
        print(json.dumps(reply))
    return 0


def optionOn(option: HookOption) -> bool:
    """Claude Code passes a boolean plugin option as `true` or `false`. An unset option is on."""
    raw_value = os.environ.get(f'CLAUDE_PLUGIN_OPTION_{option.value.upper()}', '')
    return raw_value.strip().lower() not in OFF_VALUES


def recordProposalLoad(session: Session, event: str, hook_input: dict[str, object]) -> None:
    tool_input = hook_input.get('tool_input')
    if event == 'pre-tool' and hook_input.get('tool_name') == 'Skill' and isinstance(tool_input, dict):
        name = str(tool_input.get('skill', ''))
    elif event == 'user-prompt' and (slash := SLASH_SKILL.match(str(hook_input.get('prompt') or ''))):
        name = slash.group('name')
    else:
        return
    if PROPOSAL_SKILL.match(name):
        session.record({'event': 'skill', 'name': name})


def planWriteDenial(session: Session, hook_input: dict[str, object]) -> dict[str, object] | None:
    is_plan_write = hook_input.get('tool_name') in PLAN_WRITE_TOOLS and planWithoutProposal(session, hook_input)
    return denial(PLAN_WRITE_REASON) if is_plan_write else None


def planWithoutProposal(session: Session, hook_input: dict[str, object]) -> bool:
    if hook_input.get('permission_mode') != 'plan' or session.agent is not None:
        return False
    if not optionOn(HookOption.PLAN_PROPOSAL):
        return False
    # the Skill call of a subagent puts the skill in the context of the subagent only
    return not any(
        entry.get('event') == 'skill' and entry.get('agent') is None and PROPOSAL_SKILL.match(str(entry.get('name')))
        for entry in session.events()
    )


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
        is_second_lead = name == CLEANUP_LEAD_SKILL and loadedByAnotherAgent(session, name)
        if is_second_lead and optionOn(HookOption.CLEANUP):
            return denial(SECOND_LEAD_REASON)
        if NARRATIVE_SKILL.match(name):
            session.record({'event': 'skill', 'name': name})
            if session.lastIndex(session.events(), 'snapshot-started', this_turn=False) < 0:
                takeSnapshot(session, Path(str(hook_input.get('cwd') or '.')))
        return None
    if not session.skills():
        return None
    if tool in ('Agent', 'Task'):
        is_lead_brief = CLEANUP_LEAD_SKILL in str(tool_input.get('prompt', ''))
        is_second_lead = is_lead_brief and session.agent is not None
        return denial(SECOND_LEAD_REASON) if is_second_lead and optionOn(HookOption.CLEANUP) else None
    if tool == 'Read' and str(tool_input.get('file_path', '')).endswith(LISTS_NAME):
        session.record({'event': 'lists'})
        return None
    if tool == 'Read' and str(tool_input.get('file_path', '')).endswith(OUTPUT_NAME):
        session.record({'event': 'output'})
        return None
    if tool != 'Bash':
        return None
    command = str(tool_input.get('command', ''))
    cwd = Path(str(hook_input.get('cwd') or '.'))
    reason = refusalOf(command)
    is_pr_session = any(PR_SKILL.match(name) for name in session.skills())
    if reason is None and is_pr_session and optionOn(HookOption.PR_BODY):
        reason = bodyRefusalOf(session, command, cwd)
    if reason is not None:
        return denial(reason)
    joined = joinedOf(command)
    for run in VERIFY_RUN.finditer(joined):
        recordRun(session, joined, run, cwd=cwd)
    if LISTS_NAME in command:
        session.record({'event': 'lists'})
    if OUTPUT_NAME in command:
        session.record({'event': 'output'})
    return None


def recordRun(session: Session, command: str, run: re.Match[str], *, cwd: Path) -> None:
    """Record a `verify.py` run with the files that the run checks, and write the snapshot for a run with --cleanup.

    A run that doesn't check a file, such as a run with --help or --keep, or with a wrong option, isn't recorded.
    """
    args = readRunArguments(command[run.end() :])
    if args is None or args.keep:
        return
    directory = runDirectoryOf(command, run.start(), cwd)
    lists_path = joinPath(directory, str(args.cache_dir)) / LISTS_NAME
    cleanup = bool(args.cleanup or args.prose_cleanup)
    if cleanup:
        writeSnapshot(startCleanup(session, directory), lists_path.parent)
    # --words prints names, and doesn't check a file
    paths = [] if args.words else [str(path) for path in args.paths if path != options.STDIN_PATH]
    roots = [rootOf(directory, path) for path in paths]
    if not args.paths and not args.words:
        roots = [rootOf(directory, str(args.project or '.'))]
    session.record(
        {
            'event': 'verify',
            'started': time.time(),
            'lists': str(lists_path),
            'checks': sorted(CHECKED_SUFFIXES - CODE_TOOL_SUFFIXES if args.prose_only else CHECKED_SUFFIXES),
            'roots': roots,
            'prose_only': args.prose_only,
            'cleanup': cleanup,
            'pages': [root for path, root in zip(paths, roots, strict=False) if isPagePath(path)],
        },
    )


def readRunArguments(rest: str) -> argparse.Namespace | None:
    """Parse the arguments of a `verify.py` run from the text after the script.

    Returns:
        None when verify.py doesn't check a file, such as for --help or an unknown option.
    """
    written = REDIRECT.sub(' ', SUBSTITUTION.sub('*', rest))
    found = RUN_ARGUMENTS.match(written)
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return options.readArguments(wordsOf(found.group(0) if found else ''))
    except SystemExit:
        return None


def rootOf(directory: Path, written: str) -> str:
    """Return the resolved path of an argument of a run. For a path that only the shell can expand, return the root of
    the file system, so the run counts for every file."""
    path = joinPath(directory, written)
    return path.anchor or '/' if SHELL_EXPANSION.search(str(path)) else str(path.resolve())


def joinPath(directory: Path, written: str) -> Path:
    if sys.platform == 'win32':
        # Git Bash writes `C:/Users` as `/c/Users`
        written = re.sub(r'^/([A-Za-z])/', r'\1:/', written)
    return directory / Path(written).expanduser()


def isPagePath(path: str) -> bool:
    return Path(path).suffix.lower() in PAGE_SUFFIXES


def loadedByAnotherAgent(session: Session, skill: str) -> bool:
    """Decide whether an agent other than the agent of the hook call loaded a skill in this turn."""
    return any(
        entry.get('event') == 'skill' and entry.get('name') == skill and entry.get('agent') != session.agent
        for entry in session.events()
        if session.inTurn(entry)
    )


def denial(reason: str) -> dict[str, object]:
    return {
        'hookSpecificOutput': {
            'hookEventName': 'PreToolUse',
            'permissionDecision': 'deny',
            'permissionDecisionReason': reason,
        },
    }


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

    A cleanup starts at the first --cleanup run after the end of the last cleanup, and at the first --cleanup run after
    a move of `HEAD`, such as a commit of the user after a review. The base of a new cleanup is the snapshot at the
    start of the turn of the run. The start goes to the log as a `cleanup-start` event, with the base and `HEAD`.

    Returns:
        The base for snapshot.json: the tree and the repository of the snapshot, or the cause of a missing snapshot.
    """
    events = session.events()
    start = session.lastIndex(events, 'cleanup-start', this_turn=False)
    head = readHead(directory)
    if start > session.lastIndex(events, 'cleanup-end', this_turn=False) and events[start].get('head') == head:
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


def joinedOf(command: str) -> str:
    """Return the command with each stream redirect such as `2>&1` blanked, and with each `$NAME` or `${NAME}` of a
    variable that the command sets replaced by the value. The root of the plugin becomes `${CLAUDE_PLUGIN_ROOT}`. An
    agent can run `V=/x/narrative-tools/verify.py; python3 $V .`, and the checks of a `verify.py` run match only the
    path of the script.
    """
    # a backslash at the end of a line continues the command on the next line
    joined = STREAM_REDIRECT.sub(' ', re.sub(r'\\\r?\n', ' ', command))
    for assignment in SHELL_ASSIGNMENT.finditer(joined):
        value = assignment.group('value').strip('\'"')
        name = re.escape(assignment.group('name'))
        joined = re.sub(rf'\$(?:{name}\b|\{{{name}\}})', value.replace('\\', '\\\\'), joined)
    for pattern in pluginRoots():
        joined = re.sub(pattern, '${CLAUDE_PLUGIN_ROOT}', joined)
    return joined


def pluginRoots() -> list[str]:
    """List a pattern for each way that a command writes the root of the plugin.

    The plugin cache has a folder for each version at `<cache>/<marketplace>/<plugin>/<commit>/`. A session from before
    an update of the plugin has the folder of the earlier version in the text of the skills, so in the cache a pattern
    matches the folder of any version.
    """
    patterns: list[str] = []
    for root in (STARTED_ROOT, PLUGIN_ROOT):
        is_cached = len(root.parents) > 2 and root.parents[2].name == 'cache'
        folder = root.parent if is_cached else root
        posix_folder = folder.as_posix()
        # Git Bash writes `C:/Users` as `/c/Users`
        shell_folder = f'/{posix_folder[0].lower()}{posix_folder[2:]}' if posix_folder[1:2] == ':' else posix_folder
        written_folders = [str(folder), posix_folder, shell_folder]
        if folder.is_relative_to(Path.home()):
            written_folders.append(f'~/{folder.relative_to(Path.home()).as_posix()}')
        version = VERSION_FOLDER if is_cached else ''
        patterns.extend(re.escape(written) + version for written in written_folders)
    return patterns


def refusalOf(command: str) -> str | None:
    """Return the reason to refuse a shell command, or None for a command with no skipped step."""
    joined = joinedOf(command)
    if optionOn(HookOption.VERIFY_OUTPUT):
        if VERIFY_PIPE.search(joined):
            return PIPE_REASON
        if VERIFY_REDIRECT.search(joined):
            return REDIRECT_REASON
        if OUTPUT_FILTER.search(joined):
            return OUTPUT_FILTER_REASON
        if GREP_OUT_CODES.search(joined):
            return GREP_REASON
    if not optionOn(HookOption.CHECKS_BY_HAND):
        return None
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
    body_path = str(joinPath(runDirectoryOf(joined, gh.start(), cwd), shown).resolve())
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


def wordsOf(arguments: str) -> list[str]:
    try:
        return shlex.split(arguments)
    except ValueError:
        return arguments.split()


def runDirectoryOf(command: str, start: int, cwd: Path) -> Path:
    """Return the directory of a command at an offset of a shell line: the last `cd` before the offset, else `cwd`."""
    directory = cwd
    # a `cd` in a finished subshell, such as `(cd mod && make)`, doesn't change the directory of a later command
    for found in CD.finditer(re.sub(r'\([^()]*\)', ' ', command[:start])):
        directory = joinPath(directory, found.group(1).strip('"\''))
    return directory


def userPrompt(session: Session, hook_input: dict[str, object]) -> list[str]:
    """Take a snapshot at each prompt of a session with a Narrative skill, as the base of a cleanup that starts in the
    turn, and return the note of each suggestion of PROMPT_SUGGESTIONS that the prompt matches.

    A skill that the user starts with a slash command, such as `/nar:cleanup moboverlay`, doesn't go through the Skill
    tool, so userPrompt() records a load of the skill.
    """
    prompt = str(hook_input.get('prompt') or '')
    slash = SLASH_SKILL.match(prompt)
    command = slash.group('name') if slash else None
    if command is not None and NARRATIVE_SKILL.match(command):
        session.record({'event': 'skill', 'name': command})
    if not session.skills():
        return []
    takeSnapshot(session, Path(str(hook_input.get('cwd') or '.')))
    return [
        suggestion.note
        for suggestion in PROMPT_SUGGESTIONS
        if suggestion.pattern.search(prompt) and command != suggestion.command and optionOn(suggestion.option)
    ]


def promptReply(notes: list[str]) -> dict[str, object] | None:
    if not notes:
        return None
    return {
        'hookSpecificOutput': {
            'hookEventName': 'UserPromptSubmit',
            'additionalContext': '\n\n'.join(notes),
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
    project = Path(os.environ.get('CLAUDE_PROJECT_DIR') or str(hook_input.get('cwd') or '.')).resolve()
    resolved = path.resolve()
    is_project_source = (
        resolved.is_relative_to(project) and DEFAULT_CACHE_DIR not in resolved.relative_to(project).parts
    )
    if path.suffix in CHECKED_SUFFIXES and is_project_source:
        session.record({'event': 'edit', 'path': edited, 'resolved': str(resolved)})
    elif isPagePath(edited):
        session.record({'event': 'page-edit', 'path': str(resolved)})


def stop(session: Session, hook_input: dict[str, object], *, agent: str | None = None) -> dict[str, object] | None:
    """Refuse the end of a turn once for each reason of `listRefusals()` that this turn hasn't had yet.

    Only an edit or a `verify.py` run of the turn that ends counts, so a later turn in which the agent only answers a
    question ends with no refusal. The turn is the `prompt_id` of the hook input. When the hook input doesn't have a
    `prompt_id`, every event counts. A refusal of one kind comes once in a turn. So a turn can still stop to ask the
    user a question, and an agent can keep a code without changes that the agent gives a reason for. The
    hook reads the refusals of the turn from the log. After a refusal by another Stop hook, Claude Code sets
    `stop_hook_active` too, so the hook doesn't read `stop_hook_active`, and the checks of this hook still run.

    Args:
        agent: The `agent_id` of a subagent for SubagentStop. Only the events of that subagent count.

    Returns:
        A Stop or SubagentStop refusal, or None to let the turn end.
    """
    if not session.skills():
        return None
    # the start and the end of a cleanup by any agent are the same for each agent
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
        if refusal.kind not in refused and optionOn(refusal.option):
            session.record({'event': 'refusal', 'kind': refusal.kind, **refusal.measured})
            return {'decision': 'block', 'reason': refusal.reason}
    # a cleanup ends with the lead subagent of /nar:cleanup, or with the turn of the user's session
    is_lead = any(entry.get('event') == 'skill' and entry.get('name') == CLEANUP_LEAD_SKILL for entry in events)
    has_open_cleanup = session.lastIndex(events, 'cleanup-start', this_turn=False) > session.lastIndex(
        events,
        'cleanup-end',
        this_turn=False,
    )
    if has_open_cleanup and (agent is None or is_lead):
        session.record({'event': 'cleanup-end'})
    return None


def listRefusals(session: Session, events: list[dict[str, object]]) -> list[Refusal]:
    """List the refusals of the end of the turn, in the order of the refusals: an edit of this turn after the last
    `verify.py` run for the language of the file, unread review lists, and a last `verify.py --cleanup` run without
    cleanup.json, or with the same code as the base.

    A cleanup with the same code as the base gets one refusal for each base.
    """
    refusals = []
    cleanup_start = max(
        session.lastIndex(events, 'cleanup-end', this_turn=False) + 1,
        session.lastIndex(events, 'cleanup-start', this_turn=False),
    )
    edit = uncheckedEdit(session, events, cleanup_start)
    if edit >= 0:
        path = Path(str(events[edit].get('path')))
        later_runs = [entry for entry in events[edit + 1 :] if entry.get('event') == 'verify']
        cleaning = cleanupSession(events[cleanup_start:edit])
        if cleaning and any(checksEdit(entry, events[edit]) for entry in later_runs):
            reason = CLEANUP_EDIT_REASON
        elif any(entry.get('prose_only') for entry in later_runs):
            reason = PROSE_ONLY_REASON
        else:
            reason = EDIT_REASON
        reason = reason.format(path=path, suffix=path.suffix)
        refusals.append(Refusal('edit', HookOption.TURN_END, reason))
    verify = session.lastIndex(events, 'verify', this_turn=True)
    if verify > session.lastIndex(events, 'output', this_turn=False) and wroteLongOutput(events[verify]):
        refusals.append(Refusal('output', HookOption.TURN_END, OUTPUT_REASON))
    if verify > session.lastIndex(events, 'lists', this_turn=False) and wroteLists(events[verify]):
        refusals.append(Refusal('lists', HookOption.TURN_END, LISTS_REASON))
    cleanup = [
        index
        for index, entry in enumerate(events)
        if index >= cleanup_start and entry.get('cleanup') and session.inTurn(entry)
    ]
    record = readCleanup(events[cleanup[-1]]) if cleanup else None
    if record is None:
        # finishRun() of verifycore.py writes cleanup.json before the review lists, so new lists without cleanup.json
        # come from a run where measureCleanup() failed
        if cleanup and wroteLists(events[cleanup[-1]]):
            refusals.append(Refusal('unmeasured', HookOption.CLEANUP, UNMEASURED_REASON))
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
        refusals.append(Refusal('unchanged', HookOption.CLEANUP, reason, {'base': base_id}))
    return refusals


def uncheckedEdit(session: Session, events: list[dict[str, object]], cleanup_start: int) -> int:
    """Return the index of the last edit of this turn with no later `verify.py` run that checks the file, or -1.

    After a --cleanup run at `cleanup_start` or later, only a later run with --cleanup checks an edit.
    """
    unchecked = -1
    for index, entry in enumerate(events):
        if entry.get('event') != 'edit' or not session.inTurn(entry):
            continue
        cleaning = cleanupSession(events[cleanup_start:index])
        later = [run for run in events[index + 1 :] if not cleaning or run.get('cleanup')]
        if not any(checksEdit(run, entry) for run in later):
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


def checksEdit(entry: dict[str, object], edit: dict[str, object]) -> bool:
    """Decide whether an event is a `verify.py` run that checks the file of an edit: the run has the tools of the
    suffix, and the file or a directory above the file is a path of the run. An event of an older version of this script
    doesn't have the paths, and counts for every file.
    """
    if entry.get('event') != 'verify':
        return False
    checks, roots = entry.get('checks'), entry.get('roots')
    edited = Path(str(edit.get('resolved') or edit.get('path')))
    if isinstance(checks, list) and edited.suffix not in checks:
        return False
    return not isinstance(roots, list) or any(edited.is_relative_to(str(root)) for root in roots)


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


def wroteLongOutput(verify: dict[str, object]) -> bool:
    """Decide whether a `verify.py` run wrote a verify-output.txt too long to print. The file is beside the review
    lists."""
    started = verify.get('started')
    lists = verify.get('lists')
    if not isinstance(started, (int, float)) or not isinstance(lists, str):
        return False
    try:
        output = Path(lists).with_name(OUTPUT_NAME).stat()
    except OSError:
        return False
    return output.st_mtime >= started and output.st_size > PRINTED_OUTPUT_BYTES


def sessionStart(session: Session) -> dict[str, object] | None:
    """After compaction, name the Narrative skills that the session loaded, so the agent loads them again."""
    skills = session.skills()
    if not (skills and optionOn(HookOption.COMPACTION_REMINDER)):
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


class HookOption(Enum):
    """The value of each member is the key of a boolean option in the `userConfig` of marketplace.json."""

    # Claude Code rejects the whole plugin when the userConfig has the key `hooks`. The loader takes
    # `"hooks": {"type": "boolean"}` for a hook declaration outside hooks.json
    ALL_HOOKS = 'all_hooks'
    PLAN_PROPOSAL = 'plan_proposal'
    VERIFY_OUTPUT = 'verify_output'
    CHECKS_BY_HAND = 'checks_by_hand'
    TURN_END = 'turn_end'
    CLEANUP = 'cleanup'
    PR_BODY = 'pr_body'
    COMPACTION_REMINDER = 'compaction_reminder'


@dataclass(frozen=True)
class Refusal:
    """A refusal of the end of a turn, with the measures that the log keeps for a later turn."""

    # `edit`, `lists`, `output`, `unmeasured` or `unchanged`
    kind: str
    option: HookOption
    reason: str
    # the base of a cleanup
    measured: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class PromptSuggestion:
    """A note for Claude at a prompt of the user that matches a pattern, unless the prompt starts with the command."""

    pattern: re.Pattern[str]
    note: str
    option: HookOption
    # the skill of the slash command that makes the note unnecessary, such as `nar:cleanup`
    command: str | None = None


# matches:
# `clean up the comments of moboverlay`
# `can you do a "cleanup" of the billing package?`
# rejects:
# `the cleanups of last week`
PROMPT_SUGGESTIONS = (
    PromptSuggestion(
        re.compile(r'\bclean[ -]?up\b', re.IGNORECASE),
        CLEANUP_SUGGESTION,
        HookOption.CLEANUP,
        command='nar:cleanup',
    ),
)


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
