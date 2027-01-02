"""Run narrative_hooks.py on each case and compare the reply with the expected reply.

Each case is a list of hook calls in one session, in a temporary project outside the narrative repository, with a
temporary plugin data directory. A case passes when the reply to the last call is the expected reply. The snapshot
checks run the hooks in a temporary git repository, and measure a cleanup of a PR with wording.py of core/tools.

Usage:
    $ python3 tests/hooks/run_hooks.py

Exit codes:
    0  every case gave its expected reply
    1  at least one case did not
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType


# the launcher of hooks.json, which runs narrative_hooks.py with the first Python 3.11 on PATH
LAUNCHER_PATH = Path(__file__).resolve().parents[2] / 'hooks' / 'run.sh'
HOOKS_DIR = Path(__file__).resolve().parents[2] / 'hooks'
PLUGIN_ROOT = Path(__file__).resolve().parents[2]
CORE_TOOLS_DIR = PLUGIN_ROOT / 'core' / 'tools'
OTHER_TOOLS_DIR = PLUGIN_ROOT / 'lang' / 'other' / 'tools'
# resolved once, because some cases run the launcher with a PATH that has no sh
SHELL_PATH = shutil.which('sh') or '/bin/sh'

REFUSED_COMMANDS = [
    'python3 /x/narrative-tools/verify.py . | tail -5',
    'python3 /x/narrative-tools/verify.py . 2>&1 | grep NAR',
    'python3 ~/.claude/skills/narrative-tools/verify.py --since HEAD |& head -40',
    'python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . | sed -n 1,20p',
    f'python3 {PLUGIN_ROOT}/verify.py src/ | tail',
    'python3 ~/.claude/skills/narrative-tools/core/tools/agentverbs.py src/',
    'grep -v NAR101 out.txt',
    "grep -Ev 'NAR1(01|16)' out.txt",
    'python3 /x/narrative-tools/lang/java/tools/javachecks.py src/',
    'python3 ${CLAUDE_PLUGIN_ROOT}/core/tools/agentverbs.py src/',
    'ruff check src/',
    'PATH=venv/bin:$PATH mypy --strict .',
    'uv run pylint src',
    './gradlew spotlessApply',
    'cd mod && ./gradlew --offline checkstyleMain pmdMain',
    'python3 /x/narrative-tools/verify.py docs/report.html --no-fix | head -40',
    'python3 ~/.claude/skills/narrative-tools/verify.py - 2>&1 | grep NAR',
    'python3 /x/narrative-tools/verify.py src --words --name cellCount | head',
    'python3 /x/narrative-tools/verify.py . > out.txt; echo exit=$?',
    'python3 /x/narrative-tools/verify.py --words --files a.java &> words.txt',
    'python3 /x/narrative-tools/verify.py --words --name cellCount >> words.txt',
    'tail -40 .narrative_cache/verify-output.txt',
    'cat .narrative_cache/verify-output.txt | grep NAR',
    'V=/x/narrative-tools/verify.py; python3 $V . | tail -5',
    'python3 "/x/my skills/narrative-tools/verify.py" . | tail -5',
    'py -3 C:/skills/narrative-tools/verify.py . | tail -5',
    'python3 /x/narrative-tools/verify.py \\\n  src | tail -5',
    'export VERIFY="/x/narrative-tools/verify.py" && python3 "${VERIFY}" --since HEAD > out.txt',
]
ALLOWED_COMMANDS = [
    'python3 /x/narrative-tools/verify.py . 2>&1',
    'python3 /x/narrative-tools/verify.py . 2> errors.txt',
    'cat .narrative_cache/verify-output.txt',
    'python3 /x/narrative-tools/verify.py . || echo failed',
    'cat /x/narrative-tools/verify.py | head -20',
    'python3 /x/other-narrative-tools/verify.py . | tail -5',
    'python3 /x/narrative-tools/unitchecks.py src/',
    'grep -n main scripts/verify.py | head',
    'python3 tools/verify.py --all | tail',
    'python3 scripts/checks.py',
    'cat checks.py',
    'pip install mypy',
    'cat mypy.ini',
    'python3 /x/narrative-tools/lang/java/tools/javachecks.py --rewrap src/Plan.java',
    'python3 /x/narrative-tools/lang/python/tools/checks.py --help',
    'python3 /x/narrative-tools/lang/other/tools/codeprose.py src/grid.cpp',
    './gradlew build',
    'cat .narrative_cache/review-lists.txt',
    'grep -n restock src/inventory.py',
    'git diff | head -20',
]


def main() -> int:
    cases = [*commandCases(), *sessionCases(), *pullRequestCases(), *planModeCases(), *optionCases()]
    wrong = [case.name for case in cases if not passes(case)]
    if not proseSuffixesEqual():
        wrong.append('PROSE_TOOL_SUFFIXES of narrative_hooks.py and the suffixes of codeprose.py differ')
    snapshot_checks = checkSnapshots()
    path_checks = checkPluginPaths()
    wrong += [name for name, passed in {**snapshot_checks, **path_checks}.items() if not passed]
    for name in wrong:
        print(f'wrong: {name}')
    print(f'{len(wrong)} of {len(cases) + 1 + len(snapshot_checks) + len(path_checks)} cases wrong')
    return 1 if wrong else 0


def commandCases() -> list[Case]:
    cases = [Case(f'refuse {command}', [SKILL_LOAD, bash(command)], 'deny') for command in REFUSED_COMMANDS]
    cases += [Case(f'allow {command}', [SKILL_LOAD, bash(command)], None) for command in ALLOWED_COMMANDS]
    other_skill = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'pdf'}})
    pipe = bash('python3 /x/narrative-tools/verify.py . | tail -5')
    cases.append(Case('no skill loaded: allow a pipe', [pipe], None))
    for skill in ('nar:brief', 'narrative-runbook', 'nar:repo', 'nar:words', 'nar:hunt-gtnh'):
        load = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': skill}})
        cases.append(Case(f'{skill} loaded: refuse a pipe', [load, pipe], 'deny'))
    cases.append(Case('another skill loaded: allow a pipe', [other_skill, pipe], None))
    by_hand = [SKILL_LOAD, bash('ruff check core/')]
    cases.append(Case('narrative repository: allow a check by hand', by_hand, None, in_narrative=True))
    cases.append(Case('NARRATIVE_HOOKS=off: allow a pipe', [SKILL_LOAD, pipe], None, hooks_off=True))
    cases.append(Case('failing python3, as the Store alias: python refuses', [SKILL_LOAD, pipe], 'deny', path='alias'))
    cases.append(Case('no Python on PATH: allow a pipe', [SKILL_LOAD, pipe], None, path='empty'))
    return cases


def sessionCases() -> list[Case]:
    """List the cases of edits, `verify.py` runs, reads of the review lists, turn ends and compaction."""
    verify = bash('python3 /x/narrative-tools/verify.py .')
    python = bash('python3 /x/narrative-tools/verify.py src/a.py --since HEAD')
    page = bash('python3 /x/narrative-tools/verify.py docs/report.html --no-fix')
    java = bash('python3 /x/narrative-tools/verify.py A.java --since HEAD')
    core = bash('python3 /x/narrative-tools/verify.py src/grid.cpp src/grid.C')
    by_variable = bash('python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" 2>&1')
    lists = writeLists('.narrative_cache')
    read_verify = bash('cat /x/narrative-tools/verify.py')
    cat_lists = bash('cat .narrative_cache/review-lists.txt')
    lists_path = '/p/.narrative_cache/review-lists.txt'
    read_lists = Call('pre-tool', {'tool_name': 'Read', 'tool_input': {'file_path': lists_path}})
    output_path = '/p/.narrative_cache/verify-output.txt'
    read_output = Call('pre-tool', {'tool_name': 'Read', 'tool_input': {'file_path': output_path}})
    long_output = writeOutput('.narrative_cache', 30_000)
    short_output = writeOutput('.narrative_cache', 2_000)
    outside = Call('post-tool', {'tool_name': 'Write', 'tool_input': {'file_path': '/tmp/scratch/probe.py'}})
    compact = Call('session-start', {'source': 'compact'})
    cleanup = bash('python3 /x/narrative-tools/verify.py . --cleanup --no-fix')
    java_cleanup = bash('python3 /x/narrative-tools/verify.py --cleanup --prose-only')
    prose_cleanup = bash('python3 /x/narrative-tools/verify.py docs/report.md --prose-cleanup --no-fix')
    grew = writeCleanup(['code lines'], ['src/a.py'])
    shrank = writeCleanup([], ['src/a.py'])
    unchanged = writeCleanup([], [])
    sub_edit = asAgent(edit('src/a.py'), 'a1')
    sub_verify = asAgent(verify, 'a1')
    sub_lists = asAgent(cat_lists, 'a1')
    sub_stop = Call('subagent-stop', {'stop_hook_active': False, 'agent_id': 'a1'})
    same_code = writeCleanup([], [], base='tree1')
    same_code_new_base = writeCleanup([], [], base='tree2')
    return [
        Case(
            'code of the base refused in turn 1, the same base in turn 2: allow the end',
            [
                SKILL_LOAD,
                cleanup,
                same_code,
                cat_lists,
                STOP,
                *inTurns([edit('src/a.py'), cleanup, same_code, cat_lists, STOP], 'p2'),
            ],
            None,
        ),
        Case(
            'code of the base refused in turn 1, a new base in turn 2: refuse the end',
            [
                SKILL_LOAD,
                cleanup,
                same_code,
                cat_lists,
                STOP,
                *inTurns([edit('src/a.py'), cleanup, same_code_new_base, cat_lists, STOP], 'p2'),
            ],
            'block-unchanged',
        ),
        Case(
            'cleanup, edit, verify without --cleanup: refuse the end',
            [SKILL_LOAD, cleanup, cat_lists, edit('src/a.py'), verify, cat_lists, STOP],
            'block-cleanup',
        ),
        Case(
            'cleanup, edit, cleanup again: allow the end',
            [SKILL_LOAD, cleanup, cat_lists, edit('src/a.py'), cleanup, cat_lists, STOP],
            None,
        ),
        Case('edit, verify without --cleanup in no cleanup: allow', [SKILL_LOAD, edit('a.py'), verify, STOP], None),
        Case('cleanup whose totals grew: allow the end', [SKILL_LOAD, cleanup, grew, cat_lists, STOP], None),
        Case(
            'cleanup that grew, unread lists, lists read after the refusal: allow the second end',
            [SKILL_LOAD, cleanup, grew, lists, STOP, cat_lists, STOP_AGAIN],
            None,
        ),
        Case('cleanup whose totals fell: allow the end', [SKILL_LOAD, cleanup, shrank, cat_lists, STOP], None),
        Case(
            'cleanup with the code of the base: refuse the end',
            [SKILL_LOAD, cleanup, unchanged, cat_lists, STOP],
            'block-unchanged',
        ),
        Case(
            'Java cleanup with the code of the base: refuse the end',
            [SKILL_LOAD, java_cleanup, unchanged, cat_lists, STOP],
            'block-unchanged',
        ),
        Case(
            'cleanup that wrote the lists without cleanup.json: refuse the end',
            [SKILL_LOAD, cleanup, lists, cat_lists, STOP],
            'block-unmeasured',
        ),
        Case(
            'cleanup that wrote the lists without cleanup.json, second end: allow',
            [SKILL_LOAD, cleanup, lists, cat_lists, STOP, STOP_AGAIN],
            None,
        ),
        Case(
            'cleanup with the code of the base, second end: allow',
            [SKILL_LOAD, cleanup, unchanged, cat_lists, STOP, STOP_AGAIN],
            None,
        ),
        Case(
            'cleanup with the code of the base and grown totals: refuse for the code',
            [SKILL_LOAD, cleanup, writeCleanup(['comment and docstring words'], []), cat_lists, STOP],
            'block-unchanged',
        ),
        Case('cleanup.json of an earlier run: allow the end', [SKILL_LOAD, grew, cleanup, cat_lists, STOP], None),
        Case(
            'cleanup run before the first edit, with no file different from the base: allow the end',
            [SKILL_LOAD, cleanup, writeCleanup([], [], changed=()), cat_lists, STOP],
            None,
        ),
        Case(
            'cleanup.json without code_changed, from an older verify.py: allow the end',
            [SKILL_LOAD, cleanup, writeCleanup([]), cat_lists, STOP],
            None,
        ),
        Case(
            'cleanup that grew in turn 1, end of turn 2: allow',
            [SKILL_LOAD, cleanup, grew, inTurn(STOP, 'p2')],
            None,
        ),
        Case(
            'cleanup in turn 1, edit and verify without --cleanup in turn 2: allow the end',
            [
                SKILL_LOAD,
                cleanup,
                cat_lists,
                STOP,
                STOP_AGAIN,
                *inTurns([edit('src/a.py'), verify, cat_lists, STOP], 'p2'),
            ],
            None,
        ),
        Case(
            "cleanup, the end of a subagent that isn't the lead, edit, verify without --cleanup: refuse the end",
            [SKILL_LOAD, cleanup, cat_lists, sub_stop, edit('src/a.py'), verify, cat_lists, STOP],
            'block-cleanup',
        ),
        Case(
            'a prose cleanup, edit, verify without --cleanup: refuse the end',
            [SKILL_LOAD, prose_cleanup, cat_lists, edit('src/a.py'), verify, cat_lists, STOP],
            'block-cleanup',
        ),
        Case('clean up in a prompt: suggest /nar:cleanup', [SKILL_LOAD, CLEAN_UP_PROMPT], 'context'),
        Case('clean up with no skill loaded: nothing', [CLEAN_UP_PROMPT], None),
        Case(
            '/nar:gtnh clean up with no skill loaded: suggest /nar:cleanup',
            [Call('user-prompt', {'prompt': '/nar:gtnh clean up the overlay'})],
            'context',
        ),
        Case('/nar:cleanup with no skill loaded: no suggestion', [CLEANUP_COMMAND], None),
        Case('/nar:cleanup: the hooks turn on', [CLEANUP_COMMAND, edit('src/a.py'), STOP], 'block'),
        Case(
            'a second agent loads nar:cleanup-lead in the turn: refuse the load',
            [CLEANUP_COMMAND, asAgent(LEAD_LOAD, 'lead'), asAgent(LEAD_LOAD, 'w1')],
            'deny',
        ),
        Case(
            'the lead loads nar:cleanup-lead again: allow the load',
            [CLEANUP_COMMAND, asAgent(LEAD_LOAD, 'lead'), asAgent(LEAD_LOAD, 'lead')],
            None,
        ),
        Case("the user's session starts the lead: allow the start", [CLEANUP_COMMAND, LEAD_START], None),
        Case(
            'a subagent starts a lead: refuse the start',
            [CLEANUP_COMMAND, asAgent(LEAD_LOAD, 'lead'), asAgent(LEAD_START, 'w1')],
            'deny',
        ),
        Case(
            'the lead starts a subagent of a step: allow the start',
            [CLEANUP_COMMAND, asAgent(LEAD_LOAD, 'lead'), asAgent(STEP_START, 'lead')],
            None,
        ),
        Case(
            'cleanup of a subagent, then an edit of the session without --cleanup: refuse the end',
            [
                CLEANUP_COMMAND,
                asAgent(LEAD_LOAD, 'lead'),
                asAgent(cleanup, 'w1'),
                asAgent(cat_lists, 'w1'),
                edit('src/a.py'),
                verify,
                cat_lists,
                STOP,
            ],
            'block-cleanup',
        ),
        Case(
            'the lead ends, then an edit of the session without --cleanup: allow the end',
            [
                CLEANUP_COMMAND,
                asAgent(LEAD_LOAD, 'lead'),
                asAgent(cleanup, 'w1'),
                asAgent(cat_lists, 'w1'),
                subagentStop('lead'),
                edit('src/a.py'),
                verify,
                cat_lists,
                STOP,
            ],
            None,
        ),
        Case('subagent edit, main verify: refuse the subagent end', [SKILL_LOAD, sub_edit, verify, sub_stop], 'block'),
        Case(
            'subagent edit and verify: allow the subagent end',
            [SKILL_LOAD, sub_edit, sub_verify, sub_lists, sub_stop],
            None,
        ),
        Case(
            'subagent edit, subagent verify: allow the main end',
            [SKILL_LOAD, sub_edit, sub_verify, sub_lists, STOP],
            None,
        ),
        Case('edit, no verify: refuse the end', [SKILL_LOAD, edit('src/a.py'), STOP], 'block'),
        Case(
            'edit of a scratch script in the cache directory, no verify: allow the end',
            [SKILL_LOAD, edit('.narrative_cache/scratch/ledger.py'), STOP],
            None,
        ),
        Case('edit, verify, unread lists: refuse', [SKILL_LOAD, edit('src/a.py'), verify, lists, STOP], 'block'),
        Case('edit, verify that wrote no lists: allow the end', [SKILL_LOAD, edit('src/a.py'), verify, STOP], None),
        Case(
            'edit, verify through a shell variable, unread lists: refuse',
            [SKILL_LOAD, edit('src/a.py'), bash('V=/x/narrative-tools/verify.py; python3 $V .'), lists, STOP],
            'block',
        ),
        Case('lists of an earlier run only: allow the end', [SKILL_LOAD, lists, verify, STOP], None),
        Case(
            'verify with --cache-dir, unread lists: refuse the end',
            [SKILL_LOAD, bash('python3 /x/narrative-tools/verify.py . --cache-dir out/nc'), writeLists('out/nc'), STOP],
            'block',
        ),
        Case(
            'cd, then verify, unread lists: refuse the end',
            [
                SKILL_LOAD,
                bash('cd sub && python3 /x/narrative-tools/verify.py .'),
                writeLists('sub/.narrative_cache'),
                STOP,
            ],
            'block',
        ),
        Case('edit, verify, cat lists: allow the end', [SKILL_LOAD, edit('src/a.py'), verify, cat_lists, STOP], None),
        Case('edit, verify, Read lists: allow the end', [SKILL_LOAD, edit('A.java'), java, read_lists, STOP], None),
        Case('Java edit, run on a Python file: refuse the end', [SKILL_LOAD, edit('A.java'), python, STOP], 'block'),
        Case('Python edit, run on a Java file: refuse the end', [SKILL_LOAD, edit('src/a.py'), java, STOP], 'block'),
        Case(
            'Python and Java edits, a run on each file: allow the end',
            [SKILL_LOAD, edit('src/a.py'), edit('A.java'), java, python, STOP],
            None,
        ),
        Case(
            'Python, Java and C++ edits, one run on the directory: allow the end',
            [SKILL_LOAD, edit('src/a.py'), edit('A.java'), edit('src/grid.cpp'), verify, STOP],
            None,
        ),
        Case(
            'Python edit, a run on a Java file and a directory: allow the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py A.java src'), STOP],
            None,
        ),
        Case(
            'Python edit, a run with the value of --since and no path: allow the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py --since v1.java'), STOP],
            None,
        ),
        Case(
            'Python edit, verify --prose-only: refuse the end for the linters',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py --prose-only'), STOP],
            'block-prose-only',
        ),
        Case(
            'C++ edit, verify --prose-only: allow the end',
            [SKILL_LOAD, edit('src/grid.cpp'), bash('python3 /x/narrative-tools/verify.py --prose-only'), STOP],
            None,
        ),
        Case(
            'edit, verify by the path of the plugin, unread lists: refuse the end',
            [SKILL_LOAD, edit('A.java'), bash(f'python3 "{PLUGIN_ROOT}/verify.py" .'), lists, STOP],
            'block',
        ),
        Case(
            'edit, verify by the plugin variable: allow the end',
            [SKILL_LOAD, edit('A.java'), by_variable, STOP],
            None,
        ),
        Case(
            'Java edit, verify --prose-only: refuse the end for Gradle',
            [SKILL_LOAD, edit('A.java'), bash('python3 /x/narrative-tools/verify.py --prose-only --since HEAD'), STOP],
            'block-prose-only',
        ),
        Case(
            'Java edit, --prose-only, then a full run: allow the end',
            [SKILL_LOAD, edit('A.java'), bash('python3 /x/narrative-tools/verify.py --prose-only'), java, STOP],
            None,
        ),
        Case(
            '--prose-only of a later command: the run checks Java',
            [SKILL_LOAD, edit('A.java'), bash('python3 /x/narrative-tools/verify.py; echo --prose-only'), STOP],
            None,
        ),
        Case('C++ edit, run on the file: allow the end', [SKILL_LOAD, edit('src/grid.cpp'), core, STOP], None),
        Case('C++ edit, no verify: refuse the end', [SKILL_LOAD, edit('src/grid.hpp'), STOP], 'block'),
        Case('TSX edit, run on Python: refuse the end', [SKILL_LOAD, edit('web/App.tsx'), python, STOP], 'block'),
        Case('Python edit, run on a C++ file: refuse the end', [SKILL_LOAD, edit('src/a.py'), core, STOP], 'block'),
        Case(
            'Verilog edit, verify.py of install.sh: allow the end',
            [SKILL_LOAD, edit('rtl/fifo.sv'), bash('python3 ~/.claude/skills/narrative-tools/verify.py rtl/'), STOP],
            None,
        ),
        Case('upper-case .C edit, run on the file: allow the end', [SKILL_LOAD, edit('src/grid.C'), core, STOP], None),
        Case('verify, lists, then edit: refuse the end', [SKILL_LOAD, verify, cat_lists, edit('a.py'), STOP], 'block'),
        Case('second end of the turn: allow', [SKILL_LOAD, edit('src/a.py'), STOP, STOP_AGAIN], None),
        Case(
            'another Stop hook refused first: refuse the edit',
            [SKILL_LOAD, edit('src/a.py'), STOP_AGAIN],
            'block',
        ),
        Case(
            'edit refused in turn 1, edit in turn 2: refuse again',
            [SKILL_LOAD, edit('src/a.py'), STOP, inTurn(edit('src/b.py'), 'p2'), inTurn(STOP, 'p2')],
            'block',
        ),
        Case(
            'subagent refused for an edit: refuse the main end for the main edit',
            [SKILL_LOAD, asAgent(edit('src/a.py'), 'a1'), edit('src/b.py'), subagentStop('a1'), STOP],
            'block',
        ),
        Case('edit, cat verify.py: refuse the end', [SKILL_LOAD, edit('src/a.py'), read_verify, STOP], 'block'),
        Case(
            'edit, a run on another Python file: refuse the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py src/b.py'), STOP],
            'block',
        ),
        Case(
            'edit, a run on another directory: refuse the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py tools'), STOP],
            'block',
        ),
        Case(
            'edit, verify --help: refuse the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py --help'), STOP],
            'block',
        ),
        Case(
            'edit, a --words run: refuse the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py --words --files src/a.py'), STOP],
            'block',
        ),
        Case(
            'edit, a --keep run: refuse the end',
            [SKILL_LOAD, edit('A.java'), bash('python3 /x/narrative-tools/verify.py --keep A.java:3:NAR142'), STOP],
            'block',
        ),
        Case(
            'edit, files from a git command: allow the end',
            [
                SKILL_LOAD,
                edit('src/a.py'),
                bash('python3 /x/narrative-tools/verify.py $(git diff --name-only) --no-fix'),
                STOP,
            ],
            None,
        ),
        Case(
            'edit, files of a glob: allow the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py src/*.py 2>/dev/null'), STOP],
            None,
        ),
        Case(
            'edit, a command on two lines: allow the end',
            [SKILL_LOAD, edit('src/a.py'), bash('python3 /x/narrative-tools/verify.py --no-fix \\\n  src/a.py'), STOP],
            None,
        ),
        Case(
            'two edits, two runs in one command: allow the end',
            [
                SKILL_LOAD,
                edit('src/a.py'),
                edit('A.java'),
                bash('V=/x/narrative-tools/verify.py; python3 $V src/a.py && python3 $V A.java'),
                STOP,
            ],
            None,
        ),
        Case(
            'edit, a run on another file with a quoted `&`: refuse the end',
            [
                SKILL_LOAD,
                edit('a.py'),
                bash('python3 /x/narrative-tools/verify.py --cache-dir "A & B" other.py'),
                STOP,
            ],
            'block',
        ),
        Case(
            'edit, a run after a subshell with cd: refuse the end',
            [
                SKILL_LOAD,
                edit('sub/a.py'),
                bash('(cd sub && make) && python3 /x/narrative-tools/verify.py a.py'),
                STOP,
            ],
            'block',
        ),
        Case(
            'edit, verify in a subshell: allow the end',
            [SKILL_LOAD, edit('sub/a.py'), bash('(cd sub && python3 /x/narrative-tools/verify.py a.py)'), STOP],
            None,
        ),
        Case('edit in turn 1, end of turn 2: allow', [SKILL_LOAD, edit('src/a.py'), inTurn(STOP, 'p2')], None),
        Case(
            'edit in turn 2, end of turn 2: refuse',
            [SKILL_LOAD, inTurn(edit('src/a.py'), 'p2'), inTurn(STOP, 'p2')],
            'block',
        ),
        Case('verify in turn 1, end of turn 2: allow', [SKILL_LOAD, verify, inTurn(STOP, 'p2')], None),
        Case(
            'edit in turn 1, verify in turn 2, unread lists: refuse',
            [SKILL_LOAD, edit('src/a.py'), inTurn(verify, 'p2'), lists, inTurn(STOP, 'p2')],
            'block',
        ),
        Case('no skill loaded: allow the end', [edit('src/a.py'), STOP], None),
        Case('edit of a page: allow the end', [SKILL_LOAD, edit('README.md'), STOP], None),
        Case('Python edit, page verify: refuse the end', [SKILL_LOAD, edit('src/a.py'), page, STOP], 'block'),
        Case('page verify, unread lists: refuse the end', [PAGE_LOAD, page, lists, STOP], 'block'),
        Case('page verify, Read lists: allow the end', [PAGE_LOAD, page, lists, read_lists, STOP], None),
        Case(
            'verify with a long output, lists read, output unread: refuse the end',
            [SKILL_LOAD, verify, lists, long_output, cat_lists, STOP],
            'block',
        ),
        Case(
            'verify with a long output, lists and output read: allow the end',
            [SKILL_LOAD, verify, lists, long_output, cat_lists, read_output, STOP],
            None,
        ),
        Case(
            'verify with a short output, lists read: allow the end',
            [SKILL_LOAD, verify, lists, short_output, cat_lists, STOP],
            None,
        ),
        Case('edit outside the project: allow the end', [SKILL_LOAD, outside, STOP], None),
        Case('compaction after a skill load: name the skill', [SKILL_LOAD, compact], 'context'),
        Case('compaction with no skill: nothing', [compact], None),
    ]


def proseSuffixesEqual() -> bool:
    """Decide whether PROSE_TOOL_SUFFIXES of narrative_hooks.py has the suffixes that codeprose.py of lang/other reads.

    The list in narrative_hooks.py is a copy: narrative_hooks.py imports only the standard library.
    """
    sys.path[:0] = [str(HOOKS_DIR), str(OTHER_TOOLS_DIR), str(CORE_TOOLS_DIR)]
    hooks = importlib.import_module('narrative_hooks')
    codeprose = importlib.import_module('codeprose')
    return set(hooks.PROSE_TOOL_SUFFIXES) == set(codeprose.LANGUAGE_OF_SUFFIX)


def planModeCases() -> list[Case]:
    other_load = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'narrative-proposal'}})
    plan_edit = inPlanMode(Call('pre-tool', {'tool_name': 'Edit', 'tool_input': {'file_path': PLAN_PATH}}))
    slash_prompt = inPlanMode(Call('user-prompt', {'prompt': '/nar:proposal plan the change'}))
    clean_up_prompt = inPlanMode(CLEAN_UP_PROMPT)
    default_prompt = dataclasses.replace(PLAN_PROMPT, fields={**PLAN_PROMPT.fields, 'permission_mode': 'default'})
    default_write = dataclasses.replace(PLAN_WRITE, fields={**PLAN_WRITE.fields, 'permission_mode': 'default'})
    return [
        Case('plan mode, no skill loaded: note at a prompt', [PLAN_PROMPT], 'context-plan'),
        Case('plan mode after a load of nar:proposal: no note', [PROPOSAL_LOAD, PLAN_PROMPT], None),
        Case('default mode: no note at a prompt', [default_prompt], None),
        Case('plan mode, /nar:proposal prompt: no note', [slash_prompt], None),
        Case('plan mode, no load: refuse a Write', [PLAN_WRITE], 'deny'),
        Case('plan mode, no load: refuse an Edit', [plan_edit], 'deny'),
        Case('plan mode after a load of nar:proposal: allow a Write', [PROPOSAL_LOAD, PLAN_WRITE], None),
        Case('plan mode after a load of narrative-proposal: allow a Write', [other_load, PLAN_WRITE], None),
        Case(
            'plan mode after a load by a subagent: refuse a Write',
            [asAgent(PROPOSAL_LOAD, 'w1'), PLAN_WRITE],
            'deny',
        ),
        Case('plan mode, a Write of a subagent: allow', [asAgent(PLAN_WRITE, 'w1')], None),
        Case('default mode: allow a Write', [default_write], None),
        Case('plan mode, /nar:proposal prompt: allow a Write', [slash_prompt, PLAN_WRITE], None),
        Case('narrative repository, plan mode: note at a prompt', [PLAN_PROMPT], 'context-plan', in_narrative=True),
        Case('narrative repository, plan mode: refuse a Write', [PLAN_WRITE], 'deny', in_narrative=True),
        Case(
            'narrative repository, plan mode after a load: allow a Write',
            [PROPOSAL_LOAD, PLAN_WRITE],
            None,
            in_narrative=True,
        ),
        Case(
            'narrative repository, plan mode, /nar:proposal prompt: allow a Write',
            [slash_prompt, PLAN_WRITE],
            None,
            in_narrative=True,
        ),
        Case('NARRATIVE_HOOKS=off, plan mode: allow a Write', [PLAN_WRITE], None, hooks_off=True),
        Case('plan mode, clean up prompt: both notes', [SKILL_LOAD, clean_up_prompt], 'context-both'),
    ]


def optionCases() -> list[Case]:
    pipe = bash('python3 /x/narrative-tools/verify.py . | tail -5')
    by_hand = bash('ruff check src/')
    lead_loads = [CLEANUP_COMMAND, asAgent(LEAD_LOAD, 'lead'), asAgent(LEAD_LOAD, 'w1')]
    compact = Call('session-start', {'source': 'compact'})
    inline_body = bash('gh pr create --title t --body "text"')
    all_hooks_off = {'all_hooks': 'false'}
    return [
        Case('plan_proposal off: allow a Write', withOptions([PLAN_WRITE], plan_proposal='false'), None),
        Case('plan_proposal off: no note', withOptions([PLAN_PROMPT], plan_proposal='false'), None),
        Case('plan_proposal true: refuse a Write', withOptions([PLAN_WRITE], plan_proposal='true'), 'deny'),
        Case(
            'plan_proposal off and NARRATIVE_HOOKS=off: allow a Write',
            withOptions([PLAN_WRITE], plan_proposal='false'),
            None,
            hooks_off=True,
        ),
        Case('verify_output off: allow a pipe', withOptions([SKILL_LOAD, pipe], verify_output='false'), None),
        Case(
            'verify_output off: refuse a check by hand',
            withOptions([SKILL_LOAD, by_hand], verify_output='false'),
            'deny',
        ),
        Case(
            'checks_by_hand off: allow a check by hand',
            withOptions([SKILL_LOAD, by_hand], checks_by_hand='false'),
            None,
        ),
        Case('checks_by_hand off: refuse a pipe', withOptions([SKILL_LOAD, pipe], checks_by_hand='false'), 'deny'),
        Case('turn_end off: allow the end', withOptions([SKILL_LOAD, edit('src/a.py'), STOP], turn_end='false'), None),
        Case(
            'turn_end off at the first end, on at the second end: refuse the second end',
            [*withOptions([SKILL_LOAD, edit('src/a.py'), STOP], turn_end='false'), STOP],
            'block',
        ),
        Case(
            'cleanup off: no note at a clean up prompt',
            withOptions([SKILL_LOAD, CLEAN_UP_PROMPT], cleanup='false'),
            None,
        ),
        Case('cleanup off: allow a second lead', withOptions(lead_loads, cleanup='false'), None),
        Case('pr_body off: allow an inline --body', withOptions([PR_LOAD, inline_body], pr_body='false'), None),
        Case('compaction_reminder off: no note', withOptions([SKILL_LOAD, compact], compaction_reminder='false'), None),
        Case('all_hooks off: allow a Write in plan mode', withOptions([PLAN_WRITE], **all_hooks_off), None),
        Case(
            'all_hooks off at the skill load: the log stays empty, and a pipe is allowed after',
            [*withOptions([SKILL_LOAD], **all_hooks_off), pipe],
            None,
        ),
    ]


def pullRequestCases() -> list[Case]:
    """List the cases of `gh pr create` and `gh pr edit` after nar:pr is loaded."""
    body = '.narrative_cache/pr-body.md'
    create = bash(f'gh pr create --title "Fix the harvester" --body-file {body}')
    check = bash(f'python3 /x/narrative-tools/verify.py {body} --pr-body --no-fix')
    return [
        Case('nar:pr: refuse an inline --body', [PR_LOAD, bash('gh pr create --title t --body "text"')], 'deny'),
        Case('nar:pr: refuse an inline -b', [PR_LOAD, bash('cd mod && gh pr edit 12 -b text')], 'deny'),
        Case('nar:python: allow an inline --body', [SKILL_LOAD, bash('gh pr create --body "text"')], None),
        Case('nar:pr: refuse a body file with no verify run', [PR_LOAD, create], 'deny'),
        Case('nar:pr: edit, verify, create: allow', [PR_LOAD, edit(body), check, create], None),
        Case('nar:pr: verify, edit, create: refuse', [PR_LOAD, check, edit(body), create], 'deny'),
        Case(
            'nar:pr: verify of another page: refuse',
            [PR_LOAD, bash('python3 /x/narrative-tools/verify.py README.md'), create],
            'deny',
        ),
        Case(
            'nar:pr: cd, verify, create from the parent: allow',
            [
                PR_LOAD,
                bash('cd sub && python3 /x/narrative-tools/verify.py body.md --pr-body'),
                bash('gh pr create -F sub/body.md'),
            ],
            None,
        ),
        Case(
            'nar:pr: the body as a triage file: refuse',
            [
                PR_LOAD,
                bash('python3 /x/narrative-tools/verify.py README.md --triage body.md'),
                bash('gh pr create -F body.md'),
            ],
            'deny',
        ),
        Case(
            'nar:pr: the body with --help: refuse',
            [PR_LOAD, bash('python3 /x/narrative-tools/verify.py body.md --help'), bash('gh pr create -F body.md')],
            'deny',
        ),
        Case(
            'nar:pr: a .markdown body: allow',
            [
                PR_LOAD,
                bash('python3 /x/narrative-tools/verify.py body.markdown'),
                bash('gh pr create -F body.markdown'),
            ],
            None,
        ),
        Case('nar:pr: allow gh pr view', [PR_LOAD, bash('gh pr view 12 --json body')], None),
        Case('nar:pr: allow a title edit', [PR_LOAD, bash('gh pr edit 12 --title "Fix the harvester"')], None),
    ]


def checkPluginPaths() -> dict[str, bool]:
    """Start the hooks through a symlink in a plugin cache, and check which paths of `verify.py` count as a run."""
    if sys.platform == 'win32':
        # only an account with the symlink privilege can make a symlink
        return {}
    with tempfile.TemporaryDirectory() as temporary:
        versions = Path(temporary) / 'cache' / 'narrative' / 'nar'
        versions.mkdir(parents=True)
        linked_root = versions / '1a2b'
        linked_root.symlink_to(PLUGIN_ROOT)
        # the command after an edit, and the refusal of the command or of the end of the turn
        expected = {
            f'python3 "{linked_root}/verify.py" .': None,
            f'python3 "{linked_root}/verify.py" . | tail -5': 'deny',
            f'python3 "{PLUGIN_ROOT}/verify.py" .': None,
            'python3 ~/cache/narrative/nar/1a2b/verify.py .': None,
            f'python3 "{versions}/3c4d/verify.py" .': None,
            f'python3 "{versions}/verify.py" .': 'block',
            f'python3 "{temporary}/clone/verify.py" .': 'block',
        }
        checks: dict[str, bool] = {}
        for command, refusal in expected.items():
            project = Path(tempfile.mkdtemp(dir=temporary))
            calls = [SKILL_LOAD, edit(str(project / 'a.py')), bash(command), STOP]
            launcher_path = linked_root / 'hooks' / 'run.sh'
            data_dir = str(project / 'data')
            outcomes = [outcomeOf(callHook(call, project, data_dir, launcher_path, home=temporary)) for call in calls]
            first_refusal = next((outcome for outcome in outcomes if outcome is not None), None)
            checks[f'symlinked plugin, {command}'] = first_refusal == refusal
        return checks


def checkSnapshots() -> dict[str, bool]:
    """Run the snapshot of the hooks in a git repository with an uncommitted PR, clean up the PR, and measure the
    cleanup with wording.py, then run the cases without a snapshot.

    Returns:
        Each check, and whether the check passed.
    """
    sys.path[:0] = [str(OTHER_TOOLS_DIR), str(CORE_TOOLS_DIR)]
    wording = importlib.import_module('wording')
    codeprose = importlib.import_module('codeprose')
    codeshape = importlib.import_module('codeshape')
    measure = (codeprose.measureSource, codeshape.computeCodeShape, *codeprose.GIT_PATTERNS)
    cleanup = bash('python3 /x/narrative-tools/verify.py src --cleanup --since HEAD')
    checks: dict[str, bool] = {}
    with tempfile.TemporaryDirectory() as data_dir, tempfile.TemporaryDirectory() as project_dir:
        project = Path(project_dir)
        source_path = project / 'src' / 'cart.js'
        source_path.parent.mkdir()
        source_path.write_text(CART_BASE, encoding='utf-8')
        runGit(project, 'init', '-q')
        runGit(project, 'add', '-A')
        runGit(project, '-c', 'user.name=test', '-c', 'user.email=test@example.invalid', 'commit', '-q', '-m', 'base')
        source_path.write_text(CART_BASE + CART_FEATURE, encoding='utf-8')
        callHook(SKILL_LOAD, project, data_dir)
        source_path.write_text(CART_BASE + CART_FEATURE.replace(CART_FEATURE_COMMENT, ''), encoding='utf-8')
        callHook(SKILL_LOAD, project, data_dir)
        callHook(cleanup, project, data_dir)
        cache_dir = project / '.narrative_cache'
        record = json.loads((cache_dir / 'snapshot.json').read_text(encoding='utf-8'))
        in_snapshot = runGit(project, 'show', f'{record.get("tree")}:src/cart.js')
        checks['snapshot: the PR without the cleanup'] = in_snapshot == CART_BASE + CART_FEATURE
        log = (Path(data_dir) / 'sessions' / 'test-session.jsonl').read_text(encoding='utf-8')
        checks['snapshot: one snapshot for two skill loads'] = log.count('"snapshot-started"') == 1
        base = wording.readCleanupBase(cache_dir, None)
        comparison = wording.compareProse([source_path], [project / 'src'], base, *measure)
        whole = wording.compareProse([source_path], [project / 'src'], wording.sinceBase('HEAD', source_path), *measure)
        checks['snapshot: the cleanup of a PR with a feature has no growth'] = (
            comparison.missing is None and not comparison.grew() and comparison.base_name == 'the snapshot'
        )
        checks['snapshot: the change since --since has the code of the feature'] = whole.grew() == ['code lines']

        source_path.write_text(CART_BASE, encoding='utf-8')
        callHook(STOP, project, data_dir)
        callHook(inTurn(Call('user-prompt', {'prompt': 'clean up the cart'}), 'p2'), project, data_dir)
        callHook(inTurn(cleanup, 'p2'), project, data_dir)
        record = json.loads((cache_dir / 'snapshot.json').read_text(encoding='utf-8'))
        at_prompt = runGit(project, 'show', f'{record.get("tree")}:src/cart.js')
        checks['the end of a turn: the next cleanup has the snapshot of the next prompt'] = at_prompt == CART_BASE
        log = (Path(data_dir) / 'sessions' / 'test-session.jsonl').read_text(encoding='utf-8')
        checks['the end of a turn: a second snapshot'] = log.count('"snapshot-started"') == 2
    checks.update(checkCleanupStarts(wording, measure, cleanup))
    checks['no snapshot: a project without git names git'] = 'git failed' in str(missingCause([SKILL_LOAD, cleanup]))
    checks['no snapshot: a start without a result names the timeout'] = 'time limit' in str(
        missingCause([cleanup], started=True),
    )
    with tempfile.TemporaryDirectory() as empty_dir:
        no_hooks = wording.readCleanupBase(Path(empty_dir), None)
    checks['no snapshot: a run by hand names the hooks'] = "didn't run" in str(no_hooks.missing)
    return checks


def checkCleanupStarts(wording: ModuleType, measure: tuple[object, ...], cleanup: Call) -> dict[str, bool]:
    """Run a feature in turn 1 and a cleanup in turn 2, then a commit and a cleanup in turn 3, in a git repository.

    Returns:
        Each check, and whether the check passed.
    """
    checks: dict[str, bool] = {}
    with tempfile.TemporaryDirectory() as data_dir, tempfile.TemporaryDirectory() as project_dir:
        project = Path(project_dir)
        source_path = project / 'src' / 'cart.js'
        source_path.parent.mkdir()
        source_path.write_text(CART_BASE, encoding='utf-8')
        runGit(project, 'init', '-q')
        runGit(project, 'add', '-A')
        commitAll(project, 'base')
        cache_dir = project / '.narrative_cache'
        log_path = Path(data_dir) / 'sessions' / 'test-session.jsonl'

        callHook(SKILL_LOAD, project, data_dir)
        source_path.write_text(CART_BASE + CART_FEATURE, encoding='utf-8')
        callHook(inTurn(Call('user-prompt', {'prompt': 'tidy the comments of the cart'}), 'p2'), project, data_dir)
        source_path.write_text(CART_BASE + CART_FEATURE.replace(CART_FEATURE_COMMENT, ''), encoding='utf-8')
        callHook(inTurn(cleanup, 'p2'), project, data_dir)
        record = json.loads((cache_dir / 'snapshot.json').read_text(encoding='utf-8'))
        in_base = runGit(project, 'show', f'{record.get("tree")}:src/cart.js')
        checks['cleanup start: the base is the start of the turn of the first --cleanup run'] = (
            in_base == CART_BASE + CART_FEATURE
        )
        base = wording.readCleanupBase(cache_dir, None)
        comparison = wording.compareProse([source_path], [project / 'src'], base, *measure)
        wording.writeComparison(comparison, cache_dir / 'cleanup.json')
        (cache_dir / 'review-lists.txt').write_text('--- every sentence ---\n', encoding='utf-8')
        callHook(inTurn(bash('cat .narrative_cache/review-lists.txt'), 'p2'), project, data_dir)
        reply = callHook(inTurn(STOP, 'p2'), project, data_dir)
        checks['cleanup start: a comment-only cleanup after a feature: refuse for the code'] = (
            outcomeOf(reply) == 'block-unchanged'
        )

        commitAll(project, 'cleanup')
        callHook(inTurn(Call('user-prompt', {'prompt': 'now the comments of the checkout'}), 'p3'), project, data_dir)
        source_path.write_text(CART_BASE.replace('item.cents', 'item.priceCents'), encoding='utf-8')
        callHook(inTurn(cleanup, 'p3'), project, data_dir)
        record = json.loads((cache_dir / 'snapshot.json').read_text(encoding='utf-8'))
        in_base = runGit(project, 'show', f'{record.get("tree")}:src/cart.js')
        log = log_path.read_text(encoding='utf-8')
        starts = log.count('"cleanup-start"')
        committed = CART_BASE + CART_FEATURE.replace(CART_FEATURE_COMMENT, '')
        checks['cleanup start: a commit starts a new cleanup at the next --cleanup run'] = (
            starts == 2 and in_base == committed
        )
        checks['cleanup start: a snapshot at each prompt'] = log.count('"snapshot-started"') == 3
    return checks


def commitAll(project: Path, message: str) -> None:
    runGit(project, 'add', '-A')
    runGit(project, '-c', 'user.name=test', '-c', 'user.email=test@example.invalid', 'commit', '-q', '-m', message)


def missingCause(calls: list[Call], *, started: bool = False) -> str | None:
    """Run the calls in a project without git, and return the cause of the missing snapshot that verify.py reads.

    When `started` is True, the log of the session has the start of a snapshot without a result, as after a hook that
    Claude Code stopped.
    """
    wording = importlib.import_module('wording')
    with tempfile.TemporaryDirectory() as data_dir, tempfile.TemporaryDirectory() as project_dir:
        if started:
            log_path = Path(data_dir) / 'sessions' / 'test-session.jsonl'
            log_path.parent.mkdir(parents=True)
            skill_event = json.dumps({'event': 'skill', 'name': 'nar:python', 'turn': 'p1', 'agent': None})
            start_event = json.dumps({'event': 'snapshot-started', 'turn': 'p1', 'agent': None})
            log_path.write_text(f'{skill_event}\n{start_event}\n', encoding='utf-8')
        for call in calls:
            callHook(call, Path(project_dir), data_dir)
        missing = wording.readCleanupBase(Path(project_dir) / '.narrative_cache', None).missing
    return missing if isinstance(missing, str) else None


def callHook(
    call: Call,
    project: Path,
    data_dir: str,
    launcher_path: Path = LAUNCHER_PATH,
    *,
    home: str | None = None,
) -> dict[str, object]:
    """Run one hook call in a project, and return the reply of the hook."""
    environment = {**os.environ, 'CLAUDE_PLUGIN_DATA': data_dir, 'CLAUDE_PROJECT_DIR': str(project)}
    if home is not None:
        environment['HOME'] = home
    hook_input = {'session_id': 'test-session', 'prompt_id': call.turn, 'cwd': str(project), **call.fields}
    result = subprocess.run(
        [SHELL_PATH, str(launcher_path), call.event],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True,
        env=environment,
        check=True,
    )
    return json.loads(result.stdout) if result.stdout.strip() else {}


def runGit(project: Path, *arguments: str) -> str:
    return subprocess.run(['git', '-C', str(project), *arguments], capture_output=True, text=True, check=True).stdout


def passes(case: Case) -> bool:
    """Run the calls of a case in a new project and data directory, and compare the last reply with the expected one.

    A `write-lists` call is no hook call: the test writes a review-lists.txt below the project, as a `verify.py` run
    does when the run ends.

    Raises:
        subprocess.CalledProcessError: run.sh exits nonzero. The launcher and narrative_hooks.py exit 0 on every input.
    """
    with tempfile.TemporaryDirectory() as data_dir, tempfile.TemporaryDirectory() as project_dir:
        project = Path(project_dir)
        if case.in_narrative:
            for name in ('skills.toml', 'assemble.py', 'build_skills.py'):
                (project / name).write_text('', encoding='utf-8')
        environment = {**os.environ, 'CLAUDE_PLUGIN_DATA': data_dir, 'CLAUDE_PROJECT_DIR': project_dir}
        if case.hooks_off:
            environment['NARRATIVE_HOOKS'] = 'off'
        if case.path is not None:
            environment['PATH'] = interpreterPath(case.path, project)
        reply: dict[str, object] = {}
        for call in case.calls:
            if call.event == 'write-cleanup':
                comparison_path = project / '.narrative_cache' / 'cleanup.json'
                writeResult(comparison_path, json.dumps({'base_name': 'HEAD', **call.fields}))
                continue
            if call.event == 'write-output':
                output_path = project / str(call.fields['directory']) / 'verify-output.txt'
                writeResult(output_path, 'x' * int(str(call.fields['size'])))
                continue
            if call.event == 'write-lists':
                lists_path = project / str(call.fields['directory']) / 'review-lists.txt'
                writeResult(lists_path, '--- every sentence ---\n')
                continue
            hook_input = {
                'session_id': 'test-session',
                'prompt_id': call.turn,
                'cwd': project_dir,
                **resolved(call.fields, project),
            }
            options = {f'CLAUDE_PLUGIN_OPTION_{key.upper()}': value for key, value in call.options.items()}
            result = subprocess.run(
                [SHELL_PATH, str(LAUNCHER_PATH), call.event],
                input=json.dumps(hook_input),
                capture_output=True,
                text=True,
                env={**environment, **options},
                check=True,
            )
            reply = json.loads(result.stdout) if result.stdout.strip() else {}
    return outcomeOf(reply) == case.expected


def writeResult(result_path: Path, text: str) -> None:
    """Write a file of a `verify.py` run. The time that Linux gives a file can be some milliseconds before time.time(),
    so the hooks could read a file right after the start of the run as a file of an earlier run.
    """
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(text, encoding='utf-8')
    now = time.time()
    os.utime(result_path, (now, now))


def resolved(fields: dict[str, object], project: Path) -> dict[str, object]:
    """Put a relative edited path inside the project. Claude Code passes an absolute path."""
    tool_input = fields.get('tool_input')
    if isinstance(tool_input, dict) and isinstance(tool_input.get('file_path'), str):
        path = Path(str(tool_input['file_path']))
        if not path.is_absolute():
            return {**fields, 'tool_input': {**tool_input, 'file_path': str(project / path)}}
    return fields


def outcomeOf(reply: dict[str, object]) -> str | None:
    specific = reply.get('hookSpecificOutput')
    if isinstance(specific, dict) and specific.get('permissionDecision') == 'deny':
        return 'deny'
    if isinstance(specific, dict) and specific.get('additionalContext'):
        notes = str(specific['additionalContext']).split('\n\n')
        if PLAN_MODE_NOTE_START not in notes[-1]:
            return 'context'
        return 'context-both' if len(notes) > 1 else 'context-plan'
    if reply.get('decision') == 'block':
        reason = str(reply.get('reason'))
        if 'the code is the same as' in reason:
            return 'block-unchanged'
        if "didn't write cleanup.json" in reason:
            return 'block-unmeasured'
        if 'verify.py --cleanup run' in reason:
            return 'block-cleanup'
        return 'block-prose-only' if '--prose-only' in reason else 'block'
    return None


def bash(command: str) -> Call:
    return Call('pre-tool', {'tool_name': 'Bash', 'tool_input': {'command': command}})


def edit(path: str) -> Call:
    return Call('post-tool', {'tool_name': 'Edit', 'tool_input': {'file_path': path}})


def interpreterPath(kind: str, project: Path) -> str:
    """Make a PATH with no working python3: `alias` has a failing python3 and a working python, `empty` has neither."""
    bin_dir = project / '.test-bin'
    bin_dir.mkdir()
    if kind == 'alias':
        alias = bin_dir / 'python3'
        alias.write_text('#!/bin/sh\necho Python was not found >&2\nexit 1\n', encoding='utf-8')
        alias.chmod(0o755)
        # a script, not a symlink: on Windows, only an account with the symlink privilege can make a symlink
        working = bin_dir / 'python'
        interpreter = Path(sys.executable).as_posix()
        working.write_text(f'#!/bin/sh\nexec "{interpreter}" "$@"\n', encoding='utf-8')
        working.chmod(0o755)
    return str(bin_dir)


def writeLists(directory: str) -> Call:
    return Call('write-lists', {'directory': directory})


def writeOutput(directory: str, size: int) -> Call:
    return Call('write-output', {'directory': directory, 'size': size})


def writeCleanup(
    grew: list[str],
    code_changed: list[str] | None = None,
    *,
    changed: tuple[str, ...] = ('src/a.py',),
    base: str | None = None,
    now: dict[str, int] | None = None,
) -> Call:
    """Write a cleanup.json. A record without `code_changed`, as an older verify.py wrote, has `code_changed` None.
    `changed` has the files that differ from the base, by default one file. `base` is the tree id of the base, and `now`
    has the measures of the run.
    """
    fields: dict[str, object] = {'grew': grew, 'changed': list(changed)}
    if code_changed is not None:
        fields['code_changed'] = code_changed
    if base is not None:
        fields['base'] = base
    if now is not None:
        fields['now'] = now
    return Call('write-cleanup', fields)


def subagentStop(agent_id: str) -> Call:
    return Call('subagent-stop', {'stop_hook_active': False, 'agent_id': agent_id})


def inPlanMode(call: Call) -> Call:
    return dataclasses.replace(call, fields={**call.fields, 'permission_mode': 'plan'})


def withOptions(calls: list[Call], **options: str) -> list[Call]:
    return [dataclasses.replace(call, options={**call.options, **options}) for call in calls]


def asAgent(call: Call, agent_id: str) -> Call:
    return dataclasses.replace(call, fields={**call.fields, 'agent_id': agent_id})


def inTurn(call: Call, turn: str) -> Call:
    return dataclasses.replace(call, turn=turn)


def inTurns(calls: list[Call], turn: str) -> list[Call]:
    return [inTurn(call, turn) for call in calls]


### vocabulary


@dataclass(frozen=True)
class Call:
    """One hook call: the event argument of narrative_hooks.py, the fields of the hook input, and the turn."""

    event: str
    fields: dict[str, object]
    # the `prompt_id` of the hook input
    turn: str = 'p1'
    # plugin options of the hook run, such as `{'turn_end': 'false'}`
    options: dict[str, str] = dataclasses.field(default_factory=dict)


@dataclass(frozen=True)
class Case:
    name: str
    calls: list[Call]
    # `deny`, `block`, `block-prose-only` for a refusal that names --prose-only, `block-cleanup` for a refusal with a
    # request for a run with --cleanup, `block-unchanged` for a refusal of a cleanup without a code change,
    # `block-unmeasured` for a refusal of a cleanup run without cleanup.json, `context` for a note without the plan-mode
    # note, `context-plan` for the plan-mode note alone, `context-both` for the plan-mode note after another note, or
    # None for a reply with no refusal and no added context
    expected: str | None
    in_narrative: bool = False
    # with NARRATIVE_HOOKS=off in the environment of the hooks
    hooks_off: bool = False
    # `alias` or `empty`: the PATH of interpreterPath(), or None for the PATH of the test
    path: str | None = None


SKILL_LOAD = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'nar:python'}})
PR_LOAD = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'nar:pr'}})
# the file of the snapshot checks at the base commit, the feature of the PR, and the comment that the cleanup cuts
CART_BASE = 'export function total(items) {\n  return items.reduce((sum, item) => sum + item.cents, 0);\n}\n'
CART_FEATURE_COMMENT = '// the discount applies to the total of the cart, after the sum of the items\n'
CART_FEATURE = (
    f'\n{CART_FEATURE_COMMENT}export function discounted(items, percent) {{\n'
    '  const cents = total(items);\n'
    '  return cents - Math.round((cents * percent) / 100);\n'
    '}\n'
)
PAGE_LOAD = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'nar:page'}})
CLEANUP_COMMAND = Call('user-prompt', {'prompt': '/nar:cleanup src/billing'})
CLEAN_UP_PROMPT = Call('user-prompt', {'prompt': 'clean up the comments of src/billing'})
LEAD_LOAD = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'nar:cleanup-lead'}})
LEAD_START = Call(
    'pre-tool',
    {'tool_name': 'Agent', 'tool_input': {'prompt': 'Load nar:cleanup-lead with the Skill tool'}},
)
STEP_START = Call('pre-tool', {'tool_name': 'Agent', 'tool_input': {'prompt': 'You are the judge of the words'}})
STOP = Call('stop', {'stop_hook_active': False})
PROPOSAL_LOAD = Call('pre-tool', {'tool_name': 'Skill', 'tool_input': {'skill': 'nar:proposal'}})
PLAN_PATH = '/home/user/.claude/plans/plan.md'
PLAN_PROMPT = Call('user-prompt', {'prompt': 'plan the change', 'permission_mode': 'plan'})
PLAN_WRITE = Call('pre-tool', {'tool_name': 'Write', 'tool_input': {'file_path': PLAN_PATH}, 'permission_mode': 'plan'})
# the start of PLAN_MODE_NOTE of narrative_hooks.py
PLAN_MODE_NOTE_START = 'Plan mode is on.'
STOP_AGAIN = Call('stop', {'stop_hook_active': True})


if __name__ == '__main__':
    sys.exit(main())
