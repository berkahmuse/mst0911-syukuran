# Minimum Spanning Tree Blitz — fastest exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/berkahmuse/mst0911-syukuran/rank.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/berkahmuse/mst0911-syukuran/reward.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun competition
[Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).

`main.py` (Python 3.13, standard library only) reads the single graph in
`/input/<id>.in` and writes the exact minimum spanning tree total weight
to `/output/<id>.out`, or `-1` when the graph is disconnected.

## Approach

Bucketed Kruskal, built to avoid sorting edges the tree never needs:

- The whole file is parsed with one `map(int, data.split())`.
- Edges are distributed into 1024 buckets by the high bits of their
  weight. The bucket shift comes from a sampled 90th percentile of the
  weights, so buckets stay spread for tiny weights, weights clustered
  near 2^53, and weights spread over the full 62-bit range alike;
  heavier outliers clamp into the last bucket, keeping bucket order
  monotone in weight.
- Each edge travels as one packed integer `(w << 32) | (u << 16) | v`,
  so sorting a bucket is a plain integer sort.
- Buckets are sorted lightest-first and fed to an inline union-find
  (path halving, union by size). Once the tree is complete, the heavier
  buckets are never sorted. A large bucket whose edges all share one
  weight skips its sort entirely.
- Weights and the total are exact Python integers, so answers past
  2^63 print in full. Loops, repeated edges, zero weights, a single
  vertex, and disconnected graphs are all handled.

## Verification

- All 7 public examples from the competition kit pass, including the
  practice test (17,600 vertices, 50,600 edges).
- `test_random.py` checks the solver against an independent heap-based
  Prim implementation on hundreds of seeded random graphs across weight
  regimes (tiny, full 62-bit, 0/max, near 2^53, digit-length mixes),
  plus hand-written edge cases.

## Local timing notes

Variants were benchmarked A/B on the practice input (process CPU time,
interleaved repetitions on a loaded VM, so treat these as relative):
plain packed-integer Kruskal sorted every edge up front, while the
bucketed version only sorts buckets up to the one that completes the
tree and measured roughly 15-20% less CPU on the practice graph, with
larger wins on dense graphs where the tree completes in the lightest
buckets. A pure-Python radix sort and threshold-partition variants were
both slower and were dropped.
