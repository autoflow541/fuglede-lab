# Fuglede Lab

Auto-Flow Automations research project examining the spectral set conjecture for finite cyclic groups and its connection to one-dimensional mathematics and rhythmic tiling.

## Run

- Open `web/index.html` in a modern desktop browser. Offline, no dependencies or external services.
- For command-line experiments, install Node.js 18 or newer and run `npm test`, `npm run build`, or `npm run research -- random 180 500 20261125 100000`.
- `node scripts/research.cjs baseline` reproduces the baseline JSON. `node scripts/research.cjs exhaustive 16` checks all origin-normalized patterns of length 16 (max 17), unless a disagreement is found first.

## What the tool actually proves

For a fixed pattern A in Z_N: a tiling decision is an exact-cover search over translates, and a spectral decision is a clique search using exact cyclotomic polynomial arithmetic. Positive witnesses are verified; a negative result requires complete search or a proven necessary-condition failure. Budget-limited results remain unknown. The visual Fourier magnitudes are approximate and never used as evidence. A disagreement is a candidate counterexample requiring independent verification. Finite testing never establishes the unrestricted conjecture.

## Repository

- `src/engine.cjs`: exact research engine
- `web/template.html`: browser UI, worker and MIDI export
- `web/index.html`: generated standalone lab
- `scripts/`: reproducible research and build
- `test/`: witness checks and independent brute-force comparison
- `research/`: baseline experiment data
- `docs/ROADMAP.md`: next research steps, including GPU acceleration

## Baseline, November 25, 2026

- All 4,095 subsets containing zero over N=1–12: 170 both yes, 3,925 both no, zero discrepancies, zero unknowns.
- N=180, 500 seeded random trials: 53 both yes, 447 both no, zero discrepancies, zero unknowns. Trials can repeat patterns; not exhaustive.
- N=72 known Vuza motif: aperiodic tiling complement and exact 12-frequency spectrum.
- Independent brute-force cross-check: all 1,023 origin-normalized sets through N=10 agreed.

## Research references

- Fuglede (1974): https://doi.org/10.1016/0022-1236(74)90072-X
- Dutkay & Lai: https://arxiv.org/abs/1301.0814
- Andreatta, Guichaoua, Juillet: https://doi.org/10.3842/SIGMA.2024.009
- Kolountzakis & Matolcsi: https://arxiv.org/abs/0810.4338
- 72-step example: https://alpof.wordpress.com/2018/07/22/rhythmic-canons-6/

Research prototype; no proof of the general conjecture is claimed.

## Music export and deployment

`python scripts/make-fuglede-midi.py Fuglede_720_B_Minor_Canon.mid` creates an original four-instrument MIDI canon from an exact 720-step Vuza witness recorded in the RTX 4060 Ti experiments. Every sixteenth-note position is covered once by the combined canon entries; pitches are an artistic mapping of the exact spectrum to B natural minor. 36 bars of 5/4 at 90 BPM, MIDI format 1.

The GitHub Pages workflow builds and tests the app and deploys only `web/index.html`. Enable the GitHub Actions Pages source in the repository settings if supported by its visibility and plan. The research archives are not included in the static site artifact.

See `research/N360-PHASE18.md` and `research/ODD-PRIME-SQUARE-ELIMINATION.md` for the latest proof candidates; independent review remains essential.
