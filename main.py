"""Futoshiki Blitz: fastest inequality grid solver.

Reads a batch of Futoshiki puzzles from /input/<id>.in and writes the
solved grids to /output/<id>.out (stdin/stdout when run by hand).

Method: bitmask domains per cell; constraint propagation combining
singleton elimination in rows/columns, inequality bound arc-consistency
(carried through empty cells), longest-chain initial bounds, and
incremental hidden singles (only dirty rows/columns rescanned);
minimum-remaining-values branching. Tables are cached per grid size
across the batch.
"""
import glob
import os
import sys

_cache = {}


def _tables(N):
    t = _cache.get(N)
    if t:
        return t
    FULL = (1 << (N + 1)) - 2
    GT = [FULL & ~((1 << (v + 1)) - 1) for v in range(N + 2)]
    LT = [FULL & ((1 << v) - 1) for v in range(N + 2)]
    peers = []
    cell_units = []
    for r in range(N):
        for c in range(N):
            peers.append(tuple([r * N + cc for cc in range(N) if cc != c] +
                               [rr * N + c for rr in range(N) if rr != r]))
            cell_units.append((r, N + c))
    units = [tuple(r * N + c for c in range(N)) for r in range(N)] + \
            [tuple(r * N + c for r in range(N)) for c in range(N)]
    t = (FULL, GT, LT, peers, units, cell_units)
    _cache[N] = t
    return t


def solve_one(N, givens, ineqs):
    n2 = N * N
    FULL, GT, LT, peers, units, cell_units = _tables(N)
    less = [[] for _ in range(n2)]
    greater = [[] for _ in range(n2)]
    for a, b in ineqs:
        less[a].append(b)
        greater[b].append(a)
    # Longest inequality chains give each cell initial value bounds.
    lo = [1] * n2
    hi = [N] * n2
    for _ in range(N):
        for a, b in ineqs:
            if lo[b] <= lo[a]:
                lo[b] = lo[a] + 1
            if hi[a] >= hi[b]:
                hi[a] = hi[b] - 1
    dom = [(1 << g) if g else (FULL & GT[lo[i] - 1] & LT[hi[i] + 1])
           for i, g in enumerate(givens)]

    def propagate(dom, stack):
        inq = bytearray(n2)
        for i in stack:
            inq[i] = 1
        dirty = bytearray(2 * N)
        dirty_list = []
        for i in stack:
            r, u = cell_units[i]
            if not dirty[r]:
                dirty[r] = 1
                dirty_list.append(r)
            if not dirty[u]:
                dirty[u] = 1
                dirty_list.append(u)
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: eliminate from peers
                    nd_all = ~d
                    for p in peers[i]:
                        if dom[p] & d:
                            nd = dom[p] & nd_all
                            if nd == 0:
                                return False
                            dom[p] = nd
                            r, u = cell_units[p]
                            if not dirty[r]:
                                dirty[r] = 1
                                dirty_list.append(r)
                            if not dirty[u]:
                                dirty[u] = 1
                                dirty_list.append(u)
                            if not inq[p]:
                                stack.append(p)
                                inq[p] = 1
                # i < b  =>  b > min(i);  a < i  =>  a < max(i)
                g = GT[(d & -d).bit_length() - 1]
                for b in less[i]:
                    nd = dom[b] & g
                    if nd != dom[b]:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        r, u = cell_units[b]
                        if not dirty[r]:
                            dirty[r] = 1
                            dirty_list.append(r)
                        if not dirty[u]:
                            dirty[u] = 1
                            dirty_list.append(u)
                        if not inq[b]:
                            stack.append(b)
                            inq[b] = 1
                l = LT[d.bit_length() - 1]
                for a in greater[i]:
                    nd = dom[a] & l
                    if nd != dom[a]:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        r, u = cell_units[a]
                        if not dirty[r]:
                            dirty[r] = 1
                            dirty_list.append(r)
                        if not dirty[u]:
                            dirty[u] = 1
                            dirty_list.append(u)
                        if not inq[a]:
                            stack.append(a)
                            inq[a] = 1
            if not dirty_list:
                return True
            # Hidden singles, only in rows/columns touched since last scan.
            units_to_scan = dirty_list
            dirty_list = []
            dirty = bytearray(2 * N)
            found = False
            for u in units_to_scan:
                unit = units[u]
                once = 0
                more = 0
                for i in unit:
                    d = dom[i]
                    more |= once & d
                    once |= d
                singles = once & ~more
                while singles:
                    bit = singles & -singles
                    singles &= singles - 1
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                found = True
                                r, uu = cell_units[i]
                                if not dirty[r]:
                                    dirty[r] = 1
                                    dirty_list.append(r)
                                if not dirty[uu]:
                                    dirty[uu] = 1
                                    dirty_list.append(uu)
                                if not inq[i]:
                                    stack.append(i)
                                    inq[i] = 1
                            break
            if not found:
                return True

    def search(dom, propagate=propagate):
        best = -1
        bestc = 99
        bestd = 0
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < bestc:
                bestc = c
                best = i
                bestd = d
                if c == 2:
                    break
        if best < 0:
            return dom
        d = bestd
        while d:
            bit = d & -d
            d &= d - 1
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    if not propagate(dom, list(range(n2))):
        return None
    sol = search(dom)
    return [d.bit_length() - 1 for d in sol] if sol else None


def solve_batch(data):
    it = iter(map(int, data.split()))
    T = next(it)
    out = []
    for _ in range(T):
        N = next(it)
        K = next(it)
        givens = [next(it) for _ in range(N * N)]
        ineqs = []
        for _ in range(K):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            ineqs.append((r1 * N + c1, r2 * N + c2))
        sol = solve_one(N, givens, ineqs)
        for r in range(N):
            out.append(' '.join(map(str, sol[r * N:(r + 1) * N])))
    return '\n'.join(out) + '\n'


def main():
    sys.setrecursionlimit(10000)
    inputs = sorted(glob.glob('/input/*.in'))
    if inputs:
        with open(inputs[0], 'r', encoding='utf-8') as f:
            data = f.read()
        result = solve_batch(data)
        os.makedirs('/output', exist_ok=True)
        stem = os.path.splitext(os.path.basename(inputs[0]))[0]
        with open(os.path.join('/output', stem + '.out'), 'w',
                  encoding='utf-8', newline='') as f:
            f.write(result)
    else:
        sys.stdout.write(solve_batch(sys.stdin.read()))


if __name__ == '__main__':
    main()
