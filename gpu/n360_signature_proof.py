"""Exhaustive maximal bad Fourier signatures for the five open N=360 sizes.

Every admissible signature failing T1 or T2 lies inside one of the cases.
The producer uses LP search; only independently verified rational certificates
count as exclusions. Primitive-only cases need a separate descent argument.
"""
import argparse,collections,gzip,itertools,json,math,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from verify_coupled_certificates import divs,primes,exponent,reachable,verify,read,c,phi
from fractions import Fraction

N=360; SIZES=(10,15,20,30,60)

def maximal_bad(n,m):
    ps=primes(n)
    allowed={d for d in divs(n)[1:] if reachable(d,m) and reachable(d,n-m)}
    powers={p:sorted(d for d in allowed if primes(d)==(p,)) for p in ps}
    composite={d for d in allowed if len(primes(d))>1}
    choices=[list(itertools.chain.from_iterable(itertools.combinations(powers[p],k)
             for k in range(min(len(powers[p]),exponent(m,p))+1))) for p in ps]
    raw=set()
    for primary in itertools.product(*choices):
        base=frozenset(composite|set(itertools.chain.from_iterable(primary)))
        if math.prod(p**len(t) for p,t in zip(ps,primary))!=m:
            raw.add(base);continue
        for c in itertools.product(*[(1,*t) for t in primary]):
            if sum(x!=1 for x in c)>1:raw.add(base-{math.prod(c)})
    return sorted(tuple(sorted(s)) for s in raw if not any(s<t for t in raw))

def case_name(z,primitive=False,ranked=False,conditioned=False):return ('conditioned' if conditioned else 'ranked' if ranked else 'primitive' if primitive else 'bounded')+'_bad_signature:360:'+','.join(map(str,z))

def worker(task):
    m,case,seconds,profile_branch=task
    from coupled_proof import prove
    r=prove(N,m,100000,seconds,case,profile_branch=profile_branch)
    if r['state']=='certified_infeasible':assert verify(r)
    return r

def verify_delsarte(r):
    # For a radial normalized autocorrelation x, -R*x<=1; a
    # nonnegative dual gives 1+sum(y) as the clique cardinality bound.
    try:
        n,m=r['n'],r['m'];z=tuple(r['signature']);pairs=r['weights'];y={e:Fraction(v) for e,v in pairs}
        return (n==N and m in SIZES and z in maximal_bad(n,m) and r['case']==case_name(z) and
                len(y)==len(pairs) and all(e in divs(n)[1:] and v>=0 for e,v in y.items()) and
                1+sum(y.values())==Fraction(r['bound'])<m and
                all(sum(-c(d,n//e)*v for e,v in y.items())>=phi(d) for d in z))
    except (KeyError,ValueError,TypeError,ZeroDivisionError):return False

def delsarte_cases():
    from delsarte_sieve import certificate
    out=[]
    for m in SIZES:
        for z in maximal_bad(N,m):
            bound,weights=certificate(N,z)
            if bound is not None and bound<m:
                r={'n':N,'m':m,'case':case_name(z),'signature':z,'state':'delsarte_excluded','bound':str(bound),'weights':weights}
                assert verify_delsarte(r);out.append(r)
    return out

def summarize(results):
    states=[r['state'] for r in results]
    checked={(r['m'],r['case']) for r in results if r['n']==N and ((r['state']=='certified_infeasible' and verify(r)) or (r['state']=='delsarte_excluded' and verify_delsarte(r)))}
    rows={}
    for m in SIZES:
        masks=maximal_bad(N,m);full=sum((m,case_name(z)) in checked for z in masks)
        prim=sum((m,case_name(z,True)) in checked or (m,case_name(z,ranked=True)) in checked or (m,case_name(z,conditioned=True)) in checked or (m,case_name(z)) in checked for z in masks)
        rows[str(m)]={'maximal_bad_signatures':len(masks),'unconditional_exclusions':full,'primitive_exclusions_including_unconditional':prim,'unconditional_unresolved':len(masks)-full,'primitive_unresolved':len(masks)-prim}
    return {'n':N,'coverage':rows,'attempt_states':dict(collections.Counter(states)), 'all_five_unconditionally_complete':all(not v['unconditional_unresolved'] for v in rows.values()),'all_five_primitive_complete':all(not v['primitive_unresolved'] for v in rows.values())}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--seconds',type=float,default=8);p.add_argument('--workers',type=int,default=6);p.add_argument('--output',type=Path,required=True);p.add_argument('--primitive',action='store_true');p.add_argument('--ranked',action='store_true');p.add_argument('--profile-branch',action='store_true');p.add_argument('--conditioned',action='store_true');p.add_argument('--delsarte',action='store_true');p.add_argument('--verify',action='store_true');p.add_argument('--sizes',nargs='+',type=int,default=list(SIZES));a=p.parse_args()
    old=read(a.output) if a.output.exists() else []
    if a.verify:print(json.dumps(summarize(old),indent=2));raise SystemExit
    if a.delsarte:
        with a.output.open('a',encoding='utf8') as f:
            for r in delsarte_cases():f.write(json.dumps(r,separators=(',',':'))+'\n');old.append(r)
    done={(r['m'],r['case']) for r in old if (r['state']=='certified_infeasible' and verify(r)) or (r['state']=='delsarte_excluded' and verify_delsarte(r))}
    jobs=[(m,case_name(z,a.primitive,a.ranked,a.conditioned),a.seconds,a.profile_branch) for m in a.sizes for z in maximal_bad(N,m) if (m,case_name(z,a.primitive,a.ranked,a.conditioned)) not in done and (m,case_name(z)) not in done and not ((a.ranked or a.conditioned) and (m,case_name(z,True)) in done) and not (a.conditioned and (m,case_name(z,ranked=True)) in done)]
    print('Cases to test:',len(jobs),flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool,a.output.open('a',encoding='utf8') as f:
        for future in as_completed([pool.submit(worker,t) for t in jobs]):
            r=future.result();f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();old.append(r);print(r['m'],r['state'],r['nodes'],r['seconds'],flush=True)
    print(json.dumps(summarize(old),indent=2),flush=True)
