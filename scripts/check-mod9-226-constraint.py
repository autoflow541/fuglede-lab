import itertools, numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from functools import lru_cache
def pmul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]+=x*y
    return r
def pdiv(a,b):  # exact division, coeff lists low->high, b monic
    a=a[:]; q=[0]*(len(a)-len(b)+1)
    for i in range(len(q)-1,-1,-1):
        c=a[i+len(b)-1]; q[i]=c
        for j,y in enumerate(b): a[i+j]-=c*y
    assert not any(a); return q
@lru_cache(None)
def cyclo(d):
    p=[-1]+[0]*(d-1)+[1]
    for e in range(1,d):
        if d%e==0: p=pdiv(p,list(cyclo(e)))
    return tuple(p)
def red_matrix(n,d):
    P=list(cyclo(d)); deg=len(P)-1
    M=np.zeros((deg,n),dtype=int)
    for s in range(n):
        v=[0]*(s+1); v[s]=1
        for i in range(s,deg-1,-1):
            c=v[i]
            if c:
                for j,y in enumerate(P): v[i-deg+j]-=c*y
        for k in range(min(deg,len(v))): M[k,s]=v[k]
    return M
def feasible(n,zeros,triple,cls=0,m=30):
    rows=[red_matrix(n,d) for d in zeros]
    A=np.vstack(rows)
    cons=[LinearConstraint(A,0,0)]
    cons.append(LinearConstraint(np.ones((1,n)),m,m))
    # mod-9 counts of class cls: residues 9-classes r = cls, cls+3, cls+6 (mod 9)
    for k,t in zip((0,3,6),triple):
        r=(cls+k)%9
        row=np.array([[1 if s%9==r else 0 for s in range(n)]])
        cons.append(LinearConstraint(row,t,t))
    res=milp(np.zeros(n),constraints=cons,integrality=np.ones(n),bounds=Bounds(0,m))
    return res.status==0
for n,extra in ((36,36),(72,72)):
    zeros=[3,18,extra]
    ok=[]
    for t in itertools.product(range(0,11),repeat=3):
        if sum(t)!=10: continue
        for cls in (0,1,2):
            if feasible(n,zeros,t,cls): ok.append((cls,t))
    perms={(2,2,6),(2,6,2),(6,2,2)}
    print('support {3,18,%d}: feasible triples (class,triple):'%extra, sorted(set(t for c,t in ok)), 'all-perm-of-(2,2,6):',set(t for c,t in ok)<=perms)
