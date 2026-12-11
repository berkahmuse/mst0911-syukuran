"""Exact minimum spanning tree weight, tuned for speed.

Reads the single graph in /input/<id>.in and writes the answer to
/output/<id>.out: the exact MST total weight, or -1 when disconnected.

Method: bucketed Kruskal.  Edges are distributed into 1024 buckets by the
high bits of their weight (the shift is chosen from a sampled 90th
percentile, so the buckets stay spread whether weights are tiny, clustered
near 2**53, or spread over the whole 62-bit range; heavier outliers clamp
into the last bucket, which keeps bucket order monotone in weight).
Buckets are then sorted one at a time, lightest first, and fed to an
inline union-find; once the tree is complete the heavier buckets are
never sorted at all.  Each edge travels as one packed integer
``(w << 32) | (u << 16) | v`` (valid because n <= 50000 < 2**16), so a
bucket sort is a plain integer sort and decoding is two shifts.
Weights and the total stay exact Python integers throughout.
"""

import os

name = os.listdir("/input")[0]
with open("/input/" + name, "rb") as fh:
    ints = list(map(int, fh.read().split()))

n = ints[0]
m = ints[1]

if n == 1:
    answer = 0
elif m < n - 1:
    answer = -1
else:
    # Choose the bucket shift from a sample of the weights: the sampled
    # 90th percentile should land near the top bucket.
    sample = sorted(ints[4::3 * max(1, m // 512)])
    shift = sample[len(sample) * 9 // 10].bit_length() - 10
    if shift < 0:
        shift = 0

    buckets = [[] for _ in range(1024)]
    appends = [bucket.append for bucket in buckets]
    del ints[:2]
    stream = iter(ints)
    for u, v, w in zip(stream, stream, stream):
        key = w >> shift
        if key > 1023:
            key = 1023
        appends[key]((w << 32) | (u << 16) | v)
    del ints, stream, appends

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for bucket in buckets:
        if taken == need:
            break
        if not bucket:
            continue
        # A large bucket whose edges all share one weight needs no sort:
        # any order among equal weights is a valid Kruskal order.
        if len(bucket) <= 4096 or (max(bucket) >> 32) != (min(bucket) >> 32):
            bucket.sort()
        for edge in bucket:
            u = (edge >> 16) & 65535
            v = edge & 65535
            root_u = parent[u]
            if root_u != u:
                while parent[root_u] != root_u:
                    parent[root_u] = parent[parent[root_u]]
                    root_u = parent[root_u]
                parent[u] = root_u
            root_v = parent[v]
            if root_v != v:
                while parent[root_v] != root_v:
                    parent[root_v] = parent[parent[root_v]]
                    root_v = parent[root_v]
                parent[v] = root_v
            if root_u != root_v:
                if size[root_u] < size[root_v]:
                    root_u, root_v = root_v, root_u
                parent[root_v] = root_u
                size[root_u] += size[root_v]
                total += edge >> 32
                taken += 1
                if taken == need:
                    break
    answer = total if taken == need else -1

stem = name[:-3] if name.endswith(".in") else name
os.makedirs("/output", exist_ok=True)
with open("/output/" + stem + ".out", "w") as fh:
    fh.write(str(answer) + "\n")
