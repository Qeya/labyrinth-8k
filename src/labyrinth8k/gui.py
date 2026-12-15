"""Zero-dependency native desktop GUI (tkinter) for generating & exporting 8K maze PNGs."""

from __future__ import annotations

import random
import tkinter as tk
from datetime import UTC, datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .algorithms import ALGORITHMS, generate_maze
from .colors import PolarityMode, generate_random_color_pair
from .config import (
    DEFAULT_BG_COLOR,
    DEFAULT_SOLUTION_COLOR,
    DEFAULT_WALL_COLOR,
    MazeGeometry,
    Palette,
)
from .renderer import SolutionStyle, render_svg, save_png_from_svg, save_svg
from .solver import solve_maze


class LabyrinthApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("labyrinth-8k — 8K Maze Wallpaper Studio")
        self.geometry("1120x720")
        self.configure(bg="#0D1117")

        today = datetime.now(UTC).strftime("%Y-%m-%d")
        self.seed_var = tk.StringVar(value=today)
        self.algo_var = tk.StringVar(value="dfs")
        self.unit_var = tk.IntVar(value=160)
        self.border_var = tk.IntVar(value=2)
        self.color_mode_var = tk.StringVar(value="default")
        self.solution_var = tk.BooleanVar(value=False)
        self.solution_style_var = tk.StringVar(value="flush")
        self.status_var = tk.StringVar(value="Ready · 7680x4800 (8K 16:10)")

        self.palette = Palette(DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, DEFAULT_SOLUTION_COLOR)
        self.geometry_obj = MazeGeometry.from_canvas(7680, 4800, 160, 2)
        self.edges: list[tuple[tuple[int, int], tuple[int, int]]] = []
        self.solution: list[tuple[int, int]] = []

        self._build_layout()
        self.regenerate()

    def _build_layout(self) -> None:
        sidebar = tk.Frame(self, bg="#13161B", width=280, padx=16, pady=16)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="labyrinth-8k",
            bg="#13161B",
            fg="#FFFFFF",
            font=("Helvetica", 15, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        def add_label(text: str) -> None:
            tk.Label(sidebar, text=text, bg="#13161B", fg="#9BA3B0", font=("Helvetica", 10)).pack(
                anchor="w", pady=(10, 2)
            )

        add_label("Seed / Date")
        tk.Entry(
            sidebar, textvariable=self.seed_var, bg="#0D1117", fg="#FFFFFF", insertbackground="#FFF"
        ).pack(fill=tk.X)

        add_label("Algorithm")
        ttk.Combobox(
            sidebar,
            textvariable=self.algo_var,
            values=sorted(ALGORITHMS),
            state="readonly",
        ).pack(fill=tk.X)

        add_label("Grid Unit (default consistent 160)")
        tk.Scale(
            sidebar,
            from_=60,
            to=240,
            resolution=10,
            orient=tk.HORIZONTAL,
            variable=self.unit_var,
            bg="#13161B",
            fg="#FFFFFF",
            highlightthickness=0,
            command=lambda _: self.regenerate(),
        ).pack(fill=tk.X)

        add_label("Color Mode")
        color_combo = ttk.Combobox(
            sidebar,
            textvariable=self.color_mode_var,
            values=["default", "random", "random-dark", "random-light"],
            state="readonly",
        )
        color_combo.pack(fill=tk.X)
        color_combo.bind("<<ComboboxSelected>>", lambda _: self.regenerate())

        tk.Checkbutton(
            sidebar,
            text="Show Dark Red Solution",
            variable=self.solution_var,
            command=self._draw_preview,
            bg="#13161B",
            fg="#FFFFFF",
            selectcolor="#0D1117",
            activebackground="#13161B",
        ).pack(anchor="w", pady=(12, 4))

        add_label("Solution Style")
        style_combo = ttk.Combobox(
            sidebar,
            textvariable=self.solution_style_var,
            values=["flush", "line"],
            state="readonly",
        )
        style_combo.pack(fill=tk.X)
        style_combo.bind("<<ComboboxSelected>>", lambda _: self._draw_preview())

        tk.Button(
            sidebar,
            text="Roll Fresh Seed & Colors",
            command=self._roll_fresh,
            bg="#232830",
            fg="#FFFFFF",
            relief=tk.FLAT,
            pady=8,
        ).pack(fill=tk.X, pady=(16, 6))

        tk.Button(
            sidebar,
            text="Export 8K PNG",
            command=self._export_png,
            bg="#8B0000",
            fg="#FFFFFF",
            relief=tk.FLAT,
            pady=10,
        ).pack(fill=tk.X, pady=(4, 6))

        tk.Button(
            sidebar,
            text="Export 8K SVG",
            command=self._export_svg,
            bg="#1D2229",
            fg="#E6E9EF",
            relief=tk.FLAT,
            pady=8,
        ).pack(fill=tk.X)

        # Main preview canvas
        stage = tk.Frame(self, bg="#0D1117", padx=20, pady=20)
        stage.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(stage, bg="#0D1117", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _: self._draw_preview())

        tk.Label(
            stage,
            textvariable=self.status_var,
            bg="#0D1117",
            fg="#9BA3B0",
            font=("Courier", 10),
        ).pack(anchor="w", pady=(10, 0))

    def _roll_fresh(self) -> None:
        tag = f"{random.randrange(16**6):06x}"
        self.seed_var.set(f"{datetime.now(UTC).strftime('%Y-%m-%d')}-{tag}")
        self.regenerate()

    def regenerate(self) -> None:
        unit = int(self.unit_var.get())
        self.geometry_obj = MazeGeometry.from_canvas(
            7680, 4800, unit=unit, border_squares=int(self.border_var.get())
        )
        seed = self.seed_var.get().strip() or "daily"
        algo = self.algo_var.get()
        self.edges = generate_maze(
            self.geometry_obj.cols, self.geometry_obj.rows, algorithm=algo, seed=seed
        )
        analysis = solve_maze(self.geometry_obj.cols, self.geometry_obj.rows, self.edges)
        self.solution = analysis.solution

        mode = self.color_mode_var.get()
        if mode == "default":
            self.palette = Palette(DEFAULT_BG_COLOR, DEFAULT_WALL_COLOR, DEFAULT_SOLUTION_COLOR)
            color_note = f"Default {self.palette.bg}/{self.palette.wall}"
        else:
            polarity: PolarityMode = (
                "dark" if mode == "random-dark" else "light" if mode == "random-light" else "auto"
            )
            pair = generate_random_color_pair(seed, polarity=polarity)
            self.palette = pair.to_palette()
            color_note = f"Random {pair.polarity.upper()} {pair.bg}/{pair.wall} ({pair.contrast}:1)"

        self.status_var.set(
            f"7680x4800 · unit={unit}px · {self.geometry_obj.cols}x{self.geometry_obj.rows} · "
            f"path={analysis.solution_cells} steps · {color_note}"
        )
        self._draw_preview()

    def _draw_preview(self) -> None:
        self.canvas.delete("all")
        cw = max(100, self.canvas.winfo_width())
        ch = max(100, self.canvas.winfo_height())
        g = self.geometry_obj
        scale = min(cw / g.width, ch / g.height)
        ox = (cw - g.width * scale) / 2
        oy = (ch - g.height * scale) / 2

        self.canvas.create_rectangle(
            ox, oy, ox + g.width * scale, oy + g.height * scale, fill=self.palette.bg, outline=""
        )
        self.canvas.create_rectangle(
            ox + g.margin_x * scale,
            oy + g.margin_y * scale,
            ox + (g.margin_x + g.maze_w) * scale,
            oy + (g.margin_y + g.maze_h) * scale,
            fill=self.palette.wall,
            outline="",
        )

        w_px = max(1.0, g.unit * scale)
        ent_x = ox + g.origin_x * scale
        ent_y = oy + g.origin_y * scale
        self.canvas.create_line(
            ent_x, oy + (g.margin_y - g.unit // 2) * scale, ent_x, ent_y,
            fill=self.palette.bg, width=w_px, capstyle=tk.PROJECTING
        )
        for (x1, y1), (x2, y2) in self.edges:
            self.canvas.create_line(
                ox + (g.origin_x + x1 * g.cell_pitch) * scale,
                oy + (g.origin_y + y1 * g.cell_pitch) * scale,
                ox + (g.origin_x + x2 * g.cell_pitch) * scale,
                oy + (g.origin_y + y2 * g.cell_pitch) * scale,
                fill=self.palette.bg,
                width=w_px,
                capstyle=tk.PROJECTING,
            )
        ext_x = ox + (g.origin_x + (g.cols - 1) * g.cell_pitch) * scale
        ext_y = oy + (g.origin_y + (g.rows - 1) * g.cell_pitch) * scale
        self.canvas.create_line(
            ext_x, ext_y, ext_x, oy + (g.margin_y + g.maze_h + g.unit // 2) * scale,
            fill=self.palette.bg, width=w_px, capstyle=tk.PROJECTING
        )

        if self.solution_var.get() and self.solution:
            is_flush = self.solution_style_var.get() == "flush"
            sol_w = w_px if is_flush else max(1.5, w_px * 0.34)
            half = (g.unit // 2) if is_flush else int(g.unit * 0.17)
            pts: list[float] = [ent_x, oy + (g.margin_y + half) * scale]
            for cx, cy in self.solution:
                pts.extend([
                    ox + (g.origin_x + cx * g.cell_pitch) * scale,
                    oy + (g.origin_y + cy * g.cell_pitch) * scale,
                ])
            pts.extend([ext_x, oy + (g.margin_y + g.maze_h - half) * scale])
            self.canvas.create_line(
                *pts, fill=self.palette.solution, width=sol_w, capstyle=tk.PROJECTING
            )

    def _current_svg(self) -> str:
        style: SolutionStyle = "flush" if self.solution_style_var.get() == "flush" else "line"
        return render_svg(
            self.geometry_obj,
            self.edges,
            palette=self.palette,
            solution=self.solution if self.solution_var.get() else None,
            solution_style=style,
        )

    def _export_png(self) -> None:
        dest = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG image", "*.png")]
        )
        if not dest:
            return
        try:
            save_png_from_svg(
                self._current_svg(),
                Path(dest),
                width=self.geometry_obj.width,
                height=self.geometry_obj.height,
            )
            messagebox.showinfo("Exported", f"Saved crisp 8K PNG to:\n{dest}")
        except Exception as exc:
            messagebox.showerror("PNG Export Error", str(exc))

    def _export_svg(self) -> None:
        dest = filedialog.asksaveasfilename(
            defaultextension=".svg", filetypes=[("SVG vector", "*.svg")]
        )
        if not dest:
            return
        save_svg(self._current_svg(), Path(dest))
        messagebox.showinfo("Exported", f"Saved 8K SVG to:\n{dest}")


def launch_gui() -> int:
    app = LabyrinthApp()
    app.mainloop()
    return 0
