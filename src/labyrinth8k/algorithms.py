"""Perfect spanning-tree maze generation algorithms."""

from __future__ import annotations

import random
from collections.abc import Callable

Cell = tuple[int, int]
Edge = tuple[Cell, Cell]
GeneratorFn = Callable[[int, int, random.Random], list[Edge]]

DIRS: tuple[tuple[int, int], ...] = ((0, -1), (1, 0), (0, 1), (-1, 0))


def _in_bounds(x: int, y: int, cols: int, rows: int) -> bool:
    return 0 <= x < cols and 0 <= y < rows


def generate_dfs(cols: int, rows: int, rng: random.Random) -> list[Edge]:
    """Iterative Depth-First Search backtracker (signature high-river aesthetic)."""
    visited = [[False] * cols for _ in range(rows)]
    edges: list[Edge] = []
    stack: list[Cell] = [(0, 0)]
    visited[0][0] = True

    while stack:
        x, y = stack[-1]
        neighbors = [
            (x + dx, y + dy)
            for dx, dy in DIRS
            if _in_bounds(x + dx, y + dy, cols, rows) and not visited[y + dy][x + dx]
        ]
        if neighbors:
            nx, ny = rng.choice(neighbors)
            visited[ny][nx] = True
            edges.append(((x, y), (nx, ny)))
            stack.append((nx, ny))
        else:
            stack.pop()

    return edges


def generate_prim(cols: int, rows: int, rng: random.Random) -> list[Edge]:
    """Randomized Prim's algorithm producing dense organic branching."""
    in_tree = [[False] * cols for _ in range(rows)]
    edges: list[Edge] = []
    frontier: list[Edge] = []

    def push_frontier(x: int, y: int) -> None:
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if _in_bounds(nx, ny, cols, rows) and not in_tree[ny][nx]:
                frontier.append(((x, y), (nx, ny)))

    in_tree[0][0] = True
    push_frontier(0, 0)

    while frontier:
        idx = rng.randrange(len(frontier))
        a, b = frontier[idx]
        frontier[idx] = frontier[-1]
        frontier.pop()

        bx, by = b
        if not in_tree[by][bx]:
            in_tree[by][bx] = True
            edges.append((a, b))
            push_frontier(bx, by)

    return edges


class _DisjointSet:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        elif self.rank[ra] > self.rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            self.rank[ra] += 1
        return True


def generate_kruskal(cols: int, rows: int, rng: random.Random) -> list[Edge]:
    """Randomized Kruskal's algorithm using disjoint-set union."""
    dsu = _DisjointSet(cols * rows)
    candidates: list[Edge] = []
    for y in range(rows):
        for x in range(cols):
            if x + 1 < cols:
                candidates.append(((x, y), (x + 1, y)))
            if y + 1 < rows:
                candidates.append(((x, y), (x, y + 1)))

    rng.shuffle(candidates)
    edges: list[Edge] = []
    target = cols * rows - 1

    for (x1, y1), (x2, y2) in candidates:
        if dsu.union(y1 * cols + x1, y2 * cols + x2):
            edges.append(((x1, y1), (x2, y2)))
            if len(edges) == target:
                break

    return edges


def generate_hunt_and_kill(cols: int, rows: int, rng: random.Random) -> list[Edge]:
    """Hunt-and-Kill algorithm balancing serpentine passages and corner pockets."""
    visited = [[False] * cols for _ in range(rows)]
    edges: list[Edge] = []
    cx, cy = 0, 0
    visited[0][0] = True

    while True:
        unvisited = [
            (cx + dx, cy + dy)
            for dx, dy in DIRS
            if _in_bounds(cx + dx, cy + dy, cols, rows) and not visited[cy + dy][cx + dx]
        ]
        if unvisited:
            nx, ny = rng.choice(unvisited)
            visited[ny][nx] = True
            edges.append(((cx, cy), (nx, ny)))
            cx, cy = nx, ny
            continue

        found = False
        for y in range(rows):
            for x in range(cols):
                if visited[y][x]:
                    continue
                neighbors = [
                    (x + dx, y + dy)
                    for dx, dy in DIRS
                    if _in_bounds(x + dx, y + dy, cols, rows) and visited[y + dy][x + dx]
                ]
                if neighbors:
                    vx, vy = rng.choice(neighbors)
                    visited[y][x] = True
                    edges.append(((vx, vy), (x, y)))
                    cx, cy = x, y
                    found = True
                    break
            if found:
                break

        if not found:
            break

    return edges


def generate_wilson(cols: int, rows: int, rng: random.Random) -> list[Edge]:
    """Wilson's loop-erased random walk (uniform spanning tree)."""
    total = cols * rows
    in_tree = [False] * total
    in_tree[0] = True
    remaining = total - 1
    edges: list[Edge] = []
    next_dir = [-1] * total

    for start in range(1, total):
        if remaining == 0:
            break
        if in_tree[start]:
            continue

        curr = start
        while not in_tree[curr]:
            x, y = curr % cols, curr // cols
            valid = [
                d
                for d, (dx, dy) in enumerate(DIRS)
                if _in_bounds(x + dx, y + dy, cols, rows)
            ]
            chosen = rng.choice(valid)
            next_dir[curr] = chosen
            dx, dy = DIRS[chosen]
            curr = (y + dy) * cols + (x + dx)

        curr = start
        while not in_tree[curr]:
            d = next_dir[curr]
            x, y = curr % cols, curr // cols
            dx, dy = DIRS[d]
            nx, ny = x + dx, y + dy
            in_tree[curr] = True
            remaining -= 1
            edges.append(((x, y), (nx, ny)))
            curr = ny * cols + nx

    return edges


ALGORITHMS: dict[str, GeneratorFn] = {
    "dfs": generate_dfs,
    "prim": generate_prim,
    "kruskal": generate_kruskal,
    "hunt_and_kill": generate_hunt_and_kill,
    "wilson": generate_wilson,
}


def generate_maze(
    cols: int,
    rows: int,
    *,
    algorithm: str = "dfs",
    seed: str | None = None,
    rng: random.Random | None = None,
) -> list[Edge]:
    """Generate a spanning-tree maze using the selected registered algorithm."""
    key = algorithm.lower().replace("-", "_")
    if key not in ALGORITHMS:
        available = ", ".join(sorted(ALGORITHMS))
        raise ValueError(f"Unknown algorithm '{algorithm}'. Choose from: {available}")

    if rng is None:
        if seed is not None:
            from .prng import create_seeded_rng

            rng, _ = create_seeded_rng(seed, salt=f"{key}:{cols}x{rows}")
        else:
            rng = random.Random()

    return ALGORITHMS[key](cols, rows, rng)
