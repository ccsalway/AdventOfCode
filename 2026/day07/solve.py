import re
from collections import Counter
from fractions import Fraction
from pathlib import Path


def parse(line):
    """Turn a description into a linear equation {name: coefficient, "x": cx, "y": cy}.

    The equation says  sum(coefficient * position[name]) == (cx, cy).
    Some locations are described more than once, and some (like X) only ever
    appear on the right-hand side, so the lines are kept as a system of
    equations rather than one definition per name.
    """
    name, *others = re.findall(r"[A-Z]+", line)
    # "N is at c":             N = c
    # "N is d from B":         N - B = d
    # "N is between A and B":  2N - A - B = 0
    row = Counter({name: len(others) or 1})
    row.subtract(others)
    row["x"], row["y"] = [int(n) for n in re.findall(r"[+-]?\d+", line)] or (0, 0)
    return {n: Fraction(k) for n, k in row.items() if k}


def subtract(row, other, factor):
    """row -= factor * other, dropping the terms that cancel out."""
    for n, k in other.items():
        row[n] = row.get(n, 0) - factor * k
        if not row[n]:
            del row[n]


def solve(equations):
    """Gauss-Jordan elimination over exact fractions.

    Returns every location whose position is fixed by the descriptions (the
    system can have fewer equations than locations).
    """
    pivots = {}  # name -> the row whose leading variable it is
    for row in equations:
        # Eliminate every variable that already has a pivot row.
        for name in [n for n in row if n in pivots]:
            subtract(row, pivots[name], row[name])
        # Normalise on a fresh pivot and clear it from earlier pivot rows.
        if name := next((n for n in row if n.isupper()), None):
            row = {n: k / row[name] for n, k in row.items()}
            for other in pivots.values():
                if name in other:
                    subtract(other, row, other[name])
            pivots[name] = row

    # A location is pinned down when its pivot row mentions nothing else.
    return {
        name: (row.get("x", 0), row.get("y", 0))
        for name, row in pivots.items()
        if row.keys() <= {name, "x", "y"}
    }


equations = [parse(line) for line in Path(__file__).with_name("input").read_text().strip().splitlines()]
names = {n for row in equations for n in row if n.isupper()}
positions = solve(equations)

print(f"{len(equations)} descriptions, {len(names)} locations, "
      f"{len(positions)} pinned down, {len(names) - len(positions)} not")

for target in ("SHOVEL", "X"):
    if target in positions:
        print(f"{target} is at {','.join(map(str, positions[target]))}")
    else:
        print(f"{target} can't be pinned down from the descriptions")
