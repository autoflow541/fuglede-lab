"""Exact joint p-primary layer profiles permitted by the Galois rank lemma.

For N=360, this enumerates two nested binary layer partitions (mod 2,4)
and the ternary partition (mod 3).  The existence of a compatible pair of
layer occupancy vectors is necessary, not sufficient, for spectrality.
"""
from functools import lru_cache
from itertools import product
from math import gcd, comb

def compositions(n,k):
    if k==1:
        yield (n,);return
    for a in range(n+1):
        for tail in compositions(n-a,k-1):yield (a,*tail)

@lru_cache(None)
def profiles(m,p,e,primitive):
    from collections import defaultdict
    out=defaultdict(set)
    for a in compositions(m,p**(e-1)):
        layers=[tuple(sum(a[i::p**r]) for i in range(p**r)) for r in range(1,e)]
        if primitive and max(layers[0])==m:continue
        g=tuple(gcd(*x) for x in layers)
        out[g].add(tuple(sum(comb(v,2) for v in x) for x in layers))
    return tuple((g,tuple(sorted(v))) for g,v in sorted(out.items()))

@lru_cache(None)
def joint_points(m,p,e,primitive):
    pr=profiles(m,p,e,primitive);points=set()
    for ga,a in pr:
        for gb,b in pr:
            if all(ga[r-1]*gb[t-1]%m==0 for r in range(1,e) for t in range(1,e-r+1)):
                points.update(x+y for x,y in product(a,b))
    return tuple(sorted(points))

@lru_cache(None)
def directional_bounds(m,p,e,primitive,directions):
    pts=joint_points(m,p,e,primitive)
    if not pts:return ()
    return tuple((w,min(sum(v*x for v,x in zip(w,q)) for q in pts)) for w in directions)

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('--m',type=int,nargs='+',default=[10,15,20,30,60]);o=a.parse_args()
    for m in o.m:
        for p,e in ((2,3),(3,2)):
            pts=joint_points(m,p,e,True);print(m,p,len(pts),'profiles',sum(len(v) for g,v in profiles(m,p,e,True)),flush=True)

@lru_cache(None)
def inequalities(m):
    # Directions only choose useful valid inequalities. Their bounds are
    # recomputed in exact integer arithmetic from all compatible profiles.
    import json
    from pathlib import Path
    cfg=json.loads(Path(__file__).with_name('n360_rank_directions.json').read_text())
    out=[]
    for p,e in ((2,3),(3,2)):
        dirs=tuple(tuple(v) for v in cfg[f'{m}:{p}:{e}'])
        assert all(len(w)==2*(e-1) and any(w) and all(type(x)==int for x in w) for w in dirs)
        for w,low in directional_bounds(m,p,e,True,dirs):out.append((p,e,w,low))
    return tuple(out)

@lru_cache(None)
def conditioned_points(m,p,e,allowed):
    """Restrict A profiles by pure Fourier orders excluded from its zero mask."""
    pts=joint_points(m,p,e,True)
    def valid(q):
        counts=(comb(m,2),*q[:e-1])
        return all(p**r in allowed or p**r*(m+2*counts[r])>p**(r-1)*(m+2*counts[r-1]) for r in range(1,e))
    return tuple(q for q in pts if valid(q))

@lru_cache(None)
def conditioned_inequalities(m,allowed):
    import json
    from pathlib import Path
    cfg=json.loads(Path(__file__).with_name('n360_rank_directions.json').read_text())
    out=[]
    for p,e in ((2,3),(3,2)):
        pts=conditioned_points(m,p,e,allowed)
        if not pts:return ((p,e,(0,)*(2*(e-1)),1),)
        for w in cfg[f'{m}:{p}:{e}']:
            out.append((p,e,tuple(w),min(sum(v*x for v,x in zip(w,q)) for q in pts)))
    return tuple(out)
