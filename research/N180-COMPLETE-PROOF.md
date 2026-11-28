# Fuglede in Z_180: complete computer-assisted proof candidate

**Status:** All finite mathematical obligations have been covered by exact rational certificates or explicit complements. This manuscript is for independent mathematical review, not a priority or publication claim. No Tan–Zhang theorem is needed.

## Theorem candidate
Every spectral subset of the cyclic group Z_180 tiles by translation. The converse follows from the established Coven–Meyerowitz and Łaba–Londner results described below.

## 1. Sizes not dividing 180
For a spectral pair (A,L) of size m, the number of pure p-power Fourier zero orders of L is at most v_p(m), because their distinct monic cyclotomic factors each have value p at 1. In any coset of the subgroup of size p^e (where p^e exactly divides 180), the p-adic tree of A can branch only at those levels, so at most p^min(e,v_p(m)) points occur in each coset. Thus m ≤ 180/p^e * p^min(e,v_p(m)). This excludes 150 of the 162 nondivisor sizes. Size 7 is excluded separately: no sum of seven roots with orders having only primes 3 and 5 can vanish (Lam–Leung), so the spectrum must inject into its 4-element 2-primary coordinate, impossible. The remaining 11 sizes are 8,11,13,14,16,17,19,21,24,27,33. Their Phase 9 integer relaxation certificates are verified by the standard-library checker.

## 2. Prime-power index and trivial sizes
Sizes 1 and 180 trivially tile. If N/m=p^j, choose j pure p-power orders missing from the spectrum zero set (at least j exist by the bound above), say p^i for i in I. Set T={sum_(i in I) t_i N/p^i : 0≤t_i<p}. Differences of distinct digit tuples have order p^i at the largest differing i, hence avoid A-A by spectral duality. Consequently A+T is a direct factorization. This handles sizes 20,36,45,60,90.

## 3. Sizes 5,10,15,30
The Phase 10 and 11 balance certificates exclude E_5(A)≥10 for m in {5,10,15,30}. For m divisible by five, E_5(A)=5 sum_i (a_i-m/5)^2, where a_i is the number of A points modulo 5. Thus both A and L have equal layers. When m=5, each layer is a singleton and the entire order-36 subgroup complements A.

For m=10,15,30, let D be the support of unordered A-difference counts at orders d>1 dividing 36. These are exactly differences inside a single five-layer. Permitted supports satisfy:
- each d has m and 180-m in the nonnegative prime-generated additive monoid of primes dividing d, by the Fourier zeros of L and its complement (Lam–Leung);
- for p=2,3, the number of pure p-power orders used is at most v_p(m).

There are only eight possible d in Z_36. Exhaust every permitted support (at most 256 per size). A support containing a certified forbidden subset is impossible. Otherwise, the coverage table lists an explicit T0 subset of Z_36 of size 180/m whose nonzero difference orders avoid that support. Embed T0 into Z_180 by multiplication by 5; then A and 5T0 have disjoint nonzero difference sets, and their sizes multiply to 180. This is a tiling. All 22 minimal bad supports were excluded by exact certificates (8,8,6 respectively). The table checker tests witness sizes, difference orders, containment in forbidden supports, and coverage of every permitted mask, without trusting the graph-search producer.

Additionally, two redundant certificates prove that at size 10 or 15 both primary orders p and p^2 cannot occur among within-layer differences, where p=m/5; the certified common complement results do not need this stronger conclusion.

## 4. Remaining divisor sizes 2,3,4,6,9,12,18
Write pi:Z_180→Z_36 for reduction modulo 36. Since 5 does not divide m, no nonzero difference of A has order 5: this would force a pure-5 cyclotomic factor of L. Therefore pi is injective on A. An actual difference of order d or 5d has projected order d, for each d>1 dividing 36. The projected difference order support is a subset of the eight possible orders. A projected order d is allowed only when at least one of d or 5d satisfies the Lam–Leung condition on m and 180-m.

For every possible projected support, the exact coverage table either excludes a contained forbidden subset using a coupled certificate, or provides a set T0 subset of Z_36 of size 36/m whose difference orders avoid the projected support. Then pi(A) tiles with T0, and A tiles Z_180 with pi^{-1}(T0). In particular this proof does not assert that pi(A) is spectral and does not invoke Tan–Zhang. All 44 minimal bad projected supports have certified infeasibility (9,9,0,9,12,4,1 cases respectively). The final size 18 obstruction required a second run and is certified.

## 5. Tile-to-spectral, published literature
Łaba–Londner, *Combinatorial and harmonic-analytic methods for integer tilings*, Forum of Mathematics, Pi 10:e8 (2022), Corollary 6.2, DOI 10.1017/fmp.2022.3:
For A⊕B=Z_M, where M=product p_i^{n_i}, with all primes distinct, if each prime p_i for i≥3 divides at most one factor cardinality, both factors satisfy (T2). This is applicable at M=180=2^2*3^2*5, since |A||B|=180 and v_5(180)=1. No odd-prime or large-prime restriction is imposed. See https://www.cambridge.org/core/journals/forum-of-mathematics-pi/article/combinatorial-and-harmonicanalytic-methods-for-integer-tilings/21F92E36210451C3039EA5CC6D1883E8 . The published finite-cyclic formulation of the standard implication (T1)+(T2) ⇒ spectrality is Malikiosis, *On the structure of spectral and tiling subsets of cyclic groups*, Theorem 3.5(II), DOI 10.1017/fms.2022.14. Tiling implies (T1) by the prime-power degree/evaluation counting argument (or the Coven–Meyerowitz theorem). Thus the reverse direction was already established.

## 6. Reproducibility
From repository root, execute:
`
python gpu/verify_n180_complete.py
`
This requires only Python's standard library. The proof obligations and their mathematical validity still require an independent human review. The checker verifies the finite constraints, branch partitions and rational Farkas weights, and the full explicit complement coverage table. Phase 11 produces 69 new certificates, including two redundant stronger layer-type exclusions.
