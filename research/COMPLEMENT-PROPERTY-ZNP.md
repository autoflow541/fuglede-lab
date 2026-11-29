# Z_np for primes p > n: the complement property (Claude, November 28, 2026)

**Status:** research proof candidate plus exact computation, not refereed. It depends on the lab's [block-spectrum argument](BLOCK-SPECTRUM-ODD-P.md) and on the Tan–Zhang preprint (arXiv:2610.02218), neither refereed.

## Statement

Let Z(S) be the set of orders d > 1, d | n, at which the mask of S vanishes. Say **CP(n)** holds if every spectral set S in Z_n has a set C with |C| |S| = n whose nonzero differences have orders outside Z(S).

**Proposition.** If spectral implies tile in Z_n and CP(n) holds, then spectral implies tile in Z_np for every prime p > n.

This extends Somlai's Theorem 1.1 (arXiv:2607.26534), which proves the same conclusion for square-free n, to any n with CP(n).

## Proof

Let (A, L) be an m-point spectral pair in Z_n x Z_p.

1. **p does not divide m.** Tan–Zhang Theorem 2.3 gives an injective spectral pair in Z_n. It tiles there, and the product lift tiles Z_np.
2. **p divides m.** Then m >= p > n. If one side were unbalanced, the other would inject into Z_n (section 5 of the block-spectrum note), which is impossible for m > n points. So both sides are balanced with layer size k = m/p. Each layer sits in a coset of size n, so k <= n < p.
3. The local trace gives k = q + p k_ij, so q = k. (q = 0 would make W Hadamard and give m > n points in Z_n.) Every block (A_i, L_j) is then a k-point spectral pair in Z_n, so k divides n, and all A_i share the spectrum L_0.
4. Each A_i has differences with orders in Z(L_0). CP(n) gives C with |C| = n/k avoiding Z(L_0). So each A_i tiles Z_n with C, and A tiles Z_np with C x {0}.

## Computation

`scripts/check-complement-property.py n` decides CP(n) exactly. A failure at size k exists if and only if some set Z of orders has: a k-point set with all difference orders in Z (a spectrum), no (n/k)-point set with all difference orders outside Z (no complement), and a k-point set whose mask vanishes at every order in Z. The last two are 0/1 integer programs, solved exactly with `scipy.optimize.milp`. Vanishing is reduction modulo the integer polynomial Φ_d.

Validation on Z_36 against brute force: every true zero mask for k = 2, 3, 4, 6 is found feasible, 1200 random masks agree, and 800 clique queries match the DFS in `check-n36p-complements.py`.

**CP(n) holds for every n tested:**

12, 20, 24, 28, 30, 36, 42, 44, 45, 48, 50, 60, 63, 66, 70, 72, 75, 84, 90, 98, 100, 105, 108.

All are known Fuglede bases: p^a q^2 (KMSV), p^a q (Malikiosis–Kolountzakis), p^2 qr (Somlai plus Malikiosis) and square-free (Tan–Zhang). So the proposition applies to all of them.

## What looks new

Literature check (arXiv, November 28, 2026). Covered elsewhere:

- square-free n (Tan–Zhang, Somlai)
- n = p^2 q^2 with p > n (Fallon–Kiss–Mayeli–Somlai, so 36p and 100p for p > n)
- forms p^a qr (Zhang, arXiv:2210.15174, hypotheses not yet checked here)

Orders that appear **not covered** by any paper found:

- 72p (2^3 3^2 p) and 108p (2^2 3^3 p), for primes p > 72 and p > 108
- 60p, 84p and 90p (four distinct primes, one squared), for p > n
- 36p for 5 <= p <= 31 (separate argument, [N36P-FAMILY-CLAUDE-2026-11-27.md](N36P-FAMILY-CLAUDE-2026-11-27.md))

The arXiv search returned 15 hits and may miss work outside it. Treat "new" as provisional.

## Open questions

- Does CP(n) follow from spectral implies tile, perhaps via Coven–Meyerowitz (T2)? Every case tested says yes. GPT's pairs-and-triples argument is the k = 2, 3, 6 case of such a proof for n = 36.
- Run larger bases (144, 200, 216) as compute allows.
- Tile implies spectral in Z_np needs its own argument for general n.
