# Graph rendezvous

[![tests](https://github.com/iamsudaiskhan/graph-rendezvous/actions/workflows/tests.yml/badge.svg)](https://github.com/iamsudaiskhan/graph-rendezvous/actions/workflows/tests.yml)

Alice and Bob stand on two nodes of a graph. At every step both must move along an edge, and neither can wait. When is the earliest they can meet, and if they never can, what is the fewest edges to add so that they do?

Pure Python, no dependencies.

```
$ python rendezvous.py examples/square.txt
They can never meet on this graph.
Edges to add: 0 - 2
step  Alice  Bob
   0      0    1
   1      2    2
They meet at node 2 after 1 move.
```

## Why it is not just a shortest path

On a square, two neighbours can walk forever and never meet: each move takes Alice to the other colour of a two-colour graph, and Bob too, so they are always on different colours. On one-way graphs, two walkers can go round different loops for a long time before they line up.

## How it works

**Earliest meeting.** The program follows the set of all nodes each walker could be on after 0, 1, 2… moves. They can meet at the first step where the two sets share a node. If a pair of sets repeats, or one is empty, they never will. The routes are then read backwards from the meeting node. The sets are stored as bits in one integer, so comparing them is a single `&`.

**Fewest edges.**

1. If one walker can move to a node w, joining the other walker to w makes them meet after one move.
2. If not, the walkers can never leave their two starting nodes, so a single edge only helps if it starts at one of them. The program tries each of those.
3. If that fails too, two edges to the same third node always work.

## Run it

```bash
python rendezvous.py examples/triangle.txt
python rendezvous.py --directed examples/one_way.txt
```

The file has the number of nodes and edges, one line per edge, and then the two starting nodes. Nodes are numbered from 0.

## Tests

```bash
pip install pytest
python -m pytest
```

The answers are compared with a separate brute-force search on 9,000 small random graphs, both one-way and two-way.
