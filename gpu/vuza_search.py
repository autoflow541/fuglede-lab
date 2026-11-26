"""Verified Vuza-canon search for N=720 and cardinality 30.

Constructs tiling witnesses first, then checks spectra and T2 factors exactly.
Inspired by Jedrzejewski, Enumeration of Vuza Canons, Theorem 14
(https://arxiv.org/abs/1304.6609). Every generated pair is checked directly.
"""
from __future__ import annotations
import argparse
import json
import random
import subprocess
import sys
import time
from pathlib import Path

root=Path.cwd()
if (root/'gpu'/'screen.py').exists():sys.path.insert(0,str(root/'gpu'))
try:
    from targeted import VERIFIER, t2_missing
except ImportError:
    from Fuglede_Targeted import VERIFIER, t2_missing
from screen import CudaScreen, ROOT, cpu_bounds, plan, verify

N=720
PARAMS=((8,3,5,2,3),(8,3,3,2,5),(3,8,2,3,5))
# Instead of searching for a tiling, supply a verified constructive witness.
KNOWN=VERIFIER.replace('function analyze(n,a,budget){','function analyze(n,input,budget){const {a,complement}=input;')
KNOWN=KNOWN.replace("const t=n%m?{state:'no',reason:'Cardinality does not divide order',nodes:0}:z.zeros.length<m-1?{state:'no',reason:'Fourier bound',nodes:0}:exactCover(n,a,budget);", "const t={state:'yes',witness:complement,nodes:0,reason:'Constructive tile witness verified'};")
assert 'const {a,complement}=input;' in KNOWN and 'Constructive tile witness verified' in KNOWN


def sums(a,b):return {(x+y)%N for x in a for y in b}
def scale(k,m):return [k*i for i in range(m)]
def periods(a):
    A=set(a)
    # A period must send a fixed element to another element of A.
    o=min(A)
    return [d for d in ((x-o)%N for x in A) if d and all((x+d)%N in A for x in A)]


def canonical(a):
    # Exact translation/reflection equivalence key, not full affine equivalence.
    A=set(a)
    return min(tuple(sorted((sgn*(x-o))%N for x in A)) for o in A for sgn in (-1,1))


def construct(rng,par):
    n1,n2,n3,p1,p2=par
    S=sums(scale(n1*p1*n3,n2),scale(n2*p2*n3,n1))
    U=scale(n1*n2*n3*p1,p2); V=scale(n1*n2*n3*p2,p1)
    R=set(); modes=[rng.randrange(2) for _ in range(n3)]
    if len(set(modes))<2:modes[0]=1-modes[0]
    for k,mode in enumerate(modes):
        if mode==0:
            beta=rng.choice((1,n2,p2)); T=sums(U,scale(beta*n1*n3,p1))
        else:
            alpha=rng.choice((1,n1,p1)); T=sums(scale(alpha*n2*n3,p2),V)
        offset=k+n3*rng.randrange(N//n3)
        R.update((x+offset)%N for x in T)
    if len(S)*len(R)!=N or len(sums(S,R))!=N:raise RuntimeError('Invalid constructed pair')
    if periods(S) or periods(R):return None
    A=list(canonical(R)); B=sorted(S)
    # Canonicalizing may reflect R. When necessary reflect its complement too.
    if len(sums(A,B))!=N:B=sorted((-s)%N for s in S)
    if len(sums(A,B))!=N or periods(A) or periods(B):raise RuntimeError('Canonical witness failed')
    return A,B


def run(args):
    p,ds,phi,w=plan(N)
    gpu=CudaScreen(N,p,phi,w) if args.backend=='cuda' else None
    bound=gpu.bounds if gpu else lambda A:cpu_bounds(A,p,phi,w)
    rng=random.Random(args.seed); seen=set(); hist={}; start=time.perf_counter()
    s=dict(n=N,cardinality=30,requested=args.count,backend=args.backend,device=gpu.device if gpu else 'CPU reference',seed=args.seed,budget=args.budget,attempts=0,periodic_rejected=0,equivalent_rejected=0,verified_aperiodic_tiles=0,spectral_yes=0,spectral_no=0,inconclusive=0,t2_candidates=[],spectral_counterexamples=[],inconclusive_examples=[],by_parameters={},sample_canons=[],note='Translation/reflection deduplicated within this run; other affine equivalences may remain. All tiling witnesses and spectral yes/no decisions checked exactly. Constructed family is not exhaustive.')
    proc=subprocess.Popen(['node','-e',KNOWN,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    try:
        while s['verified_aperiodic_tiles']<args.count:
            group=[]
            while len(group)<min(args.batch_size,args.count-s['verified_aperiodic_tiles']):
                if s['attempts']>=args.count*200:break
                par=rng.choice(PARAMS);s['attempts']+=1
                pair=construct(rng,par)
                if pair is None:s['periodic_rejected']+=1;continue
                A,B=pair;key=tuple(A)
                if key in seen:s['equivalent_rejected']+=1;continue
                seen.add(key);group.append((par,A,B))
            if not group:break
            masks=[a for _,a,_ in group]; upper=bound(masks)
            if len(upper)!=len(masks) or upper[:32]!=cpu_bounds(masks[:32],p,phi,w):raise RuntimeError('GPU modular mismatch')
            results=verify(proc,N,[{'a':a,'complement':b} for _,a,b in group],args.budget)
            for (par,a,b),u,r in zip(group,upper,results):
                if u<len(r['zeros']) or u<len(a)-1 or r['tiling']['state']!='yes' or r['tiling']['periods'] or r['periods']:raise RuntimeError('Invalid aperiodic tiling certificate')
                state=r['spectral']['state'];s['verified_aperiodic_tiles']+=1
                k='spectral_yes' if state=='yes' else 'spectral_no' if state=='no' else 'inconclusive';s[k]+=1
                f=s['by_parameters'].setdefault(str(par),{'checked':0,'spectral_yes':0,'spectral_no':0,'inconclusive':0,'missing_t2':0});f['checked']+=1;f[k]+=1
                missing=t2_missing(r)
                if missing:f['missing_t2']+=1;s['t2_candidates'].append({'missing_orders':missing,**r})
                if state=='no':s['spectral_counterexamples'].append(r)
                elif state=='unknown' and len(s['inconclusive_examples'])<20:s['inconclusive_examples'].append(r)
                if len(s['sample_canons'])<10:s['sample_canons'].append({'parameters':par,'motif':a,'entries':b,'spectrum':r['spectral'].get('witness'),'zero_orders':r['zeroOrders']})
                fingerprint=','.join(map(str,r['zeroOrders']));hist[fingerprint]=hist.get(fingerprint,0)+1
            s['exact_zero_signatures']=hist;s['elapsed_seconds']=round(time.perf_counter()-start,3)
            tmp=args.output.with_suffix(args.output.suffix+'.tmp');tmp.write_text(json.dumps(s,indent=2)+'\n',encoding='utf-8');tmp.replace(args.output)
            print(f"{s['verified_aperiodic_tiles']:,}/{args.count:,} verified Vuza canons; {s['spectral_no']} spectral discrepancies; {len(s['t2_candidates'])} T2 anomalies; {s['inconclusive']} unknown",flush=True)
            if s['spectral_counterexamples'] or s['t2_candidates']:break
    finally:
        proc.stdin.close();proc.wait(timeout=15)
    return s


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--backend',choices=['cuda','cpu'],default='cuda');parser.add_argument('--count',type=int,default=10000);parser.add_argument('--seed',type=int,default=20261129);parser.add_argument('--budget',type=int,default=100000);parser.add_argument('--batch-size',type=int,default=100);parser.add_argument('--output',type=Path,default=Path('gpu-vuza-results.json'));args=parser.parse_args()
    if args.count<1 or args.budget<1 or not 1<=args.batch_size<=4096:parser.error('Invalid parameters')
    run(args);print(f'Report: {args.output.resolve()}')
if __name__=='__main__':main()
