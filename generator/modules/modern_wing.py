"""The Modern Wing (纯白翼区 / 现代馆 — MC 1.20.1):
1 Pure-White Grand Hall (35x39x35) + 5 Modernist Medium Hubs (21x27x21) +
Crossroads Island Stacks Core + Panoramic White Glass Arms +
Surreal Material-Bleed Transition Arms + Panoramic Caps.

Architectural identity:
- High-purity all-white surrealist modernist national library with Xu Bing
  *Book from the Ground* (地书) liminal-space signage.
- Primary palette: white_concrete, smooth_quartz, quartz_bricks, quartz_pillar,
  smooth_quartz_stairs/slab, snow_block, white_carpet, white_stained_glass/pane,
  sea_lantern, end_rod, pearlescent_froglight and minimal black graphic accents.
- Cool-white linear lighting only; ZERO warm lanterns/torches/candles/dark oak
  inside the Modern Wing. Normal-library warm lanterns + deepslate appear ONLY
  on the outer Normal half (z < mid) of the transition arms.
"""

from __future__ import annotations

import random

from ..resourcepack import DISHU_GLYPHS
from ..structure import StructureBuilder, make_banner_nbt, make_dishu_sign_nbt, make_painting_slot_marker_nbt
from .arch_caps import (
    POOL_GALLERY_CONN,
    POOL_GROUND_CONN,
    SOCKET_GALLERY_MEDIUM,
    SOCKET_GROUND_LARGE,
    carve_gallery_arch_slice,
    carve_ground_arch_slice,
    place_bookshelf_block,
)
from .medium_hubs import HCX, HCZ, HSX as HUB_SIZE, HSY as HUB_H

GSX, GSY, GSZ = 35, 39, 35
GCX, GCZ = 17, 17

_OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}


def _chiseled_props(facing: str) -> dict[str, str]:
    """Full 1.20.1 chiseled_bookshelf blockstate with a light sprinkled book mix."""
    d: dict[str, str] = {"facing": facing}
    for i in range(6):
        d[f"slot_{i}_occupied"] = "true" if i in (0, 3) else "false"
    return d


def _chiseled_books_props(facing: str, rng: random.Random) -> dict[str, str]:
    """1.20.1 chiseled_bookshelf blockstate with 3..5 occupied slots (no Items NBT for gaze-fill)."""
    chosen = set(rng.sample(range(6), rng.randint(3, 5)))
    d: dict[str, str] = {"facing": facing}
    for i in range(6):
        d[f"slot_{i}_occupied"] = "true" if i in chosen else "false"
    return d


def _place_dishu_wall_sign(
    sb: StructureBuilder,
    x: int,
    y: int,
    z: int,
    facing: str,
    glyph_names: list[str],
) -> None:
    sb.set_block(
        x,
        y,
        z,
        "minecraft:birch_wall_sign",
        {"facing": facing, "waterlogged": "false"},
        nbt=make_dishu_sign_nbt([DISHU_GLYPHS[g] for g in glyph_names]),
    )


def _place_dishu_hanging_sign(
    sb: StructureBuilder,
    x: int,
    y: int,
    z: int,
    glyph_names: list[str],
    rotation: int = 0,
) -> None:
    sb.set_block(
        x,
        y,
        z,
        "minecraft:birch_hanging_sign",
        {"attached": "false", "rotation": str(rotation % 16), "waterlogged": "false"},
        nbt=make_dishu_sign_nbt([DISHU_GLYPHS[g] for g in glyph_names], hanging=True),
    )


def _place_modern_banner(
    sb: StructureBuilder,
    x: int,
    y: int,
    z: int,
    facing: str,
    patterns: list[tuple[int, str]],
) -> None:
    sb.set_block(
        x,
        y,
        z,
        "minecraft:white_wall_banner",
        {"facing": facing},
        nbt=make_banner_nbt(patterns),
    )


def _place_floor_plate(sb: StructureBuilder, x: int, y: int, z: int, kind: str) -> None:
    if kind in ("minecraft:heavy_weighted_pressure_plate", "minecraft:light_weighted_pressure_plate"):
        sb.set_block(x, y, z, kind, {"power": "0"})
    else:
        sb.set_block(x, y, z, kind, {"powered": "false"})


def _place_floor_button(sb: StructureBuilder, x: int, y: int, z: int, facing: str = "north") -> None:
    sb.set_block(
        x,
        y,
        z,
        "minecraft:polished_blackstone_button",
        {"face": "floor", "facing": facing, "powered": "false"},
    )


# =============================================================================
# 1. PANORAMIC WHITE GLASS CORRIDOR SLICES
# =============================================================================

def _carve_modern_ground_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    *,
    carpet: str | None = "minecraft:white_carpet",
) -> None:
    """Draw one 9x11 cross-section slice of a Modern Panoramic Ground Corridor."""
    for dx in range(-4, 5):
        sb.set_block(cx + dx, y0, z, "minecraft:white_concrete")
        if dx in (-4, 4):
            floor_blk = "minecraft:white_concrete"
        elif dx == 0 and z % 4 == 0:
            floor_blk = "minecraft:quartz_bricks"
        elif abs(dx) == 3 and z % 3 == 0:
            floor_blk = "minecraft:snow_block"
        else:
            floor_blk = "minecraft:smooth_quartz"
        sb.set_block(cx + dx, y0 + 1, z, floor_blk)

    for y in range(y0 + 2, y0 + 9):
        for dx in range(-3, 4):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    if carpet:
        for dx in (-1, 0, 1):
            sb.set_block(cx + dx, y0 + 2, z, carpet)

    # Floor-to-ceiling white glass curtain walls with quartz_pillar mullions every 4 blocks
    for y in range(y0 + 2, y0 + 9):
        for dx in (-4, 4):
            if z % 4 == 0:
                sb.set_block(cx + dx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                sb.set_block(cx + dx, y, z, "minecraft:white_stained_glass")

    # Solid white ceiling + recessed cool-white linear lighting
    for dx in range(-4, 5):
        if dx in (-4, 4):
            sb.set_block(cx + dx, y0 + 9, z, "minecraft:white_concrete")
        elif dx == 0:
            sb.set_block(cx + dx, y0 + 9, z, "minecraft:sea_lantern")
        else:
            sb.set_block(cx + dx, y0 + 9, z, "minecraft:smooth_quartz")

        if dx in (-4, 4):
            sb.set_block(cx + dx, y0 + 10, z, "minecraft:white_concrete")
        else:
            sb.set_block(
                cx + dx,
                y0 + 10,
                z,
                "minecraft:smooth_quartz_slab",
                {"type": "bottom", "waterlogged": "false"},
            )

def _carve_modern_gallery_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    *,
    carpet: str | None = "minecraft:white_carpet",
) -> None:
    """Draw one 7x11 cross-section slice of a Modern Panoramic Upper Gallery Corridor."""
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0, z, "minecraft:white_concrete")
        if dx in (-3, 3):
            floor_blk = "minecraft:white_concrete"
        elif dx == 0 and z % 4 == 0:
            floor_blk = "minecraft:quartz_bricks"
        else:
            floor_blk = "minecraft:smooth_quartz"
        sb.set_block(cx + dx, y0 + 1, z, floor_blk)

    for y in range(y0 + 2, y0 + 8):
        for dx in range(-2, 3):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    if carpet:
        sb.set_block(cx, y0 + 2, z, carpet)

    for y in range(y0 + 2, y0 + 8):
        for dx in (-3, 3):
            if z % 4 == 0:
                sb.set_block(cx + dx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                sb.set_block(cx + dx, y, z, "minecraft:white_stained_glass")

    for dx in range(-3, 4):
        if dx == 0:
            sb.set_block(cx, y0 + 8, z, "minecraft:sea_lantern")
        elif dx in (-3, 3):
            sb.set_block(cx + dx, y0 + 8, z, "minecraft:white_concrete")
        else:
            sb.set_block(cx + dx, y0 + 8, z, "minecraft:smooth_quartz")

        if dx in (-3, 3):
            sb.set_block(cx + dx, y0 + 9, z, "minecraft:white_concrete")
        else:
            sb.set_block(cx + dx, y0 + 9, z, "minecraft:smooth_quartz")

        if dx in (-3, 3):
            sb.set_block(cx + dx, y0 + 10, z, "minecraft:white_concrete")
        else:
            sb.set_block(
                cx + dx,
                y0 + 10,
                z,
                "minecraft:smooth_quartz_slab",
                {"type": "bottom", "waterlogged": "false"},
            )


# =============================================================================
# 2. GRAND HALL — 纯白柱阵大阅览厅 (35x39x35, 8 SOCKETS)
# =============================================================================

def build_modern_grand_hall() -> StructureBuilder:
    sb = StructureBuilder(GSX, GSY, GSZ, name="hall/modern_grand_hall")

    # Foundation (y=0), floor (y=1), full interior air y=2..27
    for x in range(GSX):
        for z in range(GSZ):
            sb.set_block(x, 0, z, "minecraft:white_concrete")
            if x in (0, GSX - 1) or z in (0, GSZ - 1):
                fl = "minecraft:white_concrete"
            elif x % 4 == 0 or z % 4 == 0:
                fl = "minecraft:quartz_bricks"
            elif x % 8 == 2 and z % 8 == 2:
                fl = "minecraft:snow_block"
            else:
                fl = "minecraft:smooth_quartz"
            sb.set_block(x, 1, z, fl)
            for y in range(2, 28):
                sb.set_block(x, y, z, "minecraft:air")

    # Cardinal white carpet axial runners on Floor 1
    for i in range(1, GSZ - 1):
        for dx in (-1, 0, 1):
            sb.set_block(GCX + dx, 2, i, "minecraft:white_carpet")
    for i in range(1, GSX - 1):
        for dz in (-1, 0, 1):
            sb.set_block(i, 2, GCZ + dz, "minecraft:white_carpet")

    # Soaring white glass curtain outer facades (y=2..27) with quartz_pillar mullions
    for y in range(2, 28):
        for x in range(GSX):
            for z in range(GSZ):
                if not (x in (0, GSX - 1) or z in (0, GSZ - 1)):
                    continue
                if x in (0, GSX - 1) and z in (0, GSZ - 1):
                    sb.set_block(x, y, z, "minecraft:white_concrete")
                else:
                    along = x if z in (0, GSZ - 1) else z
                    if along % 4 == 0 or along in (0, GSX - 1):
                        sb.set_block(x, y, z, "minecraft:quartz_pillar", {"axis": "y"})
                    else:
                        sb.set_block(x, y, z, "minecraft:white_stained_glass")

    # Upper Gallery Mezzanine (y=11..12), outer 4-block ring x<=4 or x>=30 or z<=4 or z>=30
    for x in range(1, GSX - 1):
        for z in range(1, GSZ - 1):
            if x <= 4 or x >= GSX - 5 or z <= 4 or z >= GSZ - 5:
                sb.set_block(x, 11, z, "minecraft:white_concrete")
                sb.set_block(x, 12, z, "minecraft:smooth_quartz")

    # Frameless glass inner railings along mezzanine inner edge, with cardinal lane gaps
    for x in range(5, GSX - 5):
        for z in (4, GSZ - 5):
            if 15 <= x <= 19:
                continue
            sb.set_block(x, 13, z, "minecraft:white_stained_glass_pane")
    for z in range(5, GSZ - 5):
        for x in (4, GSX - 5):
            if 15 <= z <= 19:
                continue
            sb.set_block(x, 13, z, "minecraft:white_stained_glass_pane")

    # Doorway collars (2-deep ground + 2-deep gallery slices) pasted at all 8 sockets
    g_sl = StructureBuilder(9, 11, 2, name="_tmp_mgh_g")
    u_sl = StructureBuilder(7, 11, 2, name="_tmp_mgh_u")
    for zz in (0, 1):
        _carve_modern_ground_slice(g_sl, 4, 0, zz, carpet="minecraft:white_carpet")
        _carve_modern_gallery_slice(u_sl, 3, 0, zz, carpet="minecraft:white_carpet")
    sb.paste_from(g_sl, GCX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, GCX - 4, 0, GSZ - 2, rot_cw=2)
    sb.paste_from(g_sl, GSX - 2, 0, GCZ - 4, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, GCZ - 4, rot_cw=3)
    sb.paste_from(u_sl, GCX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_sl, GCX - 3, 11, GSZ - 2, rot_cw=2)
    sb.paste_from(u_sl, GSX - 2, 11, GCZ - 3, rot_cw=1)
    sb.paste_from(u_sl, 0, 11, GCZ - 3, rot_cw=3)

    # 12 towering symmetric pure-white square columns (avoiding cardinal lanes!)
    pillar_coords = [
        (px, pz)
        for px in (7, 13, 21, 27)
        for pz in (7, 13, 21, 27)
        if not (px in (13, 21) and pz in (13, 21))
    ]
    for px, pz in pillar_coords:
        for y in range(2, 28):
            sb.set_block(px, y, pz, "minecraft:quartz_pillar", {"axis": "y"})

    # Central pure-white catalog / service island (GCX-3..GCX+3, GCZ-3..GCZ+3)
    # White concrete sign piers
    for px in (14, 20):
        for y in (2, 3):
            sb.set_block(px, y, 15, "minecraft:white_concrete")

    # Wrap-around rectangular counter with cardinal walk gaps and chiseled bookshelves
    for x in range(14, 21):
        for z in range(14, 21):
            if not (x in (14, 20) or z in (14, 20)):
                continue
            if z in (14, 20) and 16 <= x <= 18:
                continue
            if x in (14, 20) and 16 <= z <= 18:
                continue
            if (x, z) in ((14, 15), (20, 15)):
                continue
            corner = x in (14, 20) and z in (14, 20)
            if x == 14:
                inward = "east"
            elif x == 20:
                inward = "west"
            elif z == 14:
                inward = "south"
            else:
                inward = "north"
            if corner or (x + z) % 2 != 0:
                sb.set_block(x, 2, z, "minecraft:smooth_quartz")
            else:
                face = inward if (x + z) % 4 == 0 else _OPP[inward]
                sb.set_block(x, 2, z, "minecraft:chiseled_bookshelf", _chiseled_props(face))

    # Two plain lecterns (no custom NBT — runtime SCP-CN books populate them)
    sb.set_block(15, 2, 19, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})
    sb.set_block(19, 2, 19, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})

    # Minimalist Dishu signs on solid white_concrete piers
    _place_dishu_wall_sign(sb, 15, 3, 15, "east", ["INFO"])
    _place_dishu_wall_sign(sb, 19, 3, 15, "west", ["GRID"])

    # Overhead white light-frame + suspended geometric banners + hanging signs
    for x in range(14, 21):
        for z in range(14, 21):
            if x in (14, 20) or z in (14, 20):
                sb.set_block(x, 18, z, "minecraft:white_concrete")
    for px, pz in ((14, 14), (20, 14), (14, 20), (20, 20)):
        for y in range(19, 28):
            sb.set_block(px, y, pz, "minecraft:white_concrete")
    _place_dishu_hanging_sign(sb, 16, 17, 14, ["INFO"], rotation=0)
    _place_dishu_hanging_sign(sb, 18, 17, 14, ["GRID"], rotation=0)
    _place_modern_banner(sb, 15, 18, 17, "east", [(15, "bs"), (0, "cs")])
    _place_modern_banner(sb, 19, 18, 17, "west", [(15, "ts"), (7, "ls")])
    _place_modern_banner(sb, 17, 18, 15, "south", [(15, "ms"), (0, "cr")])
    _place_modern_banner(sb, 17, 18, 19, "north", [(7, "sc"), (15, "mc")])

    # Disciplined rows of long pure-white minimalist reading tables in the 4 quadrants
    table_specs = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            table_specs.append((GCX + sx * 13, GCZ + sz * 13))
            table_specs.append((GCX + sx * 8, GCZ + sz * 8))

    for tx, tz in table_specs:
        for ix in range(-2, 3):
            px = tx + ix
            if ix in (-2, 2):
                sb.set_block(px, 2, tz, "minecraft:smooth_quartz")
            else:
                sb.set_block(
                    px,
                    2,
                    tz,
                    "minecraft:smooth_quartz_slab",
                    {"type": "top", "waterlogged": "false"},
                )
        # end_rod desk lamp on full solid table end block
        sb.set_block(tx - 2, 3, tz, "minecraft:end_rod", {"facing": "up"})
        # heavy weighted pressure plate desk pad on top-half slab
        _place_floor_plate(sb, tx + 1, 3, tz, "minecraft:heavy_weighted_pressure_plate")
        # minimalist stair chairs flanking the table
        for cxx in (tx - 1, tx + 1):
            sb.set_block(
                cxx,
                2,
                tz - 1,
                "minecraft:smooth_quartz_stairs",
                {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"},
            )
            sb.set_block(
                cxx,
                2,
                tz + 1,
                "minecraft:smooth_quartz_stairs",
                {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"},
            )

    # Corner white ladders linking Floor 1 <-> Upper Gallery Mezzanine
    for px, pz in ((2, 2), (32, 2), (2, 32), (32, 32)):
        for y in range(1, 13):
            sb.set_block(px, y, pz, "minecraft:white_concrete")
        if px < GCX:
            lx, facing = px + 1, "east"
        else:
            lx, facing = px - 1, "west"
        for y in range(2, 13):
            sb.set_block(lx, y, pz, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
        sb.set_block(lx, 13, pz, "minecraft:air")
        sb.set_block(px, 13, pz, "minecraft:potted_lily_of_the_valley")

    # 100% sealed coffered pure-white roof (y=28..30) with sea_lantern skylight grid
    for x in range(GSX):
        for z in range(GSZ):
            if x in (0, GSX - 1) or z in (0, GSZ - 1):
                b28 = "minecraft:white_concrete"
            elif x in (2, 8, 14, 20, 26, 32) and z in (2, 8, 14, 20, 26, 32):
                b28 = "minecraft:sea_lantern"
            elif x % 4 == 0 or z % 4 == 0:
                b28 = "minecraft:white_concrete"
            else:
                b28 = "minecraft:smooth_quartz"
            sb.set_block(x, 28, z, b28)
            sb.set_block(x, 29, z, "minecraft:white_concrete")
            sb.set_block(x, 30, z, "minecraft:smooth_quartz")

    # Delicate hanging end_rod light needles from the roof grid
    frame_corners = {(14, 14), (20, 14), (14, 20), (20, 20)}
    for nx in (2, 8, 14, 20, 26, 32):
        for nz in (2, 8, 14, 20, 26, 32):
            if (nx, nz) in frame_corners:
                continue
            sb.set_block(nx, 27, nz, "minecraft:end_rod", {"facing": "down"})

    # 8 Standardized Jigsaw sockets
    for jx, jz, orient in (
        (GCX, 0, "north_up"),
        (GCX, GSZ - 1, "south_up"),
        (GSX - 1, GCZ, "east_up"),
        (0, GCZ, "west_up"),
    ):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(
            jx,
            13,
            jz,
            orient,
            name=SOCKET_GALLERY_MEDIUM,
            target=SOCKET_GALLERY_MEDIUM,
            pool=POOL_GALLERY_CONN,
        )

    sb.auto_connect()
    return sb


# =============================================================================
# 3. MODERN MEDIUM HUBS — SHELL & LADDER HELPERS
# =============================================================================

def _build_modern_hub_shell(sb: StructureBuilder, *, open_void_walls: bool) -> None:
    """Build 21x27x21 Modern Hub shell with 8 standard sockets."""
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            sb.set_block(x, 0, z, "minecraft:white_concrete")
            if x in (0, HUB_SIZE - 1) or z in (0, HUB_SIZE - 1):
                fl = "minecraft:quartz_bricks"
            elif x in (1, HUB_SIZE - 2) or z in (1, HUB_SIZE - 2):
                fl = "minecraft:quartz_bricks"
            elif x % 4 == 0 and z % 4 == 0:
                fl = "minecraft:quartz_bricks"
            else:
                fl = "minecraft:smooth_quartz"
            sb.set_block(x, 1, z, fl)
            for y in range(2, HUB_H - 2):
                sb.set_block(x, y, z, "minecraft:air")

    # Outer walls (y=2..24)
    for y in range(2, HUB_H - 2):
        for i in range(HUB_SIZE):
            for wx, wz in ((i, 0), (i, HUB_SIZE - 1), (0, i), (HUB_SIZE - 1, i)):
                if open_void_walls:
                    if i in (0, 5, 15, 20):
                        if y in (2, 11, 12, 24):
                            sb.set_block(wx, y, wz, "minecraft:white_concrete")
                        else:
                            sb.set_block(wx, y, wz, "minecraft:quartz_pillar", {"axis": "y"})
                    else:
                        sb.set_block(wx, y, wz, "minecraft:white_stained_glass")
                else:
                    if i in (0, 5, 15, 20):
                        if y in (2, 24):
                            sb.set_block(wx, y, wz, "minecraft:smooth_quartz")
                        else:
                            sb.set_block(wx, y, wz, "minecraft:white_concrete")
                    elif y in (2, 23) and i in (7, 8, 12, 13):
                        sb.set_block(wx, y, wz, "minecraft:sea_lantern")
                    elif y in (2, 24, 11, 12):
                        sb.set_block(wx, y, wz, "minecraft:smooth_quartz")
                    else:
                        sb.set_block(wx, y, wz, "minecraft:white_concrete")

    # 100% sealed white roof (y=25..26) with geometric sea_lantern ceiling panel
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            if x in (8, 10, 12) and z in (8, 10, 12):
                b25 = "minecraft:sea_lantern"
            elif 7 <= x <= 13 and 7 <= z <= 13 and (x in (7, 13) or z in (7, 13)):
                b25 = "minecraft:smooth_quartz"
            elif x in (0, HUB_SIZE - 1) or z in (0, HUB_SIZE - 1):
                b25 = "minecraft:white_concrete"
            else:
                b25 = "minecraft:smooth_quartz" if (x + z) % 2 == 0 else "minecraft:white_concrete"
            sb.set_block(x, 25, z, b25)
            sb.set_block(x, 26, z, "minecraft:white_concrete")

    # Upper Gallery perimeter catwalk (y=11..12), outer 4-block ring + glass inner railings
    for x in range(1, HUB_SIZE - 1):
        for z in range(1, HUB_SIZE - 1):
            on_ring = x <= 4 or x >= HUB_SIZE - 5 or z <= 4 or z >= HUB_SIZE - 5
            if not on_ring:
                continue
            sb.set_block(x, 11, z, "minecraft:white_concrete")
            sb.set_block(x, 12, z, "minecraft:smooth_quartz")
            inner_edge = (
                (x in (4, HUB_SIZE - 5) and 5 <= z <= HUB_SIZE - 6)
                or (z in (4, HUB_SIZE - 5) and 5 <= x <= HUB_SIZE - 6)
            )
            if inner_edge:
                if (z in (4, HUB_SIZE - 5) and 8 <= x <= 12) or (x in (4, HUB_SIZE - 5) and 8 <= z <= 12):
                    continue
                sb.set_block(x, 13, z, "minecraft:white_stained_glass_pane")

    # Flush 2-deep ground & gallery doorway collars
    g_sl = StructureBuilder(9, 11, 2, name="_tmp_mh_g")
    u_sl = StructureBuilder(7, 11, 2, name="_tmp_mh_u")
    for zz in (0, 1):
        _carve_modern_ground_slice(g_sl, 4, 0, zz, carpet="minecraft:white_carpet")
        _carve_modern_gallery_slice(u_sl, 3, 0, zz, carpet="minecraft:white_carpet")
    sb.paste_from(g_sl, HCX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, HCX - 4, 0, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(g_sl, HUB_SIZE - 2, 0, HCZ - 4, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, HCZ - 4, rot_cw=3)
    sb.paste_from(u_sl, HCX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_sl, HCX - 3, 11, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(u_sl, HUB_SIZE - 2, 11, HCZ - 3, rot_cw=1)
    sb.paste_from(u_sl, 0, 11, HCZ - 3, rot_cw=3)

    # 8 Standardized Jigsaw sockets
    for jx, jz, orient in (
        (HCX, 0, "north_up"),
        (HCX, HUB_SIZE - 1, "south_up"),
        (HUB_SIZE - 1, HCZ, "east_up"),
        (0, HCZ, "west_up"),
    ):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(
            jx,
            13,
            jz,
            orient,
            name=SOCKET_GALLERY_MEDIUM,
            target=SOCKET_GALLERY_MEDIUM,
            pool=POOL_GALLERY_CONN,
        )


def _add_modern_ladder(sb: StructureBuilder, px: int, pz: int) -> None:
    """Crisp white_concrete column + ladder linking F1 (y=2) to F2 (y=12)."""
    for y in range(1, 13):
        sb.set_block(px, y, pz, "minecraft:white_concrete")
    lx = px + (1 if px < HCX else -1)
    facing = "east" if px < HCX else "west"
    for y in range(2, 13):
        sb.set_block(lx, y, pz, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
    sb.set_block(lx, 13, pz, "minecraft:air")
    sb.set_block(px, 13, pz, "minecraft:potted_lily_of_the_valley")


def _add_ground_white_runners(sb: StructureBuilder) -> None:
    for i in range(1, HUB_SIZE - 1):
        for d in (-1, 0, 1):
            sb.set_block(HCX + d, 2, i, "minecraft:white_carpet")
            sb.set_block(i, 2, HCZ + d, "minecraft:white_carpet")


# =============================================================================
# 4. HUB 1 — SILENT STUDY PODS (玻璃静音自习舱)
# =============================================================================

def _build_study_pod_f1(sb: StructureBuilder, sx: int, sz: int) -> None:
    x_outer = 2 if sx < 0 else 18
    x_inner = 7 if sx < 0 else 13
    dx = 1 if sx < 0 else -1
    z_outer = 2 if sz < 0 else 18
    z_inner = 7 if sz < 0 else 13
    dz = 1 if sz < 0 else -1

    # x partition line at x=x_inner
    for k in range(6):
        z = z_outer + k * dz
        if k in (1, 4, 5):
            for y in (2, 3, 4):
                sb.set_block(x_inner, y, z, "minecraft:white_concrete")
        elif k in (2, 3):
            pass
        else:
            for y in (2, 3):
                sb.set_block(x_inner, y, z, "minecraft:white_stained_glass")
            sb.set_block(x_inner, 4, z, "minecraft:white_stained_glass_pane")

    # z partition line at z=z_inner (skip corner)
    for k in range(5):
        x = x_outer + k * dx
        if k in (1, 4):
            for y in (2, 3, 4):
                sb.set_block(x, y, z_inner, "minecraft:white_concrete")
        elif k in (2, 3):
            pass
        else:
            for y in (2, 3):
                sb.set_block(x, y, z_inner, "minecraft:white_stained_glass")
            sb.set_block(x, 4, z_inner, "minecraft:white_stained_glass_pane")

    # Potted flower on corner pier
    sb.set_block(x_inner, 5, z_inner, "minecraft:potted_white_tulip")

    # Desk, lamp, chair, pressure plate mat & Dishu sign on pier face
    z_pier = z_outer + 1 * dz
    x_sign = x_inner - dx
    sign_facing = "west" if sx < 0 else "east"
    _place_dishu_wall_sign(sb, x_sign, 3, z_pier, sign_facing, ["QUIET", "STUDY_POD"])

    desk_x = x_outer + 1 * dx
    desk_z1 = z_outer + 1 * dz
    desk_z2 = z_outer + 2 * dz
    sb.set_block(desk_x, 2, desk_z1, "minecraft:smooth_quartz")
    sb.set_block(
        desk_x,
        2,
        desk_z2,
        "minecraft:smooth_quartz_slab",
        {"type": "top", "waterlogged": "false"},
    )
    sb.set_block(desk_x, 3, desk_z1, "minecraft:end_rod", {"facing": "up"})

    chair_x = x_outer + 2 * dx
    chair_z = z_outer + 1 * dz
    sb.set_block(
        chair_x,
        2,
        chair_z,
        "minecraft:smooth_quartz_stairs",
        {"facing": "west" if sx < 0 else "east", "half": "bottom", "shape": "straight", "waterlogged": "false"},
    )

    mat_x = x_outer + 2 * dx
    mat_z = z_outer + 3 * dz
    _place_floor_plate(sb, mat_x, 2, mat_z, "minecraft:heavy_weighted_pressure_plate")


def _build_study_pod_f2(sb: StructureBuilder, sx: int, sz: int) -> None:
    x_pod = 3 if sx < 0 else 17
    x_part = 4 if sx < 0 else 16
    z_pier = 3 if sz < 0 else 17
    z_other = 7 if sz < 0 else 13
    z_desk = 5 if sz < 0 else 15
    z_chair = 6 if sz < 0 else 14
    z_mat = 7 if sz < 0 else 13

    z_values = range(3, 8) if sz < 0 else range(13, 18)
    for z in z_values:
        if z in (z_pier, z_other):
            for y in (13, 14):
                sb.set_block(x_part, y, z, "minecraft:white_concrete")
        else:
            sb.set_block(x_part, 13, z, "minecraft:white_stained_glass")
            sb.set_block(x_part, 14, z, "minecraft:white_stained_glass_pane")

    sign_facing = "west" if sx < 0 else "east"
    _place_dishu_wall_sign(sb, x_pod, 14, z_pier, sign_facing, ["QUIET", "STUDY_POD"])

    sb.set_block(x_pod, 13, z_desk, "minecraft:smooth_quartz")
    sb.set_block(x_pod, 14, z_desk, "minecraft:end_rod", {"facing": "up"})
    sb.set_block(
        x_pod,
        13,
        z_chair,
        "minecraft:smooth_quartz_stairs",
        {"facing": "north" if sz < 0 else "south", "half": "bottom", "shape": "straight", "waterlogged": "false"},
    )
    _place_floor_plate(sb, x_pod, 13, z_mat, "minecraft:heavy_weighted_pressure_plate")


def build_silent_study_pods() -> StructureBuilder:
    """Modern Hub 1: 玻璃静音自习舱 — panoramic glass hub with 8 study pods on both floors."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="modern/silent_study_pods")
    _build_modern_hub_shell(sb, open_void_walls=True)
    _add_ground_white_runners(sb)

    for sx in (-1, 1):
        for sz in (-1, 1):
            _build_study_pod_f1(sb, sx, sz)
            _build_study_pod_f2(sb, sx, sz)

    _add_modern_ladder(sb, 1, 1)
    sb.auto_connect()
    return sb


# =============================================================================
# 5. HUB 2 — CATALOG TERMINAL HALL (检索终端与数字档案厅)
# =============================================================================

def build_catalog_terminal_hall() -> StructureBuilder:
    """Modern Hub 2: 检索终端与数字档案厅 — enclosed white hall with archive cabinets & kiosks."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="modern/catalog_terminal_hall")
    _build_modern_hub_shell(sb, open_void_walls=False)
    _add_ground_white_runners(sb)

    def cabinet_run(cells: list[tuple[int, int]], facing: str) -> None:
        for idx, (cx, cz) in enumerate(cells):
            if idx in (0, len(cells) - 1):
                for y in range(2, 6):
                    sb.set_block(cx, y, cz, "minecraft:white_concrete")
            else:
                for y in range(2, 5):
                    sb.set_block(cx, y, cz, "minecraft:chiseled_bookshelf", _chiseled_props(facing))
                sb.set_block(cx, 5, cz, "minecraft:white_concrete")
            sb.set_block(cx, 6, cz, "minecraft:sea_lantern")

    for xs in (range(2, 6), range(15, 19)):
        cabinet_run([(x, 1) for x in xs], "south")
        cabinet_run([(x, 19) for x in xs], "north")
    for zs in (range(2, 6), range(15, 19)):
        cabinet_run([(1, z) for z in zs], "east")
        cabinet_run([(19, z) for z in zs], "west")

    # Disciplined symmetric kiosk rows in all 4 quadrants (all lanes clear!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x_outer = 2 if sx < 0 else 18
            dx = 1 if sx < 0 else -1
            z_outer = 2 if sz < 0 else 18
            dz = 1 if sz < 0 else -1
            for step in (2, 4):
                kz = z_outer + step * dz
                x_screen = x_outer + 1 * dx
                x_kb = x_outer + 2 * dx
                x_mouse = x_outer + 3 * dx
                sb.set_block(x_screen, 2, kz, "minecraft:smooth_quartz")
                sb.set_block(x_screen, 3, kz, "minecraft:black_concrete")
                sb.set_block(x_kb, 2, kz, "minecraft:smooth_quartz")
                _place_floor_plate(sb, x_kb, 3, kz, "minecraft:heavy_weighted_pressure_plate")
                sb.set_block(x_mouse, 2, kz, "minecraft:smooth_quartz")
                _place_floor_button(sb, x_mouse, 3, kz, "north")

    # Dishu wall signs on solid white_concrete cabinet end frames
    _place_dishu_wall_sign(sb, 2, 3, 2, "south", ["TERMINAL"])
    _place_dishu_wall_sign(sb, 5, 3, 2, "south", ["SEARCH"])
    _place_dishu_wall_sign(sb, 15, 3, 2, "south", ["DATA"])

    # Discrete chest tucked near archive cabinets
    sb.set_block(6, 2, 2, "minecraft:chest", {"facing": "south", "type": "single", "waterlogged": "false"})

    # Upper mezzanine perimeter terminal consoles in the 4 ring corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            x_outer = 2 if sx < 0 else 18
            dx = 1 if sx < 0 else -1
            z_outer = 2 if sz < 0 else 18
            dz = 1 if sz < 0 else -1
            px = x_outer + 1 * dx
            pz = z_outer + 1 * dz
            sb.set_block(px, 13, pz, "minecraft:smooth_quartz")
            sb.set_block(px, 14, pz, "minecraft:black_concrete")
            d1x = x_outer + 2 * dx
            d1z = z_outer + 1 * dz
            sb.set_block(d1x, 13, d1z, "minecraft:smooth_quartz")
            _place_floor_plate(sb, d1x, 14, d1z, "minecraft:heavy_weighted_pressure_plate")
            d2x = x_outer + 2 * dx
            d2z = z_outer + 2 * dz
            sb.set_block(d2x, 13, d2z, "minecraft:smooth_quartz")
            _place_floor_button(sb, d2x, 14, d2z, "north")

    _add_modern_ladder(sb, 17, 2)
    sb.auto_connect()
    return sb


# =============================================================================
# 6. HUB 3 — STEPPED LECTURE HALL (纯白阶梯报告与视听厅)
# =============================================================================

def build_stepped_lecture_hall() -> StructureBuilder:
    """Modern Hub 3: 纯白阶梯报告与视听厅 — floating cinema screen, podium, stepped tiers."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="modern/stepped_lecture_hall")
    _build_modern_hub_shell(sb, open_void_walls=False)
    _add_ground_white_runners(sb)

    # Monumental floating black projection screen in upper-north bay z=5, y=5..11
    for x in range(6, 15):
        for y in range(5, 12):
            if x in (6, 14) or y in (5, 11):
                sb.set_block(x, y, 5, "minecraft:white_concrete")
            else:
                sb.set_block(x, y, 5, "minecraft:black_concrete")

    _place_dishu_wall_sign(sb, 6, 8, 6, "south", ["LECTURE"])
    _place_dishu_wall_sign(sb, 14, 8, 6, "south", ["NO_TALK"])

    # Solitary white podium (plain lectern — runtime books populate it)
    sb.set_block(10, 2, 7, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})

    # Symmetric stepped audience seating tiers in the south quadrants (clear of all lanes)
    for sx in (-1, 1):
        xs = range(2, 8) if sx < 0 else range(13, 19)
        for x in xs:
            sb.set_block(
                x,
                2,
                13,
                "minecraft:smooth_quartz_stairs",
                {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"},
            )
        for x in xs:
            sb.set_block(x, 2, 15, "minecraft:smooth_quartz")
            sb.set_block(
                x,
                3,
                15,
                "minecraft:smooth_quartz_stairs",
                {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"},
            )
        for x in xs:
            sb.set_block(x, 2, 17, "minecraft:smooth_quartz")
            sb.set_block(x, 3, 17, "minecraft:smooth_quartz")
            sb.set_block(
                x,
                4,
                17,
                "minecraft:smooth_quartz_stairs",
                {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"},
            )

    # Cool-white end_rod uplights
    for ex, ez in ((5, 2), (15, 2), (5, 18), (15, 18), (7, 4), (13, 4)):
        sb.set_block(ex, 2, ez, "minecraft:end_rod", {"facing": "up"})

    # Acoustic white slatted ceiling under the roof
    for x in range(2, 19):
        for z in range(2, 19):
            if z % 2 == 0:
                sb.set_block(
                    x,
                    24,
                    z,
                    "minecraft:smooth_quartz_slab",
                    {"type": "bottom", "waterlogged": "false"},
                )

    _add_modern_ladder(sb, 2, 2)
    sb.auto_connect()
    return sb


# =============================================================================
# 7. HUB 4 — DISHU ICONOGRAPHY GALLERY (《地书》符号艺术展厅)
# =============================================================================

def build_dishu_iconography_gallery() -> StructureBuilder:
    """Modern Hub 5: 《地书》符号艺术展厅 — white-cube museum with banners, narratives & vitrines."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="modern/dishu_iconography_gallery")
    _build_modern_hub_shell(sb, open_void_walls=False)
    _add_ground_white_runners(sb)

    banner_patterns: list[list[tuple[int, str]]] = [
        [(15, "bs"), (0, "cs")],
        [(15, "ts"), (7, "ls")],
        [(8, "rs"), (15, "cs")],
        [(15, "ms"), (0, "cr")],
        [(7, "sc"), (15, "mc")],
        [(15, "dls"), (8, "drs")],
        [(15, "bo"), (0, "cbo")],
        [(15, "hh"), (8, "hhb")],
        [(7, "vh"), (15, "vhr")],
        [(15, "tt"), (0, "bt")],
    ]
    b_idx = 0

    # Floor 1 monochrome Bauhaus banners on west & east walls (y>=4, y-1 clear)
    for bz in (2, 5, 15, 18):
        _place_modern_banner(sb, 1, 5, bz, "east", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1
        _place_modern_banner(sb, 19, 5, bz, "west", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1

    # Floor 2 monochrome banners on all four perimeter walls (y=15, y-1 & y-2 clear)
    for bz in (3, 5, 15, 17):
        _place_modern_banner(sb, 1, 15, bz, "east", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1
        _place_modern_banner(sb, 19, 15, bz, "west", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1
    for bx in (3, 5, 15, 17):
        _place_modern_banner(sb, bx, 15, 1, "south", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1
        _place_modern_banner(sb, bx, 15, 19, "north", banner_patterns[b_idx % len(banner_patterns)])
        b_idx += 1

    # Multi-sign graphic Book from the Ground narrative sequences on solid walls
    for name, x in (("PERSON", 2), ("WALK", 3), ("BOOK", 4), ("THINK", 5)):
        _place_dishu_wall_sign(sb, x, 3, 1, "south", [name])
    for name, x in (("CLOCK", 15), ("EYE", 16), ("VOID_RING", 17), ("PORTAL", 18)):
        _place_dishu_wall_sign(sb, x, 3, 1, "south", [name])
    for name, x in (("QUIET", 2), ("STUDY_POD", 3), ("LAMP", 4), ("DATA", 5)):
        _place_dishu_wall_sign(sb, x, 3, 19, "north", [name])

    # Central floor glass vitrines over smooth_quartz plinths, lit from above by end_rod spotlights
    vitrines = [
        (6, 6, "minecraft:potted_lily_of_the_valley"),
        (14, 6, "minecraft:sea_lantern"),
        (6, 14, "minecraft:black_concrete"),
        (14, 14, "minecraft:potted_white_tulip"),
    ]
    for cx, cz, display in vitrines:
        sb.set_block(cx, 2, cz, "minecraft:smooth_quartz")
        sb.set_block(cx, 3, cz, display)
        sb.set_block(cx, 7, cz, "minecraft:white_concrete")
        sb.set_block(cx, 6, cz, "minecraft:end_rod", {"facing": "down"})
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dz == 0:
                    continue
                for y in (2, 3, 4, 5):
                    sb.set_block(cx + dx, y, cz + dz, "minecraft:white_stained_glass")

    # Two plain lecterns (no custom NBT)
    sb.set_block(3, 2, 3, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})
    sb.set_block(17, 2, 3, "minecraft:lectern", {"facing": "south", "has_book": "false", "powered": "false"})

    # Discrete chest tucked in a white alcove
    sb.set_block(17, 2, 17, "minecraft:chest", {"facing": "south", "type": "single", "waterlogged": "false"})
    for fx in (16, 18):
        for fy in (2, 3):
            sb.set_block(fx, fy, 17, "minecraft:white_concrete")

    _add_modern_ladder(sb, 2, 2)
    sb.auto_connect()
    return sb


# =============================================================================
# 9. CROSSROADS ISLAND STACKS CORE (9x22x9)
# =============================================================================

def _build_modern_stacks_core() -> StructureBuilder:
    """9x22x9 Pure-White Double-Decker Crossroads Island Stacks Core."""
    sb = StructureBuilder(9, 22, 9, name="rooms/modern_stacks_core")

    # Ground floor base y=0..10
    for x in range(9):
        for z in range(9):
            sb.set_block(x, 0, z, "minecraft:white_concrete")
            if x in (0, 8) or z in (0, 8):
                fl = "minecraft:quartz_bricks"
            elif x % 4 == 0 and z % 4 == 0:
                fl = "minecraft:quartz_bricks"
            else:
                fl = "minecraft:smooth_quartz"
            sb.set_block(x, 1, z, fl)
            for y in range(2, 9):
                sb.set_block(x, y, z, "minecraft:air")
            if x == 4 or z == 4:
                sb.set_block(x, 9, z, "minecraft:sea_lantern")
            elif x in (0, 8) or z in (0, 8):
                sb.set_block(x, 9, z, "minecraft:white_concrete")
            else:
                sb.set_block(x, 9, z, "minecraft:smooth_quartz")
            sb.set_block(x, 10, z, "minecraft:white_concrete")

    # Ground 4-way 1-deep slices
    g_sl = StructureBuilder(9, 11, 1, name="_tmp_mg_core")
    _carve_modern_ground_slice(g_sl, 4, 0, 0, carpet="minecraft:white_carpet")
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, 0, 0, 8, rot_cw=2)
    sb.paste_from(g_sl, 8, 0, 0, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=3)

    # Ground white carpet approach runners around island
    for z in (1, 2, 6, 7):
        sb.set_block(4, 2, z, "minecraft:white_carpet")
    for x in (1, 2, 6, 7):
        sb.set_block(x, 2, 4, "minecraft:white_carpet")

    # Ground central 3x3 bookshelf island cabinet (x=3..5, z=3..5, y=2..4)
    for y in (2, 3, 4):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                x, z = 4 + dx, 4 + dz
                corner = abs(dx) == 1 and abs(dz) == 1
                center = dx == 0 and dz == 0
                if y == 2:
                    sb.set_block(
                        x,
                        y,
                        z,
                        "minecraft:white_concrete" if (corner or center) else "minecraft:smooth_quartz",
                    )
                elif center or corner:
                    sb.set_block(x, y, z, "minecraft:white_concrete")
                else:
                    if dx == -1:
                        facing = "west"
                    elif dx == 1:
                        facing = "east"
                    elif dz == -1:
                        facing = "north"
                    else:
                        facing = "south"
                    sb.set_block(x, y, z, "minecraft:chiseled_bookshelf", _chiseled_props(facing))

    _place_dishu_wall_sign(sb, 2, 4, 3, "west", ["STACKS"])
    _place_dishu_wall_sign(sb, 6, 4, 5, "east", ["BOOK"])

    # Upper floor base y=11..21 (central 7x7 at x=1..7, z=1..7)
    for x in range(1, 8):
        for z in range(1, 8):
            sb.set_block(x, 11, z, "minecraft:white_concrete")
            if x in (1, 7) and z in (1, 7):
                fl = "minecraft:quartz_bricks"
            else:
                fl = "minecraft:smooth_quartz"
            sb.set_block(x, 12, z, fl)
            for y in range(13, 19):
                sb.set_block(x, y, z, "minecraft:air")
            if x == 4:
                sb.set_block(x, 19, z, "minecraft:sea_lantern")
            elif x in (1, 7) or z in (1, 7):
                sb.set_block(x, 19, z, "minecraft:white_concrete")
            else:
                sb.set_block(x, 19, z, "minecraft:smooth_quartz")
            if x in (1, 7) or z in (1, 7):
                sb.set_block(x, 20, z, "minecraft:white_concrete")
                sb.set_block(x, 21, z, "minecraft:white_concrete")
            else:
                sb.set_block(x, 20, z, "minecraft:smooth_quartz")
                sb.set_block(
                    x,
                    21,
                    z,
                    "minecraft:smooth_quartz_slab",
                    {"type": "bottom", "waterlogged": "false"},
                )

    # Upper 4-way 1-deep gallery slices
    u_sl = StructureBuilder(7, 11, 1, name="_tmp_mu_core")
    _carve_modern_gallery_slice(u_sl, 3, 0, 0, carpet="minecraft:white_carpet")
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=0)
    sb.paste_from(u_sl, 1, 11, 7, rot_cw=2)
    sb.paste_from(u_sl, 7, 11, 1, rot_cw=1)
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=3)

    # Upper floor white carpet cross around central pillar
    for z in (2, 3, 5, 6):
        sb.set_block(4, 13, z, "minecraft:white_carpet")
    for x in (2, 3, 5, 6):
        sb.set_block(x, 13, 4, "minecraft:white_carpet")

    # Upper 1x1 white-framed bookshelf pillar topped with sea_lantern + end_rod crown
    sb.set_block(4, 13, 4, "minecraft:smooth_quartz")
    sb.set_block(4, 14, 4, "minecraft:chiseled_bookshelf", _chiseled_props("south"))
    sb.set_block(4, 15, 4, "minecraft:white_concrete")
    sb.set_block(4, 16, 4, "minecraft:sea_lantern")
    sb.set_block(4, 17, 4, "minecraft:end_rod", {"facing": "up"})

    sb.auto_connect()
    return sb


# =============================================================================
# 10. ARMS — PURE PANORAMIC WHITE GLASS & MATERIAL-BLEED TRANSITIONS
# =============================================================================

def _build_modern_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 9x11xlength Modern Ground Panoramic Corridor."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_mgarm_{length}")
    _ = random.Random(seed)
    for z in range(length):
        _carve_modern_ground_slice(sb, 4, 0, z, carpet="minecraft:white_carpet")

    sign_plan = [
        (4, 1, "east", "ARROW_UP"),
        (8, 7, "west", "QUIET"),
        (12, 1, "east", "ARROW_RIGHT"),
    ]
    for z, sx, facing, glyph in sign_plan:
        if 0 < z < length - 1:
            _place_dishu_wall_sign(sb, sx, 3, z, facing, [glyph])
    sb.auto_connect()
    return sb


def _build_modern_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 7x11xlength Modern Upper Gallery Panoramic Corridor."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_muarm_{length}")
    _ = random.Random(seed)
    for z in range(length):
        _carve_modern_gallery_slice(sb, 3, 0, z, carpet="minecraft:white_carpet")

    sign_plan = [
        (4, 1, "east", "ARROW_UP"),
        (8, 5, "west", "QUIET"),
        (12, 1, "east", "ARROW_RIGHT"),
    ]
    for z, sx, facing, glyph in sign_plan:
        if 0 < z < length - 1:
            _place_dishu_wall_sign(sb, sx, 3, z, facing, [glyph])
    sb.auto_connect()
    return sb


def _build_modern_books_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 9x11xlength Non-Floor-to-Ceiling Window + Chiseled Bookshelf Ground Corridor."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_mbgarm_{length}")
    rng = random.Random(seed)
    for z in range(length):
        _carve_modern_ground_slice(sb, 4, 0, z, carpet="minecraft:white_carpet")
        # Re-clear interior air x=1..7, y=2..8, then keep white_carpet strip flush
        for y in range(2, 9):
            for x in range(1, 8):
                sb.set_block(x, y, z, "minecraft:air")
        for dx in (-1, 0, 1):
            sb.set_block(4 + dx, 2, z, "minecraft:white_carpet")

        is_pillar = z == 0 or z == length - 1 or (z % 4 == 0 and 2 <= z <= length - 3)
        for wx in (0, 8):
            if is_pillar:
                for y in range(2, 9):
                    sb.set_block(wx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                for y in range(2, 5):
                    sb.set_block(wx, y, z, "minecraft:white_concrete")
                sb.set_block(wx, 5, z, "minecraft:smooth_quartz")
                sb.set_block(wx, 6, z, "minecraft:white_stained_glass")
                sb.set_block(wx, 7, z, "minecraft:white_stained_glass")
                sb.set_block(wx, 8, z, "minecraft:white_concrete")

        if 1 <= z <= length - 2:
            is_divider = z % 4 == 0 and 2 <= z <= length - 3
            for bx, facing in ((1, "east"), (7, "west")):
                if is_divider:
                    for y in range(2, 5):
                        sb.set_block(bx, y, z, "minecraft:white_concrete")
                else:
                    for y in range(2, 5):
                        sb.set_block(bx, y, z, "minecraft:chiseled_bookshelf", _chiseled_books_props(facing, rng))
                sb.set_block(
                    bx,
                    5,
                    z,
                    "minecraft:smooth_quartz_slab",
                    {"type": "bottom", "waterlogged": "false"},
                )

    if length >= 13:
        _place_dishu_wall_sign(sb, 2, 4, 4, "east", ["STACKS"])
        _place_dishu_wall_sign(sb, 6, 4, 8, "west", ["BOOK"])
    sb.auto_connect()
    return sb


def _build_modern_books_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 7x11xlength Non-Floor-to-Ceiling Window + Chiseled Bookshelf Upper Gallery."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_mbuarm_{length}")
    rng = random.Random(seed)
    for z in range(length):
        _carve_modern_gallery_slice(sb, 3, 0, z, carpet="minecraft:white_carpet")
        for y in range(2, 8):
            for x in range(1, 6):
                sb.set_block(x, y, z, "minecraft:air")
        sb.set_block(3, 2, z, "minecraft:white_carpet")

        is_pillar = z == 0 or z == length - 1 or (z % 4 == 0 and 2 <= z <= length - 3)
        for wx in (0, 6):
            if is_pillar:
                for y in range(2, 8):
                    sb.set_block(wx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                for y in range(2, 5):
                    sb.set_block(wx, y, z, "minecraft:white_concrete")
                sb.set_block(wx, 5, z, "minecraft:white_stained_glass")
                sb.set_block(wx, 6, z, "minecraft:white_stained_glass")
                sb.set_block(wx, 7, z, "minecraft:white_concrete")

        if 1 <= z <= length - 2:
            is_divider = z % 4 == 0 and 2 <= z <= length - 3
            for bx, facing in ((1, "east"), (5, "west")):
                if is_divider:
                    for y in range(2, 5):
                        sb.set_block(bx, y, z, "minecraft:white_concrete")
                else:
                    for y in range(2, 5):
                        sb.set_block(bx, y, z, "minecraft:chiseled_bookshelf", _chiseled_books_props(facing, rng))
    sb.auto_connect()
    return sb


def _build_modern_art_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 9x11xlength Windowless Art Exhibition Ground Corridor."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_magarm_{length}")
    _ = random.Random(seed)
    for z in range(length):
        _carve_modern_ground_slice(sb, 4, 0, z, carpet="minecraft:white_carpet")
        for y in range(2, 9):
            for x in range(1, 8):
                sb.set_block(x, y, z, "minecraft:air")
        for dx in (-1, 0, 1):
            sb.set_block(4 + dx, 2, z, "minecraft:white_carpet")

        is_end = z == 0 or z == length - 1
        for wx in (0, 8):
            if is_end:
                for y in range(2, 9):
                    sb.set_block(wx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                sb.set_block(wx, 2, z, "minecraft:smooth_quartz")
                for y in range(3, 7):
                    sb.set_block(wx, y, z, "minecraft:white_concrete")
                sb.set_block(wx, 7, z, "minecraft:smooth_quartz")
                sb.set_block(wx, 8, z, "minecraft:white_concrete")

    painting_plans: dict[int, list[tuple[int, int, int, int, str]]] = {
        6: [
            (1, 3, 3, 3, "2x2"),
            (7, 3, 2, 1, "2x2"),
        ],
        13: [
            (1, 3, 4, 3, "2x2"),
            (1, 4, 10, 3, "2x1"),
            (7, 4, 3, 1, "2x1"),
            (7, 3, 9, 1, "2x2"),
        ],
        19: [
            (1, 3, 4, 3, "2x2"),
            (1, 4, 10, 3, "2x1"),
            (1, 3, 15, 3, "1x2"),
            (7, 3, 3, 1, "1x2"),
            (7, 3, 9, 1, "2x2"),
            (7, 4, 15, 1, "2x1"),
        ],
    }
    for px, py, pz, facing, size_class in painting_plans.get(length, []):
        sb.add_entity(px + 0.5, py + 0.5, pz + 0.5, (px, py, pz), make_painting_slot_marker_nbt(facing, size_class))
        sb.set_block(px, 8, pz, "minecraft:end_rod", {"facing": "down"})

    sb.auto_connect()
    return sb


def _build_modern_art_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing 7x11xlength Windowless Art Exhibition Upper Gallery Corridor."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_mauarm_{length}")
    _ = random.Random(seed)
    for z in range(length):
        _carve_modern_gallery_slice(sb, 3, 0, z, carpet="minecraft:white_carpet")
        for y in range(2, 8):
            for x in range(1, 6):
                sb.set_block(x, y, z, "minecraft:air")
        sb.set_block(3, 2, z, "minecraft:white_carpet")

        is_end = z == 0 or z == length - 1
        for wx in (0, 6):
            if is_end:
                for y in range(2, 8):
                    sb.set_block(wx, y, z, "minecraft:quartz_pillar", {"axis": "y"})
            else:
                sb.set_block(wx, 2, z, "minecraft:smooth_quartz")
                for y in range(3, 7):
                    sb.set_block(wx, y, z, "minecraft:white_concrete")
                sb.set_block(wx, 7, z, "minecraft:smooth_quartz")

    painting_plans: dict[int, list[tuple[int, int, int, int, str]]] = {
        6: [
            (1, 4, 3, 3, "2x1"),
            (5, 4, 2, 1, "2x1"),
        ],
        13: [
            (1, 4, 4, 3, "2x1"),
            (1, 3, 9, 3, "1x2"),
            (5, 3, 3, 1, "1x2"),
            (5, 4, 9, 1, "2x1"),
        ],
        20: [
            (1, 3, 4, 3, "2x2"),
            (1, 4, 10, 3, "1x1"),
            (1, 4, 16, 3, "2x1"),
            (5, 4, 3, 1, "2x1"),
            (5, 3, 10, 1, "2x2"),
            (5, 4, 16, 1, "1x1"),
        ],
    }
    for px, py, pz, facing, size_class in painting_plans.get(length, []):
        sb.add_entity(px + 0.5, py + 0.5, pz + 0.5, (px, py, pz), make_painting_slot_marker_nbt(facing, size_class))
        sb.set_block(px, 7, pz, "minecraft:end_rod", {"facing": "down"})

    sb.auto_connect()
    return sb


def _apply_modern_bleed_ground(sb: StructureBuilder, mid: int) -> None:
    """Surreal white-material dither bleed into Normal Library ground half (z = mid-d)."""
    floor_pattern = {
        1: (
            (1, "minecraft:smooth_quartz"),
            (2, "minecraft:white_concrete"),
            (6, "minecraft:smooth_quartz"),
            (7, "minecraft:white_concrete"),
        ),
        2: ((2, "minecraft:smooth_quartz"), (6, "minecraft:white_concrete")),
        3: ((3, "minecraft:smooth_quartz"), (5, "minecraft:smooth_quartz")),
        4: ((1, "minecraft:white_concrete"), (7, "minecraft:smooth_quartz")),
        5: ((2, "minecraft:white_concrete"), (6, "minecraft:smooth_quartz")),
    }
    wall_pattern = {
        1: ((3, "minecraft:white_stained_glass"), (4, "minecraft:white_stained_glass"), (6, "minecraft:smooth_quartz")),
        2: ((4, "minecraft:white_concrete"), (5, "minecraft:white_stained_glass"), (7, "minecraft:smooth_quartz")),
        3: ((5, "minecraft:white_concrete"), (3, "minecraft:smooth_quartz")),
        4: ((6, "minecraft:white_stained_glass"),),
        5: ((3, "minecraft:white_concrete"),),
    }
    book_pattern = {
        1: ((1, 4, "minecraft:smooth_quartz"), (7, 3, "minecraft:white_concrete")),
        2: ((1, 5, "minecraft:white_concrete"), (7, 4, "minecraft:smooth_quartz")),
        3: ((1, 3, "minecraft:white_stained_glass"), (7, 2, "minecraft:white_concrete")),
        4: ((7, 5, "minecraft:smooth_quartz"),),
        5: ((1, 2, "minecraft:white_stained_glass"),),
    }
    stair_pattern = {
        1: ((1, 6), (7, 6), (2, 7), (6, 7)),
        2: ((3, 8), (5, 8)),
        3: ((1, 6), (7, 6)),
        4: ((2, 7), (6, 7)),
        5: ((3, 8), (5, 8)),
    }
    brick_pattern = {
        1: (
            (1, 7, "minecraft:smooth_quartz"),
            (7, 7, "minecraft:smooth_quartz"),
            (1, 8, "minecraft:white_concrete"),
            (7, 8, "minecraft:white_concrete"),
        ),
        2: (
            (2, 8, "minecraft:smooth_quartz"),
            (6, 8, "minecraft:smooth_quartz"),
            (1, 8, "minecraft:white_concrete"),
            (7, 8, "minecraft:white_concrete"),
        ),
        3: ((1, 7, "minecraft:white_concrete"), (7, 7, "minecraft:white_concrete")),
        4: ((1, 8, "minecraft:smooth_quartz"), (7, 8, "minecraft:smooth_quartz")),
        5: ((2, 8, "minecraft:white_concrete"), (6, 8, "minecraft:white_concrete")),
    }

    for d in range(1, 6):
        z = mid - d
        if z <= 0:
            continue
        for fx, fblk in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, fblk)
        for wy, wblk in wall_pattern.get(d, ()):
            sb.set_block(0, wy, z, wblk)
            sb.set_block(8, wy, z, wblk)
        for bx, by, bblk in book_pattern.get(d, ()):
            sb.set_block(bx, by, z, bblk)
        for sx, sy in stair_pattern.get(d, ()):
            sb.swap_block_preserving_props(sx, sy, z, "minecraft:smooth_quartz_stairs")
        for bx, by, bblk in brick_pattern.get(d, ()):
            sb.set_block(bx, by, z, bblk)

    for d in (1, 2, 3):
        z = mid - d
        if z > 0:
            sb.set_block(4, 8, z, "minecraft:end_rod", {"facing": "down"})

    # Slight subtle Normal bleed back at z=mid on the Modern side
    if 0 < mid:
        sb.set_block(2, 1, mid, "minecraft:polished_deepslate")
        sb.set_block(0, 3, mid, "minecraft:deepslate_bricks")
        sb.set_block(8, 3, mid, "minecraft:deepslate_bricks")
        sb.set_block(1, 2, mid, "minecraft:bookshelf")

    # Normal Library warm lantern ONLY on the Normal half (z=2 < mid)
    if mid > 2:
        sb.set_block(4, 8, 2, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        sb.set_block(4, 7, 2, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})


def _apply_modern_bleed_gallery(sb: StructureBuilder, mid: int) -> None:
    """Surreal white-material dither bleed into Normal Library gallery half (z = mid-d)."""
    floor_pattern = {
        1: (
            (1, "minecraft:smooth_quartz"),
            (2, "minecraft:white_concrete"),
            (4, "minecraft:white_concrete"),
            (5, "minecraft:smooth_quartz"),
        ),
        2: ((1, "minecraft:white_concrete"), (5, "minecraft:smooth_quartz")),
        3: ((2, "minecraft:smooth_quartz"), (4, "minecraft:white_concrete")),
        4: ((1, "minecraft:smooth_quartz"), (5, "minecraft:white_concrete")),
        5: ((2, "minecraft:white_concrete"), (4, "minecraft:smooth_quartz")),
    }
    wall_pattern = {
        1: ((3, "minecraft:white_stained_glass"), (4, "minecraft:white_stained_glass"), (6, "minecraft:smooth_quartz")),
        2: ((4, "minecraft:white_concrete"), (5, "minecraft:white_stained_glass"), (7, "minecraft:smooth_quartz")),
        3: ((5, "minecraft:white_concrete"), (3, "minecraft:smooth_quartz")),
        4: ((6, "minecraft:white_stained_glass"),),
        5: ((3, "minecraft:white_concrete"),),
    }
    book_pattern = {
        1: ((1, 4, "minecraft:smooth_quartz"), (5, 3, "minecraft:white_concrete")),
        2: ((1, 5, "minecraft:white_concrete"), (5, 4, "minecraft:smooth_quartz")),
        3: ((1, 3, "minecraft:white_stained_glass"), (5, 2, "minecraft:white_concrete")),
        4: ((5, 5, "minecraft:smooth_quartz"),),
        5: ((1, 2, "minecraft:white_stained_glass"),),
    }
    stair_pattern = {
        1: ((1, 6), (5, 6), (2, 7), (4, 7)),
        2: ((2, 7), (4, 7)),
        3: ((1, 6), (5, 6)),
        4: ((2, 7), (4, 7)),
        5: ((1, 6), (5, 6)),
    }
    brick_pattern = {
        1: (
            (1, 7, "minecraft:smooth_quartz"),
            (5, 7, "minecraft:smooth_quartz"),
            (1, 8, "minecraft:white_concrete"),
            (5, 8, "minecraft:white_concrete"),
        ),
        2: ((2, 8, "minecraft:smooth_quartz"), (4, 8, "minecraft:smooth_quartz")),
        3: ((1, 7, "minecraft:white_concrete"), (5, 7, "minecraft:white_concrete")),
        4: ((1, 8, "minecraft:smooth_quartz"), (5, 8, "minecraft:smooth_quartz")),
        5: ((2, 8, "minecraft:white_concrete"), (4, 8, "minecraft:white_concrete")),
    }

    for d in range(1, 6):
        z = mid - d
        if z <= 0:
            continue
        for fx, fblk in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, fblk)
        for wy, wblk in wall_pattern.get(d, ()):
            sb.set_block(0, wy, z, wblk)
            sb.set_block(6, wy, z, wblk)
        for bx, by, bblk in book_pattern.get(d, ()):
            sb.set_block(bx, by, z, bblk)
        for sx, sy in stair_pattern.get(d, ()):
            sb.swap_block_preserving_props(sx, sy, z, "minecraft:smooth_quartz_stairs")
        for bx, by, bblk in brick_pattern.get(d, ()):
            sb.set_block(bx, by, z, bblk)

    for d in (1, 2, 3):
        z = mid - d
        if z > 0:
            sb.set_block(3, 7, z, "minecraft:end_rod", {"facing": "down"})

    if 0 < mid:
        sb.set_block(2, 1, mid, "minecraft:polished_deepslate")
        sb.set_block(0, 3, mid, "minecraft:deepslate_bricks")
        sb.set_block(6, 3, mid, "minecraft:deepslate_bricks")
        sb.set_block(1, 2, mid, "minecraft:bookshelf")

    # Normal Library warm lantern ONLY on the Normal half (z=2 < mid)
    if mid > 2:
        sb.set_block(3, 7, 2, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})


def _build_modern_transition_ground_arm(length: int, seed: int) -> StructureBuilder:
    """9x11xlength Surreal Material-Bleed Ground Transition Corridor."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_mtgarm_{length}")
    rng = random.Random(seed)
    mid = length // 2
    for z in range(length):
        if z < mid:
            carve_ground_arch_slice(sb, 4, 0, z, carpet_center=True)
            if z > 0:
                for y in range(2, 6):
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                    place_bookshelf_block(sb, 7, y, z, "west", rng)
        else:
            _carve_modern_ground_slice(sb, 4, 0, z, carpet="minecraft:white_carpet")
    _apply_modern_bleed_ground(sb, mid)
    sb.auto_connect()
    return sb


def _build_modern_transition_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """7x11xlength Surreal Material-Bleed Upper Gallery Transition Corridor."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_mtuarm_{length}")
    rng = random.Random(seed)
    mid = length // 2
    for z in range(length):
        if z < mid:
            carve_gallery_arch_slice(sb, 3, 0, z, carpet_center=True)
            if z > 0:
                for y in range(2, 6):
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                    place_bookshelf_block(sb, 5, y, z, "west", rng)
        else:
            _carve_modern_gallery_slice(sb, 3, 0, z, carpet="minecraft:white_carpet")
    _apply_modern_bleed_gallery(sb, mid)
    sb.auto_connect()
    return sb


# =============================================================================
# 11. PANORAMIC CAPS (9x11x3 / 7x11x3)
# =============================================================================

def _build_modern_ground_cap() -> StructureBuilder:
    """9x11x3 Panoramic White Glass Void-Overlook Ground Cap (open dock at z=2, sealed at z=0)."""
    sb = StructureBuilder(9, 11, 3, name="_tmp_mgcap")
    for z in (1, 2):
        _carve_modern_ground_slice(sb, 4, 0, z, carpet="minecraft:white_carpet")

    for x in range(9):
        sb.set_block(x, 0, 0, "minecraft:white_concrete")
        sb.set_block(
            x,
            1,
            0,
            "minecraft:white_concrete" if x in (0, 4, 8) else "minecraft:smooth_quartz",
        )
    for y in range(2, 9):
        for x in range(9):
            if x == 4:
                blk = "minecraft:white_concrete"
            elif x in (0, 8):
                blk = "minecraft:smooth_quartz"
            elif y in (2, 8):
                blk = "minecraft:smooth_quartz"
            else:
                blk = "minecraft:white_stained_glass"
            sb.set_block(x, y, 0, blk)
    for x in range(9):
        sb.set_block(x, 9, 0, "minecraft:white_concrete" if x in (0, 4, 8) else "minecraft:smooth_quartz")
        if x in (0, 8):
            sb.set_block(x, 10, 0, "minecraft:white_concrete")
        else:
            sb.set_block(
                x,
                10,
                0,
                "minecraft:smooth_quartz_slab",
                {"type": "bottom", "waterlogged": "false"},
            )

    _place_dishu_wall_sign(sb, 4, 4, 1, "south", ["VOID_RING", "EXIT"])
    sb.auto_connect()
    return sb


def _build_modern_gallery_cap() -> StructureBuilder:
    """7x11x3 Panoramic White Glass Void-Overlook Upper Gallery Cap."""
    sb = StructureBuilder(7, 11, 3, name="_tmp_mucap")
    for z in (1, 2):
        _carve_modern_gallery_slice(sb, 3, 0, z, carpet="minecraft:white_carpet")

    for x in range(7):
        sb.set_block(x, 0, 0, "minecraft:white_concrete")
        sb.set_block(
            x,
            1,
            0,
            "minecraft:white_concrete" if x in (0, 3, 6) else "minecraft:smooth_quartz",
        )
    for y in range(2, 8):
        for x in range(7):
            if x == 3:
                blk = "minecraft:white_concrete"
            elif x in (0, 6):
                blk = "minecraft:smooth_quartz"
            elif y in (2, 7):
                blk = "minecraft:smooth_quartz"
            else:
                blk = "minecraft:white_stained_glass"
            sb.set_block(x, y, 0, blk)
    for x in range(7):
        sb.set_block(x, 8, 0, "minecraft:white_concrete" if x in (0, 3, 6) else "minecraft:smooth_quartz")
        sb.set_block(x, 9, 0, "minecraft:white_concrete" if x in (0, 6) else "minecraft:smooth_quartz")
        if x in (0, 6):
            sb.set_block(x, 10, 0, "minecraft:white_concrete")
        else:
            sb.set_block(
                x,
                10,
                0,
                "minecraft:smooth_quartz_slab",
                {"type": "bottom", "waterlogged": "false"},
            )

    _place_dishu_wall_sign(sb, 3, 4, 1, "south", ["VOID_RING", "EXIT"])
    sb.auto_connect()
    return sb


# =============================================================================
# 11b. MODERN FLOATING SCENIC COURTYARDS (10x18x10, ZERO BRIDGES, ZERO INTRUSION)
# =============================================================================

def _build_mod_courtyard_base(sb: StructureBuilder, *, core_block: str = "minecraft:white_concrete") -> None:
    """Shared sculpted floating plinth for 10x18x10 Modern scenic islands."""
    for x in range(2, 8):
        for z in range(2, 8):
            sb.set_block(x, 0, z, core_block)
    for x, z in ((1, 1), (8, 1), (1, 8), (8, 8)):
        sb.set_block(x, 0, z, "minecraft:end_rod", {"facing": "down"})
    for x in range(1, 9):
        for z in range(1, 9):
            sb.set_block(x, 1, z, "minecraft:white_concrete")
    for i in range(2, 8):
        for ox, oz in ((0, i), (9, i), (i, 0), (i, 9)):
            sb.set_block(
                ox,
                1,
                oz,
                "minecraft:smooth_quartz_slab",
                {"type": "top", "waterlogged": "false"},
            )


def _build_mod_zen_birch() -> StructureBuilder:
    """10x18x10 Pure-White Zen Gravel & Minimalist Birch Floating Island."""
    sb = StructureBuilder(10, 18, 10, name="courtyards/mod_zen_birch")
    _build_mod_courtyard_base(sb)
    for x, z in ((4, 4), (5, 4), (4, 5), (5, 5)):
        sb.set_block(x, 0, z, "minecraft:sea_lantern")

    for x in range(1, 9):
        for z in range(1, 9):
            if x in (1, 8) or z in (1, 8):
                blk = "minecraft:smooth_quartz"
            elif z % 2 == 0:
                blk = "minecraft:snow_block"
            else:
                blk = "minecraft:smooth_quartz"
            sb.set_block(x, 2, z, blk)

    # Planter soils under birch trunk & large ferns
    for px, pz in ((4, 4), (6, 6), (3, 6)):
        sb.set_block(px, 2, pz, "minecraft:mycelium")

    # Minimalist white birch tree (strictly inside x=2..7, z=2..7)
    for y in range(3, 10):
        sb.set_block(4, y, 4, "minecraft:birch_log", {"axis": "y"})
    sb.set_block(5, 7, 4, "minecraft:birch_log", {"axis": "x"})
    leaf_props = {"persistent": "true", "distance": "1", "waterlogged": "false"}
    for y, r in ((8, 2), (9, 2), (10, 2), (11, 1), (12, 1)):
        for x in range(max(2, 4 - r), min(8, 4 + r + 1)):
            for z in range(max(2, 4 - r), min(8, 4 + r + 1)):
                if abs(x - 4) == r and abs(z - 4) == r and y >= 10:
                    continue
                if (x, z) == (4, 4) and y <= 9:
                    continue
                sb.set_block(x, y, z, "minecraft:birch_leaves", leaf_props)
    sb.set_block(4, 13, 4, "minecraft:birch_leaves", leaf_props)

    # Twin minimalist large ferns
    for fx, fz in ((6, 6), (3, 6)):
        sb.set_block(fx, 3, fz, "minecraft:large_fern", {"half": "lower"})
        sb.set_block(fx, 4, fz, "minecraft:large_fern", {"half": "upper"})

    # Corner potted white flowers & slender end_rod garden lamps
    sb.set_block(1, 3, 1, "minecraft:potted_lily_of_the_valley")
    sb.set_block(8, 3, 1, "minecraft:potted_white_tulip")
    sb.set_block(1, 3, 8, "minecraft:potted_white_tulip")
    sb.set_block(8, 3, 8, "minecraft:potted_lily_of_the_valley")
    sb.set_block(2, 3, 7, "minecraft:end_rod", {"facing": "up"})
    sb.set_block(7, 3, 2, "minecraft:end_rod", {"facing": "up"})

    sb.auto_connect()
    return sb


def _build_mod_mirror_pool() -> StructureBuilder:
    """10x18x10 Pure-White Floating Reflecting Pool & Twin Quartz Obelisks."""
    sb = StructureBuilder(10, 18, 10, name="courtyards/mod_mirror_pool")
    _build_mod_courtyard_base(sb)

    # Solid basin floor with underwater sea_lantern lights
    for x in range(1, 9):
        for z in range(1, 9):
            sb.set_block(x, 1, z, "minecraft:smooth_quartz")
    for lx, lz in ((3, 3), (6, 3), (3, 6), (6, 6)):
        sb.set_block(lx, 1, lz, "minecraft:sea_lantern")

    # 100% enclosed basin rim at y=2 + calm level-0 water
    for x in range(1, 9):
        for z in range(1, 9):
            if x in (1, 8) or z in (1, 8):
                sb.set_block(x, 2, z, "minecraft:white_concrete")
            else:
                sb.set_block(x, 2, z, "minecraft:water", {"level": "0"})

    # Center island plinth + staggered twin minimalist obelisks
    for x in (4, 5):
        for z in (4, 5):
            sb.set_block(x, 2, z, "minecraft:white_concrete")
    for y in range(3, 12):
        sb.set_block(4, y, 4, "minecraft:quartz_pillar", {"axis": "y"})
    sb.set_block(4, 12, 4, "minecraft:pearlescent_froglight", {"axis": "y"})
    sb.set_block(4, 13, 4, "minecraft:end_rod", {"facing": "up"})
    for y in range(3, 9):
        sb.set_block(5, y, 5, "minecraft:quartz_pillar", {"axis": "y"})
    sb.set_block(5, 9, 5, "minecraft:pearlescent_froglight", {"axis": "y"})
    sb.set_block(5, 10, 5, "minecraft:end_rod", {"facing": "up"})

    # Minimalist white glass baffle fins + corner uplights
    for y in range(3, 6):
        for z in (4, 5):
            sb.set_block(1, y, z, "minecraft:white_stained_glass")
            sb.set_block(8, y, z, "minecraft:white_stained_glass")
    for cx, cz in ((1, 1), (8, 1), (1, 8), (8, 8)):
        sb.set_block(cx, 3, cz, "minecraft:end_rod", {"facing": "up"})

    sb.auto_connect()
    return sb


def _build_mod_dishu_monolith() -> StructureBuilder:
    """10x18x10 Pure-White Floating Plaza with Suspended Dishu Monolith Sculpture."""
    sb = StructureBuilder(10, 18, 10, name="courtyards/mod_dishu_monolith")
    _build_mod_courtyard_base(sb)

    for x in range(1, 9):
        for z in range(1, 9):
            fl = "minecraft:quartz_bricks" if (x % 3 == 0 or z % 3 == 0) else "minecraft:smooth_quartz"
            sb.set_block(x, 2, z, fl)

    # Diagonal pure-white piers & cantilevered horizontal frames (y=9, y=15)
    for y in range(3, 16):
        sb.set_block(3, y, 3, "minecraft:white_concrete")
        sb.set_block(6, y, 6, "minecraft:white_concrete")
    for fy in (9, 15):
        for x in range(3, 7):
            for z in range(3, 7):
                if x in (3, 6) or z in (3, 6):
                    sb.set_block(x, fy, z, "minecraft:white_concrete")
    sb.set_block(4, 15, 4, "minecraft:sea_lantern")
    sb.set_block(5, 15, 5, "minecraft:sea_lantern")

    # Suspended monochrome black_concrete sculpture core
    for x in (4, 5):
        for z in (4, 5):
            for y in range(6, 13):
                sb.set_block(x, y, z, "minecraft:black_concrete")

    # Vertical white stained glass fins
    for y in range(4, 9):
        sb.set_block(3, y, 6, "minecraft:white_stained_glass")
    for y in range(10, 15):
        sb.set_block(6, y, 3, "minecraft:white_stained_glass")

    # Dishu wall signs backed by solid white_concrete piers
    _place_dishu_wall_sign(sb, 2, 5, 3, "west", ["VOID_RING"])
    _place_dishu_wall_sign(sb, 7, 5, 6, "east", ["BOOK"])
    _place_dishu_wall_sign(sb, 3, 11, 2, "north", ["EYE"])
    _place_dishu_wall_sign(sb, 6, 11, 7, "south", ["THINK"])

    # Bauhaus monochrome banners hung on the black_concrete core (y=12, clear air below!)
    _place_modern_banner(sb, 4, 12, 3, "north", [(15, "bs"), (0, "cs")])
    _place_modern_banner(sb, 5, 12, 6, "south", [(15, "ts"), (7, "ls")])
    _place_modern_banner(sb, 3, 12, 5, "west", [(15, "ms"), (0, "cr")])
    _place_modern_banner(sb, 6, 12, 4, "east", [(7, "sc"), (15, "mc")])

    sb.set_block(1, 3, 1, "minecraft:potted_white_tulip")
    sb.set_block(8, 3, 8, "minecraft:potted_white_tulip")
    sb.set_block(8, 3, 1, "minecraft:end_rod", {"facing": "up"})
    sb.set_block(1, 3, 8, "minecraft:end_rod", {"facing": "up"})

    sb.auto_connect()
    return sb


def _build_mod_glass_conservatory() -> StructureBuilder:
    """10x18x10 Minimalist White Glass Botanical Cube Floating Courtyard."""
    sb = StructureBuilder(10, 18, 10, name="courtyards/mod_glass_conservatory")
    _build_mod_courtyard_base(sb)

    # Planter floor (moss_block inside, smooth_quartz rim & pot plinths)
    for x in range(1, 9):
        for z in range(1, 9):
            if x in (1, 8) or z in (1, 8):
                sb.set_block(x, 2, z, "minecraft:smooth_quartz")
            elif (x, z) in ((2, 2), (7, 7), (5, 2), (2, 5), (5, 5)):
                sb.set_block(x, 2, z, "minecraft:smooth_quartz")
            else:
                sb.set_block(x, 2, z, "minecraft:moss_block")

    # Crisp glass cube shell (y=3..11) with quartz_pillar corner mullions
    for y in range(3, 12):
        for x in range(1, 9):
            for z in range(1, 9):
                if not (x in (1, 8) or z in (1, 8)):
                    continue
                if x in (1, 8) and z in (1, 8):
                    sb.set_block(x, y, z, "minecraft:quartz_pillar", {"axis": "y"})
                else:
                    sb.set_block(x, y, z, "minecraft:white_stained_glass")

    # Sealed pure-white skylight roof (y=12)
    for x in range(1, 9):
        for z in range(1, 9):
            if x in (1, 8) or z in (1, 8):
                blk = "minecraft:white_concrete"
            elif x in (4, 5) and z in (4, 5):
                blk = "minecraft:sea_lantern"
            else:
                blk = "minecraft:white_stained_glass"
            sb.set_block(x, 12, z, blk)

    # Specimen birch tree inside the glass cube
    for y in range(3, 9):
        sb.set_block(4, y, 4, "minecraft:birch_log", {"axis": "y"})
    leaf_props = {"persistent": "true", "distance": "1", "waterlogged": "false"}
    for y, r in ((7, 2), (8, 2), (9, 1), (10, 1)):
        for x in range(max(2, 4 - r), min(8, 4 + r + 1)):
            for z in range(max(2, 4 - r), min(8, 4 + r + 1)):
                if abs(x - 4) == r and abs(z - 4) == r and y >= 9:
                    continue
                if (x, z) == (4, 4) and y <= 8:
                    continue
                sb.set_block(x, y, z, "minecraft:birch_leaves", leaf_props)

    # Interior ferns, potted lilies & suspended light needles
    for fx, fz in ((6, 3), (3, 6)):
        sb.set_block(fx, 3, fz, "minecraft:large_fern", {"half": "lower"})
        sb.set_block(fx, 4, fz, "minecraft:large_fern", {"half": "upper"})
    sb.set_block(2, 3, 2, "minecraft:potted_lily_of_the_valley")
    sb.set_block(7, 3, 7, "minecraft:potted_lily_of_the_valley")
    sb.set_block(4, 11, 5, "minecraft:end_rod", {"facing": "down"})
    sb.set_block(5, 11, 4, "minecraft:end_rod", {"facing": "down"})

    sb.auto_connect()
    return sb


# =============================================================================
# 12. EXPORTER — 111 TEMPLATES
# =============================================================================

def build_all_modern_wing() -> dict[str, StructureBuilder]:
    """Export Modern Wing standalone halls/hubs, macro cores, pre-baked arms (panoramic, books, art), transitions, caps & floating scenic courtyards (111 templates)."""
    out: dict[str, StructureBuilder] = {}

    grand = build_modern_grand_hall()
    h_pods = build_silent_study_pods()
    h_terminal = build_catalog_terminal_hall()
    h_lecture = build_stepped_lecture_hall()
    h_gallery = build_dishu_iconography_gallery()

    # Standalone (5)
    out["hall/modern_grand_hall"] = grand
    out["modern/silent_study_pods"] = h_pods
    out["modern/catalog_terminal_hall"] = h_terminal
    out["modern/stepped_lecture_hall"] = h_lecture
    out["modern/dishu_iconography_gallery"] = h_gallery

    # Macro Cores (6)
    out["rooms/mod_grand_hall_core"] = grand.rotated_copy(
        0, "rooms/mod_grand_hall_core", replace_jigsaw_with="minecraft:white_carpet"
    )
    out["rooms/mod_pods_core"] = h_pods.rotated_copy(
        0, "rooms/mod_pods_core", replace_jigsaw_with="minecraft:white_carpet"
    )
    out["rooms/mod_terminal_core"] = h_terminal.rotated_copy(
        0, "rooms/mod_terminal_core", replace_jigsaw_with="minecraft:white_carpet"
    )
    out["rooms/mod_lecture_core"] = h_lecture.rotated_copy(
        0, "rooms/mod_lecture_core", replace_jigsaw_with="minecraft:white_carpet"
    )
    out["rooms/mod_gallery_core"] = h_gallery.rotated_copy(
        0, "rooms/mod_gallery_core", replace_jigsaw_with="minecraft:white_carpet"
    )
    out["rooms/modern_stacks_core"] = _build_modern_stacks_core()

    # Pure panoramic arms
    mg6 = _build_modern_ground_arm(6, seed=6201)
    mu6 = _build_modern_gallery_arm(6, seed=6202)
    mg13 = _build_modern_ground_arm(13, seed=6203)
    mu13 = _build_modern_gallery_arm(13, seed=6204)
    mg19 = _build_modern_ground_arm(19, seed=6205)
    mu20 = _build_modern_gallery_arm(20, seed=6206)

    # Non-floor-to-ceiling window + chiseled bookshelf arms
    mbg6 = _build_modern_books_ground_arm(6, seed=6401)
    mbu6 = _build_modern_books_gallery_arm(6, seed=6402)
    mbg13 = _build_modern_books_ground_arm(13, seed=6403)
    mbu13 = _build_modern_books_gallery_arm(13, seed=6404)
    mbg19 = _build_modern_books_ground_arm(19, seed=6405)
    mbu20 = _build_modern_books_gallery_arm(20, seed=6406)

    # Windowless art exhibition arms
    mag6 = _build_modern_art_ground_arm(6, seed=6501)
    mau6 = _build_modern_art_gallery_arm(6, seed=6502)
    mag13 = _build_modern_art_ground_arm(13, seed=6503)
    mau13 = _build_modern_art_gallery_arm(13, seed=6504)
    mag19 = _build_modern_art_ground_arm(19, seed=6505)
    mau20 = _build_modern_art_gallery_arm(20, seed=6506)

    # Surreal material-bleed transition arms
    mtg13 = _build_modern_transition_ground_arm(13, seed=6301)
    mtu13 = _build_modern_transition_gallery_arm(13, seed=6302)
    mtg19 = _build_modern_transition_ground_arm(19, seed=6303)
    mtu20 = _build_modern_transition_gallery_arm(20, seed=6304)

    # Panoramic caps
    mg_cap = _build_modern_ground_cap()
    mu_cap = _build_modern_gallery_cap()

    for d_name, rot in (("n", 0), ("e", 1), ("s", 2), ("w", 3)):
        out[f"arms/mod_g6_{d_name}"] = mg6.rotated_copy(
            rot, f"arms/mod_g6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_u6_{d_name}"] = mu6.rotated_copy(
            rot, f"arms/mod_u6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_g13_{d_name}"] = mg13.rotated_copy(
            rot, f"arms/mod_g13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_u13_{d_name}"] = mu13.rotated_copy(
            rot, f"arms/mod_u13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_g19_{d_name}"] = mg19.rotated_copy(
            rot, f"arms/mod_g19_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_u20_{d_name}"] = mu20.rotated_copy(
            rot, f"arms/mod_u20_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )

        out[f"arms/mod_books_g6_{d_name}"] = mbg6.rotated_copy(
            rot, f"arms/mod_books_g6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_books_u6_{d_name}"] = mbu6.rotated_copy(
            rot, f"arms/mod_books_u6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_books_g13_{d_name}"] = mbg13.rotated_copy(
            rot, f"arms/mod_books_g13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_books_u13_{d_name}"] = mbu13.rotated_copy(
            rot, f"arms/mod_books_u13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_books_g19_{d_name}"] = mbg19.rotated_copy(
            rot, f"arms/mod_books_g19_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_books_u20_{d_name}"] = mbu20.rotated_copy(
            rot, f"arms/mod_books_u20_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )

        out[f"arms/mod_art_g6_{d_name}"] = mag6.rotated_copy(
            rot, f"arms/mod_art_g6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_art_u6_{d_name}"] = mau6.rotated_copy(
            rot, f"arms/mod_art_u6_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_art_g13_{d_name}"] = mag13.rotated_copy(
            rot, f"arms/mod_art_g13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_art_u13_{d_name}"] = mau13.rotated_copy(
            rot, f"arms/mod_art_u13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_art_g19_{d_name}"] = mag19.rotated_copy(
            rot, f"arms/mod_art_g19_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_art_u20_{d_name}"] = mau20.rotated_copy(
            rot, f"arms/mod_art_u20_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )

        out[f"arms/mod_trans_g13_{d_name}"] = mtg13.rotated_copy(
            rot, f"arms/mod_trans_g13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_trans_u13_{d_name}"] = mtu13.rotated_copy(
            rot, f"arms/mod_trans_u13_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_trans_g19_{d_name}"] = mtg19.rotated_copy(
            rot, f"arms/mod_trans_g19_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"arms/mod_trans_u20_{d_name}"] = mtu20.rotated_copy(
            rot, f"arms/mod_trans_u20_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )

        out[f"caps_baked/mod_g_cap_{d_name}"] = mg_cap.rotated_copy(
            rot, f"caps_baked/mod_g_cap_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )
        out[f"caps_baked/mod_u_cap_{d_name}"] = mu_cap.rotated_copy(
            rot, f"caps_baked/mod_u_cap_{d_name}", replace_jigsaw_with="minecraft:white_carpet"
        )

    # Compact 10x18x10 pure-white floating scenic courtyards (inner Modern Wing vertices, ZERO intrusion)
    out["courtyards/mod_zen_birch"] = _build_mod_zen_birch()
    out["courtyards/mod_mirror_pool"] = _build_mod_mirror_pool()
    out["courtyards/mod_dishu_monolith"] = _build_mod_dishu_monolith()
    out["courtyards/mod_glass_conservatory"] = _build_mod_glass_conservatory()

    return out
