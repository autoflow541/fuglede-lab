import unittest,random,subprocess
from itertools import combinations,islice
from dual_search import difference,tile_clique,CliqueSearch,zero_mask,N
from cover_search import Signatures
from screen import ROOT,verify

class DualTests(unittest.TestCase):
    def test_difference_and_tile_decision(self):
        proc=subprocess.Popen(['node',str(ROOT/'scripts'/'verify-stream.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8')
        try:
            for n in range(1,11):
                A=[[0]+[j for j in range(1,n) if mask&(1<<(j-1))] for mask in range(1<<(n-1))]
                for a,r in zip(A,verify(proc,n,A,100000)):
                    d=difference(a,n);self.assertEqual(d,sum(1<<v for v in {(x-y)%n for x in a for y in a}));state,b,_=tile_clique(d,len(a),100000,n);self.assertEqual(state,r['tiling']['state'])
                    if b is not None:self.assertEqual(len({(x+y)%n for x in a for y in b}),n)
        finally:proc.stdin.close();proc.wait(timeout=5);proc.stdout.close()
    def test_clique_enumeration_matches_brute_force(self):
        for n in range(2,10):
            allowed=sum(1<<k for k in range(1,n) if k%2 or n%2);allowed&=sum(1<<k for k in range(1,n) if allowed&(1<<((n-k)%n)))
            for m in range(1,min(n,5)+1):
                expected={tuple([0,*x]) for x in combinations(range(1,n),m-1) if difference([0,*x],n)&~(allowed|1)==0}
                actual=list(CliqueSearch(allowed,m,4,100000,n).stream());self.assertEqual(len(actual),len({tuple(a) for a in actual}));self.assertEqual({tuple(a) for a in actual},expected)
if __name__=='__main__':unittest.main()
