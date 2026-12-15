import pytest

from labyrinth8k.colors import generate_random_color_pair


@pytest.mark.parametrize("polarity", ["dark", "light", "auto"])
def test_random_opposite_colors_meet_contrast(polarity: str) -> None:
    solutions = set()
    for i in range(15):
        pair = generate_random_color_pair(f"2026-12-{i + 1:02d}", polarity=polarity)  # type: ignore[arg-type]
        assert pair.contrast >= 4.8
        assert pair.bg.startswith("#") and len(pair.bg) == 7
        assert pair.wall.startswith("#") and len(pair.wall) == 7
        assert pair.solution.startswith("#") and len(pair.solution) == 7
        assert pair.solution != pair.bg and pair.solution != pair.wall
        solutions.add(pair.solution)
        hue_diff = abs(pair.bg_hue - pair.wall_hue)
        hue_dist = min(hue_diff, 360 - hue_diff)
        assert 145 <= hue_dist <= 180
    assert len(solutions) > 5


def test_random_colors_are_deterministic_per_seed() -> None:
    a = generate_random_color_pair("2026-12-15", polarity="auto")
    b = generate_random_color_pair("2026-12-15", polarity="auto")
    assert a == b
