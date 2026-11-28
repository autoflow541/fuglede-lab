# Order 360, size 30: character matrices of the five balanced layers

Assume an order-360 spectral pair has six points in each residue class modulo 5 on **both** sides. Phase 20 establishes this balance in a separate argument. We prove that each of the five row layers and each of the five column layers give a six-point spectral pair in the 72-coordinate. Consequently all row layers have a common spectrum. The final conversion of this assertion to a common tiling complement is a separate finite argument. This is a research proof candidate for review.

## Untwisting a character matrix

Write the group as H × Z_p, where H has exponent coprime to the odd prime p. For the application H = Z_72 and p = 5. Use product character coordinates on the dual. Write W for the m-by-m matrix of projected H-character entries, retaining an index for each original point. Projected elements can repeat. Write i for the row label and j for the column label in Z_p, and ζ for a primitive p-th root. The original matrix has entries W_xy ζ^(ij). The Galois automorphisms fixing the H-roots show that W_xy ζ^(tij) is Hadamard for every nonzero t modulo p.

Let W_j consist of the columns bearing label j and put Q_j = W_j W_j*. Since twisting these columns is a unitary diagonal row scaling, W_j*W_j = mI and Q_j² = mQ_j. For two rows of different labels, orthogonality for every t ≠ 0 gives a degree-at-most-p−1 polynomial with coefficients (Q_j)_xy vanishing at each nontrivial p-th root. Its coefficients are equal. Thus Q_j = D_j + B, where D_j is block diagonal in the row labels, and B has zero diagonal blocks and is independent of j. Row orthogonality within each label yields Σ_j D_j = mI. In particular WW* = mI + pB. This setup is the phase-family argument used in the earlier prime-coordinate notes.

Summing Q_j² = mQ_j and taking the off-diagonal blocks gives

    (B²)_off = α B,       α = m(p−2)/p.

Hence D = B²−αB is block diagonal and commutes with B. It is positive semidefinite, since each diagonal block is the corresponding compression of B². Each eigenspace E of D is preserved by B and by the row-layer projections. On the zero eigenspace the only possible B eigenvalues are 0 and α, and the trace of B there is zero because its diagonal blocks vanish. Thus B vanishes there.

On an eigenspace of D with positive eigenvalue, B has eigenvalues −t and α+t for some t>0. Both occur by the same zero-trace argument. Since WW* = mI+pB is positive semidefinite, t ≤ m/p. Conversely let V multiply the i-th row layer by ζ^i. The p conjugates V^k B V^(−k) sum to zero, and V preserves E. On a unit eigenvector of B for α+t, the other p−1 conjugates have expectations at least −t. Therefore α+t ≤ (p−1)t, giving t ≥ m/p. Equality follows.

The only possible squared singular values of W are consequently 0, m and pm. For m=30, p=5 these are 0, 30 and 150. If q is the multiplicity of 150, the trace of WW*, equal to 900, gives multiplicities 4q for 0 and 30−5q for 30.

## Local matrices and the two possibilities for q

Hereafter use m=30 and p=5. If q=0, W is itself Hadamard, the projections are injective, and they form a 30-point spectral pair in Z_72. This is impossible even by the primary digit-tree bound. Since 2 divides 30 just once, the spectrum's mask can vanish at at most one of the pure orders 2, 4, 8. In each of the nine cosets of the subgroup Z_8, two distinct row points can have only that one allowed difference order. At most two points can occupy such a coset, giving at most 18 in total.

For q>0 let S be the eigenspace of B with eigenvalue 24, equivalently the 150-eigenspace of WW*. Let E be the sum of the 24 and −6 eigenspaces of B. This is the 144-eigenspace of D, so E splits into row-layer spaces E_i. On E the orthogonal projection to S is (B+6I)/30. Each diagonal block of this projection on E_i therefore equals (1/5)I. It follows that √5 times the coordinate projection S→E_i is a coisometry U_i (its product with its adjoint is I). Thus dim E_i ≤ q. Also dim E = 5q, so all five spaces E_i have dimension q and U_i is unitary onto E_i. In this notation S consists of the vectors with components U_i h/√5, and B_ik = 6 U_i U_k* for i≠k, extended by zero off E_k.

For each j, the positive operator Q_j has norm at most 30. As Σ_j Q_j = WW* equals 150I on S, all Q_j act as 30I there. Write M_ij = W_ij W_ij*, where W_ij is the six-by-six local block. The i-th component of this eigenvector equation gives M_ij U_i = 6 U_i, since the four off-diagonal terms contribute 24 U_i. The Hermitian M_ij also preserves E_i's orthogonal complement in the i-th row layer. On that complement its square is 30M_ij by the diagonal block of Q_j²=30Q_j, since the other blocks annihilate the complement. Its eigenvalues there are consequently 0 and 30. As W_ij has 36 entries of absolute value one,

    36 = trace(M_ij) = 6q + 30 k_ij

for an integer k_ij≥0. Since 1 ≤ q ≤ 6, the two possibilities are q=1 and q=6.

## The q=1 case is impossible

If both projections were injective, W would be a submatrix of the unnormalized 72-point Fourier matrix, whose squared operator norm is 72. This contradicts the eigenvalue 150. Thus some projected row or column repeats. Spectrality and the balance assumption are symmetric, and the squared singular values are invariant under transposition, so choose the side on which a projected row repeats. Suppose rows a and a' repeat. They belong to distinct five-layers, since a point is unique within its layer. Then W*(e_a−e_a')=0, so B(e_a−e_a')=−6(e_a−e_a'). Because E splits along the row layers, e_a belongs to E_i for its own layer i. With q=1, E_i is exactly the line spanned by e_a.

Remove a from that layer, leaving a fixed five-point set X in Z_72. The remaining five basis vectors span the orthogonal complement of E_i within the layer. For each j the Gram matrix of the 5-by-6 restriction to X and L_j acts there as 30 P_j, where P_j is a rank-one orthogonal projection (k_ij=1). Their sum is 30I_5 by Σ_j D_j = 30I. Thus the P_j are pairwise orthogonal: on a unit vector in the range of one P_j, the other nonnegative contributions sum to zero. The six columns in each restriction belong to its corresponding one-dimensional range. Choosing one column from each of the five groups produces five orthogonal characters on X. This is a five-point spectral pair in Z_72.

No such pair exists. By the earlier Galois block-rank lemma at any repeated prime r of the ambient order, all products of the row and column occupancies modulo r are divisible by 5. Since 5 is prime and each side has total size 5, one side must lie in a single residue modulo r. Translation, division on that side and projection on the dual side give a five-point spectral pair at order divided by r; the orthogonal matrix ensures projected points stay distinct. Iteration leaves a divisor of 6. Groups of order below 5 are too small. In Z_6 every five-point set omits just one element, so every nontrivial character sum on it is the negative of a single nonzero term. This rules out five orthogonal characters and excludes q=1.

## The common spectrum

Thus q=6. Every local M_ij equals 6I on the entire row layer. Each local matrix is the six-point character matrix for the pair (A_i,L_j) in Z_72, so L_0 is a spectrum common to all five A_i. When using raw residues modulo 72 in both coordinates, the CRT pairing introduces a fixed unit multiplier on the dual side; it can be absorbed in the definition of every L_j. This multiplier preserves difference orders and all conclusions.

If a twelve-point C⊂Z_72 is a tiling complement for all five A_i, then C × {0} tiles with A in Z_72 × Z_5. The proof of the common-complement step is recorded separately. This note does not assume that arbitrary sets sharing a spectrum always have a common tiling complement.

## Exact checks on the archived witnesses

The following standard-library check reads the eleven witness records from the repo. It checks all 275 local blocks and all 9,900 entries in a reconstruction of the projected matrix from six independent rows. The latter independently verifies rank six on these examples. Computation takes place in the integer polynomial ring modulo Φ_72(X)=X²⁴−X¹²+1. Since the rows in each of the five layers are mutually orthogonal, have squared norm 30, and span the same six-dimensional space, the squared singular values on each witness are exactly six copies of 150 and 24 zeros.

Run the following from the repository root.

```python
import json
from pathlib import Path
from itertools import permutations
def vanish(terms):
    coefficients=[0]*72
    for exponent, weight in terms:
        coefficients[exponent%72]+=weight
    for k in range(71,23,-1):
        coefficients[k-12]+=coefficients[k]
        coefficients[k-24]-=coefficients[k]
    return not any(coefficients[:24])
pairs=json.loads(Path('research/n360-m30-primitive-pair-audit.json').read_text())
blocks=span_checks=0
for A,L in pairs:
    rows=[[a%72 for a in A if a%5==i] for i in range(5)]
    cols=[[l%72 for l in L if l%5==j] for j in range(5)]
    assert all(len(s)==len(set(s))==6 for s in rows+cols)
    for row in rows:
        for col in cols:
            for a,b in permutations(row,2):
                assert vanish([((a-b)*l,1) for l in col])
            blocks+=1
    for row in rows:
        for a in row:
            for col in cols:
                for l in col:
                    terms=[((a-x)*y+x*l,1) for x in rows[0] for y in cols[0]]
                    assert vanish(terms+[(a*l,-6)])
                    span_checks+=1
print(len(pairs), blocks, span_checks)
```

The printed counts were 11, 275 and 9900. These checks do not replace the proof for arbitrary spectral pairs.
