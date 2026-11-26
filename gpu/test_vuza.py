import random
import unittest
import subprocess
from vuza_search import PARAMS, construct, sums, periods, N, KNOWN
from screen import ROOT, verify
from targeted import t2_missing

class VuzaTests(unittest.TestCase):
    def test_construct_and_certify(self):
        rng=random.Random(95); pairs=[]
        for par in PARAMS:
            for _ in range(30):
                pair=construct(rng,par)
                if pair:
                    a,b=pair
                    self.assertEqual((len(a),len(b)),(30,24));self.assertEqual(len(sums(a,b)),N)
                    self.assertFalse(periods(a));self.assertFalse(periods(b));pairs.append({'a':a,'complement':b})
        self.assertTrue(pairs)
        proc=subprocess.Popen(['node','-e',KNOWN,str(ROOT/'src'/'engine.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            results=verify(proc,N,pairs,100000)
            for r in results:
                self.assertEqual(r['tiling']['state'],'yes');self.assertEqual(r['spectral']['state'],'yes');self.assertFalse(t2_missing(r))
        finally:
            proc.stdin.close();proc.wait(timeout=5);proc.stdout.close()
if __name__=='__main__':unittest.main()
