"""Parallel CPU proof sweep; every certificate independently checked."""
import argparse,json,time
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from coupled_proof import prove,verify
from analytic_sieve import reasons

def worker(t):
    n,m,seconds,nodes=t
    return prove(n,m,nodes,seconds)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--orders',nargs='+',type=int,default=[720,1260,1680,2520]);p.add_argument('--seconds',type=float,default=2);p.add_argument('--nodes',type=int,default=10000);p.add_argument('--workers',type=int,default=4);p.add_argument('--output',type=Path,default=Path('coupled-batch.jsonl'));p.add_argument('--max-size',type=int,default=10000);a=p.parse_args()
    tasks=[(n,m,a.seconds,a.nodes) for n in a.orders for m in range(2,min(n,a.max_size+1)) if n%m and not reasons(n,m)]
    start=time.monotonic();counts=Counter()
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('w',encoding='utf-8') as f:
        for i,r in enumerate(pool.map(worker,tasks,chunksize=1),1):
            if r['state']=='certified_infeasible':assert verify(r)
            counts[r['state']]+=1
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
            if i%10==0 or i==len(tasks):print(i,'/',len(tasks),dict(counts),'seconds',round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':main()
