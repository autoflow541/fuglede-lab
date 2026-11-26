"""Certified rational Delsarte bounds for entire cyclic spectral cardinalities.

SciPy proposes dual multipliers; only exact rational inequalities can exclude.
Enumerates maximal admissible prime-power zero-order signatures; mixed orders
are relaxed using Lam-Leung's necessary weight condition. No random sampling.
"""
from __future__ import annotations
import argparse,itertools,json,math,time
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from scipy.optimize import linprog
from screen import factors,totient
from nondivisor_search import vp
from analytic_sieve import semigroup,reasons

@lru_cache(None)
def divisors(n):return tuple(d for d in range(1,n+1) if n%d==0)

@lru_cache(None)
def ramanujan(d,k):
    h=d//math.gcd(d,k);ps=factors(h)
    return 0 if any(h%(p*p)==0 for p in ps) else (-1)**len(ps)*totient(d)//totient(h)


def signatures(n,m):
    ds=divisors(n)[1:];ps=factors(n)
    allowed=[d for d in ds if all(semigroup(tuple(factors(d)),n)[w] for w in (m,n-m))]
    mixed=[d for d in allowed if len(factors(d))>1]
    choices=[]
    for p in ps:
        powers=[d for d in allowed if factors(d)==[p]]
        choices.append(tuple(itertools.combinations(powers,min(len(powers),vp(m,p)))))
    for combo in itertools.product(*choices):yield tuple(sorted(mixed+[d for group in combo for d in group]))


def certificate(n,allowed):
    # For an m-clique, radial average of its difference autocorrelation is 1 at
    # zero, nonnegative elsewhere and positive definite. Its sum equals m.
    # All character Fourier transforms are nonnegative: -R*x <= 1.
    es=divisors(n)[1:];a=[[-ramanujan(d,n//e) for d in allowed] for e in es]
    c=[totient(d) for d in allowed]
    if not c:return Fraction(1),[]
    opt=linprog([-v for v in c],A_ub=a,b_ub=[1]*len(es),bounds=(0,None),method='highs')
    if not opt.success:return None,[]
    y=[max(Fraction(0),Fraction(float(-v)).limit_denominator(100000)) for v in opt.ineqlin.marginals]
    # Repair numerical rounding using the exact character-sum identity
    # sum_(e>1) phi(e)*(-R_ed) = phi(d).
    delta=max([Fraction(0)]+[(c[j]-sum(y[i]*a[i][j] for i in range(len(es))))/c[j] for j in range(len(c))])
    y=[v+delta*totient(e) for e,v in zip(es,y)]
    assert all(v>=0 for v in y)
    assert all(sum(y[i]*a[i][j] for i in range(len(es)))>=c[j] for j in range(len(c)))
    return 1+sum(y),[[e,str(v)] for e,v in zip(es,y) if v]


def verify_certificate(n,allowed,bound,weights):
    y={e:Fraction(v) for e,v in weights};es=divisors(n)[1:]
    return all(e in es and v>=0 for e,v in y.items()) and Fraction(bound)==1+sum(y.values()) and all(sum(-ramanujan(d,n//e)*v for e,v in y.items())>=totient(d) for d in allowed)


def run(orders):
    start=time.monotonic();out=[]
    for n in orders:
        info={'n':n,'analytic_excluded':0,'delsarte_excluded':[],'remaining':[],'signature_relaxations':0};out.append(info)
        for m in range(2,n):
            if n%m==0:continue
            if reasons(n,m):info['analytic_excluded']+=1;continue
            certs=[];survivor=None
            for allowed in signatures(n,m):
                info['signature_relaxations']+=1
                ub,cert=certificate(n,allowed)
                if ub is None or ub>=m:
                    survivor={'m':m,'relaxation_upper_bound':str(ub),'example_allowed_orders':allowed};break
                assert verify_certificate(n,allowed,ub,cert)
                certs.append({'allowed_orders':allowed,'upper_bound':str(ub),'dual_weights':cert})
            if survivor is None:info['delsarte_excluded'].append({'m':m,'certificates':certs})
            else:info['remaining'].append(survivor)
        print(n,'analytic',info['analytic_excluded'],'Delsarte',len(info['delsarte_excluded']),'remaining',len(info['remaining']),'LPs',info['signature_relaxations'],flush=True)
    return {'orders':out,'elapsed_seconds':round(time.monotonic()-start,3),'note':'Exclusions have exact rational dual certificates. Survivors are relaxations, not spectral witnesses.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--orders',nargs='+',type=int,default=[720,1260,1680,2520]);p.add_argument('--output',type=Path,default=Path('delsarte-sieve-results.json'));a=p.parse_args();r=run(a.orders);a.output.write_text(json.dumps(r,separators=(',',':'))+'\n')
