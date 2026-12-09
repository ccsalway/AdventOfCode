from collections import Counter
from math import prod
from pathlib import Path


def report(label, entries):
    print(label)
    for id_value, frequency in entries:
        print(f"  ID {id_value}: {frequency} occurrences")
    print(f"  Product: {prod(id_value for id_value, _ in entries)}")


counts = Counter(map(int, Path(__file__).with_name("input").read_text().split()))

report("Part 1 - most common:", counts.most_common(3))
report("Part 2 - least common:", sorted(counts.items(), key=lambda item: item[1])[:3])
