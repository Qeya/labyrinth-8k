"""Exact integer pixel geometry engine, resolution presets, and default slate palette."""

from __future__ import annotations

from dataclasses import dataclass

DEFAULT_BG_COLOR = "#0D1117"
DEFAULT_WALL_COLOR = "#4B5578"
DEFAULT_SOLUTION_COLOR = "#8B0000"
DEFAULT_UNIT = 160


@dataclass(frozen=True, slots=True)
class ResolutionPreset:
    name: str
    aspect: str
    width: int
    height: int
    default_unit: int = DEFAULT_UNIT
    default_border: int = 2


@dataclass(frozen=True, slots=True)
class Palette:
    bg: str = DEFAULT_BG_COLOR
    wall: str = DEFAULT_WALL_COLOR
    solution: str = DEFAULT_SOLUTION_COLOR


@dataclass(frozen=True, slots=True)
class MazeGeometry:
    """Exact auto-calculated integer grid framing for crisp, blur-free 8K wallpapers."""

    width: int
    height: int
    unit: int
    border_squares: int
    cell_pitch: int
    cols: int
    rows: int
    maze_w: int
    maze_h: int
    margin_x: int
    margin_y: int
    origin_x: int
    origin_y: int

    @classmethod
    def from_canvas(
        cls,
        width: int = 7680,
        height: int = 4800,
        unit: int = DEFAULT_UNIT,
        border_squares: int = 2,
    ) -> MazeGeometry:
        if width <= 0 or height <= 0:
            raise ValueError("Canvas width and height must be positive integers.")
        if unit < 4:
            raise ValueError("Unit pixel size must be at least 4.")
        if border_squares < 1:
            raise ValueError("border_squares must be at least 1.")

        cell_pitch = unit * 2
        cols = ((width // unit) - 2 * border_squares - 1) // 2
        rows = ((height // unit) - 2 * border_squares - 1) // 2

        if cols < 2 or rows < 2:
            raise ValueError(
                f"Unit={unit} and border={border_squares} leave fewer than 2x2 cells "
                f"inside {width}x{height} (got {cols}x{rows})."
            )

        maze_w = (2 * cols + 1) * unit
        maze_h = (2 * rows + 1) * unit
        margin_x = (width - maze_w) // 2
        margin_y = (height - maze_h) // 2

        origin_x = margin_x + unit + (unit // 2)
        origin_y = margin_y + unit + (unit // 2)

        return cls(
            width=width,
            height=height,
            unit=unit,
            border_squares=border_squares,
            cell_pitch=cell_pitch,
            cols=cols,
            rows=rows,
            maze_w=maze_w,
            maze_h=maze_h,
            margin_x=margin_x,
            margin_y=margin_y,
            origin_x=origin_x,
            origin_y=origin_y,
        )


PRESETS: dict[str, ResolutionPreset] = {
    "8k-16x10": ResolutionPreset("8k-16x10", "16:10", 7680, 4800, 160, 2),
    "8k-16x9": ResolutionPreset("8k-16x9", "16:9", 7680, 4320, 160, 2),
    "4k-16x10": ResolutionPreset("4k-16x10", "16:10", 3840, 2400, 80, 2),
    "5k-ultrawide": ResolutionPreset("5k-ultrawide", "21:9", 5120, 2160, 120, 2),
    "mobile": ResolutionPreset("mobile", "9:19.5", 1290, 2796, 60, 2),
}

PALETTES: dict[str, Palette] = {
    "default": Palette(DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, DEFAULT_SOLUTION_COLOR),
    "oled-pure": Palette("#000000", "#9E9E9E", "#8B0000"),
    "blueprint": Palette("#0A1628", "#7DA2C9", "#A51C1C"),
    "bone-paper": Palette("#F4F1EA", "#2B2B2B", "#8B0000"),
}
