#!/usr/bin/env python3
"""First check for the note "Prices for two matroid buyers: paving matroids and small rank".

Python 3.8 or later, no packages.  Needs the file rank4.json in the same folder.  The last line is CONFIRMED, or the program stops with an error.

A matroid is stored as the set of its bases, and a basis is a frozenset of items.  The program checks
 1. the example of the introduction (six roads between four towns),
 2. Theorem 1.2: the algorithm in the proof finds prices for random pairs of matroids, one of them paving, and both conditions of the
    conjecture are then tested directly for all cheapest bases,
 3. the finite part of Theorem 1.3: for each of the 24 cases rank4.json has some instances of the matroid axioms and a decision tree,
    and the program checks that the instances are correct and that every branch of the tree ends in a contradiction,
 4. the example of Section 6 (two graphs with 11 edges).
"""
import json
import os
import random
import sys
from itertools import combinations


def need(ok, text):
    if not ok:
        sys.exit("ERROR: " + text)


def prices_work(items, first, second, price):
    """both conditions of the conjecture: whoever comes first and takes a cheapest basis leaves a basis for the other one"""
    for mine, other in ((first, second), (second, first)):
        least = min(sum(price[s] for s in b) for b in mine)
        for b in mine:
            if sum(price[s] for s in b) == least and items - b not in other:
                return False
    return True


# 1. ---------------------------------------------------------------------------------------------------------------------------------
def spanning_trees(ends, names):
    """all spanning trees of the graph with the edges ends[name] = (vertex, vertex), as sets of names"""
    towns = sorted({v for e in ends.values() for v in e})
    out = set()
    for c in combinations(sorted(names), len(towns) - 1):
        group = {v: v for v in towns}
        for s in c:
            a, b = group[ends[s][0]], group[ends[s][1]]
            if a == b:
                break
            for v in towns:
                if group[v] == a:
                    group[v] = b
        else:
            out.add(frozenset(c))
    return out


roads = {"AB": 4, "AC": 1, "AD": 2, "BC": 5, "BD": 6, "CD": 3}
items = frozenset(roads)
trees = spanning_trees({r: (r[0], r[1]) for r in roads}, roads)
colors = {frozenset((x, y, z)) for x in ("AB", "CD") for y in ("AC", "BD") for z in ("AD", "BC")}
need(len(trees) == 16 and len(colors) == 8, "number of trees or color sets")
need(prices_work(items, trees, colors, roads), "prices of the example")
need(not prices_work(items, trees, colors, {r: 1 for r in roads}), "equal prices should not work")
need(frozenset(("AB", "BC", "CD")) in trees and items - {"AB", "BC", "CD"} not in colors, "the path A-B-C-D")
print("1. Example of the introduction: the prices work, equal prices do not.")


# 2. ---------------------------------------------------------------------------------------------------------------------------------
def random_paving(S, r):
    """paving matroid of rank r: the r-sets that are not contained in one of some big sets, any two of which share at most r-2 items"""
    big = []
    for _ in range(random.choice([5, 20, 60, 150])):
        h = frozenset(random.sample(sorted(S), min(len(S), r + random.choice([0, 0, 0, 1, 2]))))
        if all(len(h & g) <= r - 2 for g in big):
            big.append(h)
    return {frozenset(c) for c in combinations(sorted(S), r) if not any(set(c) <= h for h in big)}


def random_linear(S, r):
    """bases among random columns over the integers modulo 2, 3 or 5"""
    p, zero = random.choice([2, 2, 3, 5]), random.choice([0, 30, 55])
    col = {s: [0 if random.randrange(100) < zero else random.randrange(p) for _ in range(r)] for s in S}
    out = set()
    for c in combinations(sorted(S), r):
        m = [col[s][:] for s in c]
        for i in range(r):
            q = next((t for t in range(i, r) if m[t][i]), None)
            if q is None:
                break
            m[i], m[q] = m[q], m[i]
            inv = pow(m[i][i], p - 2, p)
            for t in range(i + 1, r):
                f = m[t][i] * inv % p
                m[t] = [(a - f * b) % p for a, b in zip(m[t], m[i])]
        else:
            out.add(frozenset(c))
    return out


def find_prices(S, M, N, count):
    """the algorithm in the proof of Theorem 1.2.  M paving, N arbitrary, both given by their bases, with a common basis"""
    common = sorted((b for b in M if b in N), key=sorted)
    P = random.choice(common)
    Q = random.choice(common)
    for _ in range(1000):
        X, R = P & Q, S - P - Q
        if P == Q:                                                   # start with two different common bases if there are two
            others = [b for b in common if b != P]
            if not others:
                break
            Q = random.choice(others)
            continue
        arcs = sorted((b, e) for e in R for b in X if Q - {b} | {e} in N)
        closer = [(b, e) for b, e in arcs if Q - {b} | {e} in M]
        if closer:                                                   # Step 1
            b, e = closer[0]
            Q = Q - {b} | {e}
            continue
        two = [(u, v) for u in arcs for v in arcs if u[0] < v[0]]
        if two:                                                      # Step 2
            (b, e), (c, f) = two[0]
            Q = Q - {b, c} | {e, f}
            need(e != f and Q in M and Q in N, "Step 2")
            count["step 2"] += 1
            continue
        cycles = [(b, e) for b, e in arcs if P - {b} | {e} in M]
        if not cycles:                                               # Step 3: no directed cycle
            break
        b, e = cycles[0]
        if P - {b} | {e} in N:
            P = P - {b} | {e}
            continue
        partner = [x for x in sorted(Q - P) if P - {b} | {x} in N and Q - {x} | {e} in N]
        need(partner, "Step 4: no partner")                          # Step 4
        x = partner[0]
        Q = Q - {x} | {e}
        need(Q in M, "Step 4: not a basis of M")
        count["step 4"] += 1
        if P - {b} | {x} in M:
            P = P - {b} | {x}
    else:
        sys.exit("ERROR: the algorithm does not stop")
    cheaper = {s: set() for s in S}                                  # cheaper[y]: items that have to be cheaper than y
    for b in P:
        for e in S - P:
            if P - {b} | {e} in M:
                cheaper[e].add(b)
    for b in Q:
        for e in S - Q:
            if Q - {b} | {e} in N:
                cheaper[b].add(e)
    price, left = {}, set(S)
    while left:
        free = sorted(s for s in left if not cheaper[s] & left)
        need(free, "directed cycle")
        price[free[0]] = len(price) + 1
        left.remove(free[0])
    return price


random.seed(2026)
done, count = 0, {"step 2": 0, "step 4": 0}
for n, r, tries in ((6, 3, 9000), (7, 3, 2500), (7, 4, 2500), (8, 3, 500), (8, 4, 500), (9, 4, 100)):
    S = frozenset(range(n))
    for _ in range(tries):
        M1 = random_paving(S, r)
        kind = random.randrange(4)                                   # the other matroid has rank n - r
        M2 = random_linear(S, n - r) if kind < 2 else {S - b for b in random_linear(S, r)} if kind == 2 else random_paving(S, n - r)
        dual2 = {S - b for b in M2}
        if not any(b in dual2 for b in M1):
            continue
        p = find_prices(S, M1, dual2, count)
        need(prices_work(S, M1, M2, p), "prices found by the algorithm")
        minus = {s: -p[s] for s in S}                                # the same for the two dual matroids: change all signs
        need(prices_work(S, {S - b for b in M1}, dual2, minus), "dual matroids")
        done += 1
need(done > 1000 and count["step 2"] > 0 and count["step 4"] > 20, "too few random pairs: %d %r" % (done, count))
print("2. Paving matroids: %d random pairs, prices found and tested for all of them (Step 2 used %d times, Step 4 %d times)."
      % (done, count["step 2"], count["step 4"]))


# 3. ---------------------------------------------------------------------------------------------------------------------------------
def all_cases():
    """k = |P n Q|, first cycle x1 e1 x2 e2 .. in a normal form, second cycle: any alternating cycle on X and on old or new items of R.
    For k = 1 the cycles are 07 and 08, and the sizes of the sets B1 and A1 (see the note) are given: 1 or 2 each"""
    for sizes in ("11", "12", "21", "22"):
        yield 1, "07", "08", sizes
    R = "6789"
    for m in (1, 2):
        first = "0617"[:2 * m]
        for x in "01":                                               # second cycle with two vertices
            for y in range(m + 1):
                yield 2, first, x + R[y], ""
        for y in range(m + 1):                                       # second cycle with four vertices, it can start at 0
            for z in range(m + 1 + (y == m)):
                if z != y:
                    yield 2, first, "0" + R[y] + "1" + R[z], ""


def check_case(k, first, second, sizes, case):
    """refutes: M, N of rank 4 with common bases P = 0123 and Q, |P n Q| = k least possible, first cycle in G(P,Q), second in G(Q,P)"""
    P = frozenset("0123")
    X = frozenset("01"[:k])
    Q = X | frozenset("4567"[:4 - k])
    facts = [("M", P, True), ("M", Q, True), ("N", P, True), ("N", Q, True)]
    for cycle, A, B in ((first, P, Q), (second, Q, P)):
        xs, es = cycle[0::2], cycle[1::2]
        for i in range(len(xs)):
            facts.append(("M", A - {xs[i]} | {es[i]}, True))         # arc x -> e: exchange in M at A
            facts.append(("N", B - {xs[(i + 1) % len(xs)]} | {es[i]}, True))  # arc e -> next x: exchange in N at B
    if k == 1:                                                       # 7 is spanned by B1 in M and by A2 in N, 8 by A1 in M and by B2 in N
        s, t = int(sizes[0]), int(sizes[1])
        for w, spanned in (("M", "456"[:s] + "7"), ("N", "123"[t:] + "7"), ("M", "123"[:t] + "8"), ("N", "456"[s:] + "8")):
            facts += [(w, frozenset(T), False) for T in combinations("012345678", 4) if set(spanned) <= set(T)]
    clauses = []                                                     # a clause is a list of (matroid, set, value), one of them holds
    for line in case["exchange"]:                                    # basis exchange: U, V bases, x in U \ V, then U - x + y is a basis for some y
        w, u, v, x = line.split()
        U, V = frozenset(u), frozenset(v)
        need(w in "MN" and len(U) == len(V) == 4 and x in U - V, "instance of the exchange axiom")
        clauses.append([(w, U, False), (w, V, False)] + [(w, U - {x} | {y}, True) for y in V - U])
    for line in case["pairs"]:                                       # no two common bases meet in fewer than k elements
        U, V = map(frozenset, line.split())
        need(len(U) == len(V) == 4 and len(U & V) < k, "instance of the condition on common bases")
        clauses.append([("M", U, False), ("N", U, False), ("M", V, False), ("N", V, False)])
    where = {}
    for c in clauses:
        for w, T, value in c:
            where.setdefault((w, T, value), []).append(c)
    known, trail = {}, []

    def assume(w, T, value):
        """adds a fact and everything that follows by looking at one clause at a time.  False means contradiction"""
        if (w, T) in known:
            return known[w, T] == value
        known[w, T] = value
        trail.append((w, T))
        i = len(trail) - 1
        while i < len(trail):
            w, T = trail[i]
            i += 1
            for c in where.get((w, T, not known[w, T]), ()):         # clauses in which this fact makes one possibility false
                open_ = [q for q in c if (q[0], q[1]) not in known]
                if len(open_) > 1 or any(known.get((q[0], q[1])) == q[2] for q in c):
                    continue
                if not open_:
                    return False
                known[open_[0][0], open_[0][1]] = open_[0][2]
                trail.append((open_[0][0], open_[0][1]))
        return True

    def undo(size):
        while len(trail) > size:
            del known[trail.pop()]

    def refuted(tree):
        """a tree is ["M0123", left, right]: in the left part 0123 is a basis of M, in the right part it is not; 0 = contradiction reached"""
        nonlocal leaves
        need(tree != 0, "a branch does not end in a contradiction")
        need(len(tree) == 3 and tree[0][0] in "MN" and len(tree[0]) == 5, "form of a tree")
        w, T = tree[0][0], frozenset(tree[0][1:])
        for value, part in ((True, tree[1]), (False, tree[2])):
            size = len(trail)
            if assume(w, T, value):
                refuted(part)
            else:
                leaves += 1
            undo(size)

    leaves = 0
    if not all(assume(*f) for f in facts) or not all(assume(*c[0]) for c in clauses if len(c) == 1):
        return 1
    refuted(case["tree"])
    return leaves


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rank4.json"), encoding="utf-8") as f:
    cases = {(c["k"], c["first"], c["second"], c["sizes"]): c for c in json.load(f)["cases"]}
wanted = list(all_cases())
need(len(wanted) == len(set(wanted)) == 24 and set(wanted) == set(cases), "list of cases")
sizes = [(check_case(*w, cases[w]), len(cases[w]["exchange"]) + len(cases[w]["pairs"])) for w in wanted]
print("3. Rank 4: all 24 cases are contradictory (%d instances of the axioms, %d branches)." % (sum(s[1] for s in sizes), sum(s[0] for s in sizes)))

# 4. ---------------------------------------------------------------------------------------------------------------------------------
G = dict(b=(1, 2), p=(1, 3), q=(1, 4), e=(2, 3), s=(2, 4), t=(3, 4), P=(1, 5), Q=(1, 6), E=(2, 5), S=(2, 6), T=(5, 6))       # capital = with a prime
H = dict(b=(1, 2), p=(2, 4), q=(1, 3), e=(1, 3), s=(2, 4), t=(2, 3), P=(2, 6), Q=(1, 5), E=(1, 5), S=(2, 6), T=(2, 5))
M, N = spanning_trees(G, G), spanning_trees(H, H)
common = [t for t in M if t in N]
half = [spanning_trees({s: g[s] for s in "bpqest"}, "bpqest") for g in (G, H)]
need(half[0] & half[1] == {frozenset(t) for t in ("bpq", "bpt", "bes", "bst", "pet", "qst")}, "common spanning trees of one half")
P, Q = frozenset("bpqST"), frozenset("bstPQ")
need(len(common) == 32 and all(u & v for u in common for v in common), "common spanning trees")
need(P in common and Q in common and P & Q == {"b"}, "P and Q")
for A, B, e in ((P, Q, "e"), (Q, P, "E")):
    need(A - {"b"} | {e} in M and B - {"b"} | {e} in N, "directed cycle b -> e -> b")
P, Q = frozenset("bpqPQ"), frozenset("besES")
rest = frozenset(G) - P - Q
need(P in common and Q in common and P & Q == {"b"} and not any(P - {"b"} | {x} in M and Q - {"b"} | {x} in N for x in rest), "a pair without a cycle")
print("4. Example of Section 6: 32 common spanning trees, no two disjoint, both digraphs of P, Q have a cycle, another pair has none.")
print("CONFIRMED")
