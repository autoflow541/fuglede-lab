"""Lossless modular necessary-condition screening for cyclic Fuglede search.

CUDA is optional; --backend cpu uses the same finite-field arithmetic.
Candidates not rejected by the bound are sent to the exact Node.js engine.
"""
from __future__ import annotations
import argparse
import json
import math
import random
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def factors(n):
    answer = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            answer.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        answer.append(n)
    return answer


def prime(p):
    return p >= 2 and all(p % d for d in range(2, math.isqrt(p) + 1))


def totient(n):
    result = n
    for f in factors(n):
        result = result // f * (f - 1)
    return result


def plan(n):
    # p > N prevents accidental reduction of cardinality to zero.
    p = 2 * n + 1
    while not prime(p):
        p += n
    pf = factors(p - 1)
    g = next(x for x in range(2, p) if all(pow(x, (p - 1) // f, p) != 1 for f in pf))
    ds = [d for d in range(2, n + 1) if n % d == 0]
    roots = [pow(g, (p - 1) // d, p) for d in ds]
    for d, r in zip(ds, roots):
        assert pow(r, d, p) == 1 and all(pow(r, d // q, p) != 1 for q in factors(d))
    weights = [[pow(r, a, p) for a in range(n)] for r in roots]
    return p, ds, [totient(d) for d in ds], weights


def cpu_bounds(patterns, p, multiplicities, weights):
    return [sum(m for m, w in zip(multiplicities, weights) if sum(w[a] for a in A) % p == 0) for A in patterns]


KERNEL = r'''
extern "C" __global__ void screen(const unsigned char* a, const unsigned int* w,
 const unsigned int* phi, unsigned int* out, int n, int nd, unsigned int p, int count) {
  int i = blockDim.x * blockIdx.x + threadIdx.x;
  if (i >= count) return;
  unsigned int upper = 0;
  for (int j = 0; j < nd; ++j) {
    unsigned long long sum = 0;
    for (int k = 0; k < n; ++k) sum += (unsigned long long)a[i*n+k] * w[j*n+k];
    if (sum % p == 0) upper += phi[j];
  }
  out[i] = upper;
}
'''


class CudaScreen:
    def __init__(self, n, p, multiplicities, weights):
        import cupy as cp
        import numpy as np
        self.cp, self.np, self.n, self.p = cp, np, n, p
        if cp.cuda.runtime.getDeviceCount() < 1:
            raise RuntimeError('No CUDA device detected')
        name = cp.cuda.runtime.getDeviceProperties(cp.cuda.Device().id)['name']
        self.device = name.decode() if isinstance(name, bytes) else str(name)
        self.w = cp.asarray(weights, dtype=cp.uint32).reshape(-1, n)
        self.phi = cp.asarray(multiplicities, dtype=cp.uint32)
        self.kernel = cp.RawKernel(KERNEL, 'screen')

    def bounds(self, patterns):
        cp, np = self.cp, self.np
        masks = np.zeros((len(patterns), self.n), dtype=np.uint8)
        for i, A in enumerate(patterns):
            masks[i, A] = 1
        dev = cp.asarray(masks)
        out = cp.empty(len(patterns), dtype=cp.uint32)
        self.kernel(((len(patterns)+127)//128,), (128,), (dev, self.w, self.phi, out, np.int32(self.n), np.int32(len(self.phi)), np.uint32(self.p), np.int32(len(patterns))))
        return out.get().tolist()


def candidates(n, count, seed, size):
    r = random.Random(seed)
    divisors = [d for d in range(1, n+1) if n%d == 0]
    for _ in range(count):
        m = size if size is not None else r.choice(divisors)
        yield [0, *sorted(r.sample(range(1, n), m-1))]


def verify(proc, n, patterns, budget):
    if not patterns:
        return []
    proc.stdin.write(json.dumps({'n': n, 'patterns': patterns, 'budget': budget})+'\n')
    proc.stdin.flush()
    line = proc.stdout.readline()
    if not line:
        raise RuntimeError('Exact Node.js verifier exited unexpectedly')
    result = json.loads(line)
    if 'error' in result:
        raise RuntimeError(result['error'])
    return result['results']


def run(args):
    n = args.n
    p, ds, phi, weights = plan(n)
    gpu = CudaScreen(n, p, phi, weights) if args.backend == 'cuda' else None
    backend = gpu.bounds if gpu else lambda A: cpu_bounds(A, p, phi, weights)
    stats = dict(n=n, seed=args.seed, requested=args.count, backend=args.backend, device=gpu.device if gpu else 'CPU reference', prime=p, divisors=ds, size=args.size, batch_size=args.batch_size, budget=args.budget, generated=0, screened_both_no=0, exact_verified=0, audited_rejections=0, exact_both_yes=0, exact_both_no=0, inconclusive=0, counterexamples=[])
    start = time.perf_counter()
    proc = subprocess.Popen(['node', str(ROOT/'scripts'/'verify-stream.cjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
    try:
        it = iter(candidates(n,args.count,args.seed,args.size))
        while stats['generated'] < args.count:
            batch = [next(it) for _ in range(min(args.batch_size,args.count-stats['generated']))]
            upper = backend(batch)
            if len(upper) != len(batch):
                raise RuntimeError('Screening output length mismatch')
            rejects = [A for A,u in zip(batch,upper) if u<len(A)-1]
            survivors = [A for A,u in zip(batch,upper) if u>=len(A)-1]
            audits = rejects if args.verify_all else rejects[:args.audit]
            # Audit GPU arithmetic against CPU reference on the first few patterns of every batch.
            check = min(32,len(batch))
            if upper[:check] != cpu_bounds(batch[:check],p,phi,weights):
                raise RuntimeError('CUDA / CPU modular arithmetic disagreement')
            stats['generated'] += len(batch)
            stats['screened_both_no'] += len(rejects)
            stats['audited_rejections'] += len(audits)
            results=verify(proc,n,survivors+audits,args.budget)
            for result in results:
                stats['exact_verified'] += 1
                if result['counterexample']:
                    stats['counterexamples'].append(result)
                elif 'unknown' in (result['tiling']['state'],result['spectral']['state']):
                    stats['inconclusive'] += 1
                elif result['spectral']['state']=='yes':
                    stats['exact_both_yes'] += 1
                else:
                    stats['exact_both_no'] += 1
            # Independently verify every audited rejection was indeed both no.
            # Rejected sets were appended after survivors, so check them explicitly.
            # An inconsistency is a backend failure, not a mathematical discovery.
            if audits:
                check_results=results[len(survivors):]
                if any(x['tiling']['state']!='no' or x['spectral']['state']!='no' for x in check_results):
                    raise RuntimeError('Screening certificate failed exact CPU audit')
            print(f"{stats['generated']:,}/{args.count:,} screened; {stats['exact_verified']:,} exact checks; {len(stats['counterexamples'])} candidates",flush=True)
            if stats['counterexamples']:
                break
    finally:
        proc.stdin.close()
        proc.wait(timeout=15)
    stats['elapsed_seconds']=round(time.perf_counter()-start,3)
    stats['unaudited_screened_rejections']=stats['screened_both_no']-stats['audited_rejections']
    stats['note']='Modular screening is a necessary-condition filter. Only exact_verified counts are independent CPU decisions; no general theorem follows from finite sampling.'
    return stats


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend',choices=['cuda','cpu'],default='cuda')
    parser.add_argument('--n',type=int,default=180)
    parser.add_argument('--size',type=int)
    parser.add_argument('--count',type=int,default=10000)
    parser.add_argument('--seed',type=int,default=20261125)
    parser.add_argument('--batch-size',type=int,default=4096)
    parser.add_argument('--budget',type=int,default=100000)
    parser.add_argument('--audit',type=int,default=16,help='exact CPU checks among rejected patterns in every batch')
    parser.add_argument('--verify-all',action='store_true')
    parser.add_argument('--output',type=Path,default=Path('gpu-results.json'))
    args=parser.parse_args()
    if not 2<=args.n<=720 or args.count<1 or not 1<=args.batch_size<=65536 or args.audit<0 or args.budget<1 or (args.size is not None and not 1<=args.size<=args.n):
        parser.error('Require 2≤N≤720, valid size/count/budget and batch size 1–65536')
    stats=run(args)
    args.output.write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
    print(f'Report: {args.output.resolve()}')


if __name__=='__main__':
    main()
