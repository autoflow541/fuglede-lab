# Block spectrum of H x Z_p for any odd prime p

**Status:** research proof candidate, not refereed. This writes the argument of [PHASE20-BLOCK-SPECTRUM.md](PHASE20-BLOCK-SPECTRUM.md) for a general odd prime p and unequal layers. That note states its local step numerically for p = 5. The projection statement for p not dividing m is Tan–Zhang's Theorem 2.3 (arXiv:2610.02218). Lemma 2.1 below is also theirs. GPT supplied the rectangular outline (DOT messages #226 and #227), and Claude wrote out and checked the details.

## Setting

Let H be a finite abelian group of order n, and let p be an odd prime not dividing n. Put G = H x Z_p. Let (A, L) be an m-point spectral pair in G, with L in the dual group. Rows are indexed by A and columns by L. Each point carries a label in Z_p: i for rows, j for columns. Let A_i and L_j be the layers, of sizes a_i and b_j. The character matrix has entries W_xy ζ^(ij), where ζ = e^(2πi/p) and W_xy is the H-character value. In a cyclic group the CRT pairing adds a fixed unit to the labels, which can be absorbed. Projected points may coincide. W keeps one row and one column per original point.

**Lemma 2.1 (Tan–Zhang).** Let c be nonzero mod p, and let the c_i lie in Q(ζ_n). If Σ_i c_i ζ^(ci) = 0, then all c_i are equal.

Write h = m/p and α = m − 2h. Note that h need not be an integer.

## 1. Layer Grams

Let W_j be the columns with label j, and put Q_j = W_j W_j*. On these columns the label factor is a unimodular scaling of the rows. So column orthogonality gives W_j* W_j = m I, and hence Q_j² = m Q_j. In other words, Q_j is m times a projection of rank b_j.

Take rows x and x' with labels i ≠ i'. Row orthogonality reads Σ_j ζ^((i−i')j) (Q_j)_xx' = 0. By Lemma 2.1, the entry (Q_j)_xx' does not depend on j. For two distinct rows with the same label, Σ_j (Q_j)_xx' = 0. Thus

    Q_j = D_j + B,   Σ_j D_j = m I,   WW* = m I + p B,

where D_j is block diagonal for the row labels, and B has zero diagonal blocks and does not depend on j.

## 2. Spectrum of B

Sum the off-diagonal blocks of (D_j + B)² = m(D_j + B) over j. This gives 2mB + p(B²)_off = pmB, so (B²)_off = αB. Hence D := B² − αB is block diagonal. D is positive semidefinite, since its diagonal blocks are compressions of B². D commutes with B and with every row-label projection P_i. So every eigenspace of D is invariant under B and under all the P_i, and B has trace zero on each of them.

- **On ker D:** B² = αB with α > 0, so B has eigenvalues 0 and α. With trace zero, B = 0 there.
- **On an eigenspace with eigenvalue λ > 0:** B has eigenvalues −t and α + t, where t > 0 and t(α + t) = λ. Both occur, by the trace. Positivity of WW* gives t ≤ h.
- **Pinching gives t ≥ h.** Let V = Σ_i ζ^i P_i. Then Σ_k V^k B V^(−k) = p·(diagonal blocks of B) = 0. Take a unit eigenvector of B for α + t. Each of the other p − 1 conjugates has expectation at least −t on it. So α + t ≤ (p − 1)t, which gives t ≥ h.

Hence t = h. The eigenvalues of B are 0, −h and m − h, so **WW* has eigenvalues m, 0 and pm**. Let q be the multiplicity of pm.

## 3. The spaces E_i

Let S be the (m − h)-eigenspace of B, and E the sum of the (m − h)- and (−h)-eigenspaces. Then E = ⊕ E_i with E_i = E ∩ range P_i. Trace zero on E gives dim E = pq. On E the projection onto S is (B + hI)/m, and its i-th diagonal block is (h/m) I = I/p. So √p·P_i maps S onto E_i as a coisometry, which gives dim E_i ≤ q. Since the p spaces E_i have total dimension pq, each has dimension exactly q. In particular **a_i ≥ q** for every i, and by symmetry b_j ≥ q.

## 4. Local trace

Each Q_j is at most m I, and the p of them sum to pm on S. So Q_j = m I on S. Let M_ij = W_ij W_ij* be the i-th diagonal block of Q_j. Take the i-th component of Q_j s = m s and subtract the i-th component of B s = (m − h) s. This gives M_ij = h I on E_i.

The complement F_i of E_i in range P_i lies in ker D, where B = 0. The i-th diagonal block of Q_j² = m Q_j gives M_ij² + Σ_(k≠i) B_ik B_ki = m M_ij, and the B-terms vanish on F_i. M_ij is Hermitian and preserves E_i, so it also preserves F_i. On F_i its eigenvalues are therefore 0 and m. Every entry of W has modulus one, so

    a_i b_j = trace M_ij = h q + m k_ij,   k_ij ≥ 0 an integer.

**Corollary (Tan–Zhang's projection theorem, reproved).** Suppose p does not divide m and q > 0. Then the noninteger rational h would be an eigenvalue of M_ij. But M_ij has entries in Z[ζ_n], so its eigenvalues are algebraic integers, a contradiction. So q = 0. Then W is Hadamard, which makes both projections injective, and their images form a spectral pair in H.

## 5. Unbalanced rows force injective columns

Take columns y and y' with labels j ≠ j'. Column orthogonality, grouped by row label, reads Σ_i ζ^(i(j'−j)) c_i = 0, where c_i = Σ_(x in A_i) conj(W_xy) W_xy'. By Lemma 2.1 all c_i are equal. If y and y' have the same H-projection, then c_i = a_i. **So if the a_i are not all equal, the columns project injectively to the dual of H, and m ≤ n.** The same holds with rows and columns exchanged.

## 6. Large projections force full fibres

Suppose the rows have a set P of distinct H-projections with P − P = H. This holds, for example, if |P| > n/2. For g in the dual of H, let μ(g) be the number of columns projecting to g. Its transform μ̂ lives on H. Take a nonzero t in H, realised as a difference of projections of rows x and x'. Row orthogonality reads Σ_j ζ^((i'−i)j) d_j = 0, where d_j is the mask of the column layer L_j at t, and μ̂(t) = Σ_j d_j. If the labels differ, Lemma 2.1 makes all d_j equal. So μ̂(t) = p × (a common value) ≡ 0 mod p. If the labels agree, μ̂(t) = 0. At t = 0, μ̂(0) = m. In both cases μ̂ vanishes modulo a prime above p.

Since p does not divide n, Fourier inversion holds modulo that prime. So μ(g) ≡ 0 mod p, and each site holds 0 or p columns. **Every column fibre is empty or full**, so in particular the columns are balanced, provided p divides m. (DOT #227 proposed this step; Claude checked it.)

Combining sections 5 and 6: if one side is unbalanced and m > n/2, the other side injects into a set P with |P| = m > n/2. Section 6 then makes the unbalanced side full-fibred, a contradiction. **So m > n/2 forces both sides to be balanced.**

## 7. Balanced sides

If a_i = b_j = k = m/p for all i and j, the local trace gives k = q + p k_ij. If also k < p, then q = k. Then M_ij = k I on the whole layer, so every (A_i, L_j) is a k-point spectral pair in H, and L_0 is a spectrum for every A_i.
