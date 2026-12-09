from pathlib import Path


def count_squares(grid):
    """Count axis-aligned squares (side >= 1) whose four corners are all trees."""
    trees = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"}
    rows = {}
    for r, c in trees:
        rows.setdefault(r, []).append(c)

    total = 0
    for r, cols in rows.items():
        cols.sort()
        # Each pair of trees in a row is the top edge of exactly one square below it.
        for i, c1 in enumerate(cols):
            for c2 in cols[i + 1:]:
                side = c2 - c1
                if (r + side, c1) in trees and (r + side, c2) in trees:
                    total += 1
    return total


def count_any_squares(grid):
    """Count squares at any rotation whose four corners are all trees."""
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)

    total = 0
    # Treat each ordered pair (p, q) as a directed edge and rotate it 90° to
    # find the other two corners. Every square has four edges going the same
    # way round, so each square is found exactly four times.
    for pr, pc in trees:
        for qr, qc in trees:
            if (pr, pc) == (qr, qc):
                continue
            dr, dc = qr - pr, qc - pc
            if (qr - dc, qc + dr) in tree_set and (pr - dc, pc + dr) in tree_set:
                total += 1
    return total // 4


assert count_squares(["##", "##"]) == 1
assert count_squares(["###", "###", "###"]) == 5  # four 1x1 squares + one 2x2

EXAMPLES = [
    ["#...#", ".....", ".....", ".....", "#...#"],
    [".#...", "....#", ".....", "#....", "...#."],
    ["..#..", ".....", "#...#", ".....", "..#.."],
    ["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."],
]
for example in EXAMPLES:
    assert count_any_squares(example) == 1, example
assert count_any_squares(["###", "###", "###"]) == 6  # five aligned + one tilted

input_path = Path(__file__).with_name("input")
grid = input_path.read_text().split()

print(f"Part 1 - grid-aligned squares: {count_squares(grid)}")
print(f"Part 2 - squares at any rotation: {count_any_squares(grid)}")
