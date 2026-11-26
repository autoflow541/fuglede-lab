"""Nondivisor-cardinality Fuglede search: a rigorous size sieve plus GPU signatures.

If spectral |A| does not divide N, no translational tiling is possible.
For each prime p|N, the number of prime-power Fourier zero orders of A is at
most v_p(|A|), from cyclotomic divisibility evaluated at 1. Across each coset
of the p-primary subgroup, orthogonal-spectrum points branch only at allowed
p-adic levels. Thus |A| <= (N/p^e)*p^min(e,v_p(|A|)).
Candidates violating this bound can be excluded without sampling.
"""
from __future__ import annotations
import argparse,json,random,subprocess,sys,time
from pathlib import Path
from functools import lru_cache
root=Path.cwd()
if (root/'gpu'/'screen.py').exists():sys.path.insert(0,str(root/'gpu'))
try:from cover_search import Signatures,N
except ImportError:from Fuglede_Covers import Signatures,N
try:from targeted import VERIFIER,t2_missing
except ImportError:from Fuglede_Targeted import VERIFIER,t2_missing
from screen import ROOT,verify,factors


def vp(m,p):
    k=0
    while m%p==0:m//=p;k+=1
    return k

def bound(n,m):return min(n//p**max(0,vp(n,p)-vp(m,p)) for p in factors(n)) if n>1 else 1

def sieve(n):
    candidates=[];excluded=[]
    for m in range(1,n+1):
        if n%m==0:continue
        if m>bound(n,m):excluded.append(m)
        else:candidates.append(m)
    return candidates,excluded

def normalized(A):
    o=min(A);return sorted((x-o)%N for x in A)

@lru_cache(None)
def partitions(m):
    # Every size >=2 is representable as a sum of 2s and 3s; include larger divisors.
    return tuple(d for d in range(2,m+1) if N%d==0 and (m-d==0 or m-d>=2))

def coset_union(rng,m):
    while True:
        parts=[];left=m
        while left:
            choices=partitions(left);d=rng.choice(choices);parts.append(d);left-=d
        used=set()
        for d in sorted(parts,reverse=True):
            step=N//d
            for _ in range(100):
                base=rng.randrange(step);c={base+step*k for k in range(d)}
                if not c&used:used.update(c);break
            else:break
        else:return normalized(used)


def sum_product(rng,m):
    divisors=[d for d in range(2,m) if m%d==0]
    if not divisors:return coset_union(rng,m)
    a=rng.choice(divisors);b=m//a
    for _ in range(30):
        u=rng.randrange(1,N);v=rng.randrange(1,N);A={(u*i+v*j)%N for i in range(a) for j in range(b)}
        if len(A)==m:return normalized(A)
    return coset_union(rng,m)


def seed_edit(rng,m,seeds):
    # Keep a structured seed and add or remove complete prime cycles when possible.
    A=set(rng.choice(seeds));delta=m-len(A)
    if delta==0:return normalized(A)
    if delta<0:
        remove=-delta
        if remove>=len(A):return coset_union(rng,m)
        # Prefer deleting complete small cosets to preserve existing cancellation.
        while remove>=2:
            options=[]
            for d in (2,3,5):
                if d>remove:continue
                step=N//d
                for x in A:
                    c={(x%step)+k*step for k in range(d)}
                    if c<=A:options.append((d,c))
            if not options:break
            d,c=rng.choice(options);A-=c;remove-=d
        if remove:A-=set(rng.sample(sorted(A),remove))
    else:
        while delta>=2:
            d=rng.choice([p for p in (2,3,5) if p<=delta]);step=N//d
            for _ in range(50):
                c={rng.randrange(step)};base=next(iter(c));c={base+j*step for j in range(d)}
                if not c&A:A|=c;delta-=d;break
            else:break
        if delta:A|=set(rng.sample([x for x in range(N) if x not in A],delta))
    assert len(A)==m
    return normalized(A)


def run(args):
    sig=Signatures(args.backend);eligible,excluded=sieve(N);sizes=eligible if not args.size else [args.size]
    if any(m not in eligible for m in sizes):raise ValueError('Requested size is not an eligible nondivisor')
    known=json.loads(args.seeds.read_text(encoding='utf-8'));seeds=[r['example'] for r in known['signature_records'].values()]
    rnd=random.Random(args.seed);cache={};start=time.perf_counter();report=dict(n=N,requested=args.count,backend=args.backend,device=sig.device,seed=args.seed,nondivisor_sizes_excluded=excluded,remaining_sizes=eligible,generated=0,proven_not_spectral=0,inconclusive=0,spectral_counterexamples=[],distinct_size_signature_pairs=0,reference_audits=0,by_size={},by_family={},signature_records={},unresolved_examples=[],note='Rigorous prime-power size bound; remaining candidate generation is heuristic and sampled sets can repeat. Each exact signature is independently checked and a clique decision applies to all sets of the same size and signature. A spectral witness at a nondivisor size would give a counterexample; no tiling is possible by cardinality.')
    proc=subprocess.Popen(['node','-e',VERIFIER,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    lastprint=0
    try:
        for i,m in enumerate(sizes):
            quota=(args.count-report['generated']+len(sizes)-i-1)//(len(sizes)-i);info=dict(tested=0,proven_not_spectral=0,inconclusive=0,spectral=0,signatures=0);report['by_size'][str(m)]=info
            while info['tested']<quota:
                group=[];families=[]
                for j in range(min(args.batch_size,quota-info['tested'])):
                    family=(info['tested']+j)%3;families.append(('coset-union','sum-product','seed-edit')[family]);group.append((coset_union(rnd,m) if family==0 else sum_product(rnd,m) if family==1 else seed_edit(rnd,m,seeds)))
                keys=sig.run(group)
                if keys[:16]!=sig.cpu(group[:16]):raise RuntimeError('Integer signature audit failed')
                new={}
                for j,k in enumerate(keys):
                    if (m,k) not in cache and k not in new:new[k]=j
                ix=list(dict.fromkeys(list(new.values())+list(range(min(4,len(group))))));checks=verify(proc,N,[group[j] for j in ix],args.budget)
                for j,r in zip(ix,checks):
                    k=keys[j];report['reference_audits']+=1
                    if r['zeroOrders']!=sig.orders(k) or r['tiling']['state']!='no':raise RuntimeError('Exact reference mismatch')
                    if (m,k) not in cache:
                        state=r['spectral']['state'];cache[m,k]=state;name=f"{m}:"+','.join(map(str,r['zeroOrders']));report['signature_records'][name]={'count':0,'spectral':state,'example':r['a'],'nodes':r['spectral']['nodes'],'reason':r['spectral'].get('reason'),'witness':r['spectral'].get('witness')};info['signatures']+=1
                        if state=='yes':report['spectral_counterexamples'].append(r)
                        elif state=='unknown' and len(report['unresolved_examples'])<50:report['unresolved_examples'].append(r)
                for a,k,fam in zip(group,keys,families):
                    state=cache[m,k];name=f"{m}:"+','.join(map(str,sig.orders(k)));report['signature_records'][name]['count']+=1;info['tested']+=1;report['generated']+=1
                    f=report['by_family'].setdefault(fam,dict(tested=0,proven_not_spectral=0,inconclusive=0,spectral=0));f['tested']+=1
                    if state=='no':report['proven_not_spectral']+=1;info['proven_not_spectral']+=1;f['proven_not_spectral']+=1
                    elif state=='unknown':report['inconclusive']+=1;info['inconclusive']+=1;f['inconclusive']+=1
                    else:info['spectral']+=1;f['spectral']+=1
                report['distinct_size_signature_pairs']=len(cache);report['elapsed_seconds']=round(time.perf_counter()-start,3)
                if report['generated']-lastprint>=10000 or info['tested']>=quota or report['spectral_counterexamples']:
                    tmp=args.output.with_suffix(args.output.suffix+'.tmp');tmp.write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8');tmp.replace(args.output)
                    print(f"{report['generated']:,}/{args.count:,} nondivisor trials; size {m}; {len(cache):,} signatures; {report['inconclusive']} unresolved; {len(report['spectral_counterexamples'])} candidates",flush=True);lastprint=report['generated']
                if report['spectral_counterexamples']:break
            if report['spectral_counterexamples']:break
    finally:proc.stdin.close();proc.wait(timeout=15)
    report['elapsed_seconds']=round(time.perf_counter()-start,3);report['completed_requested']=report['generated']==args.count;args.output.write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8');return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--backend',choices=['cuda','cpu'],default='cuda');p.add_argument('--count',type=int,default=1000000);p.add_argument('--seed',type=int,default=20261204);p.add_argument('--size',type=int);p.add_argument('--batch-size',type=int,default=1000);p.add_argument('--budget',type=int,default=100000);p.add_argument('--seeds',type=Path,required=True);p.add_argument('--output',type=Path,default=Path('gpu-nondivisor-results.json'));args=p.parse_args()
    if args.count<1 or not 1<=args.batch_size<=8192 or args.budget<1:p.error('Invalid parameters')
    r=run(args);print(f"Finished {r['generated']:,} trials. Report: {args.output.resolve()}")
if __name__=='__main__':main()
