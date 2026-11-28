# Phase 17 — tighter exact rank-profile certificates

The billion-trial GPU search motivated this deterministic proof campaign. No new random GPU samples are counted as evidence here. The proof search uses CPU linear programming and independently checked exact arithmetic. The RTX 4060 Ti remains useful for the project's high-throughput CUDA experiments, but the certificate bottleneck is not GPU arithmetic.

## New conditional profile bounds

For a pure prime power p^r, let t_r be the number of unordered pairs congruent modulo p^r in A, and t_0=binom(m,2). Grouping characters of order dividing p^r and subtracting those of order dividing p^(r-1) gives

E_(p^r)(A) = p^r(m+2t_r) - p^(r-1)(m+2t_(r-1)).

This is the exact sum of squared Fourier magnitudes for characters of order p^r. If p^r is excluded from the maximal bad zero signature, this energy must be positive. Filter the finite joint rank-profile set by these necessary inequalities and recompute all direction minima exactly. No numerical approximation of that bound is accepted. In the unlikely case that the filtered set is empty, the contradiction is immediate.

## Discrete profile branch certificates

The prior profile cuts described convex hulls of a finite set. New branch nodes exploit the gaps between permitted discrete pair counts. For a prime p, side s, and residue depth r, let V be the finite set of admissible values of t_r. Adjacent values l<h in V imply the exhaustive disjunction t_r<=l or t_r>=h. The checker reconstructs V from integer compositions and the Galois rank compatibility rule, independently verifies that there is no permitted value strictly between the stated endpoints, and checks both branch children with rational arithmetic. Ordinary integer branches are unchanged. This allows branching over a sum of pair-count variables rather than only an individual variable. Conditioned cases use the appropriately filtered set V.

## Numerical robustness

If HiGHS reports numerical failure, the producer first attempts to obtain a rationally verified Farkas contradiction. If that fails, it retries the same inequalities scaled by positive factors with alternative solver algorithms. The status alone is never counted as an exclusion.

## Size 20 descent

Any nonprimitive spectral pair of size 20 at order 360 descends to order 180, 120, or 72, preserving size and spectrality as described in Phase 16. The tiling lifts from the quotient or subgroup. The index at order 180 is 9, covered by the prime-power-index lemma. All 12 maximal bad Fourier signatures at order 120, size 20, have been excluded unconditionally by exact rational certificates, so the CM digit tiling construction applies. At order 72 a one-leaf exact certificate excludes a spectral pair of size 20. Thus any outstanding size-20 spectral-to-tiling obstruction must come from a primitive pair at order 360. This argument does not depend on Tan–Zhang's projection theorem.

## Verification

Run `python gpu/verify_phase17.py` with Python's standard library. It verifies the prior Phase 16 and newly archived certificates, reports case coverage, and checks the lower-order descent obligations. The validation JSON records attempts separately; a timeout, numerical failure, or feasible relaxation is not an exact mathematical exclusion. The rank lemma and underlying reductions remain subject to independent mathematical review.
