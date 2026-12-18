"""Verify MANIFEST.sha256, replay all 69 finite cells, and check TABLES.md and paper.tex Table 2."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
REPLAY_DIR = ROOT / "replay"

REQUIRED_FILES = {
    "AGENTS.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "LICENSE",
    "README.md",
    "TABLES.md",
    "VERIFICATION-RECORD.md",
    "changes.md",
    "check_packet.py",
    "claims.json",
    "paper.tex",
    "replay/compare.py",
    "replay/domain.tsv",
    "replay/formats.py",
    "replay/reference-cells.tsv",
    "replay/reference-witnesses.jsonl.gz",
    "replay/run.py",
    "replay/search.py",
    "replay/source-rows.tsv",
    "replay/validation.py",
}


def require(cond, message):
    if not cond:
        raise ValueError(message)


def check_manifest():
    lines = (ROOT / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    entries = {}
    for line in lines:
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match is not None, f"MANIFEST.sha256: malformed line {line!r}")
        digest, rel = match.groups()
        require(rel not in entries, f"MANIFEST.sha256: duplicate path {rel!r}")
        require(rel in REQUIRED_FILES, f"MANIFEST.sha256: unregistered path {rel!r}")
        entries[rel] = digest
    missing = REQUIRED_FILES - entries.keys()
    require(not missing, f"MANIFEST.sha256: missing {sorted(missing)!r}")
    for rel, expected in sorted(entries.items()):
        actual = sha256((ROOT / rel).read_bytes()).hexdigest()
        require(actual == expected, f"MANIFEST.sha256: SHA-256 mismatch for {rel}")


def strip_tex(cell):
    s = cell.strip()
    if s.startswith("\\texttt{") and s.endswith("}"):
        s = s[len("\\texttt{") : -1]
    if s.startswith("$") and s.endswith("$"):
        s = s[1:-1]
    return s.strip()


def read_reference_cells():
    lines = (REPLAY_DIR / "reference-cells.tsv").read_text(encoding="utf-8").splitlines()
    require(len(lines) >= 2, "reference-cells.tsv: empty")
    header = lines[0].split("\t")
    require(
        header == ["source", "d", "f", "b", "rank", "endpoint", "words", "sequences", "procedures"],
        f"reference-cells.tsv: unexpected header {header!r}",
    )
    table = {}
    for line in lines[1:]:
        parts = line.split("\t")
        require(len(parts) == 9, f"reference-cells.tsv: invalid row {line!r}")
        source = parts[0]
        nums = tuple(int(x) for x in parts[1:])
        key = (source, nums[0], nums[1], nums[2], nums[3])
        require(key not in table, f"reference-cells.tsv: duplicate key {key!r}")
        table[key] = nums[4:]
    return table


def check_paper_sample_table(ref_cells):
    lines = (ROOT / "paper.tex").read_text(encoding="utf-8").splitlines()
    start, end = "% BEGIN_SAMPLE_TABLE", "% END_SAMPLE_TABLE"
    require(
        lines.count(start) == 1 and lines.count(end) == 1,
        "paper.tex: missing or duplicate sample table markers",
    )
    block = [s.strip() for s in lines[lines.index(start) + 1 : lines.index(end)]]
    require("\\midrule" in block and "\\bottomrule" in block, "paper.tex: malformed sample table")
    rows = block[block.index("\\midrule") + 1 : block.index("\\bottomrule")]
    require(len(rows) == 16, f"paper.tex: expected 16 sample rows, got {len(rows)}")
    seen = set()
    for line in rows:
        require(line.endswith("\\\\"), f"paper.tex: row missing \\\\: {line!r}")
        cols = [c.strip() for c in line[:-2].split("&")]
        require(len(cols) == 8, f"paper.tex: expected 8 columns, got {len(cols)}")
        source = strip_tex(cols[1])
        coord = strip_tex(cols[2])
        m = re.fullmatch(r"\(([0-9]+),([0-9]+),([0-9]+)\)", coord)
        require(m is not None, f"paper.tex: invalid coordinate {cols[2]!r}")
        d, f, b = (int(x) for x in m.groups())
        rank, endpoint, words, seqs, hists = (int(strip_tex(c)) for c in cols[3:])
        key = (source, d, f, b, rank)
        require(key not in seen, f"paper.tex: duplicate row {key!r}")
        seen.add(key)
        require(key in ref_cells, f"paper.tex: unregistered cell {key!r}")
        require(
            ref_cells[key] == (endpoint, words, seqs, hists),
            f"paper.tex: row {key!r} mismatch: paper={(endpoint, words, seqs, hists)} ref={ref_cells[key]}",
        )


def check_replay():
    python = [sys.executable, "-B", *(["-O"] * sys.flags.optimize)]
    with tempfile.TemporaryDirectory(prefix="addition-chain-replay-") as tmp:
        out = Path(tmp) / "out"
        r1 = subprocess.run([*python, str(REPLAY_DIR / "run.py"), str(out)], text=True, capture_output=True)
        require(r1.returncode == 0, f"replay/run.py failed: {r1.stderr.strip()}")
        r2 = subprocess.run([*python, str(REPLAY_DIR / "compare.py"), str(out)], text=True, capture_output=True)
        require(r2.returncode == 0, f"replay/compare.py failed: {r2.stderr.strip()}")
        summary = r2.stdout.strip().splitlines()[-1]
        require(summary == "138 ranks, 1681 parent histories matched", f"unexpected compare summary: {summary!r}")


def check():
    check_manifest()
    ref_cells = read_reference_cells()
    check_paper_sample_table(ref_cells)
    check_replay()
    print("PASS: 138 ranks, 1681 parent histories, manifest and paper.tex Table 2 matched")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, TypeError) as exc:
        print(f"REJECT {exc}", file=sys.stderr)
        sys.exit(1)
