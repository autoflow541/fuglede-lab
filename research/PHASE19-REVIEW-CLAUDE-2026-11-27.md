# Phase 19 independent review (Claude, November 27, 2026)

Labels: Verified (run here), Derived (argued here), Unverified, Proposal.

## 1. Runs (Verified)
verify_phase16, 17, 18 and verify_n180_complete pass on the merged main plus this patch. test_rankone_bounds and test_n360_signature_proof (10 tests) pass. `node scripts/test-prime-power-projection.cjs`: 285 exact pairs pass. The 3 Phase 19 certificates verify. New code scanned: no network or process calls except a `node -e` subprocess in test_rankone_bounds.py for the JS tests.

## 2. Odd prime-power elimination (ODD-PRIME-POWER-ELIMINATION.md)
Statement: H finite abelian, exponent coprime to an odd prime p; (A, L) an m-point spectral pair in H x Z_(p^e), p not dividing m. Then the projections to H are injective and form a spectral pair.

Audit (Derived): I re-derived Steps 1 to 3 and found no gap.
- Step 1: with r = v_p(a - a'), u = (a-a')/p^r, q = e-r-1, orthogonality reads sum C conj(C') zeta_(p^(q+1))^(ub) = 0. The Galois maps zeta_(p^e) -> zeta_(p^e)^(1+pt) (fixing Q(zeta_n)) multiply the summand by zeta_(p^q)^(utb); a DFT over t in Z_(p^q) isolates each class b = c mod p^q, giving sum over the class of C conj(C') zeta_p^(u b_q) = 0, and zeta_p -> zeta_p^v gives every nonzero multiple of u.
- Step 2: for any nonzero t = (t_0..t_(e-1)), the matrix F(t) with phase zeta_p^(sum t_k a_k b_(e-1-k)) is Hadamard: digits k < r cancel in a row inner product; the digit k = r twists b_q by the nonzero coefficient t_r (a_r - a'_r); digits k > r involve b_(e-1-k) with index < q, so they are constant on each class mod p^q. Each class sum is zero by Step 1.
- Step 3: the phase-elimination lemma (re-derived in my Phase 17-18 note: Q_b^2 = m Q_b, same off-diagonal part B, p (B^2)_off = m (p-2) B, B = 0 by p-adic descent) removes t_0, then t_1, and so on, with the row label a_k and column label b_(e-1-k) in F_p. At the end C = F(0..0) is Hadamard, so the projections are injective and C is the character matrix of the projected pair.
Limits: p odd (m(p-2) = 0 at p = 2) and p not dividing m. Numerics: 285 exact pairs (3^5, 5^3, 7^2); weak evidence only.

Prime-cardinality corollary (Derived): I re-checked the descent. For prime m, if p^2 divides N, the block-rank lemma gives m | a_i b_j; if both sets met two layers mod p, both a_i, b_j < m with m prime, a contradiction; so one set lies in a residue class mod p, and (N, m) reduces to (N/p, m) with the tiling lifting. After reaching square-free N, the theorem removes every odd prime other than m. What remains is Z_m or Z_2m (m odd) or Z_2 (m = 2). Z_2m: no difference of order 2 can occur at odd cardinality, so A is injective mod m and tiles with {0, m}. So every spectral set of prime cardinality in a finite cyclic group tiles. I found no error. Not independent of correctness of the block-rank lemma and the theorem above, both re-derived by me but not human-refereed. Priority: unknown; Tan-Zhang's text (as summarized in PHASE19-LITERATURE-REVIEW.md) states the exponent-p case only.

## 3. Rank-one refinement
Derived, correct: the rank of the block H_ij is |A_i||L_j|/m (diagonal block of a scaled projection), and rank one means all 2x2 minors vanish, i.e. N divides (a-a')(l-l') for all pairs in the two layers, equivalently N | g_A g_L by minimum valuations prime by prime. I did not re-derive the 898-profile enumeration or the 60 hull cuts.

## 4. N=360, size 30
- Phase 19: 3 of 46 direct supports certified in 35 s each (all verified).
- My earlier run (300 s per support, scripts as in research/N360-M30-PARTIAL-CLAUDE-2026-11-27.md, branch m30-partial): 32 of 46 certified, all verified; the 3 Phase 19 supports are among them. 14 remain: 12,18,24,36,72; 2,12,24,36; 2,12,72; 3,18,36; 3,18,72; 3,36,72; 6,12,18,24,36; 6,12,18,72; 6,12,36,72; 6,24,36,72; 6,9,12,18,24; 6,9,12,24,36; 6,9,12,72; 6,9,18,24,72.
- A longer run (900 s each, rank-one and ranked models) was started on those 14; see the follow-up note if it finishes.

## 5. Literature and deployment notes
- Phase 19's literature review reports it read Tan-Zhang in full and confirms the exponent-p statement only. That is a search-based statement, not a priority proof. Zhou arXiv:2509.23752 is the other direction (prime-size tiles).
- The review says an owner-private copy of the web app was published at a chatgpt.site address. I did not check that URL. GitHub Pages for this repo is still not deployed (plan does not support private repos).
