"""Exact primary residue-count obstruction for size 30 local supports in Z/360.

A difference order in A forces the corresponding cyclotomic polynomial to
be a factor of the integer mask of its spectrum L. Let P be the product
of the forced factors. If P modulo Phi_(p^j) has all coefficients divisible
by k, the same holds for the mask of L: reduction modulo a monic polynomial
preserves integral coefficients. Those coefficients are differences between
counts in sibling residue classes modulo p^j. A zero remainder requires
all siblings to have equal counts. Bottom-up enumeration then decides if a
nonnegative integer residue tree with total 30 can satisfy these conditions.
When all mixed characters on a binary-by-ternary quotient vanish, its
residue count table has the additive form u_i + v_j. We also test both
margins of every such table against the residue trees. All conditions are
necessary. None requires a primitive pair or five equally sized layers.
"""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd

from n360_local_supports import minimal_bad, permitted
from verify_coupled_certificates import divs


def strip(poly):
    while poly and poly[-1] == 0:
        poly.pop()
    return tuple(poly)


def divide(dividend, divisor):
    """Quotient and remainder on ascending integer coefficients, monic divisor."""
    assert divisor and divisor[-1] == 1
    remainder = list(dividend)
    quotient = [0] * max(0, len(dividend) - len(divisor) + 1)
    for shift in reversed(range(len(quotient))):
        scale = remainder[shift + len(divisor) - 1]
        quotient[shift] = scale
        for i, value in enumerate(divisor):
            remainder[shift + i] -= scale * value
    return strip(quotient), strip(remainder)


@lru_cache(None)
def cyclotomic(order):
    poly = (-1,) + (0,) * (order - 1) + (1,)
    for d in divs(order)[:-1]:
        poly, rem = divide(poly, cyclotomic(d))
        assert not rem
    return poly


def multiply(left, right):
    out = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return tuple(out)


@lru_cache(None)
def forced_modulus(orders, prime_power):
    modulus = cyclotomic(prime_power)
    rem = (1,)
    for d in orders:
        _, rem = divide(multiply(rem, cyclotomic(d)), modulus)
        if not rem:
            return 0
    return gcd(*rem)


@lru_cache(None)
def parent_masses(prime, limit, masses, modulus):
    possible = set()
    for children in combinations_with_replacement(masses, prime):
        total = sum(children)
        if total > limit:
            continue
        differences = (child - children[0] for child in children[1:])
        if all((d % modulus if modulus else d) == 0 for d in differences):
            possible.add(total)
    return tuple(sorted(possible))


def possible_mass(size, prime, exponent, orders):
    masses = tuple(range(size + 1))
    for j in range(exponent, 0, -1):
        modulus = forced_modulus(tuple(orders), prime**j)
        masses = parent_masses(prime, size, masses, modulus)
    return size in masses


@lru_cache(None)
def residue_vectors(total, prime, width):
    """Nonnegative margins up to independent sibling permutations."""
    if width == 1:
        return ((total,),)
    options = []
    for totals in combinations_with_replacement(range(total + 1), prime):
        if sum(totals) != total:
            continue
        for children in product(*(residue_vectors(x, prime, width // prime) for x in totals)):
            if any(totals[i] == totals[i+1] and children[i] > children[i+1]
                   for i in range(prime - 1)):
                continue
            # Interleave the child vectors into conventional residue order.
            options.append(tuple(v for level in zip(*children) for v in level))
    return tuple(options)


@lru_cache(None)
def marginal_families(size, rows, cols):
    # All mixed characters on this CRT quotient vanish. Finite Fourier
    # inversion gives table[i,j] = u_i + v_j. Normalize min v_j = 0 so the
    # two vectors are nonnegative integers. Their sums satisfy one equation.
    families = []
    for u_sum in range(size // cols + 1):
        v_sum, rem = divmod(size - cols * u_sum, rows)
        if rem:
            continue
        row_options = tuple(tuple(cols * u + v_sum for u in entries)
                            for entries in residue_vectors(u_sum, 2, rows))
        col_options = tuple(tuple(rows * v + u_sum for v in entries)
                            for entries in residue_vectors(v_sum, 3, cols) if min(entries) == 0)
        families.append((row_options, col_options))
    return families


def constraints(prime, exponent, orders):
    return tuple(forced_modulus(orders, prime**level) for level in range(1, exponent + 1))


@lru_cache(None)
def accepts_margin(prime, size, moduli, counts):
    # Complete the unknown levels of the residue tree below this marginal.
    depth = 0
    while prime**depth < len(counts):
        depth += 1
    assert prime**depth == len(counts)
    masses = tuple(range(size + 1))
    for modulus in reversed(moduli[depth:]):
        masses = parent_masses(prime, size, masses, modulus)
    if any(v not in masses for v in counts):
        return False
    # Verify each known group of siblings, using numeric residue order.
    for level in reversed(range(depth)):
        width = prime**level
        groups = [counts[i::width] for i in range(width)]
        modulus = moduli[level]
        for children in groups:
            diff = (x - children[0] for x in children[1:])
            if any((d % modulus if modulus else d) != 0 for d in diff):
                return False
        counts = tuple(map(sum, groups))
    return True


def separable_possible(orders):
    mod2 = constraints(2, 3, orders)
    mod3 = constraints(3, 2, orders)
    for rows, cols in product((2, 4, 8), (3, 9)):
        mixed = {a * b for a in divs(rows)[1:] for b in divs(cols)[1:]}
        if not mixed.issubset(orders):
            continue
        if not any(any(accepts_margin(2, 30, mod2, v) for v in row_options)
                   and any(accepts_margin(3, 30, mod3, v) for v in col_options)
                   for row_options, col_options in marginal_families(30, rows, cols)):
            return False
    return True


def primary_excluded(orders):
    return any(not possible_mass(30, p, e, orders) for p, e in ((2, 3), (3, 2)))


def excluded(orders):
    return primary_excluded(orders) or not separable_possible(orders)


def report():
    local_orders = divs(72)[1:]
    minimal = minimal_bad(30)
    exact = [z for k in range(len(local_orders) + 1)
             for z in combinations(local_orders, k)
             if permitted(30, z) and any(set(b) <= set(z) for b in minimal)]
    ruled_out = [z for z in exact if excluded(z)]
    return {'minimal_obstructions': len(minimal),
            'excluded_minimal_obstructions': [z for z in minimal if excluded(z)],
            'admissible_bad_exact_supports': len(exact),
            'excluded_by_primary_margins_alone': sum(primary_excluded(z) for z in exact),
            'excluded_exact_supports': len(ruled_out)}


if __name__ == '__main__':
    import json
    print(json.dumps(report(), indent=2))
