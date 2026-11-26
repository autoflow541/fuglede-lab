import sys
sys.path.insert(0,'gpu')
from analytic_sieve import reasons
from screen import factors
from nondivisor_search import vp
def fac(n):
    return {p:vp(n,p) for p in factors(n)}
def known(n):
    f=fac(n); e=sorted(f.values(),reverse=True); k=len(f)
    if sum(e)<=4: return True
    if k<=1: return True
    if k==2 and e[1]<=2: return True        # p^a q^2 (KMSV)
    if k==3 and e[1]==1 and e[2]==1: return True  # p^n q r (Zhang)
    if all(x==1 for x in e): return True    # squarefree (Tan-Zhang, UNVERIFIED)
    return False
def remaining(n):
    return [m for m in range(2,n) if n%m and not reasons(n,m)]
def tz_reduce(n,m):
    # Tan-Zhang Thm 2.3: odd prime P exactly dividing N, P not | m -> drop P
    ch=True
    while ch:
        ch=False
        for p,e in fac(n).items():
            if p>2 and e==1 and m%p: n//=p; ch=True; break
    return n
for n in [180,420,720,1260,1680,2520]:
    r=remaining(n)
    r2=[]
    for m in r:
        n2=tz_reduce(n,m)
        if n2<m: continue
        if known(n2) and n2%m: continue   # reduced group Fuglede-known => spectral implies m|n2
        if n2!=n and not reasons(n2,m)==[] and reasons(n2,m): continue
        r2.append(m)
    print(n,fac(n),'sieve-remaining',len(r),'after TZ+known',len(r2))
    print('  sieve:',r if len(r)<=70 else r[:70])
    print('  after:',r2)
