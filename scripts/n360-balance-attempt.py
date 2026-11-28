import sys, time
sys.path.insert(0,'gpu')
import coupled_sieve as cs, coupled_proof as cp
import verify_coupled_certificates as V
from delsarte_sieve import ramanujan
from screen import totient
N=360
def make_model(ds_force=None, balanced=False, e5=False):
    def model2(n,m):
        ds,rows,rhs,hi=cs.model(n,m); k=len(ds)
        rows=[r[:] for r in rows]; rhs=list(rhs); rows.pop(); rhs.pop()   # drop swap row
        if e5:
            c=[2*ramanujan(5,n//e) for e in ds]; r=[0]*(4*k)
            for i in range(k): r[i]=-c[i]
            rows.append(r); rhs.append(m*totient(5)-10)
        if ds_force:
            for d in ds_force:
                j=ds.index(d); r=[0]*(4*k); r[2*k+j]=-1; rows.append(r); rhs.append(-1)   # b_d(A) >= 1
        if balanced:
            kk=m//5; tot=5*kk*(kk-1)//2
            inl=[j for j,d in enumerate(ds) if (n//5)%d==0]
            r=[0]*(4*k); r2=[0]*(4*k)
            for j in inl: r[j]=1; r2[j]=-1
            rows.append(r); rhs.append(tot); rows.append(r2); rhs.append(-tot)
        return ds,rows,rhs,hi
    return model2
if __name__=='__main__':
    which=sys.argv[1]
    cp.model=make_model(e5=True)
    for m in map(int,sys.argv[2:]):
        r=cp.prove(N,m,node_limit=30000,seconds=90)
        print('E5',m,r['state'],r['nodes'],r['seconds'],flush=True)
