"""Read the skill definitions from skills.toml."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from skill_types import BuildMarker, CombinedSkill, CopiedSkill, Manifest, ManifestError, ModularSkill


def readManifest(manifest_path: Path) -> Manifest:
    """Read skills.toml: a table with `modules` has rules, a table with `combines` names other skills, and a table with
    `source` names a whole SKILL.md.

    Raises:
        ManifestError: a table doesn't have `modules`, `combines` or `source`, or doesn't have a description, or has the
            name of a skill without a table.
    """
    with manifest_path.open('rb') as manifest:
        tables = tomllib.load(manifest)
    modular: dict[str, ModularSkill] = {}
    combined: dict[str, CombinedSkill] = {}
    copied: dict[str, CopiedSkill] = {}
    try:
        for name, table in tables.items():
            if 'extends' in table:
                continue
            if 'modules' in table:
                marker = table.get('marker')
                modular[name] = ModularSkill(
                    name,
                    table['description'],
                    tuple(table['modules']),
                    tuple(table.get('files', ())),
                    tuple(table.get('suffixes', ())),
                    tuple(table.get('requires', ())),
                    BuildMarker(tuple(marker['files']), marker['contains']) if marker else None,
                    table.get('cut'),
                    table.get('user-invocable', True),
                )
            elif 'combines' in table:
                combined[name] = CombinedSkill(name, table['description'], tuple(table['combines']))
            elif 'source' in table:
                copied[name] = CopiedSkill(name, table['source'])
            else:
                raise ManifestError(f"[{name}] in skills.toml doesn't have modules, combines or source")
        for name, table in tables.items():
            if 'extends' in table:
                modular[name] = extendedSkill(name, table, modular)
    except KeyError as exc:
        raise ManifestError(f'a table in skills.toml has no {exc.args[0]}') from exc
    named = [(skill.name, skill.combines) for skill in combined.values()]
    named += [(skill.name, skill.requires) for skill in modular.values()]
    for name, others in named:
        unknown = [other for other in others if other not in modular]
        if unknown:
            raise ManifestError(f'[{name}] names {", ".join(unknown)}, which skills.toml has no table for')
    return Manifest(modular, combined, copied)


def extendedSkill(name: str, table: dict[str, Any], modular: dict[str, ModularSkill]) -> ModularSkill:
    """Read a table with `extends`: the modules of the table, then the modules of the extended skill that aren't on the
    `drop` list.

    The skill has the files of the extended skill, and doesn't require a skill.

    Raises:
        ManifestError: the extended skill doesn't have a table with modules, or `drop` names a module that the extended
            skill doesn't have.
    """
    base = modular.get(str(table['extends']))
    if base is None:
        raise ManifestError(f'[{name}] extends {table["extends"]}, which skills.toml has no table with modules for')
    dropped = [str(module) for module in table.get('drop', [])]
    if unknown := [module for module in dropped if module not in base.modules]:
        raise ManifestError(f"[{name}] drops {', '.join(unknown)}, which [{base.name}] doesn't have")
    own = tuple(str(module) for module in table.get('modules', []))
    cut = table.get('cut')
    return ModularSkill(
        name,
        str(table['description']),
        own + tuple(module for module in base.modules if module not in dropped),
        base.files,
        (),
        (),
        None,
        str(cut) if cut is not None else None,
        bool(table.get('user-invocable', True)),
    )
