"""Regenerate the finite tables and parent histories from the supplied domain."""
import argparse
import csv
from functools import lru_cache
from itertools import groupby
from pathlib import Path

from formats import cells_bytes, table_bytes, witness_bytes
from search import search
from validation import read_domain


def enumerate_domain(cells):
    rows, records = [], []
    # A coordinate may occur in more than one printed table.
    cached = lru_cache(None)(search)
    for source, d, f, b in cells:
        cell = (source, d, f, b)
        for (rank, endpoint), group in groupby(cached(d, f, b), key=lambda item: item[:2]):
            histories = list(group)
            rows.append((*cell, rank, endpoint, len({h[2] for h in histories}),
                         len({h[3] for h in histories}), len(histories)))
            records.extend((*cell, *h) for h in histories)
    return rows, records


def run(out, domain):
    if out.is_symlink() or (out.exists() and (not out.is_dir() or any(out.iterdir()))):
        raise ValueError("OUT: expected an empty directory")
    cells = read_domain(domain)
    rows, records = enumerate_domain(cells)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cells.tsv").write_bytes(cells_bytes(rows))
    (out / "witnesses.jsonl.gz").write_bytes(witness_bytes(records))
    (out / "tables.md").write_bytes(table_bytes(rows))
    return len(rows), len(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        ranks, procedures = run(args.out, Path(__file__).with_name("domain.tsv"))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"{ranks} ranks, {procedures} parent histories")
