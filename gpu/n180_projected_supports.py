"""Direct certificates for projected tiling without invoking Tan-Zhang."""
import argparse,itertools,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from n180_bad_supports import clique
from verify_coupled_certificates import divs,reachable,verify,read
SIZES=(2,3,4,6,9,12,18)

def minimal_bad(m):
    ds=[d for d in divs(36)[1:] if any(reachable(e,m) and reachable(e,180-m) for e in (d,5*d))]
    out=[]
    for k in range(len(ds)+1):
        for z in itertools.combinations(ds,k):
            if any(set(b)<=set(z) for b in out):continue
            if not clique(set(z),36//m):out.append(z)
    return out

def name(z):return 'projected_bad_support:'+','.join(map(str,z))

def worker(t):
    from coupled_proof import prove
    m,z,seconds=t
    r=prove(180,m,250000,seconds,name(z))
    if r['state']=='certified_infeasible':assert verify(r)
    return r

def coverage(results):
    valid={(r['m'],r['case']) for r in results if r['state']=='certified_infeasible' and verify(r)}
    return {m:{'minimal_bad':len(minimal_bad(m)),'certified':sum((m,name(z)) in valid for z in minimal_bad(m)),'all_covered':all((m,name(z)) in valid for z in minimal_bad(m))} for m in SIZES}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seconds',type=float,default=30);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,default=Path('n180-projected-supports.jsonl'));p.add_argument('--verify',type=Path);a=p.parse_args()
    if a.verify:print(json.dumps(coverage(read(a.verify)),indent=2));raise SystemExit
    tasks=[(m,z,a.seconds) for m in SIZES for z in minimal_bad(m)]
    print('Minimal projected bad supports:',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('w') as f:
        for j in as_completed([pool.submit(worker,t) for t in tasks]):
            r=j.result();print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True);f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
