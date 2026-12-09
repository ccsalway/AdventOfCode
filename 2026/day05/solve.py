import re
from math import inf
from pathlib import Path


def make_button(label):
    """Turn a button label like '*9' or '1->9' into a function on the display."""
    if label == "oct":
        return lambda v: int(f"{v:o}")
    if label == "bksp":
        return lambda v: v // 10
    if label[0] == "*":
        return lambda v: v * int(label[1:])
    if label[0] == "/":
        return lambda v: v // int(label[1:])
    if "->" in label:
        a, b = label.split("->")
        return lambda v: int(str(v).replace(a, b))
    return lambda v: int(f"{v}{label}")  # a digit: typed onto the end


def reachable(buttons, presses=inf, limit=inf):
    """Every value reachable from 0 in at most `presses` button presses.

    limit: largest value the screen can show; a press that would exceed it
           does nothing.
    """
    seen = frontier = {0}
    while frontier and presses:
        frontier = {r for v in frontier for press in buttons if (r := press(v)) <= limit} - seen
        seen = seen | frontier
        presses -= 1
    return seen


labels = re.findall(r"\[([^\]]+)\]", Path(__file__).with_name("input").read_text())
buttons = [make_button(label) for label in labels]

print(f"Buttons: {' '.join(f'[{label}]' for label in labels)}")

values = reachable(buttons, presses=3)
print(f"Part 1 - at most three presses: {len(values)} values, sum {sum(values)}")

# Part 2: unlimited presses on a four-digit screen.
values = reachable(buttons, limit=9999)
print(f"Part 2 - four-digit screen: {len(values)} values, sum {sum(values)}")
