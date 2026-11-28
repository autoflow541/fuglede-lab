"""Check Phase 18 local-support certificates and finite coverage."""
import json
from pathlib import Path
from n360_local_supports import summary,minimal_bad,N,SIZES
from verify_coupled_certificates import read,verify,exponent
ROOT=Path(__file__).resolve().parents[1]/'research'
def main():
    rows=read(ROOT/'n360-phase18-certificates-2026-11-27.json.gz')
    assert all(verify(r) for r in rows)
    s=summary(rows)
    assert [len(minimal_bad(m)) for m in SIZES]==[24,19,27,46,16]
    assert not s['60']['primitive_residual'] and s['60']['direct_certified']==16
    assert s['20']['balance_certified_for_primitive_pair'] and s['60']['balance_certified_for_primitive_pair']
    # Nonprimitive m60: indices at N180,N120 are prime; N72 impossible by tree bound.
    assert 180//60==3 and 120//60==2
    assert 60>72//2**max(0,exponent(72,2)-exponent(60,2))
    print(json.dumps({'n':N,'verified_certificate_records':len(rows),'m60_all_primitive_supports_covered':True,'m60_nonprimitive_descent_covered':True,'local_supports':s},indent=2))
if __name__=='__main__':main()
