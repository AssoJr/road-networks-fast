# road-networks-fast

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/AssoJr/road-networks-fast/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/AssoJr/road-networks-fast/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra for up to 32 weighted directed road networks
(N ≤ 5000, M ≤ 25000 roads, S ≤ 10 start hubs per map), least CPU wins.

v2, iterated after v1 with every change measured interleaved against v1:
roads are consumed from one sequential iterator over the parsed ints
(no slice copies of the edge segment) and stored as one packed int
`(w << 13) | v`. Heap entries and stored distances are the same packed
int `(dist << 13) | node`, so relaxing an edge is a single integer add
and the hot loop allocates no tuples. Small-weight dense maps
(max w ≤ 256, M ≥ 2N, tracked with an early exit so large-weight maps
pay ~nothing) use exact-distance bucket Dijkstra, exact for any weights;
the gate is a performance heuristic only. The whole input is parsed in
one C pass with `list(map(int, data.split()))`; only inputs ≥ 8 MB try
numpy's C parser, with a stdlib fallback if numpy is absent, so at
plausible hidden sizes numpy is never imported. Reachable count and
distance sum accumulate as nodes settle; duplicate hubs, zero-weight
roads and unreachable nodes fall out of the strict-improvement rule.

Measured vs v1 (interleaved medians, Python 3.12, shared/throttled CPU):
medium 8×(N=2000, M=8000) ~10% faster, large 8×(N=5000, M=25000)
~12% faster, large small-weight (w ≤ 10) ~22% faster, absolute worst
case 32×(N=5000, M=25000) ~24% faster end-to-end; very small maps are
at parity. Verified against a plain reference Dijkstra and v1 on
800 random batches / 2,794 maps (zero-weight and 10^6-weight roads,
duplicate hubs, unreachable nodes, self-loops, parallel edges, N=1/M=0)
plus 9 manual edge cases, 0 mismatches. Rejected after measuring:
index loops, stride slices, CSR-by-sort, sorted adjacency, circular
Dial buckets, unconditional numpy parsing.

## Run it

```sh
python3 main.py < sample.txt
```

Reads `/input/<id>.in` files and writes `/output/<id>.out` when they
exist, otherwise stdin → stdout. One line per map:
`<reachable count> <sum of shortest distances from the nearest hub>`.
Standard library, plus optional numpy only for huge (≥ 8 MB) inputs;
no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
