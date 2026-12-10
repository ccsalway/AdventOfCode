import heapq
import re
from math import prod
from pathlib import Path


TILES = {".", "#", "@", "S"}  # path, crystal, robot, shelter


def steps(cell):
    r, c = cell
    return (r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)


def compartments(tiles):
    """Split the open tiles into groups that robots can't move between."""
    seen = set()
    for start in tiles:
        if start in seen:
            continue
        seen.add(start)
        stack, group = [start], []
        while stack:
            cell = stack.pop()
            group.append(cell)
            for n in steps(cell):
                if n in tiles and n not in seen:
                    seen.add(n)
                    stack.append(n)
        yield group


def distances(tiles, start):
    """BFS distance from `start` to every tile it can reach."""
    dist, frontier = {start: 0}, [start]
    while frontier:
        nxt = []
        for cell in frontier:
            for n in steps(cell):
                if n in tiles and n not in dist:
                    dist[n] = dist[cell] + 1
                    nxt.append(n)
        frontier = nxt
    return dist


def nearest_shelter(tiles, shelters):
    """Distance from each tile to its nearest shelter, ignoring other robots."""
    to_shelter = {}
    for s in shelters:
        for cell, d in distances(tiles, s).items():
            to_shelter[cell] = min(d, to_shelter.get(cell, d))
    return to_shelter


def parse_region(text):
    """Open tiles of one region as {(row, column): tile}.

    Fails if the region has an unknown tile, no robots, or a compartment
    with more robots than shelters (those robots could never all shelter).
    """
    tiles = {}
    for r, row in enumerate(text.split()):
        for c, ch in enumerate(row):
            if ch not in TILES:
                raise ValueError(f"Unknown tile {ch!r} at row {r}, column {c}")
            if ch != "#":
                tiles[r, c] = ch
    if "@" not in tiles.values():
        raise ValueError("A region has no robots")
    for group in compartments(tiles):
        robots = sum(tiles[cell] == "@" for cell in group)
        if robots > sum(tiles[cell] == "S" for cell in group):
            raise ValueError("More robots than shelters in a compartment")
    return tiles


def fewest_moves(tiles, robots, shelters):
    """A* over the positions of all robots in one compartment.

    Robots are interchangeable, so a state is the sorted tuple of positions.
    The heuristic, each robot's distance to its nearest shelter ignoring the
    others, never overestimates.
    """
    to_shelter = nearest_shelter(tiles, shelters)

    def estimate(state):
        return sum(to_shelter[cell] for cell in state)

    start = tuple(sorted(robots))
    best = {start: 0}
    queue = [(estimate(start), 0, start)]
    while queue:
        _, cost, state = heapq.heappop(queue)
        if cost > best[state]:
            continue
        if all(cell in shelters for cell in state):
            return cost
        occupied = set(state)
        for i, cell in enumerate(state):
            for n in steps(cell):
                if n in tiles and n not in occupied:
                    nxt = tuple(sorted(state[:i] + (n,) + state[i + 1:]))
                    if cost + 1 < best.get(nxt, cost + 2):
                        best[nxt] = cost + 1
                        heapq.heappush(queue, (cost + 1 + estimate(nxt), cost + 1, nxt))
    raise ValueError("Robots can't all reach a shelter")


def region_moves(tiles):
    """Fewest single-robot instructions; compartments are solved separately."""
    total = 0
    for group in compartments(tiles):
        robots = [cell for cell in group if tiles[cell] == "@"]
        shelters = {cell for cell in group if tiles[cell] == "S"}
        if robots:
            total += fewest_moves(set(group), robots, shelters)
    return total


def shift(tiles, state, step):
    """Send every robot one step in direction `step`.

    Robots nearest the front move first, so a robot can follow one that is
    moving out of its way; a robot facing a crystal or a stuck robot stays.
    """
    dr, dc = step
    order = sorted(state, key=lambda cell: -(cell[0] * dr + cell[1] * dc))
    occupied = set(state)
    for cell in order:
        n = (cell[0] + dr, cell[1] + dc)
        if n in tiles and n not in occupied:
            occupied.remove(cell)
            occupied.add(n)
    return tuple(sorted(occupied))


def group_moves(tiles):
    """Fewest instructions to the whole region until every robot is in a shelter.

    A* over the positions of all robots at once. One instruction moves each
    robot at most one tile, so the furthest robot's distance to its nearest
    shelter never overestimates.
    """
    robots = [cell for cell, ch in tiles.items() if ch == "@"]
    shelters = {cell for cell, ch in tiles.items() if ch == "S"}
    to_shelter = nearest_shelter(tiles, shelters)

    def estimate(state):
        return max(to_shelter[cell] for cell in state)

    start = tuple(sorted(robots))
    best = {start: 0}
    queue = [(estimate(start), 0, start)]
    while queue:
        _, cost, state = heapq.heappop(queue)
        if cost > best[state]:
            continue
        if all(cell in shelters for cell in state):
            return cost
        for step in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = shift(tiles, state, step)
            if cost + 1 < best.get(nxt, cost + 2):
                best[nxt] = cost + 1
                heapq.heappush(queue, (cost + 1 + estimate(nxt), cost + 1, nxt))
    raise ValueError("The robots can never all be in shelters at once")


text = Path(__file__).with_name("input").read_text()
regions = [parse_region(block) for block in re.split(r"\n\s*\n", text.strip())]

moves = [region_moves(tiles) for tiles in regions]
print(f"Instructions per region: {moves}")
print(f"Part 1 - product: {prod(moves)}")

moves = [group_moves(tiles) for tiles in regions]
print(f"Group instructions per region: {moves}")
print(f"Part 2 - product: {prod(moves)}")
