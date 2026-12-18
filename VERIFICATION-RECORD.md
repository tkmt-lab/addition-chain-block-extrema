# Verification record

## Standalone exhaustive replay (bundled)

Running `python3 -B check_packet.py` and `python3 -OB check_packet.py` from the repository root performs:

1. SHA-256 verification of every tracked source, table, and reference witness file listed in `MANIFEST.sha256`.
2. From-scratch enumeration via `replay/run.py` into a clean temporary directory across all 69 registered `(source, d, f, b)` entries in `replay/domain.tsv` (63 distinct cells spanning all seven regimes `K0`, `K1`, `U`, `T1`, `T2`, `T3`, `H`).
3. Exact comparison via `replay/compare.py` verifying all 138 ranks, 1,681 parent histories, and 26,158 step parent pairs against `TABLES.md`, `replay/reference-cells.tsv`, and `replay/reference-witnesses.jsonl.gz`.
4. Verification that every row of Table 2 in `paper.tex` (`% BEGIN_SAMPLE_TABLE` .. `% END_SAMPLE_TABLE`) matches `replay/reference-cells.tsv`.

All scripts avoid bare `assert` statements so behavior under `python3 -B` and `python3 -OB` is identical.

## Independent blind verification summary

All five major regimes and the fixed-word deviation theorem underwent independent blind derivation followed by second-stage comparison against the theorem statements and finite tables:

| Target | Independent verification scope | Status |
|---|---|---|
| `K0` ($k=0$) | Global derivation of $M$, $\frac{8}{9}M$, unique deviation rule, and all 3 counts + finite comparison across 1,240 histories | Passed (Stage 2) |
| `K1` ($k=1$) | Global derivation of $M$, $\frac{14}{15}M$, adjacency and parent rule, and counts + exhaustive comparison across 20 cells ($d+f\le 12$, 2,213,640 parent histories) | Passed (Stage 2) |
| `U` ($2\le k\le b$) | Global derivation of $M$, $\frac{24}{25}M$, pure greediness, and counts + 23 cells (1,251 histories) + two $k=5$ cells $(8,13,8),(9,13,8)$ (3,360 histories) | Passed (Stage 2) |
| `T1`–`T3` ($t\in\{1,2,3\}$) | General greedy classification combined with Theorem 2; finite parent-history comparison at $d=b=2$ ($0\le t\le 3$) and $t=1, d=b=3$ | Analytic + finite replay |
| `H` ($t\ge 4$) | Global derivation of $M, S$, configurations, $t=4$ multiplicity, and parent uniqueness + 45 cells ($2\le b\le 4, b\le d\le 5, 4\le t\le 8$; 545 top + 909 runner-up sequences) | Passed (Stage 2) |
| Theorem 2 (`Q`) | Global $15X\le 14G(W)$ bound, both directions of equality on fixed parent histories, and prefix-preserving extensions + exhaustive check of all 511 words of length $0\text{--}8$ (337,838 parent histories; exact match on all 20 equality histories) | Passed (Stage 2) |

## Archived Lean 4.35.0 formalization record

- **Formally checked in Lean 4.35.0:**
  - Regime `H` ($d\ge b\ge 2$, $t\ge 4$, $f=2b+t$): existence and ranking of the top two distinct endpoints, characterization of all achieving words (including zero blocks), value-sequence counts, and uniqueness of unordered parent pairs at every step.
  - Theorem 2 (`Q`): fixed-word bound $15X\le 14G(W)$, sharpness on `DADAA`, both directions of the equality characterization on fixed parent histories, and prefix-preserving equality extensions.
- **Not globally formalized in Lean:** Regimes `K0`, `K1`, `U`, and `T1`–`T3` share helper lemmas (block products and fixed-word loss bounds) and have analytic proofs, independent second-stage verification, and exhaustive finite replay, without a single unified Lean declaration covering all six regimes globally.

## Prior literature check (2026-12-18)

- Verified arXiv API metadata on 2026-12-18 for Masierak (`arXiv:2611.37265v1`), De Koninck–Doyon–Verreault (`arXiv:2504.07332v1`, `arXiv:2609.28374v1`).
- Checked arXiv submissions from 2026-11-25 through 2026-12-18 for `"addition chain"`; no subsequent preprint addressing fixed-block-count top two endpoints or the $14/15$ fixed-word bound was found.
- Original printed pages of Knuth *TAOCP* Vol. 2 §4.6.3 (Theorem A and exercises) and Flammenkamp (1999) were not directly read; attribution and priority caveats are stated explicitly in `paper.tex`, `README.md`, and `claims.json`.
