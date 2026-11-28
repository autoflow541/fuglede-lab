import itertools,json,math,subprocess,unittest
from pathlib import Path
from general_support_proof import route,supports,admissible,complement,name,check
from coupled_proof import initial,prove
from verify_coupled_certificates import constraints,verify
from test_coupled_sieve import vector

ROOT=Path(__file__).resolve().parents[1]
class GeneralSupportTests(unittest.TestCase):
    def test_quotient_order_formula(self):
        for n,h in [(180,36),(252,36),(300,100),(36,12)]:
            for t in range(1,n):
                e=n//math.gcd(n,t)
                self.assertEqual(h//math.gcd(h,t),e//math.gcd(e,n//h))
    def test_constraint_agreement(self):
        for n,p in [(180,5),(252,7)]:
            for m in (d for d in range(1,n+1) if n%d==0):
                r=route(n,m,p)
                if not r:continue
                mode,h,_=r
                for z in list(supports(n,m,mode,h))[-4:]:
                    if not z:continue
                    case=name(mode,h,z);_,a,b,_,_=initial(n,m,case)
                    self.assertEqual((a,b),constraints(n,m,case))
    def test_independent_certificate(self):
        r=prove(252,2,1000,10,'quotient_support:36:2,4')
        self.assertEqual(r['state'],'certified_infeasible');self.assertTrue(verify(r))

if __name__=='__main__':unittest.main()
