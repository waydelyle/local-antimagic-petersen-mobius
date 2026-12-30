# Exact Local Antimagic Chromatic Numbers of Generalized Petersen Graphs, Connected Cyclic Odd Lifts, and Even Mobius Ladder Families

**Author:** Wayde Lyle (Independent, Isle of Man; ORCID: 0009-0002-3379-4540)
**Date:** 30 December 2026

## Abstract

We determine the exact edge-only local antimagic chromatic number `chi_la` for all **30 admissible generalized Petersen parameter pairs** `P(n, k)` with `3 <= n <= 12` and `0 < 2k < n` (**26 graphs up to isomorphism**). Excluding the two previously known cases `P(3, 1) = 3` and `P(4, 1) = 4` (Lau & Shiu, arXiv:2203.06594, Theorems 2.1 and 2.3), this settles **28 new parameter pairs (24 new graphs up to isomorphism)**: 22 graphs with `chi_la = 3` and 2 graphs with `chi_la = 4`, namely the Petersen graph `P(5, 2)` (certified by a symmetry-reduced SAT/DRAT proof and an independent direct enumeration) and the Durer graph `P(6, 2)` (certified by a short parity argument).

Extending the odd-multiplicity label-block replacement and zero-sum offset method of Baca, Semanicova-Fenovcikova, and Wang (*Mathematics* 9, 2021, 1230, doi:10.3390/math9111230, Theorem 11) from disconnected copies `tG` to connected cyclic covers, we prove `chi_la = 3` for infinite odd-lift families of prisms `P(nt, 1)`, congruence covers `P(nt, K)`, and even-half-order Mobius ladders `M_{2nt}`. Prisms and even-half-order Mobius ladders are settled **only for the listed bases and their odd multiples**: prisms `P(n, 1)` are settled for `n = b*t` with `b in {3, 5, 6, 7, 8, 9, 10, 11, 12, 14}` and odd `t >= 1` (first open prism cases: `P(13, 1)` and `P(16, 1)`), and even-half-order Mobius ladders `M_{2n}` are settled for `M_{2nt}` with base half-orders `n in {4, 6, 8, 10, 14, 16}` (base graphs `M_8, M_{12}, M_{16}, M_{20}, M_{28}, M_{32}`) and odd `t >= 1` (first open even-half-order case: `M_{44}` at half-order `n = 22`). Credit for refuting Lau, Shiu, and Ng Conjecture 3.2 belongs to Myeongjin Kang (MathDB 2611.00060v1, 7 November 2026), who gave witnesses for `M_8` and `M_{12}`; our contribution provides explicit `chi_la = 3` certificates for `M_{16}`, `M_{20}`, `M_{28}`, and `M_{32}` together with infinite odd-lift families of further counterexamples. Worldwide priority is unconfirmed; bounded literature search gaps are documented in [prior_art.md](prior_art.md).

## 1. Generalized Petersen Graphs Through n = 12

Every connected cubic graph satisfies `chi_la >= 3` by the equal-sided bipartition argument (Lau, Shiu & Ng, arXiv:1805.04888 / *Discuss. Math. Graph Theory* 41, 2021, Lemma 2.1). Across all 30 admissible parameter pairs `P(n, k)` with `3 <= n <= 12` and `0 < 2k < n`, exactly three have `chi_la = 4` (`P(4, 1)`, `P(5, 2)`, `P(6, 2)`) and the remaining 27 have `chi_la = 3`.

Up to graph isomorphism, there are four duplicate pairs in this range (`P(7, 2) ~= P(7, 3)`, `P(9, 2) ~= P(9, 4)`, `P(11, 2) ~= P(11, 5)`, and `P(11, 3) ~= P(11, 4)`), giving 26 distinct graphs in total. Marking `P(3, 1) = 3` and `P(4, 1) = 4` as previously known leaves **28 new parameter pairs (24 new graphs: 22 with value 3 and 2 with value 4)**.

| n | k with `chi_la = 3` | k with `chi_la = 4` | Status / Isomorphisms |
|---|---|---|---|
| 3 | `1` *(known)* | none | `P(3, 1) = 3` (Lau & Shiu, arXiv:2203.06594, Thm 2.1) |
| 4 | none | `1` *(known)* | Cube `P(4, 1) = 4` (Lau & Shiu, arXiv:2203.06594, Thm 2.3) |
| 5 | `1` | `2` | `P(5, 1) = 3` new; Petersen `P(5, 2) = 4` new (DRAT-certified) |
| 6 | `1` | `2` | `P(6, 1) = 3` new; Durer `P(6, 2) = 4` new (elementary proof) |
| 7 | `1, 2, 3` | none | 3 new pairs / 2 new graphs (`P(7, 2) ~= P(7, 3)`) |
| 8 | `1, 2, 3` | none | 3 new pairs / 3 new graphs |
| 9 | `1, 2, 3, 4` | none | 4 new pairs / 3 new graphs (`P(9, 2) ~= P(9, 4)`) |
| 10 | `1, 2, 3, 4` | none | 4 new pairs / 4 new graphs |
| 11 | `1, 2, 3, 4, 5` | none | 5 new pairs / 3 new graphs (`P(11, 2) ~= P(11, 5)`, `P(11, 3) ~= P(11, 4)`) |
| 12 | `1, 2, 3, 4, 5` | none | 5 new pairs / 5 new graphs |

Note the invariant distinction: all values here are for the **edge-only** local antimagic chromatic number `chi_la`, not the **total** variant `chi_lat` (Hasan, Slamin & Dafik 2018; *Barekeng* 15(4), 2021, 651-658, doi:10.30598/barekengvol15iss4pp651-658), and not modular irregularity strength on cubic Cartesian products `C_m [] H` (Lyle, doi:10.5281/zenodo.25790943).

## 2. Connected Cyclic Odd Lifts (Extending Baca et al. 2021, Theorem 11)

Baca, Semanicova-Fenovcikova, and Wang (*Mathematics* 9, 2021, 1230, doi:10.3390/math9111230, Theorem 11) proved `chi_la(mG) <= chi_la(G)` for 3-regular graphs `G` of chromatic index 3 and odd multiplicity `m`, replacing each base edge label `b` by a block of `m` consecutive labels with zero-sum vertex offsets and transforming vertex weights via `w -> m*w + (3 - 3m)/2`. Writing `t = m = 2h + 1`, this is identically `w -> t*w - 3h`.

In [proofs.md](proofs.md), we extend this block-replacement and zero-sum offset framework to **connected cyclic covers**, removing the proper 3-edge-coloring hypothesis and introducing inner-ring twist congruences:

- **Prisms `P(n, 1) -> P(nt, 1)`:** Any 3-weight prism `P(n, 1)` lifts to `P(nt, 1)` with `chi_la = 3` for every odd `t >= 1`. Combined with our bases `n in {3, 5, 6, 7, 8, 9, 10, 11, 12, 14}`, this gives infinite odd-lift prism families. **Uncovered prisms remain:** the smallest open prism cases are **`P(13, 1)`** and **`P(16, 1)`** (for `n <= 40`, other than `P(4, 1) = 4`, the uncovered values are `13, 16, 17, 19, 20, 22, 23, 26, 28, 29, 31, 32, 34, 37, 38`).
- **General congruence lifts `P(n, k) -> P(nt, K)`:** Any 3-weight `P(n, k)` lifts to `P(nt, K)` with `chi_la = 3` whenever `t >= 1` is odd, `gcd(n, t) = 1`, `K == +-k (mod n)`, `K == +-1 (mod t)`, and `0 < 2K < nt` (signs independent). Across bases and tested lifts, [../data/index.csv](../data/index.csv) verifies **213 distinct `P(n, k)` pairs** through `n = 210` (including `P(14, 1)`).

## 3. Even-Half-Order Mobius Ladders `M_{2n}`

We write `M_{2n}` for the Mobius ladder on `2n` vertices (`3n` edges, half-order `n >= 2`). Lau, Shiu, and Ng (arXiv:1805.04888, Theorem 3.11) proved `chi_la(M_{2n}) = 3` for all odd `n >= 3` (e.g., `M_6, M_{10}, M_{14}, M_{18}, M_{22}, ...`) and proposed Conjecture 3.2 asserting `chi_la(M_{2n}) = 4` for all even `n >= 4` (`M_8, M_{12}, M_{16}, ...`).

**Myeongjin Kang (MathDB 2611.00060v1, 7 November 2026) refuted Conjecture 3.2** by exhibiting 3-weight labelings of `M_8` and `M_{12}`. MathDB currently lists Kang's submission as unverified; our standalone checker independently re-verifies `M_8` and `M_{12}` (and both are excluded from our novelty claims). Kang's bounded searches for `M_{16}` and `M_{20}` were inconclusive.

Here we provide explicit 3-weight certificates for **`M_{16}`**, **`M_{20}`**, **`M_{28}`**, and **`M_{32}`**, and prove via the connected cyclic odd-lift extension that **`chi_la(M_{2nt}) = 3` for every odd `t >= 1` and base half-order `n in {4, 6, 8, 10, 14, 16}`** (base graphs `M_8, M_{12}, M_{16}, M_{20}, M_{28}, M_{32}`). This settles every even half-order from `n = 4` through `n = 20` (orders `8` through `40`) and generates 28 verified distinct Mobius ladder certificates in [../data/index.csv](../data/index.csv) through `M_{480}`.

**Scope limit:** This does **not** settle all even-half-order Mobius ladders. The smallest open even-half-order case is **`M_{44}` (half-order `n = 22`)**, followed by `M_{52}` (`n = 26`), `M_{64}` (`n = 32`), `M_{68}` (`n = 34`), `M_{76}` (`n = 38`), `M_{92}` (`n = 46`), and further even half-orders whose even part is not covered by `{4, 6, 8, 10, 14, 16}`.

### Mobius Ladder Filename Key

Witness CSV filenames and CLI arguments (`verify.py M <n> 0 ...`) use the half-order `n` of `M_{2n}`:

- `witnesses/M4_0.csv` = `M_8` (8 vertices, 12 edges; re-verifies Kang 2026)
- `witnesses/M6_0.csv` = `M_{12}` (12 vertices, 18 edges; re-verifies Kang 2026)
- `witnesses/M8_0.csv` = `M_{16}` (16 vertices, 24 edges; new)
- `witnesses/M10_0.csv` = `M_{20}` (20 vertices, 30 edges; new)
- `witnesses/M14_0.csv` = `M_{28}` (28 vertices, 42 edges; new)
- `witnesses/M16_0.csv` = `M_{32}` (32 vertices, 48 edges; new)
- `witnesses/lifts/lift_M<m>_0_from_<n>_0.csv` = `M_{2m}` lifted from `M_{2n}` (e.g., `lift_M12_0_from_4_0.csv` = `M_{24}` from `M_8`; `lift_M18_0_from_6_0.csv` = `M_{36}` from `M_{12}`; `lift_M20_0_from_4_0.csv` = `M_{40}` from `M_8`).

![Exact edge labels and vertex sums for P(5,2), P(6,2), and M_16](../figures/diagnostic.png)

## 4. Verification Summary

The standalone Python checker [../verifier/verify.py](../verifier/verify.py) constructs the full edge set independently by testing all unordered vertex pairs, then checks canonical endpoints (`0 <= u < v < 2n`), simplicity, exact edge-set equality, bijection onto `{1, ..., 3n}`, degree 3 at every vertex, total weight checksum `3n(3n + 1)`, zero adjacent vertex weight ties, and exact count of distinct vertex weights. The independent lower-bound checker [../verifier/lower_audit.py](../verifier/lower_audit.py) imports neither the search code nor the SAT encoder.

```text
PASS P(3,1) V=6 E=9 ties=0 weights={13: 2, 14: 2, 18: 2}
Expected rejection: weight count 5
PASS P(5,2) V=10 E=15 ties=0 weights={19: 3, 22: 3, 27: 1, 30: 3}
PASS P(6,2) V=12 E=18 ties=0 weights={22: 4, 28: 4, 35: 2, 36: 2}
PASS M(8,0) V=16 E=24 ties=0 weights={33: 5, 39: 5, 40: 6}     # M_16
PASS M(10,0) V=20 E=30 ties=0 weights={43: 6, 45: 7, 51: 7}    # M_20
Unlabeled proper 3-partitions checked {6: 16, 5: 20}
Petersen matching triples 39 weight cases 1320 disjoint row pairs 49536 completions 0
s VERIFIED
```

- **Witness coverage:** 258 valid witness CSVs (257 generated certificates across `witnesses/` and `witnesses/lifts/`, including 221 odd lifts, plus calibration witness `verifier/control.csv`) and all 241 rows of [../data/index.csv](../data/index.csv) pass `verifier/audit.py`.
- **Adversarial controls:** `verifier/mutations.py` classifies all 1,005 single edge-label transpositions across five certificates (including 10 tie-inducing swaps preserving weight count and 1 alternate valid labeling of `M_{20}`), rejects 35/35 malformed variants, and rejects 48/48 structured hostile witness controls across 6 certificates (including `lift_P210_29_from_14_1.csv`).
- **Petersen DRAT certificate:** [../certificates/petersen.cnf](../certificates/petersen.cnf) (293 variables, 88,720 clauses) + [../certificates/petersen.drat](../certificates/petersen.drat) verifies cleanly with `drat-trim` (`s VERIFIED`).
- **Attempt ledger:** [../data/dead_end_ledger.csv](../data/dead_end_ledger.csv) records all 322 attempt rows (failed pilots, repeated bounded runs, controls, lifts), including 23 unresolved `P(n, k)` pairs beyond `n = 12`. No bounded search exhaustion is used as a lower-bound argument.

## 5. Reproduction

From the repository root:

```sh
shasum -a 256 -c SHA256SUMS.txt
python3 verifier/audit.py
python3 verifier/lower_audit.py
python3 verifier/mutations.py
cc -O3 certificates/drat-trim.c -o drat-trim && ./drat-trim certificates/petersen.cnf certificates/petersen.drat && rm -f drat-trim
sh verifier/reproduce.sh
```

To regenerate the DRAT proof from scratch, run `python3 verifier/petersen_sat.py --prove` in a working copy using Python 3.12 with `python-sat==1.9.dev28`. Figure regeneration via `python3 figures/figure.py` requires Pillow and Arial or DejaVu Sans.
