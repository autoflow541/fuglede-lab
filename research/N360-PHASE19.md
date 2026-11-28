# Phase 19 — arbitrary odd primary projection and rank-one refinement

## Main mathematical candidate

`ODD-PRIME-POWER-ELIMINATION.md` extends odd coordinate deletion from prime squares to every cyclic odd prime-power factor with prime coprime to the pair size and the other group's exponent. The proof isolates a digit of the column coordinate by Galois averaging; the resulting independent phase family allows iterative use of the cyclotomic block rigidity lemma. Astra independently re-derived the argument and found no algebraic gap; 285 exact pairs across odd prime powers through 3^5 and 5^3 were checked, including every phase vector and the projected matrices. These are model reviews and finite checks, not a human-refereed theorem. No priority claim. As a consequence, all prime-cardinality spectral sets in cyclic groups are covered by a separate descent corollary, subject to proof review. The even primary case is not addressed.

## Direct-support proof campaign, N360 size30

The 46 minimal local support obstructions were tested with a 35-second per-case budget in the ranked coupled model. Three have rational exclusion certificates; 43 remain. The five-layer balance test ran to 240 seconds and timed out. Claude reports a separate longer run; its results are not counted here.

## Rank-one refinement (Astra's suggestion)

In the Galois block-rank lemma, the rectangular submatrix for row residue layer A_i mod p^r and column residue layer L_j mod p^t has rank |A_i|*|L_j|/m whenever r+t<=e. Indeed the corresponding diagonal block of Q_j=H_jH_j* is a scaled projection, and that diagonal block equals H_ij H_ij*. If its rank is one, all two-by-two minors of H_ij vanish. The character entries are nonzero, so this is exactly N | (a−a')(l−l') for every pair in the two layers. Equivalently N | g_A g_L, where g_A=gcd(N, differences of A_i) and the analogous g_L; equivalence follows prime by prime from the minimum valuation of all differences (including the gcd with N).

Example at N360,m30: a parity layer A_i of size 10 and a mod-four layer L_j of size 3 form a rank-one block. A_i must lie in a single residue class modulo at least one of 4,3,5: if it hits both mod-four children and is unconstrained mod3 and mod5, its gcd of differences with N can only be 2, whose annihilator has size 2 and cannot accommodate the 3 distinct L_j elements. Thus if the A layer splits across the two mod-four children, it must be constant mod3 or mod5. This local constraint is not implied merely by the earlier p-primary rank-count profiles.

Implementation enumerates all 898 compatible binary mod2/mod4 occupancy profile pairs modulo interchanging parity groups or children. For each parity layer of size a and each opposite mod4 layer of size b with ab=m, it enumerates allowed even divisors g of N with a≤N/g and the exact mod-four split condition; it requires some potential opposite gcd k divisible by 4 satisfying b≤N/k and N|gk. Actual gcds satisfy all these constraints. Multiple opposite layers impose simultaneous necessary conditions; no assumption of simultaneous realizability is made. For each such g and d∈{6,10}, a layer in one residue mod g can occupy at most d/gcd(d,g) residue classes mod d, so its within-layer pair count mod d is bounded below by the balanced pigeonhole count. Sum these lower bounds within each parity layer, minimize over allowed g, and add the two parity layers. Because d is even, there are no cross-parity contributions to t_d. Do the symmetric calculation on L. This yields exact lower bounds on t6+t10 conditional on the four rank-compatible counts t2(A),t4(A),t2(L),t4(L). The 30 most useful integer directions from an approximate convex hull were chosen; all lower bounds in those directions are recomputed exactly from the finite admissible profiles. Include the swapped 30 directions as well. 60 exact additional cuts. Tests use 11 independently verified primitive spectral-pair witnesses from the RTX billion-run signature cache, in both orientations, with exact producer/verifier agreement and a check that all chosen directions improve the previous relaxed bound.

The first 12 rank-one direct-support retries (50 seconds each) and the rank-one balance retry (120 seconds) did not certify any additional case. All are recorded as unknown. Thus the three new direct certificates are genuine progress but the stronger constraints have not yet closed additional cases; it is premature to claim an improved computational time bound.

## Reproduce

- `python gpu/verify_coupled_certificates.py research/n360-phase19-certificates-2026-11-27.json.gz`
- `python -m unittest discover -s gpu -p test_rankone_bounds.py`
- `node scripts/test-prime-power-projection.cjs`
- `python gpu/verify_phase18.py` verifies earlier obligations using the same standalone verifier.

## Musical experiment

`scripts/make-fuglede-doom-midi.py` maps a verified 72-step Vuza canon to six independent instrumental MIDI tracks (two distorted guitars, bass and three percussion lanes), B minor, 3/4, 72 BPM, four cycles of six bars. The exact 72-step pattern repeats four times, and the pitches and dynamics are an artistic mapping of the spectrum. The original composition is not a claim that a Fourier spectrum is a musical scale.
