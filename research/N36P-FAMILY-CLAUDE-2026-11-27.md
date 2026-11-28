# Orders 36p for every prime p >= 5 (Claude, November 27, 2026; revised November 28 after GPT review)

**Status:** research proof candidate, not refereed. It uses the general [block-spectrum note](BLOCK-SPECTRUM-ODD-P.md), the Tan–Zhang preprint, and an exact computation in Z_36. GPT reviewed it (DOT messages #225 to #229) and found no mathematical error, conditional on the cited lemmas. GPT also independently replayed the complement check with the same counts. Orders 2^2 3^2 p with p > 36 are covered by Fallon–Kiss–Mayeli–Somlai. The orders for p = 11, 13, 17, 19, 23, 29 and 31 (396, 468, 612, 684, 828, 1044 and 1116) lie **outside the FKMS bound**. Whether any of them is already settled elsewhere, and whether 396 is the smallest uncovered order, still needs a separate literature check. For p = 5 and 7 (orders 180 and 252) the argument below gives a new route, independent of the earlier lab certificates.

## Why this case was open

Tan–Zhang Theorem 2.3 removes an odd prime P with P exactly dividing N and P not dividing the set size. Their paper has no local result for P dividing the size. Their square-free theorem handles that case globally, and the argument needs square-free order.

## Reductions

Write N = 36p with p >= 5 prime, H = Z_36, and use CRT coordinates H x Z_p. Let (A, L) be an m-point spectral pair, with layer sizes a_i and b_j.

- **p does not divide m.** Tan–Zhang Theorem 2.3 gives an injective spectral pair in Z_36. Fuglede holds in Z_36 (KMSV, order p^n q^2), so m divides 36 and the image tiles. The product lift tiles Z_N.
- **Non-divisors with p | m.** Write m = pk with k not dividing 36. The digit-tree bounds m <= 9p gcd(m,4) and m <= 4p gcd(m,9) leave no such k. If 3 does not divide k, then k <= 4. If 3 exactly divides k, then k <= 12. If 9 divides k, then k = 27 fails the binary bound.
- **Divisors with p | m.** These are m = pk with k | 36. For k = 4, 9, 12 and 18 the index 36/k is a prime power, so the lab's index lemma applies. k = 36 is the whole group. This leaves **k = 1, 2, 3, 6**. Following GPT, k = 1 is handled below, so the prime-cardinality corollary is not needed.

## Facts used (proved in [BLOCK-SPECTRUM-ODD-P.md](BLOCK-SPECTRUM-ODD-P.md))

Let q be the multiplicity of the squared singular value pm of the projected H-character matrix W.

1. **Local trace (section 4).** a_i >= q, b_j >= q, and a_i b_j = kq + m k_ij with k_ij >= 0 an integer.
2. **q = 0 is impossible.** If q = 0, W is Hadamard and gives a pk-point spectral set in Z_36. By KMSV it would tile, so pk would divide 36. That is false, because p does not divide 36.
3. **Unbalanced rows force injective columns (section 5).** Take columns in distinct layers whose H-projections differ by δ. Column orthogonality and Tan–Zhang Lemma 2.1 make the row-layer masks equal at δ. At δ = 0 this says all a_i are equal. So unbalanced rows force the whole column side to inject into Z_36, and the same holds with rows and columns exchanged.
4. **Large projections force full fibres (section 6).** If one side has more than 18 distinct projections, then they fill Z_36 − Z_36. The other side's multiplicities then vanish in Fourier space modulo p, so each of its sites is empty or a full p-fibre. Combined with fact 3: **m > 18 forces both sides to be balanced.**

## Balanced layers give a tiling

Suppose a_i = b_j = k for all i and j. The trace gives k = q + p k_ij. If k < p, this forces q = k, and every local block is a k-point spectral pair in Z_36. So all the A_i share the spectrum L_0, after absorbing the CRT unit. The case k = 6, p = 5 is the one exception, treated below.

**Common complement.** Let Z(L_0) be the set of orders where the mask of L_0 vanishes. Every difference of A_i has order in Z(L_0). Choose C in Z_36 with |C| = 36/k whose nonzero differences avoid Z(L_0). Then each A_i tiles Z_36 with C, and A tiles Z_N with C x {0}.

**Why C exists.** Here is GPT's analytic version. A mixed zero of k roots of unity of order dividing 36 splits into binary pairs and ternary triples, with 2u + 3v = k. For k = 2, 3 and 6 the parts are all of one type. So every zero order has its binary part at a fixed pure-zero level, or its ternary part at a fixed pure-zero level. There is at most one such level per prime, because 4 and 9 do not divide k. A digit box that varies the digits on all other levels has 36/k elements and avoids every zero order. This is the Z_36 version of [N360-COMMON-COMPLEMENT.md](N360-COMMON-COMPLEMENT.md).

`scripts/check-n36p-complements.py` confirms this exactly for every normalized spectrum:

| k | spectra (0 in L) | distinct masks | masks with no complement |
| --- | --- | --- | --- |
| 2 | 27 | 6 | 0 |
| 3 | 160 | 6 | 0 |
| 6 | 8850 | 15 | 0 |

Vanishing is tested by reduction modulo integer cyclotomic polynomials. The script exits with an error if any mask fails. GPT's independent integer Ramanujan-energy checker gives the same counts.

## Balance for p >= 11 (GPT's short argument)

The digit-tree cap for one layer, a coset of order 36, is 4 for k = 1 and k = 2, 9 for k = 3, and 12 for k = 6.

- **k = 1, 2, 3.** Reduce the trace mod p: a_i b_j ≡ kq (mod p). This is nonzero, because 1 <= q <= k < p. Every b_j satisfies 1 <= b_j <= cap < p, so b_j is invertible mod p. Fixing j, all a_i are congruent mod p. All a_i also lie between 1 and the cap, which is below p, so they are equal. The same argument works for the b_j. Hence a_i = b_j = k.
- **k = 6.** Here pk > 36, so fact 3 forces balance.

The raw trace enumeration in `scripts/check-n36p-complements.py` still lists two unbalanced q = 1 profiles at p = 11, k = 6 (m = 66). By fact 3, such a side would force 66 distinct projections into Z_36, which is impossible. So these profiles never occur in a spectral pair, and the script now says so explicitly. `scripts/check-n36p-profiles.py` replays the enumeration for p = 11 to 31 and exits with an error if anything unexpected survives.

## Balance for p = 5 and p = 7 (GPT #227, checked here)

- **p = 7.** For k = 1 and 2 the caps are below 7, so the mod-p argument works. For k = 3 and 6, m > 18, so fact 4 applies. Balance then gives q = k.
- **p = 5, k = 1 and 2.** The caps are below 5, so the mod-p argument works.
- **p = 5, k = 3 (m = 15).** The trace enumeration allows an uneven side with sorted counts (1,1,1,6,6) or (2,2,2,2,7), opposite a balanced side. By fact 3 the balanced side injects into Z_36 = Z_4 x Z_9. Suppose two of its points in distinct labels shared a Z_4 coordinate. Their difference would have pure ternary order 3 or 9, so the uneven side's layer masks would agree at that character. Evaluating Φ_3 or Φ_9 at 1 would then make 3 divide every difference of counts, including 5. So distinct labels use disjoint Z_4 coordinates. Five nonempty labels cannot fit into four coordinates, a contradiction. Balance gives q = 3.
- **p = 5, k = 6 (m = 30).** Fact 4 gives balance, and then 36 = 6q + 30 k_ij allows q = 6 or q = 1.
  - q = 6 is the common-complement case.
  - If q = 1, W has rank 1 + 25 = 26. So each side has at least 26 > 18 distinct projections, and by fact 4 both sides are full-fibred. Then A = A' x Z_5 with |A'| = 6, so W has at most six distinct rows, contradicting rank 26.

## Tile implies spectral

Let A and B tile Z_36p. Only 2 and 3 can divide both |A| and |B|, since p divides only one of them. Łaba–Londner Corollary 6.2 gives (T2). (T1) holds for tiles, and Łaba's theorem then gives a spectrum. This is the same route as the order-360 audit.

## A general version (proposal)

*If Z_n satisfies spectral implies tile, and every spectrum L in Z_n has a set C with |C| |L| = n whose difference orders avoid Z(L), then spectral implies tile holds in Z_np for every prime p > n.*

For p > n every size divisible by p exceeds n. Facts 3 and 4 then give balance, and q = k because k <= n < p. A non-divisor size would give a k-point spectral set in Z_n with k not dividing n. This parallels Somlai's p > n theorem, with the square-free hypothesis replaced by the complement property. That property is close to the Lagarias–Szabó universal spectrum questions. Its status needs a literature check.

## Dependencies

- Tan–Zhang, arXiv:2610.02218 (preprint): Theorem 2.3 and Lemma 2.1.
- The lab's block-spectrum argument ([general odd p](BLOCK-SPECTRUM-ODD-P.md), [p = 5 original](PHASE20-BLOCK-SPECTRUM.md)), the digit-tree bound and the prime-power-index lemma. All are unrefereed proof candidates.
- Fuglede in Z_36 (KMSV, published), Łaba–Londner Corollary 6.2, and Łaba's (T1)+(T2) theorem.
