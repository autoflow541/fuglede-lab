# Targeted search and constructive aperiodic tilings

The RTX 4060 Ti targeted experiment completed 100,000 exact candidate decisions in 162.056 seconds: 20,296 both tile and spectral, 79,704 neither, 0 disagreements, 0 unknown. Of those candidates, 39,704 lacked at least one required mixed cyclotomic factor under T2 but were not tiles. The run included 20,000 known transversal controls and yielded no aperiodic tiling with an aperiodic complement. See `rtx4060ti-targeted-100000-2026-11-25.json`.

Next, `gpu/vuza_search.py` constructs verified aperiodic pairs in Z_720 of sizes 30 and 24, inspired by Jedrzejewski's *Enumeration of Vuza Canons*, Theorem 14 (https://arxiv.org/abs/1304.6609). Vary the independently translated coset complements and choices of construction parameters. Every pair is directly tested for unique sums and absence of smaller periods. A translation/reflection canonical key deduplicates motifs; equivalent motifs under multiplication by units may remain. Exact Fourier zeros and spectral cliques are checked, with witnesses supplied for tiling. Missing T2 factors among tiles and spectral failures are retained as candidates requiring independent verification. A constructive family is not an exhaustive enumeration of Vuza canons or the general conjecture.

CPU run with seed 20261130: 10,000 distinct motifs under translation/reflection, 10,000 spectra, 0 failures, 0 unknown, 0 T2 anomalies, 31 distinct exact Fourier-zero signatures. See `vuza-cpu-10000-2026-11-25.json`, including ten sample rhythm and entry pairs. The next scientific step after this validation is to search beyond standard constructive families (exact-cover/SAT enumeration of aperiodic complements and new motifs). Relevant prior work: https://arxiv.org/abs/2107.04108 .

Windows run (from existing project root):

```cmd
.venv-gpu\Scripts\python.exe gpu\vuza_search.py --backend cuda --count 10000 --seed 20261201 --output gpu-vuza-results.json
```
