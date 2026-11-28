# Phase 16 — exhaustive bad-signature reductions at order 360

**Status (2026-11-27):** Computer-assisted spectral-to-tiling proof candidates for cardinalities 10 and 15 in Z_360, with all finite obligations checked exactly, pending independent review of the mathematical reductions (including the earlier Z_180 proof candidate). No assumption of Tan–Zhang is used for these two cardinalities. The cases 20, 30 and 60 remain unresolved. No novelty or publication claim is made.

## Motivation from the billion-trial GPU experiment

The RTX 4060 Ti experiment completed 1,000,000,000 samples in 27,741.625 seconds; 215,074,269 were spectral and had explicit digit tiling complements. The other 784,925,731 were nonspectral. There were no unresolved samples or counterexamples. All 743 distinct positive Fourier signatures satisfied T1 and T2; the stored spectrum witnesses were checked against the exact order masks. Repeats are possible; this experiment is not a proof. The following proof search does not assume any empirical distribution or exclude any signature because it was unobserved.

## 1. Finite maximal bad-signature cover

Let A have m elements and let Z be its set of nontrivial Fourier zero orders d dividing N (equivalently, the relevant cyclotomic polynomial divides its mask polynomial). For a spectral pair (A,L), every nonzero difference of L has order in Z. Lam–Leung excludes d if either m or N-m is not a nonnegative sum of the primes dividing d: the mask of the complement also vanishes at d. For each prime p, at most v_p(m) pure p-power orders belong to Z, because each associated monic cyclotomic polynomial has value p at 1, and their product divides the integral mask polynomial.

Write S_p for the pure p-power orders belonging to Z. T1 means product over p of p^|S_p| equals m. T2 means that every product of one order from each of any selection of distinct primes belongs to Z. Enumerate every admissible S_p of size at most v_p(m); include all allowed mixed orders in a maximal signature. If T1 fails, retain this signature. Otherwise remove one required mixed order for each possible T2 failure. Remove signatures contained in another retained signature. Every admissible bad signature is contained in a retained maximal one, and no admissible good signature is contained in a retained one. This is an exact finite covering argument, not a sampling assumption.

Counts for m=10,15,20,30,60 respectively: 7,5,12,35,57 (116 total).

## 2. Why a good signature gives a tiling

If N=product p^e and T1 and T2 hold, construct B by selecting the digit step N/p^(e-k+1) for every missing pure order p^k (k in 1..e) and allowing digit coefficients 0..p-1 independently. CRT and uniqueness of base-p digits ensure |B|=N/m. At a character of nontrivial order d, either all its nontrivial prime-power factors are in S_p, and T2 makes the A transform zero, or some factor p^k of d is missing, and the corresponding digit sum makes the B transform zero. Indeed the character frequency has p-adic valuation e-k, so its value on N/p^(e-k+1) is a primitive p-th root. Thus the convolution of the indicators has only its constant Fourier coefficient; its constant value is |A||B|/N=1. This gives an exact translational tiling.

## 3. Exact exclusions

For each maximal bad signature U, impose that every difference of L has order in U. For d outside U also impose E_d(A)>=phi(d), where E_d is the sum of squared magnitudes of the Fourier transform over characters of order d. This lower bound follows because the nonzero algebraic integer A(zeta_d) has nonzero integral norm. The product of its squared conjugate magnitudes is at least 1; AM-GM gives the bound. With unordered difference counts x_e, E_d(A)=m phi(d)+2 sum_e x_e c_d(N/e), with c_d the Ramanujan sum. The constraints are integral and appended to the previous coupled autocorrelation model; the standalone checker reconstructs them. All infeasibility claims use rational Farkas certificates over exhaustive integer branches, or exact rational Delsarte dual bounds. Unknowns and numerical solver failures are not counted as exclusions.

Delsarte: for a normalized radial autocorrelation, the nonzero order-class value x_d is nonnegative, the value at 0 is 1, and Fourier nonnegativity implies -sum_d c_d(N/e)x_d <= 1 for each e>1. If nonnegative rational weights y_e satisfy sum_e -c_d(N/e)y_e >= phi(d) for d in U, then |L| <= 1+sum_e y_e. Six of the m=60 masks have bound 40 and are excluded immediately; the proof verifier independently checks all inequalities.

## 4. Joint residue-layer profiles

Use the Galois block-rank lemma in GALOIS-BLOCK-RANK-LEMMA.md. For p^e dividing N exactly, r+t<=e, each product of the occupancy counts of A mod p^r and L mod p^t is divisible by m. For a primitive pair, neither set lies in one residue mod p. Enumerate all weak compositions of m into p^(e-1) layers, aggregate these into coarser p^r layers, compute their gcds and unordered within-layer pair counts. A pair of compositions is rank-compatible exactly when for each r+t<=e, the product of the appropriate two gcds is divisible by m. (The gcd of all cross-products is the product of the gcds.) The resulting finite set of joint pair-count vectors is a necessary relaxation; there is no assumption that every vector is realizable by a spectral pair.

For p=2, e=3, the primitive profile counts are 14,28,196,780,10754. For p=3, e=2, they are 8,16,41,104,461. Direction vectors derived from convex hulls are stored in n360_rank_directions.json, but the validity of the inequalities does not depend on the floating-point hull computation: every lower bound is recomputed as the exact minimum over every enumerated rank-compatible vector. Map each within-layer pair count to the sum of x_d with d dividing N/p^r. These integer inequalities give a much tighter model for the two smaller sizes. The code is audited against naive enumeration on small profiles and exact producer/verifier matrix agreement.

## 5. Descent for sizes 10 and 15

The exact primitive certificates cover all 7 and all 5 maximal bad signatures, respectively. Hence every primitive spectral pair at these sizes has a good signature and A tiles. If a spectral pair is not primitive, one of A or L is contained in a residue class mod a prime p dividing 360. Translate that set into pZ_360, divide it by p, and project the other modulo 360/p. The character matrix is unchanged after removing harmless row/column phases, so orthogonality guarantees both reduced sets still have size m. If A was divided, lift the reduced tiling complement within its subgroup and add a transversal of the p cosets. If A was projected, take the full inverse image of the reduced complement; injectivity on A guarantees the lifted tiling. The only possible reduced orders are 180,120,72.

- Order 180: the earlier complete computer-assisted proof candidate was re-verified, with no unresolved finite obligations.
- Order 120, size 10: all seven maximal bad signatures have unconditional exact rational exclusion certificates, so the digit construction applies. For size 15 the index is 8, covered by the prime-power-index lemma.
- Order 72: both sizes 10 and 15 have exact unconditional coupled infeasibility certificates (one Farkas leaf each), so no such spectral pair exists.
- An additional five certificates also settle size 10 at order 60, although this is not needed for the direct descent.

Thus the two order-360 size classes are covered without invoking the unrefereed prime-coordinate projection theorem. Independent review of the earlier order-180 proof and the Galois rank lemma remains essential. The overall conjecture for Z_360 is not established: in particular sizes 20,30,60 are still difficult, and the disposition of other order-360 classes is as qualified in the Phase 15 notes.

## 6. Reproduction

Run `python gpu/verify_phase16.py` from the repository root. It needs only Python's standard library. This verifies every Phase 16 certificate and the required order-180 obligations. The archived validation records the exact coverage, lower-order certificate count, and unsuccessful attempts separately. For producer experiments the SciPy/NumPy dependencies are needed; use e.g. `python gpu/n360_signature_proof.py --ranked --sizes 10 15 --seconds 60 --workers 3 --output phase16.jsonl`. The producer's time limits never constitute a proof.
