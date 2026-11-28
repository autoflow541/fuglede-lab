# Cardinality audit for the cyclic group of order 360

**Status.** Spectral-to-tile at order 360 and size 30 is a computer-assisted proof candidate. Claude reports a complete replay of 46 direct primitive-support cases, a recheck of the nonprimitive descent, and the merger of PR #5. The following ledger accounts for all positive cardinalities through 360, conditional on the cited reductions and the earlier order-180 proof candidate. Human mathematical review and priority assessment are pending.

For the order-72 route, Tan–Zhang Theorem 2.3 removes the order-five coordinate when 5 does not divide the size. Kiss–Malikiosis–Somlai–Vizer covers the resulting group of order 72. An injective projection of the spectral set allows a quotient complement to lift by taking its full inverse image.

| Size | Tiling index | Spectral-to-tiling route |
| ---: | ---: | --- |
| 1 | 360 | A singleton tiles by all 360 translations. |
| 2 | 180 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 3 | 120 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 4 | 90 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 5 | 72 | Prime-cardinality block-rank descent at the repeated primes gives orders 180, 90, then 30. Tan–Zhang removes the 3-coordinate at order 30. The resulting 5-set tiles the 10-cycle. |
| 6 | 60 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 8 | 45 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 9 | 40 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 10 | 36 | Phase 16 covers all seven maximal bad signatures for primitive pairs, with separate descent for nonprimitive pairs. |
| 12 | 30 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 15 | 24 | Phase 16 covers all five maximal bad signatures for primitive pairs, with separate descent for nonprimitive pairs. |
| 18 | 20 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 20 | 18 | Phase 18 odd-prime-square elimination removes the 9-coordinate. Apply Malikiosis–Kolountzakis at order 40 and lift. |
| 24 | 15 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 30 | 12 | Phase 20 covers all 46 primitive direct supports. Nonprimitive pairs descend to order 180, 120 or 72. |
| 36 | 10 | Remove the 5-coordinate, apply the order-72 theorem, and lift. |
| 40 | 9 | Prime-power-index lemma, with index 9. |
| 45 | 8 | Prime-power-index lemma, with index 8. |
| 60 | 6 | Phase 18 covers all 16 primitive direct supports. At orders 180 and 120 the index is prime, and the tree bound excludes size 60 at order 72. |
| 72 | 5 | Prime-power-index lemma, with index 5. |
| 90 | 4 | Prime-power-index lemma, with index 4. |
| 120 | 3 | Prime-power-index lemma, with index 3. |
| 180 | 2 | Prime-power-index lemma, with index 2. |
| 360 | 1 | The full group tiles with one translation. |

## Coverage of all other cardinalities

There are 336 positive nondivisors. For the 276 coprime to 5, projecting to the 72-cycle would give a tile whose size divides 72, an impossibility. For the other 60, use the primary-tree bounds m ≤ 45 gcd(m,8) and m ≤ 40 gcd(m,9). These exclude 58 sizes. The remaining sizes, 25 and 35, have exact unrestricted coupled infeasibility certificates in the Phase 15 archive. These two trees were replayed, with 67 and 5 nodes respectively.

## What each direction depends on

At size 5, the repeated-prime descent follows from divisibility of the products of corresponding layer sizes by 5. Primality forces one side into a single residue class, permitting a one-prime descent with its tiling lift. At order 10 a 5-point spectral set has no antipodal pair, since five signs cannot sum to zero. It therefore contains one representative of each class modulo 5, and the shifts 0 and 5 tile the 10-cycle.

The size-20 route uses the lab's projection candidate at exponent two. The general odd-prime-power extension and the general prime-cardinality corollary are unnecessary for this ledger. The size-30 route uses the 46 direct-support exclusions, the Galois rank and rank-one constraints and nonprimitive descent. At order 180 it uses the earlier proof candidate. At order 120 the index is four. At order 72 the binary tree bound caps the size at 18. The five-layer balance and common-spectrum arguments are independent of this route.

For the reverse implication, let A and B tile the 360-cycle. Their cardinalities multiply to 360. Put 2 and 3 first in Łaba–Londner Corollary 6.2. The remaining prime 5 divides at most one factor size, so both satisfy (T2). The tiling identity at prime-power roots, followed by evaluation of the corresponding cyclotomic factors at 1, gives (T1). Malikiosis Theorem 3.5(II) gives a spectrum.

## References for review

- [Tan–Zhang, Theorem 2.3, preprint](https://arxiv.org/html/2610.02218v1)
- [Kiss–Malikiosis–Somlai–Vizer, theorem for orders pⁿq²](https://doi.org/10.2140/apde.2020.13.765)
- [Malikiosis–Kolountzakis, theorem for orders pⁿq](https://arxiv.org/abs/1612.01328)
- [Łaba–Londner, Corollary 6.2](https://doi.org/10.1017/fmp.2022.3)
- [Malikiosis, Theorem 3.5(II)](https://doi.org/10.1017/fms.2022.14)
- [Prime-power index argument](N180-LAYER-BALANCE-PROOF.md), [Phase 15 rank lemma](GALOIS-BLOCK-RANK-LEMMA.md), [Phase 16 certificates and descent](N360-SIGNATURE-PROOF.md), [Phase 18 size 60](N360-PHASE18.md), [Phase 18 odd-square projection](ODD-PRIME-SQUARE-ELIMINATION.md).
