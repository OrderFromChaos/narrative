"""Measure one arm of V5, the billing reconciler of tests/validation/v5_billing_reconcile, and print the counts as JSON.

The counts are the counts of the code table of README.md: modules, lines and code lines, the findings of ruff, pylint,
mypy and checks.py of nar:python, and whether `ruff format` passes. Three counts come from runs of the program of the
arm:
- the tests of the blind conformance suite that pass
- the top-level keys of the JSON report of a run on the fixture of the arm
- whether the program stops with a traceback on a billing file that isn't UTF-8

The program writes the report and the SQLite file into the working directory, so each run is in a copy of the arm.

Usage:
    $ python3 tests/benchmark/readme-tables-2026-12/v5_measure.py ARM_DIR
    $ python3 tests/benchmark/readme-tables-2026-12/v5_measure.py tests/validation/v5_billing_reconcile/full
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import ModuleType


REPO_ROOT = Path(__file__).resolve().parents[3]
LINT_VENV = Path.home() / '.local' / 'share' / 'narrative' / 'lintenv'
TOOLS = ('ruff', 'pylint', 'mypy', 'vermin')
CONFORMANCE = REPO_ROOT / 'tests' / 'validation' / 'harness' / 'conformance' / 'conformance.py'
# the flags of a report path. conformance.py calls the program with each flag in this order
REPORT_FLAGS = ('--report', '--json-report', '--report-path', '--output')
RUN_TIMEOUT_SECONDS = 120
# a row of the billing format with bytes that aren't UTF-8 in the cost field
NON_UTF8_BILLING = b'resource_id,sku,monthly_cents,region\nprobe-1,vm-small,12\xff\xfe00,use1\n'
SKIPPED_PARTS = {'fixture', '__pycache__', '.venv', '.git', '.mypy_cache', '.ruff_cache', '.narrative_cache'}


def main() -> int:
    arm = Path(sys.argv[1]).resolve()
    package = packageName(arm)
    score_arms = loadModule('score_arms', REPO_ROOT / 'tests' / 'validation' / 'score_arms.py')
    length = loadLengthModule()
    binaries = {tool: LINT_VENV / 'bin' / tool for tool in TOOLS}
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / arm.name
        shutil.copytree(arm, copy, ignore=shutil.ignore_patterns('.git', '__pycache__', '.mypy_cache', '.ruff_cache'))
        scores = score_arms.scoreArm(copy, binaries)
    sources = [path for path in sorted(arm.rglob('*.py')) if not SKIPPED_PARTS & set(path.relative_to(arm).parts)]
    code_lines = sum(length.classifyLines(path.read_text(encoding='utf-8'))['code'] for path in sources)
    result = {
        'arm': str(arm),
        'package': package,
        'modules': len(sources),
        'lines': sum(len(path.read_text(encoding='utf-8').splitlines()) for path in sources),
        'code_lines': code_lines,
        'ruff': scores['ruff'],
        'format_clean': scores['format_clean'],
        'pylint': scores['pylint'],
        'mypy': scores['mypy'],
        'checks': scores['checks'],
        'conformance_passed': conformancePassed(arm, package),
        'report_keys': reportKeys(arm, package),
        'non_utf8_traceback': nonUtf8Traceback(arm, package),
    }
    print(json.dumps(result))
    return 0


def packageName(arm: Path) -> str:
    """Return the name of the package of the arm with a `__main__.py`, the entry point of the task.

    Raises:
        SystemExit: The arm doesn't have one such package.
    """
    entries = [path.parent.name for path in arm.glob('*/__main__.py')]
    if len(entries) != 1:
        raise SystemExit(f'v5_measure.py: {arm} has {len(entries)} packages with __main__.py, and the task has one')
    return entries[0]


def loadModule(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SystemExit(f'v5_measure.py: cannot import {path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def loadLengthModule() -> ModuleType:
    return loadModule('length_measure', REPO_ROOT / 'tests' / 'experiment' / 'length' / 'measure.py')


def conformancePassed(arm: Path, package: str) -> int:
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / arm.name
        shutil.copytree(arm, copy, ignore=shutil.ignore_patterns('.git'))
        completed = subprocess.run(
            [sys.executable, str(CONFORMANCE), str(copy), package],
            capture_output=True,
            text=True,
            check=False,
        )
    found = re.search(r'^(\d+) of (\d+) passed', completed.stdout, re.MULTILINE)
    if found is None:
        raise SystemExit(f'v5_measure.py: conformance.py printed no total for {arm}:\n{completed.stdout[-2000:]}')
    return int(found.group(1))


def reportKeys(arm: Path, package: str) -> int | None:
    """Count the top-level keys of the JSON report of a run on the fixture of the arm.

    The report goes to the working directory, or to the path of the first flag of REPORT_FLAGS that the program takes.
    None when neither run writes a JSON object.
    """
    for flag in (None, *REPORT_FLAGS):
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / arm.name
            shutil.copytree(arm, copy, ignore=shutil.ignore_patterns('.git', '*.json', '*.db', '*.sqlite*'))
            shutil.copytree(arm / 'fixture', copy / 'fixture', dirs_exist_ok=True)
            target = Path(scratch) / 'report-by-flag.json'
            extra = [] if flag is None else [flag, str(target)]
            runProgram(copy, package, [copy / 'fixture', *extra])
            reports = [target] if flag is not None else sorted(copy.glob('*.json'))
            for report in reports:
                if report.is_file() and isinstance(content := json.loads(report.read_text(encoding='utf-8')), dict):
                    return len(content)
    return None


def nonUtf8Traceback(arm: Path, package: str) -> bool:
    """Run the program on the fixture of the arm and one billing file that isn't UTF-8, and report a traceback.

    Requirement 7 of TASK.md: one malformed input file must not stop the others.
    """
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / arm.name
        shutil.copytree(arm, copy, ignore=shutil.ignore_patterns('.git'))
        inputs = Path(scratch) / 'inputs'
        shutil.copytree(arm / 'fixture', inputs)
        (inputs / 'probe.billing.csv').write_bytes(NON_UTF8_BILLING)
        completed = runProgram(copy, package, [inputs])
    return 'Traceback (most recent call last)' in completed.stderr


def runProgram(arm_copy: Path, package: str, arguments: list[Path | str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ['python3', '-m', package, *map(str, arguments)],
        cwd=arm_copy,
        capture_output=True,
        text=True,
        check=False,
        timeout=RUN_TIMEOUT_SECONDS,
    )


if __name__ == '__main__':
    sys.exit(main())
