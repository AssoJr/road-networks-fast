# road-networks-fast

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/AssoJr/road-networks-fast/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/AssoJr/road-networks-fast/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra for up to 32 weighted directed road networks
(N ≤ 5000, M ≤ 25000 roads, S ≤ 10 start hubs per map), least CPU wins.
Everything is packed into single Python ints: each road is stored as
`(v << 20) | w` in the adjacency lists and each heap entry as
`(dist << 13) | node`, so the hot loop allocates no tuples and heapq
compares plain ints. The whole input is parsed in one C pass with
`list(map(int, data.split()))`. Reachable count and distance sum are
accumulated as nodes settle, and the search stops the moment every node
is settled; duplicate hubs, zero-weight roads and unreachable nodes fall
out of the strict-improvement rule with no special cases.

Verified against a plain reference Dijkstra on 600 random batches
(N up to 200, zero-weight and 10^6-weight roads, duplicate hubs,
unreachable nodes, N=1/M=0) plus the public sample (`5 11`). Packed
ints beat tuple adjacency (~1.42 s vs ~1.90 s), parallel lists and
Dial buckets on a synthetic worst case (32 maps × N=5000, M=25000 =
800k roads) on the build machine; numpy parsing was measured and
rejected (import cost outweighs the parse saving).

## Run it

```sh
python3 main.py < sample.txt
```

Reads `/input/<id>.in` files and writes `/output/<id>.out` when they
exist, otherwise stdin → stdout. One line per map:
`<reachable count> <sum of shortest distances from the nearest hub>`.
Standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
