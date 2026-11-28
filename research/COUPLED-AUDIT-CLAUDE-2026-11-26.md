# Independent audit of Phase 9 coupled relaxation (Claude, November 26, 2026)

Scope: gpu/coupled_sieve.py, gpu/coupled_proof.py, gpu/verify_coupled_certificates.py, research/COUPLED-SPECTRAL-PAIR.md.

Results
- verify_coupled_certificates.py: PASS, 62 certificates, about 10 s.
- gpu/test_coupled_sieve.py: 4 tests OK.
- Hand audit of every constraint family (difference-count bounds, exact energy identity with Ramanujan sums, Fourier-zero indicator coupling, Lam-Leung weight for the set and its complement, pure p-power indicator bound, pigeonhole bound per subgroup, swap symmetry break, Farkas leaf and branch exhaustiveness): no error found. Each family is a valid necessary condition for a spectral pair.
- Empirical soundness test, written separately from the repo code: for N in {12,18,20,24,30,36}, sizes 2 to 6, all 61,708 spectral pairs (A, L) found by brute force satisfy the verifier's constraint matrix in at least one orientation. Zero violations. This checks the model against real spectral pairs, including divisor sizes.

Caveats
- Certificates prove only that no spectral pair of that size exists. They are relaxations, so "unknown" means nothing.
- The producer and verifier share one mathematical derivation. The verifier recomputes the matrix with different code (Mobius Ramanujan sums), which catches coding errors, not a wrong derivation. The hand audit and the brute-force test above cover the derivation.
- Counts: 180: 11 of 11 certified; 360: 24 of 26 (14 and 48 unknown); 720: 17 of 43 (26 unknown); 1260, 1680, 2520: none certified.
- Not covered by this audit: the Delsarte code and the JS prime-projection test.
