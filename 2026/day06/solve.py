import math
from collections import defaultdict
from pathlib import Path


def parse(text):
    """Build an undirected graph: light ID -> set of connected light IDs."""
    graph = defaultdict(set)
    for line in text.split():
        light, _, others = line.partition("-")
        for other in others.split(","):
            if other:
                graph[int(light)].add(int(other))
                graph[int(other)].add(int(light))
    return graph


def rebuild_grid(graph: dict[int, set[int]]) -> list[list[int]]:
    """Lay the lights out as the square grid their wiring describes.

    The result is one of the grid's 8 rotations/reflections: wiring alone
    can't tell them apart.
    """
    size = math.isqrt(len(graph))
    if size * size != len(graph):
        raise ValueError(f"{len(graph)} lights can't form a square grid")
    if size == 1:
        return [list(graph)]

    corner = min(light for light in graph if len(graph[light]) == 2)
    # Placeholder 0s; every cell is filled in below before it is read.
    grid = [[0] * size for _ in range(size)]
    placed = {corner}
    grid[0][0] = corner

    # Top row: walk along the edge, which only uses lights with <= 3 wires.
    for c in range(1, size):
        prev = grid[0][c - 1]
        options = sorted(n for n in graph[prev] if n not in placed and len(graph[n]) <= 3)
        grid[0][c] = options[0]
        placed.add(options[0])

    # Each later light is the one unplaced neighbour of the light above it.
    for r in range(1, size):
        for c in range(size):
            (below,) = graph[grid[r - 1][c]] - placed
            grid[r][c] = below
            placed.add(below)

    # Check the layout reproduces the wiring exactly.
    for r in range(size):
        for c in range(size):
            expected = {
                grid[nr][nc]
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                if 0 <= nr < size and 0 <= nc < size
            }
            if graph[grid[r][c]] != expected:
                raise ValueError(f"wiring of light {grid[r][c]} doesn't fit a grid")
    return grid


EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
example_grid = rebuild_grid(parse(EXAMPLE))
assert example_grid[1][1] == 6  # the only light with four wires sits in the middle

input_path = Path(__file__).with_name("input")
graph = parse(input_path.read_text())
grid = rebuild_grid(graph)

print("Example:")
for row in example_grid:
    print("  " + " ".join(str(light) for light in row))

size = len(grid)
corners = [grid[0][0], grid[0][-1], grid[-1][0], grid[-1][-1]]
print(f"Input: {len(graph)} lights in a {size}x{size} grid")
print(f"Corners: {corners} (product {math.prod(corners)})")
if size % 2:
    print(f"Centre light: {grid[size // 2][size // 2]}")


def orientations(grid):
    """All 8 rotations and reflections of a square grid."""
    current = grid
    for _ in range(4):
        yield current
        yield [row[::-1] for row in current]
        current = [list(row) for row in zip(*current[::-1])]  # rotate 90°


def orient(grid, anchors):
    """Find the orientation and offset that put each anchor light at its x,y.

    Returns (oriented grid, x offset, y offset), where the light at
    oriented[row][col] sits at coordinates (col + x offset, row + y offset).
    """
    matches = []
    for candidate in orientations(grid):
        where = {light: (r, c) for r, row in enumerate(candidate) for c, light in enumerate(row)}
        offsets = {(x - where[light][1], y - where[light][0]) for light, (x, y) in anchors.items()}
        if len(offsets) == 1:
            matches.append((candidate, *offsets.pop()))
    if len(matches) != 1:
        raise ValueError(f"{len(matches)} orientations fit the anchor lights")
    return matches[0]


ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
oriented, x_offset, y_offset = orient(grid, ANCHORS)
print(
    f"Oriented grid spans x {x_offset}..{x_offset + size - 1}, "
    f"y {y_offset}..{y_offset + size - 1}"
)
position = {
    light: (c + x_offset, r + y_offset)
    for r, row in enumerate(oriented)
    for c, light in enumerate(row)
}
assert all(position[light] == xy for light, xy in ANCHORS.items())
x, y = position[2026]
print(f"Part 2 - light 2026 is at {x},{y}")
print(f"Corners after orienting (top-left, top-right, bottom-left, bottom-right): "
      f"{[oriented[0][0], oriented[0][-1], oriented[-1][0], oriented[-1][-1]]}")
