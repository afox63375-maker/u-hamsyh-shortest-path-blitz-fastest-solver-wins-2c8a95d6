#!/usr/bin/env python3
"""Shortest Path Blitz — fastest exact solver for shortest-path queries.

Reads one case and writes its answers as FILES, exactly as the
competition rules require: the case arrives as the single ``*.in`` file
in ``/input`` and the answers go to ``/output/<id>.out`` (standard input
is closed and standard output is not read during grading).  For local
runs outside the sandbox, ``MAKEFUN_INPUT_DIR`` and ``MAKEFUN_OUTPUT_DIR``
stand in for those mounts; when no input directory exists at all the
program falls back to reading standard input and writing standard
output, so it can also be exercised directly from a shell.

Task: given a directed graph with non-negative integer edge weights,
answer Q queries ``s t`` with the minimum total weight of a directed
path from ``s`` to ``t``, or -1 when ``t`` cannot be reached from ``s``.
Answers are exact integers (path weights can pass 2**53), so all
arithmetic is done with Python integers, never floats.

Speed design (CPU time is the ranking metric once every case passes):
  * one fast bulk parse of the whole input (``read().split()``),
  * queries grouped by source, then by target, so repeated pairs are
    answered once and each distinct source costs a single Dijkstra run,
  * each Dijkstra stops as soon as every target asked from that source
    has been settled (popped from the heap with its final distance),
  * the distance array is reused across sources: nodes whose distance
    was written are recorded and reset to infinity afterwards, so no
    O(N) re-allocation happens per source,
  * ``s == t`` answers 0 without any search when it is a source's only
    target, and is settled first (distance 0) in a general run.

Standard library only. Deterministic: the same input always produces
the same output bytes.
"""

import os
import sys
from heapq import heappop, heappush

INF = 10 ** 18  # larger than any possible path: (N - 1) * 10**12 < 2.5e16


def find_case_files():
    """Return the sorted list of ``*.in`` case files for this run."""
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names = sorted(os.listdir(input_dir))
    except OSError:
        return []
    return [os.path.join(input_dir, name)
            for name in names if name.endswith(".in")]


def solve_numbers(nums):
    """Answer one case given its numbers as a flat int list.

    Layout: N M Q, then M triples (u, v, w), then Q pairs (s, t).
    Returns the list of answers in query order.
    """
    n, m, q = nums[0], nums[1], nums[2]

    # Directed adjacency list; every parallel edge is kept, because the
    # lightest of several parallel edges is the one a shortest path uses
    # and it may appear at any position in the input.
    adj = [[] for _ in range(n)]
    pos = 3
    for _ in range(m):
        u = nums[pos]
        v = nums[pos + 1]
        w = nums[pos + 2]
        pos += 3
        adj[u].append((v, w))

    # Group queries by source, then by target: repeated (s, t) pairs are
    # answered once, and each distinct source needs only one Dijkstra.
    by_source = {}
    for qi in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        targets = by_source.get(s)
        if targets is None:
            by_source[s] = {t: [qi]}
        else:
            slots = targets.get(t)
            if slots is None:
                targets[t] = [qi]
            else:
                slots.append(qi)

    answers = [-1] * q
    dist = [INF] * n
    # Target-mark array: mark[v] == run_id means v is a target of the
    # source currently being searched. A list-index test is far cheaper
    # than a dict lookup on every node popped from the heap.
    mark = [0] * n
    run_id = 0

    for source, targets in by_source.items():
        # A query from a node to itself is 0, with no search needed.
        self_slots = targets.pop(source, None)
        if self_slots is not None:
            for qi in self_slots:
                answers[qi] = 0
        if not targets:
            continue

        # Settle targets as they are reached: the mark array tells us in
        # O(1) whether a popped node is a target, and only then do we
        # pay for a dict lookup to fetch its query slots.
        run_id += 1
        for t in targets:
            mark[t] = run_id
        remaining = len(targets)
        touched = [source]
        dist[source] = 0
        heap = [(0, source)]
        push = heappush
        pop = heappop
        adj_local = adj
        dist_local = dist
        mark_local = mark
        while heap and remaining:
            d, u = pop(heap)
            if d != dist_local[u]:
                continue  # stale heap entry: a shorter path was found
            if mark_local[u] == run_id:
                remaining -= 1
                for qi in targets[u]:
                    answers[qi] = d
                if not remaining:
                    break
            for v, w in adj_local[u]:
                nd = d + w
                if nd < dist_local[v]:
                    if dist_local[v] == INF:
                        touched.append(v)
                    dist_local[v] = nd
                    push(heap, (nd, v))
        for v in touched:
            dist_local[v] = INF

    return answers


def run_file_case(in_path, out_path):
    """Solve one ``*.in`` case file and write its ``*.out`` answers."""
    with open(in_path, "rb") as handle:
        data = handle.read()
    nums = list(map(int, data.split()))
    answers = solve_numbers(nums)
    text = "\n".join(map(str, answers)) + "\n"
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as handle:
        handle.write(text.encode("ascii"))


def main():
    case_files = find_case_files()
    if not case_files:
        # No /input mount (local shell use): read stdin, write stdout.
        data = sys.stdin.buffer.read()
        if not data:
            return 0
        nums = list(map(int, data.split()))
        answers = solve_numbers(nums)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")
        return 0

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for in_path in case_files:
        case_id = os.path.basename(in_path)[:-3]  # strip ".in"
        run_file_case(in_path, os.path.join(output_dir, case_id + ".out"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
