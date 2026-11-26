# Research roadmap

1. Independent certificate checker with exact integer arithmetic; maintain regression corpus and check published constructions.
2. Add equivalence reduction (translations, reflection, multiplication by units modulo N), exact-cover branching improvements and graph coloring bounds.
3. Target unresolved prime factorizations rather than ordinary small cycles. Enumerate aperiodic tiling pairs and investigate Coven–Meyerowitz T2 conditions; verify current published cases before classifying any order as open.
4. Scale from individual patterns to resumable parallel jobs; write manifests with seed, solver version, node budget, source, hashes and result counts.
5. GPU exploration: use the user's local machine and an optional CUDA or WebGPU backend to batch-screen candidate differences, modular correlations, or FFT magnitudes. The GPU may rank candidates or generate potential witnesses; all decisions require exact CPU verification. Benchmark end-to-end against CPU baseline before claiming speedup. No GPU access from current cloud workspace.
6. Continuous one-dimensional reductions: implement finite-to-integer lift construction and verify assumptions from Dutkay & Lai rather than asserting every finite result automatically gives a continuous result.
7. Export rhythmic canons to MIDI, explore variations under transposition and cyclic symmetry, record original compositions separately from mathematical evidence.
