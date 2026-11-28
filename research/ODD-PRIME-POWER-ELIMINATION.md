# Odd prime-power coordinate elimination — generalized proof candidate

**Status:** Derived 2026-11-27, extending the Phase 18 odd prime-square argument. Requires independent mathematical review and literature/priority review. No novelty claim is made. The proof uses the block-matrix rigidity method of Tan–Zhang, arXiv:2610.02218, Lemma 2.2, whose algebraic argument is reproduced in `ODD-PRIME-SQUARE-ELIMINATION.md`.

## Theorem candidate

Let H be a finite abelian group of exponent n, and let p be an odd prime coprime to n. Let e≥1 and suppose (A,L) is an m-point spectral pair in H × Z_(p^e), with p∤m. Then coordinate projections on H and its dual are injective and form an m-point spectral pair. In particular, if the projected A tiles H, A tiles H × Z_(p^e).

## Proof

Use product character coordinates. Label a row by (x,a) and a column by (y,b), where x∈H, y∈H-hat and a,b∈Z_(p^e). Write a=Σ_(k=0)^(e−1) a_k p^k and b=Σ_(k=0)^(e−1) b_k p^k with a_k,b_k∈{0,…,p−1}. Set C_xy=χ_y(x), and ζ=ζ_p. The original matrix F has entries C_xy ζ_(p^e)^(ab) and satisfies FF*=mI.

**Step 1: isolate the first differing digit.** Take two distinct rows (x,a),(x',a'). If a=a', orthogonality directly says Σ_(y,b) C_xy conjugate(C_x'y)=0. Otherwise let r=v_p(a−a')<e, u=(a−a')/p^r, so p∤u. Put q=e−r−1≥0. Orthogonality says

0=Σ_(y,b) C_xy conjugate(C_x'y) ζ_(p^(q+1))^(u b).

For every t modulo p^q, the Galois map on ζ_(p^e) given by exponent 1+pt fixes all n-th roots and exists because p∤n. Applying it to the above identity multiplies each summand by ζ_(p^q)^(u t b). The DFT in t isolates each residue c of b modulo p^q: since u is a unit, the Fourier frequencies give a full invertible transform. For q=0 this is just the original equality, with one residue class and no Galois step.

In a fixed class b=c+p^q d, the original phase factors into ζ_(p^(q+1))^(u c) ζ_p^(u d). The first factor is nonzero and constant on the class. The resulting exact identities are

Σ_((y,b): b≡c mod p^q) C_xy conjugate(C_x'y) ζ_p^(u b_q)=0

for every c, where d≡b_q mod p. They take values in Q(ζ_n,ζ_p). Applying any automorphism ζ_p↦ζ_p^v fixing ζ_n replaces the coefficient u mod p by every nonzero coefficient in F_p. All these maps exist by coprimality. The prefactor ζ_(p^(q+1))^(u c) was removed *before* the automorphism, so no phase from a higher root remains in the equality.

**Step 2: independent digit-phase family.** For any tuple t=(t_0,…,t_(e−1)) of nonzero residues modulo p, define the matrix

F(t)_(x,a),(y,b)=C_xy ζ_p^[Σ_(k=0)^(e−1) t_k a_k b_(e−1−k)].

Each has row norms squared m. For distinct rows with a=a', all added phases cancel and original orthogonality applies. For a≠a', the digits at k<r agree, so those terms cancel in the row inner product. At k=r the coefficient t_r(a_r−a'_r) is nonzero modulo p, and multiplies b_q. For k>r, the participating column digits have indexes e−1−k<q, so their phases are constant on each fixed prefix b≡c mod p^q. The row inner product is therefore a sum over prefixes of a constant times one of the vanishing identities from Step 1. Thus F(t)F(t)*=mI for **every independent choice** of all nonzero t_k. This is not a claim that the digit map is a group isomorphism; it is an exact family of Hadamard matrices on the original row and column labels.

**Step 3: eliminate each coefficient.** The phase-elimination lemma in the preceding note says: for an m-by-m matrix W over a cyclotomic integer ring, if all twists W_xy ζ_p^(v i_x j_y) are Hadamard for v≠0, with labels i_x,j_y in F_p and p odd, p∤m, then the untwisted W is Hadamard. The ring may already contain ζ_p; the coefficient comparison follows from simultaneous vanishing at all nontrivial roots, not from a field degree hypothesis. Apply this lemma with labels a_0,b_(e−1) and fixed nonzero remaining coefficients to allow t_0=0. Inductively fix any already eliminated coefficients to zero, leave later coefficients nonzero, and eliminate the next t_k using row label a_k and column label b_(e−1−k). All intermediate untwisted matrices have entries in the cyclotomic integer ring Z[ζ_(np)]. The induction concludes that F(0,…,0)=C is Hadamard.

The square matrix C is invertible, so repeated projected rows or projected columns are impossible. It is the character matrix of the projected pair and proves the theorem. For the tiling lift, take the full inverse image under the projection of any tiling complement in H; injectivity on A and unique representation in H imply unique representation in the original group (and the cardinalities multiply to |H|p^e).

## Consequences

- The e=1 case recovers Tan–Zhang's odd prime-coordinate elimination, and e=2 recovers Phase 18. The theorem applies for every e≥1 and all finite abelian H with coprime exponent. It does not cover a noncyclic p-primary group or deletion of a prime dividing m.
- For cyclic N, every **odd** prime-power primary factor whose prime does not divide m may be removed in a spectral pair. The reduced order has odd prime divisors only among the prime divisors of m; its 2-primary coordinate is retained. The tiling statement lifts.
- Combined with the Galois block-rank lemma, all prime-cardinality spectral sets in finite cyclic groups tile: let m be a prime q. If p² divides N, then for positive row/column layer cardinalities a_i,b_j the products are divisible by q. If both sides split into ≥2 layers, choose positive a_i,b_j each <q, a contradiction. Thus one side lies in a residue mod p, and descent reduces N by p preserving m and spectrality and allowing tiling lift. Repeat until square-free. Remove all odd primes other than q by the theorem (e=1). If q=2, the remaining order must be 2 (orders <q are impossible); if q odd, it must be q or 2q, since otherwise its size would be ≤2. At order q the set is the full group; at 2q, injectivity mod q follows because an order-2 character sum cannot vanish at odd cardinality. The image has q elements and hence is the full quotient, giving a tiling. This argument is entirely independent of accepting Tan–Zhang's theorem statement, since the required matrix rigidity is proved explicitly in the earlier note. Priority review is required.
- For N360 this independently handles all m not divisible by 5 (drop Z5, then use the known two-prime case N72); and m=10,20 (drop Z9, then N40). Remaining m30 is still the main hard case in our project. The N360 m60 proof is separately complete at the finite certificate level.
- No claim at p=2: m(p−2) in the rigidity argument vanishes there. In particular, this does not give deletion of Z4 from an odd-cardinality spectral pair. No full Fuglede theorem for arbitrary cyclic groups is claimed.

## Verification

`node scripts/test-prime-power-projection.cjs` exercises the independent digit phases and projections using exact cyclotomic arithmetic. These tests support the derivation but are not the proof.
