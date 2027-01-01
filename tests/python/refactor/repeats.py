"""Read the plans of the machines."""

from __future__ import annotations

from pathlib import Path


def readPlan(path: Path) -> str:
    """Read the plan from the plan file of the machines.

    Args:
        path: the path of the plan file of the machines
    """
    return path.read_text(encoding='utf-8')


def readBackup(path: Path) -> str:
    """Read the plan from the plan file of the machines.

    Args:
        path: the path of the plan file of the machines
    """
    return path.read_text(encoding='utf-8')


# Skip a line that starts with a hash sign.
def skip(line: str) -> bool:
    return line.startswith('#')
