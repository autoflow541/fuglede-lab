# N=360, size 30: partial certificate run (Claude, November 27, 2026)

Command: `python gpu/n360_local_supports.py --sizes 30 --mode direct --seconds 300 --workers 20` (46 minimal bad supports in Z_72) and `--mode balance --seconds 600`.

Result:
- 32 of 46 direct-support cases certified infeasible; all 32 pass `verify()` from gpu/verify_coupled_certificates.py (archive: research/n360-m30-direct-partial-2026-11-27.jsonl.gz).
- 14 cases unresolved after 300 s each: 12,18,24,36,72; 2,12,24,36; 2,12,72; 3,18,36; 3,18,72; 3,36,72; 6,12,18,24,36; 6,12,18,72; 6,12,36,72; 6,24,36,72; 6,9,12,18,24; 6,9,12,24,36; 6,9,12,72; 6,9,18,24,72.
- Balance (E5 >= 10, unbalanced five-layer case): unknown after 600 s (budget). The 14 cases above are exactly the "primitive residual" for size 30 only if balance is not needed (Phase 18: the direct tiling argument does not need balance).
- Unresolved is not evidence either way. Longer budgets or the Phase 17 discrete profile branching are the next step.

## Round 2 (900 s per case, both rank-one and ranked models)
12 of the 14 remaining supports certified and verified with `verify()` (archive: research/n360-m30-round2-900s-2026-11-27.jsonl.gz): 12,18,24,36,72; 2,12,24,36; 2,12,72; 3,36,72; 6,12,18,24,36; 6,12,18,72; 6,12,36,72; 6,24,36,72; 6,9,12,18,24; 6,9,12,24,36; 6,9,12,72; 6,9,18,24,72. Total direct supports certified: 44 of 46.
Still unresolved after 900 s in both models: 3,18,36 and 3,18,72. Reran with 3000 s.
This is a direct-support exclusion list for the tiling argument of Phase 18 (a complement in Z_72 avoiding the within-layer support). It is not a complete size-30 proof until all 46 are certified, and the non-primitive descent and the primitive-pair reductions of Phases 16 to 19 are relied on as stated there.

## Roster replay and the two last supports (November 27, 2026)
- Recomputed the minimal bad supports for m=30 with the repo's clique code: 46. Replayed every certified record on this branch with `verify()`: 51 records, 44 distinct supports, all inside the list of 46. Uncovered: exactly 3,18,36 and 3,18,72. All 44 come from direct-support modes; in gpu/coupled_proof.py the five-layer balance rows are added only in the balanced_support and unbalanced_5 modes, so these 44 need no balance assumption.
- GPT reports direct certificates for 3,18,36 (1,632 leaves) and 3,18,72 (1,496 leaves) in a Phase 20 package. Not replayed here yet: the package was not available on this machine.
- Their added constraint: for a 30-point set with Fourier zeros at orders 3, 18 and 36 (or 72), within each residue class mod 3 the three mod-9 counts are a permutation of (2,2,6). Checked independently by exact integer feasibility (scripts/check-mod9-226-constraint.py: count vectors mod 36 or 72, exact cyclotomic divisibility, every triple summing to 10, each class): only permutations of (2,2,6) are feasible, for both supports. So the constraint is a valid necessary condition.
- Nonprimitive descent for m=30 (re-checked): a pair contained in one residue class mod 2, 3 or 5 reduces to N=180 (m=30 covered by the N180 proof candidate), N=120 (index 4, prime-power-index lemma) or N=72 (2-primary tree bound gives m <= 9*2 = 18 < 30, so no pair). Tilings lift.
