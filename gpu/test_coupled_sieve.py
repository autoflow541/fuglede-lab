import itertools,math,json,subprocess,unittest
from pathlib import Path
from collections import Counter
from coupled_sieve import model,exact_valid
from coupled_proof import prove,verify
from delsarte_sieve import divisors
ROOT=Path(__file__).resolve().parents[1]

def vector(n,A,L):
    ds=divisors(n)[1:]
    def counts(S):
        c=Counter(n//math.gcd(n,a-b) for a,b in itertools.combinations(S,2))
        return [c[d] for d in ds]
    a,l=counts(A),counts(L)
    if sum(j*v for j,v in enumerate(a))<sum(j*v for j,v in enumerate(l)):a,l=l,a
    return a+l+[int(v>0) for v in a+l]

class CoupledTests(unittest.TestCase):
    def test_actual_spectral_pairs(self):
        js="""const e=require('./src/engine.cjs');let out=[];for(let n=2;n<=12;n++)for(let b=0;b<(1<<(n-1));b++){let a=[0];for(let j=1;j<n;j++)if(b&(1<<(j-1)))a.push(j);let r=e.analyze(n,a,100000);if(r.spectral.state==='yes')out.push([n,a,r.spectral.witness]);}console.log(JSON.stringify(out))"""
        for n,A,L in json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True)):
            ds,a,b,hi=model(n,len(A));self.assertTrue(exact_valid(a,b,hi,vector(n,A,L)),(n,A,L))
    def test_certificates(self):
        r=prove(60,8,1000,10);self.assertEqual(r['state'],'certified_infeasible');self.assertTrue(verify(r))
        def leaf(t):return t if 'farkas' in t else leaf(t['le'])
        leaf(r['proof'])['farkas']=[]
        self.assertFalse(verify(r))
    def test_positive_example(self):
        r=prove(12,4,1000,10);self.assertEqual(r['state'],'relaxation_feasible')
    def test_limit_is_unknown(self):
        self.assertEqual(prove(60,8,0,10)['state'],'unknown')

if __name__=='__main__':unittest.main()
