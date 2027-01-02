"""Read the command line of verify.py, and name the files that a run writes to the cache directory.

verify.py and runlanguage.py parse the same command line with readArguments(), so verify.py doesn't pass on the options
one by one. Each process then calls enterProject() for the directory of --project.

Usage:
    args = options.readArguments()
    options.enterProject(args)
    cache_dir = options.prepareCache(args.cache_dir)
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path


### standard library only. verify.py runs wherever python3 does

ROOT = Path(__file__).resolve().parents[2]
# %LOCALAPPDATA% on Windows. $XDG_DATA_HOME, or ~/.local/share, on Linux and macOS
DATA_HOME = Path(os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share')
# the lint venv of every language, one per machine
SHARED_VENV = DATA_HOME / 'narrative' / 'lintenv'
# a Windows venv has its executables in Scripts, with an .exe suffix
VENV_BIN = Path('Scripts') if sys.platform == 'win32' else Path('bin')
VENV_PYTHON = VENV_BIN / ('python.exe' if sys.platform == 'win32' else 'python')
PYTHON_FLOOR = '3.11'
# the default cache directory: the spaCy results of agentverbs.py, a page read from stdin, the review lists of the last
# run, and cleanup.json
CACHE_DIR = Path('.narrative_cache')
LISTS_NAME = 'review-lists.txt'
# the whole output of the last run, beside the review lists. The hooks of the nar plugin block a filter on the file
OUTPUT_NAME = 'verify-output.txt'
# the measurements of the last --cleanup run. The file is beside the review lists, and the hooks of the nar plugin read
# the file
CLEANUP_NAME = 'cleanup.json'
# the command-line path of a page read from stdin
STDIN_PATH = Path('-')
EXIT_SUCCESS = 0
EXIT_FINDINGS = 1
EXIT_NO_TOOLCHAIN = 2
# the exit code of runlanguage.py when the run doesn't have a file of the language
EXIT_NO_FILES = 3


def readArguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse the command line of verify.py, or `arguments` for a hook that reads a command before the run."""
    parser = argparse.ArgumentParser(prog='verify.py', description='Check changed files of any language, and pages.')
    parser.add_argument('paths', nargs='*', type=Path, help='files, directories, or `-` (default: --since HEAD)')
    parser.add_argument('--no-fix', action='store_true', help='report only, change no file')
    parser.add_argument('--prose-only', action='store_true', help='check comments, docstrings and pages only')
    parser.add_argument('--project', type=Path, help='the project directory (default: the current directory)')
    parser.add_argument('--pr-body', action='store_true', help='skip NAR015 on the pages, as bodies of pull requests')
    parser.add_argument('--venv', type=Path, default=SHARED_VENV, help=f'the lint venv (default: {SHARED_VENV})')
    parser.add_argument('--since', help='report only lines changed since merge-base(HEAD, SINCE)')
    parser.add_argument('--cache-dir', type=Path, default=CACHE_DIR, help=f'the cache directory (default: {CACHE_DIR})')
    parser.add_argument('--stdin-suffix', default='.md', help='the suffix of a page read from stdin (default: .md)')
    parser.add_argument(
        '--config',
        type=Path,
        help='for Python, the pyproject.toml (default: pyproject.toml in the project directory)',
    )
    parser.add_argument('--gradle', help='for Java, the Gradle command, in place of ./gradlew')
    parser.add_argument('--max-workers', type=int, default=2, help='for Java, the Gradle worker limit (default: 2)')
    parser.add_argument(
        '--keep',
        action='append',
        metavar='FILE:LINE:CODE',
        help='for Java, add a finding that the user chose to keep to the keep-list, check nothing, and exit',
    )
    parser.add_argument('--reason', help='with --keep, the reason, as a # line above the entry')
    parser.add_argument(
        '--all-sentences',
        action='store_true',
        help='list every entry of the review lists, not the first 1000 of each',
    )
    parser.add_argument('--from-sentence', type=int, default=1, help='start the list of sentences at this sentence')
    addCleanupArguments(parser)
    addWordsArguments(parser)
    args = parser.parse_args(arguments)
    if (args.files or args.name) and not args.words:
        parser.error('--files and --name go with --words')
    if (args.page != 1 or args.proposed) and not args.name:
        parser.error('--page and --proposed go with --words and --name')
    if args.open and not args.words:
        parser.error('--open goes with --words')
    if args.since and STDIN_PATH in args.paths:
        parser.error('a page on stdin has no changed lines, so leave out --since')
    is_cleanup = args.cleanup or args.prose_cleanup or args.cleanup_base or args.triage
    if not (args.paths or args.since or args.words or args.keep or is_cleanup):
        # a run on the whole project would re-wrap comments outside the change
        args.since = 'HEAD'
    return args


def addCleanupArguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        '--cleanup',
        action='store_true',
        help=(
            'compare the words of each page, and the code lines and the prose of each source file, with the snapshot '
            'of the session'
        ),
    )
    parser.add_argument(
        '--prose-cleanup',
        action='store_true',
        help='for the cleanup of a page: compare the words of each page with the snapshot of the turn',
    )
    parser.add_argument(
        '--cleanup-base',
        metavar='REF',
        help=(
            'with --cleanup or --prose-cleanup, compare with the commit or the snapshot REF in place of the snapshot '
            'of the turn'
        ),
    )
    parser.add_argument(
        '--triage',
        type=Path,
        action='append',
        default=[],
        help=(
            'check the lines of this triage file of a cleanup. A line has four fields with a tab between them: '
            'file:line, cut or keep, the reason, and the fact. The reason of a keep starts with a kind, and the reason '
            'of a cut names a place or an item of Never. Give --triage once for each file'
        ),
    )


def addWordsArguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        '--words',
        action='store_true',
        help=(
            'list the words of --files, --since or --name against the names of the package, take the verdicts of '
            'judged-words.md in the cache directory, and exit'
        ),
    )
    parser.add_argument('--files', nargs='+', type=Path, help='with --words, judge the words of these files')
    parser.add_argument(
        '--name',
        nargs='+',
        help='with --words, list the words of these proposed names. Name the package before --name',
    )
    parser.add_argument('--page', type=int, default=1, help='with --words and --name, print this page of the words')
    parser.add_argument(
        '--proposed',
        type=Path,
        help=(
            'with --words and --name, the table of the rows of the proposed names, such as '
            '.narrative_cache/proposed-a.md'
        ),
    )
    parser.add_argument(
        '--open',
        action='store_true',
        help=(
            'with --words and --name, print only the words without a verdict in judged-words.md. --files and --since '
            'print only those words'
        ),
    )


def enterProject(args: argparse.Namespace) -> None:
    """Make the directory of --project the current directory. A relative path of the command line stays relative to the
    directory of the command.
    """
    args.config = args.config.absolute() if args.config else Path('pyproject.toml')
    if args.project is None:
        return
    args.cache_dir = args.cache_dir.absolute()
    args.venv = args.venv.absolute()
    args.paths = [path if path == STDIN_PATH else path.absolute() for path in args.paths]
    args.files = [path.absolute() for path in args.files] if args.files else None
    args.triage = [path.absolute() for path in args.triage]
    args.keep = [str(Path(keep).absolute()) for keep in args.keep] if args.keep else None
    args.proposed = args.proposed.absolute() if args.proposed else None
    os.chdir(args.project)


def prepareCache(cache_dir: Path) -> Path:
    """Create the cache directory with a .gitignore of `*`, so git leaves the cache out.

    Returns:
        The cache directory.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    ignore_path = cache_dir / '.gitignore'
    if not ignore_path.exists():
        ignore_path.write_text('*\n', encoding='utf-8')
    return cache_dir


def stdinPagePath(args: argparse.Namespace) -> Path:
    # verify.py saves the page on stdin to this file, and the check of `other` reads the file
    return Path(args.cache_dir) / f'stdin{args.stdin_suffix}'


def setupCommands(venv: Path) -> str:
    """Write the two commands for the setup of the lint venv. requirements-names.txt has the modules of --words."""
    tools = ROOT / 'core' / 'tools'
    locks = ' '.join(f'-r {tools / name}' for name in ('requirements-lock.txt', 'requirements-names.txt'))
    install = f'uv pip install --python {venv / VENV_PYTHON} {locks}'
    return f'    uv venv --python {PYTHON_FLOOR} {venv}\n    {install}'
