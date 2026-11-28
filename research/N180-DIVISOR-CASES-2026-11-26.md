# N = 180 divisor cardinalities (Claude, November 26, 2026)

Z_180 = Z_36 x Z_5. Labels: Derived (argued here, not published), Conditional (uses Tan-Zhang arXiv:2610.02218 Thm 2.3, checked by GPT and tested, not peer reviewed), Proposal.

## Settled
- Non-divisor sizes: sieve plus Phase 9 certificates (11 of 11), unconditional. Conditional cross-check: Thm 2.3 drops the prime 5, then Z_36 has S->T (Kiss-Malikiosis-Somlai-Vizer, arXiv:1807.02844, Thm 2.5).
- Divisor sizes with 5 not dividing m (1,2,3,4,6,9,12,18,36): Conditional. Drop 5 to get a spectral pair (A', L') in Z_36. A' tiles Z_36 by KMSV. A is a graph over A' (injective projection), so A + (B' x Z_5) = Z_180 for any complement B' of A'. So A tiles.
- m = 5 and m = 180: Derived, unconditional (m=5: orders of differences must be divisible by 5, so A is a complete residue system mod 5, and Z_36 x {0} is a complement).

## Open: m in {10, 15, 20, 30, 45, 60, 90}
Write m = 5k, k | 36, A = union of A_y x {y} (y in Z_5), L = union of L_mu x {mu}, s_y(t) = sum over A_y of e(at/36).

Lemma 1 (layer rigidity, Derived). If l=(l0,mu), l'=(l0',mu') in L with mu != mu', then s_y(l0-l0') is the same for all y. Reason: Phi_5 is irreducible of degree 4 over Q(zeta_d), d | 36, so a polynomial of degree <= 4 in zeta_5 vanishing at a primitive 5th root has all five coefficients equal. If t = 0 occurs, all |A_y| = k. Same statement with A and L swapped. Tested exhaustively on Z_20 (m=5,10), Z_30, Z_40, Z_45 (m=5): 0 failures over 41,000+ spectral pairs.

Lemma 2 (Derived). If 5 | m, then neither A nor L lies in a single Z_5 layer. Proof: if L lay in one layer, the rows indexed by L would be orthogonal against the multiset A mod 36, so columns are orthogonal, so A mod 36 is injective and (A mod 36, L) is a spectral pair of size m in Z_36, forcing m | 36, contradicting 5 | m. Same for A. Observed in all test pairs above.

Lemma 3 (sufficient tiling criterion, Derived). If every A_y tiles Z_36 with one common complement C, then A + (C x {0}) = Z_180, so A tiles.

Observation: in every tested spectral pair (Z_20 m=10, Z_30, Z_40, Z_45) all five layers have equal size k. Not proved.

## Proposed route to spectral -> tile for m in {30, 60, 90}
1. Prove all |A_y| = |L_mu| = k from Lemma 1 plus a counting argument on which layer differences occur.
2. Show each A_y is spectral in Z_36 or at least tiles it (Z_36 has Fuglede), then find a common complement (Lemma 3).
3. m in {10,15,20,45} also fall if Tan-Zhang elimination extends to Z_{p^2}. Small-case test (10 groups, about 100,000 pairs): no violations. Unproved.

## Phase 10 review (Claude, November 26, 2026)

Prime-power index lemma (GPT): if N/m = p^j and (A, L) is a spectral pair in Z_N with |A| = m, then A tiles Z_N. Independent proof (Derived, complete):
1. Write N = p^e s, p not dividing s, so m = p^(e-j) s. Let K be the set of i with Phi_(p^i) dividing P_L. Then p^|K| divides P_L(1) = m, so |K| <= e-j.
2. Differences of A inside one coset of the Sylow p-subgroup have order p^i with i in K, so each fibre A_sigma has pairwise difference valuations in V = {e-i : i in K}. Branching only at |V| levels gives |A_sigma| <= p^|V| <= p^(e-j). There are s fibres and m = s p^(e-j), so equality holds everywhere: |V| = e-j and every fibre has exactly p^(e-j) points.
3. Let B be the set of p^j elements (in the Sylow subgroup, scaled by s) with p-adic digits free at positions not in V and zero at positions in V. In each fibre, A_sigma + B is injective (a difference of two A points has valuation in V, a difference of two B points has valuation outside V) and has size p^e, so it is the whole fibre. B is the same for every fibre, so A + B = Z_N.
Numerical check of the construction: every spectral pair with prime-power index in Z_12, Z_16, Z_18, Z_20, Z_24 (16,000+ pairs): A + B = Z_N, 0 failures. This settles m = 20, 45, 60, 90 at N=180 unconditionally (indices 9, 4, 3, 2).

E5 balanced-layer certificates (GPT): the identity E_5(A) = 5 sum (a_y - m/5)^2 is correct, so unequal integer layers force E_5(A) >= 10. I re-derived the three infeasibility proofs for m = 10, 15, 30 (model with the E5 row added and swap symmetry removed) and checked them with the standalone verifier's independent constraint matrix: all three verify. Script: scripts/e5-balanced-layers-check.py. So all five layers of A (and of L) have size m/5.

Reductions for the three remaining sizes (Derived):
- m = 10: 3 does not divide m, so neither A nor L has a difference of 3-power order (it would force 3 | m). Both inject into Z_20. If the image of A in Z_20 tiles Z_20 with complement C'', then A + (C'' x Z_9) = Z_180.
- m = 15: same with 2: A and L inject into Z_45, and a tiling of the image lifts with a factor Z_4.
- m = 30: no such injectivity (2, 3, 5 all divide m).
- In both m = 10 and m = 15 the missing piece is that the image is spectral (a Z_9 or Z_4 elimination step, the prime-power extension of Tan-Zhang).

Common complements for balanced layers of size k = 2 (m = 10), Derived: a pair {u, v} tiles Z_36 iff 4 does not divide v - u, which holds because A injects mod 20. If all five layer differences are odd, C x {0} with C = {x : x mod 4 in {0, 2}} is a common complement. If all are even mod 4 (difference 2), use C = {x : x mod 4 in {0, 1}}. A mix of the two types has no common C x {0}: a complement of {0,1} is a coset of the evens or odds, a complement of {0,2} must pick alternate elements inside each coset of <2>. Data: all 528 spectral 10-sets in Z_20 containing 0 have five layers of size 2 and all layers of one type (512 odd, 16 even), never mixed. A proof that mixed types cannot occur would finish m = 10 up to the spectral step above. Sizes k = 3 and 6 not analysed beyond the reductions.

Open citation check: GPT cites Laba-Londner Cor 6.2 (subgroup reduction) for tile-to-spectral at N=180. A subagent could not read T2-even.pdf, and the arXiv abstract of 2106.14044 covers periods (p_i p_j p_k)^2 with odd primes, which does not include 180. Unverified.
