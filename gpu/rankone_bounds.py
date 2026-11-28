"""Exact rank-one layer constraints at N360,m30.

For a parity layer A_i and a mod-four layer L_j of sizes a,b with ab=m,
the Galois block-rank lemma gives a rank-one submatrix. Vanishing minors
force N | g_A*g_L, where g_X=gcd(N, all differences in that layer).
This file derives necessary lower bounds on pairs congruent mod 6 or 10.
"""
import math,itertools,json
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
from rank_profiles import compositions
N=360;M=30;MODS=(6,10)

def min_pairs(a,k):
    q,r=divmod(a,k);return (k-r)*math.comb(q,2)+r*math.comb(q+1,2)

@lru_cache(None)
def profiles():
    groups=defaultdict(list)
    for a in compositions(M,4):
        pair=tuple(sorted((tuple(sorted((a[0],a[2]))),tuple(sorted((a[1],a[3]))))))
        if a!=(pair[0][0],pair[1][0],pair[0][1],pair[1][1]):continue
        par=tuple(sum(q) for q in pair)
        if min(par)==0:continue
        groups[math.gcd(*par),math.gcd(*a)].append((par,pair,a))
    out=[]
    for ga,A in groups.items():
        for gb,B in groups.items():
            if any(ga[r-1]*gb[t-1]%M for r,t in ((1,1),(1,2),(2,1))):continue
            out.extend((a,b) for a in A for b in B)
    return tuple(out)

@lru_cache(None)
def layer_bound(a,split,opposite,rankone=True):
    # Actual g is an even divisor of N and a points must fit in its coset.
    # Occupancy of both mod4 children means g is not divisible by four.
    required=[b for b in opposite if a*b==M] if rankone else []
    ds=[d for d in range(1,N+1) if N%d==0]
    hs=[g for g in ds if g%2==0 and (g%4!=0)==split and a<=N//g and
        all(any(k%4==0 and b<=N//k and g*k%N==0 for k in ds) for b in required)]
    # No allowable gcd would rule out this occupancy pattern altogether.
    if not hs:return None
    return min(sum(min_pairs(a,d//math.gcd(d,g)) for d in MODS) for g in hs)

@lru_cache(None)
def points(rankone=True):
    out=set()
    for A,L in profiles():
        ap,ac,af=A;lp,lc,lf=L
        bounds=[layer_bound(a,all(x>0 for x in child),lf,rankone) for a,child in zip(ap,ac)]
        dual=[layer_bound(a,all(x>0 for x in child),af,rankone) for a,child in zip(lp,lc)]
        if None in bounds or None in dual:continue
        counts=tuple(sum(math.comb(x,2) for x in q) for q in (ap,af,lp,lf))
        out.add(counts+(sum(bounds),))
    return tuple(sorted(out))

@lru_cache(None)
def inequalities():
    dirs=json.loads(Path(__file__).with_name('n360_rankone_directions.json').read_text())
    pts=points(True);out=[]
    for w in dirs:
        assert len(w)==5 and all(type(v)==int for v in w) and w[4]>0
        v=min(sum(x*y for x,y in zip(w,q)) for q in pts)
        # Pair counts t2(A),t4(A),t2(L),t4(L),t6(A)+t10(A).
        out.append((0,tuple(w),v));out.append((1,tuple(w[2:4]+w[:2]+w[4:]),v))
    return tuple(out)
