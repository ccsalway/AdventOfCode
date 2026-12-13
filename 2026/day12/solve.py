import heapq
import re
from pathlib import Path


DOORS = "NESW"
STEP = {"N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1)}
FACING = {"N": "S", "S": "N", "W": "E", "E": "W"}
ROOM = re.compile(r'Room "(.)":\n\n((?:.+\n)+)\n((?:.+(?:\n|$))+)')


def parse(text):
    """{name: (recursive diagram, mundane diagram)}, each a list of rows."""
    rooms = {}
    for name, recursive, mundane in ROOM.findall(text.replace("\r\n", "\n")):
        rooms[name] = recursive.split(), mundane.split()
    if "T" not in rooms:
        raise ValueError('No room "T" to start from')
    size = len(rooms["T"][0])
    middle = size // 2
    for name, (recursive, mundane) in rooms.items():
        for diagram in recursive, mundane:
            if len(diagram) != size or any(len(row) != size for row in diagram):
                raise ValueError(f'Room "{name}" is not {size}x{size}')
        if unknown := set("".join(recursive)) - rooms.keys():
            raise ValueError(f'Room "{name}" uses unknown rooms {sorted(unknown)}')
        if set("".join(mundane)) - {"#", "."}:
            raise ValueError(f'Room "{name}" has a tile other than # or .')
        edges = mundane[0], mundane[-1], [r[0] for r in mundane], [r[-1] for r in mundane]
        if any([i for i, ch in enumerate(edge) if ch == "."] != [middle] for edge in edges):
            raise ValueError(f'Room "{name}" needs one doorway in the middle of each wall')
    return rooms, size


def door_cell(door, size):
    middle, last = size // 2, size - 1
    return {"N": (0, middle), "S": (last, middle), "W": (middle, 0), "E": (middle, last)}[door]


def mundane_distances(diagram):
    """{(door, door): steps} between the doorways of a mundane room."""
    size = len(diagram)
    distances = {}
    for start in DOORS:
        seen = {door_cell(start, size): 0}
        frontier = [door_cell(start, size)]
        while frontier:
            nxt = []
            for r, c in frontier:
                for dr, dc in STEP.values():
                    cell = (r + dr, c + dc)
                    if (0 <= cell[0] < size and 0 <= cell[1] < size
                            and diagram[cell[0]][cell[1]] == "." and cell not in seen):
                        seen[cell] = seen[r, c] + 1
                        nxt.append(cell)
            frontier = nxt
        for end in DOORS:
            if end != start and door_cell(end, size) in seen:
                distances[start, end] = seen[door_cell(end, size)]
    return distances


def boundary_is_closed(grid, children):
    """Does each side open to the outside only through its middle child?

    A child on the edge of the template, other than the middle one, has a
    doorway facing outwards. That doorway has to be a dead end inside the
    child (joined to none of its other doorways); otherwise a path could
    cross the block's edge somewhere a four-door summary doesn't allow for.
    """
    size, middle = len(grid), len(grid) // 2
    for door in DOORS:
        for i in range(size):
            if i == middle:
                continue
            r, c = {"N": (0, i), "S": (size - 1, i), "W": (i, 0), "E": (i, size - 1)}[door]
            if any((door, other) in children[grid[r][c]] for other in DOORS):
                return False
    return True


def block_distances(grid, children):
    """{(door, door): steps} across a template filled with `children`.

    Each child is a four-door block whose door-to-door steps are known. A
    block's own doorway on a side is the matching doorway of the middle child
    on that side. Stepping between facing doorways of neighbours is 1 step.
    """
    size, middle = len(grid), len(grid) // 2
    outer = {"N": (0, middle), "S": (size - 1, middle), "W": (middle, 0), "E": (middle, size - 1)}
    distances = {}
    for start in DOORS:
        source = (*outer[start], start)
        best = {source: 0}
        queue = [(0, source)]
        while queue:
            cost, (r, c, door) = heapq.heappop(queue)
            if cost > best[r, c, door]:
                continue
            moves = [((r, c, other), steps)
                     for (a, other), steps in children[grid[r][c]].items() if a == door]
            dr, dc = STEP[door]
            if 0 <= r + dr < size and 0 <= c + dc < size:
                moves.append(((r + dr, c + dc, FACING[door]), 1))
            for node, steps in moves:
                if cost + steps < best.get(node, cost + steps + 1):
                    best[node] = cost + steps
                    heapq.heappush(queue, (cost + steps, node))
        for end in DOORS:
            if end != start and (*outer[end], end) in best:
                distances[start, end] = best[(*outer[end], end)]
    return distances


def fewest_steps(rooms, expansions):
    """Steps from the left edge to the right edge of the expanded map.

    The map is room T expanded `expansions` + 1 times (its own diagram, then
    each expansion), with every room deployed in mundane mode at the bottom.
    """
    level = {name: mundane_distances(mundane) for name, (_, mundane) in rooms.items()}
    for _ in range(expansions + 1):
        for name, (grid, _) in rooms.items():
            if not boundary_is_closed(grid, level):
                raise ValueError(f'Room "{name}" opens to its neighbours away from the middle')
        level = {name: block_distances(grid, level) for name, (grid, _) in rooms.items()}
    if ("W", "E") not in level["T"]:
        raise ValueError("The receiving department can't be reached")
    return level["T"]["W", "E"]


rooms, size = parse(Path(__file__).with_name("input").read_text())
print(f"Part 1 - fewest steps after eight expansions: {fewest_steps(rooms, 8)}")
