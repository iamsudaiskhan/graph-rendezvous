"""Find the earliest moment two walkers on a graph can meet.

    python rendezvous.py examples/square.txt
    python rendezvous.py --directed examples/one_way.txt

Both walkers move along one edge at every step. Neither can wait. If they can
never meet, the program finds the fewest edges to add so that they can.
"""
import argparse
import sys
from pathlib import Path


class Graph:
    """Neighbours are stored as bitmasks: bit v of out[u] is set if there is an edge u -> v."""

    def __init__(self, n, edges, directed=False):
        self.n, self.directed = n, directed
        self.out, self.into = [0] * n, [0] * n
        for u, v in edges:
            self.add(u, v)

    def add(self, u, v):
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError(f"edge {u} {v} is outside 0..{self.n - 1}")
        for a, b in [(u, v)] if self.directed else [(u, v), (v, u)]:
            self.out[a] |= 1 << b
            self.into[b] |= 1 << a

    def with_edges(self, edges):
        copy = Graph(self.n, [], self.directed)
        copy.out, copy.into = self.out[:], self.into[:]
        for u, v in edges:
            copy.add(u, v)
        return copy

    def step(self, places):
        """Every node that can be reached in one move from any node in `places`."""
        reached = 0
        for u in bits(places):
            reached |= self.out[u]
        return reached


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def meet(graph, a, b):
    """Return the two shortest routes that end at the same node together, or None.

    Follows every place each walker could be after 0, 1, 2, ... moves. They can
    meet at the first step where the two sets share a node.
    """
    layers, seen = [(1 << a, 1 << b)], set()
    while True:
        places = layers[-1]
        shared = places[0] & places[1]
        if shared:
            break
        # An empty set is a dead end, and a repeated pair means the sets now go in circles.
        if not all(places) or places in seen:
            return None
        seen.add(places)
        layers.append((graph.step(places[0]), graph.step(places[1])))

    end = next(bits(shared))
    routes = []
    for walker in (0, 1):
        route = [end]
        for layer in reversed(layers[:-1]):
            route.append(next(bits(layer[walker] & graph.into[route[-1]])))
        routes.append(route[::-1])
    return routes


def solve(graph, a, b):
    """Return (edges to add, routes). Uses the fewest edges, then the earliest meeting."""
    routes = meet(graph, a, b)
    if routes:
        return [], routes

    # If one walker can move to w, joining the other walker to w makes them meet after one move.
    quick = [(b, w) for w in bits(graph.out[a]) if w != b]
    quick += [(a, w) for w in bits(graph.out[b]) if w != a]
    if quick:
        edge = min(quick)
        return [edge], meet(graph.with_edges([edge]), a, b)

    # Otherwise the walkers never leave {a, b}, so a single edge can only help if it starts there.
    others = [w for w in range(graph.n) if w not in (a, b)]
    options = [(a, w) for w in others] + [(b, w) for w in others] + [(a, b), (b, a)]
    found = [(edge, meet(graph.with_edges([edge]), a, b)) for edge in options]
    found = [(edge, routes) for edge, routes in found if routes]
    if found:
        edge, routes = min(found, key=lambda f: (len(f[1][0]), f[0]))
        return [edge], routes

    # Two edges to the same third node always work.
    if others:
        edges = [(a, others[0]), (b, others[0])]
        return edges, meet(graph.with_edges(edges), a, b)
    return None


def read(path, directed=False):
    """File format: "nodes edges", then one "u v" line per edge, then the two starting nodes."""
    rows = [line.split() for line in Path(path).read_text().splitlines() if line.strip()]
    try:
        rows = [tuple(map(int, row)) for row in rows]
        (n, m), edges, (a, b) = rows[0], rows[1:-1], rows[-1]
        if len(edges) != m or any(len(e) != 2 for e in edges):
            raise ValueError
    except (ValueError, IndexError):
        raise ValueError(f"{path}: expected 'nodes edges', then the edges, then two starts") from None
    if not (0 <= a < n and 0 <= b < n):
        raise ValueError(f"{path}: a starting node is outside 0..{n - 1}")
    return Graph(n, edges, directed), a, b


def main():
    parser = argparse.ArgumentParser(description="Find where two walkers on a graph can meet.")
    parser.add_argument("file")
    parser.add_argument("--directed", action="store_true", help="edges go one way only")
    args = parser.parse_args()
    try:
        graph, a, b = read(args.file, args.directed)
    except (OSError, ValueError) as error:
        sys.exit(str(error))

    answer = solve(graph, a, b)
    if answer is None:
        sys.exit("They can never meet: there is no third node to connect them through.")
    added, (first, second) = answer
    if added:
        print("They can never meet on this graph.")
        print("Edges to add:", ", ".join(f"{u} {'->' if args.directed else '-'} {v}" for u, v in added))
    print("step  Alice  Bob")
    for step, (x, y) in enumerate(zip(first, second)):
        print(f"{step:4}  {x:5}  {y:3}")
    moves = len(first) - 1
    print(f"They meet at node {first[-1]} after {moves} move{'' if moves == 1 else 's'}.")


if __name__ == "__main__":
    main()
