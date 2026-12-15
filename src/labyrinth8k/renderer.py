"""Crisp vector SVG renderer with minimalist flush dark-red solution and 8K PNG export."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Literal

from .algorithms import Cell, Edge
from .config import MazeGeometry, Palette

SolutionStyle = Literal["flush", "line"]


def render_svg(
    geometry: MazeGeometry,
    edges: list[Edge],
    *,
    palette: Palette | None = None,
    solution: list[Cell] | None = None,
    solution_style: SolutionStyle = "flush",
    solution_stroke_ratio: float = 0.34,
    description: str = "",
) -> str:
    """Build an exact-pixel SVG document for wallpaper or a minimalist flush dark-red solution."""
    pal = palette or Palette()
    g = geometry

    corridor_commands: list[str] = []

    # 1. Entrance hole: punches 1 square through the top perimeter into cell (0, 0)
    ent_x = g.origin_x
    ent_y = g.origin_y
    corridor_commands.append(f"M {ent_x} {g.margin_y - g.unit // 2} L {ent_x} {ent_y}")

    # 2. All internal corridors carved out of the solid wall block
    for (x1, y1), (x2, y2) in edges:
        px1 = g.origin_x + x1 * g.cell_pitch
        py1 = g.origin_y + y1 * g.cell_pitch
        px2 = g.origin_x + x2 * g.cell_pitch
        py2 = g.origin_y + y2 * g.cell_pitch
        corridor_commands.append(f"M {px1} {py1} L {px2} {py2}")

    # 3. Exit hole: punches 1 square through the bottom perimeter out of cell (cols-1, rows-1)
    ext_x = g.origin_x + (g.cols - 1) * g.cell_pitch
    ext_y = g.origin_y + (g.rows - 1) * g.cell_pitch
    corridor_commands.append(f"M {ext_x} {ext_y} L {ext_x} {g.margin_y + g.maze_h + g.unit // 2}")

    full_path = " ".join(corridor_commands)

    lines = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {g.width} {g.height}" width="{g.width}" height="{g.height}">'
        ),
    ]
    if description:
        escaped = description.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        lines.append(f"  <desc>{escaped}</desc>")

    lines.extend(
        [
            f'  <rect width="100%" height="100%" fill="{pal.bg}" />',
            (
                f'  <rect x="{g.margin_x}" y="{g.margin_y}" '
                f'width="{g.maze_w}" height="{g.maze_h}" fill="{pal.wall}" />'
            ),
            (
                f'  <path d="{full_path}" fill="none" stroke="{pal.bg}" '
                f'stroke-width="{g.unit}" stroke-linecap="square" stroke-linejoin="miter" />'
            ),
        ]
    )

    if solution:
        # Flush mode fills 100% of the corridor width seamlessly with zero inner gap/border,
        # aligned flush with the top entrance and bottom exit walls.
        sol_width = (
            g.unit if solution_style == "flush" else max(4, round(g.unit * solution_stroke_ratio))
        )
        half = sol_width // 2
        sol_points = [f"M {ent_x} {g.margin_y + half}"]
        for cx, cy in solution:
            sol_points.append(
                f"L {g.origin_x + cx * g.cell_pitch} {g.origin_y + cy * g.cell_pitch}"
            )
        sol_points.append(f"L {ext_x} {g.margin_y + g.maze_h - half}")
        lines.append(
            f'  <path d="{" ".join(sol_points)}" fill="none" stroke="{pal.solution}" '
            f'stroke-width="{sol_width}" stroke-linecap="square" stroke-linejoin="miter" />'
        )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def save_svg(svg_content: str, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg_content, encoding="utf-8")
    return output_path


def save_png_from_svg(
    svg_content: str,
    output_path: Path,
    *,
    width: int | None = None,
    height: int | None = None,
) -> Path:
    """Export crisp 8K PNG using native rsvg-convert (librsvg) or cairosvg fallback."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rsvg_bin = shutil.which("rsvg-convert")
    if rsvg_bin:
        cmd = [rsvg_bin, "-f", "png", "-o", str(output_path)]
        if width:
            cmd.extend(["-w", str(width)])
        if height:
            cmd.extend(["-h", str(height)])
        subprocess.run(cmd, input=svg_content.encode("utf-8"), check=True)
        return output_path

    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError(
            "PNG export requires either 'rsvg-convert' (librsvg) or 'cairosvg'. "
            "Install one via 'sudo apt install librsvg2-bin' or 'pip install -e .[png]'."
        ) from exc

    cairosvg.svg2png(
        bytestring=svg_content.encode("utf-8"),
        write_to=str(output_path),
        output_width=width,
        output_height=height,
    )
    return output_path
