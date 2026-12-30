# Proofs: Exact Local Antimagic Chromatic Numbers on Generalized Petersen Graphs and Connected Cyclic Odd Lifts

## 1. Conventions and Finite Results

Write `P(n, k)` for the generalized Petersen graph on two rings of vertices `u_0, ..., u_{n-1}` and `v_0, ..., v_{n-1}` (indices modulo `n`), with outer edges `u_i u_{i+1}`, inner edges `v_i v_{i+k}`, and spokes `u_i v_i`. We require `n >= 3` and `0 < 2k < n`. Inner rings may be disconnected when `gcd(n, k) > 1`. Witness CSVs index `u_i` as `i` and `v_i` as `n + i`.

Write `M_{2n}` (for half-order `n >= 2`) for the Mobius ladder on `2n` vertices `0, ..., 2n - 1` consisting of the cycle `C_{2n}` together with the `n` antipodal chords `{i, i + n}` (`0 <= i < n`). Witness filenames `M<n>_0.csv` and `lift_M<m>_0_from_<n>_0.csv` (and the `n` column in `data/*.csv`) record the half-order `n` (so `M4_0.csv = M_8`, `M6_0.csv = M_{12}`, `M8_0.csv = M_{16}`, `M10_0.csv = M_{20}`, `M14_0.csv = M_{28}`, `M16_0.csv = M_{32}`).

For every admissible `P(n, k)` (`n >= 3`, `0 < 2k < n`) and `M_{2n}` (`n >= 2`), the graph is simple, connected, and 3-regular with `2n` vertices and `3n` edges. An **edge-only local antimagic labeling** is a bijection `l: E(G) -> {1, ..., 3n}` such that the induced vertex weights `w(v) = sum_{e incident to v} l(e)` satisfy `w(u) != w(v)` for every edge `uv in E(G)`. The **local antimagic chromatic number** `chi_la(G)` is the minimum number of distinct vertex weights over all such labelings. (This is distinct from the total local antimagic chromatic number `chi_lat`, which also labels vertices.)

**Theorem 1 (Complete finite range `3 <= n <= 12`).** For every admissible `P(n, k)` with `3 <= n <= 12` and `0 < 2k < n` (30 parameter pairs; 26 graphs up to isomorphism, of which `P(3, 1) = 3` and `P(4, 1) = 4` were previously established by Lau & Shiu, arXiv:2203.06594, Theorems 2.1 and 2.3),

- `chi_la(P(n, k)) = 4` for `(n, k) in {(4, 1), (5, 2), (6, 2)}`, and
- `chi_la(P(n, k)) = 3` for the remaining 27 parameter pairs (26 new pairs / 22 new graphs up to isomorphism).

In addition, every 3-weight entry in `data/index.csv` (213 `P(n, k)` pairs and 28 `M_{2n}` ladders) has exact value `chi_la = 3`.

### 1.1 Generic Lower Bound (`chi_la >= 3`)

By Lemma 2.1 of Lau, Shiu, and Ng (arXiv:1805.04888 / *Discuss. Math. Graph Theory* 41, 2021, 133-152, doi:10.7151/dmgt.2177), any local antimagic 2-coloring induces a bipartition `(A, B)` whose parts must have unequal sizes. Specifically, one weight is impossible on any graph with an edge; if two distinct weights `a != b` occurred on a connected cubic graph `G`, the two color classes `A, B` would form a bipartition, and 3-regularity would force `3|A| = |E| = 3|B|`, hence `|A| = |B| > 0`. Summing edge labels across the bipartition yields `|A|a = sum_{e in E} l(e) = |B|b`, forcing `a = b`, a contradiction. Therefore `chi_la(G) >= 3` for every connected cubic graph `G`.

All upper bounds follow directly from the explicit witness CSVs listed in `data/index.csv` and verified by `verifier/verify.py`. It remains only to prove `chi_la > 3` for `P(4, 1)`, `P(6, 2)`, and `P(5, 2)`.

### 1.2 Cube `P(4, 1) > 3`

This result is already proved in Lau & Shiu (arXiv:2203.06594, Theorem 2.3); we record a brief self-contained proof. The cube `P(4, 1)` is isomorphic to `K_{4, 4}` minus a perfect matching of antipodes. Each bipartition side `A, B` has size 4 and total weight `12 * 13 / 2 = 78`. Since `4` does not divide `78`, neither side is monochromatic, so each side uses at least 2 weights. Any weight shared between `A` and `B` can occur at most once on each side, because each vertex has a unique non-neighbor on the opposite side. If either side used all 3 weights, every weight on the opposite side would be shared, permitting at most 3 vertices on a side of size 4, impossible. Thus both sides use exactly 2 weights: `|W_A| = |W_B| = 2`. Since all 3 distinct weights occur overall (`|W_A cup W_B| = 3`), they share exactly one weight (`|W_A cap W_B| = 2 + 2 - 3 = 1`), which occurs once on each side; the remaining weight on each side occurs three times. Equal side sums `s + 3a = 78 = s + 3b` force `a = b`, a contradiction.

### 1.3 Durer Graph `P(6, 2) > 3`

The inner even vertices `{v_0, v_2, v_4}` and inner odd vertices `{v_1, v_3, v_5}` form two vertex-disjoint triangles `K_3`. In any proper 3-coloring, each color occurs once on each inner triangle, hence exactly twice on the inner vertices. On the outer 6-cycle `C_6`, an independent set has size at most 3, and equality forces either `{u_0, u_2, u_4}` or `{u_1, u_3, u_5}`, whose spokes forbid that color on the entire matching inner triangle, a contradiction. Thus every color occurs at most twice on `C_6`, hence exactly twice (as `2 + 2 + 2 = 6`), giving 4 vertices per color overall. The sum of all vertex weights would therefore be `4(w_1 + w_2 + w_3)`, divisible by 4, contradicting `2 * (18 * 19 / 2) = 342 == 2 (mod 4)`.

### 1.4 Petersen Graph `P(5, 2) > 3`

Identify `P(5, 2)` with the Kneser graph `KG(5, 2)` whose vertices are the 2-subsets of `{0, 1, 2, 3, 4}`, adjacent when disjoint. In index order the outer pairs are `01, 23, 04, 12, 34` and the inner pairs are `24, 14, 13, 03, 02`. A pairwise intersecting family of distinct 2-subsets either shares a common element (a star, size at most 4) or lies in a 3-element set (a triangle, size at most 3): any pair meeting `ab` and `ac` while avoiding `a` must be `bc`, and no fourth pair meets all three. Thus every color class has size at most 4. In a proper 3-coloring of 10 vertices, some class has size 4, necessarily a full star `C`. Two distinct stars intersect, so the color-class sizes are `(4, 3, 3)`.

Let `x` be the weight of the 4-vertex star `C`. Removing `C` leaves 6 vertices inducing three disjoint edges (a matching `M = {e_1, e_2, e_3}`). Each of these 6 vertices has two neighbors in `C`; the six neighbor pairs run over all six 2-subsets of `C`, and the two endpoints of each matching edge `e_i` see complementary pairs of `C`. Each of the two remaining color classes picks one endpoint from each matching edge `e_i`. Viewed as 2-subsets of `C`, three pairs avoiding complementary pairs must form either a star at some vertex of `C` or the complementary triangle on the other three vertices of `C`. Name their weights `y` (star) and `z` (triangle), respectively. Label the star center `0 in C`, and label the remaining points `1, 2, 3 in C` in increasing order of the corresponding matching edge labels `r_1 < r_2 < r_3` (where `e_i` is the matching edge whose `y`-endpoint sees `{0, i}` and whose `z`-endpoint sees `{1, 2, 3} \ {i}`). These are lossless choices of notation under `Aut(P(5, 2)) ~= S_5`.

Let `a_{i, j}` denote the label of the unique edge joining vertex `j in C` to an endpoint of matching edge `e_i`. The complete linear system is:

```text
sum_{i=1}^3 a_{i, j} = x                   for j = 0, 1, 2, 3
r_i + a_{i, 0} + a_{i, i} = y              for i = 1, 2, 3
r_i + a_{i, j} + a_{i, k} = z              for {i, j, k} = {1, 2, 3}
r_1 < r_2 < r_3
all 15 entries {a_{i, j}, r_i} are a permutation of {1, ..., 15}
```

Summing all vertex weights gives `4x + 3y + 3z = 2 * (15 * 16 / 2) = 240`, so `3 | x`. Summing the 12 non-matching edges gives `4x`, so `r_1 + r_2 + r_3 = 120 - 4x`. Because `6 <= r_1 + r_2 + r_3 <= 42`, we must have `x in {21, 24, 27}`. Complementing every edge label `l -> 16 - l` maps every vertex weight `w -> 48 - w`, exchanging `x = 27` with `x = 21` and fixing `x = 24`; simultaneously reversing the row indices `{1, 2, 3}` and non-center column indices `{1, 2, 3}` (via the involution in `S_3 <= Stab_{S_5}(C)` fixing `0`) restores `r_1 < r_2 < r_3` and preserves every equation. Thus it suffices without loss of generality to test `x in {21, 24}` with all ordered pairs `(y, z) in [6, 42]^2` satisfying `y + z = (240 - 4x) / 3` and `x, y, z` pairwise distinct.

**SAT/DRAT certificate.** In `verifier/petersen_sat.py`, positions `0..11` encode `a_{i, j}` in row-major order (`a_{1,0}, ..., a_{3,3}`) and positions `12..14` encode `r_1, r_2, r_3`. Variable `15p + l` asserts that position `p` receives label `l`. Exactly-one constraints enforce a bijection onto `{1, ..., 15}`, and pairwise clauses enforce `r_1 < r_2 < r_3`. Variables `226` and `227` select `x = 21` or `x = 24`. For each `x`, selector variables index all feasible ordered pairs `(y, z)`, each implying its `x`, with a disjunction ensuring at least one pair is chosen. (The selected equations uniquely determine `y` and `z`, so omitting an at-most-one constraint on `(y, z)` selectors only relaxes the CNF and cannot introduce false unsatisfiability.) Conditional triple-sum clauses enforce all 11 sum equations. The resulting CNF (`certificates/petersen.cnf`) has 293 variables and 88,720 clauses; CaDiCaL produces the DRAT refutation `certificates/petersen.drat`, independently verified (`s VERIFIED`) by `certificates/drat-trim.c`.

**Independent direct enumeration.** `verifier/lower_audit.py` (which imports neither the SAT encoder nor the C++ solver) enumerates proper 3-colorings directly on `P(6, 2)` and `P(5, 2)` (pinning an adjacent pair to colors `0, 1`), confirming all 16 unlabeled proper 3-partitions of `P(6, 2)` have sizes `(4, 4, 4)` and all 20 unlabeled proper 3-partitions of `P(5, 2)` have sizes `(4, 3, 3)` with the star-and-triangle matching structure. Retaining both label complements (`x in {21, 24, 27}`), it enumerates all 39 admissible increasing matching triples and 1,320 matching-and-weight cases, generates all valid rows, and tests every disjoint pair of rows from the two smallest row lists: all 49,536 disjoint pairs fail to complete.

## 2. Connected Cyclic Odd Lifts (Extending Baca et al. 2021, Theorem 11)

### 2.1 Relationship to Baca, Semanicova-Fenovcikova & Wang (2021)

Baca, Semanicova-Fenovcikova, and Wang (*Mathematics* 9, 2021, 1230, doi:10.3390/math9111230, Theorem 11) proved that if `G` is a 3-regular graph with chromatic index 3 and `m` is a positive odd integer, then `chi_la(mG) <= chi_la(G)` for the disconnected union `mG` of `m` copies of `G`.

Our construction below is an **extension of Baca et al. (2021) Theorem 11 to connected cyclic covers**, not an unrelated method:

- **Inherited from Baca et al. (2021, Theorem 11):** odd multiplicity `t = 2h + 1` (`m = t`), replacement of each base edge label `b` by the block of `t` consecutive integers `{t*b - 2h, ..., t*b}` centered at `t*b - h`, zero-sum offsets from `{-h, ..., h}` at every lifted vertex, and the exact linear vertex-weight map `w -> t*w - 3h` (which is identically Baca et al. Equation (4), `m*w + (3 - 3m)/2`, upon substituting `m = 2h + 1`).
- **Added here:** (i) connected cyclic covers (`P(nt, 1)`, twisted covers `P(nt, K)`, and Mobius ladders `M_{2nt}`) instead of disconnected copies `tG`; (ii) removal of the proper 3-edge-coloring hypothesis via explicit periodic offset waves `D_i = F(phi(i))` along cycles; and (iii) the congruence conditions (`gcd(n, t) = 1`, `K == +-k (mod n)`, `K == +-1 (mod t)`) handling twisted inner rings of generalized Petersen graphs.

### 2.2 Odd-Lift Theorem and Proof

**Theorem 2 (Connected cyclic odd lifts).** Let `t >= 1` be an odd integer.
1. If `chi_la(M_{2n}) = 3` (`n >= 2`), then `chi_la(M_{2nt}) = 3`.
2. If `chi_la(P(n, 1)) = 3` (`n >= 3`), then `chi_la(P(nt, 1)) = 3`.
3. If `chi_la(P(n, k)) = 3` (`n >= 3`, `0 < 2k < n`), `gcd(n, t) = 1`, `K == k` or `-k (mod n)`, `K == 1` or `-1 (mod t)`, and `0 < 2K < nt`, then `chi_la(P(nt, K)) = 3`.

**Corollary (Partial coverage of prisms and even-half-order Mobius ladders).**
- Combining Theorem 2(2) with our verified base prisms gives `chi_la(P(nt, 1)) = 3` for every `n in {3, 5, 6, 7, 8, 9, 10, 11, 12, 14}` and every odd `t >= 1`. This does **not** settle all `n != 4`; the first open prism cases are `P(13, 1)` and `P(16, 1)`.
- Combining Theorem 2(1) with our verified base ladders (`M_8, M_{12}, M_{16}, M_{20}, M_{28}, M_{32}`) gives `chi_la(M_{2nt}) = 3` for every base half-order `n in {4, 6, 8, 10, 14, 16}` and every odd `t >= 1`, covering all even half-orders from `n = 4` through `n = 20` (orders `8` through `40`). This does **not** settle all even-half-order Mobius ladders; the first open even-half-order case is `M_{44}` (half-order `n = 22`).

**Proof of Theorem 2.** Write `t = 2h + 1`. The case `t = 1` is immediate (for part 3, `K = k` or `K = n - k`, with `0 < 2K < n` forcing `K = k`), so assume `t >= 3` (`h >= 1`).

Project vertex indices modulo `n` on each ring for `P(nt, K) -> P(n, k)` (`u_i -> u_{i mod n}`, `v_i -> v_{i mod n}`) and modulo `2n` for `M_{2nt} -> M_{2n}` (`i -> i mod 2n`). For `M_{2nt}`, antipodal chords `{i, i + nt}` project to `{i mod 2n, (i + n) mod 2n}` because `t` is odd, hence `nt == n (mod 2n)`. For `P(nt, K)`, inner edges `v_i v_{i+K}` project to `v_{i mod n} v_{(i +- k) mod n}` since `K == +-k (mod n)`; reversing the sign merely reverses edge orientation without changing the undirected edge. Thus in every case the projection is a graph covering map in which each base edge has exactly `t` preimages.

Following Baca et al. (2021, Theorem 11), replace each base edge label `b in {1, ..., 3n}` by the block `{t*b - h + o : o in {-h, ..., h}}` of `t` consecutive integers. These `3n` blocks partition `{1, ..., 3nt}` disjointly. It therefore suffices to assign offsets `o in {-h, ..., h}` to lifted edges so that:
(a) the `t` preimages of every base edge receive all `t` distinct offsets in `{-h, ..., h}` (bijectivity), and
(b) the three offsets incident to every lifted vertex sum to `0` (so every base vertex weight `w` becomes `t*w - 3h`, preserving equality and strict inequality identically, and hence preserving the 3-weight proper coloring).

Define `F: Z -> {-h, ..., h}` by `F(s) = ((h*s) mod t) - h`, where `mod t` takes the least nonnegative residue in `{0, ..., t - 1}`. Since `gcd(h, 2h + 1) = 1`, `F` is `t`-periodic and maps `Z_t` bijectively onto `{-h, ..., h}`. Moreover, for `r = (h*s) mod t`:

- if `0 <= r <= h`, then `((h(s + 1)) mod t) = r + h`, so `F(s) + F(s + 1) = 2r - h` (covering `{-h, -h + 2, ..., h}`);
- if `h + 1 <= r <= 2h`, then `((h(s + 1)) mod t) = r + h - t`, so `F(s) + F(s + 1) = 2r - h - t` (covering `{-h + 1, -h + 3, ..., h - 1}`).

Hence `s |-> F(s) + F(s + 1)` also maps `Z_t` bijectively onto `{-h, ..., h}`. Shifting `s -> s - 1` and negating shows that `F(s) + F(s - 1)`, `-F(s) - F(s + 1)`, and `-F(s) - F(s - 1)` all lie in `[-h, h]` and permute `{-h, ..., h}` as `s` ranges over `Z_t`.

**Cases 1 and 2 (Mobius ladders `M_{2nt}` and prisms `P(nt, 1)`).** Set `d = 1` if `n` is odd and `d = 2` if `n` is even, and define on `Z` (writing `i = qn + r` with `0 <= r < n`):

```text
phi(qn + r) = d*q + min(r, n + d - r),        D_i = F(phi(i)).
```

Because `n + d` is even, the peak `(n + d)/2` is an integer, so consecutive steps inside a block change `phi` by `+-1`. At block boundaries `qn + (n - 1) -> (q + 1)n`: for `n = 2` (`d = 2`), `phi(2q + 1) = 2q + 1` and `phi(2q + 2) = 2q + 2` (step `+1`); for all `n >= 3`, `d + 1 <= n - 1`, so `min(n - 1, d + 1) = d + 1` and `phi((q + 1)n) - phi(qn + n - 1) = -1`. Thus `|phi(i + 1) - phi(i)| = 1` for all `i in Z`. Furthermore, `phi(i + n) = phi(i) + d`, so `phi(i + nt) = phi(i) + d*t == phi(i) (mod t)`. Hence `D_i` has period `nt` (and therefore also period `2nt`).

Assign offset `D_i` to each forward cycle edge `(i, i + 1)` (on both outer and inner rings of `P(nt, 1)`, and along the `2nt`-cycle of `M_{2nt}`), and assign offset `-D_{i-1} - D_i` to rung/spoke `i` (`u_i v_i` in `P(nt, 1)` and antipodal chord `{i, i + nt}` in `M_{2nt}`). Because `D` has period `nt`, the two endpoints `i` and `i + nt` of every Mobius chord agree on `-D_{i-1} - D_i`, so the chord offset is well-defined. Because `|phi(i) - phi(i - 1)| = 1`, we have `-D_{i-1} - D_i in {-h, ..., h}`, and at every vertex `i` the three incident offsets sum to `D_{i-1} + D_i + (-D_{i-1} - D_i) = 0`.

Finally, check bijectivity on every base edge's `t` preimages:
- For each prism cycle edge, prism spoke, or Mobius chord, its `t` preimages have indices `i = r + qn` (`q = 0, ..., t - 1`). As `q` advances by 1, `phi(i)` advances by `d in {1, 2}` while the local step sign `phi(i) - phi(i - 1) in {+1, -1}` stays constant in `q`.
- For each Mobius cycle edge, its `t` preimages have indices `i = r + 2qn` (`q = 0, ..., t - 1`), so `phi(i)` advances by `2d in {2, 4}`.

Because `t` is odd, `gcd(d, t) = gcd(2d, t) = 1`. By the bijection properties of `F(s)` and `-F(s) - F(s +- 1)`, every block receives all `t` offsets in `{-h, ..., h}` once.

**Case 3 (General congruence covers `P(nt, K)`).** Set `D_i = F(i)` (period `t`, hence period `nt`). Assign offset `D_i` to outer edge `u_i u_{i+1}` and `-D_{i-1} - D_i` to spoke `u_i v_i`. Because `0 < 2K < nt`, `2K != 0 (mod nt)`, so every undirected inner edge has a unique forward representation `v_i v_{i+K}`. Assign offset `D_i` to `v_i v_{i+K}` when `K == 1 (mod t)`, and `D_{i-1}` when `K == -1 (mod t)`.
- At every outer vertex `u_j`, the incident offsets are `D_{j-1} + D_j + (-D_{j-1} - D_j) = 0`.
- At every inner vertex `v_j`, when `K == 1 (mod t)` the incoming edge `v_{j-K} v_j` has offset `D_{j-K} = D_{j-1}` and the outgoing edge `v_j v_{j+K}` has offset `D_j`; when `K == -1 (mod t)` the outgoing edge `v_j v_{j+K}` has offset `D_{j-1}` and the incoming edge `v_{j-K} v_j` has offset `D_{j-K-1} = D_j`. In both cases the incident offsets sum to `D_{j-1} + D_j + (-D_{j-1} - D_j) = 0`.
- The `t` preimages of each base edge have index `i` running over a single residue class modulo `n` (`i == r (mod n)` for outer/spoke and `+k` inner edges; `i == r + k (mod n)` for `-k` inner edges). Because `gcd(n, t) = 1`, stepping by `n` traverses `Z_t` bijectively, so every block receives all `t` offsets in `{-h, ..., h}` once.

In all three cases, `chi_la <= 3`, and Section 1.1 gives `chi_la >= 3`, proving `chi_la = 3`. All 221 tested lift instances in `data/lifts.csv` confirm the implementation edge-for-edge.

## 3. Bounded Search Implementation Notes

The C++20 solver (`verifier/search.cpp`) is used solely to generate positive upper-bound witnesses; no lower bound relies on bounded search exhaustion. It samples proper 3-colorings and feasible weight triples and branches on unused labels using 64-bit bitmasks, intersecting the unused-label mask with its reflection about the required pair sum when two incident edges remain and forcing the unique label when one remains. Because of the final loop increment, a 200,000-trial cap may report `trials=200001`. An early pilot had a branch-priority sentinel too small for `m >= 20`; its inconclusive cases were discarded (logged in `data/dead_end_ledger.csv`) and rerun with corrected code. Every accepted witness passes the independent verifier `verifier/verify.py`.
