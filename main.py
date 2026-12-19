#!/usr/bin/env python3
"""32 road networks: fastest Python shortest paths, least CPU wins.

Own method, v2 (iterated after v1; every change benchmarked interleaved
against v1 on the build machine, Python 3.12):

  * Whole input parsed in one C pass: list(map(int, data.split())).
    Only when the total input is >= 8 MB do we try numpy's C parser
    instead: measured saving ~19 ms/MB vs ~110 ms import, so below
    that size the import would lose, and if numpy is absent we fall
    back to the stdlib parse.  At plausible hidden sizes (< 8 MB)
    numpy is never imported.
  * Roads are consumed from one sequential iterator over the parsed
    ints (itertools.islice + zip(seg, seg, seg)), so no slice copies
    of the edge segment are made.  Each road is stored as one packed
    int (w << 13) | v (v <= 4999 < 2^13), no tuple per road.
  * Heap entries and stored distances are the same packed int
    (dist << 13) | node.  Relaxing edge e from a settled entry x is
    then a single add: (x - u) + e == ((dist + w) << 13) | v, because
    x - u has zero low 13 bits and v < 2^13, so no carry leaks into
    the distance bits.  Improvement test and stale-entry test are
    plain int compares against the packed stored distance.
  * Small-weight maps (max w <= 256, tracked during the build with an
    early exit once the gate is exceeded, so large-weight maps pay
    ~nothing) and reasonably dense maps (M >= 2N) use a bucket
    Dijkstra keyed by exact distance (dict of lists + a heap of the
    distinct distances present): exact for any weights, and measured
    11-15% faster than the packed heap when weights are small, where
    many nodes share a distance.  The gate is a performance heuristic
    only; correctness never depends on it.
  * Reachable count and distance sum accumulate when a node settles;
    pushes happen only on strict improvement, so duplicate hubs,
    zero-weight roads and unreachable nodes need no special case.

Measured vs v1 (interleaved medians, throttled shared CPU):
  medium 8x(N=2000,M=8000,w<=1e6)   ~8-9% faster
  large  8x(N=5000,M=25000,w<=1e6)  ~10% faster
  large  8x(N=5000,M=25000,w<=10)   ~18% faster (bucket path)
Rejected after measuring: index loop, stride slices, CSR-by-sort
(-32%), sorted adjacency (-14% dense), append-method list, circular
Dial buckets (5.4x slower on a w=64 chain), unconditional numpy.

Input:  /input/<id>.in files if present, else stdin.
        Line 1: T (1..32). Each map: 'N M S', a line of S hub indices,
        then M lines 'u v w' (directed, 0 <= w <= 10^6).
Output: /output/<id>.out per input file, else stdout.
        Per map: '<reachable count> <sum of shortest distances>'.
No network.  Standard library, plus optional numpy for huge inputs.
"""
import os
import sys
from heapq import heappop, heappush
from itertools import islice

_NUMPY_MIN_BYTES = 8_000_000
_DIAL_MAX_W = 256


def _parse(data, use_numpy):
    if use_numpy:
        try:
            import numpy as np
            return np.fromstring(data, dtype=np.int64, sep=" ").tolist()
        except Exception:
            pass  # numpy absent/broken in grader image: stdlib parse
    return list(map(int, data.split()))


def solve(data, use_numpy=False):
    """data: bytes of one input file. Returns output text."""
    it = _parse(data, use_numpy)
    if not it:
        return ""
    itr = iter(it)
    push = heappush
    pop = heappop
    out = []
    append = out.append
    inf = 1 << 75  # packed-distance sentinel, >> (4999*10^6) << 13
    for _ in range(next(itr)):
        n = next(itr)
        m = next(itr)
        s = next(itr)
        hubs = list(islice(itr, s))
        adj = [[] for _ in range(n)]
        seg = islice(itr, 3 * m)
        triples = zip(seg, seg, seg)
        maxw = 0
        # Track max weight only until the bucket gate is exceeded;
        # the same zip iterator then continues in the plain loop.
        for u, v, w in triples:
            adj[u].append((w << 13) | v)
            if w > maxw:
                maxw = w
                if maxw > _DIAL_MAX_W:
                    break
        else:
            triples = ()
        for u, v, w in triples:
            adj[u].append((w << 13) | v)
        cnt = 0
        tot = 0
        if maxw <= _DIAL_MAX_W and m >= 2 * n:
            # Bucket Dijkstra by exact distance.
            dist = [1 << 62] * n
            buckets = {}
            dheap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    b = buckets.get(0)
                    if b is None:
                        buckets[0] = [h]
                        push(dheap, 0)
                    else:
                        b.append(h)
            while dheap and cnt < n:
                d = pop(dheap)
                b = buckets.pop(d, None)
                if b is None:
                    continue
                for u in b:
                    if dist[u] != d:
                        continue
                    cnt += 1
                    tot += d
                    for e in adj[u]:
                        v = e & 8191
                        nd = d + (e >> 13)
                        if nd < dist[v]:
                            dist[v] = nd
                            bb = buckets.get(nd)
                            if bb is None:
                                buckets[nd] = [v]
                                push(dheap, nd)
                            else:
                                bb.append(v)
        else:
            # Packed-int multi-source Dijkstra.
            dist = [inf] * n
            heap = []
            for h in hubs:
                if dist[h] != h:
                    dist[h] = h
                    push(heap, h)
            while heap:
                x = pop(heap)
                u = x & 8191
                if x != dist[u]:
                    continue
                cnt += 1
                tot += x >> 13
                if cnt == n:
                    break
                base = x - u
                for e in adj[u]:
                    y = base + e
                    v = e & 8191
                    if y < dist[v]:
                        dist[v] = y
                        push(heap, y)
        append(f"{cnt} {tot}")
    return "\n".join(out) + "\n"


def main():
    inputs = []
    if os.path.isdir("/input"):
        inputs = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    if inputs:
        total = 0
        for name in inputs:
            try:
                total += os.path.getsize(os.path.join("/input", name))
            except OSError:
                pass
        use_numpy = total >= _NUMPY_MIN_BYTES
        os.makedirs("/output", exist_ok=True)
        for name in inputs:
            with open(os.path.join("/input", name), "rb") as fh:
                result = solve(fh.read(), use_numpy)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data, len(data) >= _NUMPY_MIN_BYTES))


if __name__ == "__main__":
    main()
