"""Write each entry skill of skills.toml to skills/<name>/: a SKILL.md that loads the rules, and the tools.

An install copies only one skill directory, so every tool of a skill is in the skill's directory. The rules and the
tools are written once in core/ and lang/, and each entry skill gets a copy of the tools of the skill.

The SKILL.md of a skill with modules is the output of assemble.py: the frontmatter, then the rules. The SKILL.md of a
skill with `combines`, such as `code`, has the frontmatter and one line. When the skill loads, Claude Code runs
assemble.py and puts the output in place of that line. The output is the list of skills to load. When the frontmatter
has `allowed-tools`, the line runs without a permission prompt. The SKILL.md of a skill with `source`, such as
`cleanup`, is a copy of the source file.

A skill with a cut tag, such as nar:words, is the only skill of a subagent, so each pointer of the skill has to point at
a part of the same skill. A pointer outside the skill is an error of the build and of --check. A pointer is a bold name
after a word such as `in`, `of` or `by`, such as **Sentence form**, a skill name with `nar:`, a step of a part without a
bold name, such as `step 2 of the rewrite`, or a decision id outside parentheses, such as `R15-one-word`. A bold name
points at a heading or at a bold label at the start of a line, and a decision id points at a rule with the id in
parentheses.

--check doesn't write a file. A file of skills/ that differs from the build, is missing, or isn't part of the build is
an error. verify_docs.py runs the check.

Usage:
    $ python3 build_skills.py
    $ python3 build_skills.py --check

Exit codes:
    0  every skill was written, or every file of skills/ matches the build
    1  --check found a difference
    2  skills.toml names a file that is missing, two files of one skill have one name, or a skill with a cut tag has a
       pointer outside the skill
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import assemble
import codex_skills
import skill_manifest
from skill_types import CopiedSkill, ManifestError, ModularSkill


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / 'skills'
# the command in SKILL.md that runs assemble.py. allowed-tools names the same command, so the command runs with no
# permission prompt
LOAD_COMMAND = 'python3 ${CLAUDE_PLUGIN_ROOT}/assemble.py'
# matches the text of a heading: `### Writing a comment`
HEADING = re.compile(r'^#{1,6} (?P<name>.+)$', re.MULTILINE)
# matches a bold label at the start of a line: `**Comment kinds:**`, `1. **Describe the value.**`, `- A **Marker** is`
BOLD_LABEL = re.compile(r'^[ \t]*(?:[-*] |\d+\. )?(?:An? |The )?\*\*(?P<name>[^*\n]+)\*\*', re.MULTILINE)
# matches a bold name after a word that points: `by **Depth**`, `the step **Hunt** of`. A bold sentence such as
# `**Calls are exempt.**` ends with a period, and a bold number such as `**8 lines or fewer**` starts with a digit, and
# neither is a pointer
BOLD_POINTER = re.compile(
    r'\b(?:in|of|by|under|from|see|follow|step|steps|and|or)\s+\*\*(?P<name>[^\d*\n][^*\n]*?[^.*\n])\*\*',
)
# matches a skill name: `nar:core`, `nar:<language>`
SKILL_POINTER = re.compile(r'\bnar:[\w<>-]+')
# matches a step of a part without a bold name: `step 2 of the rewrite`
STEP_POINTER = re.compile(r'\bsteps? \d+(?: to \d+)? of (?!\*\*)[\w`]+')
# matches a decision id: `R15-one-word`, `R10-Q25`, `J1-F12`
DECISION_ID = re.compile(r'\b(?:R\d+[a-z]?|J\d+)-[\w-]*\w')
# matches the text in parentheses: `(R10-Q25, R15-refactor-first)`
PARENTHESES = re.compile(r'\([^()]*\)')
EXIT_SUCCESS = 0
EXIT_DIFFERS = 1
EXIT_BAD_MANIFEST = 2


def main() -> int:
    """Build every entry skill, or compare skills/ with the build.

    Returns:
        0 when skills/ matches the build after the run, 1 for a difference under --check, 2 when skills.toml is wrong.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='compare skills/ with the build and write nothing')
    arguments = parser.parse_args()

    try:
        built = buildAll()
    except ManifestError as exc:
        print(f'build_skills.py: {exc}', file=sys.stderr)
        return EXIT_BAD_MANIFEST

    differences = compareWithDisk(built)
    if arguments.check:
        for difference in differences:
            print(f'skill package differs from the build: {difference}')
        if differences:
            print('run python3 build_skills.py to rebuild skills/')
        return EXIT_DIFFERS if differences else EXIT_SUCCESS

    writeAll(built)
    for difference in differences:
        print(f'rebuilt: {difference}')
    print(f'{len(built)} package files, {len(differences)} changed')
    return EXIT_SUCCESS


def buildAll() -> dict[Path, bytes]:
    """Render the SKILL.md of every entry skill, and copy the tools of every skill with modules.

    Raises:
        ManifestError: skills.toml is wrong, a file is missing, or two files of one skill have one name.

    Returns:
        File contents by absolute path under skills/ and plugins/nar/.
    """
    manifest = skill_manifest.readManifest(assemble.MANIFEST_PATH)
    built = codex_skills.codexPackageFiles(ROOT)
    codex = ROOT / 'plugins/nar/skills'
    for combined in manifest.combined.values():
        loader = loaderSkill(combined.name, combined.description)
        built[OUTPUT_DIR / combined.name / 'SKILL.md'] = loader.encode('utf-8')
        body = 'Load each skill the detector names, in the order printed.\n'
        loader = codex_skills.renderCodexSkill(combined.name, combined.description, body)
        built[codex / combined.name / 'SKILL.md'] = loader.encode()
    for skill in manifest.modular.values():
        buildModularSkill(skill, codex, built)
    for copied in manifest.copied.values():
        buildCopiedSkill(copied, codex, built)
    return built


def buildModularSkill(skill: ModularSkill, codex: Path, built: dict[Path, bytes]) -> None:
    modules = assemble.readSkillModules(skill)
    body = assemble.applyCuts(modules, skill.cut, 'claude')
    if skill.cut is not None and (pointers := findOutsidePointers(body, skill.name)):
        listed = '\n'.join(f'  {pointer}' for pointer in pointers)
        raise ManifestError(f'[{skill.name}] has a cut tag, and these pointers point outside the skill:\n{listed}')
    built[OUTPUT_DIR / skill.name / 'SKILL.md'] = assemble.renderClaudeSkill(skill, body).encode()
    description = skill.description
    if not skill.user_invocable:
        description = 'Internal role for a delegated Narrative cleanup. ' + description
    rules = assemble.applyCuts(modules, skill.cut, 'codex')
    built[codex / skill.name / 'SKILL.md'] = codex_skills.renderCodexSkill(skill.name, description, rules).encode()
    for source in skill.files:
        target = OUTPUT_DIR / skill.name / Path(source).name
        if target in built:
            raise ManifestError(f'[{skill.name}] has two files named {target.name}')
        built[target] = built[codex / skill.name / target.name] = readSource(source)


def buildCopiedSkill(copied: CopiedSkill, codex: Path, built: dict[Path, bytes]) -> None:
    source = readSource(copied.source).decode()
    header, separator, body = source.partition('\n---\n')
    description = re.search(r'^description: (.+)$', header, re.MULTILINE)
    if not separator or description is None:
        raise ManifestError(f'{copied.source} needs a description in its frontmatter')
    built[OUTPUT_DIR / copied.name / 'SKILL.md'] = (
        header + separator + assemble.applyCuts(body, None, 'claude')
    ).encode()
    rules = assemble.applyCuts(body, None, 'codex')
    built[codex / copied.name / 'SKILL.md'] = codex_skills.renderCodexSkill(copied.name, description[1], rules).encode()
    if 'disable-model-invocation: true' in header.splitlines():
        built[codex / copied.name / 'agents/openai.yaml'] = b'policy:\n  allow_implicit_invocation: false\n'


def findOutsidePointers(text: str, skill_name: str) -> list[str]:
    """List each pointer of `text` whose target isn't in `text`, with the line number of the pointer."""
    targets = {normalName(found['name']) for pattern in (HEADING, BOLD_LABEL) for found in pattern.finditer(text)}
    cited = {decision for found in PARENTHESES.finditer(text) for decision in DECISION_ID.findall(found.group(0))}
    bare = PARENTHESES.sub(lambda found: ' ' * len(found.group(0)), text)
    pointers = [
        *(
            (found.start(), found['name'])
            for found in BOLD_POINTER.finditer(text)
            if not pointsAt(found['name'], targets)
        ),
        *(
            (found.start(), found.group(0))
            for found in SKILL_POINTER.finditer(text)
            if found.group(0) != f'nar:{skill_name}'
        ),
        *((found.start(), found.group(0)) for found in STEP_POINTER.finditer(text)),
        *((found.start(), found.group(0)) for found in DECISION_ID.finditer(bare) if found.group(0) not in cited),
    ]
    return [f'line {text.count(chr(10), 0, start) + 1}: {pointer}' for start, pointer in sorted(pointers)]


def pointsAt(name: str, targets: set[str]) -> bool:
    """Decide whether a bold name is a target, or the start of a target before a comma, such as **Never** for **Never,
    even when a kind's test passes:**."""
    wanted = normalName(name)
    return any(target == wanted or target.startswith(f'{wanted},') for target in targets)


def normalName(name: str) -> str:
    return name.strip().rstrip('.:').lower()


def loaderSkill(name: str, description: str) -> str:
    """Write a SKILL.md whose text comes from assemble.py when the skill loads."""
    return (
        f'---\nname: {name}\ndescription: {description}\nallowed-tools: Bash({LOAD_COMMAND} *)\n---\n\n'
        f'!`{LOAD_COMMAND} {name}`\n'
    )


def readSource(relative: str) -> bytes:
    """Read one file of skills.toml, relative to the repository root.

    Raises:
        ManifestError: the file is missing.
    """
    try:
        return (ROOT / relative).read_bytes()
    except OSError as exc:
        raise ManifestError(f'{relative} in skills.toml cannot be read: {exc.strerror}') from exc


def compareWithDisk(built: dict[Path, bytes]) -> list[str]:
    """List each file of skills/ that differs from the build, is missing, or is not part of the build.

    Returns:
        One line per file, as a path relative to the repository root.
    """
    differences: list[str] = []
    for path, content in built.items():
        if not path.is_file():
            differences.append(f'{path.relative_to(ROOT)} is missing')
        elif path.read_bytes() != content:
            differences.append(f'{path.relative_to(ROOT)} is out of date')
    differences.extend(f'{path.relative_to(ROOT)} is not part of the build' for path in strayFiles(built))
    return differences


def strayFiles(built: dict[Path, bytes]) -> list[Path]:
    """Find files absent from the build in both output directories. Skip Python bytecode caches.

    Returns:
        Paths in alphabetical order.
    """
    stray = []
    for directory in (OUTPUT_DIR, ROOT / 'plugins/nar'):
        for path in directory.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path not in built:
                stray.append(path)
    return sorted(stray)


def writeAll(built: dict[Path, bytes]) -> None:
    """Write every built file, and delete each file of skills/ that is not part of the build.

    A stray file is deleted, because a file from an earlier build can be the text of a withdrawn rule. Each delete is of
    one named file, and directories are left in place.
    """
    for path in strayFiles(built):
        path.unlink()
    for path, content in built.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != content:
            path.write_bytes(content)


if __name__ == '__main__':
    sys.exit(main())
