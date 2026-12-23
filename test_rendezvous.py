import random
import subprocess
import sys
from collections import deque
from itertools import combinations, permutations

import pytest

from rendezvous import Graph, meet, read, solve


def slow_earliest(n, edges, directed, a, b):
    """A separate, simple check: search every (Alice, Bob) position one pair at a time."""
    out = {u: set() for u in range(n)}
    for u, v in edges:
        out[u].add(v)
        if not directed:
            out[v].add(u)
    distance, queue = {(a, b): 0}, deque([(a, b)])
    while queue:
        x, y = queue.popleft()
        if x == y:
            return distance[x, y]
        for pair in ((p, q) for p in out[x] for q in out[y]):
            if pair not in distance:
                distance[pair] = distance[x, y] + 1
                queue.append(pair)
    return None


def random_case(rng, directed, largest):
    n = rng.randint(2, largest)
    possible = list(permutations(range(n), 2) if directed else combinations(range(n), 2))
    edges = [e for e in possible if rng.random() < rng.choice([0.05, 0.15, 0.3, 0.5])]
    return n, possible, edges, rng.randrange(n), rng.randrange(n)


def check_routes(edges, directed, a, b, routes):
    allowed = set(edges) | (set() if directed else {(v, u) for u, v in edges})
    first, second = routes
    assert (first[0], second[0]) == (a, b) and first[-1] == second[-1]
    assert all(move in allowed for r in routes for move in zip(r, r[1:]))
    assert all(x != y for x, y in list(zip(first, second))[:-1])


@pytest.mark.parametrize("directed", [False, True])
def test_earliest_meeting_matches_slow_search(directed):
    rng = random.Random(1)
    for _ in range(3000):
        n, _, edges, a, b = random_case(rng, directed, 9)
        routes = meet(Graph(n, edges, directed), a, b)
        assert (len(routes[0]) - 1 if routes else None) == slow_earliest(n, edges, directed, a, b)
        if routes:
            check_routes(edges, directed, a, b, routes)


@pytest.mark.parametrize("directed", [False, True])
def test_fewest_edges_matches_trying_every_edge(directed):
    rng = random.Random(2)
    counts = {0: 0, 1: 0, 2: 0, None: 0}
    for _ in range(1500):
        n, possible, edges, a, b = random_case(rng, directed, 6)
        answer = solve(Graph(n, edges, directed), a, b)
        if slow_earliest(n, edges, directed, a, b) is not None:
            best = (0, slow_earliest(n, edges, directed, a, b))
        else:
            times = [slow_earliest(n, edges + [e], directed, a, b) for e in possible if e not in edges]
            times = [t for t in times if t is not None]
            best = (1, min(times)) if times else (2, 1) if n > 2 else None
        if best is None:
            assert answer is None
        else:
            added, routes = answer
            assert (len(added), len(routes[0]) - 1) == best
            check_routes(edges + added, directed, a, b, routes)
        counts[best and best[0]] += 1
    assert all(counts.values()), counts  # every kind of answer was tested


def test_same_start():
    assert solve(Graph(1, []), 0, 0) == ([], [[0], [0]])


def test_original_graph_is_not_changed():
    graph = Graph(3, [(0, 1)])
    before = graph.out[:]
    solve(graph, 0, 1)
    assert graph.out == before


@pytest.mark.parametrize("text", ["", "3 1\n0 1\n", "3 2\n0 1\n0 2\n", "2 1\n0 5\n0 1\n",
                                  "2 1\n0 1\n0 9\n", "a b\n"])
def test_bad_files_are_rejected(tmp_path, text):
    path = tmp_path / "graph.txt"
    path.write_text(text)
    with pytest.raises(ValueError):
        read(path)


@pytest.mark.parametrize("arguments, ending", [
    (["examples/triangle.txt"], "They meet at node 2 after 1 move."),
    (["examples/square.txt"], None),
    (["--directed", "examples/one_way.txt"], None)])
def test_command_line(arguments, ending):
    result = subprocess.run([sys.executable, "rendezvous.py", *arguments], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().split("\n")[-1].startswith("They meet at node")
    if ending:
        assert result.stdout.strip().endswith(ending)
