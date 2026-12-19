"""Fastest multi-source shortest paths for up to 32 directed road maps.

Reads the single /input/<id>.in file, writes /output/<id>.out with one
"<reachable> <distance-sum>" line per map.  Roads are packed into one
integer (weight << 13 | head) because node ids stay below 8192, and heap
entries are packed the same way (distance << 13 | node), so the inner
loops move plain ints instead of tuples.  Maps whose longest road is at
most 100 (the zero-length family included) use Dial's bucket queue
instead of a heap.  The whole input is parsed in one pass by the C JSON
scanner: the brief guarantees plain decimal integers separated by single
spaces and LFs, so turning separators into commas yields a JSON array.
"""

import os
from _heapq import heappop, heappush
from _json import make_scanner

INF = 10 ** 18


class _ScanContext:
    """The attributes _json.make_scanner reads, as json.decoder sets them."""

    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    strict = True
    memo = {}


_scan = make_scanner(_ScanContext())


def solve_map(n, m, hubs, ints, pos):
    """Return (reachable, total) for one map; edges start at ints[pos]."""
    adj = [[] for _ in range(n)]
    max_w = 0
    seg = ints[pos:pos + 3 * m]
    for u, v, w in zip(seg[0::3], seg[1::3], seg[2::3]):
        if u != v:  # a self-loop can never shorten a non-negative path
            adj[u].append((w << 13) | v)
            if w > max_w:
                max_w = w

    dist = [INF] * n
    for h in hubs:
        dist[h] = 0

    if max_w <= 100:
        # Dial's algorithm: pending distances lie within max_w of the
        # current distance, so max_w + 1 circular buckets suffice.
        width = max_w + 1
        buckets = [[] for _ in range(width)]
        for h in hubs:
            buckets[0].append(h)
        pending = len(hubs)
        cur = 0
        while pending:
            bucket = buckets[cur % width]
            while bucket:
                u = bucket.pop()
                pending -= 1
                if dist[u] != cur:
                    continue
                for e in adj[u]:
                    v = e & 8191
                    nd = cur + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % width].append(v)
                        pending += 1
            cur += 1
    else:
        heap = []
        for h in hubs:  # packed entry: distance 0 << 13 | hub
            heappush(heap, h)
        settled = 0
        while heap:
            packed = heappop(heap)
            u = packed & 8191
            d = packed >> 13
            if d != dist[u]:
                continue
            settled += 1
            if settled == n:  # every node settled; stale entries remain
                break
            for e in adj[u]:
                v = e & 8191
                nd = d + (e >> 13)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)

    missing = dist.count(INF)
    return n - missing, sum(dist) - INF * missing


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    text = data.decode()
    ints = _scan("[" + text.replace("\n", ",").replace(" ", ",")[:-1] + "]", 0)[0]
    pos = 0
    t = ints[pos]
    pos += 1
    lines = []
    for _ in range(t):
        n = ints[pos]
        m = ints[pos + 1]
        s = ints[pos + 2]
        pos += 3
        hubs = ints[pos:pos + s]
        pos += s
        reachable, total = solve_map(n, m, hubs, ints, pos)
        pos += 3 * m
        lines.append(f"{reachable} {total}")
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fh = open("/output/" + out_name, "w")
    fh.write("\n".join(lines) + "\n")
    fh.close()
    os._exit(0)  # answer is flushed; skip interpreter shutdown work


if __name__ == "__main__":
    main()
