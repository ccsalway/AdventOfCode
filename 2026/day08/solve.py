import re
from math import isqrt
from pathlib import Path


def extend(seed, min_length):
    """Run the extension steps until the string has at least min_length letters.

    Step N copies the N letters starting at the Nth letter (1-based), reversed,
    onto the end. Letters are only ever appended, so once a position exists
    it never changes, and stopping early is safe.
    """
    letters = list(seed)
    step = 1
    while len(letters) < min_length:
        chunk = letters[step - 1 : 2 * step - 1]
        if len(chunk) < step:
            raise ValueError(f"String too short for step {step}")
        letters.extend(reversed(chunk))
        step += 1
    return "".join(letters)


def letter_at(seed, position):
    """Letter at a 1-based position of the extended string, without building it.

    After N steps the string has len(seed) + N(N+1)/2 letters. A position past
    the seed was written by some step N as the reversed copy of the letters at
    (0-based) N-1 .. 2N-2, so it maps back to an earlier position; repeat until
    the position falls inside the seed.
    """
    p = position - 1  # 0-based
    s = len(seed)
    while p >= s:
        # Largest step count k with s + k(k+1)/2 <= p: the letter comes from step k+1.
        k = (isqrt(8 * (p - s) + 1) - 1) // 2
        step = k + 1
        offset = p - (s + k * (k + 1) // 2)  # 0 .. step-1 within that step's copy
        p = (2 * step - 2) - offset
    return seed[p]


def password(seed, start, length):
    """`length` letters starting at 1-based position `start`."""
    return "".join(letter_at(seed, start + i) for i in range(length))


# Step 1 copies "a"; step 2 copies "bc" as "cb"; step 3 copies "cda" as "adc".
assert extend("abcd", 5) == "abcda"
assert extend("abcd", 7) == "abcdacb"
assert extend("abcd", 10) == "abcdacbadc"

text = Path(__file__).with_name("input").read_text()
seed = re.search(r"Seed:\s*(\S+)", text)[1]
start = int(re.search(r"Password start:\s*(\d+)", text)[1])
length = int(re.search(r"Password length:\s*(\d+)", text)[1])

# The shortcut must agree with actually building the string.
built = extend(seed, 5000)
assert all(letter_at(seed, i + 1) == built[i] for i in range(len(built)))
assert password(seed, start, length) == built[start - 1 : start - 1 + length]

print(f"Part 1 - password: {password(seed, start, length)}")

# Part 2: the password starts much further along.
far_start = start + 100_000_000_000_000
print(f"Part 2 - password from position {far_start}: {password(seed, far_start, length)}")
