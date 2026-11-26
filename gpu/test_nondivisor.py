import random,subprocess,unittest
from nondivisor_search import bound,sieve,coset_union,sum_product,seed_edit,N
from screen import ROOT,verify

class NondivisorTests(unittest.TestCase):
    def test_size_bound(self):
        remaining,excluded=sieve(720);self.assertEqual(len(remaining),44);self.assertEqual(len(excluded),646);self.assertTrue(all(720%m and m>bound(720,m) for m in excluded))
        proc=subprocess.Popen(['node',str(ROOT/'scripts'/'verify-stream.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            for n in range(1,11):
                A=[[0]+[j for j in range(1,n) if mask&(1<<(j-1))] for mask in range(1<<(n-1))]
                for a,r in zip(A,verify(proc,n,A,100000)):
                    if r['spectral']['state']=='yes':self.assertLessEqual(len(a),bound(n,len(a)))
        finally:proc.stdin.close();proc.wait(timeout=5);proc.stdout.close()
    def test_generators(self):
        rng=random.Random(3);seeds=[list(range(30))]
        for m in sieve(N)[0]:
            for f in (lambda:coset_union(rng,m),lambda:sum_product(rng,m),lambda:seed_edit(rng,m,seeds)):
                a=f();self.assertEqual(len(a),m);self.assertEqual(len(set(a)),m);self.assertEqual(a[0],0);self.assertLess(a[-1],N)
if __name__=='__main__':unittest.main()
