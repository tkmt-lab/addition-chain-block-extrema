"""Compare the printed tables, the tabulated counts and the full parent histories."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
import zlib

from formats import COLUMNS as FIELDS, DOMAINS
from validation import numeric_row, read_domain, tsv_records, validate_layers, validate_witnesses

HEADINGS = ("d", "f", "b", "順位", "終点", "語数", "値列数", "手順数")


def read_cells(path, label=None):
    label = label or path.name
    return validate_layers(tsv_records(path, FIELDS, label), label)


TABLE_START = b'\n\n<a id="finite-table-section-start"></a>\n\n'
TABLE_END = b'\n\n<a id="bibliographic-section-start"></a>\n\n'


def paper_tables(data):
    if data.count(TABLE_START) != 1 or data.count(TABLE_END) != 1:
        raise ValueError("PAPER.md: expected one pair of finite-table section boundaries")
    tail = data.split(TABLE_START, 1)[1]
    tables, end, _ = tail.partition(TABLE_END)
    if not end or not tables.strip():
        raise ValueError("PAPER.md: missing or empty finite tables")
    return tables


def table_fields(line, where):
    # Remove exactly one delimiter at each end. Adjacent delimiters then leave
    # the empty field visible, including at the start or end of the row.
    if not line.startswith("|") or not line.endswith("|"):
        raise ValueError(f"{where}: missing outer table delimiter")
    fields = tuple(field.strip() for field in line[1:-1].split("|"))
    if len(fields) != len(HEADINGS) or not all(fields):
        raise ValueError(f"{where}: expected eight nonempty table fields, found {fields!r}")
    return fields


def section_rows(source, lines, filename):
    indices = [i for i, (_, line) in enumerate(lines) if "|" in line]
    if not indices:
        raise ValueError(f"{filename}: missing table in section {source!r}")
    first, last = indices[0], indices[-1]
    if last - first < 2:
        raise ValueError(f"{filename}: missing heading, separator or data in section {source!r}")
    # A blank or prose line between pipe rows breaks the displayed table.
    for offset, (number, line) in enumerate(lines[first:last + 1]):
        where = f"{filename}, line {number}, section {source!r}"
        fields = table_fields(line, where)
        if offset == 0:
            if fields != HEADINGS:
                raise ValueError(f"{where}: incorrect table column headings")
        elif offset == 1:
            if not all(re.fullmatch(r":?-{3,}:?", field) for field in fields):
                raise ValueError(f"{where}: invalid table separator")
        else:
            yield numeric_row((source, *fields), FIELDS, where)


def read_tables(data, filename, *, embedded=False):
    first_line = 1
    if embedded:
        tables = paper_tables(data)
        begin = data.index(TABLE_START) + len(TABLE_START)
        first_line += data.count(b"\n", 0, begin)
        data = tables
    sections = {}
    source = None
    for n, line in enumerate(data.decode("utf-8").splitlines(), first_line):
        if line.startswith("## "):
            source = line.removeprefix("## ").strip()
            if source not in DOMAINS:
                raise ValueError(f"{filename}, line {n}: unregistered source {source!r}")
            if source in sections:
                raise ValueError(f"{filename}, line {n}: duplicate section {source!r}")
            sections[source] = []
        elif source is not None:
            sections[source].append((n, line))
        elif "|" in line:
            raise ValueError(f"{filename}, line {n}: table row outside registered sections")
    for required in DOMAINS:
        if required not in sections:
            raise ValueError(f"{filename}: missing registered section {required!r}")
    rows = (row for source, lines in sections.items()
            for row in section_rows(source, lines, filename))
    return validate_layers(rows, filename)


def read_witnesses(path, label=None):
    label = label or path.name
    def records():
        try:
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                for number, line in enumerate(stream, 1):
                    try:
                        row = json.loads(line)
                    except (ValueError, RecursionError) as exc:
                        raise ValueError(f"{label}, line {number}: invalid witness JSON") from exc
                    if type(row) is not list:
                        raise ValueError(f"{label}, line {number}: witness must be a JSON array")
                    yield row
        except (OSError, EOFError, UnicodeError, zlib.error) as exc:
            raise ValueError(f"{label}: cannot read gzip UTF-8 data: {exc}") from exc

    return validate_witnesses(records(), label)


def witness_counts(records):
    words = defaultdict(set)
    sequences = defaultdict(set)
    procedures = Counter()
    for record, n in records.items():
        key = record[:6]
        words[key].add(record[6])
        sequences[key].add(record[7])
        procedures[key] += n
    return Counter(
        (*key, len(words[key]), len(sequences[key]), count)
        for key, count in procedures.items()
    )


def match_rows(expected, actual, label):
    a = {row[:5]: row[5:] for row in expected}
    b = {row[:5]: row[5:] for row in actual}
    if a.keys() != b.keys():
        raise ValueError(f"{label}: missing {sorted(a.keys() - b.keys())}, extra {sorted(b.keys() - a.keys())}")
    for key in sorted(a):
        for name, want, got in zip(FIELDS[5:], a[key], b[key]):
            if want != got:
                raise ValueError(f"{label}: {key!r} {name}: expected {want}, actual {got}")


def match_histories(expected, actual):
    if expected != actual:
        missing, extra = expected - actual, actual - expected
        raise ValueError("OUT/witnesses.jsonl.gz: differing histories, "
                         f"missing={sum(missing.values())}, extra={sum(extra.values())}, "
                         f"first expected={next(iter(missing), None)!r}, "
                         f"first actual={next(iter(extra), None)!r}")


def compare(dist, out):
    replay = dist / "replay"
    read_domain(replay / "domain.tsv")
    ref = read_cells(replay / "reference-cells.tsv")
    tables_to_check = [("TABLES.md", (dist / "TABLES.md").read_bytes()),
                       ("OUT/tables.md", (out / "tables.md").read_bytes())]
    if (dist / "PAPER.md").is_file():
        tables_to_check.insert(1, ("PAPER.md", (dist / "PAPER.md").read_bytes()))
    for name, data in tables_to_check:
        match_rows(ref, read_tables(data, name, embedded=name == "PAPER.md"), name)
    cells = read_cells(out / "cells.tsv", "OUT/cells.tsv")
    match_rows(ref, cells, "OUT/cells.tsv")
    parent_records = read_witnesses(replay / "reference-witnesses.jsonl.gz")
    measured = read_witnesses(out / "witnesses.jsonl.gz", "OUT/witnesses.jsonl.gz")
    match_rows(ref, witness_counts(parent_records), "reference-witnesses.jsonl.gz")
    match_rows(cells, witness_counts(measured), "OUT/witnesses.jsonl.gz")
    match_histories(parent_records, measured)
    print(f"{len(ref)} ranks, {sum(measured.values())} parent histories matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        compare(Path(__file__).resolve().parents[1], args.out)
    except (OSError, ValueError, csv.Error, EOFError) as exc:
        parser.exit(1, f"{exc}\n")
