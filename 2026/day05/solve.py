import re
from pathlib import Path


def make_button(label):
    """Turn a button label like '*9' or '1->9' into a function on the display."""
    if label == "oct":
        return lambda v: int(oct(v)[2:])
    if label == "bksp":
        return lambda v: v // 10
    if label.startswith("*"):
        a = int(label[1:])
        return lambda v: v * a
    if label.startswith("/"):
        a = int(label[1:])
        return lambda v: v // a
    if "->" in label:
        a, b = label.split("->")
        return lambda v: int(str(v).replace(a, b))
    a = int(label)
    return lambda v: a if v == 0 else int(f"{v}{a}")


def reachable(buttons, presses=None, limit=None):
    """Every value reachable from 0.

    presses: at most this many button presses (None = as many as you like).
    limit:   largest value the screen can show; a press that would exceed it
             does nothing.
    """
    seen = {0}
    frontier = {0}
    count = 0
    while frontier and (presses is None or count < presses):
        next_values = set()
        for v in frontier:
            for press in buttons:
                result = press(v)
                if limit is not None and result > limit:
                    result = v
                next_values.add(result)
        frontier = next_values - seen
        seen |= frontier
        count += 1
    return seen


# Examples from the puzzle text.
assert make_button("3")(make_button("3")(0)) == 33
assert make_button("*11")(0) == 0 and make_button("*11")(123) == 1353
assert make_button("/7")(118) == 16 and make_button("/7")(16) == 2
assert make_button("1->8")(101) == 808 and make_button("0->8")(0) == 8
assert make_button("oct")(123) == 173 and make_button("oct")(173) == 255
assert make_button("bksp")(26) == 2 and make_button("bksp")(2) == 0 and make_button("bksp")(0) == 0

input_path = Path(__file__).with_name("input")
labels = re.findall(r"\[([^\]]+)\]", input_path.read_text())
buttons = [make_button(label) for label in labels]

print(f"Buttons: {' '.join(f'[{label}]' for label in labels)}")

values = reachable(buttons, presses=3)
print(f"Part 1 - at most three presses: {len(values)} values, sum {sum(values)}")

# Part 2: unlimited presses on a four-digit screen.
assert make_button("*2")(4096) == 8192
assert reachable([make_button("*2"), make_button("1")], limit=9999) >= {4096, 8192}
values = reachable(buttons, limit=9999)
print(f"Part 2 - four-digit screen: {len(values)} values, sum {sum(values)}")
