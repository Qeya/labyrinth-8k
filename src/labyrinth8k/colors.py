"""Random opposite-polarity light/dark color generator with WCAG contrast guarantee."""

from __future__ import annotations

import colorsys
import random
from dataclasses import dataclass
from typing import Literal

from .config import Palette
from .prng import create_seeded_rng

PolarityMode = Literal["auto", "dark", "light"]


@dataclass(frozen=True, slots=True)
class RandomColorPair:
    bg: str
    wall: str
    solution: str
    polarity: Literal["dark", "light"]
    bg_hue: int
    wall_hue: int
    contrast: float

    def to_palette(self) -> Palette:
        return Palette(bg=self.bg, wall=self.wall, solution=self.solution)


def _hsl_to_rgb(h_deg: float, s_pct: float, l_pct: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h_deg / 360.0, l_pct / 100.0, s_pct / 100.0)
    return round(r * 255), round(g * 255), round(b * 255)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    def linearize(channel: int) -> float:
        v = channel / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_ratio(rgb_a: tuple[int, int, int], rgb_b: tuple[int, int, int]) -> float:
    """Compute WCAG 2.1 contrast ratio between two RGB colors."""
    l1 = _relative_luminance(rgb_a)
    l2 = _relative_luminance(rgb_b)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def generate_random_color_pair(
    seed: str | None = None,
    *,
    polarity: PolarityMode = "auto",
) -> RandomColorPair:
    """Roll a random light or dark color paired with an opposite hue & opposite luminance color."""
    if seed is not None:
        rng, _ = create_seeded_rng(seed, salt=f"color-pair:{polarity}")
    else:
        rng = random.Random()

    chosen_polarity: Literal["dark", "light"]
    if polarity == "auto":
        chosen_polarity = "dark" if rng.random() < 0.5 else "light"
    else:
        chosen_polarity = polarity

    bg_hue = rng.randrange(0, 360)
    # Opposite side of the color wheel (145° to 215° offset)
    wall_hue = (bg_hue + rng.randrange(145, 216)) % 360

    if chosen_polarity == "dark":
        bg_s = rng.randrange(18, 43)
        bg_l = rng.randrange(7, 13)
        wall_s = rng.randrange(24, 55)
        wall_l = rng.randrange(56, 74)
    else:
        bg_s = rng.randrange(16, 39)
        bg_l = rng.randrange(88, 95)
        wall_s = rng.randrange(26, 57)
        wall_l = rng.randrange(18, 32)

    bg_rgb = _hsl_to_rgb(bg_hue, bg_s, bg_l)
    wall_rgb = _hsl_to_rgb(wall_hue, wall_s, wall_l)
    ratio = contrast_ratio(bg_rgb, wall_rgb)

    for _ in range(15):
        if ratio >= 4.8:
            break
        wall_l = min(86, wall_l + 3) if chosen_polarity == "dark" else max(10, wall_l - 3)
        wall_rgb = _hsl_to_rgb(wall_hue, wall_s, wall_l)
        ratio = contrast_ratio(bg_rgb, wall_rgb)

    # Dynamic perpendicular accent hue (~75°-110° away from both BG and opposite wall)
    side = 1 if rng.random() < 0.5 else -1
    sol_hue = (bg_hue + side * rng.randrange(75, 111)) % 360
    sol_s = rng.randrange(54, 75)
    sol_l = rng.randrange(32, 43) if chosen_polarity == "dark" else rng.randrange(44, 55)
    sol_rgb = _hsl_to_rgb(sol_hue, sol_s, sol_l)

    return RandomColorPair(
        bg=_rgb_to_hex(bg_rgb),
        wall=_rgb_to_hex(wall_rgb),
        solution=_rgb_to_hex(sol_rgb),
        polarity=chosen_polarity,
        bg_hue=bg_hue,
        wall_hue=wall_hue,
        contrast=ratio,
    )
