"""Print the SKILL.md of an entry skill of Narrative, or the skills to load for a repository.

For a skill with `modules` in skills.toml, the output is a whole SKILL.md: the frontmatter, then each module in the
order of skills.toml. build_skills.py writes that output to skills/<name>/. A skill with `extends` has the modules of
the table, then each module of the extended skill that isn't on the `drop` list of the table. A cut span of a module
starts with `<!-- cut: TAG... -->` and ends with `<!-- end cut -->`. The SKILL.md of a skill whose `cut` is one of the
tags doesn't have the span, and the SKILL.md of every other skill has the text of the span without the marks.

For a skill with `combines`, such as `code`, the output is one short paragraph: the languages of the current directory,
with the most files first, and the skills to load with the Skill tool. The SKILL.md of `code` runs this script when the
skill loads. Claude Code shows an agent at most 2 KB of such output, and saves longer output to a file, so the paragraph
names skills and has no rules.

The modules have the id of a decision after each rule. A whole SKILL.md has only the ids that usedIds() returns.

With --requires, the output is the skills that a skill requires, one per line, for install.sh.

Usage:
    $ python3 assemble.py python
    $ python3 assemble.py code
    $ python3 assemble.py python --requires

Exit codes:
    0  the text was printed
    2  the skill name is not in skills.toml, or skills.toml names a file that is missing
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / 'skills.toml'
# the plugin's name, before the colon of a skill command such as /nar:python
PLUGIN_NAME = 'nar'
# the languages of the `suffixes` of core. Narrative doesn't have a skill for these languages. For their files,
# loadList() adds repo to the skills to load, and verify.py checks the comments
CORE_LANGUAGES = 'C, C++, JavaScript, TypeScript, Verilog, or CSS'
# the directories left out of a walk of a directory with no git repository
SKIPPED_DIRECTORIES = frozenset({'.git', '.gradle', 'build', 'node_modules', '.venv', '__pycache__'})
# the largest number of files in a walk, so the load time of a skill on a large directory with no git repository has a
# bound
MAX_WALKED_FILES = 200_000
# matches a span that a skill with a cut tag leaves out:
# `<!-- cut: hunt words -->**Comments are not thinking traces.** ...<!-- end cut -->`
CUT_SPAN = re.compile(r'<!-- cut: (?P<tags>[\w -]+?) -->(?P<body>.*?)<!-- end cut -->', re.DOTALL)
CUT_MARK = re.compile(r'<!-- (?:cut: [\w -]+?|end cut) -->')
# matches a decision id:
# `R15-one-word`  # noqa: NAR012
# `J1-P02`
# `V-03`  # noqa: NAR012
# `Q08`  # noqa: NAR012
DECISION_ID = re.compile(r'(?<![\w-])(?:(?:R\d+[a-z]?|J\d+|V)-[\w-]*\w|Q\d\d)(?![\w-])')
# matches the start of an id with the number of a question:
# `R10-Q25`  # noqa: NAR012
# `R8-D24-resolved`  # noqa: NAR012
# `R10-seed-3`  # noqa: NAR012
# rejects:
# `R15-one-word`  # noqa: NAR012
QUESTION_ID = re.compile(r'(?:Q|V-|\w+-(?:seed-|[A-Z]*))\d')
NAR_CODE = re.compile(r'NAR\d{3}(?:-[a-z]+)?')
# matches:
# ` (on a field)`
PARENTHESES = re.compile(r'(?P<space>\s+)\((?P<text>[^()]*)\)')
HOOKS_PATH = 'hooks/narrative_hooks.py'
# the place of a cut span until the spaces and the blank lines around the span are gone
CUT_PLACE = '\x00'
EXIT_SUCCESS = 0
EXIT_BAD_REQUEST = 2


def main() -> int:
    """Print the SKILL.md of a skill with modules, or the skills to load for a skill with `combines`.

    Returns:
        0 when the text was printed, 2 for an unknown skill or a missing module.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('name', help='a skill of skills.toml, such as python or code')
    parser.add_argument('--requires', action='store_true', help='print the skills this skill requires')
    arguments = parser.parse_args()

    try:
        manifest = readManifest(MANIFEST_PATH)
        if arguments.requires:
            skill = manifest.modular.get(arguments.name)
            sys.stdout.write(''.join(f'{name}\n' for name in skill.requires) if skill else '')
            return EXIT_SUCCESS
        sys.stdout.write(skillText(manifest, arguments.name))
    except ManifestError as exc:
        print(f'assemble.py: {exc}', file=sys.stderr)
        return EXIT_BAD_REQUEST
    return EXIT_SUCCESS


def skillText(manifest: Manifest, name: str) -> str:
    """Pick the text of one skill: a whole SKILL.md, or the skills to load for the current directory.

    Raises:
        ManifestError: the name is unknown, or a module is missing.
    """
    if combined := manifest.combined.get(name):
        return loadList(manifest, combined, Path.cwd())
    skill = manifest.modular.get(name)
    if skill is None:
        known = ', '.join([*manifest.modular, *manifest.combined])
        raise ManifestError(f'no skill named {name!r}. The skills are {known}')
    return staticSkill(skill, usedIds(manifest))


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
                copied[name] = CopiedSkill(name, table['source'], tuple(table.get('files', ())))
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


def staticSkill(skill: ModularSkill, used_ids: frozenset[str]) -> str:
    """Write the whole SKILL.md of one skill: the frontmatter, then each module, without the spans of the cut tag of the
    skill and without the ids that aren't in `used_ids`.

    Raises:
        ManifestError: a module is missing, or has a cut mark without a pair.
    """
    hidden = '' if skill.user_invocable else 'user-invocable: false\n'
    frontmatter = f'---\nname: {skill.name}\ndescription: {skill.description}\n{hidden}---\n'
    rules = applyCuts(''.join(readModule(module) for module in skill.modules), skill.cut)
    return frontmatter + dropUnusedIds(rules, used_ids)


def usedIds(manifest: Manifest) -> frozenset[str]:
    """List the decision ids that a rule, a document of a skill, or a message of a hook can point to.

    An id outside a list of ids in parentheses is a pointer. An id in such a list counts as a pointer when the id is in
    two or more places, except an id with the number of a question.

    Raises:
        ManifestError: a file is missing.
    """
    modules = {module for skill in manifest.modular.values() for module in skill.modules}
    files = {file for skill in manifest.modular.values() for file in skill.files}
    files.update(file for copied in manifest.copied.values() for file in (copied.source, *copied.files))
    documents = {file for file in files if file.endswith('.md')}

    outside_lists: set[str] = set()
    places: collections.Counter[str] = collections.Counter()
    for path in (*modules, *documents, HOOKS_PATH):
        text = readModule(path)
        places.update(DECISION_ID.findall(text))
        outside_lists.update(DECISION_ID.findall(dropUnusedIds(text, frozenset())))
    repeated = {decision for decision, count in places.items() if count > 1 and not QUESTION_ID.match(decision)}
    return frozenset(outside_lists | repeated)


def dropUnusedIds(text: str, used_ids: frozenset[str]) -> str:
    """Cut each id that isn't in `used_ids` from the lists of ids in parentheses, and cut a list without an entry left.

    Don't cut the NAR codes of a list.
    """

    def keepUsed(found: re.Match[str]) -> str:
        entries = re.split(r',\s+', found['text'])
        ids = {entry for entry in entries if DECISION_ID.fullmatch(entry.strip('`'))}
        if not all(entry in ids or NAR_CODE.fullmatch(entry.strip('`')) for entry in entries):
            return found[0]
        kept = [entry for entry in entries if entry not in ids or entry.strip('`') in used_ids]
        if kept == entries:
            return found[0]
        return f'{found["space"]}({", ".join(kept)})' if kept else ''

    return PARENTHESES.sub(keepUsed, text)


def applyCuts(text: str, cut: str | None) -> str:
    """Leave out each span with the tag `cut`, and the marks of every other span.

    Raises:
        ManifestError: a cut mark doesn't have a pair.
    """
    kept = CUT_SPAN.sub(lambda span: CUT_PLACE if cut in span['tags'].split() else span['body'], text)
    if stray := CUT_MARK.search(kept):
        raise ManifestError(f'a module of skills.toml has {stray.group(0)} without a pair')
    if CUT_PLACE not in kept:
        return kept
    lines = []
    for line in re.sub(r'[ \t]*\x00[ \t]*', CUT_PLACE, kept).split('\n'):
        if CUT_PLACE in line and not line.replace(CUT_PLACE, '').strip():
            continue
        lines.append(re.sub(r'^\x00+|\x00+$|\x00+(?=[.,:;)])', '', line).replace(CUT_PLACE, ' '))
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines))


def loadList(manifest: Manifest, combined: CombinedSkill, directory: Path) -> str:
    """Name the skills to load for the combined languages with source files in the directory.

    Returns:
        One paragraph: the languages with their file counts, most files first, and every skill to load, each skill that
        a language skill requires first. A language skill whose build marker is missing is left out, with one line on
        why, and the skills it requires still load. Without a source file of a combined language, one line about the
        missing files.
    """
    counts = collections.Counter(Path(name).suffix.lower() for name in sourceFiles(directory))
    skills = [manifest.modular[name] for name in combined.combines]
    counted = [(sum(counts[suffix] for suffix in skill.suffixes), skill) for skill in skills]
    found = sorted(((count, skill) for count, skill in counted if count), key=lambda pair: -pair[0])
    core_count = sum(counts[suffix] for suffix in manifest.modular['core'].suffixes)
    if not (found or core_count):
        combined_names = ' or '.join(combined.combines)
        return f'No source file of {combined_names}, and no {CORE_LANGUAGES} file, is below {directory}.\n'

    to_load: list[str] = []
    for _count, skill in found:
        for name in [*skill.requires, skill.name] if hasMarker(skill, directory) else skill.requires:
            if name not in to_load:
                to_load.append(name)
    if core_count:
        to_load.extend(name for name in (*manifest.modular['repo'].requires, 'repo') if name not in to_load)
    fitting = [(count, skill) for count, skill in found if hasMarker(skill, directory)]
    listed = ', '.join(f'{skill.name} ({count} files)' for count, skill in fitting)
    paragraph = f'This repository has source files of {listed}. ' if fitting else ''
    for count, skill in found:
        if (marker := skill.marker) and not hasMarker(skill, directory):
            paragraph += (
                f'The repository has {count} {" or ".join(skill.suffixes)} files, but no'
                f' {" or ".join(marker.files)} in the current directory contains `{marker.contains}`, so'
                f' `{PLUGIN_NAME}:{skill.name}` does not fit those files. Do not load `{PLUGIN_NAME}:{skill.name}`. '
            )
    if core_count:
        paragraph += (
            f'The repository has {core_count} {CORE_LANGUAGES} files. After an edit of one of those files, run'
            ' verify.py with --since. '
        )
    commands = ', '.join(f'`{PLUGIN_NAME}:{name}`' for name in to_load)
    return (
        f'{paragraph}Before you write or review anything, load each of these skills with the Skill tool,'
        f' in this order: {commands}.\n'
    )


def hasMarker(skill: ModularSkill, directory: Path) -> bool:
    """Tell whether the directory has the build of the skill: a marker file that contains the marker text.

    A skill with no marker, such as python, fits any directory with its source files.
    """
    if skill.marker is None:
        return True
    marker_paths = (directory / name for name in skill.marker.files)
    return any(path.is_file() and skill.marker.contains in path.read_text(errors='replace') for path in marker_paths)


def sourceFiles(directory: Path) -> list[str]:
    """List the files below a directory: the files of git, less the ignored files, or a walk with no git repository.

    Returns:
        Paths relative to the directory.
    """
    command = ['git', '-C', str(directory), 'ls-files', '--cached', '--others', '--exclude-standard']
    listed = subprocess.run(command, capture_output=True, text=True, check=False)
    if listed.returncode == 0:
        return listed.stdout.splitlines()

    walked: list[str] = []
    for current, directories, files in os.walk(directory):
        # a directory with a .git entry is another checkout, such as a worktree of another branch
        directories[:] = [
            name
            for name in directories
            if name not in SKIPPED_DIRECTORIES and not (Path(current) / name / '.git').exists()
        ]
        walked.extend(files)
        if len(walked) >= MAX_WALKED_FILES:
            break
    return walked


def readModule(relative: str) -> str:
    """Read one module of skills.toml, relative to the repository root.

    Raises:
        ManifestError: the file is missing.
    """
    try:
        return (ROOT / relative).read_text(encoding='utf-8')
    except OSError as exc:
        raise ManifestError(f'{relative} in skills.toml cannot be read: {exc.strerror}') from exc


### vocabulary #########################################################################


@dataclass(frozen=True)
class ModularSkill:
    """A table of skills.toml with modules: rules, and the tools beside the rules."""

    name: str
    description: str
    modules: tuple[str, ...]
    files: tuple[str, ...]
    # the suffixes that loadList() counts for the skill: the language of a combined skill, or the languages that the
    # verify.py of core checks. Empty for every other skill
    suffixes: tuple[str, ...]
    # the skills to load before this one, such as core
    requires: tuple[str, ...]
    # the build that a combined skill needs before it loads this skill, such as a GTNH Gradle build
    marker: BuildMarker | None
    # the tag of the spans that the skill leaves out, for a subagent that loads only this skill, such as `hunt`
    cut: str | None
    # False for a skill that only an agent loads, such as the skill of a hunt subagent. Claude Code leaves such a skill
    # out of the slash commands of the user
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
    """A table of skills.toml with `source`: a whole SKILL.md, and the files of the skill, relative to the repository
    root."""

    name: str
    source: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class Manifest:
    modular: dict[str, ModularSkill]
    combined: dict[str, CombinedSkill]
    copied: dict[str, CopiedSkill]


class ManifestError(ValueError):
    pass


if __name__ == '__main__':
    sys.exit(main())
