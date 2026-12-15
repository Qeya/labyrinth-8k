"""Command-line interface for daily 8K PNG/SVG generation, random colors, and native GUI."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from .algorithms import ALGORITHMS, generate_maze
from .colors import PolarityMode, generate_random_color_pair
from .config import (
    DEFAULT_BG_COLOR,
    DEFAULT_SOLUTION_COLOR,
    DEFAULT_UNIT,
    DEFAULT_WALL_COLOR,
    PALETTES,
    PRESETS,
    MazeGeometry,
    Palette,
)
from .prng import create_seeded_rng
from .readme import update_readme
from .renderer import SolutionStyle, render_svg, save_png_from_svg, save_svg
from .solver import solve_maze


def _build_daily_bundle(
    *,
    seed: str,
    date_label: str,
    algorithm: str,
    width: int,
    height: int,
    unit: int,
    border: int,
    palette: Palette,
    solution_style: SolutionStyle,
    random_polarity: PolarityMode,
) -> tuple[str, str, str, str, dict[str, Any]]:
    geometry = MazeGeometry.from_canvas(
        width=width,
        height=height,
        unit=unit,
        border_squares=border,
    )
    algo_key = algorithm.lower().replace("-", "_")
    rng, fingerprint = create_seeded_rng(seed, salt=f"{algo_key}:{geometry.cols}x{geometry.rows}")
    edges = generate_maze(geometry.cols, geometry.rows, algorithm=algo_key, rng=rng)
    analysis = solve_maze(geometry.cols, geometry.rows, edges)

    random_pair = generate_random_color_pair(seed, polarity=random_polarity)

    desc = (
        f"labyrinth-8k | date={date_label} | seed={seed} ({fingerprint}) | "
        f"algo={algo_key} | grid={geometry.cols}x{geometry.rows}"
    )
    wallpaper_svg = render_svg(geometry, edges, palette=palette, description=desc)
    solution_svg = render_svg(
        geometry,
        edges,
        palette=palette,
        solution=analysis.solution,
        solution_style=solution_style,
        description=f"{desc} | solution_steps={analysis.solution_cells}",
    )
    random_color_svg = render_svg(
        geometry,
        edges,
        palette=random_pair.to_palette(),
        description=f"{desc} | random={random_pair.polarity} {random_pair.bg}/{random_pair.wall}",
    )
    random_color_solution_svg = render_svg(
        geometry,
        edges,
        palette=random_pair.to_palette(),
        solution=analysis.solution,
        solution_style=solution_style,
        description=(
            f"{desc} | random={random_pair.polarity} {random_pair.bg}/{random_pair.wall} "
            f"| sol={random_pair.solution}"
        ),
    )

    manifest: dict[str, Any] = {
        "date": date_label,
        "seed": seed,
        "seed_fingerprint": fingerprint,
        "algorithm": algo_key,
        "width": geometry.width,
        "height": geometry.height,
        "unit": geometry.unit,
        "border_squares": geometry.border_squares,
        "cols": geometry.cols,
        "rows": geometry.rows,
        "margin_x": geometry.margin_x,
        "margin_y": geometry.margin_y,
        "total_cells": analysis.total_cells,
        "edge_count": analysis.edge_count,
        "solution_cells": analysis.solution_cells,
        "coverage_pct": analysis.coverage_pct,
        "turns": analysis.turns,
        "dead_ends": analysis.dead_ends,
        "junctions": analysis.junctions,
        "bg_color": palette.bg,
        "wall_color": palette.wall,
        "solution_color": palette.solution,
        "solution_style": solution_style,
        "random_color": {
            "polarity": random_pair.polarity,
            "bg": random_pair.bg,
            "wall": random_pair.wall,
            "solution": random_pair.solution,
            "contrast": random_pair.contrast,
        },
    }
    return wallpaper_svg, solution_svg, random_color_svg, random_color_solution_svg, manifest


def _cmd_daily(args: argparse.Namespace) -> int:
    target_date = args.date or datetime.now(UTC).strftime("%Y-%m-%d")
    palette = Palette(bg=args.bg_color, wall=args.wall_color, solution=args.solution_color)

    (
        wallpaper_svg,
        solution_svg,
        random_color_svg,
        random_color_solution_svg,
        manifest,
    ) = _build_daily_bundle(
        seed=target_date,
        date_label=target_date,
        algorithm=args.algorithm,
        width=args.width,
        height=args.height,
        unit=args.unit,
        border=args.border,
        palette=palette,
        solution_style=args.solution_style,
        random_polarity=args.random_polarity,
    )

    daily_dir = Path(args.daily_dir)
    save_svg(wallpaper_svg, daily_dir / "latest.svg")
    save_svg(solution_svg, daily_dir / "latest_solution.svg")
    save_svg(random_color_svg, daily_dir / "latest_color.svg")
    save_svg(random_color_solution_svg, daily_dir / "latest_color_solution.svg")
    (daily_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    if args.png:
        save_png_from_svg(
            wallpaper_svg, daily_dir / "latest.png", width=args.width, height=args.height
        )
        save_png_from_svg(
            solution_svg, daily_dir / "latest_solution.png", width=args.width, height=args.height
        )
        save_png_from_svg(
            random_color_svg, daily_dir / "latest_color.png", width=args.width, height=args.height
        )
        save_png_from_svg(
            random_color_solution_svg,
            daily_dir / "latest_color_solution.png",
            width=args.width,
            height=args.height,
        )

    if args.archive:
        archive_dir = Path(args.archive_dir)
        save_svg(wallpaper_svg, archive_dir / f"{target_date}.svg")
        save_svg(solution_svg, archive_dir / f"{target_date}_solution.svg")
        save_svg(random_color_svg, archive_dir / f"{target_date}_color.svg")
        save_svg(random_color_solution_svg, archive_dir / f"{target_date}_color_solution.svg")
        if args.png:
            save_png_from_svg(
                wallpaper_svg,
                archive_dir / f"{target_date}.png",
                width=args.width,
                height=args.height,
            )
            save_png_from_svg(
                solution_svg,
                archive_dir / f"{target_date}_solution.png",
                width=args.width,
                height=args.height,
            )
            save_png_from_svg(
                random_color_svg,
                archive_dir / f"{target_date}_color.png",
                width=args.width,
                height=args.height,
            )
            save_png_from_svg(
                random_color_solution_svg,
                archive_dir / f"{target_date}_color_solution.png",
                width=args.width,
                height=args.height,
            )

    if args.update_readme:
        update_readme(Path(args.readme), manifest, archived=args.archive, png_exported=args.png)

    rc = manifest["random_color"]
    print(
        f"[{target_date}] Generated {manifest['width']}x{manifest['height']} maze "
        f"(unit={manifest['unit']}px, {manifest['cols']}x{manifest['rows']}, "
        f"random={rc['polarity']} {rc['bg']}/{rc['wall']})"
    )
    return 0


def _cmd_generate(args: argparse.Namespace) -> int:
    preset = PRESETS[args.preset] if args.preset else None
    width = args.width or (preset.width if preset else 7680)
    height = args.height or (preset.height if preset else 4800)
    unit = args.unit or (preset.default_unit if preset else DEFAULT_UNIT)
    border = args.border or (preset.default_border if preset else 2)
    seed = args.seed or datetime.now(UTC).strftime("%Y-%m-%d")

    if args.color_mode in ("random", "random-dark", "random-light"):
        pol: Literal["auto", "dark", "light"] = (
            "dark"
            if args.color_mode == "random-dark"
            else "light"
            if args.color_mode == "random-light"
            else "auto"
        )
        pair = generate_random_color_pair(seed, polarity=pol)
        palette = pair.to_palette()
    else:
        base_palette = PALETTES.get(args.palette, Palette())
        palette = Palette(
            bg=args.bg_color or base_palette.bg,
            wall=args.wall_color or base_palette.wall,
            solution=args.solution_color or base_palette.solution,
        )

    geometry = MazeGeometry.from_canvas(
        width=width, height=height, unit=unit, border_squares=border
    )
    edges = generate_maze(geometry.cols, geometry.rows, algorithm=args.algorithm, seed=seed)
    analysis = solve_maze(geometry.cols, geometry.rows, edges)

    wallpaper_svg = render_svg(geometry, edges, palette=palette)
    solution_svg = render_svg(
        geometry,
        edges,
        palette=palette,
        solution=analysis.solution,
        solution_style=args.solution_style,
    )

    out_path = Path(args.out)
    save_svg(wallpaper_svg, out_path)
    if args.solution_out:
        save_svg(solution_svg, Path(args.solution_out))
    if args.png:
        save_png_from_svg(wallpaper_svg, out_path.with_suffix(".png"), width=width, height=height)
        if args.solution_out:
            save_png_from_svg(
                solution_svg,
                Path(args.solution_out).with_suffix(".png"),
                width=width,
                height=height,
            )

    print(
        f"Saved {out_path} ({width}x{height}, unit={unit}px, "
        f"palette={palette.bg}/{palette.wall}, path={analysis.solution_cells} steps)"
    )
    return 0


def _cmd_gui(_: argparse.Namespace) -> int:
    from .gui import launch_gui

    return launch_gui()


def _cmd_presets(_: argparse.Namespace) -> int:
    print("Resolution Presets:")
    for key, p in PRESETS.items():
        print(
            f"  {key:<14} {p.width}x{p.height} ({p.aspect:<6})  "
            f"unit={p.default_unit}  border={p.default_border}"
        )
    print("\nPalettes:")
    for key, pal in PALETTES.items():
        print(f"  {key:<16} bg={pal.bg}  wall={pal.wall}  solution={pal.solution}")
    print("\nColor Modes: default, random, random-dark, random-light")
    print("Algorithms: " + ", ".join(sorted(ALGORITHMS)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="labyrinth8k",
        description=(
            "Deterministic 8K procedural maze wallpaper generator, random color engine & GUI."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    daily = sub.add_parser(
        "daily", help="Generate daily 8K wallpaper, flush solution, random color edition & README."
    )
    daily.add_argument("--date", default="", help="ISO date YYYY-MM-DD (defaults to today UTC)")
    daily.add_argument("--algorithm", default="dfs", choices=sorted(ALGORITHMS))
    daily.add_argument("--width", type=int, default=7680)
    daily.add_argument("--height", type=int, default=4800)
    daily.add_argument("--unit", type=int, default=DEFAULT_UNIT)
    daily.add_argument("--border", type=int, default=2)
    daily.add_argument("--bg-color", default=DEFAULT_BG_COLOR)
    daily.add_argument("--wall-color", default=DEFAULT_WALL_COLOR)
    daily.add_argument("--solution-color", default=DEFAULT_SOLUTION_COLOR)
    daily.add_argument("--solution-style", default="flush", choices=["flush", "line"])
    daily.add_argument("--random-polarity", default="auto", choices=["auto", "dark", "light"])
    daily.add_argument("--daily-dir", default="daily")
    daily.add_argument("--archive", action="store_true")
    daily.add_argument("--archive-dir", default="archive")
    daily.add_argument(
        "--png", action="store_true", help="Export 8K PNGs via rsvg-convert or cairosvg"
    )
    daily.add_argument("--update-readme", action="store_true")
    daily.add_argument("--readme", default="README.md")
    daily.set_defaults(func=_cmd_daily)

    gen = sub.add_parser(
        "generate", help="Generate a custom maze wallpaper with optional random opposite colors."
    )
    gen.add_argument("--seed", default="")
    gen.add_argument("--algorithm", default="dfs", choices=sorted(ALGORITHMS))
    gen.add_argument("--preset", choices=sorted(PRESETS), default="8k-16x10")
    gen.add_argument("--width", type=int, default=0)
    gen.add_argument("--height", type=int, default=0)
    gen.add_argument("--unit", type=int, default=0)
    gen.add_argument("--border", type=int, default=0)
    gen.add_argument(
        "--color-mode",
        default="default",
        choices=["default", "random", "random-dark", "random-light"],
    )
    gen.add_argument("--palette", default="default", choices=sorted(PALETTES))
    gen.add_argument("--bg-color", default="")
    gen.add_argument("--wall-color", default="")
    gen.add_argument("--solution-color", default="")
    gen.add_argument("--solution-style", default="flush", choices=["flush", "line"])
    gen.add_argument("--png", action="store_true", help="Also export 8K PNG")
    gen.add_argument("--out", default="maze_8k.svg")
    gen.add_argument("--solution-out", default="maze_8k_solution.svg")
    gen.set_defaults(func=_cmd_generate)

    gui = sub.add_parser("gui", help="Launch the interactive desktop GUI studio.")
    gui.set_defaults(func=_cmd_gui)

    presets = sub.add_parser(
        "presets", help="List available resolutions, palettes, and algorithms."
    )
    presets.set_defaults(func=_cmd_presets)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
