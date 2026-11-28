# N=360, size 30: all 46 direct supports certified (Claude review, November 27, 2026)

## Result (Verified)
- Minimal bad within-layer supports for m=30 in Z_72 (repo clique code): 46.
- Covered by exact certificates that pass the standalone verifiers: 46 of 46.
  - 44 from Claude's runs (research/n360-m30-direct-partial-2026-11-27.jsonl.gz, research/n360-m30-round2-900s-2026-11-27.jsonl.gz), checked with gpu/verify_coupled_certificates.py.
  - 2 from GPT's Phase 20 package: 3,18,36 (1,632 leaves) and 3,18,72 (1,496 leaves), checked with `python gpu/phase20_last_two.py --verify research/n360-phase20-last-two-direct-certificates.json.gz` ("Verified 2 exact proof trees").
- Every certificate uses a direct-support mode (ranked_direct_support or rankone_direct_support). In the standalone verifier the five-layer balance rows are added only in the balanced_support and unbalanced_5 modes, so none of the 46 assumes balance.

## Audit of the Phase 20 cuts (Derived)
- Zeros of L at 3, 18 and 36 (or 72): the product of the three cyclotomic factors reduces modulo Phi_9 to a polynomial with coefficients divisible by 4, so sibling mod-9 counts inside each mod-3 class (10 points each) are congruent mod 4. The only such split of 10 is (2,2,6). Independently confirmed by exact integer feasibility (scripts/check-mod9-226-constraint.py).
- At mixed orders 9k with k = 2 and k = d/9, Phi_9 stays irreducible over Q(zeta_8), so the three sibling evaluations (in Q(zeta_k)) are equal; in the basis zeta_k^j, j < k/2, that is equality of first-half minus second-half count differences. This matches `evaluations()`.
- Each mod-72 class holds at most 5 points of Z_360, matching the capacity bound in `counts()`.
- Pair counts at moduli 6, 12, 24 (within a mod-3 class) and 18, 36, 72 (within a mod-9 class) are enumerated exactly per parent; each cut is 3 times the maximum over the enumerated parent tables, a valid upper bound. t_9 = 3(1+1+15) = 51 is forced.
- Checks: a certificate with one Farkas weight removed is rejected; relabelling a certificate as "balanced" is rejected; the certificates do not verify without the new cuts (the cuts are needed).

## What this gives, and what it rests on
For a primitive spectral pair of size 30 in Z_360, every possible within-layer support contains a certified-impossible one, so a complement in Z_72 exists and A tiles. Nonprimitive pairs descend to N=180 (N180 proof candidate), N=120 (prime-power index 4) or N=72 (tree bound: at most 18 points). So spectral-to-tile at N=360, m=30 is a computer-assisted proof candidate.
It rests on: the Phase 16-19 reductions (primitive descent, Galois block-rank and rank-one lemmas, the direct-support tiling argument) and the N180 proof candidate. All were re-derived by AI reviewers only; none has been refereed by a human mathematician. No novelty claim.
