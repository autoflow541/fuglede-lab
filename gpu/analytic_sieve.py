"""Exact necessary-condition sieve for spectral cardinalities in cyclic groups.

Uses prime-power projection bounds, Lam–Leung's weight theorem, and an
injective-coordinate prime descent obstruction. No sampling or GPU needed.
"""
from __future__ import annotations
import argparse,json,time
from functools import lru_cache
from pathlib import Path
from screen import factors
from nondivisor_search import bound,vp

@lru_cache(None)
def semigroup(ps,limit):
    reachable=[False]*(limit+1);reachable[0]=True
    for m in range(1,limit+1):reachable[m]=any(m>=p and reachable[m-p] for p in ps)
    return reachable


def basic_reasons(n,m,limit=None):
    if n<2 or not 1<=m<=n:raise ValueError('Invalid order or size')
    if m==1:return []
    lim=n if limit is None else limit
    ps=tuple(factors(n));result=[]
    b=bound(n,m)
    if m>b:result.append({'rule':'prime_power_projection','upper_bound':b})
    if not semigroup(ps,lim)[m]:result.append({'rule':'Lam_Leung_weight','primes':list(ps)})
    for p in ps:
        other=tuple(q for q in ps if q!=p)
        if semigroup(other,lim)[m]:continue
        pe=p**vp(n,p)
        if m>pe:result.append({'rule':'injective_primary_coordinate','prime':p,'upper_bound':pe})
        if m%p:result.append({'rule':'prime_descent','prime':p,'primary_order':pe,'complementary_primes':list(other)})
    return result


def reasons(n,m,limit=None):
    result=basic_reasons(n,m,limit)
    if result or m==1:return result
    # If p>m, no p-term coefficient group in a cyclotomic cancellation
    # can have all p positions occupied. Projection drops that prime while
    # preserving spectrality (see proof in research/ANALYTIC-SIEVE.md).
    reduced=n
    for p in factors(n):
        if p>m:reduced//=p**vp(n,p)
    if reduced!=n:
        if reduced<m:return [{'rule':'large_prime_projection','reduced_order':reduced,'reason':'too few residues'}]
        sub=basic_reasons(reduced,m,limit)
        if sub:return [{'rule':'large_prime_projection','reduced_order':reduced,'reduced_obstructions':sub}]
    return []


def run(max_n):
    start=time.perf_counter();data=[];counts={'orders':max_n-1,'nondivisor_pairs':0,'excluded_prime_power':0,'additional_excluded':0,'remaining':0};extra=[]
    for n in range(2,max_n+1):
        ps=tuple(factors(n));by={'n':n,'nondivisor_pairs':0,'excluded_prime_power':0,'additional_excluded':0,'remaining':0}
        for m in range(2,n):
            if n%m==0:continue
            by['nondivisor_pairs']+=1
            if m>bound(n,m):by['excluded_prime_power']+=1;continue
            r=reasons(n,m,max_n)
            if r:by['additional_excluded']+=1;extra.append({'n':n,'m':m,'reasons':r})
            else:by['remaining']+=1
        for k in by:
            if k!='n':counts[k]+=by[k]
        data.append(by)
    return {'max_order':max_n,'counts':counts,'by_order':data,'additional_exclusions':extra,'elapsed_seconds':round(time.perf_counter()-start,3),'note':'Necessary conditions only. Remaining pairs are not asserted to admit spectral sets, and exclusions may be known in existing literature.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--max-order',type=int,default=2520);p.add_argument('--output',type=Path,default=Path('analytic-sieve-results.json'));a=p.parse_args();assert 2<=a.max_order<=10000;r=run(a.max_order);a.output.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf-8');print(json.dumps(r['counts'],indent=2));print('seconds',r['elapsed_seconds'])
