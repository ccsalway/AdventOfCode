import math
import operator
import re
from pathlib import Path


# acc = acc + X   or   acc = X - acc,   optionally followed by   if acc < Y / if acc > Y
LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")
COMPARE = {"<": operator.lt, ">": operator.gt}


def parse(text):
    """Each instruction as (add, subtract_from, condition, limit), unused parts None."""
    program = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        match = LINE.fullmatch(line.strip())
        if not match:
            raise ValueError(f"Can't read line {n}: {line!r}")
        add, minus, cond, limit = match.groups()
        program.append((
            None if add is None else int(add),
            None if minus is None else int(minus),
            None if cond is None else COMPARE[cond],
            None if limit is None else int(limit),
        ))
    return program


def run(program, acc):
    for add, minus, cond, limit in program:
        if cond and not cond(acc, limit):
            continue
        acc = acc + add if add is not None else minus - acc
    return acc


def condition_range(cond, limit):
    """The accumulator values, as an inclusive (lo, hi), where `cond` holds."""
    if cond is None:
        return -math.inf, math.inf
    if cond is operator.lt:
        return -math.inf, limit - 1
    return limit + 1, math.inf


def merge(segments):
    """Add overlapping (lo, hi, count) segments into non-overlapping ones."""
    changes = {}
    for lo, hi, count in segments:
        changes[lo] = changes.get(lo, 0) + count
        changes[hi + 1] = changes.get(hi + 1, 0) - count
    merged, running, points = [], 0, sorted(changes)
    for start, end in zip(points, points[1:]):
        running += changes[start]
        if not running:
            continue
        if merged and merged[-1][1] == start - 1 and merged[-1][2] == running:
            merged[-1] = (merged[-1][0], end - 1, running)
        else:
            merged.append((start, end - 1, running))
    return merged


def preimage_counts(program):
    """For every accumulator value, how many starting locations end on it.

    Returned as (lo, hi, count) segments: each value from lo to hi is reached
    from exactly `count` starting locations. Values in no segment are never
    reached. Before the program runs every integer is reached once. Each
    instruction moves, or mirrors, the part where its condition holds, and the
    counts of values that land on the same spot add up.
    """
    segments = [(-math.inf, math.inf, 1)]
    for add, minus, cond, limit in program:
        run_lo, run_hi = condition_range(cond, limit)
        moved = []
        for lo, hi, count in segments:
            a, b = max(lo, run_lo), min(hi, run_hi)
            if a > b:
                moved.append((lo, hi, count))
                continue
            if lo < a:
                moved.append((lo, a - 1, count))
            if b < hi:
                moved.append((b + 1, hi, count))
            if add is not None:
                moved.append((a + add, b + add, count))
            else:
                moved.append((minus - b, minus - a, count))
        segments = merge(moved)
    return segments


def count_reaching(program, target):
    for lo, hi, count in preimage_counts(program):
        if lo <= target <= hi:
            return count
    return 0


program = parse(Path(__file__).with_name("input").read_text())
print(f"Part 1 - location of item 2026: {run(program, 2026)}")
print(f"Part 2 - locations giving item 2026: {count_reaching(program, 2026)}")
