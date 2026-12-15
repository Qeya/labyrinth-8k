import pytest

from labyrinth8k.algorithms import ALGORITHMS, generate_maze


@pytest.mark.parametrize("algo", sorted(ALGORITHMS))
def test_spanning_tree_invariants(algo: str) -> None:
    cols, rows = 15, 10
    edges = generate_maze(cols, rows, algorithm=algo, seed="2026-12-15")
    assert len(edges) == cols * rows - 1

    adj: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)

    visited = {(0, 0)}
    queue = [(0, 0)]
    while queue:
        curr = queue.pop()
        for nxt in adj.get(curr, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    assert len(visited) == cols * rows


@pytest.mark.parametrize("algo", sorted(ALGORITHMS))
def test_deterministic_reproducibility(algo: str) -> None:
    first = generate_maze(12, 8, algorithm=algo, seed="deterministic-check")
    second = generate_maze(12, 8, algorithm=algo, seed="deterministic-check")
    assert first == second
