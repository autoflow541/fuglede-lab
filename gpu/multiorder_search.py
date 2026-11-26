"""Multi-order nondivisor spectral search with exact 64-bit CUDA signatures.

Targets selected nondivisor cardinalities in 1260, 1680 and 2520. No claim is
made that these orders are unsolved in the literature; the experiment is a
limited, exact-arithmetic search in a broader four-prime setting.
"""
from __future__ import annotations
import argparse,json,random,subprocess,sys,time
from pathlib import Path
root=Path.cwd()
if (root/'gpu'/'screen.py').exists():sys.path.insert(0,str(root/'gpu'))
try:
    import nondivisor_search as nd
    from cover_search import quotient
    from targeted import VERIFIER
except ImportError:
    import Fuglede_Nondivisor as nd
    from Fuglede_Covers import quotient
    from Fuglede_Targeted import VERIFIER
from screen import ROOT,verify,factors
import numpy as np

ORDERS=(1260,1680,2520)
REFERENCE=VERIFIER.replace('n>720','n>2520')
assert 'n>2520' in REFERENCE


def weights64(n):
    divisors=[d for d in range(1,n+1) if n%d==0];phis={};cols=[];bits=[];ds=divisors[1:]
    if len(ds)>63:raise ValueError('Too many divisors for a 64-bit signature')
    for d in divisors:
        p=[-1]+[0]*(d-1)+[1]
        for k in divisors:
            if k>=d:break
            if d%k==0:p=quotient(p,phis[k])
        phis[d]=p
        if d==1:continue
        degree=len(p)-1;v=[1]+[0]*(degree-1);rows=[]
        for _ in range(n):
            rows.append(v);c=v[-1];v=[-c*p[0]]+[v[j-1]-c*p[j] for j in range(1,degree)]
        cols.append(np.asarray(rows,dtype=np.int64));bits.extend([1<<ds.index(d)]*degree)
    data=np.concatenate(cols,axis=1)
    if int(np.max(np.abs(data)))*n>=2**31:raise RuntimeError('Integer accumulator bound exceeded')
    return ds,data.astype(np.int32),np.array(bits,dtype=np.uint64)

KERNEL=r'''
extern "C" __global__ void signature64(const int* patterns,const int* weights,const unsigned long long* bits,unsigned long long* output,int size,int cols,int count){
 int i=blockIdx.x;if(i>=count)return;unsigned long long bad=0;
 for(int c=threadIdx.x;c<cols;c+=blockDim.x){int sum=0;for(int k=0;k<size;k++)sum+=weights[patterns[i*size+k]*cols+c];if(sum!=0)bad|=bits[c];}
 for(int mask=16;mask>0;mask>>=1)bad|=__shfl_down_sync(0xffffffff,bad,mask);
 __shared__ unsigned long long warp[8];if((threadIdx.x&31)==0)warp[threadIdx.x>>5]=bad;__syncthreads();
 if(threadIdx.x==0){unsigned long long all=0;for(int j=0;j<8;j++)all|=warp[j];output[i]=all;}
}
'''

class Signatures64:
    def __init__(self,backend,n):
        self.ds,self.w,self.bits=weights64(n);self.all=(1<<len(self.ds))-1;self.backend=backend;self.device='CPU reference'
        if backend=='cuda':
            import cupy as cp
            self.cp=cp;name=cp.cuda.runtime.getDeviceProperties(cp.cuda.Device().id)['name'];self.device=name.decode() if isinstance(name,bytes) else str(name)
            self.gw=cp.asarray(self.w);self.gb=cp.asarray(self.bits);self.kernel=cp.RawKernel(KERNEL,'signature64')
    def cpu(self,A):
        if not A:return []
        out=[];chunk=max(1,min(128,48_000_000//(len(A[0])*self.w.shape[1]*4)))
        for j in range(0,len(A),chunk):
            a=self.w[np.asarray(A[j:j+chunk],dtype=np.int32)].sum(axis=1,dtype=np.int64)
            bad=np.bitwise_or.reduce(np.where(a!=0,self.bits,np.uint64(0)),axis=1)
            out.extend(self.all^int(x) for x in bad)
        return out
    def run(self,A):
        if not A:return []
        if self.backend=='cpu':return self.cpu(A)
        cp=self.cp;data=cp.asarray(A,dtype=cp.int32);out=cp.empty(len(A),dtype=cp.uint64)
        self.kernel((len(A),),(256,),(data,self.gw,self.gb,out,np.int32(len(A[0])),np.int32(self.w.shape[1]),np.int32(len(A))))
        return [self.all^int(x) for x in out.get().tolist()]
    def orders(self,key):return [d for j,d in enumerate(self.ds) if key&(1<<j)]


def target_sizes(n):
    eligible,excluded=nd.sieve(n)
    # Focus on nondivisor sizes whose primes all occur in the ambient cyclic group.
    targets=[m for m in eligible if 20<=m<=160 and all(p in factors(n) for p in factors(m))]
    return targets,eligible,excluded


def seed_tiles(n,m,rng):
    ds=[d for d in range(2,n+1) if n%d==0 and d<=200];nearest=sorted(ds,key=lambda d:(abs(d-m),d))[:4];out=[]
    for d in nearest:
        for _ in range(3):
            # One representative per residue modulo d, known periodic complement.
            out.append(nd.normalized({x+d*rng.randrange(n//d) for x in range(d)}))
            # A scaled subgroup coset, with a different Fourier signature.
            out.append(nd.normalized({x*(n//d) for x in range(d)}))
    return out


def run(args):
    start=time.perf_counter();report=dict(requested=args.count,generated=0,backend=args.backend,device=None,seed=args.seed,orders=[],proven_not_spectral=0,inconclusive=0,counterexamples=[],distinct_cases=0,reference_audits=0,note='Four-prime search, targeted sizes only. Sampling can repeat. Integer Fourier signatures computed exactly and audited; distinct (order,size,signature) clique decisions cached. Nondivisor spectral witnesses would be counterexamples. A timeout is unresolved.')
    orders=args.orders;rng=random.Random(args.seed);proc=subprocess.Popen(['node','-e',REFERENCE,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8');lastprint=0
    try:
        for oi,n in enumerate(orders):
            nd.N=n;nd.partitions.cache_clear();sig=Signatures64(args.backend,n);report['device']=sig.device;targets,eligible,excluded=target_sizes(n);count=(args.count-report['generated']+len(orders)-oi-1)//(len(orders)-oi)
            info=dict(n=n,eligible_nondivisor_sizes=len(eligible),rigorously_excluded_nondivisor_sizes=len(excluded),target_sizes=targets,tested=0,proven_not_spectral=0,inconclusive=0,distinct_cases=0,by_size={},signature_records={});report['orders'].append(info);cache={}
            for si,m in enumerate(targets):
                quota=(count-info['tested']+len(targets)-si-1)//(len(targets)-si);seeds=seed_tiles(n,m,rng);s=dict(tested=0,proven_not_spectral=0,inconclusive=0,signatures=0);info['by_size'][str(m)]=s
                while s['tested']<quota:
                    group=[]
                    for j in range(min(args.batch_size,quota-s['tested'])):
                        fam=(s['tested']+j)%3;group.append(nd.coset_union(rng,m) if fam==0 else nd.sum_product(rng,m) if fam==1 else nd.seed_edit(rng,m,seeds))
                    keys=sig.run(group)
                    if keys[:8]!=sig.cpu(group[:8]):raise RuntimeError('GPU signature audit mismatch')
                    new={}
                    for j,k in enumerate(keys):
                        if (m,k) not in cache and k not in new:new[k]=j
                    ix=list(dict.fromkeys(list(new.values())+list(range(min(2,len(group))))));res=verify(proc,n,[group[j] for j in ix],args.budget)
                    for j,r in zip(ix,res):
                        k=keys[j];report['reference_audits']+=1
                        if r['zeroOrders']!=sig.orders(k) or r['tiling']['state']!='no':raise RuntimeError('Independent exact reference mismatch')
                        if (m,k) not in cache:
                            state=r['spectral']['state'];cache[m,k]=state;s['signatures']+=1;info['distinct_cases']+=1;report['distinct_cases']+=1;name=f'{m}:'+','.join(map(str,r['zeroOrders']));info['signature_records'][name]={'count':0,'spectral':state,'nodes':r['spectral']['nodes']}
                            if state=='yes':report['counterexamples'].append(r)
                            elif state=='unknown' and len(report.get('unresolved_examples',[]))<100:report.setdefault('unresolved_examples',[]).append(r)
                    for k in keys:
                        state=cache[m,k];name=f'{m}:'+','.join(map(str,sig.orders(k)));info['signature_records'][name]['count']+=1;s['tested']+=1;info['tested']+=1;report['generated']+=1
                        if state=='no':report['proven_not_spectral']+=1;info['proven_not_spectral']+=1;s['proven_not_spectral']+=1
                        elif state=='unknown':report['inconclusive']+=1;info['inconclusive']+=1;s['inconclusive']+=1
                    report['elapsed_seconds']=round(time.perf_counter()-start,3)
                    if report['generated']-lastprint>=10000 or s['tested']>=quota or report['counterexamples']:
                        tmp=args.output.with_suffix(args.output.suffix+'.tmp');tmp.write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8');tmp.replace(args.output)
                        print(f"{report['generated']:,}/{args.count:,} trials; N={n}, size={m}; {report['distinct_cases']:,} signatures; {report['inconclusive']} unknown; {len(report['counterexamples'])} anomalies",flush=True);lastprint=report['generated']
                    if report['counterexamples']:break
                if report['counterexamples']:break
            if report['counterexamples']:break
            del sig
    finally:proc.stdin.close();proc.wait(timeout=15)
    report['elapsed_seconds']=round(time.perf_counter()-start,3);report['completed_requested']=report['generated']==args.count;args.output.write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf-8');return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--backend',choices=['cuda','cpu'],default='cuda');p.add_argument('--count',type=int,default=3000000);p.add_argument('--orders',nargs='+',type=int,default=list(ORDERS));p.add_argument('--seed',type=int,default=20261205);p.add_argument('--batch-size',type=int,default=1000);p.add_argument('--budget',type=int,default=10000);p.add_argument('--output',type=Path,default=Path('gpu-multiorder-results.json'));args=p.parse_args()
    if args.count<1 or not 1<=args.batch_size<=4096 or args.budget<1 or any(n not in ORDERS for n in args.orders):p.error('Invalid parameters')
    r=run(args);print(f"Finished {r['generated']:,} trials. Report: {args.output.resolve()}")
if __name__=='__main__':main()
