# Phase 15 — Galois block-rank restrictions on cyclic spectral pairs

**Status:** Derived mathematical lemma and exact validation, pending independent mathematical and priority review. The order-360 proof sweep remains incomplete.

## Lemma

Let (A,L) be an m-point spectral pair in Z_N, and suppose p^e exactly divides N with e>=2. For positive integers r,t with r+t<=e, let
a_i = |{a in A : a=i mod p^r}| and b_j = |{l in L : l=j mod p^t}|.
Then m divides every product a_i b_j.

### Argument

Write N=p^e s, gcd(p,s)=1, and H_{a,l}=zeta_N^(a*l). For u=0,...,p^(e-1)-1, the CRT gives a unit g_u modulo N satisfying g_u=1 mod s and g_u=1+p*u mod p^e. All Galois conjugates of H retain H H*=mI. Thus for distinct rows a,a', their orthogonality gives for each u

sum_l H_{a,l} conjugate(H_{a',l}) * zeta_{p^(e-1)}^(c*u*(a-a')*l) = 0,

where c is a fixed unit modulo p. Taking the discrete Fourier transform in u, each sum over l in a fixed residue modulo p^(e-1-v_p(a-a')) vanishes whenever v_p(a-a')<e-1. If a and a' lie in different classes modulo p^r, that exponent is at least e-r>=t. Summing those zero sums over the finer residue classes gives zero for each fixed l mod p^t.

Group columns by l mod p^t, and denote the corresponding rectangular submatrix H_j. Since columns of H are orthogonal, Q_j=H_j H_j* obeys Q_j^2=m Q_j. The previous calculation shows Q_j is block diagonal for the row partition mod p^r. Each block is Hermitian, with eigenvalues 0 or m, so its trace is an integer multiple of m. Its diagonal has b_j in each of its a_i entries; the trace is a_i b_j. Therefore m divides a_i b_j.

## Consequences

If m is prime, both A and L cannot occupy two or more residue classes modulo any p for which p^2 divides N. Otherwise there are two nonzero proper layer sizes with product divisible by the prime m, impossible. Thus for prime cardinality and a repeated prime in N, at least one set is contained in a single residue class mod p. Translate and reduce to Z_(N/p): if A lies in the residue class, divide A by p and project L mod N/p; if L lies in the residue class, divide L by p and project A. The reduced character matrix is the original one, so the projected side remains injective; tiling of the reduced A lifts in either case.

In the composite case, put alpha=gcd(a_i). Then alpha divides m and every b_j is divisible by m/alpha. A pair primitive on both sides forces alpha and m/alpha to be proper divisors greater than 1. In particular, this gives strong restrictions for a cardinality that is the product of two primes.

## Exact model extension

The new bounded support case adds:
- For each subgroup order d, each coset contains at most c=min(m,d,min_{p|d} d/p^max(0,v_p(d)-v_p(m))) points by the primary digit tree bound. Packing m points with this capacity gives the upper bound q*binom(c,2)+binom(r,2), where m=qc+r, on pairs with difference orders dividing d.
- Given alpha, distribute the m/alpha occupancy units over p^r layers as evenly as possible. This supplies a lower bound on the sum of binom(a_i,2); the dual lower bound uses m/alpha and p^t layers. Every nonnegative linear combination is bounded below by its minimum over divisors alpha of m.
- The primitive support case further forces a difference of full p-primary order on each side for every p|N, restricts alpha to proper nontrivial divisors, and bounds the maximum same-layer pairs by concentrating m-alpha points in one layer and alpha in another. This gives additional signed linear inequalities by minimizing over all allowed alpha.

Separate producer and exact verifier construct these constraints. Tests: 244 exactly found small-order spectral pairs, 1,200 constructed order-360 pairs, 31 exhaustive primitive normalized spectral pairs through order 12, and independent matrix agreement. The small tests support the argument but do not replace it.

## Order 360

The previous coupled certificates cover all but nondivisor sizes 14,48 at N360 (an additional run had numerical/time limits at 16 but prior archived exact certificate verifies 16). Both remaining sizes omit prime 5 and are excluded if Tan-Zhang Theorem 2.3 is used together with the known two-prime case N72. In fact every spectral set of size not divisible by 5 reduces to N72 by that theorem; tiling lifts.

The prime-power-index lemma settles m=40,45,90,120,180 and the trivial size 360. The two nondivisor multiples of 5, m=25,35, have exact certificates. Size 5 follows unconditionally from Haagerup's order-5 complex Hadamard classification: a normalized spectral character matrix is equivalent to F5. After dephasing, every nontrivial column contains all five fifth roots. Hence a character of order d projects A injectively onto a coset of the subgroup of size five in Z_d; a quotient tiling lifts to Z360. See Tadej–Zyczkowski's survey, Section 5.5 (https://chaos.if.uj.edu.pl/~karol/pdf/TZ06.pdf), citing Haagerup Theorem 2.2.

The five remaining difficult divisor sizes are 10,15,20,30,60 after the conditional prime-coordinate reduction. The unrestricted support sweep and stronger bounded model both encountered finite-budget timeouts. A relaxed histogram at m=5 was feasible, but it cannot represent the discriminating structure guaranteed by the Hadamard classification, and is not a counterexample.

For nonprimitive pairs at these sizes, the group reduces to Z180, Z120, or Z72, handled by the earlier proof candidate, the Tan-Zhang corollary, or the known two-prime theorem respectively. The primitive constrained solver therefore isolates the most relevant unresolved cases. This reduction is conditional on those proof results being accepted.

The GPU launcher RUN_N360.cmd separately performs one million sampled trials. It is not a proof of any remaining cardinality class.
