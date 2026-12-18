# Pre-release editorial refinements (v1.0.0)

Before tagging `v1.0.0`, four documentation and attribution refinements were applied without altering any mathematical theorem, proof, or finite table entry:

1. **Updated independent verification table:** Reflected completion of independent Stage-2 verification for `K0`, `K1`, `U` (global and finite), and the two `k=5` cells `(8,13,8)` and `(9,13,8)` (replacing earlier "pending" notes).
2. **Explicit Lean scope:** Added explicit notice in `README.md`, `paper.tex`, `VERIFICATION-RECORD.md`, and `claims.json` that Lean 4.35.0 formalization covers regime `H` and Theorem 2, while `K0`, `K1`, `U`, and `T1`–`T3` are established analytically and verified computationally without a unified global Lean declaration.
3. **Attribution and priority wording:** Clarified that Masierak (`arXiv:2611.37265v1`, Lemma S6.1) is the directly read and verified reference for the unconstrained maximum $2^{d-1}F_{f+3}$, while Knuth *TAOCP* Vol. 2 §4.6.3 (Theorem A and exercises) and Flammenkamp (1999) were not read directly from original pages, so literature priority for both the unconstrained maximum and the fixed-$b$ classification is reserved.
4. **Literature re-check (2026-12-18):** Re-queried arXiv submissions through 2026-12-18 and verified primary arXiv bibliographic records for Masierak and De Koninck–Doyon–Verreault.
