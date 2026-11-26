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
