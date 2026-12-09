from collections import Counter
from pathlib import Path


COLORS = "roygbv"


def step(position, target):
    """Distance to the *next* waypoint of colour index `target` (1..6)."""
    return (target - position - 1) % len(COLORS) + 1


def run(program):
    position = distance = 0  # the robot starts on red
    for target in map(COLORS.index, program):
        distance += step(position, target)
        position = target
    return distance


def rearrange(program):
    """Greedily pick, at each move, the remaining colour that travels furthest."""
    remaining = Counter(map(COLORS.index, program))
    position, ordered = 0, ""
    while remaining:
        # Each colour is a distinct distance away, so there are no ties. The
        # furthest is a full lap back to the same colour, so once a colour is
        # picked it keeps being picked until it runs out.
        position = max(remaining, key=lambda target: step(position, target))
        ordered += COLORS[position] * remaining.pop(position)
    return ordered


program = "".join(Path(__file__).with_name("input").read_text().split())

print(f"Part 1 - distance travelled: {run(program)}")
print(f"Part 2 - rearranged distance: {run(rearrange(program))}")
