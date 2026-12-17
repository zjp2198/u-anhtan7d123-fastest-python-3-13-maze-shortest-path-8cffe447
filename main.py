# Fastest Python 3.13 maze shortest-path solver.
#
# Each maze is padded with a wall border into a flat bytearray state
# grid (0 = open/unvisited, 1 = reached from S, 2 = reached from E,
# 3 = wall), so neighbour steps are plain +-1 / +-stride with no
# bounds checks and no wrap-around. The search runs breadth-first
# from both ends at once, one whole level at a time, always expanding
# the smaller frontier. No distance array is kept: while the two
# reached regions (balls of radius level_a and level_b) have not met,
# every S-E path is longer than level_a + level_b (a shorter one
# would hold a cell in both balls, and the second side to mark that
# cell would have met the first), so the first generated cell the
# other end has reached sits exactly level_other from that end and
# the answer is level_a + level_b after the expanding side's level
# is counted. If a frontier empties, E is unreachable.
#
# Grading: reads the only <id>.in in $MAKEFUN_INPUT_DIR (default
# /input), writes <id>.out in $MAKEFUN_OUTPUT_DIR (default /output).
# With no input file there, reads stdin and writes stdout.
import os
import sys

# '#' -> 3 (wall); every other byte -> 0 (open).
TABLE = bytes(3 if i == 35 else 0 for i in range(256))


def solve_maze(maze):
    nl = maze.find(10)
    cols = len(maze) if nl < 0 else nl
    rows = (len(maze) + 1) // (cols + 1)
    stride = cols + 2
    state = bytearray(b"\x03" * ((rows + 2) * stride))
    flat = maze.translate(TABLE)
    src = 0
    dst = stride + 1
    step = cols + 1
    for _ in range(rows):
        state[dst:dst + cols] = flat[src:src + cols]
        src += step
        dst += stride
    sp = maze.find(83)  # 'S'
    ep = maze.find(69)  # 'E'
    start = (sp // step + 1) * stride + sp % step + 1
    goal = (ep // step + 1) * stride + ep % step + 1
    state[start] = 1
    state[goal] = 2
    front_a = [start]
    front_b = [goal]
    level_a = 0
    level_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            front, mine, other = front_a, 1, 2
            level_a += 1
        else:
            front, mine, other = front_b, 2, 1
            level_b += 1
        answer = level_a + level_b
        nxt = []
        append = nxt.append
        for p in front:
            q = p - 1
            s = state[q]
            if not s:
                state[q] = mine
                append(q)
            elif s == other:
                return answer
            q = p + 1
            s = state[q]
            if not s:
                state[q] = mine
                append(q)
            elif s == other:
                return answer
            q = p - stride
            s = state[q]
            if not s:
                state[q] = mine
                append(q)
            elif s == other:
                return answer
            q = p + stride
            s = state[q]
            if not s:
                state[q] = mine
                append(q)
            elif s == other:
                return answer
        if mine == 1:
            front_a = nxt
        else:
            front_b = nxt
    return -1


def solve(data):
    if data.endswith(b"\n"):
        data = data[:-1]
    if not data:
        return b""
    answers = [str(solve_maze(maze)) for maze in data.split(b"\n\n")]
    return ("\n".join(answers) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = None
    try:
        name = None
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
        if name is None:
            raise OSError("no input file")
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
    except OSError:
        data = sys.stdin.buffer.read()
    result = solve(data)
    if out_path is None:
        sys.stdout.buffer.write(result)
    else:
        with open(out_path, "wb") as fh:
            fh.write(result)


if __name__ == "__main__":
    main()
