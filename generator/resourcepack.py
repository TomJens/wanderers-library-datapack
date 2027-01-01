"""Pure-Python Minecraft 1.20.1 Companion Resource Pack Generator (pack_format 15).

Procedurally renders:
1. A genuine 16x256 (16 frames of 16x16) swirling animated ORANGE Nether-Portal style PNG
   texture (`orange_portal.png` + `.mcmeta`), bound to `orange_stained_glass_pane` CMD 7701.
2. A 1024x320 (8 animated frames x 5 progressive opacity stages) fullscreen swirling ORANGE
   portal HUD overlay sprite sheet + custom bitmap font (`wanderers_library:portal_overlay`)
   reproducing vanilla Nether Portal screen overlay in incandescent amber-orange!
"""

from __future__ import annotations

import json
import math
import shutil
import struct
import zipfile
import zlib
from pathlib import Path

from .dimension_pack import NAMESPACE, ORANGE_PORTAL_CMD

PACK_FORMAT_RP_1_20_1 = 15

# Xu Bing *Book from the Ground* (地书) symbolic icon font glyph map.
# 8 columns x 4 rows of Private Use Area codepoints U+E800..U+E81F
# (zero overlap with portal_overlay's U+E700..U+E727).
DISHU_GLYPHS: dict[str, str] = {
    # Row 0
    "QUIET": "\uE800",
    "BOOK": "\uE801",
    "STACKS": "\uE802",
    "TERMINAL": "\uE803",
    "STUDY_POD": "\uE804",
    "LECTURE": "\uE805",
    "GALLERY": "\uE806",
    "STAIRS": "\uE807",
    # Row 1
    "ARROW_UP": "\uE808",
    "ARROW_DOWN": "\uE809",
    "ARROW_LEFT": "\uE80A",
    "ARROW_RIGHT": "\uE80B",
    "FLOOR_1": "\uE80C",
    "FLOOR_2": "\uE80D",
    "INFO": "\uE80E",
    "EXIT": "\uE80F",
    # Row 2
    "PERSON": "\uE810",
    "WALK": "\uE811",
    "THINK": "\uE812",
    "CLOCK": "\uE813",
    "EYE": "\uE814",
    "LAMP": "\uE815",
    "DATA": "\uE816",
    "SEARCH": "\uE817",
    # Row 3
    "PORTAL": "\uE818",
    "VOID_RING": "\uE819",
    "NO_TALK": "\uE81A",
    "NO_DRINK": "\uE81B",
    "DOT": "\uE81C",
    "RING": "\uE81D",
    "SQUARE": "\uE81E",
    "GRID": "\uE81F",
}

DISHU_ICON_COLOR = (22, 22, 24, 255)


def _write_png_rgba(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    """Zero-dependency pure-Python RGBA PNG encoder."""
    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0 (None)
        row_start = y * width
        for x in range(width):
            r, g, b, a = pixels[row_start + x]
            raw.extend((r, g, b, a))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), level=9))
        + chunk(b"IEND", b"")
    )


def _generate_orange_portal_strip(frames: int = 16, size: int = 16) -> bytes:
    """Render a 100% seamlessly tileable (toroidal) 16x(16*frames) swirling ORANGE Nether Portal strip.

    Uses periodic 3x3 wrap-around Gaussian-weighted twin vortices + periodic diagonal waves
    (matching vanilla `nether_portal.png`'s seamless tiling) so adjacent blocks show ZERO seams.
    """
    tau = 2.0 * math.pi
    vortices = (
        (0.25, 0.25, 1.0),
        (0.75, 0.75, -1.0),
    )
    pixels: list[tuple[int, int, int, int]] = []
    for f in range(frames):
        phase = (f / frames) * tau
        for y in range(size):
            v = y / size
            for x in range(size):
                u = x / size
                # Toroidal periodic twin vortices (C-infinity smooth across all 4 tile edges!)
                swirl_acc = 0.0
                for cx, cy, spin in vortices:
                    for oy in (-1, 0, 1):
                        dy = v - cy - oy
                        for ox in (-1, 0, 1):
                            dx = u - cx - ox
                            r2 = dx * dx + dy * dy
                            if r2 < 0.75:
                                r = math.sqrt(r2)
                                ang = math.atan2(dy, dx)
                                w = math.exp(-r2 * 7.5)
                                swirl_acc += w * math.sin(ang * 2.0 * spin + r * 14.0 - phase)

                # Periodic diagonal shimmer waves (strictly periodic modulo 1.0 in u & v)
                w1 = math.sin(tau * (u + v) - phase)
                w2 = math.cos(tau * (u - v) + phase)
                w3 = math.sin(tau * (2.0 * u - v) + phase) * 0.5
                val = 0.50 + 0.30 * swirl_acc + 0.12 * w1 + 0.10 * w2 + 0.06 * w3
                val = max(0.0, min(1.0, val))

                # Vibrant luminous tangerine-orange -> molten amber -> bright golden-white core
                r = int(232 + 23 * val)
                g = int(72 + 150 * (val ** 1.25))
                b = int(8 + 84 * (val ** 2.6))
                a = int(172 + 58 * val)
                pixels.append((min(255, r), min(255, g), min(255, b), min(255, a)))
    return _write_png_rgba(size, size * frames, pixels)


def _generate_orange_overlay_sheet(
    frames: int = 8,
    stages: int = 5,
    low_w: int = 32,
    low_h: int = 16,
    scale: int = 4,
) -> bytes:
    """Render an 8-frame x 5-opacity-stage blocky swirling ORANGE portal HUD overlay sprite sheet.

    Each cell is (low_w * scale) x (low_h * scale) = 128 x 64 px (2:1 aspect ratio),
    making total sprite sheet 1024 x 320 px. Matches Minecraft's authentic pixelated
    Nether Portal fullscreen overlay aesthetic, recolored in molten orange & amber!
    """
    cell_w = low_w * scale
    cell_h = low_h * scale
    sheet_w = cell_w * frames
    sheet_h = cell_h * stages
    pixels: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (sheet_w * sheet_h)

    # Progressive alpha envelopes (center_alpha, edge_alpha) across the 5 charge stages
    stage_alphas = [
        (0.14, 0.34),
        (0.30, 0.52),
        (0.48, 0.70),
        (0.66, 0.85),
        (0.84, 0.96),
    ]

    for st in range(stages):
        a_center, a_edge = stage_alphas[st]
        for f in range(frames):
            phase = (f / frames) * 2.0 * math.pi
            cell_x0 = f * cell_w
            cell_y0 = st * cell_h
            for ly in range(low_h):
                ny = (ly + 0.5) / low_h - 0.5  # -0.5 .. +0.5
                for lx in range(low_w):
                    nx = (lx + 0.5) / low_w - 0.5  # -0.5 .. +0.5
                    # Aspect-corrected polar coordinates + tiled portal ripples
                    rad = math.hypot(nx * 1.65, ny * 1.95)
                    angle = math.atan2(ny, nx * 1.4)
                    vortex1 = math.sin(angle * 2.0 + rad * 10.5 - phase)
                    vortex2 = math.cos(angle * 3.0 - rad * 7.5 + phase)
                    wave = math.sin((nx * 4.0 + ny * 2.0) * math.pi + phase) * math.cos((ny * 4.0 - nx * 2.0) * math.pi - phase)
                    val = max(0.0, min(1.0, 0.5 + 0.27 * vortex1 + 0.14 * vortex2 + 0.13 * wave))

                    # Molten orange -> amber -> golden-white streaks
                    r = min(255, int(218 + 37 * val))
                    g = min(255, int(72 + 148 * (val ** 1.12)))
                    b = min(255, int(8 + 82 * (val ** 2.3)))

                    # Radial vignette boost so portal glow creeps from edges inward
                    edge_t = max(0.0, min(1.0, rad * 1.05))
                    alpha_f = (a_center + (a_edge - a_center) * edge_t) * (0.82 + 0.18 * val)
                    a = max(18, min(250, int(alpha_f * 255)))
                    rgba = (r, g, b, a)

                    # Upscale crisp 4x4 Minecraft pixel block into the 128x64 cell
                    base_y = cell_y0 + ly * scale
                    base_x = cell_x0 + lx * scale
                    for dy in range(scale):
                        row_off = (base_y + dy) * sheet_w + base_x
                        for dx in range(scale):
                            pixels[row_off + dx] = rgba

    return _write_png_rgba(sheet_w, sheet_h, pixels)


class _DishuCell:
    """32x32 pixel cell with simple 2D drawing primitives for flat pictograms."""

    SIZE = 32

    def __init__(self) -> None:
        self.bits: list[list[bool]] = [[False] * self.SIZE for _ in range(self.SIZE)]

    def set_px(self, x: float, y: float, on: bool = True) -> None:
        xi = int(round(x))
        yi = int(round(y))
        if 0 <= xi < self.SIZE and 0 <= yi < self.SIZE:
            self.bits[yi][xi] = on

    def fill_rect(self, x0: float, y0: float, x1: float, y1: float, on: bool = True) -> None:
        xa, xb = sorted((int(round(x0)), int(round(x1))))
        ya, yb = sorted((int(round(y0)), int(round(y1))))
        for yy in range(max(0, ya), min(self.SIZE - 1, yb) + 1):
            row = self.bits[yy]
            for xx in range(max(0, xa), min(self.SIZE - 1, xb) + 1):
                row[xx] = on

    def stroke_rect(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        thickness: int = 1,
        on: bool = True,
    ) -> None:
        xa, xb = sorted((int(round(x0)), int(round(x1))))
        ya, yb = sorted((int(round(y0)), int(round(y1))))
        t = max(1, int(round(thickness)))
        for yy in range(max(0, ya), min(self.SIZE - 1, yb) + 1):
            row = self.bits[yy]
            for xx in range(max(0, xa), min(self.SIZE - 1, xb) + 1):
                if xx < xa + t or xx > xb - t or yy < ya + t or yy > yb - t:
                    row[xx] = on

    def fill_circle(self, cx: float, cy: float, r: float, on: bool = True) -> None:
        r2 = r * r + 1e-9
        for yy in range(max(0, int(math.floor(cy - r)) - 1), min(self.SIZE - 1, int(math.ceil(cy + r)) + 1) + 1):
            for xx in range(max(0, int(math.floor(cx - r)) - 1), min(self.SIZE - 1, int(math.ceil(cx + r)) + 1) + 1):
                dx = xx - cx
                dy = yy - cy
                if dx * dx + dy * dy <= r2:
                    self.bits[yy][xx] = on

    def stroke_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        thickness: float = 2.0,
        on: bool = True,
    ) -> None:
        inner = max(0.0, r - thickness)
        outer2 = r * r + 1e-9
        inner2 = inner * inner
        for yy in range(max(0, int(math.floor(cy - r)) - 1), min(self.SIZE - 1, int(math.ceil(cy + r)) + 1) + 1):
            for xx in range(max(0, int(math.floor(cx - r)) - 1), min(self.SIZE - 1, int(math.ceil(cx + r)) + 1) + 1):
                dx = xx - cx
                dy = yy - cy
                d2 = dx * dx + dy * dy
                if inner2 < d2 <= outer2:
                    self.bits[yy][xx] = on

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, on: bool = True) -> None:
        for yy in range(max(0, int(math.floor(cy - ry)) - 1), min(self.SIZE - 1, int(math.ceil(cy + ry)) + 1) + 1):
            for xx in range(max(0, int(math.floor(cx - rx)) - 1), min(self.SIZE - 1, int(math.ceil(cx + rx)) + 1) + 1):
                nx = (xx - cx) / rx
                ny = (yy - cy) / ry
                if nx * nx + ny * ny <= 1.0 + 1e-9:
                    self.bits[yy][xx] = on

    def draw_line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        thickness: float = 1.0,
        on: bool = True,
    ) -> None:
        r = thickness / 2.0
        r2 = r * r + 1e-9
        min_x = int(math.floor(min(x0, x1) - r)) - 1
        max_x = int(math.ceil(max(x0, x1) + r)) + 1
        min_y = int(math.floor(min(y0, y1) - r)) - 1
        max_y = int(math.ceil(max(y0, y1) + r)) + 1
        dx = x1 - x0
        dy = y1 - y0
        den = dx * dx + dy * dy
        for yy in range(max(0, min_y), min(self.SIZE - 1, max_y) + 1):
            for xx in range(max(0, min_x), min(self.SIZE - 1, max_x) + 1):
                if den <= 1e-12:
                    d2 = (xx - x0) ** 2 + (yy - y0) ** 2
                else:
                    t = ((xx - x0) * dx + (yy - y0) * dy) / den
                    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
                    px = x0 + t * dx
                    py = y0 + t * dy
                    d2 = (xx - px) ** 2 + (yy - py) ** 2
                if d2 <= r2:
                    self.bits[yy][xx] = on

    def fill_poly(self, points: list[tuple[float, float]], on: bool = True) -> None:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        min_x = max(0, int(math.floor(min(xs))) - 1)
        max_x = min(self.SIZE - 1, int(math.ceil(max(xs))) + 1)
        min_y = max(0, int(math.floor(min(ys))) - 1)
        max_y = min(self.SIZE - 1, int(math.ceil(max(ys))) + 1)
        n = len(points)
        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = points[i]
                    xj, yj = points[j]
                    if (yi > yy) != (yj > yy):
                        cross_x = (xj - xi) * (yy - yi) / (yj - yi) + xi
                        if xx < cross_x:
                            inside = not inside
                    j = i
                if inside:
                    self.bits[yy][xx] = on


def _paint_dishu_icon(name: str, c: _DishuCell) -> None:
    """Paint one 32x32 flat black pictogram on a transparent cell."""
    if name == "QUIET":
        c.fill_circle(15.5, 14.0, 9.5)
        c.fill_circle(11.5, 11.5, 1.8, False)
        c.fill_circle(19.5, 11.5, 1.8, False)
        c.draw_line(15.5, 14.0, 15.5, 25.5, 6.0, False)
        c.draw_line(15.5, 14.0, 15.5, 25.5, 3.0)
        c.fill_circle(15.5, 26.0, 2.8)

    elif name == "BOOK":
        c.fill_poly([(4, 9), (14, 11), (14, 27), (4, 25)])
        c.fill_poly([(27, 9), (17, 11), (17, 27), (27, 25)])
        for line_y in (14.5, 18.5, 22.5):
            c.draw_line(6.0, line_y, 12.0, line_y + 0.8, 1.5, False)
            c.draw_line(19.0, line_y + 0.8, 25.0, line_y, 1.5, False)

    elif name == "STACKS":
        for x0, x1, y0, y1 in ((4, 25, 5, 10), (7, 28, 13, 18), (5, 26, 21, 26)):
            c.fill_rect(x0, y0, x1, y1)
            c.fill_rect(x0 + 4, y0 + 1, x0 + 5, y1 - 1, False)

    elif name == "TERMINAL":
        c.fill_rect(4, 5, 27, 21)
        c.fill_rect(7, 8, 24, 18, False)
        c.draw_line(10, 11, 13, 13, 2.0)
        c.draw_line(13, 13, 10, 15, 2.0)
        c.fill_rect(15, 14, 21, 15)
        c.fill_rect(13, 21, 18, 24)
        c.fill_rect(9, 25, 22, 27)

    elif name == "STUDY_POD":
        c.fill_rect(4, 4, 27, 7)
        c.fill_rect(4, 4, 7, 28)
        c.fill_rect(24, 4, 27, 28)
        c.fill_circle(15.5, 10.5, 3.5)
        c.fill_rect(11, 14, 20, 18)
        c.fill_rect(7, 18, 24, 21)
        c.fill_rect(9, 21, 11, 27)
        c.fill_rect(20, 21, 22, 27)

    elif name == "LECTURE":
        c.stroke_rect(10, 4, 28, 18, 2)
        c.fill_rect(13, 12, 15, 16)
        c.fill_rect(17, 9, 19, 16)
        c.fill_rect(21, 11, 23, 16)
        c.fill_circle(6.5, 15.0, 3.2)
        c.fill_poly([(3, 18), (9, 18), (10, 28), (3, 28)])
        c.draw_line(8, 20, 12, 15, 2.0)

    elif name == "GALLERY":
        c.stroke_rect(4, 5, 27, 26, 3)
        c.fill_circle(20.0, 10.8, 2.2)
        c.fill_poly([(8, 22), (15, 13), (23, 22)])

    elif name == "STAIRS":
        c.fill_poly([
            (4, 28), (4, 22), (10, 22), (10, 16), (16, 16),
            (16, 10), (22, 10), (22, 5), (28, 5), (28, 28),
        ])

    elif name == "ARROW_UP":
        c.fill_poly([(15.5, 4), (27, 15), (4, 15)])
        c.fill_rect(13, 14, 18, 27)

    elif name == "ARROW_DOWN":
        c.fill_poly([(15.5, 27), (27, 16), (4, 16)])
        c.fill_rect(13, 4, 18, 17)

    elif name == "ARROW_LEFT":
        c.fill_poly([(4, 15.5), (15, 4), (15, 27)])
        c.fill_rect(14, 13, 27, 18)

    elif name == "ARROW_RIGHT":
        c.fill_poly([(27, 15.5), (16, 4), (16, 27)])
        c.fill_rect(4, 13, 17, 18)

    elif name == "FLOOR_1":
        c.stroke_rect(4, 4, 27, 27, 2)
        c.fill_rect(14, 8, 17, 21)
        c.draw_line(14, 9, 10, 12, 3.0)
        c.fill_rect(10, 22, 21, 24)

    elif name == "FLOOR_2":
        c.stroke_rect(4, 4, 27, 27, 2)
        c.fill_rect(10, 8, 21, 10)
        c.fill_rect(19, 8, 21, 15)
        c.fill_rect(10, 13, 21, 15)
        c.fill_rect(10, 13, 12, 22)
        c.fill_rect(10, 20, 21, 22)

    elif name == "INFO":
        c.fill_circle(15.5, 15.5, 12.5)
        c.fill_circle(15.5, 9.0, 2.0, False)
        c.fill_rect(14, 13, 17, 22, False)

    elif name == "EXIT":
        c.fill_rect(4, 4, 6, 27)
        c.fill_rect(4, 4, 15, 6)
        c.fill_rect(4, 25, 15, 27)
        c.fill_rect(10, 13, 20, 18)
        c.fill_poly([(20, 9), (28, 15.5), (20, 22)])

    elif name == "PERSON":
        c.fill_circle(15.5, 8.0, 4.4)
        c.fill_rect(9, 13, 22, 22)
        c.fill_rect(5, 14, 7, 24)
        c.fill_rect(24, 14, 26, 24)
        c.fill_rect(10, 22, 14, 28)
        c.fill_rect(17, 22, 21, 28)

    elif name == "WALK":
        c.fill_circle(19.5, 6.5, 4.0)
        c.draw_line(18.0, 10.5, 15.0, 20.0, 5.5)
        c.draw_line(17.5, 13.0, 24.0, 17.5, 3.0)
        c.draw_line(16.5, 13.5, 10.0, 19.0, 3.0)
        c.draw_line(15.0, 19.5, 23.0, 27.0, 4.0)
        c.draw_line(15.0, 19.5, 8.0, 27.0, 4.0)

    elif name == "THINK":
        c.fill_circle(11.5, 19.0, 6.8)
        c.fill_rect(4, 25, 20, 29)
        c.fill_circle(17.0, 14.5, 1.5)
        c.fill_circle(18.5, 12.0, 1.7)
        c.fill_circle(20.0, 8.5, 4.5)
        c.fill_circle(25.0, 11.0, 2.8)

    elif name == "CLOCK":
        c.fill_circle(15.5, 15.5, 12.5)
        c.fill_circle(15.5, 15.5, 9.5, False)
        c.draw_line(15.5, 15.5, 15.5, 8.0, 2.2)
        c.draw_line(15.5, 15.5, 21.5, 15.5, 2.2)
        c.fill_circle(15.5, 15.5, 1.8)

    elif name == "EYE":
        outer = [
            (3, 15.5), (6.5, 10.0), (11, 7.2), (15.5, 6.2), (20, 7.2),
            (24.5, 10.0), (28, 15.5), (24.5, 21.0), (20, 23.8),
            (15.5, 24.8), (11, 23.8), (6.5, 21.0),
        ]
        inner = [
            (6.8, 15.5), (9.2, 12.3), (12.6, 10.4), (15.5, 9.8),
            (18.4, 10.4), (21.8, 12.3), (24.2, 15.5), (21.8, 18.7),
            (18.4, 20.6), (15.5, 21.2), (12.6, 20.6), (9.2, 18.7),
        ]
        c.fill_poly(outer)
        c.fill_poly(inner, False)
        c.fill_circle(15.5, 15.5, 4.0)

    elif name == "LAMP":
        c.fill_poly([(11, 5), (20, 5), (25, 14), (6, 14)])
        c.fill_rect(14, 14, 17, 25)
        c.fill_rect(5, 25, 26, 28)

    elif name == "DATA":
        c.fill_ellipse(15.5, 7.5, 10.5, 3.5)
        c.fill_rect(5, 7, 26, 23)
        c.fill_ellipse(15.5, 23.5, 10.5, 3.5)
        c.fill_rect(5, 12, 26, 13, False)
        c.fill_rect(5, 19, 26, 20, False)

    elif name == "SEARCH":
        c.stroke_circle(13.0, 13.0, 8.5, 3.2)
        c.draw_line(19.0, 19.0, 26.0, 26.0, 4.0)

    elif name == "PORTAL":
        c.stroke_circle(15.5, 15.5, 12.5, 2.8)
        pts: list[tuple[float, float]] = []
        for i in range(41):
            frac = i / 40.0
            t = frac * (2.6 * math.pi)
            r = 1.0 + 6.4 * frac
            pts.append((15.5 + r * math.cos(t), 15.5 + r * math.sin(t)))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.draw_line(x0, y0, x1, y1, 2.2)

    elif name == "VOID_RING":
        c.fill_circle(15.5, 15.5, 12.5)
        c.fill_circle(15.5, 15.5, 8.0, False)
        for k in range(4):
            ang = math.radians(45.0 + 90.0 * k)
            gx = 15.5 + 10.25 * math.cos(ang)
            gy = 15.5 + 10.25 * math.sin(ang)
            c.fill_circle(gx, gy, 2.2, False)

    elif name == "NO_TALK":
        c.stroke_circle(15.5, 15.5, 12.5, 2.5)
        c.fill_rect(10, 10, 21, 19)
        c.fill_poly([(11, 19), (11, 24), (16, 19)])
        c.draw_line(10.0, 21.0, 21.0, 10.0, 4.5, False)
        c.draw_line(6.5, 24.5, 24.5, 6.5, 2.6)

    elif name == "NO_DRINK":
        c.stroke_circle(15.5, 15.5, 12.5, 2.5)
        c.fill_rect(9, 10, 22, 12)
        c.fill_poly([(10.5, 12), (20.5, 12), (19, 24), (12, 24)])
        c.draw_line(10.0, 21.0, 21.0, 10.0, 4.5, False)
        c.draw_line(6.5, 24.5, 24.5, 6.5, 2.6)

    elif name == "DOT":
        c.fill_circle(15.5, 15.5, 6.5)

    elif name == "RING":
        c.stroke_circle(15.5, 15.5, 11.5, 3.0)

    elif name == "SQUARE":
        c.stroke_rect(4, 4, 27, 27, 3)

    elif name == "GRID":
        c.stroke_rect(4, 4, 27, 27, 2)
        c.fill_rect(11, 4, 12, 27)
        c.fill_rect(19, 4, 20, 27)
        c.fill_rect(4, 11, 27, 12)
        c.fill_rect(4, 19, 27, 20)


def _generate_dishu_icon_sheet() -> bytes:
    """Render the 256x128 RGBA Xu Bing *Book from the Ground* (地书) icon font sheet.

    8 columns x 4 rows of 32x32 px cells, flat black pictograms on transparent pixels.
    """
    cols, rows, cell = 8, 4, 32
    sheet_w, sheet_h = cols * cell, rows * cell
    pixels: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (sheet_w * sheet_h)

    names = list(DISHU_GLYPHS.keys())
    assert len(names) == cols * rows
    for idx, name in enumerate(names):
        canvas = _DishuCell()
        _paint_dishu_icon(name, canvas)
        col = idx % cols
        row = idx // cols
        origin_x = col * cell
        origin_y = row * cell
        for ly in range(cell):
            row_bits = canvas.bits[ly]
            base = (origin_y + ly) * sheet_w + origin_x
            for lx in range(cell):
                if row_bits[lx]:
                    pixels[base + lx] = DISHU_ICON_COLOR

    return _write_png_rgba(sheet_w, sheet_h, pixels)


def export_resourcepack(out_dir: Path, zip_path: Path | None = None) -> None:
    """Export the lightweight MC 1.20.1 companion resource pack for animated orange Way portals."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pack.mcmeta").write_text(
        json.dumps(
            {
                "pack": {
                    "pack_format": PACK_FORMAT_RP_1_20_1,
                    "description": "Wanderers' Library — Animated Orange Way Portal, Fullscreen Distortion Overlay & Dishu Icon Font (MC 1.20.1)",
                }
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    tex_dir = out_dir / "assets" / NAMESPACE / "textures" / "block"
    tex_dir.mkdir(parents=True, exist_ok=True)
    (tex_dir / "orange_portal.png").write_bytes(_generate_orange_portal_strip(frames=16, size=16))
    (tex_dir / "orange_portal.png.mcmeta").write_text(
        json.dumps({"animation": {"frametime": 2, "interpolate": True}}, indent=2) + "\n",
        encoding="utf-8",
    )

    # Fullscreen swirling orange portal HUD overlay (8 frames x 5 opacity stages via custom bitmap font)
    font_tex_dir = out_dir / "assets" / NAMESPACE / "textures" / "font"
    font_tex_dir.mkdir(parents=True, exist_ok=True)
    (font_tex_dir / "orange_portal_overlay_sheet.png").write_bytes(_generate_orange_overlay_sheet())

    font_def_dir = out_dir / "assets" / NAMESPACE / "font"
    font_def_dir.mkdir(parents=True, exist_ok=True)
    char_rows = [
        "".join(chr(0xE700 + stage * 8 + f_idx) for f_idx in range(8))
        for stage in range(5)
    ]
    (font_def_dir / "portal_overlay.json").write_text(
        json.dumps(
            {
                "providers": [
                    {
                        "type": "bitmap",
                        "file": f"{NAMESPACE}:font/orange_portal_overlay_sheet.png",
                        "ascent": 177,
                        "height": 360,
                        "chars": char_rows,
                    }
                ]
            },
            indent=2,
            ensure_ascii=True,
        )
        + "\n",
        encoding="utf-8",
    )

    # Xu Bing *Book from the Ground* (地书) symbolic icon font (8x4 grid of 32x32 pictograms)
    (font_tex_dir / "dishu_icons.png").write_bytes(_generate_dishu_icon_sheet())
    dishu_char_rows = [
        "".join(chr(0xE800 + row * 8 + col) for col in range(8))
        for row in range(4)
    ]
    (font_def_dir / "dishu.json").write_text(
        json.dumps(
            {
                "providers": [
                    {"type": "space", "advances": {" ": 4}},
                    {
                        "type": "bitmap",
                        "file": f"{NAMESPACE}:font/dishu_icons.png",
                        "ascent": 8,
                        "height": 10,
                        "chars": dishu_char_rows,
                    },
                ]
            },
            indent=2,
            ensure_ascii=True,
        )
        + "\n",
        encoding="utf-8",
    )

    # Custom thin curtain block-like item model matching vanilla nether_portal geometry:
    # ONLY north & south faces (no internal east/west/up/down seams!) + shade:false for uniform glow!
    model_dir = out_dir / "assets" / NAMESPACE / "models" / "item"
    model_dir.mkdir(parents=True, exist_ok=True)
    (model_dir / "orange_portal_panel.json").write_text(
        json.dumps(
            {
                "textures": {
                    "portal": f"{NAMESPACE}:block/orange_portal",
                    "particle": f"{NAMESPACE}:block/orange_portal",
                },
                "elements": [
                    {
                        "from": [0, 0, 6],
                        "to": [16, 16, 10],
                        "shade": False,
                        "faces": {
                            "north": {"uv": [0, 0, 16, 16], "texture": "#portal"},
                            "south": {"uv": [0, 0, 16, 16], "texture": "#portal"},
                        },
                    }
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Override vanilla orange_stained_glass_pane ONLY when CustomModelData == 7701
    mc_item_dir = out_dir / "assets" / "minecraft" / "models" / "item"
    mc_item_dir.mkdir(parents=True, exist_ok=True)
    (mc_item_dir / "orange_stained_glass_pane.json").write_text(
        json.dumps(
            {
                "parent": "minecraft:item/generated",
                "textures": {
                    "layer0": "minecraft:block/orange_stained_glass",
                },
                "overrides": [
                    {
                        "predicate": {"custom_model_data": ORANGE_PORTAL_CMD},
                        "model": f"{NAMESPACE}:item/orange_portal_panel",
                    }
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if zip_path is not None:
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_path in sorted(out_dir.rglob("*")):
                if file_path.is_file():
                    zf.write(file_path, file_path.relative_to(out_dir).as_posix())
