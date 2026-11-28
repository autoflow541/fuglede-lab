import itertools, math, sys
def primes(n): return [p for p in range(2,n+1) if n%p==0 and all(p%q for q in range(2,int(p**.5)+1))]
def reach(d,w):
    ps=primes(d); a=[True]+[False]*w
    for j in range(1,w+1): a[j]=any(j>=p and a[j-p] for p in ps)
    return a[w]
def vp(m,p):
    v=0
    while m%p==0: m//=p; v+=1
    return v
N=360; Z=72; ORD=[d for d in range(2,73) if 72%d==0]
def order(t): return Z//math.gcd(Z,t)
def has_clique(D,size):
    ok=[t for t in range(1,Z) if order(t) not in D]
    adj={v:{u for u in range(1,Z) if u!=v and ((u-v)%Z) in set(ok)} for v in range(1,Z)}
    cand=set(range(1,Z))&{t for t in ok}   # 0 in T0, neighbours of 0 are ok
    best=[False]
    def rec(cl,cands):
        if len(cl)+1>=size: best[0]=True; return True
        if len(cl)+1+len(cands)<size: return False
        for v in sorted(cands):
            if rec(cl+[v], cands & adj[v] & {u for u in cands if u>v}): return True
            cands=cands-{v}
            if len(cl)+1+len(cands)<size: return False
        return False
    return rec([],set(cand))
for m in (10,15,20,30,60):
    allowed=[d for d in ORD if reach(d,m) and reach(d,N-m)]
    perm=[]
    for r in range(len(allowed)+1):
        for D in itertools.combinations(allowed,r):
            ok=True
            for p in (2,3):
                if sum(1 for d in D if d==p**vp(d,p) and d>1 and d%p==0 and all(d%q for q in (2,3) if q!=p))>vp(m,p): ok=False
            if ok: perm.append(frozenset(D))
    bad=[D for D in perm if not has_clique(D,N//m)]
    minimal=[D for D in bad if not any(E<D for E in bad)]
    print(m,'allowed orders',allowed,'permitted supports',len(perm),'bad',len(bad),'minimal bad',len(minimal))
    for D in sorted(minimal,key=lambda s:(len(s),sorted(s))): print('   ',sorted(D))
