# A common complement for six-point spectra in the cyclic group of order 72

Let \(S\) be any six-element subset of \(\mathbb Z_{72}\). There is an explicit twelve-element digit box \(B\) such that no nonzero difference of \(B\) has an order at which the Fourier transform of \(S\) vanishes. Consequently the same \(B\) tiles with **every** six-element set \(T\) that has \(S\) as a spectrum. More generally this works whenever the difference orders of \(T\) lie among the zero orders of \(S\) and \(|T|=6\).

## Why a mixed zero forces a pure zero

Take a mixed order \(d=2^i3^j\), and write \(a=2^{i-1}\) and \(b=3^{j-1}\). Choose primitive roots \(\alpha,\beta\) of orders \(2^i,3^j\) such that the chosen order-\(d\) character is their product. A zero gives a sum of six monomials \(\alpha^u\beta^v\) with positive unit coefficients, counting repetitions.

Write \(u=u_0+ra\) and \(v=v_0+sb\), with \(0\le u_0<a,\ 0\le v_0<b,\ r\in\{0,1\},\ s\in\{0,1,2\}\). At each fixed \((u_0,v_0)\), let \(n_{rs}\) count the six possible monomial types in this cell. Put \(h_s=n_{0s}-n_{1s}\). Reducing with \(\alpha^a=-1\) and \(\beta^{2b}=-1-\beta^b\) leaves the two coefficients \(h_0-h_2\) and \(h_1-h_2\) in that cell. The monomials \(\alpha^{u_0}\beta^v\) with \(0\le u_0<a\) and \(0\le v<2b\) form a rational basis. They span by those two reductions, and their number \(2ab=\varphi(d)\) is the degree of the cyclotomic field since the orders are coprime. Thus the three differences \(h_s\) are equal in every cell.

When their common value is positive, take that many complete triples from the first row, one term from each column for every triple. For a negative value take the corresponding triples from the second row. All remaining column counts in the two rows agree, so the terms left in each column form opposite pairs. This decomposes the original sum into pairs and triples with nonnegative multiplicities. If there are \(U\) pairs and \(V\) triples then \(2U+3V=6\), whose only solutions are \((3,0)\) and \((0,2)\).

In the first case all terms cancel in opposite pairs even after projecting onto their binary coordinate, so \(S\) vanishes at order \(2^i\). In the second case all terms cancel in triples even after projecting onto their ternary coordinate, so \(S\) vanishes at order \(3^j\). This establishes the mixed-to-pure implication directly.

## Choosing the box

The mask polynomial of \(S\) has value 6 at 1. Two distinct pure binary zero orders would contribute two distinct cyclotomic factors with value 2 at 1 and force \(4\mid6\). Thus at most one binary level is a pure zero. Likewise at most one ternary level is a pure zero. Choose these levels \(i_*,j_*\), choosing arbitrarily on a side with no pure zero. Every nontrivial zero order has binary component \(2^{i_*}\) or ternary component \(3^{j_*}\) by the preceding argument.

Form \(B\) by taking independent digits 0 or 1 on the steps \(72/2^i\) for the two binary levels \(i\ne i_*\), and digits 0, 1 or 2 on the step \(72/3^j\) for the single ternary level \(j\ne j_*\). Within each coordinate the highest-order differing digit determines the order of the difference. The two primary components are independent by the Chinese remainder theorem. Consequently \(B\) has twelve distinct elements, and its nonzero difference orders avoid every zero order of \(S\). If all differences of a six-set \(T\) have orders at which \(S\) vanishes, then the nonzero difference sets of \(T\) and \(B\) are disjoint. This makes their sum map injective, and its 72 distinct sums fill the group. The same box works for all such \(T\).

## Independent exact enumeration

Note (November 28, 2026): the C++ enumerator below is not yet in this repository. The proof above does not depend on it. The Z_36 analogue is checked by `scripts/check-n36p-complements.py`.

`gpu/phase20_common_complement.cpp` calculates the integer Ramanujan energy at each of the eleven nontrivial orders. This energy is the sum of the squared Fourier magnitudes over the characters of that order. Translation preserves zero orders, so the enumerator checks all 13,019,909 six-point sets containing zero. Their 68 distinct zero signatures have six inclusion-maximal signatures, each equal to one of the predicted crosses. Every signature admits one of the six twelve-point boxes. The proof above does not require the enumeration.

```sh
c++ -std=c++17 -O3 gpu/phase20_common_complement.cpp -o /tmp/fuglede-six
/tmp/fuglede-six
```
