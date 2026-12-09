from pathlib import Path


def fewest_instructions(barcode):
    """Shortest instruction list that, repeated, can print the barcode.

    A '?' is unknown, so it may be any colour: a period works as long as
    the known colours at every position with the same remainder agree.
    """
    for period in range(1, len(barcode) + 1):
        if all(
            len({ch for ch in barcode[start::period] if ch != "?"}) <= 1
            for start in range(period)
        ):
            return period
    return len(barcode)


assert fewest_instructions("rgbrgbrgbr") == 3
assert fewest_instructions("????") == 1
assert fewest_instructions("r?br?b") == 3
assert fewest_instructions("rg?") == 2  # "rg" -> "rgr", with ? as r

input_path = Path(__file__).with_name("input")
barcodes = input_path.read_text().split()

total = sum(fewest_instructions(barcode) for barcode in barcodes)
print(f"Part 1 - total fewest instructions: {total} ({len(barcodes)} barcodes)")


def shortest_sequence(barcode):
    """The shortest instruction list itself; '?' where any colour would do."""
    period = fewest_instructions(barcode)
    sequence = []
    for start in range(period):
        known = {ch for ch in barcode[start::period] if ch != "?"}
        sequence.append(known.pop() if known else "?")
    return "".join(sequence)


assert shortest_sequence("rgbrgbrgbr") == "rgb"
assert shortest_sequence("r?br?b?g") == "rgb"
assert shortest_sequence("r?????") == "r"

# Part 2: the whole file is one barcode; line breaks are not part of it.
barcode = "".join(barcodes)
sequence = shortest_sequence(barcode)
print(f"Part 2 - barcode length {len(barcode)}, shortest sequence length {len(sequence)}:")
print(sequence)
