"""Check the finite certificate obligations for spectral-to-tile in Z_180.

The mathematical reductions are stated in research/N180-COMPLETE-PROOF.md.
All checking uses only the Python standard library and exact arithmetic.
"""
import json, math
from pathlib import Path
from verify_coupled_certificates import verify,read,divs,primes,exponent,reachable
from n180_coverage import check,LAYER,PROJECTED
ROOT=Path(__file__).resolve().parents[1]/'research'

def main():
    results=read(ROOT/'coupled-proof-certificates-2026-11-26.json.gz')
    balance=read(ROOT/'n180-layer-balance-certificates-2026-11-26.json.gz')
    phase11=read(ROOT/'n180-phase11-certificates-2026-11-26.json.gz')
    # Old prime-power projection bound, reconstructed independently.
    hard=[]
    for m in range(2,180):
        if 180%m==0:continue
        if any(m>180//(p**max(0,exponent(180,p)-exponent(m,p))) for p in primes(180)):continue
        # If no vanishing sum is possible at an order devoid of p, the
        # spectrum injects into the p-primary coordinate.
        if any(not reachable(180//(p**exponent(180,p)),m) and m>p**exponent(180,p) for p in primes(180)):continue
        hard.append(m)
    excluded={r['m']:r for r in results if r['n']==180 and r['state']=='certified_infeasible' and r.get('case') is None}
    assert set(hard)<=set(excluded),hard
    assert all(verify(excluded[m]) for m in hard)
    balances={r['m']:r for r in balance+phase11 if r['n']==180 and r.get('case')=='unbalanced_5' and r['state']=='certified_infeasible'}
    assert all(m in balances and verify(balances[m]) for m in (5,10,15,30))
    manifest=json.loads((ROOT/'n180-complement-coverage-2026-11-26.json').read_text())
    summary=check(manifest,phase11);assert not summary['unknown'],summary
    # Every divisor size accounted for by a mathematical reduction or a table.
    prime_power_index={m for m in divs(180) if len(primes(180//m))==1}
    covered={1,5,180}|prime_power_index|set(LAYER)|set(PROJECTED)
    assert covered==set(divs(180)),(covered,divs(180))
    print(json.dumps({'order':180,'nondivisor_sizes_excluded':162,'nondivisor_certificates':hard,'prime_power_index_sizes':sorted(prime_power_index),'balanced_sizes':sorted(balances),'divisor_sizes_covered':sorted(covered),'support_coverage':summary,'status':'all finite obligations verified'},indent=2))
if __name__=='__main__':main()
