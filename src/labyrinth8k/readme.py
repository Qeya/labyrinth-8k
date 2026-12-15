"""Safe marker-based README.md updater for daily stats, random color edition, and history."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

STATS_START = "<!-- MAZE:DAILY_STATS:START -->"
STATS_END = "<!-- MAZE:DAILY_STATS:END -->"
RANDOM_START = "<!-- MAZE:RANDOM_COLOR:START -->"
RANDOM_END = "<!-- MAZE:RANDOM_COLOR:END -->"
HISTORY_START = "<!-- MAZE:HISTORY:START -->"
HISTORY_END = "<!-- MAZE:HISTORY:END -->"

ALGO_LABELS = {
    "dfs": "Iterative DFS Backtracker",
    "prim": "Randomized Prim's",
    "kruskal": "Randomized Kruskal's",
    "hunt_and_kill": "Hunt-and-Kill",
    "wilson": "Wilson's Loop-Erased Walk",
}


def _replace_marker_block(text: str, start: str, end: str, body: str) -> str:
    pattern = re.compile(rf"{re.escape(start)}.*?{re.escape(end)}", flags=re.DOTALL)
    replacement = f"{start}\n{body}\n{end}"
    if not pattern.search(text):
        return text
    return pattern.sub(replacement, text, count=1)


def format_stats_table(manifest: dict[str, Any]) -> str:
    algo_key = str(manifest["algorithm"])
    algo_name = ALGO_LABELS.get(algo_key, algo_key)
    rc = manifest.get("random_color", {})
    rows = [
        "| Specification | Value |",
        "| :--- | :--- |",
        f"| **Edition Date** | `{manifest['date']}` |",
        f"| **Seed Input / Hash** | `{manifest['seed']}` (`{manifest['seed_fingerprint']}`) |",
        f"| **Algorithm** | {algo_name} (`{algo_key}`) |",
        f"| **Canvas / Export** | `{manifest['width']} x {manifest['height']} px` (8K PNG + SVG) |",
        (
            f"| **Consistent Unit** | `{manifest['unit']}px` grid square &middot; "
            f"`{manifest['margin_x']} x {manifest['margin_y']}px` outer margin |"
        ),
        (
            f"| **Grid Topology** | `{manifest['cols']} x {manifest['rows']}` "
            f"(`{manifest['total_cells']}` cells, `{manifest['edge_count']}` passages) |"
        ),
        (
            f"| **Optimal Solution** | `{manifest['solution_cells']}` cells "
            f"(`{manifest['coverage_pct']}%` traversal) &middot; `{manifest['turns']}` turns |"
        ),
        (
            f"| **Default Palette** | BG `{manifest['bg_color']}` &middot; "
            f"Wall `{manifest['wall_color']}` &middot; "
            f"Flush Solution `{manifest['solution_color']}` |"
        ),
        (
            f"| **Random Color Pair** | `{rc.get('polarity', 'dark')}` &middot; "
            f"BG `{rc.get('bg', '')}` &middot; Wall `{rc.get('wall', '')}` "
            f"(`{rc.get('contrast', '')}:1`) |"
        ),
    ]
    return "\n".join(rows)


def _extract_existing_history_rows(text: str) -> list[str]:
    match = re.search(
        rf"{re.escape(HISTORY_START)}(.*?){re.escape(HISTORY_END)}",
        text,
        flags=re.DOTALL,
    )
    if not match:
        return []
    lines = [line.strip() for line in match.group(1).splitlines() if line.strip().startswith("|")]
    return lines[2:] if len(lines) > 2 else []


def update_readme(
    readme_path: Path,
    manifest: dict[str, Any],
    *,
    archived: bool = False,
    png_exported: bool = True,
    max_history: int = 14,
) -> None:
    """Update daily blueprint stats, random color caption, and rolling history inside README.md."""
    content = readme_path.read_text(encoding="utf-8")
    ext = "png" if png_exported else "svg"

    content = _replace_marker_block(content, STATS_START, STATS_END, format_stats_table(manifest))

    rc = manifest.get("random_color", {})
    random_block = (
        f'<p align="center">\n'
        f"  <sub>Today's roll: <strong>{str(rc.get('polarity', 'dark')).upper()}</strong> polarity "
        f"&middot; BG <code>{rc.get('bg', '')}</code> "
        f"&middot; Wall <code>{rc.get('wall', '')}</code> "
        f"&middot; Solution <code>{rc.get('solution', '')}</code> "
        f"&middot; Contrast <code>{rc.get('contrast', '')}:1</code></sub>\n"
        f"</p>\n\n"
        f'<a href="daily/latest_color.{ext}">\n'
        f'  <img src="daily/latest_color.svg" '
        f'alt="Daily random opposite-color 8K maze wallpaper" width="100%" />\n'
        f"</a>\n\n"
        f"<br />\n\n"
        f"<details>\n"
        f"<summary>Reveal Random Color Solution "
        f"(<code>{rc.get('solution', '')}</code>)</summary>\n\n"
        f"<br />\n\n"
        f'<a href="daily/latest_color_solution.{ext}">\n'
        f'  <img src="daily/latest_color_solution.svg" '
        f'alt="Daily random color maze solution" width="100%" />\n'
        f"</a>\n\n"
        f"</details>"
    )
    content = _replace_marker_block(content, RANDOM_START, RANDOM_END, random_block)

    date_str = str(manifest["date"])
    if archived:
        links = (
            f"[Wallpaper](archive/{date_str}.{ext}) &middot; "
            f"[Color](archive/{date_str}_color.{ext}) &middot; "
            f"[Solution](archive/{date_str}_solution.{ext})"
        )
    else:
        links = (
            f"[Wallpaper](daily/latest.{ext}) &middot; "
            f"[Color](daily/latest_color.{ext}) &middot; "
            f"[Solution](daily/latest_solution.{ext})"
        )

    new_row = (
        f"| `{date_str}` | `{manifest['seed_fingerprint']}` | `{manifest['algorithm']}` | "
        f"`{manifest['cols']}x{manifest['rows']}` | `{manifest['solution_cells']}` | "
        f"`{rc.get('polarity', 'dark')}` `{rc.get('bg', '')}`/`{rc.get('wall', '')}` | {links} |"
    )

    existing_rows = [
        row
        for row in _extract_existing_history_rows(content)
        if not row.startswith(f"| `{date_str}`")
    ]
    history_rows = [new_row, *existing_rows[: max_history - 1]]
    history_block = "\n".join(
        [
            "| Date | Seed Hash | Algorithm | Grid | Path Steps | Random Pair | Files |",
            "| :--- | :--- | :--- | :--- | ---: | :--- | :--- |",
            *history_rows,
        ]
    )
    content = _replace_marker_block(content, HISTORY_START, HISTORY_END, history_block)
    readme_path.write_text(content, encoding="utf-8")
