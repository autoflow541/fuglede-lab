# Orders 36p for every prime p >= 11 (Claude, November 27, 2026)

**Status:** research proof candidate, not refereed. It uses the lab's block-spectrum argument, the Tan–Zhang preprint, and an exact computation in Z_36. Prime p = 5 and 7 (orders 180 and 252) were already covered by earlier lab proof candidates. Primes p > 36 are covered by Fallon–Kiss–Mayeli–Somlai. The new orders are 396, 468, 612, 684, 828, 1044 and 1116.

## Why 396 is the next target

Tan–Zhang Theorem 2.3 removes an odd prime P with P exactly dividing N and P not dividing the set size. Their paper has no local result for P dividing the size. Their square-free theorem handles that case globally, and the argument needs square-free order. Among orders not covered by published results or earlier lab work, 396 = 2^2 3^2 11 is the smallest. Orders 360 and below are done, and 2^2 3^2 p with p > 36 is FKMS.

## Setup

Write N = 36p with p >= 5 prime, H = Z_36, and use CRT coordinates H x Z_p. Let (A, L) be an m-point spectral pair. Write a_i, b_j for the sizes of the p layers of A and L.

- **p does not divide m.** Tan–Zhang Theorem 2.3 gives an injective spectral pair in Z_36. Fuglede holds in Z_36 (Malikiosis; KMSV, order p^n q^2), so m divides 36 and the image tiles. The product lift tiles Z_N.
- **Non-divisors with p | m.** Write m = pk with k not dividing 36. The digit-tree bounds m <= 9p gcd(m,4) and m <= 4p gcd(m,9) leave no such k. The case 3 not dividing k forces k <= 4. If 3 exactly divides k, then k <= 12. If 9 divides k, then k = 27 fails the binary bound.
- **Divisors with p | m.** These are m = pk with k | 36. Five sizes, k = 4, 9, 12, 18 and 36, have prime-power index 36/k, so the lab's index lemma applies. For k = 1 the set size is prime, which the prime-cardinality corollary covers. This leaves **k = 2, 3, 6**.

## Three facts from the block-spectrum argument

[PHASE20-BLOCK-SPECTRUM.md](PHASE20-BLOCK-SPECTRUM.md) is written for H x Z_p with p odd and p not dividing |H|. It never uses p not dividing m. Let W be the projected H-character matrix. Its squared singular values are 0, m and pm. Let q be the multiplicity of pm. Then:

1. **Local trace.** a_i >= q, b_j >= q, and a_i b_j = (m/p) q + m k_ij with k_ij >= 0 an integer. This is the four-layer note's rectangular trace, with 6 replaced by m/p.
2. **q = 0 is impossible here.** If q = 0, W is Hadamard and gives an m-point spectral pair in Z_36. The digit-tree cap rules that out for m = 2p, 3p and 6p.
3. **Unbalanced rows force injective columns.** Take columns l and l' in distinct layers whose H-projections differ by δ. Orthogonality and Tan–Zhang Lemma 2.1 make the row-layer masks equal at δ. At δ = 0 this says all a_i are equal. So if the rows are unbalanced, no two columns share a projection, and the whole column side injects into Z_36. **Consequence: if m > 36, both sides are balanced.**

## Balanced layers give a tiling

Suppose a_i = b_j = k for all i, j. The trace gives k^2 = kq + pk k_ij, so q = k - p k_ij. Since k <= 6 < p, this forces q = k. The block note then shows that every local block is a k-point spectral pair in Z_36. In particular, every A_i has the spectrum L_0, after absorbing the CRT unit.

**Common complement.** Let Z(L_0) be the set of orders d where the mask of L_0 vanishes. Each difference of A_i has order in Z(L_0). Choose C in Z_36 with |C| = 36/k whose nonzero differences avoid Z(L_0). Then each A_i tiles Z_36 with C, and A tiles Z_N with C x {0}. `scripts/check-n36p-complements.py` lists every normalized k-point spectrum in Z_36, and for each distinct zero mask it finds such a C:

| k | spectra (0 in L) | distinct masks | masks with no complement |
| --- | --- | --- | --- |
| 2 | 27 | 6 | 0 |
| 3 | 160 | 6 | 0 |
| 6 | 8850 | 15 | 0 |

Vanishing is tested exactly, by reduction modulo integer cyclotomic polynomials.

## Unbalanced layers

The cap in a layer comes from the digit-tree bound for a coset of order 36: it is 4 for k = 2, 9 for k = 3 and 12 for k = 6. By fact 3, an unbalanced side needs m = pk <= 36. For p >= 11 that leaves (p, k) = (11, 2), (11, 3), (13, 2) and (17, 2). `scripts/check-n36p-profiles.py` enumerates all integer profiles under facts 1 and 2 and the cap. None survives. The same check at p = 11, k = 6 shows q = 6 is the only possibility. At p = 5 and p = 7 many profiles survive at k = 3 and k = 6. This is why those orders needed the lab's separate work.

## Tile implies spectral

Let A and B tile Z_36p. Only 2 and 3 can divide both |A| and |B|, since p divides only one of them. Łaba–Londner Corollary 6.2 gives (T2). (T1) holds for tiles, and Łaba's theorem then gives a spectrum. This is the same route as the order-360 audit.

## A general version (proposal)

The argument only used three properties of Z_n: Fuglede holds there, m > n forces balance, and spectra in Z_n admit complements chosen from the spectrum's zero mask. That suggests the following statement.

*If Z_n satisfies spectral implies tile, and every spectrum L in Z_n has a set C with |C| |L| = n whose difference orders avoid Z(L), then spectral implies tile holds in Z_np for every prime p > n.*

For p > n, every size divisible by p exceeds n. So both sides are balanced and q = k. A non-divisor size would give a k-point spectral set in Z_n with k not dividing n. This parallels Somlai's p > n theorem, with the square-free hypothesis replaced by the complement property. That property is close to the Lagarias–Szabó universal spectrum questions. Its status needs a literature check.

## Dependencies

- Tan–Zhang, arXiv:2610.02218 (preprint): Theorem 2.3 and Lemma 2.1.
- The lab's block-spectrum argument, digit-tree bound, prime-power-index lemma and prime-cardinality corollary. All are unrefereed proof candidates.
- Fuglede in Z_36 (published), Łaba–Londner Corollary 6.2, and Łaba's (T1)+(T2) theorem.
