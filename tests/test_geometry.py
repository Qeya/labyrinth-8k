import pytest

from labyrinth8k.config import DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, MazeGeometry


def test_default_8k_16x10_geometry() -> None:
    g = MazeGeometry.from_canvas(width=7680, height=4800, unit=160, border_squares=2)
    assert g.cols == 21
    assert g.rows == 12
    assert g.maze_w == 6880
    assert g.maze_h == 4000
    assert g.margin_x == 400
    assert g.margin_y == 400
    assert DEFAULT_BG_COLOR == "#0D1117"
    assert DEFAULT_WALL_COLOR == "#4B5578"


def test_easy_unit_scaling() -> None:
    dense = MazeGeometry.from_canvas(width=7680, height=4800, unit=80, border_squares=2)
    assert dense.cols == 45
    assert dense.rows == 27


def test_geometry_rejects_oversized_unit() -> None:
    with pytest.raises(ValueError):
        MazeGeometry.from_canvas(width=640, height=480, unit=200, border_squares=2)
