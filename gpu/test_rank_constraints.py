"""Exact small-order spectral-pair audit of Galois block-rank constraints."""
import collections,json,math,random,subprocess,unittest
from pathlib import Path
from verify_coupled_certificates import primes,exponent,constraints
from coupled_proof import initial
ROOT=Path(__file__).resolve().parents[1]

def valid_rank(n,A,L):
    m=len(A)
    for p in primes(n):
        e=exponent(n,p)
        for r in range(1,e):
            for t in range(1,e-r+1):
                a=collections.Counter(x%(p**r) for x in A)
                b=collections.Counter(x%(p**t) for x in L)
                if any(x*y%m for x in a.values() for y in b.values()):return False
    return True

class RankTests(unittest.TestCase):
    def test_exact_small_spectral_pairs(self):
        js="""const e=require('./src/engine.cjs');let out=[];for(let n=2;n<=14;n++)for(let b=0;b<(1<<(n-1));b++){let a=[0];for(let j=1;j<n;j++)if(b&(1<<(j-1)))a.push(j);let r=e.analyze(n,a,100000);if(r.spectral.state==='yes')out.push([n,a,r.spectral.witness]);}console.log(JSON.stringify(out))"""
        pairs=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True))
        self.assertTrue(pairs)
        for n,a,b in pairs:self.assertTrue(valid_rank(n,a,b),(n,a,b))
        print('Exact small-order spectral pairs:',len(pairs))
    def test_constructed_360_pairs(self):
        rng=random.Random(20261126);count=0
        for m in (5,10,15,20,30,60):
            for _ in range(100):
                a=[j+m*rng.randrange(360//m) for j in range(m)]
                b=[j*(360//m) for j in range(m)]
                self.assertTrue(valid_rank(360,a,b));self.assertTrue(valid_rank(360,b,a));count+=2
        print('Constructed 360 spectral pairs:',count)
    def test_independent_matrix(self):
        for m in (5,10,15,20,30,60):
            c='bounded_quotient_support:40:2,4'
            _,a,b,_,_=initial(360,m,c);self.assertEqual((a,b),constraints(360,m,c))
if __name__=='__main__':unittest.main()
