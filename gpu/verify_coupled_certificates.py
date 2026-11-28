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

def constraints(n,m,case=None):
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
    if case is None:row([(j,-j) for j in range(h)]+[(h+j,j) for j in range(h)],0)
    elif n==180 and ((case=='unbalanced_5' and m in (5,10,15,30)) or (case=='mixed_primary_layers' and m in (10,15)) or (isinstance(case,str) and case.startswith('bad_layer_support:') and m in (10,15,30)) or (isinstance(case,str) and case.startswith('projected_bad_support:') and m in (2,3,4,6,9,12,18))):row([],0)
    elif isinstance(case,str) and case.startswith(('direct_support:','quotient_support:','bounded_direct_support:','bounded_quotient_support:','primitive_direct_support:','primitive_quotient_support:','bounded_bad_signature:','primitive_bad_signature:','ranked_bad_signature:','conditioned_bad_signature:','ranked_direct_support:','ranked_unbalanced_5:','ranked_balanced_support:','rankone_direct_support:','rankone_unbalanced_5:','rankone_balanced_support:')):row([],0)
    else:raise ValueError('Unrecognized proof case')
    for i,v in enumerate(bounds):row([(i,1)],v)
    if case=='unbalanced_5':
        # On an unbalanced size-m set, ordered Fourier energy at order 5 is
        # five times the (positive, at least 2) integer sum of squared deviations.
        row([(j,-2*c(5,n//d)) for j,d in enumerate(ds)],4*m-10)
    elif case=='mixed_primary_layers':
        for s in range(2):row([(s*h+j,2*c(5,n//d)) for j,d in enumerate(ds)],-4*m)
        p=m//5
        for j in (1,2):row([(i,-1) for i,d in enumerate(ds) if 36%d==0 and exponent(d,p)==j],-1)
    elif isinstance(case,str) and case.startswith('bad_layer_support:'):
        for s in range(2):row([(s*h+j,2*c(5,n//d)) for j,d in enumerate(ds)],-4*m)
        z=tuple(map(int,case.split(':',1)[1].split(',')))
        if not z or z!=tuple(sorted(set(z))) or any(d<2 or 36%d for d in z):raise ValueError('Invalid bad support')
        for d in z:row([(2*h+ds.index(d),-1)],-1)
    elif isinstance(case,str) and case.startswith('projected_bad_support:'):
        z=tuple(map(int,case.split(':',1)[1].split(',')))
        if not z or z!=tuple(sorted(set(z))) or any(d<2 or 36%d for d in z):raise ValueError('Invalid projected support')
        for d in z:row([(2*h+ds.index(d),-1),(2*h+ds.index(5*d),-1)],-1)
    elif isinstance(case,str) and case.startswith(('direct_support:','quotient_support:','bounded_direct_support:','bounded_quotient_support:','primitive_direct_support:','primitive_quotient_support:','bounded_bad_signature:','primitive_bad_signature:','ranked_bad_signature:','conditioned_bad_signature:','ranked_direct_support:','ranked_unbalanced_5:','ranked_balanced_support:','rankone_direct_support:','rankone_unbalanced_5:','rankone_balanced_support:')):
        mode,raw_h,raw_z=case.split(':');conditioned=mode.startswith('conditioned_');rankone=mode.startswith('rankone_');ranked=mode.startswith('ranked_') or conditioned or rankone;primitive=mode.startswith('primitive_') or ranked;bounded=mode.startswith('bounded_') or primitive;mode=mode.removeprefix('bounded_').removeprefix('primitive_').removeprefix('ranked_').removeprefix('conditioned_').removeprefix('rankone_');group=int(raw_h);z=tuple(map(int,raw_z.split(',')))
        if group<2 or n%group or not z or z!=tuple(sorted(set(z))) or any(d<2 or group%d for d in z):raise ValueError('Invalid support')
        if mode=='bad_signature':
            if group!=n:raise ValueError('Signature must use the full group')
            for i,d in enumerate(ds):
                if d not in z:
                    row([(3*h+i,1)],0)
                    row([(j,-2*c(d,n//e)) for j,e in enumerate(ds)],(m-1)*phi(d))
        elif mode=='unbalanced_5':
            if n!=360 or group!=n or z!=(5,) or m%5:raise ValueError('Invalid balance case')
            row([(j,-2*c(5,n//d)) for j,d in enumerate(ds)],4*m-10)
        else:
            if mode=='balanced_support':
                if n!=360 or group!=72 or m%5:raise ValueError('Invalid balanced support')
                for side in (0,1):row([(side*h+j,2*c(5,n//d)) for j,d in enumerate(ds)],-4*m)
            for d in z:
                row([(2*h+i,-1) for i,e in enumerate(ds) if (mode in ('direct_support','balanced_support') and e==d) or (mode=='quotient_support' and e//math.gcd(e,n//group)==d)],-1)
        if bounded:
            for d in ds:
                capacity=min([m,d]+[d//(p**max(0,exponent(d,p)-exponent(m,p))) for p in primes(d)])
                q,r=divmod(m,capacity);upper=q*math.comb(capacity,2)+math.comb(r,2)
                if upper>=math.comb(m,2):continue
                for s in range(2):row([(s*h+i,1) for i,e in enumerate(ds) if d%e==0],upper)
            def min_pairs(q,step):
                a,r=divmod(m//step,q)
                return (q-r)*math.comb(a*step,2)+r*math.comb((a+1)*step,2)
            if primitive:
                for p in primes(n):
                    for s in range(2):row([((2+s)*h+i,-1) for i,d in enumerate(ds) if exponent(d,p)==exponent(n,p)],-1)
            md=[d for d in divs(m) if not primitive or 1<d<m]
            for p in primes(n):
                e=exponent(n,p)
                for r in range(1,e):
                    for t in range(1,e-r+1):
                        if primitive and not md:row([],-1);continue
                        lower=[(min_pairs(p**r,d),min_pairs(p**t,m//d)) for d in md]
                        if primitive:
                            weights=tuple((u,v) for u in range(-3,4) for v in range(-3,4) if (u or v) and math.gcd(abs(u),abs(v))==1)
                            def upper(step):return math.comb(m-step,2)+math.comb(step,2)
                        else:weights=((1,1),(1,2),(2,1),(1,3),(3,1),(1,4),(4,1))
                        for u,v in weights:
                            if primitive:low=min(u*(min_pairs(p**r,d) if u>=0 else upper(d))+v*(min_pairs(p**t,m//d) if v>=0 else upper(m//d)) for d in md)
                            else:
                                low=min(u*x+v*y for x,y in lower)
                                if low<=u*min_pairs(p**r,1)+v*min_pairs(p**t,1):continue
                            row([(i,-u) for i,d in enumerate(ds) if (n//p**r)%d==0]+[(h+i,-v) for i,d in enumerate(ds) if (n//p**t)%d==0],-low)
        if ranked:
            if n!=360 or m not in (10,15,20,30,60):raise ValueError('Rank profiles only configured for N360')
            from rank_profiles import inequalities,conditioned_inequalities
            for p,e,w,low in (conditioned_inequalities(m,z) if conditioned else inequalities(m)):
                row([(s*h+j,-w[s*(e-1)+r-1]) for s in (0,1) for r in range(1,e) for j,d in enumerate(ds) if (n//p**r)%d==0],-low)
        if rankone:
            if (n,m)!=(360,30):raise ValueError('Rank-one model is configured for N360,m30')
            from rankone_bounds import inequalities as rankone_inequalities
            for side,w,low in rankone_inequalities():
                row([(s*h+j,-coef) for s,r,coef in ((0,2,w[0]),(0,4,w[1]),(1,2,w[2]),(1,4,w[3]),(side,6,w[4]),(side,10,w[4])) for j,d in enumerate(ds) if (n//r)%d==0],-low)
    return A,B

def layer_split_rows(n,m,case,split):
    if n!=360 or not isinstance(case,str) or not case.startswith(('ranked_bad_signature:','conditioned_bad_signature:','ranked_direct_support:','ranked_unbalanced_5:','ranked_balanced_support:','rankone_direct_support:','rankone_unbalanced_5:','rankone_balanced_support:')):raise ValueError('Invalid layer split case')
    if len(split)!=5 or any(type(x)!=int for x in split):raise ValueError('Invalid layer split fields')
    p,side,depth,lo,hi=split;e=exponent(n,p) if p in (2,3) else 0
    if side not in (0,1) or not 1<=depth<e or lo>=hi:raise ValueError('Invalid split bounds')
    from rank_profiles import joint_points,conditioned_points
    pts=conditioned_points(m,p,e,tuple(map(int,case.split(':')[2].split(',')))) if case.startswith('conditioned_') else joint_points(m,p,e,True)
    values={q[side*(e-1)+depth-1] for q in pts}
    if lo not in values or hi not in values or any(lo<v<hi for v in values):raise ValueError('Split excludes possible profile')
    ds=divs(n)[1:];h=len(ds);row=[0]*(4*h)
    for j,d in enumerate(ds):
        if (n//p**depth)%d==0:row[side*h+j]=1
    return row,lo,[-v for v in row],-hi

def verify(r):
    try:
        if r['state']!='certified_infeasible':return False
        A,B=constraints(r['n'],r['m'],r.get('case'));k=len(A[0])
        def walk(t):
            if 'farkas' in t:
                weights=[(i,Fraction(w)) for i,w in t['farkas']]
                if any(type(i)!=int or i<0 or i>=len(B) or w<=0 for i,w in weights):return False
                if len({i for i,w in weights})!=len(weights):return False
                # Clearing denominators by a positive common multiple preserves
                # both Farkas inequalities exactly and avoids Fraction additions.
                den=math.lcm(*(w.denominator for i,w in weights))
                ys=[(i,w.numerator*(den//w.denominator)) for i,w in weights]
                return sum(B[i]*w for i,w in ys)<0 and all(sum(A[i][j]*w for i,w in ys)>=0 for j in range(k))
            if 'layer_split' in t:
                a,lo,b,hi=layer_split_rows(r['n'],r['m'],r.get('case'),t['layer_split'])
                A.append(a);B.append(lo);ok=walk(t['le']);A.pop();B.pop()
                if not ok:return False
                A.append(b);B.append(hi);ok=walk(t['gt']);A.pop();B.pop()
                return ok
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
