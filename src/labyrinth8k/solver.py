"""Exact Breadth-First Search shortest-path solver and topological analyzer."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from .algorithms import Cell, Edge


@dataclass(frozen=True, slots=True)
class MazeAnalysis:
    cols: int
    rows: int
    total_cells: int
    edge_count: int
    solution: list[Cell]
    solution_cells: int
    coverage_pct: float
    turns: int
    dead_ends: int
    junctions: int


def solve_maze(cols: int, rows: int, edges: list[Edge]) -> MazeAnalysis:
    """Solve the unique path from (0, 0) to (cols - 1, rows - 1) and extract graph metrics."""
    total = cols * rows
    adj: list[list[int]] = [[] for _ in range(total)]

    for (x1, y1), (x2, y2) in edges:
        u = y1 * cols + x1
        v = y2 * cols + x2
        adj[u].append(v)
        adj[v].append(u)

    dead_ends = sum(1 for neighbors in adj if len(neighbors) == 1)
    junctions = sum(1 for neighbors in adj if len(neighbors) >= 3)

    start = 0
    goal = total - 1
    parent = [-1] * total
    visited = [False] * total
    visited[start] = True
    queue: deque[int] = deque([start])

    while queue:
        curr = queue.popleft()
        if curr == goal:
            break
        for nxt in adj[curr]:
            if not visited[nxt]:
                visited[nxt] = True
                parent[nxt] = curr
                queue.append(nxt)

    if not visited[goal]:
        raise RuntimeError("Maze graph is disconnected: no path from entrance to exit.")

    path_ids: list[int] = []
    cursor = goal
    while cursor != -1:
        path_ids.append(cursor)
        if cursor == start:
            break
        cursor = parent[cursor]
    path_ids.reverse()

    solution: list[Cell] = [(node % cols, node // cols) for node in path_ids]

    turns = 0
    for idx in range(1, len(solution) - 1):
        dx1 = solution[idx][0] - solution[idx - 1][0]
        dy1 = solution[idx][1] - solution[idx - 1][1]
        dx2 = solution[idx + 1][0] - solution[idx][0]
        dy2 = solution[idx + 1][1] - solution[idx][1]
        if (dx1, dy1) != (dx2, dy2):
            turns += 1

    coverage_pct = round((len(solution) / total) * 100.0, 1)

    return MazeAnalysis(
        cols=cols,
        rows=rows,
        total_cells=total,
        edge_count=len(edges),
        solution=solution,
        solution_cells=len(solution),
        coverage_pct=coverage_pct,
        turns=turns,
        dead_ends=dead_ends,
        junctions=junctions,
    )
