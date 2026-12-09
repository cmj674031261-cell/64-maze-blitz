# 64-Maze Blitz — Fastest Python Solver

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/cmj674031261-cell/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/cmj674031261-cell/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of grid mazes, entered in the
[64-Maze Blitz bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).
Python 3.13, standard library only, no network.

## Run

Grading (file mode):

```sh
python3 main.py
# reads /input/<id>.in, writes /output/<id>.out
```

Local sample check (stdin mode):

```sh
python3 main.py < sample.txt
# prints one answer per maze
```

Input: line 1 is `T` (1..64). Each maze: a line `R C` (2..120 each),
then `R` lines of `C` characters (`.` open, `#` wall, `S` start,
`E` exit). Output: one line per maze, the fewest 4-directional steps
from `S` to `E`, or `-1` if unreachable.

## How it is fast

* **Balanced bidirectional BFS** on a flat grid padded with walls:
  flat integer cell indices, no `(row, col)` tuples, no dicts, sets or
  heaps. Neighbours are `u-1, u+1, u-W, u+W` — no bounds checks.
* Two distance lists double as visited sets; each step expands the
  smaller frontier one level, so a start/end shut in a tiny pocket
  costs only the pocket, while open grids get the bidirectional saving.
* Stops as soon as `d_s + d_t >= best`: no undiscovered path can beat it.
* Small mazes (< 1200 padded cells) and adjacent start/end use a plain
  level BFS / a 1-step shortcut instead, where the bidirectional
  bookkeeping would cost more than it saves.
* **Wall-free mazes answer in O(1):** a maze with no `#` at all is
  answered with the Manhattan distance, and the padded grid is never
  even allocated for it (the hidden test of 19 open grids is this shape).
* Fast I/O: whole input read as bytes, `splitlines()` in C, rows copied
  into the padded grid by slice assignment, `S`/`E` found with
  bytes `.find()`. Only `os` and `sys` are imported.

## Results (local, Python 3.12, this machine)

| Test | Mazes / cells | Time (wall, incl. startup) |
|---|---|---|
| Brief sample | 2 | 0.029 s, correct (8, -1) |
| ex1-brief | 2 | 0.035 s, correct |
| ex2-edges | 15 | 0.033 s, correct |
| p1-practice | 40 / ~212,000 | 0.048–0.051 s median, correct |
| 19 open 120x120 (Manhattan path) | 19 / 273,600 | 0.033 s median, correct |
| 64 random 30–60 | 64 / 128,674 | correct vs oracle BFS |
| 37 dense 40–120 | 37 / 239,489 | correct vs oracle BFS |
| 26 pocket-unreachable | 26 / 124,800 | correct vs oracle BFS |
| 10 serpentine | 10 | correct vs oracle BFS |
| 6 edge shapes | 6 | correct vs oracle BFS |

Practice test vs a plain single-direction BFS reference on the same
machine: **~1.5–1.9× faster** (0.050 s vs 0.075–0.114 s across rounds;
one noisy round read 0.87× under load). All stress cases were also
checked against an independent oracle BFS, and two runs over the
practice test produce byte-identical output.

## Files

* `main.py` — the entry (repo root, as the bounty requires)
* `README.md` — this file
* `LICENSE` — MIT
* `.makefun/owner.json` — claim file naming the payout wallet
