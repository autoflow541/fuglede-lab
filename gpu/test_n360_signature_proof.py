import itertools,math,random,unittest
from collections import Counter
from n360_signature_proof import maximal_bad,case_name,SIZES,verify_delsarte,delsarte_cases
from verify_coupled_certificates import divs,primes,exponent,reachable,c,phi,constraints,layer_split_rows
from coupled_proof import initial
from multiorder_search import Signatures64
from rank_profiles import joint_points,compositions,inequalities,conditioned_points

class SignatureProofTests(unittest.TestCase):
    def test_small_exhaustive_coverage(self):
        for n in (6,12,18,24,30,36,60,72):
            for m in divs(n)[1:]:
                ds=[d for d in divs(n)[1:] if reachable(d,m) and reachable(d,n-m)]
                cases=list(map(set,maximal_bad(n,m)))
                for bits in range(1<<len(ds)):
                    z={d for j,d in enumerate(ds) if bits>>j&1}
                    ps=primes(n);prim=[tuple(d for d in z if primes(d)==(p,)) for p in ps]
                    if any(len(t)>exponent(m,p) for p,t in zip(ps,prim)):continue
                    good=(math.prod(p**len(t) for p,t in zip(ps,prim))==m and
                          all(math.prod(a) in z for a in itertools.product(*[(1,*t) for t in prim]) if math.prod(a)>1))
                    self.assertEqual(not good,any(z<=s for s in cases),(n,m,z))
    def test_norm_energy_gap(self):
        rng=random.Random(39);n=360;sig=Signatures64('cpu',n)
        for m in SIZES:
            sets=[rng.sample(range(n),m) for _ in range(12)]
            for a,key in zip(sets,sig.cpu(sets)):
                z=set(sig.orders(key));h=Counter(n//math.gcd(n,x-y) for x,y in itertools.combinations(a,2))
                for d in divs(n)[1:]:
                    energy=m*phi(d)+2*sum(v*c(d,n//e) for e,v in h.items())
                    self.assertEqual(energy==0,d in z)
                    self.assertTrue(energy==0 or energy>=phi(d))
    def test_exact_joint_profiles_against_naive(self):
        for m in (4,6):
            for p,e in ((2,3),(3,2)):
                layers=[]
                for a in compositions(m,p**(e-1)):
                    v=[tuple(sum(a[i::p**r]) for i in range(p**r)) for r in range(1,e)]
                    if max(v[0])==m:continue
                    layers.append(v)
                expected=set()
                for a,b in itertools.product(layers,repeat=2):
                    if all(x*y%m==0 for r in range(1,e) for t in range(1,e-r+1) for x in a[r-1] for y in b[t-1]):
                        expected.add(tuple(sum(math.comb(x,2) for x in v) for v in a+b))
                self.assertEqual(expected,set(joint_points(m,p,e,True)))
    def test_matrices(self):
        for m in SIZES:
            z=maximal_bad(360,m)[0]
            for primitive,ranked in ((False,False),(True,False),(False,True)):
                case=case_name(z,primitive,ranked);_,a,b,_,_=initial(360,m,case)
                self.assertEqual((a,b),constraints(360,m,case))
    def test_conditioned_profiles(self):
        for m in (10,15,20,30,60):
            for z in maximal_bad(360,m):
                for p,e in ((2,3),(3,2)):
                    pts=joint_points(m,p,e,True)
                    got=set(conditioned_points(m,p,e,z))
                    expected=set()
                    for q in pts:
                        counts=(math.comb(m,2),*q[:e-1]);energy=[p**r*(m+2*counts[r])-p**(r-1)*(m+2*counts[r-1]) for r in range(1,e)]
                        if all(p**r in z or energy[r-1]>0 for r in range(1,e)):expected.add(q)
                    self.assertEqual(got,expected)
                case=case_name(z,conditioned=True);_,a,b,_,_=initial(360,m,case)
                self.assertEqual((a,b),constraints(360,m,case))
    def test_layer_split(self):
        case=case_name(maximal_bad(360,20)[0],ranked=True)
        a,lo,b,hi=layer_split_rows(360,20,case,[2,0,1,90,94]);self.assertEqual((lo,hi),(90,-94));self.assertEqual(a,[-v for v in b])
        with self.assertRaises(ValueError):layer_split_rows(360,20,case,[2,0,1,90,106])
        with self.assertRaises(ValueError):layer_split_rows(360,20,case_name(maximal_bad(360,20)[0]),[2,0,1,90,94])
    def test_delsarte(self):
        r=delsarte_cases();self.assertEqual(len(r),6);self.assertTrue(all(verify_delsarte(x) for x in r))

if __name__=='__main__':unittest.main()
