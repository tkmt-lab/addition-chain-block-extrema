# Top two endpoints of addition chains with a fixed number of nondoubling blocks

For addition chains starting at $1$ with $d$ doublings (`D`), $f$ nondoublings (`A`), and exactly $b$ maximal contiguous blocks of `A` steps (allowing any pair of earlier terms at each step), what are the largest endpoint $M$, the second-largest distinct endpoint $S$, and all chains achieving them?

- **Theorem 1 ([paper.pdf](paper.pdf), Table 1):** Complete classification across all feasible cells $d \ge b \ge 2$, $f \ge b$ in seven disjoint regimes (`K0`, `K1`, `U`, `T1`, `T2`, `T3`, `H`), giving $M$, $S$, all achieving configurations, and exact counts of words, value sequences, and unordered parent histories.
  - Across the uniform band $b+2 \le f \le 2b$ (`U`), $S = \frac{24}{25}M$ uniformly and every achieving chain is locally greedy.
  - At $f=b$ (`K0`, $S = \frac{8}{9}M$) and $f=b+1$ (`K1`, $S = \frac{14}{15}M$), all greedy words give $M$, and $S$ arises solely from a single characterized non-greedy step `E` using parent pair $(i-3, i-1)$.
- **Theorem 2 ([paper.pdf](paper.pdf), §2–3):** For any feasible step word $W$ (no restriction on $b$) with greedy endpoint $G(W)$, every non-greedy parent history realizing $W$ satisfies $15X \le 14\,G(W)$, with equality characterized exactly by a single deviation inside `DADAA` (sharp on `DADAA`: $14$ vs $15$).
- **Scope and verification:** [claims.json](claims.json), [VERIFICATION-RECORD.md](VERIFICATION-RECORD.md), and full 69-cell tables in [TABLES.md](TABLES.md).

## Scope of formalization and what is not claimed

- **Lean scope:** Regime `H` ($t \ge 4$) and Theorem 2 were formally checked in Lean 4.35.0; the other six regimes (`K0`, `K1`, `U`, `T1`–`T3`) are proved analytically and independently verified computationally without a unified global Lean formalization.
- **Not claimed:** Unconstrained-block maxima ($b=1$), third-largest endpoints, and shortest-chain lengths $\ell(n)$ for a fixed target $n$ are outside the scope of Theorem 1.
- **Priority reservation:** The formula and extremal example for the unconstrained maximum $2^{d-1}F_{f+3}$ were directly read and checked in Masierak (`arXiv:2611.37265v1`, Lemma S6.1). Original pages of Knuth *TAOCP* Vol. 2 §4.6.3 (Theorem A and exercises) and Flammenkamp (1999) were not read directly; priority for both the unconstrained maximum and the fixed-$b$ classification is therefore reserved.

## Reproduction

Requires Python 3.10+ (standard library only). From the repository root, run:

```sh
python3 -B check_packet.py
python3 -OB check_packet.py
```

Both commands check `MANIFEST.sha256`, regenerate all 69 table entries (63 distinct cells, 138 ranks, 1,681 parent histories, 26,158 step parent pairs) from scratch via `replay/run.py`, and verify exact agreement with `TABLES.md`, `paper.tex` Table 2, `replay/reference-cells.tsv`, and `replay/reference-witnesses.jsonl.gz`.

Expected final line (exit code `0`):

```text
PASS: 138 ranks, 1681 parent histories, manifest and paper.tex Table 2 matched
```

**Negative control:** On a temporary copy, change any endpoint in `paper.tex` Table 2 or `TABLES.md` (e.g. change `14` to `13` in the `(2,3,2)` rank-2 row); both commands exit with status `1` and print a `REJECT` diagnostic.

## AI assistance and responsibility

This release is a preprint. AI systems assisted with proofs, independent blind verification, formalization checks, literature searches, replay code, and drafting of the prose and LaTeX source. Tatsuhiko Takimoto reviewed the statements, scope caveats, attributions, and verified outputs, and takes full responsibility for the work.

## Acknowledgments

This work builds on Schönhage (1975), Thurber (1973), Flammenkamp (1991, 1999), Knuth (*TAOCP* Vol. 2 §4.6.3), Clift (2011), De Koninck, Doyon and Verreault (`arXiv:2504.07332v1`, `arXiv:2609.28374v1`), and Masierak (`arXiv:2611.37265v1`).

## License

- Code (`*.py`, `replay/*.py`, and `.github/workflows/check.yml`): Apache-2.0 ([Apache-2.0.txt](Apache-2.0.txt))
- Article, text, tables, and witness data (`paper.tex`, `paper.pdf`, `*.md`, `*.json`, `*.tsv`, `*.jsonl.gz`): CC BY 4.0 ([CC-BY-4.0.txt](CC-BY-4.0.txt))

## Contact

Tatsuhiko Takimoto — `research@tatsuhikotakimoto.com` or GitHub Issues on this repository.
