"""Check main.py against an independent heap-based Prim solver.

Runs main.py's source with /input and /output redirected to temp dirs,
on hand-written edge cases and seeded random graphs across several
weight regimes.  Exits non-zero on any mismatch.
"""

import heapq
import os
import random
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "main.py")) as fh:
    SOURCE = fh.read()


def run_solver(data, tmp):
    in_dir = os.path.join(tmp, "in")
    out_dir = os.path.join(tmp, "out")
    os.makedirs(in_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    for folder in (in_dir, out_dir):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    with open(os.path.join(in_dir, "case.in"), "wb") as fh:
        fh.write(data)
    code = SOURCE.replace('"/input"', repr(in_dir)).replace(
        '"/input/"', repr(in_dir + "/")
    ).replace('"/output"', repr(out_dir)).replace(
        '"/output/"', repr(out_dir + "/")
    )
    exec(compile(code, "main.py", "exec"), {})
    with open(os.path.join(out_dir, "case.out")) as fh:
        return int(fh.read().strip())


def prim(n, edges):
    if n == 1:
        return 0
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        if u == v:
            continue
        adj[u].append((w, v))
        adj[v].append((w, u))
    seen = [False] * n
    seen[0] = True
    heap = list(adj[0])
    heapq.heapify(heap)
    total = 0
    count = 1
    while heap and count < n:
        w, v = heapq.heappop(heap)
        if seen[v]:
            continue
        seen[v] = True
        total += w
        count += 1
        for weight, nxt in adj[v]:
            if not seen[nxt]:
                heapq.heappush(heap, (weight, nxt))
    return total if count == n else -1


def encode(n, edges):
    lines = [f"{n} {len(edges)}"] + [f"{u} {v} {w}" for u, v, w in edges]
    return ("\n".join(lines) + "\n").encode()


def main():
    rng = random.Random(20261211)
    cases = [
        (1, []),
        (2, []),
        (2, [(0, 1, 0)]),
        (3, [(0, 0, 0), (1, 1, 5)]),
        (3, [(0, 1, 2**62 - 1), (1, 2, 2**62 - 1), (0, 2, 2**62 - 1)]),
        (4, [(0, 1, 1), (0, 1, 1), (2, 3, 1), (2, 3, 1)]),
        (5, [(i, i, 0) for i in range(5)]
         + [(0, 1, 3), (1, 2, 3), (2, 3, 3), (3, 4, 3), (0, 4, 3)]),
    ]
    for trial in range(360):
        n = rng.choice([1, 2, 3, 5, 10, 30, 80, 200, 600])
        style = trial % 6
        edges = []
        for _ in range(rng.randint(0, max(0, 3 * n))):
            u = rng.randrange(n)
            v = rng.randrange(n)
            if style == 0:
                w = rng.randint(0, 3)
            elif style == 1:
                w = rng.getrandbits(62)
            elif style == 2:
                w = rng.choice([0, 1, 2**62 - 1])
            elif style == 3:
                w = (1 << 53) + rng.getrandbits(53)
            elif style == 4:
                w = rng.randint(0, 19)
            else:
                w = int("9" * rng.randint(1, 19)) % (1 << 62)
            edges.append((u, v, w))
        if trial % 3 == 0 and n > 1:
            edges += [(rng.randrange(i), i, rng.randint(0, 5))
                      for i in range(1, n)]
            rng.shuffle(edges)
        cases.append((n, edges))

    mismatches = 0
    with tempfile.TemporaryDirectory() as tmp:
        for n, edges in cases:
            got = run_solver(encode(n, edges), tmp)
            expected = prim(n, edges)
            if got != expected:
                mismatches += 1
                print(f"MISMATCH n={n} m={len(edges)} got={got} want={expected}")
    print(f"cases={len(cases)} mismatches={mismatches}")
    raise SystemExit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
