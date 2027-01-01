"""Make the copy of a replay session, and measure the `#` comments and code lines that the session adds.

`new` unpacks `git archive` of the base commit of the session into DEST. When a command of the original session had the
path of a Prism instance, `new` copies the instance to `instance/` beside DEST. In each tracked text file, `new`
replaces the folder of the original session, the repository and the instance with the paths of the copies, so a script
of the repository doesn't write to the user's real files. Then `new` commits the copy as the base. `prompt` writes the
prompt of one arm with the same replacements, and with `/nar:python` before the prompt in the `nar` arm.

`measure` runs cycles/review.py, which writes the `#` comment blocks of the changed `.py` files that the base doesn't
have to review.md beside DEST. The JSON line on stdout has the changed files, the blocks, and the code lines of the
changed `.py` files at the base and now. `classifyLines()` of tests/experiment/length/measure.py counts the code lines.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/replay_fixture.py new SESSION_ID DEST
    $ python3 tests/benchmark/readme-tables-2026-12/replay_fixture.py prompt SESSION_ID ARM DEST PROMPT_FILE
    $ python3 tests/benchmark/readme-tables-2026-12/replay_fixture.py measure SESSION_ID DEST
"""

from __future__ import annotations

import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from types import ModuleType


REPO_ROOT = Path(__file__).resolve().parents[3]
PRIVATE_DIR = Path.home() / '.local' / 'share' / 'narrative' / 'eval-private' / 'replay'
REVIEW_SCRIPT = REPO_ROOT / 'tests' / 'benchmark' / 'round10' / 'cycles' / 'review.py'
GIT_IDENTITY = ('-c', 'user.name=narrative-eval', '-c', 'user.email=narrative-eval@example.invalid')
# the largest tracked file in which `new` replaces paths. A larger file is data
MAX_REWRITE_BYTES = 2_000_000


def main() -> int:
    action, session_id = sys.argv[1], sys.argv[2]
    selection = readSelection(session_id)
    match action:
        case 'new':
            makeCopy(selection, Path(sys.argv[3]).resolve())
        case 'prompt':
            writePrompt(selection, sys.argv[3], Path(sys.argv[4]).resolve(), Path(sys.argv[5]))
        case 'measure':
            print(json.dumps(measureCopy(Path(sys.argv[3]).resolve())))
        case _:
            raise SystemExit(f'replay_fixture.py: give new, prompt or measure, not {action}')
    return 0


def readSelection(session_id: str) -> dict[str, object]:
    """
    Raises:
        SystemExit: selection.jsonl doesn't have the session.
    """
    for line in (PRIVATE_DIR / 'selection.jsonl').read_text(encoding='utf-8').splitlines():
        selection = json.loads(line)
        if selection['session_id'] == session_id:
            return dict(selection)
    raise SystemExit(f'replay_fixture.py: {session_id} is not in selection.jsonl')


def makeCopy(selection: dict[str, object], dest: Path) -> None:
    archive = subprocess.run(
        ['git', '-C', str(selection['repository']), 'archive', '--format=tar', str(selection['base_commit'])],
        capture_output=True,
        check=True,
    )
    dest.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(dest, filter='data')
    instance = selection['game_instance']
    if isinstance(instance, str) and Path(instance).is_dir():
        shutil.copytree(instance, dest.parent / 'instance', symlinks=True)
    for path in dest.rglob('*'):
        if path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_REWRITE_BYTES:
            try:
                text = path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                continue
            replaced = replacePaths(text, selection, dest)
            if replaced != text:
                path.write_text(replaced, encoding='utf-8')
    subprocess.run(['git', '-C', str(dest), 'init', '-q'], check=True)
    subprocess.run(['git', '-C', str(dest), 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(dest), *GIT_IDENTITY, 'commit', '-qm', 'base'], check=True)


def writePrompt(
    selection: dict[str, object],
    arm: str,
    dest: Path,
    prompt_file: Path,
) -> None:
    text = (PRIVATE_DIR / 'prompts' / f'{selection["session_id"]}.txt').read_text(encoding='utf-8').strip()
    text = replacePaths(text, selection, dest)
    prompt_file.parent.mkdir(parents=True, exist_ok=True)
    prompt_file.write_text(f'/nar:python {text}\n' if arm == 'nar' else f'{text}\n', encoding='utf-8')


def replacePaths(text: str, selection: dict[str, object], dest: Path) -> str:
    """Replace the instance, the session folder and the repository with the paths of the copies, longest first."""
    folder, repository = str(selection['folder']), str(selection['repository'])
    # a worktree folder of the session maps to the top of the copy, and a subfolder of the repository to the same
    # subfolder of the copy
    inside = folder.startswith(repository + '/') and '/.claude/worktrees/' not in folder
    pairs = [
        (folder, str(dest / Path(folder).relative_to(repository)) if inside else str(dest)),
        (repository, str(dest)),
    ]
    instance = selection['game_instance']
    if isinstance(instance, str):
        pairs.append((instance, str(dest.parent / 'instance')))
    for original, copy in sorted(pairs, key=lambda pair: -len(pair[0])):
        text = text.replace(original, copy)
    return text


def measureCopy(dest: Path) -> dict[str, object]:
    subprocess.run(['git', '-C', str(dest), 'add', '-A', '-N'], check=True, capture_output=True)
    names = subprocess.run(
        ['git', '-C', str(dest), 'diff', '--name-only', 'HEAD'],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    changed = [name for name in names if name.endswith('.py') and (dest / name).is_file()]
    length = loadLengthModule()
    with tempfile.TemporaryDirectory() as scratch:
        run_dir, base_dir = Path(scratch) / 'run', Path(scratch) / 'base'
        base_lines = now_lines = 0
        for name in changed:
            now_text = (dest / name).read_text(encoding='utf-8', errors='replace')
            base = subprocess.run(['git', '-C', str(dest), 'show', f'HEAD:{name}'], capture_output=True, text=True)
            base_text = base.stdout if base.returncode == 0 else ''
            for root, text in ((run_dir, now_text), (base_dir, base_text)):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text, encoding='utf-8')
            now_lines += length.classifyLines(now_text)['code']
            base_lines += length.classifyLines(base_text)['code'] if base_text else 0
        run_dir.mkdir(exist_ok=True)
        base_dir.mkdir(exist_ok=True)
        blocks = subprocess.run(
            [sys.executable, str(REVIEW_SCRIPT), str(dest.parent / 'review.md'), f'{run_dir}::{base_dir}'],
            capture_output=True,
            text=True,
            check=True,
        )
    return {
        'changed_files': len(names),
        'changed_py_files': len(changed),
        'blocks': int(blocks.stdout.strip()),
        'code_lines': now_lines,
        'base_code_lines': base_lines,
    }


def loadLengthModule() -> ModuleType:
    measure_path = REPO_ROOT / 'tests' / 'experiment' / 'length' / 'measure.py'
    spec = importlib.util.spec_from_file_location('length_measure', measure_path)
    if spec is None or spec.loader is None:
        raise SystemExit('replay_fixture.py: cannot import tests/experiment/length/measure.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if __name__ == '__main__':
    sys.exit(main())
