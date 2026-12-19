"""Fastest Python maze shortest-path solver for the make.fun bounty.

Reads the single /input/<id>.in file (mazes separated by one empty line)
and writes one answer per maze to /output/<id>.out: the fewest moves
from S to E, or -1 when E is unreachable.

Method: bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier. The maze bytes are kept flat
with stride C+1 so the newline at each row end is itself a wall cell,
which removes every bounds check; a padded wall row above and below
does the same for the top and bottom edges. One signed distance list
marks both searches: walls are 1, unvisited cells 0, cells reached
from S hold dist+2 and cells reached from E hold -(dist+2), so a
single list lookup tells claim, ignore, or meeting. A maze with no
interior walls is answered by Manhattan distance directly. The four
neighbour checks are unrolled because this loop is the whole cost.
"""

import os

# bytes.translate table: '#' and '\n' become 1 (wall), everything else 0.
_WALL = bytes(1 if i in (35, 10) else 0 for i in range(256))


def solve(block):
    """Shortest S->E distance for one maze given as raw bytes, or -1."""
    nl = block.find(b"\n")
    cols = len(block) if nl < 0 else nl
    stride = cols + 1
    pad = b"#" * stride
    flat = pad + block + b"\n" + pad
    start = flat.find(b"S")
    goal = flat.find(b"E")
    if flat.count(35) == 2 * stride:  # no interior walls at all
        sr, sc = divmod(start, stride)
        gr, gc = divmod(goal, stride)
        return abs(sr - gr) + abs(sc - gc)
    dist = list(flat.translate(_WALL))
    dist[start] = 2
    dist[goal] = -2
    front_s = [start]
    front_e = [goal]
    depth_s = 0
    depth_e = 0
    best = -1
    while front_s and front_e:
        if len(front_s) <= len(front_e):
            # Expand the S frontier by one level.
            depth_s += 1
            mark = depth_s + 2
            nxt = []
            append = nxt.append
            for cell in front_s:
                nb = cell - 1
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v < 0:
                    total = depth_s - v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell + 1
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v < 0:
                    total = depth_s - v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell - stride
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v < 0:
                    total = depth_s - v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell + stride
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v < 0:
                    total = depth_s - v - 2
                    if best < 0 or total < best:
                        best = total
            front_s = nxt
        else:
            # Expand the E frontier by one level.
            depth_e += 1
            mark = -(depth_e + 2)
            nxt = []
            append = nxt.append
            for cell in front_e:
                nb = cell - 1
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v > 1:
                    total = depth_e + v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell + 1
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v > 1:
                    total = depth_e + v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell - stride
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v > 1:
                    total = depth_e + v - 2
                    if best < 0 or total < best:
                        best = total
                nb = cell + stride
                v = dist[nb]
                if v == 0:
                    dist[nb] = mark
                    append(nb)
                elif v > 1:
                    total = depth_e + v - 2
                    if best < 0 or total < best:
                        best = total
            front_e = nxt
        # Any path not yet seen must still cross between the two
        # visited regions, so it is longer than depth_s + depth_e + 1;
        # once best reaches that bound it cannot be beaten.
        if 0 <= best <= depth_s + depth_e + 1:
            return best
    return best


def main():
    name = None
    for entry in os.listdir("/input"):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join("/input", name), "rb") as f:
        data = f.read()
    if b"\r" in data:  # rules promise LF only; tolerate CRLF anyway
        data = data.replace(b"\r\n", b"\n")
    answers = [str(solve(block)) for block in data.rstrip(b"\n").split(b"\n\n")]
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", name[:-3] + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
