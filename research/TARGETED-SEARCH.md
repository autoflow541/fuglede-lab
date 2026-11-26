# From random screening to structured research

RTX 4060 Ti, N=720, cardinality 30, seed 20261126: 1,000,000 random trials in 15.53 seconds (64,392 trials/second), 996,782 modular rejections, 3,218 survivors. 7,138 exact decisions included 3,920 rejection audits. No exact disagreements or unresolved decisions; 992,862 screened rejections were not independently audited. Data are in `rtx4060ti-n720-million-2026-11-25.json`. Trials may repeat. This is not an exhaustive result or proof.

The 99.6782% rejection rate motivates `gpu/targeted.py`: mixed prime-order cycles (cardinalities 30 and 31, latter cannot tile N=720), low and high prime-power CRT grids with checkerboard switches that preserve pairwise marginals but perturb triple marginals, plus verified transversal controls. Each pattern is exactly checked regardless of its modular screen result. The spectral solver uses a greedy coloring upper bound for the clique search and verifies positive witnesses. The new solver matches the original on all 1,023 origin-normalized patterns through N=10. It reports missing mixed cyclotomic factors for possible Coven–Meyerowitz T2 investigation; a missing factor is interesting only if accompanied by a valid tile, and any anomaly requires independent verification. Structured families are chosen heuristically and may be mathematically restricted; they are not claimed to cover all possible counterexamples.

CPU pilot: 10,000 trials, 2,033 both yes, 7,967 both no, 0 unknowns, 0 discrepancies, 3,967 missing mixed T2 orders (all non-tiles), and no aperiodic tile with an aperiodic witness. The GPU computes a necessary-condition upper bound; exact CPU work is deliberately retained for all targeted trials. No CUDA speedup is assumed for this new search.

Reference: Łaba and Londner, *On the minimal period of integer tilings*, DOI https://doi.org/10.1112/blms.70023 (conditions T1 and T2). No claim that the specific group order remains open without further literature verification.

Next run: 100,000 structured trials, new fixed seed. From the project root:

```cmd
.venv-gpu\Scripts\python.exe gpu\targeted.py --backend cuda --count 100000 --seed 20261128 --output gpu-targeted-results.json
```
