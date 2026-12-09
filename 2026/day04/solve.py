from pathlib import Path


def shortest_sequence(barcode):
    """Shortest instruction list that, repeated, can print the barcode.

    A '?' is unknown, so it may be any colour: a period works as long as the
    known colours at every position with the same remainder agree. Positions
    where any colour would do stay '?'.
    """
    for period in range(1, len(barcode) + 1):
        columns = (barcode[start::period] for start in range(period))
        if all(len(set(column) - {"?"}) <= 1 for column in columns):
            # Letters sort after '?', so max() is a column's known colour if it has one.
            return "".join(max(barcode[start::period]) for start in range(period))
    return ""  # only reached for an empty barcode


barcodes = Path(__file__).with_name("input").read_text().split()

total = sum(len(shortest_sequence(barcode)) for barcode in barcodes)
print(f"Part 1 - total fewest instructions: {total} ({len(barcodes)} barcodes)")

# Part 2: the whole file is one barcode; line breaks are not part of it.
barcode = "".join(barcodes)
sequence = shortest_sequence(barcode)
print(f"Part 2 - barcode length {len(barcode)}, shortest sequence length {len(sequence)}:")
print(sequence)
