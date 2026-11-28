"""Standalone exact-arithmetic verification of Phase 16 progress and descent.

Mathematical reductions (including the previously verified order-180 result)
are documented in research/N360-SIGNATURE-PROOF.md. No solver is required.
"""
import json
from pathlib import Path
from n360_signature_proof import maximal_bad,summarize,verify_delsarte
from verify_coupled_certificates import read,verify
from verify_n180_complete import main as verify180
ROOT=Path(__file__).resolve().parents[1]/'research'

def main():
    results=read(ROOT/'n360-phase16-certificates-2026-11-27.json.gz')
    lower=read(ROOT/'phase16-lower-order-certificates-2026-11-27.json.gz')
    assert all(verify_delsarte(r) if r['state']=='delsarte_excluded' else verify(r) for r in results)
    assert all(verify(r) for r in lower)
    out=summarize(results)
    for m in (10,15):assert out['coverage'][str(m)]['primitive_unresolved']==0
    for n in (60,120):
        expected={'bounded_bad_signature:'+str(n)+':'+','.join(map(str,z)) for z in maximal_bad(n,10)}
        assert expected<={r['case'] for r in lower if r['n']==n and r['m']==10}
    for m in (10,15):assert any(r['n']==72 and r['m']==m and r.get('case') is None for r in lower)
    verify180()
    out.update(lower_order_certificates=len(lower),size_10_and_15_descent_verified=True,scope='spectral-to-tile proof candidates at N360, m10 and m15; remaining sizes unresolved')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
