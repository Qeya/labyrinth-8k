<div align="center">

<h1>labyrinth-8k</h1>

<p><strong>Deterministic 8K 16:10 procedural maze wallpapers exported daily as crisp PNG & SVG, featuring default GitHub slate (#0D1117 / #4B5578), a daily random opposite-color light/dark edition, a flush solution path, and a native desktop GUI.</strong></p>

<p>
  <a href="https://github.com/Qeya/labyrinth-8k/actions/workflows/daily-maze.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/Qeya/labyrinth-8k/daily-maze.yml?branch=main&label=daily%20build&style=flat-square&color=8B0000" alt="Daily Maze Workflow" />
  </a>
  <img src="https://img.shields.io/badge/resolution-7680x4800%20PNG-0D1117?style=flat-square" alt="8K PNG Resolution" />
  <img src="https://img.shields.io/badge/unit-160px%20consistent-4B5578?style=flat-square" alt="Unit 160px" />
  <img src="https://img.shields.io/badge/python-3.11%2B-262626?style=flat-square" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/committer-vowi-1a1a1a?style=flat-square" alt="Machine Account" />
  <img src="https://img.shields.io/badge/license-GPLv3%20%2F%20CC%20BY--SA%204.0-404040?style=flat-square" alt="GPLv3 / CC BY-SA 4.0" />
</p>

<p>
  <a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest.png"><strong>Download 8K Wallpaper (PNG)</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest_color.png"><strong>Download Random Color Edition</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest_solution.png"><strong>Download Solution</strong></a>
  &nbsp;&middot;&nbsp;
  <a href="#changing-grid-size-unit"><strong>Resize Guide</strong></a>
</p>

<br />

<a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest.png">
  <img src="daily/latest.svg" alt="Today's 8K procedural maze wallpaper" width="100%" />
</a>

</div>

<br />

<details>
<summary>Reveal Today's Flush Dark-Red Solution</summary>

<br />

<a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest_solution.png">
  <img src="daily/latest_solution.svg" alt="Today's 8K maze solution highlighted flush in dark red" width="100%" />
</a>

</details>

---

## Random Color Edition (Daily Light / Dark Opposite Pair)

Alongside the consistent GitHub Slate default (`#0D1117` background + `#4B5578` walls), the daily build rolls a deterministic **Random Light or Dark Opposite-Color Edition** — randomly choosing light or dark polarity, picking a base hue, pairing it with its opposite color-wheel hue (`145°–215°` offset), and enforcing `>= 4.8:1` WCAG contrast.

<!-- MAZE:RANDOM_COLOR:START -->
<p align="center">
  <sub>Today's roll: <strong>DARK</strong> polarity &middot; BG <code>#161D11</code> &middot; Wall <code>#B998C8</code> &middot; Solution <code>#277AA0</code> &middot; Contrast <code>6.89:1</code></sub>
</p>

<a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest_color.png">
  <img src="daily/latest_color.svg" alt="Today's random opposite-color 8K maze wallpaper" width="100%" />
</a>

<br />

<details>
<summary>Reveal Random Color Solution (<code>#277AA0</code>)</summary>

<br />

<a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/daily/latest_color_solution.png">
  <img src="daily/latest_color_solution.svg" alt="Today's random color maze solution" width="100%" />
</a>

</details>
<!-- MAZE:RANDOM_COLOR:END -->

---

## Today's Blueprint

<!-- MAZE:DAILY_STATS:START -->

| Specification         | Value                                                                                  |
| :-------------------- | :------------------------------------------------------------------------------------- |
| **Edition Date**      | `2026-12-15`                                                                           |
| **Seed Input / Hash** | `2026-12-15` (`95666ca1a916`)                                                          |
| **Algorithm**         | Iterative DFS Backtracker (`dfs`)                                                      |
| **Canvas / Export**   | `7680 x 4800 px` (8K PNG + SVG)                                                        |
| **Consistent Unit**   | `160px` grid square &middot; `400 x 400px` outer margin                                |
| **Grid Topology**     | `21 x 12` (`252` cells, `251` passages)                                                |
| **Optimal Solution**  | `130` cells (`51.6%` traversal) &middot; `80` turns                                    |
| **Default Palette**   | BG `#0D1117` &middot; Wall `#4B5578` &middot; Flush Solution `#8B0000`                 |
| **Random Color Trio** | `dark` &middot; BG `#161D11` &middot; Wall `#B998C8` &middot; Sol `#277AA0` (`6.89:1`) |

<!-- MAZE:DAILY_STATS:END -->

---

## Changing Grid Size (`UNIT`)

The daily automated wallpaper stays locked to a consistent **`UNIT = 160`** (`21 x 12` cells at 8K 16:10) for balanced desktop readability. Want a denser labyrinth or bolder minimal blocks? **Change a single number** — every margin, pitch, and corridor recalculates automatically with exact integer symmetry:

```bash
# Default consistent daily density (21 x 12 cells)
labyrinth8k generate --unit 160 --png

# Ultra-dense labyrinth — 4x the corridors (45 x 27 cells)
labyrinth8k generate --unit 80 --png

# Bold minimal architecture (13 x 7 cells)
labyrinth8k generate --unit 240 --png
```

### Live Example: `UNIT = 80` (Freshly Generated `45 x 27` Grid)

<a href="https://raw.githubusercontent.com/Qeya/labyrinth-8k/main/examples/dense_unit80.svg">
  <img src="examples/dense_unit80.svg" alt="Freshly generated 8K maze with UNIT=80 showing easy size scaling" width="100%" />
</a>

---

## Built-In Desktop GUI & CLI

Requires **Python 3.11+**. Includes a zero-dependency native desktop GUI (`tkinter`) plus full CLI and 8K PNG export.

```bash
# Install editable package
pip install -e .

# Launch the interactive Desktop GUI (live preview, unit slider, random light/dark color roller & 8K PNG export)
labyrinth8k gui

# Run the daily pipeline locally (exports 8K PNG + SVG for default, solution, and random color editions)
labyrinth8k daily --update-readme --png --archive

# Roll a fresh random opposite-color light or dark wallpaper directly from CLI
labyrinth8k generate --color-mode random --unit 160 --png --out ./maze_random.svg
labyrinth8k generate --color-mode random-light --unit 120 --png --out ./maze_light.svg
labyrinth8k generate --color-mode random-dark --unit 160 --png --out ./maze_dark.svg
```

> **8K PNG Rasterization**: The renderer automatically uses `rsvg-convert` (`librsvg`, fastest for 8K) or `cairosvg` (`pip install -e ".[png]"`) — whichever is installed.

---

## Recent Archive

<!-- MAZE:HISTORY:START -->

| Date         | Seed Hash      | Algorithm | Grid    | Path Steps | Random Pair                | Files                                                                                                           |
| :----------- | :------------- | :-------- | :------ | ---------: | :------------------------- | :-------------------------------------------------------------------------------------------------------------- |
| `2026-12-15` | `95666ca1a916` | `dfs`     | `21x12` |      `130` | `dark` `#161D11`/`#B998C8` | [PNG](daily/latest.png) &middot; [Color](daily/latest_color.png) &middot; [Solution](daily/latest_solution.png) |

<!-- MAZE:HISTORY:END -->

---

<div align="center">
  <sub>Code licensed under <a href="LICENSE">GNU GPLv3</a> &middot; Generated wallpapers (<code>daily/</code>, <code>archive/</code>, <code>examples/</code>) licensed under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> &middot; Committed daily by <code>@vowi</code></sub>
</div>
