# Phase 17-18 independent review (Claude, November 27, 2026)

Labels: Verified (run here), Derived (argued here), Unverified, Proposal.

## 1. Runs (all Verified)
- verify_phase17.py, verify_phase18.py, verify_phase16.py, verify_n180_complete.py: pass.
- test_n360_signature_proof (7 tests), `npm test`, `node scripts/test-prime-square-projection.cjs` (790 pairs, orders 18, 36, 50): pass.
- Patch import: 19 files, line-ending noise excluded. The patch adds .github/workflows/pages.yml (triggers only on push to main, builds web/index.html only). Read it before running; no network calls in the new Python code (scanned for subprocess, socket, urllib, eval, exec).
- Size 60 at N=360 is complete: all 16 minimal bad supports have certificates; nonprimitive pairs descend to 180, 120, 72.

## 2. Odd prime-square elimination (ODD-PRIME-SQUARE-ELIMINATION.md)

Statement: H finite abelian of exponent coprime to an odd prime p; (A, L) an m-point spectral pair in H x Z_(p^2) with p not dividing m. Then both projections to H are injective and form a spectral pair.

Audit (Derived): I re-derived every step and found no error.
1. F = C_xy eta^(ij) zeta^(ib+aj) with eta = zeta_(p^2), zeta = zeta_p, i, j, a, b the base-p digits, is the correct expansion of eta^(alpha beta).
2. Rows with i != i': the Galois maps eta -> eta^(1+pt) fix Q(zeta_n, zeta_p). Applied to the orthogonality relation and then a DFT over t, each layer sum S_j vanishes, since i - i' is a unit mod p. Then zeta -> zeta^u gives the same for every u != 0. So F(u,v) has orthogonal rows for u, v nonzero.
3. Rows with i = i': eta^(ij) and the ib phases cancel; zeta -> zeta^v gives orthogonality for every v != 0 and every u.
4. Phase-elimination lemma: for Q_b = W_b W_b*, Q_b^2 = m Q_b. Row orthogonality for all u != 0 forces the polynomial in X with coefficients (Q_b)_xx' to be a multiple of 1 + X + ... + X^(p-1) for rows with different labels, so every Q_b has the same off-diagonal block part B. Summing Q_b^2 = m Q_b and taking off-diagonal blocks gives p (B^2)_off = m (p-2) B. Because p does not divide m(p-2), B lies in p M(R), then in p^(2k+1) M(R) by induction. The ring of cyclotomic integers is a free Z-module, so the intersection over k is 0 and B = 0. Then W W* = sum of Q_b = mI.
5. Apply the lemma to W = F(0,v) with labels (i, b), then to C = F(0,0) with labels (a, j). C is Hadamard; identical rows would have inner product m, so the projections are injective and C is the character matrix of the projected pair.
Limits: needs p odd (the factor p - 2 vanishes at p = 2) and p not dividing m.

Consequences (conditional on the theorem plus Z_40, Z_20 being Fuglede groups): N=360, m = 10 and 20 (via Z_40); N=180, m = 10 (via Z_20). Not N=180, m=15 (needs the prime 2).

Extension to higher prime powers: not proved. Tests on odd p^e (this run, using the repo's brute-force method): 75 (p=5, e=2, m<=4): 1,825 pairs, 0 violations; 98 (p=7): 133 pairs, 0; 54 (p=3, e=3, m<=5): 81 pairs, 0; 63, 99, 135: no pairs in range (vacuous). Even p (earlier runs): 12, 20, 36, 40 with p = 2, e = 2 or 3: 0 violations. The evidence for e >= 3 is thin. A route: peel the top digit with eta -> eta^(1+p^(e-1) t), then reuse the lemma; each peeling step needs the new row/column phase families to remain Hadamard, which is not checked. p = 2 would need a different argument for the m(p-2) step.

Originality: not established. The statement for exponent p is Tan-Zhang's prime-coordinate elimination (arXiv:2610.02218 Thm 2.3 and the corollary for H x Z_P). Searches found no source for Z_(p^2). Related but different: Zhang arXiv:2109.08400 (Z_p x Z_(p^n)), Shi arXiv:1906.11717, Zhou arXiv:2412.18132 (Z_(p^2) x Z_(p^2)). I could not read Tan-Zhang's full text, so whether it contains a prime-square version is open. Before a preprint: read arXiv:2610.02218 in full, get the proof refereed by a working mathematician, and cite their Lemma 2.2 as the origin of the rigidity argument.

## 3. Laba-Londner Corollary 6.2
The correct paper is arXiv:2106.14042 (Forum Math Pi 10:e8, 2022); my earlier guess of 2106.14044 was a different paper. The introduction states, verbatim: the Coven-Meyerowitz argument gives (T2) when M = p_1^n_1 ... p_K^n_K "and at most two of p_1,...,p_K divide both |A| and |B|", with details in Corollary 6.2. For M = 180 and 360, 5 appears once, so it cannot divide both factors, so at most two primes (2, 3) divide both. So tile-to-spectral holds at 180 and 360 given (T1)+(T2) => spectral (Malikiosis Thm 3.5(II), cited by GPT, not read here). The text of Corollary 6.2 itself was not read verbatim.

## 4. Size 30 at N=360
Open. The 46 minimal bad supports and the balance step were launched with 300 s per support and 600 s for balance (see section 5 for what finished).

## 5. Pages
Workflow: pages.yml deploys web/index.html on push to main.
