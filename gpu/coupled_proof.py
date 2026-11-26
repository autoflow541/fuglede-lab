"""Exact rational branch-and-bound certificates for the integer relaxation.

The LP solver proposes branch points and nonnegative Farkas multipliers.
The verifier uses only integer/Fraction arithmetic, checks both exhaustive
branches, and independently reconstructs every constraint. Timeouts are unknown.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from coupled_sieve import model,exact_valid
from screen import totient
from delsarte_sieve import ramanujan
from analytic_sieve import reasons


def initial(n,m):
    ds,a,b,hi=model(n,m);k=len(hi);a=[list(row) for row in a];b=list(b);base=len(a)
    for j,h in enumerate(hi):
        row=[0]*k;row[j]=1;a.append(row);b.append(h)
    return ds,a,b,hi,base


def verify_leaf(a,b,weights):
    try:
        y=[(int(i),Q(v)) for i,v in weights]
        if len({i for i,v in y})!=len(y) or any(i<0 or i>=len(b) or v<=0 for i,v in y):return False
        return sum(b[i]*v for i,v in y)<0 and all(sum(a[i][j]*v for i,v in y)>=0 for j in range(len(a[0])))
    except (ValueError,TypeError,ZeroDivisionError,IndexError):return False


def farkas(a,b,base,k):
    # A^T y>=0, y>=0, sum y=1. Minimize b^T y.
    arr=np.asarray(a,dtype=float)
    r=linprog(b,A_ub=-arr.T,b_ub=np.zeros(k),A_eq=np.ones((1,len(b))),b_eq=[1],bounds=(0,None),method='highs')
    if not r.success or r.fun>=-1e-10:return None
    for den in (10**5,10**8,10**12):
        y=[max(Q(0),Q(float(v)).limit_denominator(den)) for v in r.x]
        # Exact repair using the original upper bound rows (+unit vector).
        for j in range(k):
            deficit=-sum(y[i]*a[i][j] for i in range(len(y)) if y[i] and a[i][j])
            if deficit>0:y[base+j]+=deficit
        weights=[[i,str(v)] for i,v in enumerate(y) if v]
        if verify_leaf(a,b,weights):return weights
    return None


def branch_row(k,j,cut,upper):
    a=[0]*k;a[j]=1 if upper else -1
    return a,cut if upper else -cut-1


def prove(n,m,node_limit=10000,seconds=30):
    ds,root_a,root_b,hi,base=initial(n,m);k=len(hi);h=len(ds);start=time.monotonic();nodes=0;leaves=0
    def rec(a,b):
        nonlocal nodes,leaves
        if nodes>=node_limit or time.monotonic()-start>=seconds:return None
        nodes+=1
        r=linprog(np.zeros(k),A_ub=csr_matrix(a),b_ub=b,bounds=(0,None),method='highs',options={'time_limit':max(.01,seconds-(time.monotonic()-start))})
        if r.status==2:
            cert=farkas(a,b,base,k)
            if cert is None:return None
            leaves+=1;return {'farkas':cert}
        if not r.success:return None
        x=r.x
        # Branch on the positive-difference indicator of the largest conflicting
        # Fourier energy first, rather than branching arbitrarily on counts.
        choices=[]
        for s in range(2):
            for i,d in enumerate(ds):
                j=(2+s)*h+i
                if 1e-7<x[j]<1-1e-7:
                    E=m*totient(d)+sum(2*x[(1-s)*h+t]*ramanujan(d,n//e) for t,e in enumerate(ds))
                    score=x[s*h+i]*max(E,0)/(m*m*totient(d))
                    choices.append((score,j,0))
        if choices:_,j,cut=max(choices)
        else:
            frac=[(min(v-math.floor(v),math.ceil(v)-v),j,math.floor(v)) for j,v in enumerate(x) if abs(v-round(v))>1e-7]
            if not frac:
                ints=[int(round(v)) for v in x]
                if exact_valid(a,b,hi,ints):return {'feasible':ints}
                return None
            _,j,cut=max(frac)
        l,bl=branch_row(k,j,cut,True);r,br=branch_row(k,j,cut,False)
        left=rec(a+[l],b+[bl])
        if left is None or 'feasible' in left:return left
        right=rec(a+[r],b+[br])
        if right is None or 'feasible' in right:return right
        return {'j':j,'cut':cut,'le':left,'gt':right}
    tree=rec(root_a,root_b);out={'n':n,'m':m,'nodes':nodes,'leaves':leaves,'seconds':round(time.monotonic()-start,3)}
    if tree is None:out['state']='unknown'
    elif 'feasible' in tree:out.update(state='relaxation_feasible',histogram=tree['feasible'])
    else:
        out.update(state='certified_infeasible',proof=tree)
        assert verify(out)
    return out


def verify(report):
    try:
        n,m=report['n'],report['m'];ds,a,b,hi,base=initial(n,m);k=len(hi)
        def rec(node,a,b):
            if 'farkas' in node:return verify_leaf(a,b,node['farkas'])
            j,cut=node['j'],node['cut']
            if type(j)!=int or type(cut)!=int or not 0<=j<k:return False
            l,bl=branch_row(k,j,cut,True);r,br=branch_row(k,j,cut,False)
            return rec(node['le'],a+[l],b+[bl]) and rec(node['gt'],a+[r],b+[br])
        return report['state']=='certified_infeasible' and rec(report['proof'],a,b)
    except (KeyError,TypeError,ValueError,IndexError,RecursionError):return False


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--orders',nargs='+',type=int,default=[60,120]);p.add_argument('--size',type=int);p.add_argument('--seconds',type=float,default=15);p.add_argument('--nodes',type=int,default=10000);p.add_argument('--output',type=Path,default=Path('coupled-proofs.json'));p.add_argument('--verify',type=Path);args=p.parse_args()
    if args.verify:
        rr=json.loads(args.verify.read_text());rr=rr if isinstance(rr,list) else [rr];cert=[r for r in rr if r['state']=='certified_infeasible'];assert all(verify(r) for r in cert);print('Verified',len(cert),'exact exclusion certificates');raise SystemExit
    res=[]
    for n in args.orders:
        for m in ([args.size] if args.size else range(2,n)):
            if n%m and not reasons(n,m):
                r=prove(n,m,args.nodes,args.seconds);res.append(r);print({k:v for k,v in r.items() if k not in ('proof','histogram')},flush=True)
                args.output.write_text(json.dumps(res,separators=(',',':'))+'\n')
