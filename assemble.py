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
from pathlib import Path

import skill_manifest
from skill_types import CombinedSkill, Manifest, ManifestError, ModularSkill


ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / 'skills.toml'
# the plugin's name, before the colon of a skill command such as /nar:python
PLUGIN_NAME = 'nar'
# the languages of the `suffixes` of core. Narrative doesn't have a skill for these languages. For their files,
# loadList() adds repo to the skills to load, and the verify.py of core checks the comments
CORE_LANGUAGES = 'C, C++, JavaScript, TypeScript, or Verilog'
# the directories left out of a walk of a directory with no git repository
SKIPPED_DIRECTORIES = frozenset({'.git', '.gradle', 'build', 'node_modules', '.venv', '__pycache__'})
# the largest number of files in a walk, so the load time of a skill on a large directory with no git repository has a
# bound
MAX_WALKED_FILES = 200_000
# matches a span that a skill with a cut tag leaves out:
# `<!-- cut: hunt words -->**Comments are not thinking traces.** ...<!-- end cut -->`
CUT_SPAN = re.compile(r'<!-- cut: (?P<tags>[\w -]+?) -->(?P<body>.*?)<!-- end cut -->', re.DOTALL)
CUT_MARK = re.compile(r'<!-- (?:cut: [\w -]+?|end cut) -->')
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
    parser.add_argument('--codex', action='store_true', help='print the installed Codex skills to read for this task')
    arguments = parser.parse_args()

    try:
        manifest = skill_manifest.readManifest(MANIFEST_PATH)
        if arguments.codex:
            sys.stdout.write(renderCodexInstructions(manifest, arguments.name, Path.cwd()))
            return EXIT_SUCCESS
        if arguments.requires:
            skill = manifest.modular.get(arguments.name)
            sys.stdout.write(''.join(f'{name}\n' for name in skill.requires) if skill else '')
            return EXIT_SUCCESS
        sys.stdout.write(skillText(manifest, arguments.name))
    except ManifestError as exc:
        print(f'assemble.py: {exc}', file=sys.stderr)
        return EXIT_BAD_REQUEST
    return EXIT_SUCCESS


def renderCodexInstructions(manifest: Manifest, name: str, directory: Path) -> str:
    """
    Raises:
        ManifestError: unknown skill name.
    """
    if combined := manifest.combined.get(name):
        return loadList(manifest, combined, directory, codex=True)

    if skill := manifest.modular.get(name):
        return ''.join(f'Read and follow {ROOT / "skills" / required / "SKILL.md"}\n' for required in skill.requires)
    if name in manifest.copied:
        return ''
    raise ManifestError(f'unknown skill {name!r}')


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
    return renderClaudeSkill(skill, applyCuts(readSkillModules(skill), skill.cut, 'claude'))


def renderClaudeSkill(skill: ModularSkill, body: str) -> str:
    hidden = '' if skill.user_invocable else 'user-invocable: false\n'
    frontmatter = f'---\nname: {skill.name}\ndescription: {skill.description}\n{hidden}---\n'
    return frontmatter + body


def readSkillModules(skill: ModularSkill) -> str:
    return ''.join(readModule(module) for module in skill.modules)


def applyCuts(text: str, cut: str | None, client: str) -> str:
    """Leave out spans tagged with the client or the skill’s cut tag. Strip the marks of the remaining spans.

    Raises:
        ManifestError: a cut mark doesn't have a pair.
    """

    def keepSpan(span: re.Match[str]) -> str:
        tags = span['tags'].split()
        return CUT_PLACE if cut in tags or client in tags else span['body']

    kept = CUT_SPAN.sub(keepSpan, text)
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


def loadList(
    manifest: Manifest,
    combined: CombinedSkill,
    directory: Path,
    codex: bool = False,
) -> str:
    """Name the skills to load for the combined languages with source files in the directory.

    Returns:
        One paragraph: the languages with their file counts, most files first, and every skill to load, each skill that
        a language skill requires first. A language skill whose build marker is missing is left out, with one line on
        why, and the skills it requires still load. Without a source file of a combined language, one line about the
        missing files.
    """
    plugin = f'${PLUGIN_NAME}' if codex else PLUGIN_NAME
    instruction = 'from the sibling skill directories' if codex else 'with the Skill tool'
    counts = collections.Counter(Path(name).suffix.lower() for name in sourceFiles(directory))
    skills = [manifest.modular[name] for name in combined.combines]
    counted = [(sum(counts[suffix] for suffix in skill.suffixes), skill) for skill in skills]
    found = sorted(((count, skill) for count, skill in counted if count), key=lambda pair: -pair[0])
    core_count = sum(counts[suffix] for suffix in manifest.modular['core'].suffixes)
    if not (found or core_count):
        combined_names = ' or '.join(combined.combines)
        return f'No source file of {combined_names}, and no {CORE_LANGUAGES} file, is below {directory}.\n'

    to_load: list[str] = []
    fitting = []
    skipped = []
    for count, skill in found:
        dependencies = skill.requires
        if hasMarker(skill, directory):
            fitting.append((count, skill))
            dependencies = (*dependencies, skill.name)
        elif skill.marker:
            skipped.append((count, skill, skill.marker))
        for name in dependencies:
            if name not in to_load:
                to_load.append(name)
    if core_count:
        to_load.extend(name for name in (*manifest.modular['repo'].requires, 'repo') if name not in to_load)
    listed = ', '.join(f'{skill.name} ({count} files)' for count, skill in fitting)
    paragraph = f'This repository has source files of {listed}. ' if fitting else ''
    for count, skill, marker in skipped:
        paragraph += (
            f'The repository has {count} {" or ".join(skill.suffixes)} files, but no'
            f' {" or ".join(marker.files)} in the current directory contains `{marker.contains}`, so'
            f' `{plugin}:{skill.name}` does not fit those files. Do not load `{plugin}:{skill.name}`. '
        )
    if core_count:
        paragraph += (
            f'The repository has {core_count} {CORE_LANGUAGES} files. After an edit of one of those files, run the'
            f' verify.py of `{plugin}:core` with --since. '
        )
    commands = ', '.join(f'`{plugin}:{name}`' for name in to_load)
    return (
        f'{paragraph}Before you write or review anything, load each of these skills {instruction},'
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


if __name__ == '__main__':
    sys.exit(main())
