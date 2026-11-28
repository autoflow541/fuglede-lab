"""Exact minimal direct subgroup-support obstructions at N=360, h=72."""
import argparse,itertools,math,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from verify_coupled_certificates import divs,primes,reachable,exponent,verify,read
N=360;H=72;SIZES=(10,15,20,30,60)

def permitted(m,z):
    return all(reachable(d,m) and reachable(d,N-m) for d in z) and all(sum(primes(d)==(p,) for d in z)<=exponent(m,p) for p in primes(H))

def clique(z,target):
    # Translate one clique vertex to zero. Greedy independent-set coloring
    # gives an exact upper bound on any remaining clique.
    adj=[sum(1<<y for y in range(H) if x!=y and H//math.gcd(H,x-y) not in z) for x in range(H)]
    def visit(c,k):
        if not k:return True
        if c.bit_count()<k:return False
        order=[];colors=[];remaining=c;color=0
        while remaining:
            color+=1;free=remaining
            while free:
                b=free&-free;j=b.bit_length()-1;order.append(j);colors.append(color);remaining^=b;free&=~(b|adj[j])
        for j,col in reversed(list(zip(order,colors))):
            if col<k:return False
            if visit(c&adj[j],k-1):return True
            c&=~(1<<j)
        return False
    return visit(adj[0],target-1)

def minimal_bad(m):
    bad=[];ds=divs(H)[1:]
    for k in range(len(ds)+1):
        for z in itertools.combinations(ds,k):
            zs=set(z)
            if permitted(m,z) and not any(set(b)<=zs for b in bad) and not clique(zs,N//m):bad.append(z)
    return bad

def name(z,balanced=False):return ('ranked_balanced_support' if balanced else 'ranked_direct_support')+':72:'+','.join(map(str,z))
def balance():return 'ranked_unbalanced_5:360:5'
def worker(task):
    m,case,seconds=task
    from coupled_proof import prove
    r=prove(N,m,150000,seconds,case)
    if r['state']=='certified_infeasible':assert verify(r)
    return r

def summary(results):
    checked={(r['m'],r['case']) for r in results if r['n']==N and r['state']=='certified_infeasible' and verify(r)}
    out={}
    for m in SIZES:
        masks=minimal_bad(m);b=(m,balance()) in checked;direct=[z for z in masks if (m,name(z)) in checked];conditional=[z for z in masks if (m,name(z,True)) in checked]
        out[str(m)]={'minimal_bad_supports':len(masks),'balance_certified_for_primitive_pair':b,'direct_certified':len(direct),'balanced_certified':len(conditional),'primitive_residual':[z for z in masks if z not in direct and not (b and z in conditional)]}
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sizes',nargs='+',type=int,default=[60,20,30]);p.add_argument('--seconds',type=float,default=60);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,required=True);p.add_argument('--mode',choices=['balance','direct','balanced','list','verify'],default='direct');a=p.parse_args()
    old=read(a.output) if a.output.exists() else []
    if a.mode=='list':print(json.dumps({m:minimal_bad(m) for m in SIZES},indent=2));raise SystemExit
    if a.mode=='verify':print(json.dumps(summary(old),indent=2));raise SystemExit
    done={(r['m'],r['case']) for r in old if r['state']=='certified_infeasible' and verify(r)}
    tasks=[(m,c,a.seconds) for m in a.sizes for c in ([balance()] if a.mode=='balance' else [name(z,a.mode=='balanced') for z in minimal_bad(m)]) if (m,c) not in done]
    print('Tasks:',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('a',encoding='utf8') as f:
        for j in as_completed([pool.submit(worker,t) for t in tasks]):
            r=j.result();print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True);f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();old.append(r)
    print(json.dumps(summary(old),indent=2),flush=True)
