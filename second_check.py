#!/usr/bin/env python3
"""Second check for the note "Prices for two matroid buyers: paving matroids and small rank".  It shares no code with verify.py.

Python 3.8 or later, no packages, no data files.  The last line is CONFIRMED, or an assertion fails.
Items are 0, 1, 2, ..., a set of items is an integer (bit i stands for item i), a matroid is a pair (items, set of bases).

 a. the example of the introduction, all 720 orders of the prices,
 b. the statements behind Theorems 1.2, 1.3 and 1.4 for ALL closest pairs of random matroids, from the definition of the digraph,
 c. the weighted form (Corollary 1.5) for random weights,
 d. the finite part of Theorem 1.3 by a complete search that does not use rank4.json,
 e. the example of Section 6 with vectors modulo 2.
"""
import random
from itertools import combinations, permutations, product

rnd = random.Random(12)
BIT = [1 << i for i in range(16)]


def bits(x):
    return [i for i in range(16) if x >> i & 1]


def size(x):
    return bin(x).count("1")


def subsets(n, r):
    return [sum(BIT[i] for i in c) for c in combinations(range(n), r)]


# random matroids ----------------------------------------------------------------------------------------------------------------------
def paving(n, r):
    lines = []
    for _ in range(rnd.choice((4, 25, 100))):
        x = sum(BIT[i] for i in rnd.sample(range(n), min(n, r + rnd.choice((0, 0, 1)))))
        if all(size(x & y) < r - 1 for y in lines):
            lines.append(x)
    return {b for b in subsets(n, r) if all(b & ~x for x in lines)}


def independent_mod2(vectors):
    basis = []
    for v in vectors:
        for b in basis:
            v = min(v, v ^ b)
        if v == 0:
            return False
        basis.append(v)
    return True


def binary(n, r):
    v = [rnd.randrange(1 << r) if rnd.random() < 0.7 else BIT[rnd.randrange(r)] for _ in range(n)]
    return {b for b in subsets(n, r) if independent_mod2([v[i] for i in bits(b)])}


def transversal(n, r):
    """bases: sets that can be matched to r random sets"""
    families = [[i for i in range(n) if rnd.random() < 0.5] for _ in range(r)]
    found = {0}
    for f in families:
        found = {x | BIT[i] for x in found for i in f if not x & BIT[i]}
    return found


def one_bound(n, r):
    h, c = rnd.randrange(1 << n), rnd.randrange(r + 1)
    return {b for b in subsets(n, r) if size(b & h) <= c}


def anything(n, r):
    kind = rnd.randrange(5)
    if kind == 4:
        return {(1 << n) - 1 - b for b in binary(n, n - r)}
    return (binary, transversal, paving, binary)[kind](n, r)


# the digraph --------------------------------------------------------------------------------------------------------------------------
def order(n, M, N, P, Q):
    """None if G(P,Q) has a directed cycle, otherwise prices that respect all arcs.  u -> v means that u has to be cheaper than v"""
    out = [0] * n
    for b, e in product(range(n), repeat=2):
        if P & BIT[b] and not P & BIT[e] and P ^ BIT[b] ^ BIT[e] in M:
            out[b] |= BIT[e]
        if Q & BIT[b] and not Q & BIT[e] and Q ^ BIT[b] ^ BIT[e] in N:
            out[e] |= BIT[b]
    left, price, level = (1 << n) - 1, {}, 20 * n
    while left:
        ends = [i for i in bits(left) if not out[i] & left]            # these can be the dearest of the items that are left
        if not ends:
            return None
        for i in ends:
            price[i] = level + i
            left ^= BIT[i]
        level -= 20
    return price


def closest(M, N):
    common = sorted(M & N)
    k = min(size(a & b) for a in common for b in common)
    return k, [(a, b) for a in common for b in common if size(a & b) == k]


# a ------------------------------------------------------------------------------------------------------------------------------------
ROAD = ["AB", "AC", "AD", "BC", "BD", "CD"]
TOWN = {"A": 1, "B": 2, "C": 4, "D": 8}
trees = {b for b in subsets(6, 3) if independent_mod2([TOWN[ROAD[i][0]] ^ TOWN[ROAD[i][1]] for i in bits(b)])}
color = {b for b in subsets(6, 3) if all(size(b & c) == 1 for c in (BIT[0] | BIT[5], BIT[1] | BIT[4], BIT[2] | BIT[3]))}


def works(first, second, price, full):
    for A, B in ((first, second), (second, first)):
        cost = {b: sum(price[i] for i in bits(b)) for b in A}
        low = min(cost.values())
        if any(cost[b] == low and full ^ b not in B for b in A):
            return False
    return True


assert works(trees, color, [4, 1, 2, 5, 6, 3], 63) and not works(trees, color, [1] * 6, 63)
good = sum(works(trees, color, [2 ** i for i in p], 63) for p in permutations(range(6)))
assert len(trees) == 16 and len(color) == 8 and good == 48
print("a. Example of the introduction: %d of the 720 orders of the prices work." % good)

# b ------------------------------------------------------------------------------------------------------------------------------------
tested = [0] * 4
cycles = [0] * 4
for n, r, tries in ((5, 2, 100), (6, 3, 4500), (7, 3, 1000), (7, 4, 1000), (8, 4, 100)):
    for _ in range(tries):
        for kind in range(3):
            M, N = (paving, one_bound, anything)[kind](n, r), anything(n, r)
            if kind == 2 and n == 6 and rnd.random() < 0.5:          # the spanning trees of the six roads, a source of difficult cases
                M = trees
            if not M & N:
                continue
            k, pairs = closest(M, N)
            if k == 0 or len(pairs) > 700:
                continue
            ok = {pq: order(n, M, N, *pq) is not None for pq in pairs}
            cycles[kind] += not all(ok.values())
            tested[kind] += 1
            if kind == 0:                                            # paving: every first member P has a second member Q without a cycle
                assert all(any(ok[p, q] for (p2, q) in pairs if p2 == p) for p in {p for p, q in pairs})
            elif kind == 1:                                          # one bound: no cycle at all
                assert all(ok.values())
            else:                                                    # rank at most 4: G(P,Q) or G(Q,P) has no cycle
                assert all(ok[p, q] or ok[q, p] for p, q in pairs)
assert min(tested[:3]) > 300 and cycles[0] > 2 and cycles[2] > 5, (tested, cycles)
print("b. All closest pairs of %d pairs with a paving matroid, %d with one bound, %d with any two matroids of rank at most 4." % tuple(tested[:3]))


# c ------------------------------------------------------------------------------------------------------------------------------------
def weighted(n, M1, M2, w1, w2):
    """prices for Conjecture 1.6 of the source from a splitting of the weights, as in its Theorem 1.7; then both conditions are tested"""
    full = (1 << n) - 1
    N = {full ^ b for b in M2}
    w = [a - b for a, b in zip(w1, w2)]
    value = {b: sum(w[i] for i in bits(b)) for b in M1 & N}
    best = max(value.values())
    T = min(b for b in value if value[b] == best)
    q = [0] * n                                                      # w = q + (w - q): T is best for q in M1 and for w - q in N
    for _ in range(n + 1):
        for b, e in product(bits(T), bits(full ^ T)):
            if T ^ BIT[b] ^ BIT[e] in M1:
                q[e] = min(q[e], q[b])
            if T ^ BIT[b] ^ BIT[e] in N:
                q[b] = min(q[b], q[e] + w[b] - w[e])
    q1 = {b: sum(q[i] for i in bits(b)) for b in M1}
    q2 = {b: sum(w[i] - q[i] for i in bits(b)) for b in N}
    A = {b for b in M1 if q1[b] == max(q1.values())}
    B = {b for b in N if q2[b] == max(q2.values())}
    assert T in A and T in B
    small = next((o for o in (order(n, A, B, *pq) for pq in closest(A, B)[1]) if o), None)
    assert small is not None
    big = 100000
    p = [big * (w1[i] - q[i]) + small[i] for i in range(n)]
    for X, Y, wx in ((M1, M2, w1), (M2, M1, w2)):
        gain = {b: sum(big * wx[i] - p[i] for i in bits(b)) for b in X}
        top = max(gain.values())
        for b in X:
            if gain[b] == top:
                assert full ^ b in Y
                own = b if X is M1 else full ^ b
                assert value[own] == best
    return len(A) < len(M1)


done = proper = 0
for n, r, tries in ((6, 3, 1500), (7, 3, 500), (7, 4, 500), (8, 4, 100)):
    for _ in range(tries):
        M1, M2 = paving(n, r), anything(n, n - r)
        if rnd.random() < 0.5:                                       # the dual of a paving matroid as well
            M1 = {(1 << n) - 1 - b for b in paving(n, n - r)}
        if any((1 << n) - 1 - b in M2 for b in M1):
            top = rnd.choice((1, 2, 5))
            proper += weighted(n, M1, M2, [rnd.randrange(top + 1) for _ in range(n)], [rnd.randrange(top + 1) for _ in range(n)])
            done += 1
assert done > 500 and proper > 200, (done, proper)
print("c. Weighted form: prices found and tested for %d random pairs with weights." % done)


# d ------------------------------------------------------------------------------------------------------------------------------------
class Search:
    """Looks for all pairs of matroids of rank 4 on n items with the given facts, in which no two common bases meet in fewer than k items.

    The 4-sets are numbered.  yes[w] and no[w] are the sets that are known to be bases and known to be no bases of matroid w (bit sets of
    numbers).  For a 3-set t let f consist of t and all y for which t + y is known to be no basis.  Three rules are used.
      1. If f contains a basis, then t is dependent (otherwise t could be extended from this basis), and no t + y is a basis.
      2. If some t + y is a basis, then f has rank 3, and no 4-set inside f is a basis.
      3. If some t + y is a basis and f + z contains a basis, then t + z is a basis.
    If all exchanges that the known bases ask for are present, then the known bases form two matroids and the lemma is refuted."""

    def __init__(self, n, k, facts):
        self.sets = subsets(n, 4)
        number = {b: 1 << i for i, b in enumerate(self.sets)}
        self.inside = [sum(number[b] for b in self.sets if not b & ~f) for f in range(1 << n)]
        self.plus = {}
        for t in subsets(n, 3):
            more = [(BIT[y], number[t | BIT[y]]) for y in range(n) if not t & BIT[y]]
            self.plus[t] = more, sum(num for _, num in more)
        self.far = [sum(number[c] for c in self.sets if size(b & c) < k) for b in self.sets]
        self.nodes = 0
        yes, no = [0, 0], [0, 0]
        for w, b, v in facts:
            (yes if v else no)[w] |= number[b]
        state = self.follow(yes, no)
        if state:
            self.branch(*state)

    def members(self, mask):
        while mask:
            low = mask & -mask
            yield low.bit_length() - 1
            mask ^= low

    def follow(self, yes, no):
        """all consequences of the rules and of the condition on common bases; None if there is a contradiction"""
        yes, no = yes[:], no[:]
        while True:
            before = yes + no
            for w in (0, 1):
                for t, (more, every) in self.plus.items():
                    f = t
                    for y, num in more:
                        if no[w] & num:
                            f |= y
                    if yes[w] & self.inside[f]:
                        no[w] |= every
                    elif yes[w] & every:
                        no[w] |= self.inside[f]
                        for y, num in more:
                            if not f & y and yes[w] & self.inside[f | y]:
                                yes[w] |= num
                if yes[w] & no[w]:
                    return None
            for i in self.members(yes[0] & yes[1]):
                no[0] |= self.far[i] & yes[1]
                no[1] |= self.far[i] & yes[0]
            if yes[0] & no[0] or yes[1] & no[1]:
                return None
            if yes + no == before:
                return yes, no

    def questions(self, yes, no):
        """4-sets that could settle an exchange that two known bases ask for, the most urgent ones first"""
        votes = {}
        for w in (0, 1):
            known = [self.sets[i] for i in self.members(yes[w])]
            for b in known:
                for x in bits(b):
                    t = b ^ BIT[x]
                    more = self.plus[t][0]
                    f = t + sum(y for y, num in more if no[w] & num)
                    done = sum(y for y, num in more if yes[w] & num)
                    for rest in {c & ~f for c in known if not c & (BIT[x] | done)}:
                        for y, num in more:
                            if rest & y:
                                votes[w, num] = votes.get((w, num), 0) + 5.0 ** -size(rest)
        assert votes, "the lemma fails"
        return sorted(sorted(votes), key=votes.get, reverse=True)[:50]

    def branch(self, yes, no):
        """asks whether one 4-set is a basis or not and goes on in both cases"""
        self.nodes += 1
        best = None
        for w, num in self.questions(yes, no):
            two = []
            for v in (1, 0):
                y2, n2 = yes[:], no[:]
                (y2 if v else n2)[w] |= num
                two.append(self.follow(y2, n2))
            if two[0] is None or two[1] is None:                     # only one answer is possible
                return self.branch(*(two[0] or two[1])) if two[0] or two[1] else None
            gain = [sum(size(x) for x in s[0] + s[1]) for s in two]
            if best is None or gain[0] * gain[1] > best[0]:
                best = gain[0] * gain[1], two
        for s in best[1]:
            self.branch(*s)


def cycles_on(old):
    """alternating cycles x e x' e' ... with x in {0, 1} and e among the old items of R (numbered from 0) or new ones"""
    out = [((x, e),) for x in (0, 1) for e in range(old + 1)]
    return out + [((0, e), (1, f)) for e in range(old + 1) for f in range(old + 2) if e != f and (f <= old or e == old)]


def all_cases():
    """(k, first cycle, second cycle, number of items of B and of A in the sets B1 and A1 of the note, only for k = 1)"""
    for s, t in product((1, 2), repeat=2):
        yield 1, ((0, 0),), ((0, 1),), (s, t)
    for m in (1, 2):
        for two in cycles_on(m):
            yield 2, tuple((i, i) for i in range(m)), two, None


number = nodes = 0
for k, one, two, split in all_cases():
    start = 8 - k                                                    # X = 0..k-1, P = 0..3, Q = X and 4..7-k, R = 8-k, ...
    n = start + 1 + max(e for _, e in one + two)
    P, Q = 15, (1 << k) - 1 | sum(BIT[i] for i in range(4, start))
    facts = [(0, P, 1), (0, Q, 1), (1, P, 1), (1, Q, 1)]
    for cyc, A, B in ((one, P, Q), (two, Q, P)):
        for i, (x, e) in enumerate(cyc):
            facts += [(0, A ^ BIT[x] ^ BIT[start + e], 1), (1, B ^ BIT[cyc[(i + 1) % len(cyc)][0]] ^ BIT[start + e], 1)]
    if split:                                                        # A = 1, 2, 3 and B = 4, 5, 6 are cut into A1, A2 and B1, B2
        A1, B1 = sum(BIT[1 + i] for i in range(split[1])), sum(BIT[4 + i] for i in range(split[0]))
        for w, flat in ((0, B1 | BIT[7]), (1, 14 ^ A1 | BIT[7]), (0, A1 | BIT[8]), (1, 112 ^ B1 | BIT[8])):
            facts += [(w, b, 0) for b in subsets(9, 4) if b & flat == flat]
    nodes += Search(n, k, facts).nodes
    number += 1
assert number == 24
print("d. Rank 4: complete search in all %d cases, no pair of matroids found, %d branchings." % (number, nodes), flush=True)

# e ------------------------------------------------------------------------------------------------------------------------------------
#        b    p    q    e    s    t    p'   q'   e'   s'   t'
first = "12", "13", "14", "23", "24", "34", "15", "16", "25", "26", "56"
second = "12", "24", "13", "13", "24", "23", "26", "15", "15", "26", "25"
M, N = ({b for b in subsets(11, 5) if independent_mod2([BIT[int(g[i][0])] | BIT[int(g[i][1])] for i in bits(b)])} for g in (first, second))
k, pairs = closest(M, N)
P, Q = 0b11000000111, 0b00011110001
assert k == 1 and len(M & N) == 32 and (P, Q) in pairs
assert order(11, M, N, P, Q) is None and order(11, M, N, Q, P) is None
free = sum(order(11, M, N, *pq) is not None for pq in pairs)
assert 0 < free < len(pairs)
print("e. Example of Section 6: %d closest pairs (P,Q), %d of them without a directed cycle." % (len(pairs), free))
print("CONFIRMED")
