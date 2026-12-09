import math
import re
from collections import defaultdict
from pathlib import Path


ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}  # light -> its known x,y


def corners(grid):
    return [grid[0][0], grid[0][-1], grid[-1][0], grid[-1][-1]]


def orientations(grid):
    """All 8 rotations and reflections of a square grid."""
    for _ in range(4):
        yield grid
        yield [row[::-1] for row in grid]
        grid = [list(row) for row in zip(*grid[::-1])]  # rotate 90°


def orient(grid):
    """The one orientation that puts each anchor light the same offset
    from its known x,y.

    Returns (oriented grid, {light: (column, row)}, (x offset, y offset)).
    """
    matches = []
    for oriented in orientations(grid):
        where = {
            light: (c, r)
            for r, row in enumerate(oriented)
            for c, light in enumerate(row)
        }
        offsets = {
            (x - where[light][0], y - where[light][1])
            for light, (x, y) in ANCHORS.items()
        }
        if len(offsets) == 1:
            matches.append((oriented, where, offsets.pop()))
    if len(matches) != 1:
        raise ValueError(f"{len(matches)} orientations fit the anchor lights")
    return matches[0]


def only(lights, what):
    """The one light in `lights`; fails if the grid isn't a clean lattice."""
    if len(lights) != 1:
        raise ValueError(f"expected one {what}, found {sorted(lights)}")
    return next(iter(lights))


# Undirected graph: light ID -> set of connected light IDs.
graph = defaultdict(set)
for line in Path(__file__).with_name("input").read_text().split():
    light, *others = map(int, re.findall(r"\d+", line))
    for other in others:
        graph[light].add(other)
        graph[other].add(light)
size = math.isqrt(len(graph))
if size * size != len(graph):
    raise ValueError(f"{len(graph)} lights can't form a square grid")
missing = (ANCHORS.keys() | {2026}) - graph.keys()
if missing:
    raise ValueError(f"lights {sorted(missing)} are not in the input")

# Lay the lights out as the square grid their wiring describes. Top row: start
# at a corner (two wires) and walk along the edge (lights with <= 3 wires).
grid_corners = [light for light in graph if len(graph[light]) == 2]
if len(grid_corners) != 4:
    raise ValueError(f"expected 4 corner lights, found {len(grid_corners)}")
row = [min(grid_corners)]
placed = set(row)
while len(row) < size:
    edge = {n for n in graph[row[-1]] - placed if len(graph[n]) <= 3}
    # Next to the starting corner both edges qualify; pick either one.
    if len(row) == 1 and edge:
        edge = {min(edge)}
    row.append(only(edge, f"edge light after {row[-1]}"))
    placed.add(row[-1])

# Each later light is the one unplaced neighbour of the light above it.
grid = [row]
while len(grid) < size:
    grid.append([only(graph[above] - placed, f"light below {above}")
                 for above in grid[-1]])
    placed.update(grid[-1])

print(f"Input: {len(graph)} lights in a {size}x{size} grid")
print(f"Corners: {corners(grid)} (product {math.prod(corners(grid))})")
if size % 2:
    print(f"Centre light: {grid[size // 2][size // 2]}")

# Part 2: wiring alone can't tell the 8 orientations apart; the anchors can.
oriented, where, (x_offset, y_offset) = orient(grid)

print(
    f"Oriented grid spans x {x_offset}..{x_offset + size - 1}, "
    f"y {y_offset}..{y_offset + size - 1}"
)
x, y = where[2026]
print(f"Part 2 - light 2026 is at {x + x_offset},{y + y_offset}")
print(f"Corners after orienting (top-left, top-right, bottom-left, bottom-right): "
      f"{corners(oriented)}")
