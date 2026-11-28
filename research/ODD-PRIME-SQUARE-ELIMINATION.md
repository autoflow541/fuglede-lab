# Odd prime-square coordinate elimination — proof candidate

**Status:** Derived 2026-11-27 as an extension of Tan–Zhang's block-matrix method. Awaiting independent mathematical and priority review. This is a proof candidate, not a literature novelty claim.

## Phase-elimination lemma

Let p be odd, p∤m, and W an m-by-m matrix with entries in a cyclotomic integer ring R (the ring may contain ζ_p). Label rows by i in Z_p and columns by b in Z_p, with repetitions permitted. Assume every matrix W(u) with entries W_xy ζ_p^(u i(x)b(y)), for u∈Z_p\{0}, is a complex Hadamard matrix in the unnormalized sense W(u)W(u)*=mI. Then W(0)=W is also Hadamard.

Proof: for each column group b let Q_b=W_b W_b*. In every W(u) this group differs from W_b only by unitary row scaling, so W_b*W_b=mI and Q_b²=mQ_b. For rows with distinct i-labels, the row orthogonality of W(u), for every nonzero u, says that the degree-at-most-p−1 polynomial with coefficients (Q_b)_{xy} vanishes at every nontrivial pth root. Over C it is a scalar multiple of 1+X+...+X^(p−1). Hence all Q_b share the same off-diagonal block part B. For equal i-labels, the phases cancel and row orthogonality/norms give sum_b D_b=mI, where D_b is the block-diagonal part of Q_b. Summing Q_b²=mQ_b and taking off-diagonal blocks gives p(B²)_off=m(p−2)B. Because p∤m(p−2), induction shows B∈p^k M_m(R) for all k≥0. As a cyclotomic integer ring is a finite free Z-module, the intersection of all p^k R is zero. Thus B=0, W W*=sum Q_b=mI. This reproduces the algebraic rigidity of Tan–Zhang Lemma 2.2; the improvement is that coefficient comparison uses the whole phase family and does not require p to be absent from R.

## Theorem candidate

Let H be a finite abelian group whose exponent n is coprime to an odd prime p. If (A,L) is an m-point spectral pair in H × Z_(p²), p∤m, the coordinate projections to H and its dual are injective and form a spectral pair.

Use the product character pairing. Write the p² coordinates of each row as i+p a, and of each column as j+p b, with i,a,j,b∈{0,...,p−1}. Let C_xy=χ_y(x) denote the H-character entry, and put ζ=ζ_p, η=ζ_(p²). The original Hadamard matrix is

F_(x,i,a),(y,j,b) = C_xy η^(ij) ζ^(ib+aj).

Claim that for every u,v∈Z_p\{0}, the matrix

F(u,v)_(x,i,a),(y,j,b) = C_xy ζ^(u ib+v aj)

is Hadamard. It suffices to check row norms and orthogonality. Norms are immediate.

For distinct rows R=(x,i,a), R'=(x',i',a') with i≠i', the original row orthogonality is

0 = sum_j η^((i−i')j) ζ^((a−a')j) S_j,

where S_j=sum_(columns in layer j) C_xy conjugate(C_x'y) ζ^((i−i')b).

For t∈Z_p, the Galois automorphism η↦η^(1+pt), fixing ζ and all n-th roots, exists by the CRT on the cyclotomic unit group. Apply it to the equality. The DFT over t (since i−i' is nonzero mod p) implies S_j=0 separately for each j. In the field Q(ζ_n,ζ_p), now apply the automorphism ζ↦ζ^u fixing ζ_n. Hence the same sum with u(i−i') in place of i−i' is zero for every j and u≠0. The inner product of these rows in F(u,v) is consequently zero for any v.

For distinct rows with i=i', the η factors and ib phases in the original Gram sum cancel. Original orthogonality is sum_(columns) C_xy conjugate(C_x'y) ζ^((a−a')j)=0. Applying the Galois automorphism ζ↦ζ^v fixing ζ_n shows that the inner product in F(u,v) vanishes for every v≠0, regardless of u. These two cases exhaust all distinct rows, including equal full p² labels. The claim follows.

For each fixed v≠0, apply the phase-elimination lemma to W=F(0,v), row labels i and column labels b. It gives F(0,v) Hadamard. Next apply the same lemma to C=F(0,0), row labels a and column labels j: every F(0,v) with v≠0 is Hadamard, so C is Hadamard. Both applications use the cyclotomic integer ring Z[ζ_(np)], and the assumption p∤m; mutual independence of the two phase parameters has been shown explicitly.

C is invertible. If either projection repeated a point, C would have repeated rows or columns, impossible. Thus C is the character matrix of the two m-element projected sets, proving the claim.

## Consequences and limits

- At N=360, for m=10 or 20, p=3 and H=Z_40. Project the pair to Z_40, a known two-prime Fuglede group (also Malikiosis Corollary 6.3 covers order 40=2^3*5), and lift any tiling complement by the full inverse image of the projection. The size-20 remaining brute-force proof cases are therefore unnecessary if this theorem is accepted. The proof is independent of Tan–Zhang's Theorem 2.3, but uses the same matrix rigidity argument, reproduced above.
- At N=180, m=10 projects to Z_20 by the same reasoning.
- **Not** m=15 at N=180: the missing primary coordinate is 2²; the m(p−2) argument fails at p=2. No claim about even primes, higher powers p^e (e≥3), or arbitrary p-groups is made.
- Prime cardinality descent follows separately from block rank (Phase 15). Reduction to square-free order together with the square-free theorem in Tan–Zhang would settle prime-cardinality S→T in cyclic groups. That implication is conditional on the square-free preprint and needs a priority check; Zhou's prime-size tile result is the other direction.

Reference: Tan & Zhang, *Fuglede's Conjecture for Cyclic Groups of Square-free Order*, arXiv:2610.02218, Lemma 2.2; https://arxiv.org/pdf/2610.02218. Malikiosis, *On the structure of spectral and tiling subsets of cyclic groups*, DOI 10.1017/fms.2022.14, Corollary 6.3.
