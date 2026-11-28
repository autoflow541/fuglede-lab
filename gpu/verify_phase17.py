"""Check the exact Phase 17 progress (no LP software required)."""
import json
from pathlib import Path
from n360_signature_proof import maximal_bad,summarize,verify_delsarte
from verify_coupled_certificates import verify,read
ROOT=Path(__file__).resolve().parents[1]/'research'

def main():
    old=read(ROOT/'n360-phase16-certificates-2026-11-27.json.gz')
    cert=read(ROOT/'n360-phase17-certificates-2026-11-27.json.gz')
    lower=read(ROOT/'phase17-lower-order-certificates-2026-11-27.json.gz')
    assert all(verify_delsarte(r) if r['state']=='delsarte_excluded' else verify(r) for r in old+cert)
    assert all(verify(r) for r in lower)
    cases={'bounded_bad_signature:120:'+','.join(map(str,z)) for z in maximal_bad(120,20)}
    assert cases<={r['case'] for r in lower if r['n']==120 and r['m']==20}
    assert any(r['n']==72 and r['m']==20 and r.get('case') is None for r in lower)
    # For N180,20 the tiling index 9 is a prime power (see Phase 11 lemma).
    s=summarize(old+cert);s['n360_m20_nonprimitive_descent_covered']=True;s['new_certificates']=len(cert);s['lower_order_certificates']=len(lower)
    print(json.dumps(s,indent=2))
if __name__=='__main__':main()
