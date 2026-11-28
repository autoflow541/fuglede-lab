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
