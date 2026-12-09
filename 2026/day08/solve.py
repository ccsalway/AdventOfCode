import re
from math import isqrt
from pathlib import Path


def letter_at(seed, position):
    """Letter at a 1-based position of the extended string, without building it.

    Step N copies the N letters starting at the Nth letter (1-based), reversed,
    onto the end, so after N steps the string has len(seed) + N(N+1)/2 letters.
    A position past the seed was written by some step N as the reversed copy of
    the letters at (0-based) N-1 .. 2N-2, so it maps back to an earlier
    position; repeat until the position falls inside the seed.
    """
    p = position - 1  # 0-based
    s = len(seed)
    while p >= s:
        # Largest step count k with s + k(k+1)/2 <= p: the letter comes from step k+1.
        k = (isqrt(8 * (p - s) + 1) - 1) // 2
        offset = p - (s + k * (k + 1) // 2)  # 0 .. k within that step's copy
        p = 2 * k - offset
    return seed[p]


def password(seed, start, length):
    """`length` letters starting at 1-based position `start`."""
    return "".join(letter_at(seed, start + i) for i in range(length))


# Input lines, in order: "Seed: ...", "Password start: ...", "Password length: ...".
seed, start, length = re.findall(r":\s*(\S+)", Path(__file__).with_name("input").read_text())
start, length = int(start), int(length)

print(f"Part 1 - password: {password(seed, start, length)}")

# Part 2: the password starts much further along.
far_start = start + 100_000_000_000_000
print(f"Part 2 - password from position {far_start}: {password(seed, far_start, length)}")
