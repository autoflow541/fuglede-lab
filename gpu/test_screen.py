import itertools
import unittest
import subprocess
import json
from screen import plan, cpu_bounds, verify, ROOT


class ModularScreenTests(unittest.TestCase):
    def test_exact_cpu_reference(self):
        proc = subprocess.Popen(['node', str(ROOT/'scripts'/'verify-stream.cjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding='utf-8')
        try:
            for n in range(2, 11):
                sets = [[0, *[j for j in range(1,n) if m & (1 << (j-1))]] for m in range(1 << (n-1))]
                p, _, mult, weights = plan(n)
                upper = cpu_bounds(sets,p,mult,weights)
                exact = verify(proc,n,sets,100000)
                for A,u,r in zip(sets,upper,exact):
                    self.assertGreaterEqual(u,len(r['zeros']))
                    if u<len(A)-1:
                        self.assertEqual(r['tiling']['state'],'no')
                        self.assertEqual(r['spectral']['state'],'no')
        finally:
            proc.stdin.close()
            proc.wait(timeout=5)
            proc.stdout.close()


if __name__ == '__main__':
    unittest.main()
