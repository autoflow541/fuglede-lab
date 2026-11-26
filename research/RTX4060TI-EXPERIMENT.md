# RTX 4060 Ti validation — 2026-11-25

The uploaded CUDA validation report identifies NVIDIA GeForce RTX 4060 Ti and records 1,000 independent exact CPU decisions. A separate CPU rerun with the same seed and parameters matched all logical outcome counts. The 10,000-trial CUDA report matches `modular-screen-cpu.json` on all logical outcome counts. Its 1.614 s elapsed time corresponds to about 6,196 trials/s; the CPU reference elapsed time of 2.408 s corresponds to about 4,153 trials/s. The 1.49x ratio is an end-to-end cross-machine comparison, not an isolated hardware benchmark. The 1,000-trial run uses the same seed and is a prefix of the 10,000-trial run, so their counts should not be added as distinct patterns.

10,000 trials: 8,107 modular rejections, 1,941 exact decisions (including 48 audited rejections), zero inconclusive, zero disagreements. 8,059 rejected trials were not individually audited. Trial draws may repeat.

## Next experiment

N=720, cardinality 30 (three distinct prime factors), fixed seed 20261126. Pilot CPU run of 5,000 random candidates: 4,983 modular rejections, 49 exact checks, zero disagreements or unknowns. A one-million-trial CUDA run is primarily a larger throughput and screening baseline, not a claim that uniform random sampling targets the hardest sets or that this order is unresolved. The next algorithmic improvement should generate candidates with structured Fourier zeros, including aperiodic tilings and nondivisor cardinalities in spectral searches.

Windows command from repository root:

```cmd
.venv-gpu\Scripts\python.exe gpu\screen.py --backend cuda --n 720 --size 30 --count 1000000 --seed 20261126 --output gpu-n720-million.json
```
