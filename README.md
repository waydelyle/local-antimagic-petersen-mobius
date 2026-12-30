# Exact Local Antimagic Chromatic Numbers of Generalized Petersen Graphs P(n, k) Through n = 12, Connected Cyclic Odd Lifts, and Even Mobius Ladder Families

**Author:** Wayde Lyle (Independent, Isle of Man; ORCID: [0009-0002-3379-4540](https://orcid.org/0009-0002-3379-4540))

This repository contains verified edge-only local antimagic chromatic number (`chi_la`) certificates, complete mathematical proofs, a DRAT-certified SAT unsatisfiability proof for `chi_la(P(5, 2)) > 3`, adversarial verifier tests, and reproducible C++20/Python scripts for generalized Petersen graphs `P(n, k)` and Mobius ladders `M_{2n}`.

## Scope and Headline Results

Let `chi_la(G)` denote the **edge-only** local antimagic chromatic number of a simple connected graph `G = (V, E)`: the minimum number of distinct vertex weights `w(v) = sum_{e incident to v} l(e)` over all bijections `l: E -> {1, ..., |E|}` such that `w(u) != w(v)` for every edge `uv in E`.

1. **Complete table of `P(n, k)` for `3 <= n <= 12`, `0 < 2k < n`:**
   All **30 admissible parameter pairs (26 graphs up to isomorphism)** are settled with exact certificates:
   - **28 new parameter pairs (24 new graphs up to isomorphism):** **22** graphs with `chi_la = 3` and **2** graphs with `chi_la = 4`, namely the Petersen graph `P(5, 2)` (DRAT-certified SAT proof and independent backtracking enumeration) and the Durer graph `P(6, 2)` (elementary parity obstruction).
   - **2 previously known parameter pairs:** `P(3, 1) = 3` and the cube `P(4, 1) = 4` (Lau & Shiu, [arXiv:2203.06594](https://arxiv.org/abs/2203.06594), Theorems 2.1 and 2.3; Acta Math. Hungar. 169, 2023, 108-133).
   - **Isomorphic pairs counted in the 30 parameter pairs:** `P(7, 2) ~= P(7, 3)`, `P(9, 2) ~= P(9, 4)`, `P(11, 2) ~= P(11, 5)`, and `P(11, 3) ~= P(11, 4)`.

| n | k with `chi_la = 3` | k with `chi_la = 4` | Notes |
|---|---|---|---|
| 3 | `1` *(known)* | none | `P(3, 1) = 3` (Lau & Shiu 2022, Thm 2.1) |
| 4 | none | `1` *(known)* | Cube `P(4, 1) = 4` (Lau & Shiu 2022, Thm 2.3; elementary proof included) |
| 5 | `1` | `2` | Petersen `P(5, 2) = 4` (DRAT + independent enumeration) |
| 6 | `1` | `2` | Durer `P(6, 2) = 4` (elementary parity proof) |
| 7 | `1, 2, 3` | none | `P(7, 2) ~= P(7, 3)` |
| 8 | `1, 2, 3` | none | All 3 distinct |
| 9 | `1, 2, 3, 4` | none | `P(9, 2) ~= P(9, 4)`; `P(9, 1)` also arises as odd lift of `P(3, 1)` |
| 10 | `1, 2, 3, 4` | none | All 4 distinct |
| 11 | `1, 2, 3, 4, 5` | none | `P(11, 2) ~= P(11, 5)` and `P(11, 3) ~= P(11, 4)` |
| 12 | `1, 2, 3, 4, 5` | none | All 5 distinct |

2. **Connected cyclic odd lifts (extending Baca, Semanicova-Fenovcikova & Wang, 2021, Theorem 11):**
   Extending the odd-multiplicity label-block replacement and zero-sum offset framework of Baca, Semanicova-Fenovcikova, and Wang (*Mathematics* 9, 2021, 1230, [doi:10.3390/math9111230](https://doi.org/10.3390/math9111230), Theorem 11) from disconnected copies `tG` to connected cyclic covers (removing the proper 3-edge-coloring hypothesis and adding inner-ring twist congruences), we prove:
   - **Prisms `P(n, 1)`:** `chi_la(P(nt, 1)) = 3` for every odd `t >= 1` and base `n in {3, 5, 6, 7, 8, 9, 10, 11, 12, 14}`. **This does NOT settle all `n != 4`.** The smallest open prism cases are **`P(13, 1)`** and **`P(16, 1)`** (followed for `n <= 40` by `n in {17, 19, 20, 22, 23, 26, 28, 29, 31, 32, 34, 37, 38}`).
   - **General congruence covers `P(nt, K)`:** From any 3-weight `P(n, k)` witness, `chi_la(P(nt, K)) = 3` whenever `t >= 1` is odd, `gcd(n, t) = 1`, `K == +-k (mod n)`, `K == +-1 (mod t)`, and `0 < 2K < nt`. The repository verifies 213 distinct `P(n, k)` pairs through `n = 210`.
   - **Even-half-order Mobius ladders `M_{2n}`:** Lau, Shiu, and Ng ([arXiv:1805.04888](https://arxiv.org/abs/1805.04888) / *Discuss. Math. Graph Theory* 41, 2021, 133-152, Theorem 3.11) proved `chi_la(M_{2n}) = 3` for all odd `n >= 3` and conjectured `chi_la(M_{2n}) = 4` for all even `n >= 4` (Conjecture 3.2). **Myeongjin Kang ([MathDB 2611.00060v1](https://mathdb.com/abs/2611.00060), 7 November 2026) refuted Conjecture 3.2** via `M_8` and `M_{12}` (note that MathDB currently lists Kang's submission as unverified; our independent checker re-verifies `M_8` and `M_{12}`). Here we provide explicit `chi_la = 3` witnesses for **`M_{16}`**, **`M_{20}`**, **`M_{28}`**, and **`M_{32}`** (where Kang's bounded searches for `M_{16}` and `M_{20}` were inconclusive) and prove `chi_la(M_{2nt}) = 3` for every odd `t >= 1` and base half-order `n in {4, 6, 8, 10, 14, 16}` (base graphs `M_8, M_{12}, M_{16}, M_{20}, M_{28}, M_{32}`), settling every even half-order from `n = 4` through `n = 20` (orders `8` through `40`). **This does NOT settle all even-half-order Mobius ladders.** The smallest open even-half-order case is **`M_{44}` (half-order `n = 22`)**, followed by `M_{52}` (`n = 26`), `M_{64}` (`n = 32`), `M_{68}` (`n = 34`), `M_{76}` (`n = 38`), and `M_{92}` (`n = 46`).

3. **Distinction from related invariants:**
   This work studies the **edge-only** local antimagic chromatic number `chi_la`, not the **total** variant `chi_lat` (for which prisms and Mobius ladders were treated by Hasan, Slamin & Dafik, 2018, and generalized Petersen graphs `P(n, 1), P(n, 2)` by *Barekeng* 15(4), 2021, 651-658, [doi:10.30598/barekengvol15iss4pp651-658](https://doi.org/10.30598/barekengvol15iss4pp651-658)), and not modular irregularity strength on cubic Cartesian products `C_m [] H` (Lyle, [doi:10.5281/zenodo.25790943](https://doi.org/10.5281/zenodo.25790943)).

4. **Priority caveat:**
   Worldwide priority is unconfirmed. Our bounded literature search (detailed with coverage gaps in [paper/prior_art.md](paper/prior_art.md)) found no prior published values for the 28 new `P(n, k)` pairs, `M_{16}`, `M_{20}`, `M_{28}`, `M_{32}`, or the connected cyclic odd-lift families.

![Exact local antimagic labelings of P(5,2), P(6,2), and M_16](figures/diagnostic.png)

## Mobius Ladder Notation and Filename Key

Throughout prose, tables, and figures, `M_{2n}` denotes the Mobius ladder on **`2n` vertices** (`3n` edges, half-order `n >= 2`). Because the solver and verifier CLI take the half-order `n` as their parameter (`verify.py M <n> 0 ...`), witness filenames and CSV `n` columns use the half-order `n`:

| Graph (`2n` vertices) | Half-order `n` | Edge count `3n` | Witness filename | Source / Status |
|---|---|---|---|---|
| `M_8` | `4` | `12` | `witnesses/M4_0.csv` | Known (Kang 2026); independently re-verified |
| `M_{12}` | `6` | `18` | `witnesses/M6_0.csv` | Known (Kang 2026); independently re-verified |
| `M_{16}` | `8` | `24` | `witnesses/M8_0.csv` | New witness (extends Kang 2026) |
| `M_{20}` | `10` | `30` | `witnesses/M10_0.csv` | New witness (extends Kang 2026) |
| `M_{28}` | `14` | `42` | `witnesses/M14_0.csv` | New witness |
| `M_{32}` | `16` | `48` | `witnesses/M16_0.csv` | New witness |
| `M_{2m}` (`m = nt`, `t` odd) | `m` | `3m` | `witnesses/lifts/lift_M<m>_0_from_<n>_0.csv` | Odd lift of `M_{2n}` (e.g., `lift_M12_0_from_4_0.csv` = `M_{24}` from `M_8`) |

## Repository Layout

- [paper/summary.md](paper/summary.md): Concise overview of all results, tables, verification outputs, and reproduction steps.
- [paper/proofs.md](paper/proofs.md): Complete mathematical proofs (lower bounds for `chi_la >= 3`, `P(4, 1)`, `P(6, 2)`, `P(5, 2)` symmetry reduction and SAT encoding, and connected cyclic odd-lift theorems extending Baca et al. 2021 Theorem 11).
- [paper/prior_art.md](paper/prior_art.md): Literature survey, attribution to prior work, invariant distinctions, and bounded search coverage gaps.
- `data/`: Master index ([data/index.csv](data/index.csv), 241 solved graphs), odd-lift manifest ([data/lifts.csv](data/lifts.csv), 221 lifts), attempt ledger ([data/dead_end_ledger.csv](data/dead_end_ledger.csv), 322 rows), and bounded search logs (`runs.csv`, `extended.csv`, `extra.csv`).
- `witnesses/`: 36 direct/small witness CSVs (`P*.csv`, `M*.csv`, `small_*.csv`) and `witnesses/lifts/` with 221 odd-lift witness CSVs (`lift_*.csv`). Together with `verifier/control.csv`, the repository ships **258 valid witness CSVs** plus 1 negative control (`verifier/corrupt.csv`).
- `certificates/`: Petersen unsatisfiability formula ([certificates/petersen.cnf](certificates/petersen.cnf), 293 variables, 88,720 clauses), DRAT proof ([certificates/petersen.drat](certificates/petersen.drat)), and bundled MIT-licensed [certificates/drat-trim.c](certificates/drat-trim.c) (Heule & Wetzler).
- `verifier/`: Standard-library Python verifiers (`verify.py`, `audit.py`, `lower_audit.py`, `mutations.py`), CNF/lift generators (`petersen_sat.py`, `lift.py`), calibration files (`control.csv`, `corrupt.csv`), C++20 search drivers (`search.cpp`, `small.cpp`, `run.py`, `extended.py`, `extra.py`), and end-to-end reproduction script (`reproduce.sh`).
- `figures/`: [figures/figure.py](figures/figure.py) and rendered [figures/diagnostic.png](figures/diagnostic.png).
- [SHA256SUMS.txt](SHA256SUMS.txt): SHA-256 checksums for all tracked artifacts.
- [LICENSE](LICENSE) and [.zenodo.json](.zenodo.json): MIT license and archival metadata.

## Quick Verification

All verification scripts require only Python 3 (standard library) and a C compiler for `drat-trim.c`:

```sh
# 1. Verify SHA-256 checksums of all repository files
shasum -a 256 -c SHA256SUMS.txt

# 2. Verify all 258 valid witness CSVs, all 241 index.csv entries, and negative controls
python3 verifier/audit.py

# 3. Independently verify Durer and Petersen lower bounds (no SAT solver or search code imported)
python3 verifier/lower_audit.py

# 4. Run 1,005 single-transposition classifications and 48 structured hostile witness controls
python3 verifier/mutations.py

# 5. Independently verify the Petersen DRAT proof (s VERIFIED)
cc -O3 certificates/drat-trim.c -o drat-trim
./drat-trim certificates/petersen.cnf certificates/petersen.drat
rm -f drat-trim

# 6. Full clean-room regeneration and byte-for-byte comparison (requires C++20 compiler)
sh verifier/reproduce.sh
```

## License

All original code, proofs, figures, and data in this repository are released under the [MIT License](LICENSE). The bundled DRAT checker `certificates/drat-trim.c` is copyright Marijn Heule and Nathan Wetzler under its own MIT License (included in the file header).
