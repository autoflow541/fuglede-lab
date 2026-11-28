"""Billion-trial CUDA spectral-to-tile campaign at the five hard N=360 sizes.

Exact cyclotomic signatures and exact difference masks, with independent
BigInt audits. Checkpoints preserve timeout examples, not just counts.
"""
from __future__ import annotations
import argparse,json,random,time,subprocess,math,itertools
from pathlib import Path
from collections import defaultdict
import numpy as np
from multiorder_search import Signatures64
import nondivisor_search as nd
from screen import ROOT,factors
N=360;SIZES=(10,15,20,30,60);FAMILIES=('balanced_layers','cycle_union','sum_product','mutated_tile','uniform','mixed_layer_tiles','random_sumset','tile_control')
WORDS=(N+63)//64
KERNEL=r"""
extern "C" __global__ void diffs(const int* a,unsigned long long* out,int m,int count){
 int i=blockIdx.x;if(i>=count)return;
 __shared__ unsigned long long bits[6];
 if(threadIdx.x<6)bits[threadIdx.x]=0;
 __syncthreads();
 for(int t=threadIdx.x;t<m*m;t+=blockDim.x){
  int d=(a[i*m+t/m]-a[i*m+t%m]+360)%360;
  if(d)atomicOr(&bits[d>>6],1ULL<<(d&63));
 }
 __syncthreads();
 if(threadIdx.x<6)out[i*6+threadIdx.x]=bits[threadIdx.x];
}
"""
def cpu_diff(a):
    z=0
    for x in a:
        for y in a:
            if x!=y:z|=1<<((x-y)%N)
    return z

class DiffMasks:
    def __init__(self,backend):
        self.backend=backend
        if backend=='cuda':
            import cupy as cp
            self.cp=cp;self.kernel=cp.RawKernel(KERNEL,'diffs')
    def run(self,rows):
        if self.backend=='cpu':return [cpu_diff(a) for a in rows]
        cp=self.cp;x=cp.asarray(rows,dtype=cp.int32);y=cp.empty((len(rows),WORDS),dtype=cp.uint64)
        self.kernel((len(rows),),(256,),(x,y,np.int32(len(rows[0])),np.int32(len(rows))))
        return [sum(int(v)<<(64*j) for j,v in enumerate(r)) for r in y.get()]

def normalized(a):
    a=sorted(a);return [(x-a[0])%N for x in a]
def generate(rng,m,fam):
    if fam=='mixed_layer_tiles':
        k=m//5; out=[]
        for i in range(5):
            u=rng.choice((1,5,7,11,13,17,19,23,25,29,31,35,37,41,43,47,49,53,55,59,61,65,67,71));v=rng.randrange(72)
            layer=[(u*(j+k*rng.randrange(72//k))+v)%72 for j in range(k)]
            out.extend(5*x+i for x in layer)
        return normalized(out)
    if fam=='random_sumset':
        a=rng.choice([d for d in range(2,m) if m%d==0]);b=m//a
        for _ in range(4):
            u=rng.sample(range(N),a);v=rng.sample(range(N),b);w={(x+y)%N for x in u for y in v}
            if len(w)==m:return normalized(w)
        return nd.sum_product(rng,m)
    if fam=='balanced_layers':return normalized([5*x+i for i in range(5) for x in rng.sample(range(72),m//5)])
    if fam=='cycle_union':return nd.coset_union(rng,m)
    if fam=='sum_product':return nd.sum_product(rng,m)
    if fam=='uniform':return [0,*sorted(rng.sample(range(1,N),m-1))]
    a={j+m*rng.randrange(N//m) for j in range(m)}
    if fam=='mutated_tile':
        for _ in range(rng.randint(1,4)):
            x=rng.choice(sorted(a));a.remove(x);r=[y for y in range(x%5,N,5) if y not in a] if rng.random()<.7 else [y for y in range(N) if y not in a];a.add(rng.choice(r))
    return normalized(a)
def vp(m,p):
    k=0
    while m%p==0:m//=p;k+=1
    return k
def digit_candidates(m):
    ps=factors(N);out=[]
    for choices in itertools.product(*(list(itertools.combinations(range(1,vp(N,p)+1),vp(N//m,p))) for p in ps)):
        w=[0]
        for p,levels in zip(ps,choices):
            for j in levels:w=[(x+t*(N//p**j))%N for x in w for t in range(p)]
        assert len(w)==len(set(w))==N//m
        out.append((cpu_diff(w),w))
    return out
def ask(proc,jobs,budget):
    if not jobs:return []
    proc.stdin.write(json.dumps({'n':N,'jobs':jobs,'budget':budget})+'\n');proc.stdin.flush()
    line=proc.stdout.readline()
    if not line:raise RuntimeError('Independent verifier exited')
    r=json.loads(line)
    if 'error' in r:raise RuntimeError(r['error'])
    return r['results']
def run(a):
    nd.N=N;nd.partitions.cache_clear()
    sig=Signatures64(a.backend,N);diff=DiffMasks(a.backend)
    report={'campaign':'n360-billion-v1','n':N,'sizes':list(SIZES),'seed':a.seed,'requested':a.count,'batch_size':a.batch_size,'budget':a.budget,'backend':a.backend,'device':sig.device,'generated':0,'proven_not_spectral':0,'spectral_and_tiling':0,'inconclusive':0,'counterexamples':[],'unresolved_examples':[],'audit_checks':0,'distinct_spectral_signatures':0,'exact_tiling_searches':0,'digit_complements':0,'digit_blocked_samples':0,'by_size':{},'by_family':{},'completed_requested':False,'note':'Targeted sampled spectral-to-tile search; repeats possible. Unknown examples preserved up to 2000, not counted as counterexamples. Non-spectral sets are not tested for reverse direction.'}
    previous_seconds=0
    if a.resume and a.output.exists():
        old=json.loads(a.output.read_text(encoding='utf8'))
        for k in ('campaign','n','sizes','seed','requested','batch_size','budget','backend'):
            if old.get(k)!=report[k]:raise ValueError('Checkpoint parameters differ: '+k)
        report=old;previous_seconds=report.get('elapsed_seconds',0)
        if report.get('completed_requested') or report.get('counterexamples'):
            print('Checkpoint already complete or stopped at a candidate. Report:',a.output.resolve(),flush=True)
            return report
    st=time.monotonic();proc=subprocess.Popen(['node',str(ROOT/'scripts'/'n360-targeted-verifier.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
    cache_s={(m,int(k,16)):r for m,k,r in report.get('spectral_cache',[])};cache_t={};stop=False
    def save():
        report['elapsed_seconds']=round(previous_seconds+time.monotonic()-st,3);report['distinct_spectral_signatures']=len(cache_s);report['cached_tiling_masks_this_session']=len(cache_t);report['completed_requested']=report['generated']==a.count;report['spectral_cache']=[[m,format(k,'x'),r] for (m,k),r in cache_s.items()]
        p=a.output.with_suffix(a.output.suffix+'.tmp');p.write_text(json.dumps(report,separators=(',',':'))+'\n');p.replace(a.output)
    save()
    lastsave=lastprint=time.monotonic()
    quotas=[a.count//len(SIZES)+int(si<a.count%len(SIZES)) for si in range(len(SIZES))]
    digit_tables={m:digit_candidates(m) for m in SIZES}
    interrupted=False
    try:
        while report['generated']<a.count and not stop:
          for si,m in enumerate(SIZES):
            quota=quotas[si]
            c=report['by_size'].setdefault(str(m),dict(tested=0,not_spectral=0,spectral_and_tiling=0,inconclusive=0,counterexamples=0))
            digits=digit_tables[m]
            if c['tested']<quota:
                # Rotate whole batches for reproducibility and low scheduling overhead.
                batch_index=c['tested']//a.batch_size;fam='tile_control' if batch_index==0 else FAMILIES[(batch_index-1)%(len(FAMILIES)-1)]
                rng=random.Random((a.seed<<32)+m*1000003+batch_index)
                group=[generate(rng,m,fam) for _ in range(min(a.batch_size,quota-c['tested']))]
                keys=sig.run(group);dm=diff.run(group)
                assert keys[:8]==sig.cpu(group[:8]) and dm[:8]==[cpu_diff(x) for x in group[:8]]
                def job(j,kind):return {'kind':kind,'a':group[j],'orders':sig.orders(keys[j]),'diff':format(dm[j],'x')}
                new={}
                for j,k in enumerate(keys):
                    if (m,k) not in cache_s:new.setdefault(k,j)
                for k,j,r in zip(new,new.values(),ask(proc,[job(j,'spectral') for j in new.values()],a.budget)):
                    cache_s[m,k]=r;report['audit_checks']+=1
                ask(proc,[job(j,'audit') for j in range(min(2,len(group)))],a.budget);report['audit_checks']+=min(2,len(group))
                pending={};states={}
                digit_hits=[next((w for mask,w in digits if not(d&mask)),None) for d in dm]
                for j,k in enumerate(keys):
                    s=cache_s[m,k]
                    if s['state']!='yes':continue
                    hit=digit_hits[j]
                    if hit is not None:states[j]={'state':'yes','witness':hit,'digit':True}
                    elif (m,dm[j]) in cache_t:states[j]=cache_t[m,dm[j]]
                    else:pending.setdefault(dm[j],j)
                for d,j,r in zip(pending,pending.values(),ask(proc,[job(j,'tiling') for j in pending.values()],a.budget)):
                    cache_t[m,d]=r;report['exact_tiling_searches']+=1;report['audit_checks']+=1
                f=report['by_family'].setdefault(fam,dict(tested=0,not_spectral=0,spectral_and_tiling=0,inconclusive=0,counterexamples=0))
                for j,k in enumerate(keys):
                    s=cache_s[m,k];t=states.get(j,cache_t.get((m,dm[j]),{}))
                    if s['state']=='no':key='not_spectral';report['proven_not_spectral']+=1
                    elif s['state']=='yes' and t.get('state')=='yes':
                        key='spectral_and_tiling';report[key]+=1;report['digit_complements']+=int(t.get('digit',False))
                    elif s['state']=='yes' and t.get('state')=='no':
                        key='counterexamples';report[key].append({'a':group[j],'m':m,'family':fam,'orders':sig.orders(k),'spectrum':s,'tiling':t});stop=True
                    else:
                        key='inconclusive';report[key]+=1
                        if len(report['unresolved_examples'])<2000:report['unresolved_examples'].append({'a':group[j],'m':m,'family':fam,'orders':sig.orders(k),'spectrum':s,'tiling':t})
                    if digit_hits[j] is None:
                        report['digit_blocked_samples']+=1;c['digit_blocked_samples']=c.get('digit_blocked_samples',0)+1;f['digit_blocked_samples']=f.get('digit_blocked_samples',0)+1
                    c[key]+=1;f[key]+=1;c['tested']+=1;f['tested']+=1;report['generated']+=1
                now=time.monotonic()
                if stop or now-lastsave>=20 or report['generated']==a.count:
                    save();lastsave=now
                if stop or now-lastprint>=5 or report['generated']==a.count:
                    lastprint=now
                    print(f"{report['generated']:,}/{a.count:,} N360 size {m} {fam}; {len(cache_s):,} signatures; {report['inconclusive']} unknown; {len(report['counterexamples'])} candidates",flush=True)
                if stop:break
    except KeyboardInterrupt:
        interrupted=True;print('Interrupted; last complete checkpoint preserved.',flush=True)
    finally:
        proc.stdin.close();proc.wait(timeout=30)
        if not interrupted:save()
    return json.loads(a.output.read_text(encoding='utf8')) if interrupted else report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--backend',choices=['cuda','cpu'],default='cuda');p.add_argument('--count',type=int,default=1000000000);p.add_argument('--seed',type=int,default=20261203);p.add_argument('--batch-size',type=int,default=4096);p.add_argument('--budget',type=int,default=100000);p.add_argument('--output',type=Path,default=Path('gpu-n360-billion.json'));p.add_argument('--resume',action='store_true');a=p.parse_args()
    if a.count<5 or not 1<=a.batch_size<=4096 or a.budget<1:p.error('Invalid parameters')
    r=run(a);print('Report:',a.output.resolve())
