"""Exercise the generated Codex hooks from a consumer checkout.

Set NARRATIVE_TEST_PLUGIN to test an installed package.

Usage:
    $ python3 hooks/tests/test_codex.py
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any


PLUGIN = Path(os.environ.get('NARRATIVE_TEST_PLUGIN', Path(__file__).resolve().parents[2] / 'plugins/nar'))
HOOKS = json.loads((PLUGIN / 'hooks/hooks.json').read_text())['hooks']


class CodexHooks(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cwd = self.root / 'consumer'
        self.cwd.mkdir()
        subprocess.run(['git', 'init', '-q'], cwd=self.cwd, check=True)
        self.turn = 'first'

    def runHook(self, name: str, fields: dict[str, object] | None = None) -> dict[str, Any]:
        payload: dict[str, object] = {
            'cwd': str(self.cwd),
            'session_id': 'session',
            'turn_id': self.turn,
            'hook_event_name': name,
        }
        if fields:
            payload.update(fields)
        command = HOOKS[name][0]['hooks'][0]['command']
        env = {
            **os.environ,
            'PLUGIN_ROOT': str(PLUGIN),
            'PLUGIN_DATA': str(self.root / 'data'),
            'NARRATIVE_HOOKS': 'on',
        }
        result = subprocess.run(
            ['sh', '-c', command],
            input=json.dumps(payload),
            cwd=self.cwd,
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        self.assertEqual(result.stderr, '')
        reply = json.loads(result.stdout or '{}')
        if not isinstance(reply, dict):
            self.fail('Expected a JSON object from the hook.')
        return reply

    def runCommandHook(self, command: str, agent_id: str = '') -> dict[str, Any]:
        fields: dict[str, object] = {'tool_name': 'Bash', 'tool_input': {'command': command}}
        if agent_id:
            fields['agent_id'] = agent_id
        return self.runHook('PreToolUse', fields)

    def finishCommand(self, command: str, exit_code: int) -> dict[str, Any]:
        return self.runHook(
            'PostToolUse',
            {
                'tool_name': 'Bash',
                'tool_input': {'command': command},
                'tool_response': {'metadata': {'exit_code': exit_code}},
            },
        )

    def activateSkill(self, skill: str, agent_id: str = '') -> dict[str, Any]:
        return self.runCommandHook(f'python3 "{PLUGIN}/skills/{skill}/../../assemble.py" {skill} --codex', agent_id)

    def applyPatch(self, patch: str, exit_code: int = 0) -> dict[str, Any]:
        return self.runHook(
            'PostToolUse',
            {
                'tool_name': 'apply_patch',
                'tool_input': {'command': patch},
                'tool_response': {'metadata': {'exit_code': exit_code}},
            },
        )

    def runVerifierHook(self, skill: str) -> dict[str, Any]:
        return self.runCommandHook(f'python3 "{PLUGIN}/skills/{skill}/verify.py" .')

    def testInstalledSkillInstructions(self) -> None:
        python = (PLUGIN / 'skills/python/SKILL.md').read_text()
        self.assertNotRegex(python, r'\bSkill\s+tool\b')
        self.assertIn('`$nar:core` and `$nar:repo`', python)
        lead = (PLUGIN / 'skills/cleanup-lead/SKILL.md').read_text()
        self.assertNotIn('CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH', lead)
        self.assertIn('report that limitation to the parent', lead)
        (self.cwd / 'example.py').touch()
        result = subprocess.run(
            ['python3', str(PLUGIN / 'assemble.py'), 'code', '--codex'],
            cwd=self.cwd,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn('`$nar:core`, `$nar:repo`, `$nar:python`', result.stdout)

    def testMixedPatchAndTurnBoundary(self) -> None:
        self.activateSkill('code')
        patch = '*** Begin Patch\n*** Update File: src/a.py\n@@\n-x\n+y\n*** Add File: old.java\n+x\n*** End Patch'
        self.applyPatch(patch)
        self.runVerifierHook('python')
        self.assertIn('old.java', self.runHook('Stop')['reason'])
        self.runVerifierHook('gtnh')
        self.assertEqual(self.runHook('Stop'), {})
        self.turn = 'second'
        self.applyPatch('*** Update File: old.java\n*** Move to: new.py')
        self.runVerifierHook('gtnh')
        self.assertIn('new.py', self.runHook('Stop')['reason'])
        self.turn = 'third'
        self.assertEqual(self.runHook('Stop'), {})
        self.applyPatch('*** Add File: failed.py', exit_code=1)
        self.assertEqual(self.runHook('Stop'), {})

    def testReviewListsFollowTheLatestRun(self) -> None:
        self.activateSkill('python')
        lists = self.cwd / '.narrative_cache/review-lists.txt'
        lists.parent.mkdir()
        command = 'cat ' + shlex.quote(str(lists))
        self.runVerifierHook('python')
        lists.write_text('one entry')
        self.finishCommand(command, 1)
        self.assertIn('review lists', self.runHook('Stop')['reason'])
        self.turn = 'second'
        self.runVerifierHook('python')
        lists.write_text('two entries')
        self.finishCommand(command, 0)
        self.assertEqual(self.runHook('Stop'), {})

    def testInactiveSessionAndCompaction(self) -> None:
        self.applyPatch('*** Add File: a.py')
        self.assertEqual(self.runCommandHook('ruff check .'), {})
        self.assertEqual(self.runHook('Stop'), {})
        self.activateSkill('page')
        self.assertIn(
            'nar:page',
            self.runHook('SessionStart', {'source': 'compact'})['hookSpecificOutput']['additionalContext'],
        )
        self.assertIn('deny', str(self.runCommandHook('ruff check .')))

    def testExplicitCleanupAndRoles(self) -> None:
        spawn: dict[str, object] = {
            'tool_name': 'spawn_agent',
            'tool_input': {'message': 'Load $nar:cleanup-lead and clean up src.'},
        }
        note = self.runHook('UserPromptSubmit', {'prompt': 'clean up this package'})
        self.assertIn('$nar:cleanup', note['hookSpecificOutput']['additionalContext'])
        self.assertIn('deny', str(self.runHook('PreToolUse', spawn)))
        self.assertIn('deny', str(self.activateSkill('cleanup')))
        self.assertEqual(self.runHook('UserPromptSubmit', {'prompt': '$nar:cleanup src'}), {})
        self.assertEqual(self.activateSkill('cleanup'), {})
        self.assertEqual(self.runHook('PreToolUse', spawn), {})
        self.assertIn('deny', str(self.runHook('PreToolUse', spawn)))
        self.assertEqual(self.activateSkill('cleanup-lead', agent_id='lead'), {})
        for role in ('words', 'hunt-gtnh'):
            self.assertEqual(self.activateSkill(role, agent_id=role), {})
        self.assertEqual(self.runHook('SubagentStop', {'agent_id': 'lead'}), {})

    def testScopeFollowupAndFailedSpawnRetry(self) -> None:
        self.runHook('UserPromptSubmit', {'prompt': '$nar:cleanup'})
        self.turn = 'scope'
        self.runHook('UserPromptSubmit', {'prompt': 'src/inventory.py'})
        spawn: dict[str, object] = {'tool_name': 'spawn_agent', 'tool_input': {'message': 'Load $nar:cleanup-lead.'}}
        self.assertEqual(self.runHook('PreToolUse', spawn | {'tool_use_id': 'first'}), {})
        self.runHook('PostToolUse', spawn | {'tool_use_id': 'first', 'tool_response': {'error': 'agent limit'}})
        self.assertEqual(self.runHook('PreToolUse', spawn | {'tool_use_id': 'retry'}), {})
        self.assertIn('deny', str(self.runHook('PreToolUse', spawn | {'tool_use_id': 'duplicate'})))
        self.turn = 'unrelated'
        self.runHook('UserPromptSubmit', {'prompt': 'Summarize the package'})
        self.assertIn('deny', str(self.runHook('PreToolUse', spawn)))

    def testDetectorUsesConsumerCheckout(self) -> None:
        (self.cwd / 'script.py').touch()
        (self.cwd / 'Mod.java').touch()
        args = ['python3', str(PLUGIN / 'assemble.py'), 'code', '--codex']

        def detectSkills() -> str:
            return subprocess.check_output(args, cwd=self.cwd, text=True)

        self.assertIn('Do not load `$nar:gtnh`', detectSkills())
        (self.cwd / 'settings.gradle').write_text('com.gtnewhorizons.gtnhsettingsconvention')
        self.assertIn('`$nar:gtnh`', detectSkills().split('in this order:')[1])
        self.assertIn('`$nar:python`', detectSkills().split('in this order:')[1])


if __name__ == '__main__':
    unittest.main()
