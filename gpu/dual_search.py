"""Spectral-to-tile search in Z_720 from known spectra, with exact witnesses."""
from __future__ import annotations
import argparse,json,random,sys,subprocess,time
from pathlib import Path
from itertools import islice
root=Path.cwd()
if (root/'gpu'/'screen.py').exists():sys.path.insert(0,str(root/'gpu'))
try:from cover_search import Signatures,N
except ImportError:from Fuglede_Covers import Signatures,N
try:from targeted import VERIFIER,t2_missing
except ImportError:from Fuglede_Targeted import VERIFIER,t2_missing
from screen import ROOT,verify,factors

FULL=(1<<N)-1

def rotate(mask,k,n=N):
    k%=n;return ((mask<<k)|(mask>>(n-k)))&((1<<n)-1)

def difference(a,n=N):
    mask=sum(1<<x for x in a);d=0
    for x in a:d|=rotate(mask,-x,n)
    return d

def zero_mask(orders,n=N):
    import math
    orders=set(orders);return sum(1<<k for k in range(1,n) if n//math.gcd(n,k) in orders)

def indices(mask):
    while mask:
        b=mask&-mask;yield b.bit_length()-1;mask^=b

class CliqueSearch:
    def __init__(self,allowed,target,seed,budget,n=N):
        self.n=n;self.target=target;self.nodes=0;self.budget=budget;self.limited=False;self.exhausted=False
        self.adj=[rotate(allowed,i,n) for i in range(n)];self.allowed=allowed
        offset=random.Random(seed).randrange(n);self.highmask=((1<<n)-1)^((1<<offset)-1)
    def walk(self,c,path):
        need=self.target-len(path)
        if need==0:yield sorted(path);return
        if c.bit_count()<need:return
        if self.nodes>=self.budget:self.limited=True;return
        self.nodes+=1
        # Greedy coloring gives an upper bound for every prefix of the order.
        uncolored=c;order=[];bounds=[];color=0
        while uncolored:
            color+=1;ind=uncolored
            while ind:
                candidate=ind&self.highmask or ind;bit=candidate&-candidate;v=bit.bit_length()-1;order.append(v);bounds.append(color)
                uncolored^=bit;ind&=~(bit|self.adj[v])
        for j in range(len(order)-1,-1,-1):
            if bounds[j]<need:return
            v=order[j];bit=1<<v
            yield from self.walk(c&self.adj[v],path+[v])
            if self.limited:return
            c&=~bit
    def stream(self):
        yield from self.walk(self.allowed,[0]);self.exhausted=not self.limited

# Exact clique decision with greedy coloring for the *tiling* graph.
# If |A| divides N, B exists exactly when this graph has an N/|A| clique.
def tile_clique(diff,m,budget,n=N):
    if n%m:return 'no',None,0
    q=n//m;allowed=((1<<n)-1)^diff;adj=[rotate(allowed,i,n) for i in range(n)];nodes=0;limited=False
    def search(path,c):
        nonlocal nodes,limited
        if len(path)==q:return path
        if c.bit_count()<q-len(path):return None
        if nodes>=budget:limited=True;return None
        nodes+=1;col=0;vlist=[];bounds=[];u=c
        while u:
            col+=1;ind=u
            while ind:
                b=ind&-ind;v=b.bit_length()-1;vlist.append(v);bounds.append(col);u^=b;ind&=~(b|adj[v])
        for j in range(len(vlist)-1,-1,-1):
            if len(path)+bounds[j]<q:return None
            v=vlist[j];hit=search(path+[v],c&adj[v])
            if hit is not None or limited:return hit
            c&=~(1<<v)
        return None
    B=search([0],allowed)
    if B is not None:
        if len(B)!=q or difference(B,n)&diff!=1:raise RuntimeError('Invalid clique tile witness')
        return 'yes',sorted(B),nodes
    return ('unknown' if limited else 'no'),None,nodes


# A candidate standard complement uses the prime-power cyclotomic orders absent
# from A. It is accepted only when the exact difference-set witness verifies.
def standard_complement(orders,m,n=N):
    chosen=set(orders);B={0}
    for p in factors(n):
        pe=p
        while n%(pe*p)==0:pe*=p
        rest=n//pe;unit=rest*pow(rest,-1,pe)
        d=p
        while pe%d==0:
            if d not in chosen:B={(b+unit*(d//p)*j)%n for b in B for j in range(p)}
            d*=p
    return sorted(B) if len(B)*m==n else None

ZEROS_REFERENCE=r"""
const readline=require('node:readline');const {exactZeros}=require(process.argv[1]);
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
rl.on('line',line=>{try{const {n,patterns}=JSON.parse(line);console.log(JSON.stringify({results:patterns.map(a=>({zeroOrders:exactZeros(n,a).orders}))}))}catch(e){console.log(JSON.stringify({error:String(e)}))}});
"""


def seeds_from(report,sig):
    spectra=[r['example']['spectral']['witness'] for r in report['signature_records'].values() if r['spectral']=='yes']
    signatures=sig.cpu(spectra);unique={}
    for a,k in zip(spectra,signatures):unique.setdefault(k,sorted(a))
    # Prioritize the sparser graphs, then broad ones; all have known cliques.
    return sorted(unique.items(),key=lambda t:(zero_mask(sig.orders(t[0])).bit_count(),t[0]))


def run(args):
    sig=Signatures(args.backend);prior=json.loads(args.seeds.read_text(encoding='utf-8'));seeds=seeds_from(prior,sig)
    baseline=set(args.baseline_signatures);start=time.perf_counter();seen_signatures=set();tile_cache={};witnesses={};standard={};r=dict(n=N,cardinality=30,requested=args.count,backend=args.backend,device=sig.device,seed=args.seed,generated_spectral=0,tiling_yes=0,tiling_no=0,inconclusive=0,distinct_fourier_signatures=0,new_signatures=0,reference_audits=0,distinct_difference_masks=0,fast_tile_witnesses=0,standard_tile_witnesses=0,exact_tile_searches=0,anomalies=[],signature_records={},anchors=[],note='Fixed spectral anchors; enumerates normalized cliques without replacement within each anchor. Other equivalent sets may remain. All tile yes claims have explicit complement witnesses; negative decisions require exhaustive clique search. Fourier signatures verified by integer arithmetic and audits, not approximate FFT.')
    proc=subprocess.Popen(['node','-e',ZEROS_REFERENCE,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    lastprint=0
    try:
        for i,(key,L) in enumerate(seeds):
            quota=(args.count-r['generated_spectral']+len(seeds)-i-1)//(len(seeds)-i);allowed=zero_mask(sig.orders(key));LD= difference(L);q=N//len(L)
            stream_state=CliqueSearch(allowed,len(L),args.seed+i,args.enum_budget);stream=stream_state.stream();info={'index':i,'spectrum':L,'zero_orders':sig.orders(key),'generated':0,'tiling_yes':0,'tiling_no':0,'inconclusive':0,'status':'running'};r['anchors'].append(info)
            while info['generated']<quota and r['generated_spectral']<args.count:
                A=list(islice(stream,min(args.batch_size,quota-info['generated'],args.count-r['generated_spectral'])))
                if not A:break
                keys=sig.run(A)
                if keys[:16]!=sig.cpu(A[:16]):raise RuntimeError('GPU Fourier signature audit mismatch')
                novel={}
                for j,k in enumerate(keys):
                    if k not in seen_signatures and k not in novel:novel[k]=j
                ix=list(dict.fromkeys(list(novel.values())+list(range(min(4,len(A))))))
                checks=verify(proc,N,[A[j] for j in ix],args.budget)
                for j,z in zip(ix,checks):
                    r['reference_audits']+=1
                    if z['zeroOrders']!=sig.orders(keys[j]):raise RuntimeError('Independent exact Fourier reference differs')
                    if LD&~(zero_mask(z['zeroOrders'])|1):raise RuntimeError('Known spectral witness contradicted by reference')
                    if keys[j] not in seen_signatures:
                        seen_signatures.add(keys[j]);name=','.join(map(str,z['zeroOrders']));r['signature_records'][name]={'count':0,'example':A[j],'spectrum':L,'missing_t2':t2_missing(z)}
                        if name not in baseline:r['new_signatures']+=1
                for a,k in zip(A,keys):
                    D=difference(a)
                    if D&~(allowed|1) or LD&~(zero_mask(sig.orders(k))|1):raise RuntimeError('Spectral witness orthogonality failed')
                    if D in tile_cache:state,B=tile_cache[D]
                    else:
                        if k not in standard:
                            b=standard_complement(sig.orders(k),len(a));standard[k]=(difference(b),b) if b is not None else (0,None)
                        db,B=standard[k]
                        if B is not None and db&D==1:state='yes';r['standard_tile_witnesses']+=1
                        else:
                            B=next((b for db,b in witnesses.items() if db&D==1),None)
                            if B is not None:state='yes';r['fast_tile_witnesses']+=1
                            else:
                                state,B,_=tile_clique(D,len(a),args.budget);r['exact_tile_searches']+=1
                                if B is not None:witnesses[difference(B)]=B
                        tile_cache[D]=(state,B)
                    if state=='yes' and (len(B)!=q or difference(B)&D!=1):raise RuntimeError('Bad cached complement')
                    r['generated_spectral']+=1;info['generated']+=1;name=','.join(map(str,sig.orders(k)));rec=r['signature_records'][name];rec['count']+=1
                    label='tiling_yes' if state=='yes' else 'tiling_no' if state=='no' else 'inconclusive';r[label]+=1;info[label]+=1
                    if state=='no' or (state=='yes' and rec['missing_t2']):r['anomalies'].append({'a':a,'spectrum':L,'zero_orders':sig.orders(k),'tiling':state,'complement':B,'missing_t2':rec['missing_t2']})
                    if state=='unknown' and len(r.get('unresolved_examples',[]))<20:r.setdefault('unresolved_examples',[]).append({'a':a,'spectrum':L})
                info['nodes']=stream_state.nodes;r['distinct_fourier_signatures']=len(seen_signatures);r['distinct_difference_masks']=len(tile_cache);r['elapsed_seconds']=round(time.perf_counter()-start,3)
                tmp=args.output.with_suffix(args.output.suffix+'.tmp');tmp.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf-8');tmp.replace(args.output)
                if r['generated_spectral']-lastprint>=10000 or info['generated']>=quota or r['anomalies']:
                    print(f"{r['generated_spectral']:,}/{args.count:,} spectral sets; {r['tiling_yes']:,} tiles; {r['tiling_no']} non-tiles; {r['inconclusive']} unresolved; {len(r['anomalies'])} anomalies",flush=True);lastprint=r['generated_spectral']
                if r['anomalies']:break
            info['status']='anomaly' if r['anomalies'] else 'exhausted' if stream_state.exhausted else 'node_budget' if stream_state.limited else 'solution_cap';info['nodes']=stream_state.nodes
            if r['anomalies'] or r['generated_spectral']>=args.count:break
    finally:proc.stdin.close();proc.wait(timeout=15)
    r['elapsed_seconds']=round(time.perf_counter()-start,3);r['completed_requested']=r['generated_spectral']==args.count;args.output.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf-8');return r


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--backend',choices=['cuda','cpu'],default='cuda');p.add_argument('--count',type=int,default=1000000);p.add_argument('--seed',type=int,default=20261203);p.add_argument('--batch-size',type=int,default=1000);p.add_argument('--budget',type=int,default=100000);p.add_argument('--enum-budget',type=int,default=20000000);p.add_argument('--seeds',type=Path,required=True);p.add_argument('--baseline',type=Path);p.add_argument('--output',type=Path,default=Path('gpu-dual-results.json'));args=p.parse_args()
    if args.count<1 or not 1<=args.batch_size<=8192 or args.budget<1 or args.enum_budget<1:p.error('Invalid parameters')
    args.baseline_signatures=[] if not args.baseline else json.loads(args.baseline.read_text(encoding='utf-8'));r=run(args);print(f"Finished {r['generated_spectral']:,} sets. Report: {args.output.resolve()}")
if __name__=='__main__':main()
