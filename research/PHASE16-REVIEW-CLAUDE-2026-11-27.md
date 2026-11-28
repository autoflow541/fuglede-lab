# Phase 16 independent review (Claude, November 27, 2026)

Labels: Verified (run here), Derived (argued here), Unverified (not checked), Proposal.

## 1. Runs
- `python gpu/verify_phase16.py`: passes (run from the unzipped package and from the repo clone). Reports 10 and 15 primitive_unresolved = 0; sizes 20, 30, 60 unresolved (12, 34, 26 primitive cases left).
- `python gpu/verify_n180_complete.py`: "all finite obligations verified".
- New unit tests pass: test_n360_signature_proof (5), test_general_support_proof (3), test_rank_constraints, test_coupled_sieve (4).
- Import note: only gpu/coupled_proof.py and gpu/verify_coupled_certificates.py differ from the previous branch (apart from line endings); 54 files are new.

## 2. Mathematical audit

Galois block-rank lemma (GALOIS-BLOCK-RANK-LEMMA.md): Derived, correct. Checked each step: (i) Galois conjugation of H H* = mI by units g_u = 1 mod s, 1 + pu mod p^e; (ii) the DFT in u gives vanishing sums of H_{a,l} conj(H_{a',l}) over l in each residue class mod p^(e-1-v), v = v_p(a-a') < e-1; (iii) for a, a' in different classes mod p^r and r + t <= e these classes refine l mod p^t, so Q_j = H_j H_j* is block diagonal; (iv) Q_j^2 = m Q_j because columns are orthogonal, so each diagonal block B has B^2 = mB, eigenvalues 0 or m, trace in mZ; (v) the trace of block i is a_i b_j. So m divides a_i b_j. Originality: I could not find this statement in the papers I could search (Malikiosis, KMSV, Shi, Zhang, FKMS), but I did not read their full texts. No novelty claim.

Consequence (Derived): if m is prime and p^2 divides N, then A or L lies in one residue class mod p, so (N, m) reduces to (N/p, m) (translate, divide, project; tilings lift). Iterating, a spectral set of prime size in any Z_N tiles provided the square-free case does. With Tan-Zhang Thm 1.1 (arXiv:2610.02218, unverified proof) this would give: every spectral set of prime cardinality in a finite cyclic group tiles. Not found stated in the search results; a 2025 preprint by Zhou (arXiv:2509.23752, unread) treats prime-size tiles in Z^d, the other direction.

Signature argument (N360-SIGNATURE-PROOF.md):
- Section 2 (T1 and T2 give a tiling with an explicit digit complement): Derived, correct; it is Coven-Meyerowitz Theorem A with an explicit B. Checked |B| = N/m via T1, vanishing of the B transform at every order with a missing prime-power level, and the convolution argument.
- Section 3 (E_d >= phi(d) outside the signature): correct (nonzero algebraic integer, norm >= 1, AM-GM).
- Delsarte dual: correct. Checked the sign convention and the weights inequality against x_d, c_d(N/e).
- Section 5 (descent when a set lies in one residue class): correct, same argument as above. Reduced orders for 360 are 180, 120, 72; size 15 at 120 has index 8; sizes 10 and 15 at 72 are excluded by KMSV as well.
- The maximal_bad covering argument (Section 1): read the code, logic is consistent. Not independently re-implemented here.

N180-COMPLETE-PROOF.md:
- Section 2 (prime-power index): correct; matches my independent proof from Phase 10.
- Section 4 (projection to Z_36 when 5 does not divide m): correct, and the tiling lifts through the injective projection.
- Section 3 (sizes 10, 15, 30): the reduction is correct. A tiles Z_180 if there is T0 in Z_36 of size 180/m with difference orders avoiding the within-layer support D, because then (A-A) and (5T0 - 5T0) meet only in 0 and the sizes multiply to 180. I recomputed from scratch (scripts/audit-n180-minimal-bad-supports.py, exact clique search) the permitted supports and found minimal bad supports 8, 8, 6 for m = 10, 15, 30, matching the 8, 8, 6 in the document. The certificates that exclude them are checked by the repo verifier, not re-derived here.
- Section 5 (tile to spectral): relies on Laba-Londner Corollary 6.2 (Forum Math Pi 10:e8, 2022). I could read only the introduction of the companion arXiv:2106.14044, which paraphrases that corollary as: A + B = Z_M with |A| and |B| sharing at most two distinct prime factors implies both satisfy (T2). If "share" means common prime divisors, M = 180 qualifies (5 divides |A||B| only once). The statement of Corollary 6.2 itself and the "Theorem 3.5(II)" of Malikiosis cited next to it were not verified.

## 3. Sizes 20, 30, 60 at N = 360

No proof here. What I found:
- m = 20 and 10: 3 does not divide m, so neither set has a pure 3-power-order difference, and both inject into Z_40. If the image is spectral in Z_40 (a p^n q group, known), A tiles. The missing step is the Z_9 elimination (prime-power extension of Tan-Zhang), unproved. Small-case check: no violations in 10 groups.
- The N180 method (balanced five-layers, then a finite list of permitted within-layer supports, then a complement T0 in Z_72) applies at 360 because 5 divides 360 exactly. I computed the minimal bad supports (scripts/audit-n360-local-supports.py): m = 10: 24, 15: 19, 20: 27, 30: 46, 60: 16. The balance step (E_5 >= 10 infeasible) did not finish in 90 s per size for m = 20, 30, 60 with the base coupled model (scripts/n360-balance-attempt.py). So this route is finite but needs certificate runs not done here.
- A stronger model for these runs is available: balanced layers fix the total within-layer pair count at 5 binom(m/5, 2), and the rank constraints of Phase 15 can be added.

## 4. Open items
- Independent review of every certificate-excluded case still rests on the repo verifiers, which share a derivation with the producers. My soundness test of the Phase 9 model (61,708 spectral pairs) covers that model, not the Phase 15/16 extensions.
- Laba-Londner Corollary 6.2 and Malikiosis Theorem 3.5(II): read the statements.
- The GPU is not the bottleneck: the open steps are LP/ILP certificate searches (CPU, HiGHS) and mathematics, not enumeration.
