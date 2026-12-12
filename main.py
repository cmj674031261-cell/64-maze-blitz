"""Fastest solver for the 64-Maze Blitz.

Reads a batch of 1-64 mazes and prints, for each maze, the fewest
4-directional steps from S to E, or -1 when E cannot be reached.

Two modes:
  * stdin/stdout mode: read the whole batch from stdin, write one
    answer per line to stdout.
  * grading mode: when /input holds .in files, solve every
    /input/<id>.in and write /output/<id>.out instead.  File mode
    wins whenever such files exist, because in grading stdin is
    closed and stdout is unread.

Input format (both modes): the first token is the number of mazes,
then per maze a line "R C" followed by R rows of C characters drawn
from '.', '#', 'S' and 'E'.

Only the standard library is used (os, sys).  No network access.
"""

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
END = 69  # ord('E')
INF = 1 << 30


def solve_plain(grid, width, start, target, total):
    """Plain breadth-first search, used for small mazes.

    grid is a flat bytearray where 1 means blocked (wall or padding)
    and 0 means open.  Neighbours are index +/- width (vertical) and
    +/- 1 (horizontal); the padded border is blocked, so horizontal
    moves can never wrap around a row.
    """
    dist = [-1] * total
    dist[start] = 0
    queue = [start]
    head = 0
    while head < len(queue):
        node = queue[head]
        head += 1
        step = dist[node] + 1
        up = node - width
        if grid[up] == 0 and dist[up] < 0:
            if up == target:
                return step
            dist[up] = step
            queue.append(up)
        down = node + width
        if grid[down] == 0 and dist[down] < 0:
            if down == target:
                return step
            dist[down] = step
            queue.append(down)
        left = node - 1
        if grid[left] == 0 and dist[left] < 0:
            if left == target:
                return step
            dist[left] = step
            queue.append(left)
        right = node + 1
        if grid[right] == 0 and dist[right] < 0:
            if right == target:
                return step
            dist[right] = step
            queue.append(right)
    return -1


def solve_bidirectional(grid, width, start, target, total):
    """Balanced bidirectional BFS, used for large mazes.

    Both frontiers expand one level at a time and the smaller frontier
    is always expanded next.  Whenever an expansion reaches a cell
    already visited from the other side, the two distances add up to
    a candidate answer.  Once the best candidate is no larger than
    the sum of the two current levels, no undiscovered meeting can
    beat it, so the search stops.
    """
    dist_start = [-1] * total
    dist_end = [-1] * total
    dist_start[start] = 0
    dist_end[target] = 0
    front_start = [start]
    front_end = [target]
    level_start = 0
    level_end = 0
    best = INF
    while front_start and front_end:
        if len(front_start) <= len(front_end):
            level_start += 1
            nxt = []
            for node in front_start:
                up = node - width
                if grid[up] == 0 and dist_start[up] < 0:
                    dist_start[up] = level_start
                    if dist_end[up] >= 0:
                        cand = level_start + dist_end[up]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(up)
                down = node + width
                if grid[down] == 0 and dist_start[down] < 0:
                    dist_start[down] = level_start
                    if dist_end[down] >= 0:
                        cand = level_start + dist_end[down]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(down)
                left = node - 1
                if grid[left] == 0 and dist_start[left] < 0:
                    dist_start[left] = level_start
                    if dist_end[left] >= 0:
                        cand = level_start + dist_end[left]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(left)
                right = node + 1
                if grid[right] == 0 and dist_start[right] < 0:
                    dist_start[right] = level_start
                    if dist_end[right] >= 0:
                        cand = level_start + dist_end[right]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(right)
            front_start = nxt
            if best <= level_start + level_end:
                break
        else:
            level_end += 1
            nxt = []
            for node in front_end:
                up = node - width
                if grid[up] == 0 and dist_end[up] < 0:
                    dist_end[up] = level_end
                    if dist_start[up] >= 0:
                        cand = level_end + dist_start[up]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(up)
                down = node + width
                if grid[down] == 0 and dist_end[down] < 0:
                    dist_end[down] = level_end
                    if dist_start[down] >= 0:
                        cand = level_end + dist_start[down]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(down)
                left = node - 1
                if grid[left] == 0 and dist_end[left] < 0:
                    dist_end[left] = level_end
                    if dist_start[left] >= 0:
                        cand = level_end + dist_start[left]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(left)
                right = node + 1
                if grid[right] == 0 and dist_end[right] < 0:
                    dist_end[right] = level_end
                    if dist_start[right] >= 0:
                        cand = level_end + dist_start[right]
                        if cand < best:
                            best = cand
                    else:
                        nxt.append(right)
            front_end = nxt
            if best <= level_start + level_end:
                break
    return best if best != INF else -1


def solve_one(rows, nrows, ncols):
    """Solve a single maze given as a list of byte rows."""
    width = ncols + 2
    total = width * (nrows + 2)
    grid = bytearray(b"\x01") * total
    start = -1
    target = -1
    walls = 0
    for i in range(nrows):
        row = rows[i]
        base = (i + 1) * width + 1
        for j in range(ncols):
            ch = row[j]
            if ch == WALL:
                walls += 1
                continue
            grid[base + j] = 0
            if ch == START:
                start = base + j
            elif ch == END:
                target = base + j
    if start < 0 or target < 0:
        return -1
    if start == target:
        return 0
    # Adjacent S/E shortcut: the answer is 1 without any search.
    if (
        start - width == target
        or start + width == target
        or start - 1 == target
        or start + 1 == target
    ):
        return 1
    # No-wall fast path: with nothing blocking the way, the shortest
    # route is the Manhattan distance between S and E.
    if walls == 0:
        return abs(start // width - target // width) + abs(
            start % width - target % width
        )
    if total < 1200:
        return solve_plain(grid, width, start, target, total)
    return solve_bidirectional(grid, width, start, target, total)


def solve_batch(data):
    """Solve every maze in one input blob; return the answer lines."""
    tokens = data.split()
    if not tokens:
        return []
    count = int(tokens[0])
    pos = 1
    answers = []
    for _ in range(count):
        if pos + 1 >= len(tokens):
            break
        nrows = int(tokens[pos])
        ncols = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos : pos + nrows]
        pos += nrows
        answers.append(str(solve_one(rows, nrows, ncols)))
    return answers


def main():
    in_dir = "/input"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    in_files = sorted(name for name in names if name.endswith(".in"))
    if in_files:
        os.makedirs("/output", exist_ok=True)
        for name in in_files:
            with open(os.path.join(in_dir, name), "rb") as handle:
                data = handle.read()
            answers = solve_batch(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "wb") as handle:
                handle.write(("\n".join(answers) + "\n").encode())
        return
    data = sys.stdin.buffer.read()
    answers = solve_batch(data)
    if answers:
        sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
