# N=180: prime-power index and certified five-layer balance

## Prime-power index lemma

Suppose (A,L) is a spectral pair in Z_N of size m=N/p^k, where p is prime. Let p^e exactly divide N. At most e-k pure p-power cyclotomic polynomials can divide P_L, since each evaluates to p at 1, while v_p(m)=e-k. Pick k distinct levels j in J ⊆ {1,...,e} such that Phi_(p^j) does not divide P_L. Set
T={sum_(j in J) t_j N/p^j : 0≤t_j<p}.
If two digit tuples differ, take the largest differing j. Their difference has exact additive order p^j (its p-adic valuation in the primary subgroup is e-j). Therefore T has p^k distinct points and no nonzero difference of T can be a difference of A, by spectral duality. Addition A×T→Z_N is injective and its domain has N points. Thus A tiles. This is an elementary consequence of the prime-power digit bound; not claimed as a new theorem.

For N=180, this gives unconditional tiling at sizes 20,45,60,90, with indices 9,4,3,2. (Size 36 also follows.) In these four cases the chosen complement lies in the Z_36 primary-product subgroup, so every Z_5 layer has the same cardinality. Together with the earlier conditional reductions using Tan–Zhang, and Claude's size-5 result, only 10,15,30 remain for spectral-to-tile.

## Exact layer balance

Write a_i=|A∩{x:x mod 5=i}|. When 5 divides m, the Fourier energy at characters of order 5 is
E_5(A)=5 sum_(i=0)^4 a_i^2-m^2 =5 sum_(i=0)^4 (a_i-m/5)^2.
If the five integer counts are unequal, their deviations sum to zero and their squared sum is at least 2. Thus E_5≥10.

To certify that this is impossible, Phase 9's coupled integer histogram relaxation was augmented by the inequality -2 sum_d x_d(A)c_5(180/d) ≤ 4m-10. The swap symmetry condition must be disabled because the first set is designated as potentially unbalanced; otherwise the case might exclude one orientation. All other constraints are unchanged. This case is named unbalanced_5, and both certificate producer and independent standard-library verifier restrict it to N=180 and m in {10,15,30}.

| m | Equal layer size | Nodes | Certified infeasible leaves |
|---:|---:|---:|---:|
| 10 | 2 | 1639 | 820 |
| 15 | 3 | 1903 | 952 |
| 30 | 6 | 1541 | 771 |

Every leaf is checked with exact rational arithmetic, and both branches of each integer split are verified. By duality, this proves equal layer sizes for both A and L in each of the three cases. No Tan–Zhang assumption is used.

Run:
`
python gpu/verify_coupled_certificates.py research/n180-layer-balance-certificates-2026-11-26.json.gz
`
To regenerate: `python gpu/prove_n180_layer_balance.py` (SciPy required).

## Remaining tiling question

Equal layers alone do not show that the layers have a common tiling complement. An exploratory integer histogram relaxation forced minimal zero-order patterns which obstruct a common complement via the spectrum nonzero-frequency graph on Z_36. All such tested cases admitted relaxed histograms; no exclusions or spectral witnesses follow. Next work must exploit cross-layer compatibility beyond radial pair counts. The GPU can catalog candidate 2-, 3- and 6-point layers of Z_36 and evaluate exact Fourier signatures in parallel; the CPU certifier remains responsible for proof checking.

## Literature

The tile-to-spectral direction at N=180 is established by Łaba–Londner's subgroup reduction (Corollary 6.2 of Combinatorial and harmonic-analytic methods for integer tilings) for tiling factors whose sizes share at most two prime factors: since 5 occurs once in 180, it cannot divide both factor sizes. The formulation is explicitly recalled in their even Coven–Meyerowitz paper (https://personal.math.ubc.ca/~ilaba/preprints/T2-even.pdf, p. 2–3) and Keller properties paper (https://personal.math.ubc.ca/~ilaba/preprints/cube-to-integer.pdf, Section 5). No r>pq condition is necessary.
