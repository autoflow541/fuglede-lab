r"""Targeted Fuglede research: Fourier-rich mixed prime cycles and switched grids.

Run from the Fuglede Lab folder with the existing CUDA environment:
  .venv-gpu\Scripts\python.exe gpu\targeted.py --count 10000
All surviving candidates receive exact CPU checks. Reports preserve anomalies.
"""
from __future__ import annotations
import argparse
import json
import random
import subprocess
import sys
import time
from itertools import product
from pathlib import Path

# Supports running this file from Downloads while the working directory is the lab.
root = Path.cwd()
if (root / 'gpu' / 'screen.py').exists():
    sys.path.insert(0, str(root / 'gpu'))
from screen import CudaScreen, ROOT, cpu_bounds, plan, verify

N = 720

# Specialized exact verifier. A greedy coloring of the candidate graph is an
# upper bound on clique size; it prunes impossible spectral branches without
# losing any possibilities. All witnesses are independently checked.
VERIFIER = r"""
const readline=require('node:readline');
const {exactZeros, exactCover, periods}=require(process.argv[1]);
function cliqueFast(n,zeros,target,budget){
  const full=(1n<<BigInt(n))-1n,bits=Array.from({length:n},(_,i)=>1n<<BigInt(i)),index=new Map(bits.map((b,i)=>[b,i]));
  const base=zeros.reduce((m,k)=>m|bits[k],0n),adj=bits.map((b,i)=>((base<<BigInt(i))|(base>>BigInt(n-i)))&full);
  let nodes=0,limited=false;
  function search(path,remaining){
    if(path.length===target)return path;
    if(++nodes>budget){limited=true;return null}
    let order=[],bound=[],uncolored=remaining,color=0;
    while(uncolored){
      color++;let independent=uncolored;
      while(independent){
        const bit=independent&-independent,v=index.get(bit);
        order.push(v);bound.push(color);uncolored&=~bit;independent&=~(bit|adj[v]);
      }
    }
    for(let i=order.length-1;i>=0;i--){
      if(path.length+bound[i]<target)return null;
      const v=order[i],bit=bits[v];
      const hit=search([...path,v],remaining & adj[v]);
      if(hit||limited)return hit;
      remaining&=~bit;
    }
    return null;
  }
  const w=search([0],base);
  return w?{state:'yes',witness:w.sort((a,b)=>a-b),nodes}:limited?{state:'unknown',reason:'Node limit reached',nodes}:{state:'no',reason:'Exact clique search with coloring bound exhausted',nodes};
}
function analyze(n,a,budget){
  if(!Number.isInteger(n)||n<1||n>720||!a.length||new Set(a).size!==a.length||a.some(x=>!Number.isInteger(x)||x<0||x>=n))throw Error('Invalid pattern');
  const z=exactZeros(n,a),m=a.length;
  const t=n%m?{state:'no',reason:'Cardinality does not divide order',nodes:0}:z.zeros.length<m-1?{state:'no',reason:'Fourier bound',nodes:0}:exactCover(n,a,budget);
  const s=cliqueFast(n,z.zeros,m,budget);
  if(t.state==='yes'){const counts=Array(n).fill(0);for(const x of a)for(const b of t.witness)counts[(x+b)%n]++;if(counts.some(c=>c!==1))throw Error('Bad tile witness');t.periods=periods(n,t.witness)}
  if(s.state==='yes'){const zz=new Set(z.zeros);if(s.witness.length!==m||new Set(s.witness).size!==m||s.witness.some(x=>s.witness.some(y=>x!==y&&!zz.has((x-y+n)%n))))throw Error('Bad spectrum witness')}
  return {n,a,tiling:t,spectral:s,zeroOrders:z.orders,zeros:z.zeros,periods:periods(n,a),counterexample:t.state!=='unknown'&&s.state!=='unknown'&&t.state!==s.state};
}
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
rl.on('line',line=>{try{const {n,patterns,budget}=JSON.parse(line);console.log(JSON.stringify({results:patterns.map(a=>analyze(n,a,budget))}))}catch(e){console.log(JSON.stringify({error:String(e)}))}});
"""


def normalized(points):
    shift = min(points)
    return sorted((x-shift) % N for x in points)


def mixed_cycles(rng, size):
    """Disjoint unions of prime-order cosets; at least two prime types."""
    parts = {30: [2]*6+[3]+[5]*3, 31: [2]*4+[3]+[5]*4}[size]
    while True:
        used = set()
        rng.shuffle(parts)
        for p in parts:
            available = [a for a in range(N//p) if not any(a+j*(N//p) in used for j in range(p))]
            if not available:
                break
            a = rng.choice(available)
            used.update(a+j*(N//p) for j in range(p))
        else:
            return normalized(used)


def switched_grid(rng, high, control=False):
    """Preserve all pairwise marginals while breaking the triple marginal."""
    cells = list(product(range(2),range(3),range(5)))
    counts = dict.fromkeys(cells,1)
    # One checkerboard +- move on a 2x2x2 subcube preserves pairwise marginals.
    # Additional moves are accepted only if multiplicities remain nonnegative.
    for _ in range(0 if control else rng.randint(1,5)):
        for _ in range(40):
            ys = rng.sample(range(3),2); zs = rng.sample(range(5),2)
            sign = rng.choice([-1,1])
            move = {(i,y,z):sign*((-1)**(i+j+k)) for i in range(2) for j,y in enumerate(ys) for k,z in enumerate(zs)}
            if all(0<=counts[c]+d<=4 for c,d in move.items()):
                for c,d in move.items(): counts[c]+=d
                break
    # CRT: either mod 2,3,5 (ordinary) or 4,9,5 (prime-power levels).
    mods = (4,9,5) if high else (2,3,5)
    modulus = mods[0]*mods[1]*mods[2]
    levels = ([0,2],[0,3,6],list(range(5))) if high else (list(range(2)),list(range(3)),list(range(5)))
    crt = [(modulus//m)*pow(modulus//m,-1,m) for m in mods]
    points = []
    for c,count in counts.items():
        residue = sum(crt[i]*levels[i][c[i]] for i in range(3))%modulus
        points.extend(residue+modulus*k for k in rng.sample(range(N//modulus),count))
    assert len(points)==len(set(points))==30
    # Random automorphism preserves all tiling/spectral properties.
    unit = rng.choice([u for u in range(1,N) if u%2 and u%3 and u%5])
    return normalized([(unit*x)%N for x in points])


def patterns(seed, count):
    rng=random.Random(seed)
    modes=('mixed30','mixed31','switched-low','switched-high','control')
    for i in range(count):
        mode=modes[i%len(modes)]
        if mode.startswith('mixed'):
            A=mixed_cycles(rng,int(mode[-2:]))
        else:
            A=switched_grid(rng,mode=='switched-high',mode=='control')
        yield mode,A


def t2_missing(result):
    """Report missing mixed cyclotomic orders from distinct prime powers."""
    orders=set(result.get('zeroOrders',[]))
    powers=[]
    for p in (2,3,5):
        vals=[]; d=p
        while N%d==0:
            if d in orders: vals.append(d)
            d*=p
        powers.append([1]+vals)
    return sorted({a*b*c for a,b,c in product(*powers) if sum(x>1 for x in (a,b,c))>=2 and a*b*c not in orders})


def run(args):
    p,ds,phi,w=plan(N)
    gpu=CudaScreen(N,p,phi,w) if args.backend=='cuda' else None
    bounds=gpu.bounds if gpu else lambda A:cpu_bounds(A,p,phi,w)
    stats={'n':N,'seed':args.seed,'requested':args.count,'backend':args.backend,'device':gpu.device if gpu else 'CPU reference','verifier':'exact clique with greedy coloring','budget':args.budget,'batch_size':args.batch_size,'generated':0,'by_family':{},'counterexamples':[],'t2_tile_candidates':[],'inconclusive_examples':[]}
    start=time.perf_counter()
    proc=subprocess.Popen(['node','-e',VERIFIER,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    stream=iter(patterns(args.seed,args.count))
    try:
        while stats['generated']<args.count:
            group=[next(stream) for _ in range(min(args.batch_size,args.count-stats['generated']))]
            A=[a for _,a in group]; upper=bounds(A)
            if len(upper)!=len(A) or upper[:32]!=cpu_bounds(A[:32],p,phi,w): raise RuntimeError('Modular arithmetic mismatch')
            # All patterns, even modular rejects, are independently verified in this targeted experiment.
            results=verify(proc,N,A,args.budget)
            for (mode,a),u,r in zip(group,upper,results):
                f=stats['by_family'].setdefault(mode,dict(tested=0,screened_both_no=0,exact_both_yes=0,exact_both_no=0,inconclusive=0,counterexamples=0,missing_t2=0,tiling_t2_candidate=0,aperiodic_tiles_with_aperiodic_witness=0))
                f['tested']+=1; stats['generated']+=1
                if u<len(r['zeros']):raise RuntimeError('Modular bound below exact Fourier-zero count')
                if u<len(a)-1:
                    f['screened_both_no']+=1
                    if (r['tiling']['state'],r['spectral']['state'])!=('no','no'): raise RuntimeError('Incorrect modular rejection')
                if r['counterexample']:
                    f['counterexamples']+=1;stats['counterexamples'].append({'family':mode,**r})
                elif 'unknown' in (r['tiling']['state'],r['spectral']['state']):
                    f['inconclusive']+=1
                    if len(stats['inconclusive_examples'])<50:stats['inconclusive_examples'].append({'family':mode,**r})
                elif r['tiling']['state']=='yes':f['exact_both_yes']+=1
                else:f['exact_both_no']+=1
                if mode=='control' and r['tiling']['state']!='yes':raise RuntimeError('Known transversal control did not tile')
                missing=t2_missing(r)
                if missing:f['missing_t2']+=1
                if missing and r['tiling']['state']=='yes':
                    f['tiling_t2_candidate']+=1;stats['t2_tile_candidates'].append({'family':mode,'missing_orders':missing,**r})
                if r['tiling']['state']=='yes' and not r['periods'] and not r['tiling'].get('periods',[]):f['aperiodic_tiles_with_aperiodic_witness']+=1
            stats['elapsed_seconds']=round(time.perf_counter()-start,3)
            checkpoint=args.output.with_suffix(args.output.suffix+'.tmp')
            checkpoint.write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
            checkpoint.replace(args.output)
            print(f"{stats['generated']:,}/{args.count:,} exact checks; {len(stats['counterexamples'])} Fuglede discrepancies; {len(stats['t2_tile_candidates'])} T2 candidates",flush=True)
            if stats['counterexamples'] or stats['t2_tile_candidates']:break
    finally:
        proc.stdin.close();proc.wait(timeout=15)
    return stats


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--backend',choices=['cuda','cpu'],default='cuda')
    parser.add_argument('--count',type=int,default=10000)
    parser.add_argument('--seed',type=int,default=20261127)
    parser.add_argument('--budget',type=int,default=100000)
    parser.add_argument('--batch-size',type=int,default=100)
    parser.add_argument('--output',type=Path,default=Path('gpu-targeted-results.json'))
    args=parser.parse_args()
    if args.count<1 or args.budget<1 or not 1<=args.batch_size<=4096:parser.error('Invalid count, budget or batch size')
    run(args)
    print(f'Report: {args.output.resolve()}')


if __name__=='__main__':main()
