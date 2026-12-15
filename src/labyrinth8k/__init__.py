"""labyrinth8k: Deterministic 8K procedural maze wallpaper generator, random opposite-color engine & GUI."""

from .algorithms import ALGORITHMS, generate_maze
from .colors import RandomColorPair, contrast_ratio, generate_random_color_pair
from .config import DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, PALETTES, PRESETS, MazeGeometry, Palette
from .prng import create_seeded_rng
from .renderer import render_svg, save_png_from_svg, save_svg
from .solver import MazeAnalysis, solve_maze

__all__ = [
    "ALGORITHMS",
    "DEFAULT_BG_COLOR",
    "DEFAULT_WALL_COLOR",
    "PALETTES",
    "PRESETS",
    "MazeAnalysis",
    "MazeGeometry",
    "Palette",
    "RandomColorPair",
    "contrast_ratio",
    "create_seeded_rng",
    "generate_maze",
    "generate_random_color_pair",
    "render_svg",
    "save_png_from_svg",
    "save_svg",
    "solve_maze",
]

__version__ = "1.1.0"
