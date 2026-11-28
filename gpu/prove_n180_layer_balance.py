"""Generate exact certificates for unequal five-layer cardinalities at N=180."""
import json,gzip,argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from coupled_proof import prove
from verify_coupled_certificates import verify

def worker(m):
    return prove(180,m,100000,120,'unbalanced_5')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=Path('n180-layer-balance-certificates.json.gz'));a=p.parse_args()
    with ProcessPoolExecutor(max_workers=3) as pool:results=list(pool.map(worker,(10,15,30)))
    for r in results:
        if r['state']=='certified_infeasible':assert verify(r)
        print(r['m'],r['state'],r['nodes'],r['leaves'],flush=True)
    a.output.write_bytes(gzip.compress((json.dumps(results,separators=(',',':'))+'\n').encode(),mtime=0))
