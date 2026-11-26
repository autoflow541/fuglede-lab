import json,subprocess,unittest
from pathlib import Path
from analytic_sieve import reasons,run
from delsarte_sieve import certificate,verify_certificate,ramanujan,signatures
ROOT=Path(__file__).resolve().parents[1]

class AnalyticTests(unittest.TestCase):
    def test_exhaustive_small_orders(self):
        # Independent BigInt cyclotomic division and clique search.
        js='''const e=require('./src/engine.cjs');let pairs=[];let total=0;for(let n=2;n<=12;n++)for(let b=0;b<(1<<(n-1));b++){let a=[0];for(let i=1;i<n;i++)if(b&(1<<(i-1)))a.push(i);let r=e.analyze(n,a,100000);if(r.spectral.state==='unknown')throw Error('unresolved');if(r.spectral.state==='yes')pairs.push([n,a.length]);total++}console.log(JSON.stringify({total,pairs}))'''
        report=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True))
        self.assertEqual(report['total'],4094)
        for n,m in report['pairs']:self.assertEqual(reasons(n,m),[],(n,m))
    def test_prime_descent(self):
        self.assertTrue(any(r['rule']=='prime_descent' and r['prime']==2 for r in reasons(720,7)))
        self.assertEqual(reasons(720,6),[])
        self.assertEqual(len([m for m in range(2,720) if 720%m and not reasons(720,m)]),43)
    def test_large_prime_projection(self):
        self.assertEqual(reasons(56,6)[0]["rule"],"large_prime_projection")
        self.assertEqual(reasons(56,7),[])
    def test_counts(self):
        r=run(60)['counts'];self.assertEqual(r['nondivisor_pairs'],r['excluded_prime_power']+r['additional_excluded']+r['remaining'])
    def test_rational_certificate(self):
        for n,allowed,expected in [(12,(2,3,6),6),(12,(),1),(12,(2,),2),(12,(3,),3),(12,(2,3),3)]:
            bound,weights=certificate(n,allowed);self.assertEqual(bound,expected);self.assertTrue(verify_certificate(n,allowed,bound,weights))
        self.assertFalse(verify_certificate(12,(2,),1,[]))
    def test_signature_coverage_small(self):
        js='''const e=require('./src/engine.cjs');let pairs=[];for(let n=2;n<=10;n++)for(let b=0;b<(1<<(n-1));b++){let a=[0];for(let i=1;i<n;i++)if(b&(1<<(i-1)))a.push(i);let r=e.analyze(n,a,100000);if(r.spectral.state==='yes')pairs.push([n,a.length,r.zeroOrders]);}console.log(JSON.stringify(pairs))'''
        for n,m,z in json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT,text=True)):
            self.assertTrue(any(set(z)<=set(s) for s in signatures(n,m)),(n,m,z))

if __name__=='__main__':unittest.main()
