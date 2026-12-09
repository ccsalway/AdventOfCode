import re
from fractions import Fraction
from pathlib import Path


AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text):
    """Turn each line into a linear equation: {name: coefficient}, (cx, cy).

    The equation says  sum(coefficient * position[name]) == (cx, cy).
    Some locations are described more than once, and some (like X) only ever
    appear on the right-hand side, so the lines are kept as a system of
    equations rather than one definition per name.
    """
    equations = []
    for line in text.strip().splitlines():
        if m := AT.match(line):
            equations.append(({m[1]: 1}, (int(m[2]), int(m[3]))))
        elif m := FROM.match(line):
            # N = B + d   ->   N - B = d
            equations.append(({m[1]: 1, m[4]: -1}, (int(m[2]), int(m[3]))))
        elif m := BETWEEN.match(line):
            # N = (A + B) / 2   ->   2N - A - B = 0
            coeffs = {m[1]: 2}
            for end in (m[2], m[3]):
                coeffs[end] = coeffs.get(end, 0) - 1
            equations.append((coeffs, (0, 0)))
        else:
            raise ValueError(f"Unrecognised line: {line!r}")
    return equations


def solve(equations):
    """Gaussian elimination over exact fractions.

    Returns every location whose position is fixed by the descriptions, plus
    the number of locations left undetermined (the system can have fewer
    equations than locations). Contradictory descriptions raise an error.
    """
    # Each row: ({name: coefficient}, [x constant, y constant]).
    rows = [
        ({n: Fraction(k) for n, k in coeffs.items() if k}, [Fraction(cx), Fraction(cy)])
        for coeffs, (cx, cy) in equations
    ]
    pivots = {}  # name -> row whose leading variable it is
    for coeffs, const in rows:
        # Eliminate every variable that already has a pivot row.
        for name in [n for n in coeffs if n in pivots]:
            factor = coeffs.get(name)
            if not factor:
                continue
            p_coeffs, p_const = pivots[name]
            for n, k in p_coeffs.items():
                value = coeffs.get(n, 0) - factor * k
                if value:
                    coeffs[n] = value
                else:
                    coeffs.pop(n, None)
            const[0] -= factor * p_const[0]
            const[1] -= factor * p_const[1]
        if not coeffs:
            if const[0] or const[1]:
                raise ValueError("Contradictory descriptions")
            continue
        # Normalise on a fresh pivot and clear it from earlier pivot rows.
        name = next(iter(coeffs))
        k = coeffs[name]
        for n in coeffs:
            coeffs[n] /= k
        const[0] /= k
        const[1] /= k
        for p_coeffs, p_const in pivots.values():
            factor = p_coeffs.get(name)
            if factor:
                for n, v in coeffs.items():
                    value = p_coeffs.get(n, 0) - factor * v
                    if value:
                        p_coeffs[n] = value
                    else:
                        p_coeffs.pop(n, None)
                p_const[0] -= factor * const[0]
                p_const[1] -= factor * const[1]
        pivots[name] = (coeffs, const)

    # A location is pinned down when its pivot row mentions nothing else.
    known = {
        name: (const[0], const[1])
        for name, (coeffs, const) in pivots.items()
        if len(coeffs) == 1
    }
    names = {n for coeffs, _ in equations for n in coeffs}
    return known, len(names) - len(known)


def show(point):
    return ",".join(str(v.numerator) if v.denominator == 1 else str(v) for v in point)


example, _ = solve(parse("X is at 123,456\nY is -2,+8 from X\nZ is between X and Y"))
assert example["Y"] == (121, 464) and example["Z"] == (122, 460)
# Working backwards: an endpoint can be recovered from the midpoint.
backwards, _ = solve(parse("A is at 0,0\nM is at 5,7\nM is between A and B"))
assert backwards["B"] == (10, 14)

input_path = Path(__file__).with_name("input")
equations = parse(input_path.read_text())
positions, undetermined = solve(equations)

names = {n for coeffs, _ in equations for n in coeffs}
print(f"{len(equations)} descriptions, {len(names)} locations, "
      f"{len(positions)} pinned down, {undetermined} not")

for target in ("SHOVEL", "X"):
    if target in positions:
        print(f"{target} is at {show(positions[target])}")
    else:
        print(f"{target} can't be pinned down from the descriptions")
