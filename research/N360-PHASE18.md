# Phase 18 — direct local support proof at size 60 and odd-prime-square elimination

**Status:** New complete finite proof candidate for spectral-to-tile at N=360, m=60; all necessary certificate checks pass. Additionally, an analytic odd-prime-square elimination proof candidate covers m=20 (and m=10) via Z40; see ODD-PRIME-SQUARE-ELIMINATION.md. The remaining original hard size is m=30 if these results withstand independent review. We make no claim of novelty or publication, and do not assert complete order-360 Fuglede without checking the other qualified size classes from Phase 15.

## Claude audit and independent enumeration

The exact subgroup support enumeration for H=72 independently reproduces Claude's minimal obstruction counts at m=10,15,20,30,60: 24,19,27,46,16. Every test uses a complete clique recursion with a valid greedy coloring bound, not a search-node budget.

For a spectral pair (A,L), let S be the set of difference orders of A occurring inside the subgroup H of order 72. The spectrum vanishes at every such order; Lam–Leung and pure-prime-power valuation bounds give the admissible supports (the same necessary bounds as Phase 16). A complement B inside H with size 360/m and no nonzero difference order in S yields an injective A+B sum map. Counting proves it is a tiling of Z360. Crucially the balance of 5-layers is **not necessary** for this direct tiling argument. Enumerate all admissible supports, retaining only minimal ones for which no such clique can exist; any bad support contains a minimal one.

## Ranked support and balance constraints

The coupled model's Phase 16 Galois rank-profile constraints are extended to direct support, unbalanced five-layer, and balanced direct-support cases. The balance energy gap is E5(A)>=10 if |A| is a multiple of five and the five residue counts are unequal (E5=5 times the sum of squared deviations). For balance exclusions only A is assumed unbalanced; symmetry of the theorem then establishes balance of L. For conditional support exclusions E5(A)=E5(L)=0 is imposed. These models retain the primitive-pair assumption; the independent verifier reconstructs the same integer matrix.

- m60: all 16 direct supports excluded; no balance theorem is needed to use those certificates. Balance also separately certified for primitive pairs, and two redundant balanced-support exclusions verified. For a nonprimitive pair descent gives N180,120,72. At 180 and 120 the tiling indices are prime (3 and 2), so the prime-power-index lemma gives a tiling. At 72 the primary tree bound gives m<=36, excluding size 60. Thus m60 is fully covered without Tan–Zhang.
- m20: primitive balance certified, 10 of 27 balanced supports excluded; 17 timed out. The odd-prime-square projection proof candidate instead reduces this size to Z40, where the published two-prime result applies. The Phase 17 nonprimitive proof remains independently verified.
- m30: balance timed out at 120 seconds; local supports not yet excluded. Nonprimitive descent follows from the earlier N180 proof candidate, N120 prime-power index 4, and the N72 tree bound (m<=18 for m30). Primitive cases remain open.

## Published reverse implication and references

Łaba–Londner, *Combinatorial and harmonic-analytic methods for integer tilings*, DOI 10.1017/fmp.2022.3, Corollary 6.2, PDF p. 24 (https://www.cambridge.org/core/services/aop-cambridge-core/content/view/21F92E36210451C3039EA5CC6D1883E8/S2050508622000038a.pdf/div-class-title-combinatorial-and-harmonic-analytic-methods-for-integer-tilings-div.pdf): in a tiling of Z_M with distinct prime factors p_i, if p_i for i>=3 divides at most one factor cardinality, both factors satisfy T2. The original statement explicitly includes the case n_i=1 for i>=3. Thus this covers N180 and N360, with the singleton prime 5. It is the 2021 preprint arXiv:2106.14042 (NOT the separate 2106.14044 follow-up).

Malikiosis, DOI 10.1017/fms.2022.14, Theorem 3.5(II), p. 7: T1 and T2 for A⊆Z_N imply existence of a spectrum. No restriction on the number of primes in part II. Part I gives tiling. A finite cyclic tiling always gives T1 via cyclotomic factors at the prime powers and |A||B|=N, so the reverse direction for both orders follows. See https://www.cambridge.org/core/services/aop-cambridge-core/content/view/C88B90F8C33116A63C5261E8B6289FBE/S2050509422000147a.pdf/on-the-structure-of-spectral-and-tiling-subsets-of-cyclic-groups.pdf.

## Reproduce

`python gpu/verify_phase18.py` checks the 30 new certificates, the support counts, and the finite size-60 descent obligations. `node scripts/test-prime-square-projection.cjs` checks 790 found spectral pairs at orders 18,36,50, including every independent phase family and projected matrix; these tests support, but do not replace, the analytic proof.
