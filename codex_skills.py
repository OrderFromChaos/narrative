"""Render the installable Codex plugin from the shared Narrative rules."""

from __future__ import annotations

import json
import re
from pathlib import Path


def codexPackageFiles(root: Path) -> dict[Path, bytes]:
    package = root / 'plugins/nar'
    built = {}
    for name in (
        'assemble.py',
        'skill_manifest.py',
        'skill_types.py',
        'skills.toml',
        'LICENSE',
        'hooks/narrative_hooks.py',
        'hooks/run.sh',
        'hooks/codex_hooks.py',
    ):
        built[package / name] = (root / name).read_bytes()
    built[package / '.codex-plugin/plugin.json'] = (root / 'codex/plugin.json').read_bytes()
    built[package / 'hooks/hooks.json'] = (root / 'codex/hooks/hooks.json').read_bytes()
    return built


def renderCodexSkill(name: str, description: str, body: str) -> str:
    instructions = (
        'Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. '
        'First run the following command in the consumer repository, substituting that directory. '
        'It activates verification hooks when trusted and lists the skills this task requires. '
        'Read each required sibling SKILL.md and follow its instructions.\n\n'
        f'```sh\npython3 "<skill-dir>/../../assemble.py" {name} --codex\n```\n\n'
    )
    return (
        f'---\nname: {name}\ndescription: {json.dumps(renderCodexText(description), ensure_ascii=False)}\n---\n\n'
        + instructions
        + renderCodexText(body.lstrip())
    )


def renderCodexText(value: str) -> str:
    value = re.sub(r'/?\bnar:', '$nar:', value)
    value = re.sub(
        r'python3 <skill-dir>/\.\./([\w-]+)/verify\.py',
        r'python3 "<skill-dir>/../\1/verify.py"',
        value.replace('${CLAUDE_SKILL_DIR}', '<skill-dir>'),
    )
    return re.sub(r' with the Skill\s+tool\b', ' by reading the installed skill instructions', value)
