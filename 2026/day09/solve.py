from pathlib import Path


# Directions each trace connects to: up, down, left, right.
SHAPES = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"},
}
STEP = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


def fits(options, r, c, shape):
    """Can (r, c) be `shape`, given what its neighbours might still be?"""
    for direction, (dr, dc) in STEP.items():
        wants = direction in SHAPES[shape]
        neighbour = options.get((r + dr, c + dc))
        if neighbour is None:  # edge of board or obstruction
            if wants:
                return False
        elif not any((OPPOSITE[direction] in SHAPES[s]) == wants for s in neighbour):
            return False
    return True


def propagate(options, queue, trail=None):
    """Remove shapes that clash with a neighbour until nothing changes.

    Returns False if some tile is left with no possible shape. When `trail`
    is given, every change is recorded there so it can be undone.
    """
    queue = list(queue)
    while queue:
        r, c = queue.pop()
        shapes = options[r, c]
        keep = {s for s in shapes if fits(options, r, c, s)}
        if keep == shapes:
            continue
        if trail is not None:
            trail.append(((r, c), shapes))
        options[r, c] = keep
        if not keep:
            return False
        for dr, dc in STEP.values():
            if (r + dr, c + dc) in options:
                queue.append((r + dr, c + dc))
    return True


def deduce(grid, deep=False):
    """Work out which damaged traces ('.') can only be one shape.

    Every trace connects in exactly two directions, and a connection must be
    matched by the neighbouring tile connecting back. Obstructions and the
    board edge accept no connections. Each damaged tile starts with all six
    shapes possible; shapes that conflict with a neighbour are removed, over
    and over, until nothing changes.

    With deep=True it then also tries each remaining option on its own: if
    assuming it leads to a contradiction, it is ruled out.
    """
    options = {
        (r, c): set(SHAPES) if tile == "." else {tile}
        for r, row in enumerate(grid)
        for c, tile in enumerate(row)
        if tile != "#"
    }
    if not propagate(options, options):
        raise ValueError("The board has no valid repair")

    changed = deep
    while changed:
        changed = False
        for cell in [p for p, s in options.items() if len(s) > 1]:
            for shape in sorted(options[cell]):
                trail = [(cell, options[cell])]
                options[cell] = {shape}
                ok = propagate(options, [cell] + neighbours(options, cell), trail)
                for where, before in reversed(trail):
                    options[where] = before
                if not ok:
                    options[cell] = options[cell] - {shape}
                    if not propagate(options, [cell] + neighbours(options, cell)):
                        raise ValueError("The board has no valid repair")
                    changed = True
    return options


def neighbours(options, cell):
    r, c = cell
    return [(r + dr, c + dc) for dr, dc in STEP.values() if (r + dr, c + dc) in options]


def render(grid, options):
    return [
        "".join(
            next(iter(options[r, c])) if (r, c) in options and len(options[r, c]) == 1 else grid[r][c]
            for c in range(len(grid[0]))
        )
        for r in range(len(grid))
    ]


# Small checks: a 2x2 board can only be one loop; a ring round an obstruction too.
assert render(["..", ".."], deduce(["..", ".."])) == ["F7", "LJ"]
ring = ["...", ".#.", "..."]
assert render(ring, deduce(ring)) == ["F-7", "|#|", "L-J"]
# Known traces push their neighbours into shape.
partial = ["F-.", "|#.", "L-J"]
assert render(partial, deduce(partial)) == ["F-7", "|#|", "L-J"]

BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def print_time(options):
    """Microseconds to print every tile whose shape is known.

    Position factor = 1 + (tiles above) + 1000 * (tiles to the left).
    Obstructions and still-uncertain tiles aren't printed.
    """
    return sum(
        BASE_TIME[next(iter(shapes))] * (1 + r + 1000 * c)
        for (r, c), shapes in options.items()
        if len(shapes) == 1
    )


def patches(options):
    """Groups of touching tiles whose shape is still uncertain."""
    uncertain = {p for p, s in options.items() if len(s) > 1}
    seen, groups = set(), []
    for start in sorted(uncertain):
        if start in seen:
            continue
        seen.add(start)
        stack, group = [start], []
        while stack:
            cell = stack.pop()
            group.append(cell)
            for n in neighbours(options, cell):
                if n in uncertain and n not in seen:
                    seen.add(n)
                    stack.append(n)
        groups.append(sorted(group))
    return groups


def local_repairs(options, patch):
    """Every way to fill one patch so each tile matches its neighbours."""
    repairs = []

    def search():
        open_cells = [p for p in patch if len(options[p]) > 1]
        if not open_cells:
            repairs.append({p: next(iter(options[p])) for p in patch})
            return
        cell = min(open_cells, key=lambda p: len(options[p]))
        for shape in sorted(options[cell]):
            trail = [(cell, options[cell])]
            options[cell] = {shape}
            if propagate(options, [cell] + neighbours(options, cell), trail):
                search()
            for where, before in reversed(trail):
                options[where] = before

    search()
    return repairs


def single_loop(grid):
    """Fill every damaged tile so all traces form one closed loop.

    Patches of uncertain tiles are only ever bordered by settled tiles, so
    each patch can be repaired independently of the others; the only thing
    tying them together is the loop. The search picks a repair for each patch
    in turn and tracks which tiles are joined (union-find with undo). Joining
    two tiles that are already connected closes a loop, which is only allowed
    if that loop includes every tile on the board.
    """
    options = deduce(grid, deep=True)  # sound: only rules out impossible shapes
    groups = patches(options)
    repairs = [local_repairs(options, patch) for patch in groups]
    in_patch = {cell for patch in groups for cell in patch}
    total = len(options)

    parent = {cell: cell for cell in options}
    size = {cell: 1 for cell in options}
    history = []  # merges, so they can be undone

    def root(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    def join(a, b):
        """Connect two tiles; False if that closes a loop that isn't everything."""
        ra, rb = root(a), root(b)
        if ra == rb:
            return size[ra] == total
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        history.append(rb)
        return True

    def undo(mark):
        while len(history) > mark:
            rb = history.pop()
            ra = parent[rb]
            size[ra] -= size[rb]
            parent[rb] = rb

    def links(cell, shape, settled):
        """Connections from `cell` to neighbours that are already settled."""
        r, c = cell
        for direction in SHAPES[shape]:
            dr, dc = STEP[direction]
            if (r + dr, c + dc) in settled:
                yield (r + dr, c + dc)

    # Join up every tile that is already settled.
    settled = {cell for cell in options if cell not in in_patch}
    for cell in settled:
        shape = next(iter(options[cell]))
        for n in links(cell, shape, settled):
            if n > cell and not join(cell, n):
                raise ValueError("The settled traces already form a separate loop")

    chosen = {}

    def search(i):
        if i == len(groups):
            return size[root(next(iter(options)))] == total
        mark = len(history)
        for repair in repairs[i]:
            ok = True
            added = []
            for cell, shape in repair.items():
                settled.add(cell)
                added.append(cell)
                for n in links(cell, shape, settled):
                    # Inside the patch, each link is met from both ends: count it once.
                    if n in repair and n in added[:-1] or n not in repair:
                        if not join(cell, n):
                            ok = False
                            break
                if not ok:
                    break
            if ok:
                chosen[i] = repair
                if search(i + 1):
                    return True
            settled.difference_update(repair)
            undo(mark)
        return False

    if not search(0):
        raise ValueError("No repair makes a single loop")
    for repair in chosen.values():
        for cell, shape in repair.items():
            options[cell] = {shape}
    return options


def loop_length(options):
    """Walk the loop from one tile and count the tiles visited."""
    start = cell = next(iter(options))
    came_from = None
    steps = 0
    while True:
        shape = next(iter(options[cell]))
        r, c = cell
        nxt = [(r + STEP[d][0], c + STEP[d][1]) for d in SHAPES[shape]]
        nxt = [n for n in nxt if n != came_from]
        came_from, cell = cell, nxt[0]
        steps += 1
        if cell == start:
            return steps


# Factor check: '|' at the top-left is 2 * 1; '-' one down and two right is 3 * 2002.
assert print_time({(0, 0): {"|"}, (1, 2): {"-"}, (5, 5): {"F", "7"}}) == 2 + 3 * 2002

# Puzzle examples. The expected boards use the neighbour rule only: tiles that
# would need trial-and-error (deep=True) are left damaged.
assert print_time(deduce(["F-7", "|#|", "L-J"])) == 50104
EXAMPLE = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".split()
EXAMPLE_RESULT = """
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
""".split()
example_options = deduce(EXAMPLE)
assert render(EXAMPLE, example_options) == EXAMPLE_RESULT
assert print_time(example_options) == 1853455

grid = Path(__file__).with_name("input").read_text().split()
damaged = [(r, c) for r, row in enumerate(grid) for c, tile in enumerate(row) if tile == "."]
options = deduce(grid)
solved = sum(len(options[p]) == 1 for p in damaged)
print(f"Grid {len(grid)}x{len(grid[0])}: {solved} of {len(damaged)} damaged traces deduced")
print(f"Part 1 - print time: {print_time(options)} microseconds")

# Part 2: every tile filled in, all traces forming one closed loop.
example_loop = single_loop(EXAMPLE)
assert loop_length(example_loop) == len(example_loop)

loop = single_loop(grid)
assert all(len(shapes) == 1 for shapes in loop.values())
assert loop_length(loop) == len(loop), "repair is not a single loop"
print(f"Part 2 - single loop through all {len(loop)} traces, "
      f"print time: {print_time(loop)} microseconds")
