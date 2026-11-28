"""Finite exact common-complement/quotient proof for N=h*p with p occurring once.

No layer-balance hypothesis is needed: an explicit complement avoiding all
within-layer differences has the correct cardinality, hence tiles directly.
"""
from __future__ import annotations
import argparse,itertools,json,math,gzip,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from verify_coupled_certificates import divs,primes,reachable,exponent,verify,read

def allowed(n,m,e):return reachable(e,m) and reachable(e,n-m)

def route(n,m,p):
    h=n//p
    if m in (1,n) or len(primes(n//m))==1:return None
    return ('direct_support',h,n//m) if m%p==0 else ('quotient_support',h,h//m)

def admissible(n,m,mode,h,z):
    if mode=='direct_support':
        return all(allowed(n,m,d) for d in z) and all(sum(primes(d)==(p,) for d in z)<=exponent(m,p) for p in primes(h))
    return all(any(allowed(n,m,e) for e in divs(n)[1:] if e//math.gcd(e,n//h)==d) for d in z)

def complement(h,z,target):
    # Try standard CRT digit complements first. This handles large cliques
    # without enumerating the exponentially many equivalent arrangements.
    choices=[]
    for p in primes(h):
        e=exponent(h,p);k=exponent(target,p)
        choices.append(list(itertools.combinations(range(1,e+1),k)))
    for config in itertools.product(*choices):
        w=[0]
        for p,levels in zip(primes(h),config):
            for j in levels:w=[(x+t*(h//p**j))%h for x in w for t in range(p)]
        if len(set(w))==target and all(h//math.gcd(h,a-b) not in z for a,b in itertools.combinations(w,2)):return sorted(w)
    # Greedy coloring is an exact upper bound on clique size. A node cap is
    # deliberately conservative: an unsuccessful search merely requests a
    # certificate, and cannot itself establish any mathematical exclusion.
    adj=[sum(1<<b for b in range(h) if b!=a and h//math.gcd(h,a-b) not in z) for a in range(h)]
    nodes=0
    def walk(c,k):
        nonlocal nodes
        if not k:return []
        if c.bit_count()<k:return None
        nodes+=1
        if nodes>50000:return None
        order=[];colors=[];remaining=c;col=0
        while remaining:
            col+=1;available=remaining
            while available:
                b=available&-available;j=b.bit_length()-1
                order.append(j);colors.append(col);remaining^=b;available^=b;available&=~adj[j]
        for j,col in reversed(list(zip(order,colors))):
            if col<k:return None
            b=1<<j
            w=walk(c&adj[j],k-1)
            if w is not None:return [j]+w
            c&=~b
            if nodes>50000:return None
        return None
    w=walk(adj[0],target-1)
    return None if w is None else [0]+w

def supports(n,m,mode,h):
    ds=divs(h)[1:]
    for k in range(len(ds)+1):
        for z in itertools.combinations(ds,k):
            if admissible(n,m,mode,h,z):yield z

def name(mode,h,z):return f'{mode}:{h}:'+','.join(map(str,z))

def plan(n,p):
    assert p in primes(n) and exponent(n,p)==1
    tasks=[];rows=[]
    for m in divs(n):
        r=route(n,m,p)
        if r is None:continue
        mode,h,target=r;bad=[]
        for z in supports(n,m,mode,h):
            obstruction=next((b for b in bad if set(b)<=set(z)),None)
            row={'m':m,'mode':mode,'h':h,'support':z,'target':target}
            if obstruction is not None:row['excluded_by']=name(mode,h,obstruction)
            else:
                w=complement(h,set(z),target)
                if w is None:
                    bad.append(z);case=name(mode,h,z);tasks.append((n,m,case));row['excluded_by']=case
                else:row['complement']=w
            rows.append(row)
        print('plan',n,m,mode,'bad',len(bad),flush=True)
    # For nondivisors, retain only the elementary prime power and injection bounds.
    for m in range(2,n):
        if n%m==0:continue
        if elementary(n,m):continue
        tasks.append((n,m,None))
    return tasks,rows

def elementary(n,m):
    return (any(m>n//p**max(0,exponent(n,p)-exponent(m,p)) for p in primes(n)) or
            any(not reachable(n//p**exponent(n,p),m) and m>p**exponent(n,p) for p in primes(n)) or
            not reachable(n,m))

def worker(t):
    from coupled_proof import prove
    n,m,case,seconds=t;r=prove(n,m,250000,seconds,case)
    if r['state']=='certified_infeasible':assert verify(r)
    return r

def check(n,p,rows,results):
    assert p in primes(n) and exponent(n,p)==1
    cert={(r['m'],r.get('case')) for r in results if r['n']==n and r['state']=='certified_infeasible' and verify(r)}
    expected={(m,*route(n,m,p)[:2],z) for m in divs(n) if route(n,m,p) for z in supports(n,m,*route(n,m,p)[:2])}
    seen=set();unknown=[];wit=0;excl=0
    for row in rows:
        m,mode,h,z=row['m'],row['mode'],row['h'],tuple(row['support']);k=(m,mode,h,z)
        assert k in expected and k not in seen;kroute=route(n,m,p);seen.add(k)
        if 'complement' in row:
            w=row['complement'];assert len(w)==len(set(w))==kroute[2] and all(type(x)==int and 0<=x<h for x in w)
            assert all(h//math.gcd(h,a-b) not in z for a,b in itertools.combinations(w,2));wit+=1
        else:
            case=row['excluded_by'];mode2,h2,bs=case.split(':');b=tuple(map(int,bs.split(',')))
            assert mode2==mode and int(h2)==h and set(b)<=set(z)
            if (m,case) in cert:excl+=1
            else:unknown.append((m,case))
    assert seen==expected
    missing_nondiv=[m for m in range(2,n) if n%m and not elementary(n,m) and (m,None) not in cert]
    return {'order':n,'prime':p,'configured_supports':len(rows),'explicit_complements':wit,'excluded_supports':excl,'unresolved_supports':len(unknown),'unresolved_cases':sorted(set(unknown)),'unresolved_nondivisors':missing_nondiv,'complete':not unknown and not missing_nondiv}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--n',type=int,default=252);p.add_argument('--prime',type=int,default=7);p.add_argument('--seconds',type=float,default=12);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,default=Path('general-support-results.jsonl'));p.add_argument('--manifest',type=Path,default=Path('general-support-manifest.json'));p.add_argument('--verify',action='store_true');p.add_argument('--retry',action='store_true');a=p.parse_args()
    if a.verify:print(json.dumps(check(a.n,a.prime,json.loads(a.manifest.read_text()),read(a.output)),indent=2));raise SystemExit
    tasks,rows=plan(a.n,a.prime);a.manifest.write_text(json.dumps(rows,separators=(',',':'))+'\n')
    if a.retry:
        old=read(a.output);done={(r['n'],r['m'],r.get('case')) for r in old if r['state']=='certified_infeasible'}
        tasks=[t for t in tasks if t not in done]
    print('Proof tasks',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('a' if a.retry else 'w') as f:
        for future in as_completed([pool.submit(worker,(*t,a.seconds)) for t in tasks]):
            r=future.result();print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True);f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
