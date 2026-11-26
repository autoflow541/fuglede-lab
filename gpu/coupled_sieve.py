"""Two-sided integer radial autocorrelation relaxation for cyclic spectral pairs.

A feasible histogram is NOT a spectral set. HiGHS infeasibility is preliminary
and must not be counted as a theorem without an independently checked certificate.
All returned feasible integer histograms are checked exactly.
"""
from __future__ import annotations
import argparse, math, json, time
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix
from screen import factors, totient
from analytic_sieve import reasons, semigroup
from nondivisor_search import vp
from delsarte_sieve import divisors, ramanujan


def model(n,m):
    ds=divisors(n)[1:];k=len(ds);q=m*(m-1)//2
    # Variables x_A,x_L (unordered difference counts), b_A,b_L (positive indicators).
    ub=[min(q,m*totient(d)//2) if all(semigroup(tuple(factors(d)),n)[w] for w in (m,n-m)) else 0 for d in ds]
    hi=ub*2+[int(x>0) for x in ub]*2
    rows=[];rhs=[]
    def le(coeff,b):
        r=[0]*(4*k)
        for i,v in coeff.items():r[i]+=v
        rows.append(r);rhs.append(b)
    for s in range(2):
        off=s*k;bs=(2+s)*k;other=(3-s)*k
        le({off+j:1 for j in range(k)},q)
        le({off+j:-1 for j in range(k)},-q)
        for j,d in enumerate(ds):
            le({off+j:1,bs+j:-ub[j]},0)
            le({off+j:-1,bs+j:1},0)
            # Energy E_d = m phi(d) + 2 sum_e x_e c_d(N/e).
            # E_d>=0; the other set has difference d => E_d=0.
            c={off+i:2*ramanujan(d,n//e) for i,e in enumerate(ds)}
            le({i:-v for i,v in c.items()},m*totient(d))
            le({**c,other+j:m*m*totient(d)},(m*m-m)*totient(d))
        for p in factors(n):
            le({bs+j:1 for j,d in enumerate(ds) if factors(d)==[p]},vp(m,p))
        # Pigeonhole lower bounds on pairs in each subgroup.
        for h in ds:
            a,r=divmod(m,n//h)
            low=(n//h)*a*(a-1)//2+r*a
            if low:le({off+j:-1 for j,d in enumerate(ds) if h%d==0},-low)
    # Swap the two sets freely: one has at least as many weighted order counts.
    le({**{j:-j for j in range(k)},**{k+j:j for j in range(k)}},0)
    return ds,rows,rhs,hi


def exact_valid(rows,rhs,hi,x):
    return len(hi)==len(x) and all(isinstance(v,int) and 0<=v<=h for v,h in zip(x,hi)) and all(sum(v*w for v,w in zip(row,x))<=b for row,b in zip(rows,rhs))


def check(n,m,seconds=2):
    ds,a,b,hi=model(n,m);start=time.monotonic()
    r=milp(np.zeros(len(hi)),integrality=np.ones(len(hi)),bounds=Bounds(np.zeros(len(hi)),hi),constraints=LinearConstraint(csr_matrix(a),-np.inf,b),options={'time_limit':seconds})
    out={'n':n,'m':m,'solver_status':int(r.status),'seconds':round(time.monotonic()-start,3)}
    if r.x is not None:
        x=[int(round(v)) for v in r.x]
        if exact_valid(a,b,hi,x):
            k=len(ds);out.update(state='relaxation_feasible',A={str(d):v for d,v in zip(ds,x[:k]) if v},L={str(d):v for d,v in zip(ds,x[k:2*k]) if v})
        else:out['state']='unknown_invalid_rounded_solution'
    elif r.status==2:out['state']='solver_infeasible_uncertified'
    else:out['state']='unknown'
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--orders',nargs='+',type=int,default=[720]);p.add_argument('--seconds',type=float,default=2);p.add_argument('--max-size',type=int,default=10000);p.add_argument('--output',type=Path,default=Path('coupled-results.json'));opt=p.parse_args()
    res=[]
    for n in opt.orders:
        for m in range(2,min(n,opt.max_size+1)):
            if n%m and not reasons(n,m):
                x=check(n,m,opt.seconds);res.append(x);print(n,m,x['state'],x['seconds'],flush=True)
                opt.output.write_text(json.dumps(res,indent=2)+'\n')
    from collections import Counter
    print(dict(Counter(x['state'] for x in res)),flush=True)

if __name__=='__main__':main()
