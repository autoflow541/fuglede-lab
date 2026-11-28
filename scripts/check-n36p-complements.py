"""N=396 = 36*11, sizes m in {22,33,66} (11 | m).
Part 1: layer profiles allowed by the block-spectrum congruences
  a_i, b_j >= q, a_i*b_j = (m/11) q + m k, a_i, b_j <= cap (digit-tree bound in Z_36).
Part 2: for k = m/11 in {2,3,6}: every spectrum L of a k-point spectral set in Z_36
  admits C, |C| = 36/k, whose nonzero difference orders avoid the zero orders of L's mask.
Exact arithmetic: vanishing at order d is tested by reducing modulo Phi_d over Z.
"""
from itertools import combinations, product
from math import gcd

N = 36
DIVS = [d for d in range(2, N + 1) if N % d == 0]


def cyclotomic(n):
    # integer polynomial coefficients, low degree first
    poly = [-1] + [0] * (n - 1) + [1]  # x^n - 1
    for d in range(1, n):
        if n % d == 0:
            q = cyclotomic(d)
            # divide poly by q
            poly = polydiv(poly, q)
    return poly


def polydiv(a, b):
    a = a[:]
    out = [0] * (len(a) - len(b) + 1)
    for i in range(len(a) - len(b), -1, -1):
        c = a[i + len(b) - 1] // b[-1]
        out[i] = c
        for j, bj in enumerate(b):
            a[i + j] -= c * bj
    assert not any(a[: len(b) - 1]), "inexact division"
    return out


def polymod(a, b):
    a = a[:]
    for i in range(len(a) - len(b), -1, -1):
        c = a[i + len(b) - 1]
        if c:
            for j, bj in enumerate(b):
                a[i + j] -= c * bj
    return a[: len(b) - 1]


PHI = {d: cyclotomic(d) for d in DIVS}


def zero_orders(S):
    """orders d | 36, d>1, with Phi_d dividing sum x^{s mod d}."""
    out = set()
    for d in DIVS:
        a = [0] * d
        for s in S:
            a[s % d] += 1
        if not any(polymod(a, PHI[d])):
            out.add(d)
    return frozenset(out)


def order(t):
    return N // gcd(t, N)


def diff_orders(S):
    return {order(x - y) for x, y in combinations(S, 2)}


def cap(m, d=36):
    c = min(m, d)
    for p in (2, 3):
        if d % p == 0:
            vd = 0
            while d % p ** (vd + 1) == 0:
                vd += 1
            vm = 0
            while m % p ** (vm + 1) == 0:
                vm += 1
            c = min(c, d // p ** max(0, vd - vm))
    return c


def profiles(m, p=11):
    k = m // p
    c = cap(m)
    found = []

    def parts(total, n, lo, hi):
        if n == 0:
            if total == 0:
                yield ()
            return
        for v in range(lo, min(hi, total) + 1):
            for rest in parts(total - v, n - 1, v, hi):
                yield (v,) + rest

    for q in range(1, m // p + 1):
        sides = list(parts(m, p, q, c))
        for a in sides:
            for b in sides:
                if all((x * y - k * q) % m == 0 and x * y >= k * q for x in set(a) for y in set(b)):
                    found.append((q, a, b))
    return c, found


def clique_exists(size, allowed):
    """C containing 0, |C| = size, all pairwise difference orders in allowed."""
    cand = [t for t in range(1, N) if order(t) in allowed]

    def rec(C, pool):
        if len(C) == size:
            return C
        if len(C) + len(pool) < size:
            return None
        for i, t in enumerate(pool):
            newpool = [u for u in pool[i + 1:] if order(u - t) in allowed]
            r = rec(C + [t], newpool)
            if r:
                return r
        return None

    return rec([0], cand)


if __name__ == "__main__":
    import sys
    problems = 0
    for m in (22, 33, 66):
        c, f = profiles(m)
        print(f"m={m} cap={c} raw trace profiles (q, rows, cols):", f)
        for q, a, b in f:
            balanced = len(set(a)) == 1 and len(set(b)) == 1
            if balanced and q == m // 11:
                continue
            if not balanced and m > N:
                # Fact 3: an unbalanced side forces m distinct projections into Z_36.
                print(f"  q={q} unbalanced profile excluded by injectivity: {m} > {N}")
                continue
            problems += 1
            print("  UNEXPECTED profile", (q, a, b))
    for k in (2, 3, 6):
        sets = [(0,) + s for s in combinations(range(1, N), k - 1)]
        Z = {S: zero_orders(S) for S in sets}
        D = {S: diff_orders(S) for S in sets}
        amasks = set(Z.values())
        spectra = {L for L in sets if any(D[L] <= z for z in amasks)}
        bad = 0
        masks = {}
        for L in spectra:
            masks.setdefault(Z[L], []).append(L)
        for zl, Ls in masks.items():
            allowed = set(DIVS) - zl
            C = clique_exists(N // k, allowed)
            if not C:
                bad += 1
                print("  no complement for mask", sorted(zl), Ls[:3])
        print(f"k={k}: {len(spectra)} normalized spectra, {len(masks)} distinct masks, failures={bad}")
        problems += bad
    if problems:
        print(f"FAILED: {problems} problem(s)")
        sys.exit(1)
    print("OK")
