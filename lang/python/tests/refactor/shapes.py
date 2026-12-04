"""The totals of the lines of an order."""

from __future__ import annotations


def totalCents(lines: list[dict[str, int]]) -> int:
    total = 0
    for line in lines:
        total += line['cents']
    return total


def totalWeight(rows: list[dict[str, int]]) -> int:
    weight = 0
    for row in rows:
        weight += row['grams']
    return weight


def countLines(lines: list[dict[str, int]]) -> int:
    return len(lines)
