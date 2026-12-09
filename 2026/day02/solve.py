from collections import Counter
from pathlib import Path


COLORS = "roygbv"


def step(position, target):
    """Distance to the *next* waypoint of colour index `target` (1..6)."""
    return (target - position - 1) % len(COLORS) + 1


def run(program):
    position = 0  # the robot starts on red
    distance = 0
    for instruction in program:
        target = COLORS.index(instruction)
        distance += step(position, target)
        position = target
    return distance


def rearrange(program):
    """Greedily pick, at each move, the remaining colour that travels furthest."""
    remaining = Counter(program)
    position = 0
    ordered = []
    while remaining:
        # Each colour is a distinct distance (1..6) away, so there are no ties.
        best = max(remaining, key=lambda c: step(position, COLORS.index(c)))
        ordered.append(best)
        remaining[best] -= 1
        if not remaining[best]:
            del remaining[best]
        position = COLORS.index(best)
    return "".join(ordered)


assert rearrange("rybryb") == "rrbbyy" and run("rrbbyy") == 32

input_path = Path(__file__).with_name("input")
program = "".join(input_path.read_text().split())

print(f"Part 1 - distance travelled: {run(program)}")
print(f"Part 2 - rearranged distance: {run(rearrange(program))}")
