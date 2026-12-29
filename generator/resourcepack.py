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
                    "description": "Wanderers' Library — Animated Orange Way Portal & Fullscreen Distortion Overlay (MC 1.20.1)",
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
