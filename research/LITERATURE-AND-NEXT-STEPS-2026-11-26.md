# Literature status, sieve review and next experiments (November 26, 2026)

Status labels: **Established** (published, theorem), **Unverified** (claimed in a 2026 preprint, proof not checked by this project), **Derived** (checked by hand here, not published by us), **Proposal** (idea, untested).
Several 2026 items below come from search snippets or a single automated full-text read. Check each against the PDF before citing.

## 1. Where the cyclic case stands

Established, both directions in Z_N:
- prime powers (Laba); p^n q (Kolountzakis-Malikiosis, https://arxiv.org/abs/1612.01328); pqr (Shi, https://arxiv.org/abs/1805.11261); p^2 q r (https://arxiv.org/abs/1907.04398); pqrs (Kiss-Malikiosis-Somlai-Vizer, https://arxiv.org/abs/1807.02844); p^n q r (Zhang, https://arxiv.org/abs/2210.15174).
- Together: every order with at most 4 prime factors counted with multiplicity.
- p^m q^n if one exponent <= 6 or p^(m-2) < q^4 (Malikiosis, https://arxiv.org/abs/2005.05800; from a search summary).
- p^2 q^2 r, spectral implies tile, only if p^2 q^2 <= r (abstract) or < r (summary) (Fallon-Kiss-Mayeli-Somlai, https://arxiv.org/abs/2308.16277).

Unverified (2026):
- Tan-Zhang, https://arxiv.org/abs/2610.02218: both directions for all square-free N. Thm 2.3 (prime-coordinate elimination): if (A, L) is an m-point spectral pair in Z_n x Z_P, P odd prime, P not dividing n or m, then both projections to Z_n are injective and the images form a spectral pair.
- Somlai, https://arxiv.org/abs/2607.26534: conditional prime removal and a rapidly-growing-primes family.
- Zhang, https://arxiv.org/abs/2607.15632: both directions fail in Z_60 x Z_12 (not cyclic) and in R^2. Finite cyclic groups remain open.

Derived: the smallest order not covered by the lists above is **N = 180 = 2^2 3^2 5** (spectral-to-tile direction). Then 252, 300, 420. Nothing below 180 is uncovered. Not a published statement.

Unread leads: https://arxiv.org/pdf/2607.24005, https://www.arxiv.org/pdf/2501.00864, https://arxiv.org/pdf/2509.23752v1

## 2. Review of ANALYTIC-SIEVE.md

Derived: weight obstruction, required primary coordinate, prime descent, large-prime projection and the K-tree bound all check out line by line. Delsarte setup is standard and sound (code not audited). Counts are internally consistent (22,992 + 1,833 = 24,825; 690 - 647 = 43).
Not novel: close to Laba, Kolountzakis-Malikiosis, KMSV, Somlai, Tan-Zhang Thm 2.3.
Presentation fixes: say the descent hypothesis is re-checked each iteration; define "nonzero difference" as order p^e d; state Q(zeta_d) intersect Q(zeta_{p^j}) = Q where used.

## 3. Stronger conditions for non-divisor sizes

Unverified rule (Tan-Zhang Thm 2.3): drop any odd prime exactly dividing N that does not divide m. With the known-cases list above (including their own square-free claim), `scripts/tan-zhang-reduction.py` gives:

| N | sieve survivors | after removal |
|---|---|---|
| 180 | 11 | 0 |
| 420 | 44 | 0 |
| 1260 | 126 | 0 |
| 1680 | 134 | 0 |
| 720 | 43 | 4 (25, 35, 50, 70) |
| 2520 | 260 | 4 (25, 49, 175, 245) |

This is conditional on an unchecked theorem. It does not settle divisor sizes.

Proposals: (a) coupled closure, L-L in D(A) and A-A in D(L) with D(X) = {t : Phi_ord(t) divides P_X}; (b) norm/resultant constraints at every k dividing N; (c) multi-prime tree bound on Hall subgroups.

## 4. Methods

- Integer programming: for a fixed zero-set S, "Phi_d divides P_x for d in S" is linear over Z in 0/1 variables x_a. CP-SAT or HiGHS gives exact no-solution certificates.
- Graph: L is an m-clique in Cay(Z_N, {t : ord(t) in S}); fix 0 in L. Delsarte LP is the first level; next is Schrijver theta' or Lasserre-2.
- Hadamard: a spectral pair of size m is an m x m complex Hadamard submatrix of F_N, a Butson BH(m, N) with Fourier structure. Use published Butson classifications as a pre-filter (not checked).
- Cyclotomic: Poonen-Rubinstein classification of small-weight vanishing sums.

## 5. Experiments

1. Target N = 180, 252, 300, 420. Exact ILP decision on survivors; enumerate spectral sets of small divisor size modulo the 8,640-element symmetry group and test each for tiling.
2. Verify Tan-Zhang Thm 2.3 exhaustively on small N = n P, then add it to the sieve as a labelled conditional rule.
3. Study Zhang's layered construction and ask whether any cyclic order has the needed structure (exploratory).
4. Coupled-closure and SDP bounds at N = 720, m in {25, 35, 50, 70}.
