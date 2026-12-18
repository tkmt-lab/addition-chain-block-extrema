"""Machine-readable and printed forms of the addition-chain tables."""
import csv
import gzip
import io
import json
from itertools import groupby

COLUMNS = ("source", "d", "f", "b", "rank", "endpoint", "words", "sequences", "procedures")
DOMAINS = {
    "t4-to-8": "原表 high。2 ≤ b ≤ 4、b ≤ d ≤ 5、4 ≤ t ≤ 8。",
    "t0-to-3": "原表 excess。d = b = 2、0 ≤ t ≤ 3。",
    "t-minus-1": "原表 deficit。b ∈ {2, 3}、d ∈ {b, b + 1}、t = −1。",
    "t-minus-2": "原表 short。b ∈ {2, 3}、d ∈ {b, b + 1}、t = −2。",
    "f-b0-to-1": "原表 sparse。b ∈ {2, 3}、b ≤ d ≤ b + 2、f ∈ {b, b + 1}。",
}


def order(record):
    return (tuple(DOMAINS).index(record[0]), *record[1:])


def cells_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(sorted(rows, key=order))
    return stream.getvalue().encode("utf-8")


def witness_bytes(records):
    stream = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=stream, mode="wb", compresslevel=9, mtime=0) as compressed:
        for row in sorted(records, key=order):
            compressed.write((json.dumps(row, separators=(",", ":")) + "\n").encode("ascii"))
    return stream.getvalue()


def table_bytes(rows):
    lines = [
        "# 非倍増区間数を固定した加算鎖の上位二終点",
        "",
        "初項を1とする狭義増加の加算鎖を考える。各手では既出の二項を選び、その和を次項とする。"
        "同じ項を二度選んでよい。直前項の倍増を D、その他の手を A と記す。"
        "d は D の数、f は A の数、b は A の極大連続区間の数、t = f − 2b である。",
        "",
        "各セルで異なる終点を降順に並べる。各順位について、完全な D/A 語の数、"
        "初項から終点までの異なる値列の数、全手の非順序親対を指定した手順の数を示す。"
        "複数の表に属するセルは各表に掲載する。",
    ]
    for source, section in groupby(sorted(rows, key=order), key=lambda row: row[0]):
        lines.extend(["", "## " + source, "", DOMAINS[source], "",
                      "| d | f | b | 順位 | 終点 | 語数 | 値列数 | 手順数 |",
                      "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
        lines.extend("| " + " | ".join(map(str, row[1:])) + " |" for row in section)
    return ("\n".join(lines) + "\n").encode("utf-8")
