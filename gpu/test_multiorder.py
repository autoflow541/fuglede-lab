import random,subprocess,unittest
from multiorder_search import Signatures64,ORDERS,target_sizes
from dual_search import ZEROS_REFERENCE
from screen import ROOT,verify

class MultiorderTests(unittest.TestCase):
    def test_64bit_integer_signatures(self):
        rng=random.Random(12)
        proc=subprocess.Popen(['node','-e',ZEROS_REFERENCE,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            for n in ORDERS:
                s=Signatures64('cpu',n);self.assertGreater(len(s.ds),32)
                pairs=[[0,n//2],[0,1],[0,n//3]];sets=[sorted(rng.sample(range(n),30)) for _ in range(5)]
                for A in (pairs,sets):
                    results=verify(proc,n,A,10000)
                    for k,r in zip(s.run(A),results):self.assertEqual(s.orders(k),r['zeroOrders'])
                self.assertTrue(s.run([[0,n//2]])[0]&(1<<(len(s.ds)-1)))
        finally:proc.stdin.close();proc.wait(timeout=10);proc.stdout.close()
    def test_sieve(self):
        self.assertEqual([len(target_sizes(n)[0]) for n in ORDERS],[27,23,23])
        for n in ORDERS:
            t,e,x=target_sizes(n);self.assertTrue(all(n%m for m in t));self.assertEqual(len(e)+len(x),n-sum(n%d==0 for d in range(1,n+1)))
if __name__=='__main__':unittest.main()
