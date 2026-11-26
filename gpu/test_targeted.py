import unittest
import subprocess
from targeted import VERIFIER, patterns, N
from screen import ROOT, verify

class TargetedTests(unittest.TestCase):
    def test_new_clique_matches_original(self):
        fast=subprocess.Popen(['node','-e',VERIFIER,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        orig=subprocess.Popen(['node',str(ROOT/'scripts'/'verify-stream.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            for n in range(1,11):
                sets=[[0]+[j for j in range(1,n) if mask&(1<<(j-1))] for mask in range(1<<(n-1))]
                x=verify(fast,n,sets,100000);y=verify(orig,n,sets,100000)
                for a,b in zip(x,y):
                    self.assertEqual(a['tiling']['state'],b['tiling']['state'])
                    self.assertEqual(a['spectral']['state'],b['spectral']['state'])
                    self.assertEqual(a['zeroOrders'],b['zeroOrders'])
        finally:
            for p in [fast,orig]:p.stdin.close();p.wait(timeout=5);p.stdout.close()
    def test_generators(self):
        seq=list(patterns(42,250));self.assertEqual(seq,list(patterns(42,250)))
        for mode,a in seq:
            self.assertEqual(len(a),31 if mode=='mixed31' else 30)
            self.assertEqual(len(a),len(set(a)))
            self.assertEqual(a[0],0);self.assertLess(a[-1],N)
            if mode=='control':self.assertEqual(len({x%30 for x in a}),30)
if __name__=='__main__':unittest.main()
