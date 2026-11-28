"""Exhaustive common-complement obstruction tests for N=180."""
import argparse,itertools,math,json,gzip
from pathlib import Path
from verify_coupled_certificates import divs,primes,reachable,exponent,verify,read
from concurrent.futures import ProcessPoolExecutor,as_completed

def permitted(m,z):
    return all(reachable(d,m) and reachable(d,180-m) for d in z) and all(sum(primes(d)==(p,) for d in z)<=exponent(m,p) for p in (2,3))

def clique(z,target):
    """Exact search, translating one point to zero in the Cayley graph."""
    adj=[sum(1<<y for y in range(36) if x!=y and 36//math.gcd(36,x-y) not in z) for x in range(36)]
    def rec(candidates,remaining):
        if remaining==0:return True
        while candidates.bit_count()>=remaining:
            b=candidates&-candidates;candidates-=b
            if rec(candidates&adj[b.bit_length()-1],remaining-1):return True
        return False
    return rec(adj[0],target-1)

def minimal_bad(m):
    ds=divs(36)[1:];bad=[]
    for k in range(len(ds)+1):
        for t in itertools.combinations(ds,k):
            z=set(t)
            if any(set(b)<=z for b in bad) or not permitted(m,z):continue
            if not clique(z,180//m):bad.append(t)
    return bad

def name(z):return 'bad_layer_support:'+','.join(map(str,z))

def worker(t):
    from coupled_proof import prove
    m,z,seconds=t
    result=prove(180,m,250000,seconds,name(z))
    if result['state']=='certified_infeasible':assert verify(result)
    return result

def coverage(results):
    verified={(r['m'],r['case']) for r in results if r['state']=='certified_infeasible' and verify(r)}
    out={}
    for m in (10,15,30):
        bad=minimal_bad(m)
        out[m]={'minimal_bad':[list(z) for z in bad],'certified':[list(z) for z in bad if (m,name(z)) in verified],'all_covered':all((m,name(z)) in verified for z in bad)}
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sizes',nargs='+',type=int,default=[10,15,30]);p.add_argument('--seconds',type=float,default=45);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,default=Path('n180-bad-support-certs.jsonl'));p.add_argument('--verify',type=Path);a=p.parse_args()
    if a.verify:print(json.dumps(coverage(read(a.verify)),indent=2));raise SystemExit
    tasks=[(m,z,a.seconds) for m in a.sizes for z in minimal_bad(m)]
    print('Minimal bad support count:',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('w') as f:
        for j in as_completed([pool.submit(worker,t) for t in tasks]):
            r=j.result();print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True);f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
