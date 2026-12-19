# 32 Road Networks — fastest Python shortest paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/anjayammar74-ship-it/makefun-u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/anjayammar74-ship-it/makefun-u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Bounty page: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

Entry for the make.fun bounty "32 Road Networks: Fastest Python Shortest
Paths" ($2, top 3 paid): multi-source shortest paths over up to 32 weighted
directed maps (N ≤ 5000 nodes, M ≤ 25000 roads, S ≤ 10 hubs, weights
0..10^6), answering per map the reachable-node count and the sum of
shortest distances from the nearest hub.

## Approach

- `main.py` reads the single `/input/<id>.in` file and writes
  `/output/<id>.out`, one `<reachable> <distance-sum>` line per map,
  exactly as the grader contract specifies (stdin empty, stdout unused).
- The whole input is parsed in one pass with the C JSON scanner
  (`_json.make_scanner`): the brief guarantees plain decimal integers
  separated by single spaces and LFs, so separators become commas and the
  text is a JSON array of ints.
- Roads are packed into one integer (`weight << 13 | head`, node ids stay
  below 8192) and heap entries likewise (`distance << 13 | node`), so the
  inner loops move plain ints instead of tuples. Self-loops are dropped
  while building adjacency (they can never shorten a non-negative path).
- Maps whose longest road is at most 100 use Dial's circular bucket queue;
  heavier maps use a binary heap (`_heapq`, avoiding the `heapq` module
  compile cost) with stale-entry skipping and an early stop once every
  node is settled.
- The reachable count and distance sum come from C-speed `list.count` and
  `sum` over the distance array.
- After the answer file is closed the process exits via `os._exit(0)`,
  skipping interpreter shutdown work.

## Verification

- Byte-identical output on all three public examples (brief, edge cases,
  practice).
- Hand edge cases (single node, no roads, disconnected parts, zero cycles,
  parallel roads, self-loops only, every node a hub, hub with no outgoing
  road, long-road sums past 2^32, T = 32) and 60 random small instances
  checked against a Bellman-Ford brute force.
- Benchmarked on generated hidden-scale tests (30k–80k roads each:
  largest map, dense, chains, grids, zero-length, 32 maps, long roads,
  sparse) under the 0.75 s per-test cap.
