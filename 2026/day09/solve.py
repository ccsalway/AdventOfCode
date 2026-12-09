from pathlib import Path


# The two neighbours each trace connects to, as (row, column) steps.
UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
SHAPES = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
    "#": set(),  # obstructions and the board edge accept no connections
}
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def neighbours(options, cell):
    r, c = cell
    return [(r + dr, c + dc) for dr, dc in (UP, DOWN, LEFT, RIGHT) if (r + dr, c + dc) in options]


def fits(options, cell, shape):
    """Can `cell` be `shape`, given what its neighbours might still be?

    On every side, some option of the neighbour has to agree with `shape`
    about whether the two tiles connect.
    """
    r, c = cell
    return all(
        any(((-dr, -dc) in SHAPES[s]) == ((dr, dc) in SHAPES[shape])
            for s in options.get((r + dr, c + dc), "#"))
        for dr, dc in (UP, DOWN, LEFT, RIGHT)
    )


def propagate(options, queue, trail):
    """Remove shapes that clash with a neighbour until nothing changes.

    Returns False if some tile is left with no possible shape. Every change
    is recorded in `trail` so it can be undone.
    """
    while queue:
        cell = queue.pop()
        keep = {s for s in options[cell] if fits(options, cell, s)}
        if keep != options[cell]:
            trail.append((cell, options[cell]))
            options[cell] = keep
            if not keep:
                return False
            queue += neighbours(options, cell)
    return True


def deduce(grid):
    """Work out which shapes each trace can be: {(row, column): set of shapes}.

    Every trace connects in exactly two directions, and a connection must be
    matched by the neighbouring tile connecting back. Each damaged tile ('.')
    starts with all six shapes possible; shapes that conflict with a neighbour
    are removed, over and over, until nothing changes.
    """
    options = {
        (r, c): set(BASE_TIME) if tile == "." else {tile}
        for r, row in enumerate(grid)
        for c, tile in enumerate(row)
        if tile != "#"
    }
    if not propagate(options, list(options), []):
        raise ValueError("The board has no valid repair")
    return options


def print_time(options):
    """Microseconds to print every tile whose shape is known.

    Position factor = 1 + (tiles above) + 1000 * (tiles to the left).
    Obstructions and still-uncertain tiles aren't printed.
    """
    return sum(
        BASE_TIME[shape] * (1 + r + 1000 * c)
        for (r, c), shapes in options.items()
        if len(shapes) == 1
        for shape in shapes
    )


def patches(options):
    """Groups of touching tiles whose shape is still uncertain."""
    uncertain = {p for p, s in options.items() if len(s) > 1}
    groups = []
    while uncertain:
        stack = [min(uncertain)]
        group = set(stack)
        while stack:
            for n in neighbours(options, stack.pop()):
                if n in uncertain and n not in group:
                    group.add(n)
                    stack.append(n)
        uncertain -= group
        groups.append(group)
    return groups


def repairs(options, patch):
    """Every way to fill one patch so each tile matches its neighbours."""
    open_cells = [p for p in patch if len(options[p]) > 1]
    if not open_cells:
        yield {p: options[p] for p in patch}
        return
    cell = min(open_cells, key=lambda p: len(options[p]))
    for shape in sorted(options[cell]):
        trail = [(cell, options[cell])]
        options[cell] = {shape}
        if propagate(options, neighbours(options, cell), trail):
            yield from repairs(options, patch)
        for where, before in reversed(trail):
            options[where] = before


def single_loop(options):
    """Settle every uncertain tile so all traces form one closed loop.

    Patches of uncertain tiles are only ever bordered by settled tiles, so
    each patch can be repaired independently of the others; the only thing
    tying them together is the loop. The search picks a repair for each patch
    in turn and tracks which tiles are joined (union-find with undo). Joining
    two tiles that are already connected closes a loop, which is only allowed
    if that loop includes every tile on the board.
    """
    choices = [list(repairs(options, patch)) for patch in patches(options)]
    parent = {cell: cell for cell in options}
    size = dict.fromkeys(options, 1)
    history = []  # merges, so they can be undone
    placed = set()

    def root(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    def join(a, b):
        """Connect two tiles; False if that closes a loop that isn't everything."""
        a, b = sorted((root(a), root(b)), key=lambda cell: size[cell])
        if a == b:
            return size[a] == len(options)
        parent[a] = b
        size[b] += size[a]
        history.append(a)
        return True

    def place(tiles):
        """Put tiles on the board, joining each to the placed tiles it connects to."""
        for (r, c), (shape,) in tiles.items():
            placed.add((r, c))
            for dr, dc in SHAPES[shape]:
                if (r + dr, c + dc) in placed and not join((r, c), (r + dr, c + dc)):
                    return False
        return True

    def search(i):
        if i == len(choices):
            return True
        mark = len(history)
        for repair in choices[i]:
            if place(repair) and search(i + 1):
                options.update(repair)
                return True
            placed.difference_update(repair)
            while len(history) > mark:  # undo the merges
                child = history.pop()
                size[parent[child]] -= size[child]
                parent[child] = child
        return False

    settled = {cell: s for cell, s in options.items() if len(s) == 1}
    if not place(settled):
        raise ValueError("The settled traces already form a separate loop")
    if not search(0):
        raise ValueError("No repair makes a single loop")


grid = Path(__file__).with_name("input").read_text().split()
options = deduce(grid)

damaged = sum(row.count(".") for row in grid)
uncertain = sum(len(shapes) > 1 for shapes in options.values())
print(f"Grid {len(grid)}x{len(grid[0])}: {damaged - uncertain} of {damaged} damaged traces deduced")
print(f"Part 1 - print time: {print_time(options)} microseconds")

# Part 2: every tile filled in, all traces forming one closed loop.
single_loop(options)
print(f"Part 2 - single loop through all {len(options)} traces, "
      f"print time: {print_time(options)} microseconds")
