"""N = 36p, p >= 11 prime: layer profiles that the block-spectrum congruences allow.
Only m = p*k <= 36 can have an unbalanced side. Run from the repository root."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("c", "scripts/check-n36p-complements.py"); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
cap = c.cap
open_total = 0
def parts(total, n, lo, hi):
    if n == 0:
        if total == 0: yield ()
        return
    for v in range(lo, min(hi, total) + 1):
        for rest in parts(total - v, n - 1, v, hi):
            yield (v,) + rest
for p in (11, 13, 17, 19, 23, 29, 31):
    for k in (2, 3, 6):
        m = p * k
        if m > 36:
            q_ok = [q for q in range(1, k + 1) if (k - q) % p == 0]
            print(p, k, m, 'm>36: both sides balanced, allowed q =', q_ok); continue
        c = cap(m); surv = []
        for q in range(1, k + 1):
            sides = list(parts(m, p, q, c))
            for a in sides:
                for b in sides:
                    if all((x*y - k*q) % m == 0 and x*y >= k*q for x in set(a) for y in set(b)):
                        if not (len(set(a)) == 1 and len(set(b)) == 1 and q == k):
                            surv.append((q, a, b))
        print(p, k, m, 'cap', c, 'open:', surv)
        open_total += len(surv)
if open_total:
    print(f'FAILED: {open_total} unexpected profile(s)')
    sys.exit(1)
print('OK')
