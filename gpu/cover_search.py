"""Exact-cover enumeration with GPU cyclotomic remainder signatures.

N=720. Enumerates every visited complement containing zero once for each fixed
anchor. No random pattern sampling; finite node/solution caps are explicit.
GPU integer signatures are independently audited by the exact Node solver.
"""
from __future__ import annotations
import argparse,json,math,random,subprocess,sys,time
from pathlib import Path
from itertools import islice

root=Path.cwd()
if (root/'gpu'/'screen.py').exists():sys.path.insert(0,str(root/'gpu'))
try:from vuza_search import KNOWN,periods,canonical,N
except ImportError:from Fuglede_Vuza import KNOWN,periods,canonical,N
try:from targeted import t2_missing
except ImportError:from Fuglede_Targeted import t2_missing
from screen import ROOT,verify
import numpy as np

ANCHORS=[
[0,45,80,90,125,135,160,170,180,205,215,225,250,260,270,295,305,315,340,350,385,395,430,475],
[0,45,48,90,93,96,135,138,141,180,183,186,225,228,231,270,273,276,315,318,321,363,366,411],
[0,18,36,54,72,80,90,98,108,116,126,134,152,160,170,178,188,196,206,214,232,250,268,286]]
SEED_MOTIF=[0,2,9,49,58,101,122,178,221,242,249,289,298,330,341,345,360,362,418,461,482,489,529,538,581,602,658,690,701,705]


def quotient(a,b):
    a=list(a);q=[0]*(len(a)-len(b)+1)
    for j in range(len(q)-1,-1,-1):
        v=a[j+len(b)-1];q[j]=v
        for k,x in enumerate(b):a[j+k]-=v*x
    if any(a):raise RuntimeError('Nonexact cyclotomic division')
    return q


def weights(n):
    divisors=[d for d in range(1,n+1) if n%d==0]; phis={}
    cols=[];order_bits=[];ds=divisors[1:]
    assert len(ds)<=32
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
        cols.append(np.array(rows,dtype=np.int64));order_bits.extend([1<<ds.index(d)]*degree)
    data=np.concatenate(cols,axis=1)
    if int(np.max(np.abs(data)))*n>=2**31:raise RuntimeError('Integer accumulator bound exceeded')
    return ds,data.astype(np.int32),np.array(order_bits,dtype=np.uint32)

KERNEL=r'''
extern "C" __global__ void signature(const int* patterns,const int* weights,const unsigned int* bits,unsigned int* output,int size,int cols,int count){
 int i=blockIdx.x;if(i>=count)return;unsigned int bad=0;
 for(int c=threadIdx.x;c<cols;c+=blockDim.x){int sum=0;for(int k=0;k<size;k++)sum+=weights[patterns[i*size+k]*cols+c];if(sum!=0)bad|=bits[c];}
 for(int mask=16;mask>0;mask>>=1)bad|=__shfl_down_sync(0xffffffff,bad,mask);
 __shared__ unsigned int warp[8];if((threadIdx.x&31)==0)warp[threadIdx.x>>5]=bad;__syncthreads();
 if(threadIdx.x==0){unsigned int all=0;for(int j=0;j<8;j++)all|=warp[j];output[i]=all;}
}
'''

class Signatures:
    def __init__(self,backend,n=N):
        self.ds,self.w,self.bits=weights(n);self.all=(1<<len(self.ds))-1;self.backend=backend;self.device='CPU reference'
        if backend=='cuda':
            import cupy as cp
            self.cp=cp;name=cp.cuda.runtime.getDeviceProperties(cp.cuda.Device().id)['name'];self.device=name.decode() if isinstance(name,bytes) else str(name)
            self.gw=cp.asarray(self.w);self.gb=cp.asarray(self.bits);self.kernel=cp.RawKernel(KERNEL,'signature')
    def cpu(self,A):
        out=[]
        for j in range(0,len(A),128):
            s=self.w[np.asarray(A[j:j+128],dtype=np.int32)].sum(axis=1,dtype=np.int64)
            bad=np.bitwise_or.reduce(np.where(s!=0,self.bits,0).astype(np.uint32),axis=1)
            out.extend(self.all^int(x) for x in bad)
        return out
    def run(self,A):
        if not A:return []
        if self.backend=='cpu':return self.cpu(A)
        cp=self.cp;data=cp.asarray(A,dtype=cp.int32);out=cp.empty(len(A),dtype=cp.uint32)
        self.kernel((len(A),),(256,),(data,self.gw,self.gb,out,np.int32(len(A[0])),np.int32(self.w.shape[1]),np.int32(len(A))))
        return [self.all^int(x) for x in out.get().tolist()]
    def orders(self,signature):return [d for i,d in enumerate(self.ds) if signature&(1<<i)]

class Cover:
    def __init__(self,motif,seed,budget):
        self.S=motif;self.n=N;self.full=(1<<N)-1;self.masks=[sum(1<<((x+b)%N) for x in motif) for b in range(N)]
        self.opts=[[(i-x)%N for x in motif] for i in range(N)];rng=random.Random(seed)
        for v in self.opts:rng.shuffle(v)
        self.nodes=0;self.budget=budget;self.limited=False;self.exhausted=False
    def walk(self,c,path):
        if c==self.full:yield sorted(path);return
        if self.nodes>=self.budget:self.limited=True;return
        self.nodes+=1;un=self.full^c;best=None
        while un:
            b=un&-un;i=b.bit_length()-1;un^=b
            v=[j for j in self.opts[i] if not(self.masks[j]&c)]
            if not v:return
            if best is None or len(v)<len(best):
                best=v
                if len(best)==1:break
        for j in best:
            yield from self.walk(c|self.masks[j],path+[j])
            if self.limited:return
    def stream(self):
        yield from self.walk(self.masks[0],[0]);self.exhausted=not self.limited


def alternative_anchors(seed):
    # Walk backwards from a size-30 valid motif to size-24 complements; use
    # anchors outside the three original translation/reflection classes.
    seen={canonical(a) for a in ANCHORS};out=[];cover=Cover(SEED_MOTIF,seed,200000)
    for a in islice(cover.stream(),10000):
        if periods(a):continue
        key=canonical(a)
        if key in seen:continue
        seen.add(key);out.append(list(key))
        if len(out)>=3:break
    return out


def run(args):
    sig=Signatures(args.backend);anchors=ANCHORS+alternative_anchors(args.seed);start=time.perf_counter();seen={};report=dict(n=N,cardinality=30,requested=args.count,backend=args.backend,device=sig.device,seed=args.seed,search_node_budget_per_anchor=args.node_budget,exact_cover_solutions=0,aperiodic_solutions=0,periodic_solutions=0,spectral_yes=0,spectral_no=0,inconclusive=0,new_signatures=0,signature_audits=0,anomalies=[],anchors=[],signature_records={},note='Each solution is a distinct complement containing 0 for its fixed anchor. Different anchors/translates can yield equivalent motifs. Integer GPU signatures audited by exact CPU algebra; all distinct signatures independently verified. Fixed-anchor search only; caps may prevent exhaustive coverage.')
    proc=subprocess.Popen(['node','-e',KNOWN,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
    baseline=set(args.baseline_signatures); last_print=0
    try:
        for i,S in enumerate(anchors):
            remaining=args.count-report['exact_cover_solutions'];quota=(remaining+len(anchors)-i-1)//(len(anchors)-i)
            if periods(S):raise RuntimeError('Periodic anchor')
            cover=Cover(S,args.seed+i,args.node_budget);stream=cover.stream();info=dict(index=i,anchor=S,source='standard' if i<3 else 'alternative exact-cover anchor',solutions=0,aperiodic=0,periodic=0,signature_count=0,status='running');report['anchors'].append(info);local=set()
            while info['solutions']<quota and report['exact_cover_solutions']<args.count:
                A=list(islice(stream,min(args.batch_size,quota-info['solutions'],args.count-report['exact_cover_solutions'])))
                if not A:break
                signatures=sig.run(A)
                if signatures[:16]!=sig.cpu(A[:16]):raise RuntimeError('GPU exact signature audit failed')
                new={}
                for j,k in enumerate(signatures):
                    if k not in seen and k not in new:new[k]=j
                ix=list(dict.fromkeys(list(new.values())+list(range(min(4,len(A))))))
                verified=verify(proc,N,[{'a':A[j],'complement':S} for j in ix],args.budget)
                for j,r in zip(ix,verified):
                    k=signatures[j];report['signature_audits']+=1
                    if r['zeroOrders']!=sig.orders(k):raise RuntimeError('Exact Fourier signature disagrees with reference')
                    if k not in seen:
                        missing=t2_missing(r);state=r['spectral']['state'];key=','.join(map(str,r['zeroOrders']));seen[k]=(state,missing);report['signature_records'][key]={'count':0,'spectral':state,'missing_t2':missing,'example':r}
                        if key not in baseline:report['new_signatures']+=1
                        if missing or state=='no':report['anomalies'].append(r)
                for a,k in zip(A,signatures):
                    state,missing=seen[k];report['exact_cover_solutions']+=1;info['solutions']+=1;local.add(k)
                    if periods(a):report['periodic_solutions']+=1;info['periodic']+=1
                    else:report['aperiodic_solutions']+=1;info['aperiodic']+=1
                    report['spectral_yes' if state=='yes' else 'spectral_no' if state=='no' else 'inconclusive']+=1
                    report['signature_records'][','.join(map(str,sig.orders(k)))]['count']+=1
                info['nodes']=cover.nodes;info['signature_count']=len(local);report['distinct_signatures']=len(seen);report['elapsed_seconds']=round(time.perf_counter()-start,3)
                tmp=args.output.with_suffix(args.output.suffix+'.tmp');tmp.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');tmp.replace(args.output)
                if report['exact_cover_solutions']-last_print>=10000 or info['solutions']>=quota or report['anomalies']:
                    print(f"{report['exact_cover_solutions']:,}/{args.count:,} exact-cover solutions; {len(seen)} signatures; {report['new_signatures']} new vs baseline; {len(report['anomalies'])} anomalies",flush=True);last_print=report['exact_cover_solutions']
                if report['anomalies']:break
            info['status']='anomaly' if report['anomalies'] else 'exhausted' if cover.exhausted else 'node_budget' if cover.limited else 'solution_cap'; info['nodes']=cover.nodes
            if report['anomalies'] or report['exact_cover_solutions']>=args.count:break
    finally:proc.stdin.close();proc.wait(timeout=15)
    report['elapsed_seconds']=round(time.perf_counter()-start,3);report['distinct_signatures']=len(seen);report['completed_requested']=report['exact_cover_solutions']==args.count
    args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--backend',choices=['cuda','cpu'],default='cuda');parser.add_argument('--count',type=int,default=1000000);parser.add_argument('--seed',type=int,default=20261202);parser.add_argument('--batch-size',type=int,default=2000);parser.add_argument('--budget',type=int,default=100000);parser.add_argument('--node-budget',type=int,default=20000000);parser.add_argument('--baseline',type=Path,default=None);parser.add_argument('--output',type=Path,default=Path('gpu-cover-results.json'));args=parser.parse_args()
    if args.count<1 or not 1<=args.batch_size<=8192 or args.budget<1 or args.node_budget<1:parser.error('Invalid parameters')
    args.baseline_signatures=[] if args.baseline is None else json.loads(args.baseline.read_text(encoding='utf-8'))
    r=run(args);print(f"Finished {r['exact_cover_solutions']:,} solutions. Report: {args.output.resolve()}")
if __name__=='__main__':main()
