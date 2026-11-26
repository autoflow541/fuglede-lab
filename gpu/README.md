# RTX 4060 Ti / CUDA research worker

Windows setup (PowerShell, from repository root; Python 3.11+ and Node 18+ with compatible CuPy wheel support required):

```powershell
nvidia-smi
py -m venv .venv-gpu
.\.venv-gpu\Scripts\python.exe -m pip install -r gpu/requirements.txt
.\.venv-gpu\Scripts\python.exe gpu/screen.py --backend cuda --n 180 --count 10000 --output gpu-results.json
```

CuPy CUDA 12 wheel and optional NVIDIA CUDA component wheels: https://docs.cupy.dev/en/stable/install.html . Use a current NVIDIA driver. If CUDA initialization fails, the program stops rather than silently switching to CPU. CPU comparison: `python gpu/screen.py --backend cpu --n 180 --count 10000 --output cpu-results.json`. Use `--verify-all` for independent exact verification of every screened pattern. Restrict candidate cardinality with `--size`.

## Mathematical screening certificate

Let `P_A(x)=sum(x^a for a in A)`. For each divisor d of N with d>1, if `Phi_d` divides `P_A` over the integers, it also divides the reduction modulo any prime p. Choose p congruent to 1 modulo N, and a field element r of exact order d. Thus `P_A(r) != 0 (mod p)` proves that no primitive complex root of order d is a zero. A modular zero is only a possible complex zero. Sum Euler's totient phi(d) over the possible d to get an upper bound U on the number of nonzero Fourier indices which vanish. Spectrality requires U >= |A|-1 (translate a spectrum to contain 0). Tiling also requires this bound: the complement B has |B|=N/|A|, and uncertainty gives |supp(DFT(B))| >= N/|B| = |A|. All its non-DC support must occur at zeros of A. Therefore U < |A|-1 rules out both directions. CUDA evaluates the integer residues in parallel (no floating point); the CPU exact solver verifies every surviving candidate and audits rejected candidates. `--verify-all` verifies every rejection as well. Backend arithmetic is audited against the CPU reference every batch.

The GPU backend is not benchmarked yet on physical NVIDIA hardware. No throughput or proof of the unrestricted conjecture is claimed. Save reports, solver version, seed and parameters for reproducibility. Candidate draws need not be unique.
