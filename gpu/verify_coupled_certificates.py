"""Standalone certificate verifier. Uses only Python's standard library.

Reconstructs the complete mathematical relaxation independently of SciPy and
the producer, then checks every leaf with rational arithmetic. Accepts plain
JSON arrays, newline-delimited JSON or gzip-compressed versions.
"""
import argparse, gzip, json, math
from functools import lru_cache
from fractions import Fraction
from pathlib import Path

@lru_cache(None)
def divs(n):return tuple(i for i in range(1,n+1) if n%i==0)

@lru_cache(None)
def primes(n):return tuple(p for p in divs(n) if p>1 and len(divs(p))==2)

@lru_cache(None)
def phi(n):
    a=n
    for p in primes(n):a=a//p*(p-1)
    return a

@lru_cache(None)
def mobius(n):
    ps=primes(n)
    return 0 if any(n%(p*p)==0 for p in ps) else (-1)**len(ps)

@lru_cache(None)
def c(d,t):return sum(r*mobius(d//r) for r in divs(math.gcd(d,t)))

@lru_cache(None)
def reachable(n,m):
    if m<0:return False
    a=[True]+[False]*m
    for j in range(1,m+1):a[j]=any(j>=p and a[j-p] for p in primes(n))
    return a[m]

def exponent(m,p):
    v=0
    while m%p==0:m//=p;v+=1
    return v

def constraints(n,m):
    assert type(n)==type(m)==int and 2<=n and 1<=m<=n
    ds=divs(n)[1:];h=len(ds);k=4*h; q=math.comb(m,2)
    ub=[min(q,m*phi(d)//2) if reachable(d,m) and reachable(d,n-m) else 0 for d in ds]
    bounds=ub*2+[int(v>0) for v in ub]*2
    A=[];B=[]
    def row(terms,b):
        a=[0]*k
        for i,v in terms:a[i]+=v
        A.append(a);B.append(b)
    for s in range(2):
        off=s*h;indicator=(2+s)*h;other=(3-s)*h
        row([(off+j,1) for j in range(h)],q)
        row([(off+j,-1) for j in range(h)],-q)
        for j,d in enumerate(ds):
            row([(off+j,1),(indicator+j,-ub[j])],0)
            row([(off+j,-1),(indicator+j,1)],0)
            energy=[(off+i,2*c(d,n//e)) for i,e in enumerate(ds)]
            row([(i,-v) for i,v in energy],m*phi(d))
            row(energy+[(other+j,m*m*phi(d))],(m*m-m)*phi(d))
        for p in primes(n):
            row([(indicator+j,1) for j,d in enumerate(ds) if primes(d)==(p,)],exponent(m,p))
        for d in ds:
            cosets=n//d;a,r=divmod(m,cosets);lower=cosets*math.comb(a,2)+r*a
            if lower:row([(off+j,-1) for j,e in enumerate(ds) if d%e==0],-lower)
    row([(j,-j) for j in range(h)]+[(h+j,j) for j in range(h)],0)
    for i,v in enumerate(bounds):row([(i,1)],v)
    return A,B

def verify(r):
    try:
        if r['state']!='certified_infeasible':return False
        A,B=constraints(r['n'],r['m']);k=len(A[0])
        def walk(t):
            if 'farkas' in t:
                weights=[(i,Fraction(w)) for i,w in t['farkas']]
                if any(type(i)!=int or i<0 or i>=len(B) or w<=0 for i,w in weights):return False
                if len({i for i,w in weights})!=len(weights):return False
                return sum(B[i]*w for i,w in weights)<0 and all(sum(A[i][j]*w for i,w in weights)>=0 for j in range(k))
            j,cut=t['j'],t['cut']
            if type(j)!=int or type(cut)!=int or not 0<=j<k:return False
            a=[0]*k;a[j]=1;A.append(a);B.append(cut)
            ok=walk(t['le']);A.pop();B.pop()
            if not ok:return False
            a=[0]*k;a[j]=-1;A.append(a);B.append(-cut-1)
            ok=walk(t['gt']);A.pop();B.pop()
            return ok
        return walk(r['proof'])
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,AssertionError,RecursionError):return False

def read(path):
    s=(gzip.open(path,'rt',encoding='utf8').read() if path.suffix=='.gz' else path.read_text(encoding='utf8'))
    try:r=json.loads(s);return r if isinstance(r,list) else [r]
    except json.JSONDecodeError:return [json.loads(t) for t in s.splitlines() if t.strip()]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('files',type=Path,nargs='+');a=p.parse_args()
    n=0
    for path in a.files:
        for r in read(path):
            if r['state']=='certified_infeasible':
                if not verify(r):raise SystemExit(f"INVALID certificate for {r['n'],r['m']}")
                n+=1
    print('PASS:',n,'certificates checked with exact rational arithmetic')
