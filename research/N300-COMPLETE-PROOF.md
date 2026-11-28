# Phase 13 — certified Fuglede proof candidate for Z_300

**Status:** All finite proof obligations pass. Pending independent mathematical and literature-priority review; no originality claim.

The RTX 4060 Ti run tested 1,000,000 sampled patterns at N=300, seed 20261127, in 644.345 s. 189,737 exact CPU decisions were attempted, yielding 173,859 both yes, 15,870 both no, eight unresolved, and zero detected counterexamples. There were 810,263 additional modular-screen rejections not independently audited. This sampled experiment is not the proof.

## Exact coverage

Apply the generalized subgroup/quotient support argument in N252-COMPLETE-PROOF.md with N=300=2^2*5^2*3, h=100 and p=3. All 18 divisor sizes and 282 nondivisor sizes are covered. Seven nondivisor sizes need coupled certificates; the rest are excluded by elementary necessary conditions. Eleven divisor sizes use direct/quotient support coverage; the remaining sizes are trivial or prime-power index cases.

- 62 exact infeasibility certificates (55 support and 7 nondivisor), 8,833 rational branch leaves.
- 1,649 admissible support configurations, 1,181 explicit difference-avoiding complements and 468 exclusions by a verified forbidden subset.
- Zero unresolved supports or cardinalities.

The larger subgroup's complement search uses standard CRT digit candidates and greedy-color clique pruning. A bounded search failure only requests a coupled certificate, never counts as a mathematical exclusion. The independent coverage verifier checks every concrete complement and every exact certificate; it does not trust the search algorithm.

The last 50-element projected support obstruction needed row scaling of the numerical Farkas multiplier search. The resulting rational multipliers are checked against original unscaled integer constraints. Solver accuracy changes do not relax certificate verification.

The published reverse direction follows from Łaba–Londner, Corollary 6.2, DOI 10.1017/fmp.2022.3, and Malikiosis, Theorem 3.5(II), DOI 10.1017/fms.2022.14: in a tiling of order 300, prime 3 occurs once, so the two tiling factors share at most two distinct prime divisors.

## Reproduce the exact verification

`
python gpu/general_support_proof.py --n 300 --prime 3 --output research/n300-general-support-certificates-2026-11-26.json.gz --manifest research/n300-support-coverage-2026-11-26.json --verify
`

The checker requires only Python's standard library. This proof candidate does not use Tan–Zhang, layer-balance assumptions, or GPU sampling.
