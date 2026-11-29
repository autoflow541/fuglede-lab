"""Exact check of the common-complement property for a cyclic group Z_n.

Property CP(n): for every spectral set S in Z_n with |S| = k, there is a set C
with |C| = n / k whose nonzero difference orders avoid Z(S), the set of orders
d > 1, d | n, at which the mask of S vanishes.

This is the hypothesis of the "Z_np for p > n" proposal in
research/N36P-FAMILY-CLAUDE-2026-11-27.md.

Method. A failure exists for size k if and only if some set Z of orders has
  (a) a k-point set L containing 0 with all difference orders in Z,
  (b) no (n/k)-point set with all difference orders outside Z, and
  (c) a k-point set S with Phi_d dividing S(x) mod (x^d - 1) for every d in Z.
Given (a) and (c), S is spectral with spectrum L, and Z(S) contains Z, so (b)
rules out a complement. Conversely a failing S gives Z = Z(S). Steps (b) and
(c) are 0/1 integer programs, solved exactly with scipy.optimize.milp.
Vanishing at order d is the linear condition "count vector reduced modulo the
integer polynomial Phi_d is zero".

Usage: python check-complement-property.py n [n ...]
Exits 1 if any failure is found.
"""
import sys
from itertools import combinations
from math import gcd

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def cyclotomic(n, cache={}):
    if n in cache:
        return cache[n]
    poly = [-1] + [0] * (n - 1) + [1]
    for d in range(1, n):
        if n % d == 0:
            poly = polydiv(poly, cyclotomic(d))
    cache[n] = poly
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


def reduction_matrix(d):
    """Rows: coefficients of X^r mod Phi_d for r = 0..d-1 (as columns)."""
    phi = cyclotomic(d)
    deg = len(phi) - 1
    cols = []
    for r in range(d):
        a = [0] * r + [1]
        for i in range(len(a) - len(phi), -1, -1):
            c = a[i + deg]
            if c:
                for j, pj in enumerate(phi):
                    a[i + j] -= c * pj
        a = (a + [0] * deg)[:deg]
        cols.append(a)
    return np.array(cols, dtype=float).T  # deg x d


class Group:
    def __init__(self, n):
        self.n = n
        self.divs = [d for d in range(2, n + 1) if n % d == 0]
        self.ordr = [n // gcd(t, n) for t in range(n)]
        self.red = {d: reduction_matrix(d) for d in self.divs}
        self.cache = {}

    def clique(self, size, allowed):
        """Is there a set of `size` points, containing 0, with all
        difference orders in `allowed`?"""
        key = (size, allowed)
        if key in self.cache:
            return self.cache[key]
        n, o = self.n, self.ordr
        if size <= 1:
            return True
        cand = [0] + [t for t in range(1, n) if o[t] in allowed]
        if len(cand) < size:
            self.cache[key] = False
            return False
        idx = {t: i for i, t in enumerate(cand)}
        rows = []
        for u, v in combinations(cand, 2):
            if o[(u - v) % n] not in allowed:
                r = np.zeros(len(cand))
                r[idx[u]] = r[idx[v]] = 1
                rows.append(r)
        cons = [LinearConstraint(np.ones((1, len(cand))), size, size)]
        if rows:
            cons.append(LinearConstraint(np.array(rows), 0, 1))
        lb = np.zeros(len(cand))
        lb[0] = 1
        res = milp(np.zeros(len(cand)), constraints=cons,
                   integrality=np.ones(len(cand)), bounds=Bounds(lb, 1))
        ok = res.status == 0
        self.cache[key] = ok
        return ok

    def vanishing_set(self, size, Z):
        """A `size`-point set containing 0 whose mask vanishes at every
        order in Z, or None."""
        n = self.n
        cons = [LinearConstraint(np.ones((1, n)), size, size)]
        for d in Z:
            P = np.zeros((d, n))
            for s in range(n):
                P[s % d, s] = 1
            M = self.red[d] @ P
            cons.append(LinearConstraint(M, 0, 0))
        lb = np.zeros(n)
        lb[0] = 1
        res = milp(np.zeros(n), constraints=cons,
                   integrality=np.ones(n), bounds=Bounds(lb, 1))
        if res.status != 0:
            return None
        return [s for s in range(n) if res.x[s] > 0.5]


def check(n):
    G = Group(n)
    D = G.divs
    full = frozenset(D)
    failures = []
    for k in [d for d in D if d < n]:
        tested = 0
        for r in range(len(D) + 1):
            for Z in map(frozenset, combinations(D, r)):
                if not G.clique(k, Z):                 # (a)
                    continue
                if G.clique(n // k, full - Z):         # (b): complement exists
                    continue
                tested += 1
                S = G.vanishing_set(k, Z)              # (c)
                if S is not None:
                    failures.append((k, sorted(Z), S))
        print(f"n={n} k={k}: masks needing the vanishing test={tested}, "
              f"failures so far={len(failures)}", flush=True)
    return failures


if __name__ == "__main__":
    bad = False
    for arg in sys.argv[1:]:
        f = check(int(arg))
        for k, Z, S in f:
            print(f"  FAIL n={arg} k={k} zero orders {Z} set {S}")
        print(f"n={arg}: {'OK' if not f else 'FAILURES'}")
        bad |= bool(f)
    sys.exit(1 if bad else 0)
