# Phase 14 — an analytic route for N=420 and a broader family

**Status:** A mathematical corollary of Tan–Zhang's 2026 preprint, pending independent review of that preprint. The separate adaptive exact-certificate sweep remains incomplete. This is not an originality claim.

## Proposition

Assuming the prime-coordinate elimination theorem of Tan–Zhang (arXiv:2610.02218v1, Theorem 2.3), Fuglede holds for every cyclic group of order N=2^e D, where e>=0 and D is odd and square-free. This includes 420=4*3*5*7.

### Spectral-to-tiling

Let (A,L) be an m-element spectral pair. Apply their theorem to every odd prime p dividing D but not m. Since each such prime occurs once, successive CRT projections are injective and retain spectrality. We obtain an m-point spectral pair in Z_M with M=2^e D', where D' is the product of the odd prime divisors of D that divide m.

Since D' divides m, write m=2^v D' u with u an odd positive integer and v=v_2(m). The condition m<=M rules out v>e. The prime-power tree bound in the 2-primary coordinate implies
m <= (M/2^e) 2^v = D' 2^v.
Together with the expression for m, this forces u=1, i.e. m=2^v D'. Therefore M/m is the power of two 2^(e-v). If the index is 1, the projected set is the whole group; otherwise the already proved prime-power-index lemma constructs its tiling complement. Lift that complement by taking the full inverse image under the quotient to Z_M. Injectivity on A and counting establish a tiling in Z_N.

### Reverse direction

Malikiosis, *On the structure of spectral and tiling subsets of cyclic groups*, Theorem 1.5 (Forum of Mathematics, Sigma 10:e23, 2022; https://arxiv.org/abs/2005.05800), covers tile-to-spectral for a cyclic order with at most one repeated prime. Hence both directions hold, conditional on the stated Tan–Zhang theorem.

### Generalization and limitation

The same forward argument works for N=q^e D when all primes in square-free D are odd and coprime to q, because q-primary tree counting replaces 2-primary counting. When q is odd and D includes 2, the proof applies if 2 divides m; the odd-cardinality case requires a separate argument. No claim about that case or general cyclic groups is made.

Source: Hu Tan and Ying Zhang, *Fuglede's conjecture for cyclic groups of square-free order*, arXiv:2610.02218v1, Theorem 2.3, https://arxiv.org/html/2610.02218v1 . The theorem is stronger than its abstract's square-free result: the remaining factor n need not be square-free. Earlier Phase 9 review found no gap, but this preprint is not treated as independently refereed.

## Adaptive exact-certificate experiment

The new adaptive route picks a direct subgroup containing the full primary factors required by the tiling index, or a quotient Z_h with h a multiple of m where m is not in the prime-generated additive monoid of the kernel N/h. The latter ensures injectivity: any collision would yield an original difference of order dividing N/h, and orthogonality would give a forbidden vanishing sum. Quotient complement existence, rather than projected spectrality, is then sufficient.

The fixed-subgroup plan required 286 tasks, and the adaptive plan reduced this to 118. A finite-budget sweep was stopped after partial verification when the above analytic corollary rendered the repeated numerical effort redundant for this particular order. The archived validation explicitly lists every unresolved support and cardinality. No incomplete computation is called a computational proof.

GPU sampling launcher: RUN_N420.cmd (one million trials, separate validation). GPU samples do not establish the theorem.
