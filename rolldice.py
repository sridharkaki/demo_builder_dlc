#!/usr/bin/env python3
"""rolldice: roll dice using standard NdS[+/-K] notation, e.g. ``2d6+3``."""

from __future__ import annotations

import random
import re
import sys
from dataclasses import dataclass, field

USAGE = "usage: rolldice NOTATION [NOTATION ...]\nexample: rolldice d20 2d6+3"

_NOTATION = re.compile(r"^\s*(\d*)[dD](\d+)\s*([+-]\s*\d+)?\s*$")

MAX_COUNT = 10000  # safety bound on dice per expression


class NotationError(ValueError):
    """Raised when dice notation cannot be parsed."""


@dataclass
class Roll:
    """Result of rolling one dice expression."""

    notation: str
    count: int
    sides: int
    modifier: int
    rolls: list[int] = field(default_factory=list)

    @property
    def total(self) -> int:
        """Sum of the dice plus the modifier."""
        return sum(self.rolls) + self.modifier


def parse(notation: str) -> tuple[int, int, int]:
    """Parse ``NdS[+/-K]`` into ``(count, sides, modifier)``.

    ``N`` defaults to 1 and ``K`` defaults to 0. Raises ``NotationError``
    for malformed notation or values out of range.
    """
    match = _NOTATION.match(notation or "")
    if match is None:
        raise NotationError(f"invalid dice notation: {notation!r}")
    raw_modifier = match.group(3)
    try:
        count = int(match.group(1)) if match.group(1) else 1
        sides = int(match.group(2))
        modifier = int(re.sub(r"\s+", "", raw_modifier)) if raw_modifier else 0
    except ValueError as exc:  # e.g. integer string exceeds Python's digit limit
        raise NotationError(f"number too large in notation {notation!r}") from exc
    if count < 1:
        raise NotationError(f"dice count must be >= 1, got {count}")
    if count > MAX_COUNT:
        raise NotationError(f"dice count must be <= {MAX_COUNT}, got {count}")
    if sides < 1:
        raise NotationError(f"sides must be >= 1, got {sides}")
    return count, sides, modifier


def roll(notation: str, rng: random.Random | None = None) -> Roll:
    """Roll dice for ``notation``; pass ``rng`` for deterministic testing."""
    count, sides, modifier = parse(notation)
    generator = rng if rng is not None else random.Random()
    rolls = [generator.randint(1, sides) for _ in range(count)]
    return Roll(
        notation=notation.strip(),
        count=count,
        sides=sides,
        modifier=modifier,
        rolls=rolls,
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns a process exit code."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    if not args:
        print(USAGE, file=sys.stderr)
        return 2
    status = 0
    for notation in args:
        try:
            result = roll(notation)
        except NotationError as exc:
            print(f"error: {exc}", file=sys.stderr)
            status = 1
            continue
        breakdown = "+".join(str(value) for value in result.rolls)
        modifier = f"{result.modifier:+d}" if result.modifier else ""
        print(f"{result.notation}: {breakdown}{modifier} = {result.total}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
