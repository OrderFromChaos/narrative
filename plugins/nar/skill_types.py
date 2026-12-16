"""Skill definitions from skills.toml."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModularSkill:
    """A table of skills.toml with modules: rules, and the tools beside the rules."""

    name: str
    description: str
    modules: tuple[str, ...]
    files: tuple[str, ...]
    suffixes: tuple[str, ...]
    requires: tuple[str, ...]
    marker: BuildMarker | None
    cut: str | None
    user_invocable: bool


@dataclass(frozen=True)
class BuildMarker:
    """Build files at the root of a repository, one of which must contain a text."""

    files: tuple[str, ...]
    contains: str


@dataclass(frozen=True)
class CombinedSkill:
    """A table of skills.toml with `combines`: the skills to load for each combined language of the repository."""

    name: str
    description: str
    combines: tuple[str, ...]


@dataclass(frozen=True)
class CopiedSkill:
    """A table of skills.toml with `source`: a whole SKILL.md, relative to the repository root."""

    name: str
    source: str


@dataclass(frozen=True)
class Manifest:
    modular: dict[str, ModularSkill]
    combined: dict[str, CombinedSkill]
    copied: dict[str, CopiedSkill]


class ManifestError(ValueError):
    pass
