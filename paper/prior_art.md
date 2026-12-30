# Prior Art, Attribution, and Literature Search Coverage

**Audit date:** 30 December 2026

This document summarizes the closest published and preprint literature on the edge-only local antimagic chromatic number `chi_la`, explicitly distinguishes related invariants, attributes all prior results and precursors, and records the bounded coverage and known gaps of our literature search. **Worldwide priority is unconfirmed:** "not found" in a bounded search is not a proof of global priority.

## 1. Closest Prior Art and Attribution

1. **Baca, Semanicova-Fenovcikova, and Wang (2021) - Odd-lift precursor:**
   M. Baca, A. Semanicova-Fenovcikova, and T.-M. Wang, "Local Antimagic Chromatic Number for Copies of Graphs," *Mathematics* 9 (2021), 1230 (27 May 2021), [doi:10.3390/math9111230](https://doi.org/10.3390/math9111230).
   Theorem 11 proves `chi_la(mG) <= chi_la(G)` for any 3-regular graph `G` with chromatic index 3 and odd `m`, using `m`-label block replacement, zero-sum vertex offsets via a proper 3-edge-coloring, and the weight map `w -> m*w + (3 - 3m)/2` (Equation (4)). Setting `t = m = 2h + 1`, this weight map is identically `w -> t*w - 3h`. Our Theorem 2 in [proofs.md](proofs.md) extends this technique from disconnected copies `mG` to connected cyclic covers (`P(nt, 1)`, `P(nt, K)`, `M_{2nt}`), replacing the 3-edge-coloring hypothesis with periodic offset waves and congruence conditions for twisted inner rings.

2. **Lau, Shiu, and Ng (2018/2021) - Lower bound and Mobius ladder conjecture:**
   G.-C. Lau, W.-C. Shiu, and H.-K. Ng, "On Local Antimagic Chromatic Number of Cycle-Related Join Graphs," [arXiv:1805.04888](https://arxiv.org/abs/1805.04888) (13 May 2018); *Discussiones Mathematicae Graph Theory* 41 (2021), 133-152, [doi:10.7151/dmgt.2177](https://doi.org/10.7151/dmgt.2177).
   - **Lemma 2.1** establishes that a 2-coloring requires unequal bipartition parts, yielding the generic lower bound `chi_la >= 3` for equal-sided bipartite and connected cubic graphs.
   - **Theorem 3.11** proves `chi_la(M_{2n}) = 3` for all odd half-orders `n >= 3` (e.g., `M_6, M_{10}, M_{14}, M_{18}, M_{22}, ...`).
   - **Conjecture 3.2** conjectured `chi_la(M_{2n}) = 4` for all even half-orders `n >= 4` (`M_8, M_{12}, M_{16}, ...`).

3. **Kang (2026) - Refutation of Conjecture 3.2 (`M_8` and `M_{12}`):**
   M. Kang, "Three induced colours on the Mobius ladder M_12," [MathDB 2611.00060v1](https://mathdb.com/abs/2611.00060) (7 November 2026).
   Kang refuted Conjecture 3.2 by constructing explicit 3-weight witnesses for `M_{12}` and `M_8`, identifying the error in Theorem 2.4 of arXiv:2203.06594 regarding `M_8`, and noting that bounded searches for `M_{16}` and `M_{20}` were inconclusive and that no general upper bound of 3 was proved. MathDB currently lists Kang's submission as unverified; our independent verifier re-verifies `M_8` and `M_{12}`, and both are excluded from our novelty claims. Our contribution provides explicit 3-weight certificates for `M_{16}`, `M_{20}`, `M_{28}`, and `M_{32}` together with infinite odd-lift counterexample families `M_{2nt}` (`n in {4, 6, 8, 10, 14, 16}`, odd `t >= 1`).

4. **Lau and Shiu (2022/2023) - Regular graphs of order at most 8:**
   G.-C. Lau and W.-C. Shiu, "On Local Antimagic Chromatic Number of Regular Graphs," [arXiv:2203.06594](https://arxiv.org/abs/2203.06594) (13 March 2022); *Acta Mathematica Hungarica* 169 (2023), 108-133.
   Theorem 2.1 establishes `chi_la(P(3, 1)) = 3` and Theorem 2.3 establishes `chi_la(P(4, 1)) = 4` (for `C_4 x P_2`). Both are marked as previously known in our headline table and used for calibration. The paper stops at order 8 and contains neither Petersen `P(5, 2)` (order 10) nor Durer `P(6, 2)` (order 12).

5. **Foundational local antimagic literature:**
   S. Arumugam, K. Premalatha, M. Baca, and A. Semanicova-Fenovcikova, *Graphs and Combinatorics* 33 (2017), 275-285, [doi:10.1007/s00373-017-1758-7](https://doi.org/10.1007/s00373-017-1758-7); J. Haslegrave, [arXiv:1705.09957](https://arxiv.org/abs/1705.09957) (existence for every connected graph other than `K_2`).

6. **Related circulant and regular-graph papers (distinct scope):**
   - L. Uma and G. Rajasekaran, *Heliyon* (July 2024), PMC11263644 (Theorem 2.1 gives value 3 for even-regular bipartite circulants; does not cover cubic graphs).
   - G.-C. Lau, K. Premalatha, W.-C. Shiu, and M. Nalliah, *Proyecciones* 42(5) (2023), 1307-1332 (circulants joined with null graphs or cycles with chord lengths strictly below half the order, excluding Mobius ladders).

## 2. Explicit Distinction from Related Invariants

To prevent confusion with known results under different labeling models:

- **Total local antimagic chromatic number (`chi_lat`) vs. edge-only (`chi_la`):**
  In the total variant `chi_lat`, both vertices and edges receive labels from `{1, ..., |V| + |E|}`. Hasan, Slamin, and Dafik (2018) (as cited in Slamin's Universitas Jember lecture slides on "Local Antimagic Coloring of Graphs", where the summary table explicitly marks `chi_la` as `"?"` for prisms and Mobius ladders while listing `chi_lat`) determined `chi_lat` for prisms and Mobius ladders. Similarly, local super antimagic total coloring of `P(n, k)` for `k = 1, 2` was studied in *Barekeng: Jurnal Ilmu Matematika dan Terapan* 15(4) (2021), 651-658, [doi:10.30598/barekengvol15iss4pp651-658](https://doi.org/10.30598/barekengvol15iss4pp651-658). Those total-labeling results do not imply or determine the edge-only parameter `chi_la` studied here.
- **Modular irregularity strength:**
  Lyle ([doi:10.5281/zenodo.25790943](https://doi.org/10.5281/zenodo.25790943)) studies modular irregularity strength of Cartesian products `C_m [] H` for cubic graphs `H`, which assigns edge weights from `{1, ..., k}` (allowing repeated labels) to make all vertex sums distinct modulo `|V|`, a distinct invariant from edge-only local antimagic chromatic numbers (bijective edge labels in `{1, ..., |E|}` with proper coloring of adjacent vertex sums).
- **Adjacent-vertex-distinguishing (AVD) and neighbor-sum-distinguishing (NSD) edge colorings:**
  Proper edge colorings allowing repeated colors on non-incident edges (e.g., Joret & Lochet, arXiv:1804.06104; Flandrin et al., doi:10.1007/s00373-012-1191-x) are different invariants; no AVD or NSD claims are made here.

## 3. Bounded Literature Search and Coverage Gaps

### Venues Checked

| Venue | Scope Checked | Outcome |
|---|---|---|
| arXiv | All 37 results for `"local antimagic"` downloaded and searched in full text for graph names; titles of 2025-2026 `"antimagic"` submissions screened | No match for the 28 new `P(n, k)` pairs, `M_{16}`, `M_{20}`, `M_{28}`, `M_{32}`, or connected cyclic lifts |
| Crossref | Title queries containing `"local"` and `"antimagic"` | No match by title |
| DataCite & Zenodo | Title and phrase queries for `"local antimagic"` and creator checks | No match (2026 records concern cycles, lexicographic products, total labelings, or different invariants) |
| Semantic Scholar | Papers citing `1805.04888`, `2203.06594`, and `math9111230` | No match by title |
| Gallian Dynamic Survey | 28th edition (30 October 2025), local antimagic sections | No match seen |
| MathDB | Kang (`2611.00060v1`) PDF, problem page, and indexed site search | Only Kang (`M_8`, `M_{12}`) relevant |
| HAL, OEIS, MathOverflow, Math StackExchange | API and site searches for `"local antimagic"` / `"antimagic"` | No matching results |
| Hexagon & rStation | Site searches for `"local antimagic"` | Hexagon entries concern total labelings; no match on rStation |
| GitHub & ResearchGate | Code, repository, PR, and indexed title searches | Open PR 27 in `Javiops/open-lemma` concerns disconnected copies `mG`; no match for our target values |

### Explicit Coverage Gaps

Because of the following search limitations, **worldwide priority is unconfirmed**:

1. **OpenAlex API quota:** OpenAlex queries failed during the audit window due to daily quota exhaustion.
2. **Paywalled literature:** Many Crossref entries (including AIP conference proceedings, JDMSC, and other paywalled journals) were screened by title and abstract only rather than full text.
3. **Indirect access to Hasan, Slamin & Dafik (2018):** That paper was inspected only through Slamin's lecture slides rather than the full conference/journal PDF.
4. **Regional theses and grey literature:** Indian and Indonesian theses and institutional repositories were covered only through general web indexing.
5. **Version comparison:** The published journal version of Lau, Shiu & Ng (`doi:10.7151/dmgt.2177`) was not compared line-by-line against the arXiv preprint (`1805.04888`), and private or unindexed preprints are invisible to public searches.
