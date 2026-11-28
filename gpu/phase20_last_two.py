"""N=360, m=30: independent, stronger radial models for the two late supports.

L vanishes at 3,18,d for d=36 or 72. Its mod-3 classes contain ten points
each. The product of the three cyclotomics reduces modulo Phi_9 to a
multiple of four, so in each parent its three mod-9 counts are congruent
modulo four. The unique sorted partition of 10 is 2,2,6. This gives t9=51.

In CRT coordinates, fix a parent j mod 3 and let v[0],v[1],v[2] be its
three child count vectors indexed by the mod-8 coordinate. They have sums
2,2,6 after relabeling. Every entry is at most five, the mod-72 capacity.
For binary primitive character order k=2 and k=d/9, the evaluations of all
three children must be equal. Indeed, sum over the nine ternary classes
against a primitive ninth root, with coefficients in Q(zeta_8). Phi_9 has
the same degree over that field and forces sibling coefficients equal.
Comparing evaluations at primitive order k=2^a amounts to equality of
the first-half minus second-half counts in each binary residue pair.

Enumerate all such local tables to bound pair counts in the spectrum at
moduli 6,12,24,18,36,72 (within, respectively, each mod-3 or mod-9 class).
Sum the exact bounds over the three parents. These tests do not use local
six-by-six spectrality or the common-spectrum argument. The LP base uses
primitive rank constraints. The balanced variant additionally uses the
separate five-layer balance; the direct variant makes no balance assumption.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path
import gzip
import json

from phase20_signature_congruences import forced_modulus

MODULI = (6, 12, 24, 18, 36, 72)
# Direction choice affects strength only. All bounds are computed exactly.
DIRECTIONS = {
    36: ((-1,0,0,3,0,0), (-1,1,0,0,0,0), (0,-1,0,0,0,0),
         (0,-1,0,0,0,3), (0,-1,0,0,3,0), (0,0,1,0,0,-3),
         (0,1,0,0,-3,0), (0,1,0,0,0,-9), (0,5,-9,0,0,0),
         (1,0,0,-3,0,0), (1,0,0,0,0,0)),
    72: ((-8,-17,16,0,27,0), (-1,0,0,0,3,0), (-1,0,0,3,0,0),
         (-1,1,-2,0,0,0), (0,-1,2,0,3,-6), (0,1,-2,0,-3,6),
         (0,1,0,0,-3,0), (1,0,0,-3,0,0), (1,0,0,0,0,0),
         (2,1,-2,0,-9,0), (3,-5,1,0,0,0), (16,-35,16,0,9,0)),
}


def counts(total):
    for hits in combinations_with_replacement(range(8), total):
        v = Counter(hits)
        if max(v.values()) <= 5:
            yield tuple(v[x] for x in range(8))


def collapse(entries, modulus):
    return tuple(sum(entries[i::modulus]) for i in range(modulus))


def evaluations(entries, order):
    entries = collapse(entries, order)
    half = order // 2
    return tuple(entries[j] - entries[j+half] for j in range(half))


@lru_cache(None)
def tables(d):
    signatures = (2, d // 9)
    def key(vector):
        return tuple(evaluations(vector, k) for k in signatures)

    def pair_count(vector, k):
        return sum(comb(x, 2) for x in collapse(vector, k))

    small = defaultdict(list)
    for v in counts(2):
        small[key(v)].append(v)
    total = 0
    vectors = set()
    for heavy in counts(6):
        for left, right in product(small[key(heavy)], repeat=2):
            total += 1
            family = (left, right, heavy)
            merged = tuple(map(sum, zip(*family)))
            p3 = tuple(pair_count(merged, k) for k in (2,4,8))
            p9 = tuple(sum(pair_count(child, k) for child in family) for k in (2,4,8))
            vectors.add(p3 + p9)
    return total, sorted(vectors)


def cuts(d):
    assert d in DIRECTIONS and forced_modulus((3,18,d), 9) % 4 == 0
    parts = [s for s in combinations_with_replacement(range(11), 3) if sum(s) == 10
             and len({x % 4 for x in s}) == 1]
    assert parts == [(2,2,6)]
    t9 = 3 * sum(comb(x, 2) for x in parts[0])
    points = tables(d)[1]
    for w in DIRECTIONS[d]:
        bound = 3 * max(sum(x*y for x,y in zip(w,q)) for q in points)
        yield dict(zip(MODULI, w)), bound
    yield {9: 1}, t9
    yield {9: -1}, -t9


def add_cuts(d, divisors, rows, rhs):
    h = len(divisors)
    for coefficients, bound in cuts(d):
        row = [0] * (4*h)
        for j, order in enumerate(divisors):
            row[h+j] = sum(c for k,c in coefficients.items() if (360//k) % order == 0)
        rows.append(row)
        rhs.append(bound)


def case_name(d, mode):
    if mode not in ('direct', 'balanced'):
        raise ValueError('Unknown support mode')
    return f'rankone_{mode}_support:72:3,18,{d}'


def verify(report):
    # Use the standalone verifier's independent reconstruction of the base.
    from verify_coupled_certificates import constraints, divs, verify as check
    from unittest.mock import patch
    d = report.get('support_last_order')
    mode = report.get('support_mode')
    if (mode not in ('direct', 'balanced') or d not in DIRECTIONS or report.get('model') != 'last_two_table_v1'
            or (report.get('n'), report.get('m'),report.get('case')) != (360,30,case_name(d, mode))):
        return False
    def complete(n, m, case):
        rows, rhs = constraints(n, m, case)
        add_cuts(d, divs(n)[1:], rows, rhs)
        return rows, rhs
    with patch('verify_coupled_certificates.constraints', complete):
        return check(report)


def solve(d, seconds, mode):
    from coupled_proof import initial, prove
    from unittest.mock import patch
    def complete(n, m, case):
        ds, rows, rhs, hi, start = initial(n, m, case)
        add_cuts(d, ds, rows, rhs)
        return ds, rows, rhs, hi, start
    with patch('coupled_proof.initial', complete):
        report = prove(360, 30, 150000, seconds, case_name(d, mode))
    report.update(model='last_two_table_v1', support_last_order=d, support_mode=mode)
    if report['state'] == 'certified_infeasible':
        assert verify(report)
    return report


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable exact checks')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solve', type=int, choices=(36,72))
    parser.add_argument('--mode', choices=('direct', 'balanced'), default='direct')
    parser.add_argument('--seconds', type=float, default=180)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify', type=Path)
    args = parser.parse_args()
    if args.verify:
        with gzip.open(args.verify, 'rt') as f:
            reports = json.load(f)
        assert reports and all(verify(report) for report in reports)
        print(f'Verified {len(reports)} exact proof trees')
    elif args.solve:
        result = solve(args.solve, args.seconds, args.mode)
        print({k:v for k,v in result.items() if k not in ('proof','histogram')})
        if args.output:
            with gzip.open(args.output, 'wt') as f:
                json.dump([result], f, separators=(',',':'))
    else:
        print({d: {'local_tables': tables(d)[0], 'local_vectors': len(tables(d)[1]),
                   'extra_constraints': len(list(cuts(d)))} for d in DIRECTIONS})
