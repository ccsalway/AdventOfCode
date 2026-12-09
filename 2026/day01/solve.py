from collections import Counter
from pathlib import Path


def product_of(label, entries):
    if len(entries) < 3:
        raise ValueError("The IDs file must contain at least three distinct IDs.")

    print(label)
    product = 1
    for id_value, frequency in entries:
        print(f"  ID {id_value}: {frequency} occurrences")
        product *= id_value
    print(f"  Product: {product}")


ids_path = Path(__file__).with_name("input")
with ids_path.open() as ids_file:
    counts = Counter(int(line.strip()) for line in ids_file if line.strip())

# Part 1: the three most frequent IDs.
product_of("Part 1 - most common:", counts.most_common(3))

# Part 2: the three least frequent IDs.
product_of("Part 2 - least common:", sorted(counts.items(), key=lambda item: item[1])[:3])
