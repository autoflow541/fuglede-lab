import sys, time
sys.path.insert(0,'gpu')
import coupled_sieve as cs, coupled_proof as cp
import verify_coupled_certificates as V
from delsarte_sieve import ramanujan
from screen import totient
# --- producer-side model with E_5(A) >= 10 and NO swap symmetry
def model2(n,m):
    ds,rows,rhs,hi=cs.model(n,m)
    k=len(ds)
    rows=[r[:] for r in rows]; rhs=list(rhs)
    # drop the swap-symmetry row (the one with coefficients j on x_A, -j on x_L): it is the last row of model()
    rows.pop(); rhs.pop()
    j5=ds.index(5)
    c=[2*ramanujan(5,n//e) for e in ds]
    r=[0]*(4*k)
    for i in range(k): r[i]=-c[i]           # -(2 sum x_e c_5(N/e)) <= m*phi(5) - 10
    rows.append(r); rhs.append(m*totient(5)-10)
    return ds,rows,rhs,hi
cp.model=model2
# --- verifier-side independent constraint set
_orig=V.constraints
def cons2(n,m):
    A,B=_orig(n,m); h=len(V.divs(n)[1:]); ds=V.divs(n)[1:]
    # remove swap row: it sits just before the bound rows (4h of them)
    nb=4*h
    A=A[:-nb-1]+A[-nb:]; B=B[:-nb-1]+B[-nb:]
    k=4*h; row=[0]*k
    for i,e in enumerate(ds): row[i]=-2*V.c(5,n//e)
    # insert before bounds rows to mimic producer order
    A=A[:-nb]+[row]+A[-nb:]; B=B[:-nb]+[m*V.phi(5)-10]+B[-nb:]
    return A,B
V.constraints=cons2
for m in (10,15,30):
    t=time.time(); r=cp.prove(180,m,node_limit=20000,seconds=120)
    print(m,r['state'],'nodes',r['nodes'],'leaves',r['leaves'],'s',r['seconds'], 'independent verify:',V.verify(r) if r['state']=='certified_infeasible' else None,flush=True)
