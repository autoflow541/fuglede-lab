"""Adaptive subgroup/quotient exact certificate proof for cyclic groups.

Quotient injection follows from Lam-Leung whenever the cardinality is not
a nonnegative combination of primes of the quotient kernel. Direct subgroup
complements need only have the correct size. No prime-coordinate theorem.
"""
import argparse,itertools,math,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from verify_coupled_certificates import divs,primes,reachable,exponent,verify,read
from general_support_proof import supports,complement,name,elementary,worker

def route(n,m):
    if m in (1,n) or len(primes(n//m))==1:return None
    # Retain full primary factors needed by the tiling index.
    h=math.prod(p**exponent(n,p) for p in primes(n//m))
    candidates=[('direct_support',h,n//m)]
    # Every pair difference in the kernel would require a vanishing sum.
    for h in divs(n):
        if h<2 or h==n or h%m or reachable(n//h,m):continue
        candidates.append(('quotient_support',h,h//m))
    return min(candidates,key=lambda r:(len(divs(r[1])),r[1],r[0]))

def plan(n):
    tasks=[];rows=[]
    for m in divs(n):
        r=route(n,m)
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
        print('plan',n,m,mode,h,'bad',len(bad),flush=True)
    for m in range(2,n):
        if n%m and not elementary(n,m):tasks.append((n,m,None))
    return tasks,rows

def check(n,rows,results):
    cert={(r['m'],r.get('case')) for r in results if r['n']==n and r['state']=='certified_infeasible' and verify(r)}
    expected={(m,*route(n,m)[:2],z) for m in divs(n) if route(n,m) for z in supports(n,m,*route(n,m)[:2])}
    seen=set();unknown=[];wit=0;excl=0
    for row in rows:
        m,mode,h,z=row['m'],row['mode'],row['h'],tuple(row['support']);key=(m,mode,h,z)
        assert key in expected and key not in seen;seen.add(key);r=route(n,m)
        if mode=='direct_support':assert h%(n//m)==0 and n%h==0
        else:assert h%m==0 and n%h==0 and not reachable(n//h,m)
        if 'complement' in row:
            w=row['complement'];assert len(w)==len(set(w))==r[2] and all(type(x)==int and 0<=x<h for x in w)
            assert all(h//math.gcd(h,a-b) not in z for a,b in itertools.combinations(w,2));wit+=1
        else:
            case=row['excluded_by'];mode2,h2,bs=case.split(':');b=tuple(map(int,bs.split(',')))
            assert mode2==mode and int(h2)==h and set(b)<=set(z)
            if (m,case) in cert:excl+=1
            else:unknown.append((m,case))
    assert seen==expected
    missing=[m for m in range(2,n) if n%m and not elementary(n,m) and (m,None) not in cert]
    return {'order':n,'configured_supports':len(rows),'explicit_complements':wit,'excluded_supports':excl,'unresolved_supports':len(unknown),'unresolved_cases':sorted(set(unknown)),'unresolved_nondivisors':missing,'complete':not unknown and not missing}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--n',type=int,default=420);p.add_argument('--seconds',type=float,default=20);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,default=Path('adaptive-results.jsonl'));p.add_argument('--manifest',type=Path,default=Path('adaptive-manifest.json'));p.add_argument('--verify',action='store_true');p.add_argument('--retry',action='store_true');a=p.parse_args()
    if a.verify:print(json.dumps(check(a.n,json.loads(a.manifest.read_text()),read(a.output)),indent=2));raise SystemExit
    tasks,rows=plan(a.n);a.manifest.write_text(json.dumps(rows,separators=(',',':'))+'\n')
    if a.retry:
        old=read(a.output);done={(r['n'],r['m'],r.get('case')) for r in old if r['state']=='certified_infeasible'}
        tasks=[t for t in tasks if t not in done]
    print('Proof tasks',len(tasks),flush=True)
    # Prefer quick nondivisor cases so partial results still give useful bounds.
    tasks.sort(key=lambda t:(t[2] is not None,t[1]))
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('a' if a.retry else 'w') as f:
        for future in as_completed([pool.submit(worker,(*t,a.seconds)) for t in tasks]):
            r=future.result();print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True);f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
