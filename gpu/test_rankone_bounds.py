import json,math,collections,unittest,subprocess
from pathlib import Path
from rankone_bounds import profiles,points,inequalities,layer_bound
from coupled_proof import initial
from verify_coupled_certificates import constraints
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 def test_witnesses(self):
  pairs=json.loads((ROOT/'research/n360-m30-primitive-pair-audit.json').read_text());self.assertEqual(len(pairs),11)
  js="const fs=require('fs'),e=require('./src/engine.cjs'); const p=JSON.parse(fs.readFileSync('research/n360-m30-primitive-pair-audit.json'));for (const [a,l] of p){const z=e.exactZeros(360,a);if(l.length!==30||a.length!==30||!l.every(x=>l.every(y=>x===y||z.zeros.includes((x-y+360)%360))))throw Error('bad pair')}"
  subprocess.check_call(['node','-e',js],cwd=ROOT)
  for A,L in pairs:
   for X,Y in ((A,L),(L,A)):
    self.assertTrue(all(len({x%p for x in X})>1 and len({y%p for y in Y})>1 for p in (2,3,5)))
    def t(Z,d):return sum(math.comb(v,2) for v in collections.Counter(x%d for x in Z).values())
    vals=[t(X,2),t(X,4),t(Y,2),t(Y,4)]
    for side,w,lo in inequalities():
     z=Y if side else X;self.assertGreaterEqual(sum(a*b for a,b in zip(w,vals+[t(z,6)+t(z,10)])),lo)
    for i in range(2):
     U=[x for x in X if x%2==i]
     for j in range(4):
      V=[x for x in Y if x%4==j]
      if len(U)*len(V)==30:
       g=math.gcd(360,*[x-U[0] for x in U]);h=math.gcd(360,*[x-V[0] for x in V]);self.assertEqual(g*h%360,0)
 def test_matrices(self):
  for case in ('rankone_direct_support:72:2,3,6,36','rankone_unbalanced_5:360:5','rankone_balanced_support:72:3,4,18,24'):
   _,a,b,_,_=initial(360,30,case);self.assertEqual((a,b),constraints(360,30,case))
 def test_actual_profile_improvement(self):
  self.assertEqual(len(profiles()),898);self.assertEqual(len(inequalities()),60)
  base=points(False);cur=points(True)
  # Every chosen A-side direction is an exact stronger lower bound than the
  # rank-compatible profiles without subgroup gcd restrictions.
  for side,w,lo in inequalities():
   if side==0:self.assertGreater(lo,min(sum(a*b for a,b in zip(w,p)) for p in base))
if __name__=='__main__':unittest.main()
