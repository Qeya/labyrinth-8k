from labyrinth8k.algorithms import generate_maze
from labyrinth8k.config import DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, MazeGeometry, Palette
from labyrinth8k.renderer import render_svg
from labyrinth8k.solver import solve_maze


def test_flush_dark_red_solution_svg() -> None:
    g = MazeGeometry.from_canvas(width=7680, height=4800, unit=160, border_squares=2)
    edges = generate_maze(g.cols, g.rows, algorithm="dfs", seed="2026-12-15")
    analysis = solve_maze(g.cols, g.rows, edges)

    assert analysis.solution[0] == (0, 0)
    assert analysis.solution[-1] == (g.cols - 1, g.rows - 1)

    pal = Palette(bg=DEFAULT_BG_COLOR, wall=DEFAULT_WALL_COLOR, solution="#8B0000")
    clean_svg = render_svg(g, edges, palette=pal)
    solved_svg = render_svg(
        g, edges, palette=pal, solution=analysis.solution, solution_style="flush"
    )

    assert 'stroke="#8B0000"' not in clean_svg
    assert 'stroke="#8B0000" stroke-width="160"' in solved_svg
    assert 'viewBox="0 0 7680 4800"' in solved_svg
