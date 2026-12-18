"""Validate each published cell, its two layers and every recorded parent pair."""
from collections import Counter
import csv
from itertools import combinations_with_replacement
from math import comb, prod
import re

from formats import COLUMNS, DOMAINS


# The publication windows are specified independently of the recorded endpoints.
# Keep the source in each key, including coordinates shared by two sections.
def in_window(source, d, f, b):
    t = f - 2*b
    if source == "t4-to-8":
        return 2 <= b <= 4 and b <= d <= 5 and 4 <= t <= 8
    if source == "t0-to-3":
        return d == b == 2 and 0 <= t <= 3
    if source in ("t-minus-1", "t-minus-2"):
        return b in (2, 3) and b <= d <= b + 1 and t == {"t-minus-1": -1, "t-minus-2": -2}[source]
    return source == "f-b0-to-1" and b in (2, 3) and b <= d <= b+2 and f in (b, b+1)


CELLS = frozenset((source, d, f, b) for source in DOMAINS
                  for b in range(2, 5) for d in range(b, 6) for f in range(b, 17)
                  if in_window(source, d, f, b))
LAYERS = frozenset((*cell, rank) for cell in CELLS for rank in (1, 2))


def numeric_row(row, columns, where):
    if len(row) != len(columns):
        raise ValueError(f"{where}: expected {len(columns)} columns, found {len(row)}")
    for name, value in zip(columns[1:], row[1:]):
        if re.fullmatch(r"-?[0-9]+", value) is None:
            raise ValueError(f"{where}: invalid integer for {name}: {value!r}")
    return (row[0], *map(int, row[1:]))


def tsv_records(path, columns, label):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        if tuple(next(reader, ())) != columns:
            raise ValueError(f"{label}: incorrect column headings")
        for row in reader:
            yield numeric_row(row, columns, f"{label}, line {reader.line_num}")


def check_cell(cell, where):
    source = cell[0]
    if type(source) is not str or source not in DOMAINS:
        raise ValueError(f"{where}: unregistered source {source!r}")
    if any(type(x) is not int for x in cell[1:]) or cell not in CELLS:
        raise ValueError(f"{where}: unregistered cell {cell!r}")


def require_coverage(actual, required, label, empty, missing):
    if not actual:
        raise ValueError(f"{label}: empty {empty}; expected {len(required)} registered keys")
    absent = required.difference(actual)
    if absent:
        raise ValueError(f"{label}: missing {missing} {min(absent)!r} ({len(absent)} missing)")


def read_domain(path):
    cells = {}
    for cell in tsv_records(path, COLUMNS[:4], path.name):
        check_cell(cell, path.name)
        if cell in cells:
            raise ValueError(f"{path.name}: duplicate cell {cell!r}")
        cells[cell] = None
    require_coverage(cells, CELLS, path.name, "domain", "registered cell")
    return tuple(cells)


def check_layer(row, where):
    cell = tuple(row[:4])
    check_cell(cell, where)
    rank, endpoint = row[4:6]
    if type(rank) is not int or rank not in (1, 2):
        raise ValueError(f"{where}: invalid rank {rank!r} for {cell!r}")
    steps = cell[1] + cell[2]
    if type(endpoint) is not int or not steps < endpoint <= 2**steps:
        raise ValueError(f"{where}: invalid endpoint {endpoint!r} for {(*cell, rank)!r}")


def check_order(endpoints, label):
    for cell in sorted(CELLS):
        first, second = (endpoints[(*cell, rank)] for rank in (1, 2))
        if first <= second:
            raise ValueError(f"{label}: distinct ranks out of order for {cell!r}: {first}, {second}")


def validate_layers(rows, label):
    records = Counter()
    endpoints = {}
    for record in rows:
        if not isinstance(record, (list, tuple)) or len(record) != 9:
            raise ValueError(f"{label}: expected nine fields in layer")
        row = tuple(record)
        check_layer(row, label)
        key = row[:5]
        if key in endpoints:
            raise ValueError(f"{label}: duplicate layer {key!r}")
        counts = row[6:]
        if any(type(x) is not int for x in counts) or not 0 < counts[0] <= counts[1] <= counts[2]:
            raise ValueError(f"{label}: invalid counts {counts!r} for {key!r}, "
                             "expected 0 < words <= sequences <= procedures")
        _, d, f, _, _ = key
        steps = d + f
        # The word chooses d doubling positions. Step k has k(k+1)/2 parent pairs.
        if counts[0] > comb(steps, d) or counts[2] > prod(k*(k+1)//2 for k in range(1, steps+1)):
            raise ValueError(f"{label}: invalid counts {counts!r} for {key!r}, exceed chain bounds")
        endpoints[key] = row[5]
        records[row] += 1
    require_coverage(endpoints, LAYERS, label, "layers", "registered layer")
    check_order(endpoints, label)
    return records


def check_witness(row, where):
    if not isinstance(row, (list, tuple)) or len(row) != 9:
        raise ValueError(f"{where}: expected nine fields in witness")
    check_layer(row, where)
    key = tuple(row[:6])
    _, d, f, b, _, endpoint = key
    word, values, parents = row[6:]
    steps = d + f
    if (type(word) is not str or len(word) != steps or word.count("D") != d
            or word.count("A") != f or len(re.findall("A+", word)) != b):
        raise ValueError(f"{where}: invalid word {word!r} for {key!r}")
    if not isinstance(values, (list, tuple)) or len(values) != steps + 1:
        raise ValueError(f"{where}: expected {steps + 1} entries in values for {key!r}")
    for k, value in enumerate(values):
        if type(value) is not int:
            raise ValueError(f"{where}: values[{k}] for {key!r}: expected integer, observed {value!r}")
    if values[0] != 1 or values[-1] != endpoint:
        raise ValueError(f"{where}: invalid values for {key!r}, expected a chain from 1 to {endpoint}")
    if not isinstance(parents, (list, tuple)) or len(parents) != steps:
        raise ValueError(f"{where}: expected {steps} parent pairs for {key!r}")
    for k, pair in enumerate(parents, 1):
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or any(type(x) is not int for x in pair) or not 0 <= pair[0] <= pair[1] < k):
            raise ValueError(f"{where}: {key!r} step {k}: parent indices {pair!r} outside 0 <= i <= j < {k}")
        actual = values[pair[0]] + values[pair[1]]
        if actual != values[k]:
            raise ValueError(f"{where}: {key!r} step {k}: parent pair {tuple(pair)!r} "
                             f"gives {actual}, expected {values[k]}")
        if values[k] <= values[k-1]:
            raise ValueError(f"{where}: {key!r} step {k}: values must increase")
        letter = "D" if values[k] == 2*values[k-1] else "A"
        if word[k-1] != letter:
            raise ValueError(f"{where}: {key!r} step {k}: word has {word[k-1]}, expected {letter}")
    return (*key, word, tuple(values), tuple(map(tuple, parents)))


def history_count(values):
    """For fixed values every choice of a legal pair at each step can be combined."""
    count = 1
    for k, target in enumerate(values[1:], 1):
        count *= sum(values[i] + values[j] == target
                     for i, j in combinations_with_replacement(range(k), 2))
    return count


def validate_witnesses(rows, label):
    records = Counter()
    per_chain = Counter()
    endpoints = {}
    for n, row in enumerate(rows, 1):
        where = f"{label}, line {n}"
        witness = check_witness(row, where)
        if witness in records:
            raise ValueError(f"{where}: duplicate witness {witness!r}")
        layer = witness[:5]
        if endpoints.setdefault(layer, witness[5]) != witness[5]:
            raise ValueError(f"{where}: conflicting witness endpoints for {layer!r}")
        records[witness] += 1
        per_chain[witness[:-1]] += 1
    # Each observed history was checked and duplicates were rejected above.
    # Equal cardinality therefore gives equality with the full Cartesian product.
    for key, observed in per_chain.items():
        expected = history_count(key[-1])
        if observed != expected:
            raise ValueError(f"{label}: {key!r}: expected {expected} different parent histories, observed {observed}")
    require_coverage(endpoints, LAYERS, label, "witnesses", "witness layer")
    check_order(endpoints, label)
    return records
