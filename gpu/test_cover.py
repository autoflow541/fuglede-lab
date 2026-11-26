import random,subprocess,unittest
from itertools import islice
from cover_search import Signatures,Cover,ANCHORS,N,alternative_anchors
from screen import ROOT,verify
from vuza_search import sums,periods

class CoverTests(unittest.TestCase):
    def test_integer_signatures_independent(self):
        proc=subprocess.Popen(['node',str(ROOT/'scripts'/'verify-stream.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        rng=random.Random(127)
        try:
            for n in list(range(2,11))+[720]:
                s=Signatures('cpu',n)
                A=[[0]+[j for j in range(1,n) if mask&(1<<(j-1))] for mask in range(1<<(n-1))] if n<11 else [sorted(rng.sample(range(n),30)) for _ in range(40)]
                for size in sorted({len(a) for a in A}):
                    group=[a for a in A if len(a)==size];z=verify(proc,n,group,100000)
                    for key,r in zip(s.run(group),z):self.assertEqual(s.orders(key),r['zeroOrders'])
        finally:proc.stdin.close();proc.wait(timeout=10);proc.stdout.close()
    def test_cover_enumerator(self):
        for S in ANCHORS+alternative_anchors(10):
            self.assertFalse(periods(S));covers=list(islice(Cover(S,3,10000).stream(),100));self.assertTrue(covers);self.assertEqual(len(covers),len(set(tuple(x) for x in covers)))
            for A in covers:self.assertIn(0,A);self.assertEqual(len(A)*len(S),N);self.assertEqual(len(sums(A,S)),N)
if __name__=='__main__':unittest.main()
