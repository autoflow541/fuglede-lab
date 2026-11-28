"""Generate and verify a finite coverage table for the N=180 tiling proof.

Only the explicit complement witnesses or exact exclusion certificates are
trusted. The generator's graph-search decisions need not be trusted.
"""
import argparse,itertools,json,math
from pathlib import Path
from verify_coupled_certificates import divs,primes,reachable,exponent,verify,read

LAYER=(10,15,30)
PROJECTED=(2,3,4,6,9,12,18)
DS=divs(36)[1:]

def masks(m,mode):
    for bits in range(1<<len(DS)):
        z=tuple(d for i,d in enumerate(DS) if (bits>>i)&1)
        if mode=='layer':
            if not all(reachable(d,m) and reachable(d,180-m) for d in z):continue
            if any(sum(primes(d)==(p,) for d in z)>exponent(m,p) for p in (2,3)):continue
        else:
            if not all(any(reachable(e,m) and reachable(e,180-m) for e in (d,5*d)) for d in z):continue
        yield z

def complement(z,target):
    adj=[sum(1<<b for b in range(36) if b!=a and 36//math.gcd(36,a-b) not in z) for a in range(36)]
    def walk(c,k):
        if not k:return []
        while c.bit_count()>=k:
            b=c&-c;c-=b;j=b.bit_length()-1
            tail=walk(c&adj[j],k-1)
            if tail is not None:return [j]+tail
        return None
    r=walk(adj[0],target-1)
    return None if r is None else [0]+r

def name(mode,z):return ('bad_layer_support:' if mode=='layer' else 'projected_bad_support:')+','.join(map(str,z))

def certsets(results,check=True):
    out={}
    for r in results:
        if r['state']!='certified_infeasible':continue
        case=r.get('case','')
        if not case.startswith(('bad_layer_support:','projected_bad_support:')):continue
        assert r['n']==180
        if check:assert verify(r),('invalid certificate',r['m'],case)
        mode='layer' if case.startswith('bad_layer_support:') else 'projected'
        z=tuple(map(int,case.split(':')[1].split(',')))
        out.setdefault((mode,r['m']),[]).append(z)
    return out

def generate(results):
    cert=certsets(results,False);rows=[]
    for mode,sizes in [('layer',LAYER),('projected',PROJECTED)]:
        for m in sizes:
            target=(180 if mode=='layer' else 36)//m
            for z in masks(m,mode):
                hit=next((b for b in cert.get((mode,m),[]) if set(b)<=set(z)),None)
                if hit is not None:rows.append({'mode':mode,'m':m,'support':z,'excluded_by':hit});continue
                w=complement(set(z),target);r={'mode':mode,'m':m,'support':z}
                if w is not None:r['complement']=w
                else:r['unresolved']=True
                rows.append(r)
    return rows

def check(rows,results):
    cert=certsets(results);seen=set();unknown=[]
    expected={(mode,m,z) for mode,ss in [('layer',LAYER),('projected',PROJECTED)] for m in ss for z in masks(m,mode)}
    for r in rows:
        mode,m,z=r['mode'],r['m'],tuple(r['support']);key=(mode,m,z)
        assert key in expected and key not in seen, key;seen.add(key)
        if 'excluded_by' in r:
            b=tuple(r['excluded_by']);assert b in cert.get((mode,m),[]) and set(b)<=set(z),key
        elif 'complement' in r:
            w=r['complement'];target=(180 if mode=='layer' else 36)//m
            assert len(set(w))==len(w)==target and all(type(x)==int and 0<=x<36 for x in w),key
            assert all(36//math.gcd(36,a-b) not in z for a,b in itertools.combinations(w,2)),key
        else:
            assert r.get('unresolved') is True;unknown.append(key)
    assert seen==expected,('missing coverage',len(expected-seen))
    return {'cases':len(rows),'witnesses':sum('complement' in x for x in rows),'exclusions':sum('excluded_by' in x for x in rows),'unknown':unknown}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('certificates',type=Path);p.add_argument('coverage',type=Path);p.add_argument('--generate',action='store_true');a=p.parse_args()
    rr=read(a.certificates)
    if a.generate:a.coverage.write_text(json.dumps(generate(rr),separators=(',',':'))+'\n')
    print(json.dumps(check(json.loads(a.coverage.read_text()),rr),indent=2))
