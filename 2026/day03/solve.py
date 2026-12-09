from pathlib import Path


def count_squares(grid):
    """Count squares whose four corners are all trees: (grid-aligned, any rotation).

    Treat each ordered pair of trees (p, q) as a directed edge and rotate it
    90° to find the other two corners. Every square has four edges going the
    same way round, so each square is found exactly four times - and exactly
    one of those four edges runs left to right if the square is grid-aligned.
    """
    trees = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"}
    aligned = found = 0
    for pr, pc in trees:
        for qr, qc in trees:
            dr, dc = qr - pr, qc - pc
            if (pr - dc, pc + dr) in trees and (qr - dc, qc + dr) in trees and (dr or dc):
                found += 1
                aligned += dr == 0 and dc > 0
    return aligned, found // 4


aligned, rotated = count_squares(Path(__file__).with_name("input").read_text().split())

print(f"Part 1 - grid-aligned squares: {aligned}")
print(f"Part 2 - squares at any rotation: {rotated}")
