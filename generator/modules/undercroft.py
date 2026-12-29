"""The Undercroft (深层地窖与被遗忘的旧馆 — MC 1.20.1):
1 Decaying Wooden Grand Reading Room (35x39x35) + 5 Overgrown Ruined Medium Hubs (21x27x21) +
Undercroft Vault Core + Heavy-Ruin Wood Corridors (with 1-2 block jumpable floor gaps) +
Pure Natural Vine/Root-Overgrowth Style-Transition Corridors (no man-made gates!) + Caps.

Architectural identity:
- Pure wood architecture primarily built from Jungle Wood & Mangrove Wood, with sparse damp
  `stone_bricks` / `mossy_stone_bricks` / `cracked_stone_bricks` accents only.
- Heavy aging & botanical overgrowth: `vine`, `mangrove_leaves[persistent=true]`, `mangrove_roots`,
  `muddy_mangrove_roots`, hanging & standing `mangrove_propagule`, `potted_mangrove_propagule`,
  `moss_block`, `moss_carpet`, `glow_lichen`, and dim candles/lanterns.
- EVERY border between an Undercroft 3x3 wing (12.0% area) and the Normal Library connects
  exclusively through a Natural Vine-Overgrowth Style-Transition Corridor (`arms/uc_trans_*`).
"""

from __future__ import annotations

import math
import random

from ..structure import StructureBuilder, make_written_book_nbt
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

M_LEAF = {"persistent": "true", "waterlogged": "false"}
M_ROOT = {"waterlogged": "false"}
M_PROP_HANG = {"age": "4", "hanging": "true", "stage": "0", "waterlogged": "false"}
M_PROP_STAND = {"age": "0", "hanging": "false", "stage": "0", "waterlogged": "false"}


def _vine_props(face: str) -> dict[str, str]:
    d = {"north": "false", "east": "false", "south": "false", "west": "false", "up": "false"}
    d[face] = "true"
    return d


def _lichen_props(face: str) -> dict[str, str]:
    d = {
        "north": "false",
        "east": "false",
        "south": "false",
        "west": "false",
        "up": "false",
        "down": "false",
        "waterlogged": "false",
    }
    d[face] = "true"
    return d


def _wood_wall(rng: random.Random) -> str:
    r = rng.random()
    if r < 0.42:
        return "minecraft:jungle_planks"
    if r < 0.78:
        return "minecraft:mangrove_planks"
    if r < 0.88:
        return "minecraft:mangrove_roots"
    if r < 0.94:
        return "minecraft:mossy_stone_bricks"
    return "minecraft:cracked_stone_bricks"


def _wood_floor(rng: random.Random) -> str:
    r = rng.random()
    if r < 0.46:
        return "minecraft:jungle_planks"
    if r < 0.80:
        return "minecraft:mangrove_planks"
    if r < 0.90:
        return "minecraft:muddy_mangrove_roots"
    return "minecraft:moss_block"


def _carve_undercroft_ground_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    rng: random.Random,
    *,
    carpet: str | None = "minecraft:moss_carpet",
) -> None:
    """Draw one 9x11 cross-section slice of an Undercroft Pure-Wood Ground Corridor."""
    for dx in range(-4, 5):
        # Foundation beam (mostly jungle/mangrove wood + sparse mossy stone)
        sb.set_block(
            cx + dx,
            y0,
            z,
            "minecraft:mossy_stone_bricks" if (dx in (-4, 4) and z % 3 == 0) else "minecraft:mangrove_planks",
        )
        if dx in (-4, 4):
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:mangrove_log" if z % 4 == 0 else "minecraft:jungle_planks")
        elif dx == 0:
            sb.set_block(
                cx + dx,
                y0 + 1,
                z,
                "minecraft:muddy_mangrove_roots" if z % 3 == 0 else "minecraft:mangrove_planks",
            )
        else:
            sb.set_block(cx + dx, y0 + 1, z, _wood_floor(rng))

    for y in range(y0 + 2, y0 + 9):
        for dx in range(-3, 4):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    if carpet:
        for dx in (-1, 0, 1):
            if dx == 0 or rng.random() < 0.55:
                sb.set_block(cx + dx, y0 + 2, z, carpet)

    # Outer timber walls (jungle/mangrove planks + mangrove logs + sparse stone brick accents)
    for y in range(y0 + 2, y0 + 10):
        is_post = (z % 4 == 0)
        for side_dx in (-4, 4):
            if is_post:
                blk = "minecraft:mangrove_log" if y % 2 == 0 else "minecraft:jungle_log"
                sb.set_block(cx + side_dx, y, z, blk, {"axis": "y"})
            else:
                w = _wood_wall(rng)
                sb.set_block(cx + side_dx, y, z, w, M_ROOT if w == "minecraft:mangrove_roots" else None)

    # Pointed wooden Gothic arch spandrels (jungle & mangrove stairs)
    st_blk = "minecraft:mangrove_stairs" if z % 2 == 0 else "minecraft:jungle_stairs"
    sb.set_block(cx - 3, y0 + 6, z, st_blk, {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 3, y0 + 6, z, st_blk, {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx - 3, y0 + 7, z, "minecraft:jungle_planks")
    sb.set_block(cx + 3, y0 + 7, z, "minecraft:jungle_planks")
    sb.set_block(cx - 2, y0 + 7, z, st_blk, {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 7, z, st_blk, {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in (-3, -2, 2, 3):
        sb.set_block(cx + dx, y0 + 8, z, "minecraft:mangrove_planks" if (dx + z) % 2 == 0 else "minecraft:jungle_planks")
    sb.set_block(cx - 1, y0 + 8, z, st_blk, {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 8, z, st_blk, {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in range(-4, 5):
        sb.set_block(cx + dx, y0 + 9, z, "minecraft:mangrove_planks" if dx == 0 else "minecraft:jungle_planks")
        sb.set_block(cx + dx, y0 + 10, z, "minecraft:moss_block" if rng.random() < 0.25 else "minecraft:mangrove_slab", None if rng.random() < 0.25 else {"type": "bottom", "waterlogged": "false"})
        # Clean deterministic y0+10
        if (dx + z) % 4 == 0:
            sb.set_block(cx + dx, y0 + 10, z, "minecraft:moss_block")
        else:
            sb.set_block(cx + dx, y0 + 10, z, "minecraft:mangrove_slab", {"type": "bottom", "waterlogged": "false"})


def _carve_undercroft_gallery_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    rng: random.Random,
    *,
    carpet: str | None = "minecraft:moss_carpet",
) -> None:
    """Draw one 7x11 cross-section slice of an Undercroft Pure-Wood Upper Gallery Corridor."""
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0, z, "minecraft:mangrove_planks")
        if dx in (-3, 3):
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:jungle_log", {"axis": "y"})
        else:
            sb.set_block(cx + dx, y0 + 1, z, _wood_floor(rng))
    for y in range(y0 + 2, y0 + 8):
        for dx in range(-2, 3):
            sb.set_block(cx + dx, y, z, "minecraft:air")
    if carpet:
        sb.set_block(cx, y0 + 2, z, carpet)
    for y in range(y0 + 2, y0 + 10):
        for side_dx in (-3, 3):
            if z % 4 == 0:
                sb.set_block(cx + side_dx, y, z, "minecraft:mangrove_log", {"axis": "y"})
            else:
                w = _wood_wall(rng)
                sb.set_block(cx + side_dx, y, z, w, M_ROOT if w == "minecraft:mangrove_roots" else None)
    st_blk = "minecraft:jungle_stairs" if z % 2 == 0 else "minecraft:mangrove_stairs"
    sb.set_block(cx - 2, y0 + 6, z, st_blk, {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 6, z, st_blk, {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in (-2, 2):
        sb.set_block(cx + dx, y0 + 7, z, "minecraft:jungle_planks")
    sb.set_block(cx - 1, y0 + 7, z, st_blk, {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 7, z, st_blk, {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0 + 8, z, "minecraft:mangrove_planks" if (dx + z) % 2 == 0 else "minecraft:jungle_planks")
        sb.set_block(cx + dx, y0 + 9, z, "minecraft:jungle_planks")
        sb.set_block(cx + dx, y0 + 10, z, "minecraft:jungle_slab", {"type": "bottom", "waterlogged": "false"})


def _place_hanging_leaf_propagule(sb: StructureBuilder, x: int, leaf_y: int, z: int, *, with_propagule: bool = True) -> None:
    """Place a persistent mangrove leaf and optional hanging mangrove propagule safely beneath it."""
    sb.set_block(x, leaf_y, z, "minecraft:mangrove_leaves", M_LEAF)
    if with_propagule and leaf_y >= 3:
        sb.set_block(x, leaf_y - 1, z, "minecraft:mangrove_propagule", M_PROP_HANG)


def _add_undercroft_ladder(sb: StructureBuilder, px: int, pz: int) -> None:
    """Install a mangrove log pillar + wooden ladder linking Floor 1 to Floor 2 catwalk."""
    for y in range(1, 13):
        sb.set_block(px, y, pz, "minecraft:mangrove_log", {"axis": "y"})
    lx = px + (1 if px < HCX else -1)
    facing = "east" if px < HCX else "west"
    for y in range(2, 13):
        sb.set_block(lx, y, pz, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
    sb.set_block(lx, 13, pz, "minecraft:air")
    sb.set_block(px, 13, pz, "minecraft:potted_mangrove_propagule")


def _build_undercroft_hub_shell(sb: StructureBuilder, rng: random.Random) -> None:
    """Build 21x27x21 Pure-Wood (Jungle + Mangrove) Undercroft Hub shell with 8 standard sockets."""
    # Foundation & Floor 1 (Y=0..1)
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            sb.set_block(
                x,
                0,
                z,
                "minecraft:mossy_stone_bricks" if (x in (0, HUB_SIZE - 1) or z in (0, HUB_SIZE - 1)) else "minecraft:mangrove_planks",
            )
            sb.set_block(x, 1, z, _wood_floor(rng))
            for y in range(2, HUB_H - 2):
                sb.set_block(x, y, z, "minecraft:air")

    # Outer timber fortress walls with mangrove log ribs, vine-draped lattice windows & sparse mossy stone
    for y in range(1, HUB_H - 2):
        for i in range(HUB_SIZE):
            for x, z in ((i, 0), (i, HUB_SIZE - 1), (0, i), (HUB_SIZE - 1, i)):
                if y == 1:
                    sb.set_block(x, y, z, "minecraft:mossy_stone_bricks" if i % 3 == 0 else "minecraft:mangrove_planks")
                elif i in (0, 5, 15, HUB_SIZE - 1):
                    sb.set_block(x, y, z, "minecraft:mangrove_log" if y % 3 != 0 else "minecraft:jungle_log", {"axis": "y"})
                elif i in (2, 3, 17, 18) and (3 <= y <= 7 or 14 <= y <= 18):
                    sb.set_block(x, y, z, "minecraft:mangrove_fence" if (i + y) % 2 == 0 else "minecraft:mangrove_roots", None if (i + y) % 2 == 0 else M_ROOT)
                else:
                    w = _wood_wall(rng)
                    sb.set_block(x, y, z, w, M_ROOT if w == "minecraft:mangrove_roots" else None)

    # Weathered timber & moss roof (Y=25..26) with hanging mangrove leaf clusters
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            sb.set_block(x, 25, z, "minecraft:mangrove_planks" if (x + z) % 2 == 0 else "minecraft:jungle_planks")
            is_rim = x in (0, HUB_SIZE - 1) or z in (0, HUB_SIZE - 1)
            sb.set_block(x, 26, z, "minecraft:moss_block" if (is_rim or (x + z) % 5 == 0) else "minecraft:jungle_slab", None if (is_rim or (x + z) % 5 == 0) else {"type": "bottom", "waterlogged": "false"})

    # Upper Gallery perimeter decaying wooden catwalk (Y=11..12, outer 4-block ring)
    for x in range(1, HUB_SIZE - 1):
        for z in range(1, HUB_SIZE - 1):
            on_ring = (x <= 4 or x >= HUB_SIZE - 5 or z <= 4 or z >= HUB_SIZE - 5)
            if on_ring:
                sb.set_block(x, 11, z, "minecraft:mangrove_planks")
                sb.set_block(x, 12, z, _wood_floor(rng))
                is_inner_edge = (
                    (x in (4, HUB_SIZE - 5) and 4 <= z <= HUB_SIZE - 5)
                    or (z in (4, HUB_SIZE - 5) and 4 <= x <= HUB_SIZE - 5)
                )
                if is_inner_edge and (x + z) % 3 != 0:
                    sb.set_block(x, 13, z, "minecraft:jungle_fence" if (x + z) % 2 == 0 else "minecraft:mangrove_fence")

    # Carve all 4 Ground Arches (Y=0..10) & 4 Gallery Arches (Y=11..21) in Undercroft Pure-Wood style
    g_sl = StructureBuilder(9, 11, 2, name="_tmp_ug")
    u_sl = StructureBuilder(7, 11, 2, name="_tmp_uu")
    s_rng = random.Random(51000)
    for zz in (0, 1):
        _carve_undercroft_ground_slice(g_sl, 4, 0, zz, s_rng, carpet="minecraft:moss_carpet")
        _carve_undercroft_gallery_slice(u_sl, 3, 0, zz, s_rng, carpet="minecraft:moss_carpet")

    sb.paste_from(g_sl, HCX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, HCX - 4, 0, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(g_sl, HUB_SIZE - 2, 0, HCZ - 4, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, HCZ - 4, rot_cw=3)

    sb.paste_from(u_sl, HCX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_sl, HCX - 3, 11, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(u_sl, HUB_SIZE - 2, 11, HCZ - 3, rot_cw=1)
    sb.paste_from(u_sl, 0, 11, HCZ - 3, rot_cw=3)

    # Standard 8 Jigsaw sockets (100% compatible with Jigsaw & Macro-Grid!)
    for (jx, jz, orient) in ((HCX, 0, "north_up"), (HCX, HUB_SIZE - 1, "south_up"), (HUB_SIZE - 1, HCZ, "east_up"), (0, HCZ, "west_up")):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(jx, 13, jz, orient, name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN)


# =============================================================================
# 5 UNDERCROFT MEDIUM HUBS (21x27x21, 8 SOCKETS)
# =============================================================================

def build_flooded_stacks() -> StructureBuilder:
    """Undercroft Hub 1: 水淹旧书库 — enclosed flooded floor, broken raised plank catwalks, submerged shelves & root curtains."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="undercroft/flooded_stacks")
    rng = random.Random(50101)
    _build_undercroft_hub_shell(sb, rng)

    # Strictly enclosed 1-block-deep flooded basin (x=3..17, z=3..17, Y=1 water over Y=0 mossy stone/muddy roots)
    for x in range(3, 18):
        for z in range(3, 18):
            sb.set_block(x, 0, z, "minecraft:muddy_mangrove_roots" if (x + z) % 2 == 0 else "minecraft:mossy_stone_bricks")
            sb.set_block(x, 1, z, "minecraft:water")
    # Solid perimeter curb at x in (2, 18) and z in (2, 18) so water NEVER spills into arch openings!
    for i in range(2, 19):
        for bx, bz in ((i, 2), (i, 18), (2, i), (18, i)):
            sb.set_block(bx, 1, bz, "minecraft:mangrove_planks" if i % 2 == 0 else "minecraft:mossy_stone_bricks")

    # Raised weathered plank walkways crossing N-S & E-W at Y=2 with intentional 1-block jump gaps over water!
    for i in range(2, 19):
        if i not in (7, 13):  # Jumpable 1-block ruin gaps!
            sb.set_block(HCX, 1, i, "minecraft:mangrove_log", {"axis": "y"})
            sb.set_block(HCX, 2, i, "minecraft:jungle_slab", {"type": "bottom", "waterlogged": "false"})
        if i not in (6, 14):
            sb.set_block(i, 1, HCZ, "minecraft:jungle_log", {"axis": "y"})
            sb.set_block(i, 2, HCZ, "minecraft:mangrove_slab", {"type": "bottom", "waterlogged": "false"})
    # Central dry wooden pier (3x3)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:mangrove_planks")
            sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:jungle_planks" if (dx == 0 and dz == 0) else "minecraft:moss_carpet")
    sb.set_block(HCX, 3, HCZ, "minecraft:potted_mangrove_propagule")

    # Half-submerged ruined bookshelf islands in the 4 quadrants + lily pads
    for qx, qz in ((5, 5), (14, 5), (5, 14), (14, 14)):
        for dx in (0, 1, 2):
            sb.set_block(qx + dx, 1, qz, "minecraft:muddy_mangrove_roots")
            max_h = 5 if dx == 1 else 4
            for y in range(2, max_h):
                if rng.random() < 0.78:
                    place_bookshelf_block(sb, qx + dx, y, qz, "south" if qz < HCZ else "north", rng)
                else:
                    sb.set_block(qx + dx, y, qz, "minecraft:mangrove_roots", M_ROOT)
        sb.set_block(qx + 1, 2, qz + (1 if qz < HCZ else -1), "minecraft:lily_pad")
        sb.set_block(qx + 2, 2, qz + (1 if qz < HCZ else -1), "minecraft:lily_pad")

    # Overhead hanging mangrove root & leaf curtains with hanging propagules
    for rx, rz in ((6, 6), (14, 6), (6, 14), (14, 14), (10, 6), (10, 14)):
        for y in range(18, 25):
            sb.set_block(rx, y, rz, "minecraft:mangrove_roots", M_ROOT)
        _place_hanging_leaf_propagule(sb, rx, 17, rz, with_propagule=True)
        sb.set_block(rx + 1, 24, rz, "minecraft:mangrove_leaves", M_LEAF)

    # Dim surviving lantern on central pier & standing propagule on muddy island
    sb.set_block(HCX + 1, 2, HCZ + 1, "minecraft:mangrove_planks")
    sb.set_block(HCX + 1, 3, HCZ + 1, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(6, 2, 15, "minecraft:muddy_mangrove_roots")
    sb.set_block(6, 3, 15, "minecraft:mangrove_propagule", M_PROP_STAND)

    _add_undercroft_ladder(sb, 3, 16)
    sb.auto_connect()
    return sb


def build_collapsed_ruin_atrium() -> StructureBuilder:
    """Undercroft Hub 2: 坍塌废墟中庭 — broken upper gallery, tilted fallen bookcases, jumpable timber beams & vine curtains."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="undercroft/collapsed_ruin_atrium")
    rng = random.Random(50102)
    _build_undercroft_hub_shell(sb, rng)

    # Break parts of the Upper Gallery catwalk into dramatic jagged ruins (leaving safe jump paths!)
    for (bx, bz) in ((3, 8), (3, 9), (17, 11), (17, 12), (8, 3), (12, 17)):
        sb.set_block(bx, 11, bz, "minecraft:air")
        sb.set_block(bx, 12, bz, "minecraft:air")
        sb.set_block(bx, 13, bz, "minecraft:air")

    # Collapsed diagonal timber bridge crossing the chasm at Y=12 with a 2-block parkour gap
    for i in range(5, 16):
        if i not in (10, 11):
            sb.set_block(i, 12, i, "minecraft:jungle_planks" if i % 2 == 0 else "minecraft:mangrove_planks")
            if i in (7, 13):
                sb.set_block(i, 13, i, "minecraft:potted_mangrove_propagule")

    # Floor 1 rubble mounds & fallen bookshelf stacks (slanted stepped profiles)
    rubble_spots = [(5, 5), (15, 6), (6, 15), (14, 14)]
    for rx, rz in rubble_spots:
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                h = 3 if (dx == 0 and dz == 0) else (2 if abs(dx) + abs(dz) == 1 else 1)
                for y in range(2, 2 + h):
                    if y == 2 and (dx + dz) % 2 == 0:
                        place_bookshelf_block(sb, rx + dx, y, rz + dz, "south", rng)
                    else:
                        sb.set_block(rx + dx, y, rz + dz, rng.choice(("minecraft:mangrove_planks", "minecraft:jungle_planks", "minecraft:mangrove_roots", "minecraft:moss_block")))
        # Hanging vines & moss from rubble
        sb.set_block(rx, 5, rz, "minecraft:mangrove_leaves", M_LEAF)

    # Central sunken timber pit with jumpable cross-beams (Y=1 carved to Y=0 beam catcher)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) <= 1 and abs(dz) <= 1:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:air")
                sb.set_block(HCX + dx, 0, HCZ + dz, "minecraft:muddy_mangrove_roots")
    sb.set_block(HCX, 1, HCZ, "minecraft:jungle_log", {"axis": "y"})
    sb.set_block(HCX, 2, HCZ, "minecraft:moss_carpet")

    # Broken roof skylight hole draped with mangrove leaves, hanging propagules & vines
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            if abs(dx) + abs(dz) <= 2:
                sb.set_block(HCX + dx, 25, HCZ + dz, "minecraft:air")
                sb.set_block(HCX + dx, 26, HCZ + dz, "minecraft:air")
            elif abs(dx) + abs(dz) == 3:
                _place_hanging_leaf_propagule(sb, HCX + dx, 24, HCZ + dz, with_propagule=((dx + dz) % 2 == 0))

    # Vines clinging to interior north/south walls
    for vx in (6, 7, 13, 14):
        for y in range(14, 24):
            sb.set_block(vx, y, 1, "minecraft:vine", _vine_props("north"))
            sb.set_block(vx, y, 19, "minecraft:vine", _vine_props("south"))

    # Dim floor candles on solid wood blocks
    sb.set_block(HCX - 3, 2, HCZ, "minecraft:mangrove_planks")
    sb.set_block(HCX - 3, 3, HCZ, "minecraft:candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.set_block(HCX + 3, 2, HCZ, "minecraft:jungle_planks")
    sb.set_block(HCX + 3, 3, HCZ, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    _add_undercroft_ladder(sb, 17, 16)
    sb.auto_connect()
    return sb


def build_rotting_root_nursery() -> StructureBuilder:
    """Undercroft Hub 3: 朽木菌菇温室 — colossal central mangrove root tree bursting through shelves, mushrooms & propagules."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="undercroft/rotting_root_nursery")
    rng = random.Random(50103)
    _build_undercroft_hub_shell(sb, rng)

    # Central damp mud & moss mound (radius 4)
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            dist2 = dx * dx + dz * dz
            if dist2 <= 16:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:muddy_mangrove_roots" if dist2 <= 6 else "minecraft:moss_block")
                if dist2 == 9 and (dx + dz) % 2 == 0:
                    sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:mangrove_propagule", M_PROP_STAND)
                elif dist2 == 10 and (dx - dz) % 2 == 0:
                    sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:fern")

    # Giant twisted Mangrove Root Tree Trunk & Buttress Roots (Y=2..21)
    for y in range(2, 20):
        sb.set_block(HCX, y, HCZ, "minecraft:mangrove_log", {"axis": "y"})
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if y <= 6:
                sb.set_block(HCX + dx * 2, y, HCZ + dz * 2, "minecraft:mangrove_roots", M_ROOT)
            if y <= 14 and (y + dx + dz) % 2 == 0:
                sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:mangrove_roots", M_ROOT)
            elif y <= 10:
                sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:muddy_mangrove_roots")

    # Lush Mangrove Leaf Canopy at Y=17..22 with hanging Mangrove Propagules!
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            for dy in (0, 1, 2):
                if dx * dx + dz * dz + dy * dy * 2 <= 18:
                    lx, ly, lz = HCX + dx, 18 + dy, HCZ + dz
                    if not (dx == 0 and dz == 0 and dy == 0):
                        sb.set_block(lx, ly, lz, "minecraft:mangrove_leaves", M_LEAF)
            # Hang propagules under the lower canopy rim
            if 4 <= dx * dx + dz * dz <= 14 and (dx + dz) % 2 == 0:
                _place_hanging_leaf_propagule(sb, HCX + dx, 17, HCZ + dz, with_propagule=True)

    # Giant Brown & Red Mushrooms growing in the 4 corners beside broken bookshelves
    for mx, mz, cap_blk in ((5, 5, "minecraft:brown_mushroom_block"), (15, 5, "minecraft:red_mushroom_block"), (5, 15, "minecraft:red_mushroom_block"), (15, 15, "minecraft:brown_mushroom_block")):
        for y in range(2, 6):
            sb.set_block(mx, y, mz, "minecraft:mushroom_stem")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                sb.set_block(mx + dx, 6, mz + dz, cap_blk)
        # Glow lichen on adjacent floor moss
        sb.set_block(mx + (1 if mx < HCX else -1), 1, mz, "minecraft:moss_block")
        sb.set_block(mx + (1 if mx < HCX else -1), 2, mz, "minecraft:glow_lichen", _lichen_props("down"))

    # Upper Gallery potted propagules & dim soul/regular lanterns
    for px, pz in ((3, 3), (17, 3), (3, 17), (17, 17)):
        sb.set_block(px, 13, pz, "minecraft:potted_mangrove_propagule")
    sb.set_block(HCX, 24, HCZ, "minecraft:mangrove_roots", M_ROOT)
    sb.set_block(HCX, 23, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    _add_undercroft_ladder(sb, 3, 4)
    sb.auto_connect()
    return sb


def build_forgotten_archive_vault() -> StructureBuilder:
    """Undercroft Hub 4: 遗忘封存密室 — ancient wooden vaults entangled in dense mangrove roots, vines & sealed chests."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="undercroft/forgotten_archive_vault")
    rng = random.Random(50104)
    _build_undercroft_hub_shell(sb, rng)

    # 4 Tall Root-Bound Ancient Wooden Archive Stacks in quadrants (x=4..6, 14..16 x z=4..6, 14..16)
    for rx0, rz0 in ((4, 4), (14, 4), (4, 14), (14, 14)):
        for dx in range(3):
            for dz in range(3):
                x, z = rx0 + dx, rz0 + dz
                if dx == 1 and dz == 1:
                    for y in range(2, 10):
                        sb.set_block(x, y, z, "minecraft:mangrove_log", {"axis": "y"})
                else:
                    for y in range(2, 8):
                        if (x + y + z) % 3 == 0:
                            sb.set_block(x, y, z, "minecraft:mangrove_roots", M_ROOT)
                        elif (x + y + z) % 5 == 0:
                            sb.set_block(x, y, z, "minecraft:muddy_mangrove_roots")
                        else:
                            place_bookshelf_block(sb, x, y, z, "south" if rz0 < HCZ else "north", rng)
        # Crown each stack with mangrove leaves & potted propagule
        sb.set_block(rx0 + 1, 10, rz0 + 1, "minecraft:mangrove_leaves", M_LEAF)
        sb.set_block(rx0, 8, rz0, "minecraft:potted_mangrove_propagule")

    # Central Forgotten Dais with ancient sealed book lectern, cobweb-free chests/barrels & muddy root ring
    for dx in (-2, -1, 0, 1, 2):
        for dz in (-2, -1, 0, 1, 2):
            if abs(dx) == 2 or abs(dz) == 2:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:muddy_mangrove_roots")
            else:
                sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:mangrove_planks" if (dx + dz) % 2 == 0 else "minecraft:jungle_planks")
    vault_book = make_written_book_nbt(
        "旧馆封存纪要",
        "初代守馆人",
        [
            "此翼乃图书馆最古老之木构旧馆。\n\n红树根已穿透书架与梁柱，切勿斩断主根，以免整座地窖塌落。",
        ],
    )
    sb.set_block(HCX, 3, HCZ, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=vault_book)
    sb.set_block(HCX - 1, 3, HCZ - 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(HCX + 1, 3, HCZ - 1, "minecraft:chest", {"facing": "south", "type": "single", "waterlogged": "false"})
    sb.set_block(HCX - 1, 3, HCZ + 1, "minecraft:candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(HCX + 1, 3, HCZ + 1, "minecraft:potted_mangrove_propagule")

    # Dense hanging root chandeliers from ceiling
    for cx_r, cz_r in ((HCX, HCZ), (HCX - 4, HCZ), (HCX + 4, HCZ), (HCX, HCZ - 4), (HCX, HCZ + 4)):
        for y in range(19, 25):
            sb.set_block(cx_r, y, cz_r, "minecraft:mangrove_roots", M_ROOT)
        _place_hanging_leaf_propagule(sb, cx_r, 18, cz_r, with_propagule=(cx_r != HCX or cz_r != HCZ))
    sb.set_block(HCX, 18, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    _add_undercroft_ladder(sb, 17, 4)
    sb.auto_connect()
    return sb


def build_sunken_reading_hall() -> StructureBuilder:
    """Undercroft Hub 5: 沉没阅览厅 — sunken stepped wooden reading pit, half-submerged tables & tilted vine chandelier."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="undercroft/sunken_reading_hall")
    rng = random.Random(50105)
    _build_undercroft_hub_shell(sb, rng)

    # Sunken central water pool (x=7..13, z=7..13, Y=1 water over Y=0 mossy stone, enclosed by stepped wood rim!)
    for x in range(7, 14):
        for z in range(7, 14):
            sb.set_block(x, 0, z, "minecraft:mossy_stone_bricks")
            sb.set_block(x, 1, z, "minecraft:water")
    # Stepped timber amphitheater rim surrounding the flooded pit (x=5..15, z=5..15)
    for x in range(5, 16):
        for z in range(5, 16):
            if 7 <= x <= 13 and 7 <= z <= 13:
                continue
            sb.set_block(x, 1, z, "minecraft:mangrove_planks")
            if x in (5, 15) or z in (5, 15):
                if not (9 <= x <= 11 or 9 <= z <= 11):
                    sb.set_block(x, 2, z, "minecraft:jungle_stairs", {"facing": "south" if z == 5 else ("north" if z == 15 else ("east" if x == 5 else "west")), "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Half-submerged ruined reading tables poking out of the sunken water
    for tx, tz in ((8, 8), (12, 8), (8, 12), (12, 12)):
        sb.set_block(tx, 1, tz, "minecraft:mangrove_log", {"axis": "y"})
        sb.set_block(tx, 2, tz, "minecraft:jungle_planks")
        sb.set_block(tx, 3, tz, "minecraft:candle" if tx == 8 else "minecraft:potted_mangrove_propagule", {"candles": "2", "lit": "true", "waterlogged": "false"} if tx == 8 else None)

    # Broken wooden footbridge across the sunken pool with 1-block jump gap at center
    for i in (6, 7, 8, 12, 13, 14):
        sb.set_block(HCX, 1, i, "minecraft:mangrove_planks")
        sb.set_block(HCX, 2, i, "minecraft:jungle_slab", {"type": "bottom", "waterlogged": "false"})
    sb.set_block(HCX, 1, HCZ, "minecraft:muddy_mangrove_roots")
    sb.set_block(HCX, 2, HCZ, "minecraft:mangrove_propagule", M_PROP_STAND)

    # Crooked vine-draped wooden chandelier hanging above the sunken reading pit
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:mangrove_roots", M_ROOT)
    for dx in (-2, -1, 0, 1, 2):
        sb.set_block(HCX + dx, 17, HCZ, "minecraft:jungle_planks")
        sb.set_block(HCX, 17, HCZ + dx, "minecraft:mangrove_planks")
    for dx, dz in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        sb.set_block(HCX + dx, 16, HCZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    for dx, dz in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        _place_hanging_leaf_propagule(sb, HCX + dx, 17, HCZ + dz, with_propagule=True)

    _add_undercroft_ladder(sb, 3, 16)
    sb.auto_connect()
    return sb


# =============================================================================
# UNDERCROFT GRAND READING ROOM (35x39x35, 8 SOCKETS — DECAYING WOODEN CATHEDRAL)
# =============================================================================

GSX, GSY, GSZ = 35, 39, 35
GCX, GCZ = 17, 17


def _is_inner_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 14 and az <= 14 and (ax + az) <= 21


def _is_shell_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 15 and az <= 15 and (ax + az) <= 22


def _oct_dist(dx: int, dz: int) -> float:
    ax, az = abs(dx), abs(dz)
    return max(float(ax), float(az), (ax + az) / math.sqrt(2.0))


def build_undercroft_grand_hall() -> StructureBuilder:
    """35x39x35 Decaying Pure-Wood Undercroft Grand Reading Room (Jungle + Mangrove cathedral, flooded basin, vine dome)."""
    sb = StructureBuilder(GSX, GSY, GSZ, name="hall/undercroft_grand_hall")
    rng = random.Random(50999)

    # 1. Octagonal Foundation (Y=0..1) & Air Interior (Y=2..22)
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not _is_shell_oct(dx, dz):
                continue
            x, z = GCX + dx, GCZ + dz
            sb.set_block(x, 0, z, "minecraft:mossy_stone_bricks" if (dx + dz) % 4 == 0 else "minecraft:mangrove_planks")
            sb.set_block(x, 1, z, _wood_floor(rng))
            if _is_inner_oct(dx, dz):
                for y in range(2, 23):
                    sb.set_block(x, y, z, "minecraft:air")

    # 2. Octagonal Outer Timber Walls (Y=1..22) with Mangrove Log Columns & Vine-Draped Lattice Openings
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not (_is_shell_oct(dx, dz) and not _is_inner_oct(dx, dz)):
                continue
            x, z = GCX + dx, GCZ + dz
            is_rib = (abs(dx) in (0, 5, 10, 15) and abs(dz) in (0, 5, 10, 15)) or (abs(dx) == 15 and dz % 4 == 0) or (abs(dz) == 15 and dx % 4 == 0)
            for y in range(1, 23):
                if is_rib:
                    sb.set_block(x, y, z, "minecraft:mangrove_log" if y % 3 != 0 else "minecraft:jungle_log", {"axis": "y"})
                elif (4 <= y <= 8 or 15 <= y <= 19) and (dx + dz) % 3 == 0:
                    sb.set_block(x, y, z, "minecraft:mangrove_fence" if y % 2 == 0 else "minecraft:mangrove_roots", None if y % 2 == 0 else M_ROOT)
                else:
                    w = _wood_wall(rng)
                    sb.set_block(x, y, z, w, M_ROOT if w == "minecraft:mangrove_roots" else None)

    # 3. Upper Gallery Octagonal Cantilevered Wood Mezzanine (Y=11..12, outer ring 10 <= oct_dist <= 14)
    for dx in range(-14, 15):
        for dz in range(-14, 15):
            if not _is_inner_oct(dx, dz):
                continue
            od = _oct_dist(dx, dz)
            if 10.0 <= od <= 14.5:
                x, z = GCX + dx, GCZ + dz
                # Intentional ruined gallery cracks along diagonal spots (keep cardinal walkways safe)
                if od < 11.2 and abs(dx) > 4 and abs(dz) > 4 and (dx + dz) % 7 == 0:
                    continue
                sb.set_block(x, 11, z, "minecraft:mangrove_planks")
                sb.set_block(x, 12, z, _wood_floor(rng))
                if od < 10.8 and (dx + dz) % 3 != 0:
                    sb.set_block(x, 13, z, "minecraft:jungle_fence" if (dx + dz) % 2 == 0 else "minecraft:mangrove_fence")

    # 4. Central Flooded Sunken Basin (radius <= 6, strictly enclosed!) + Broken Cross-Bridges + Ancient Root Dais
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            dist2 = dx * dx + dz * dz
            x, z = GCX + dx, GCZ + dz
            if dist2 <= 30:
                sb.set_block(x, 0, z, "minecraft:muddy_mangrove_roots" if dist2 % 2 == 0 else "minecraft:mossy_stone_bricks")
                sb.set_block(x, 1, z, "minecraft:water")
            elif dist2 <= 42:
                sb.set_block(x, 1, z, "minecraft:mangrove_planks" if (dx + dz) % 2 == 0 else "minecraft:mossy_stone_bricks")

    # Cardinal weathered timber causeways across the flooded basin (with 1-block jump gap at d=+-4)
    for d in range(-6, 7):
        if abs(d) != 4:
            sb.set_block(GCX + d, 1, GCZ, "minecraft:mangrove_log", {"axis": "x"})
            sb.set_block(GCX + d, 2, GCZ, "minecraft:jungle_slab", {"type": "bottom", "waterlogged": "false"})
            sb.set_block(GCX, 1, GCZ + d, "minecraft:mangrove_log", {"axis": "z"})
            sb.set_block(GCX, 2, GCZ + d, "minecraft:mangrove_slab", {"type": "bottom", "waterlogged": "false"})

    # Central Overgrown Dais Island (radius <= 2) with ancient lore lectern & towering root tree column!
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 3:
                sb.set_block(GCX + dx, 1, GCZ + dz, "minecraft:muddy_mangrove_roots")
                sb.set_block(GCX + dx, 2, GCZ + dz, "minecraft:mangrove_planks" if abs(dx) + abs(dz) <= 2 else "minecraft:moss_block")
    hall_book = make_written_book_nbt(
        "被遗忘的旧馆志",
        "迷途司书",
        [
            "在深板岩新馆落成之前，整座图书馆曾由丛林木与红树木筑成。\n\n如今穹顶崩裂、积水漫阶，唯有红树气根仍托举着千年前的书卷。",
        ],
    )
    sb.set_block(GCX, 3, GCZ + 1, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=hall_book)
    sb.set_block(GCX - 1, 3, GCZ, "minecraft:potted_mangrove_propagule")
    sb.set_block(GCX + 1, 3, GCZ, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # 4 Towering Mangrove Root Columns around the basin climbing to the Dome Drum (Y=2..26)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = GCX + sx * 7, GCZ + sz * 7
            for y in range(1, 27):
                sb.set_block(px, y, pz, "minecraft:mangrove_log" if y % 2 == 0 else "minecraft:jungle_log", {"axis": "y"})
                if y <= 6 or y >= 21:
                    sb.set_block(px - sx, y, pz, "minecraft:mangrove_roots", M_ROOT)
                    sb.set_block(px, y, pz - sz, "minecraft:mangrove_roots", M_ROOT)
            # Hanging leaves + propagules off each pillar capital
            _place_hanging_leaf_propagule(sb, px - sx, 20, pz - sz, with_propagule=True)
            sb.set_block(px - sx * 2, 22, pz, "minecraft:mangrove_leaves", M_LEAF)

    # 5. Diagonal Towering Decaying Bookcases on Floor 1 & Floor 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            for step in range(3):
                bx = GCX + sx * (10 + step)
                bz = GCZ + sz * (12 - step)
                if _is_inner_oct(bx - GCX, bz - GCZ):
                    for y in range(2, 9):
                        if rng.random() < 0.72:
                            place_bookshelf_block(sb, bx, y, bz, "west" if sx > 0 else "east", rng)
                        else:
                            sb.set_block(bx, y, bz, "minecraft:mangrove_roots", M_ROOT)

    # 6. Two Wooden L-Shaped Staircases (NE & SW) linking Floor 1 (Y=2) -> Floor 2 (Y=12)
    for sign in (1, -1):
        for i in range(10):
            sx_s = GCX + sign * (9 + (i // 2))
            sz_s = GCZ - sign * (10 - i)
            if _is_inner_oct(sx_s - GCX, sz_s - GCZ):
                y_step = 2 + i
                sb.set_block(sx_s, y_step, sz_s, "minecraft:jungle_planks")
                for hy in (1, 2, 3):
                    sb.set_block(sx_s, y_step + hy, sz_s, "minecraft:air")

    # 7. Wooden Perimeter Roof Collar (Y=22) sealing outer octagon wall to dome base + Ribbed Decaying Dome (Y=23..37)!
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if _is_shell_oct(dx, dz) and _oct_dist(dx, dz) >= 13.0:
                sb.set_block(GCX + dx, 22, GCZ + dz, "minecraft:mangrove_planks" if (dx + dz) % 2 == 0 else "minecraft:jungle_planks")
    for y in range(23, 38):
        # Smooth octagonal dome radius tapering from 14 at Y=23 -> 2 at Y=37
        t = (y - 23) / 14.0
        r_outer = max(2.2, 14.5 * math.cos(t * math.pi * 0.46))
        r_inner = max(0.0, r_outer - 1.4)
        for dx in range(-15, 16):
            for dz in range(-15, 16):
                od = _oct_dist(dx, dz)
                if r_inner <= od <= r_outer:
                    # Leave jagged atmospheric skylight ruin gaps near apex (Y >= 32)
                    if y >= 32 and (dx * 3 + dz * 5 + y) % 7 == 0:
                        continue
                    is_rib = (abs(dx) <= 1 or abs(dz) <= 1 or abs(abs(dx) - abs(dz)) <= 1)
                    if is_rib:
                        blk = "minecraft:mangrove_log" if y % 2 == 0 else "minecraft:mangrove_planks"
                        sb.set_block(GCX + dx, y, GCZ + dz, blk, {"axis": "y"} if blk.endswith("_log") else None)
                    elif (dx + dz + y) % 5 == 0:
                        sb.set_block(GCX + dx, y, GCZ + dz, "minecraft:moss_block")
                    elif (dx + dz + y) % 6 == 0:
                        sb.set_block(GCX + dx, y, GCZ + dz, "minecraft:mangrove_leaves", M_LEAF)
                    else:
                        sb.set_block(GCX + dx, y, GCZ + dz, "minecraft:jungle_planks" if (dx + dz) % 2 == 0 else "minecraft:mangrove_planks")

    # Hanging central mangrove-root & leaf chandelier descending from the ruined oculus
    for y in range(19, 34):
        sb.set_block(GCX, y, GCZ, "minecraft:mangrove_roots", M_ROOT)
    for dx in (-2, -1, 0, 1, 2):
        sb.set_block(GCX + dx, 18, GCZ, "minecraft:mangrove_planks")
        sb.set_block(GCX, 18, GCZ + dx, "minecraft:jungle_planks")
    for dx, dz in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        sb.set_block(GCX + dx, 17, GCZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    for dx, dz in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        _place_hanging_leaf_propagule(sb, GCX + dx, 18, GCZ + dz, with_propagule=True)

    # 8. Carve all 4 Protruding Cardinal Portals (Ground Y=0..10 + Gallery Y=11..21) flush at 0 and 34!
    g_port = StructureBuilder(9, 11, 3, name="_tmp_ugh_g")
    u_port = StructureBuilder(7, 11, 3, name="_tmp_ugh_u")
    p_rng = random.Random(50998)
    for zz in (0, 1, 2):
        _carve_undercroft_ground_slice(g_port, 4, 0, zz, p_rng, carpet="minecraft:moss_carpet")
        _carve_undercroft_gallery_slice(u_port, 3, 0, zz, p_rng, carpet="minecraft:moss_carpet")

    sb.paste_from(g_port, GCX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_port, GCX - 4, 0, GSZ - 3, rot_cw=2)
    sb.paste_from(g_port, GSX - 3, 0, GCZ - 4, rot_cw=1)
    sb.paste_from(g_port, 0, 0, GCZ - 4, rot_cw=3)

    sb.paste_from(u_port, GCX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_port, GCX - 3, 11, GSZ - 3, rot_cw=2)
    sb.paste_from(u_port, GSX - 3, 11, GCZ - 3, rot_cw=1)
    sb.paste_from(u_port, 0, 11, GCZ - 3, rot_cw=3)

    # 8 Standard Jigsaw sockets at outer bounding box
    for (jx, jz, orient) in ((GCX, 0, "north_up"), (GCX, GSZ - 1, "south_up"), (GSX - 1, GCZ, "east_up"), (0, GCZ, "west_up")):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(jx, 13, jz, orient, name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN)

    sb.auto_connect()
    return sb


# =============================================================================
# UNDERCROFT VAULT CORE + HEAVY-RUIN WOOD CORRIDORS + NATURAL VINE TRANSITIONS
# =============================================================================

def _build_undercroft_vault_core() -> StructureBuilder:
    """9x22x9 Double-Decker Pure-Wood Overgrown Crossroad Core for non-hub tiles inside an Undercroft Wing."""
    sb = StructureBuilder(9, 22, 9, name="rooms/undercroft_vault_core")
    rng = random.Random(51010)
    # Floor 1 (Y=0..10)
    for x in range(9):
        for z in range(9):
            sb.set_block(x, 0, z, "minecraft:mangrove_planks")
            sb.set_block(x, 1, z, _wood_floor(rng))
            sb.set_block(x, 9, z, "minecraft:jungle_planks")
            sb.set_block(x, 10, z, "minecraft:mangrove_planks")
            if x in (0, 8) and z in (0, 8):
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:mangrove_log" if y % 2 == 0 else "minecraft:jungle_log", {"axis": "y"})
            else:
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:air")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(4 + dx, 2, 4 + dz, "minecraft:moss_carpet")
    sb.set_block(4, 8, 4, "minecraft:mangrove_roots", M_ROOT)
    sb.set_block(4, 7, 4, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    g_sl = StructureBuilder(9, 11, 1, name="_tmp_uvg")
    _carve_undercroft_ground_slice(g_sl, 4, 0, 0, rng, carpet="minecraft:moss_carpet")
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, 0, 0, 8, rot_cw=2)
    sb.paste_from(g_sl, 8, 0, 0, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=3)

    # Floor 2 (Y=11..21, centered 7x11x7 at x=1..7, z=1..7)
    for x in range(1, 8):
        for z in range(1, 8):
            sb.set_block(x, 11, z, "minecraft:mangrove_planks")
            sb.set_block(x, 12, z, _wood_floor(rng))
            sb.set_block(x, 20, z, "minecraft:jungle_planks")
            sb.set_block(x, 21, z, "minecraft:jungle_slab", {"type": "bottom", "waterlogged": "false"})
            if x in (1, 7) and z in (1, 7):
                for y in range(13, 20):
                    sb.set_block(x, y, z, "minecraft:mangrove_log", {"axis": "y"})
            else:
                for y in range(13, 20):
                    sb.set_block(x, y, z, "minecraft:air")
    sb.set_block(4, 13, 4, "minecraft:moss_carpet")
    _place_hanging_leaf_propagule(sb, 4, 19, 4, with_propagule=True)

    u_sl = StructureBuilder(7, 11, 1, name="_tmp_uvu")
    _carve_undercroft_gallery_slice(u_sl, 3, 0, 0, rng, carpet="minecraft:moss_carpet")
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=0)
    sb.paste_from(u_sl, 1, 11, 7, rot_cw=2)
    sb.paste_from(u_sl, 7, 11, 1, rot_cw=1)
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=3)

    sb.auto_connect()
    return sb


def _build_undercroft_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Heavy-Ruin Undercroft Ground Corridor (9x11xlength) with 1-2 block jump gaps!"""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_ugarm_{length}")
    rng = random.Random(seed)
    cx = 4
    # Pick 1-2 interior gap z-positions (never near ends z=0..2 or length-3..length-1!)
    gap_zs: set[int] = set()
    if length >= 13:
        gap_zs.add(length // 2)
    if length >= 19:
        gap_zs.add(length // 2 + 1)  # 2-block dramatic ruined floor gap!

    for z in range(length):
        is_gap = z in gap_zs
        _carve_undercroft_ground_slice(sb, cx, 0, z, rng, carpet=None if is_gap else "minecraft:moss_carpet")
        if z in (0, length - 1):
            continue
        if is_gap:
            # Heavy ruin jumpable floor collapse: Y=1 broken out in center walkway (x=2..6), Y=0 solid muddy-root/beam catcher below!
            for dx in (-2, -1, 0, 1, 2):
                sb.set_block(cx + dx, 1, z, "minecraft:air")
                sb.set_block(cx + dx, 0, z, "minecraft:muddy_mangrove_roots" if dx % 2 == 0 else "minecraft:mangrove_planks")
            # Keep a narrow broken plank spur on one side or muddy roots so player can jump or step across
            sb.set_block(cx - 2, 1, z, "minecraft:jungle_slab", {"type": "top", "waterlogged": "false"})
            _place_hanging_leaf_propagule(sb, cx, 8, z, with_propagule=True)
            continue

        is_rib = (z % 4 == 2)
        for y in range(2, 6):
            if is_rib:
                sb.set_block(1, y, z, "minecraft:mangrove_log" if y != 3 else "minecraft:mangrove_roots", {"axis": "y"} if y != 3 else M_ROOT)
                sb.set_block(7, y, z, "minecraft:jungle_log" if y != 4 else "minecraft:mangrove_roots", {"axis": "y"} if y != 4 else M_ROOT)
            else:
                if rng.random() < 0.72:
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                else:
                    sb.set_block(1, y, z, "minecraft:mangrove_roots", M_ROOT)
                if rng.random() < 0.72:
                    place_bookshelf_block(sb, 7, y, z, "west", rng)
                else:
                    sb.set_block(7, y, z, "minecraft:mangrove_leaves", M_LEAF)

        if is_rib:
            sb.set_block(cx, 8, z, "minecraft:mangrove_roots", M_ROOT)
            if z % 8 == 2:
                sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
            else:
                _place_hanging_leaf_propagule(sb, cx, 7, z, with_propagule=True)
        elif z % 4 == 0:
            # Hanging vines on bookshelf faces + occasional potted mangrove propagule on ledge
            sb.set_block(2, 5, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(2, 4, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(6, 5, z, "minecraft:vine", _vine_props("east"))
            sb.set_block(6, 4, z, "minecraft:vine", _vine_props("east"))
            if z % 8 == 4:
                sb.set_block(2, 2, z, "minecraft:potted_mangrove_propagule")
                sb.set_block(2, 1, z, "minecraft:jungle_planks")
    sb.auto_connect()
    return sb


def _build_undercroft_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Heavy-Ruin Undercroft Upper Gallery Corridor (7x11xlength) with jumpable floor cracks!"""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_uuarm_{length}")
    rng = random.Random(seed)
    gap_zs: set[int] = set()
    if length >= 13:
        gap_zs.add(length // 2)
    if length >= 20:
        gap_zs.add(length // 2 + 1)

    for z in range(length):
        is_gap = z in gap_zs
        _carve_undercroft_gallery_slice(sb, 3, 0, z, rng, carpet=None if is_gap else "minecraft:moss_carpet")
        if z in (0, length - 1):
            continue
        if is_gap:
            # Jumpable 1-2 block collapsed wood walkway (Y=1 open, Y=0 timber joist catcher below!)
            for dx in (-1, 0, 1):
                sb.set_block(3 + dx, 1, z, "minecraft:air")
                sb.set_block(3 + dx, 0, z, "minecraft:mangrove_planks" if dx == 0 else "minecraft:muddy_mangrove_roots")
            _place_hanging_leaf_propagule(sb, 3, 7, z, with_propagule=True)
            continue
        if z % 4 == 2:
            for xs in (0, 6):
                for y in range(3, 6):
                    sb.set_block(xs, y, z, "minecraft:mangrove_fence" if y == 4 else "minecraft:mangrove_roots", None if y == 4 else M_ROOT)
            sb.set_block(1, 5, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(5, 5, z, "minecraft:vine", _vine_props("east"))
        elif z % 4 == 0:
            if z % 8 == 4:
                sb.set_block(3, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
            else:
                _place_hanging_leaf_propagule(sb, 3, 7, z, with_propagule=True)
    sb.auto_connect()
    return sb


def _apply_natural_overgrowth_ground_gradient(sb: StructureBuilder, mid: int) -> None:
    """Organic vine/root-overgrowth dithered gradient (NO man-made gate!) into Normal side (z < mid)."""
    # Subtle bleed from Normal into Undercroft side at d=0
    sb.set_block(2, 1, mid, "minecraft:polished_deepslate")
    sb.set_block(6, 1, mid, "minecraft:mossy_stone_bricks")

    floor_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((2, "minecraft:jungle_planks"), (6, "minecraft:muddy_mangrove_roots")),
        2: ((2, "minecraft:mangrove_planks"), (5, "minecraft:moss_block")),
        3: ((6, "minecraft:jungle_planks"),),
        4: ((2, "minecraft:moss_block"),),
        5: ((6, "minecraft:mangrove_planks"),),
    }
    wall_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((3, "minecraft:jungle_planks"), (5, "minecraft:mangrove_roots")),
        2: ((2, "minecraft:mangrove_planks"), (4, "minecraft:mossy_stone_bricks")),
        3: ((2, "minecraft:jungle_planks"),),
    }
    stair_pattern: dict[int, tuple[tuple[int, int, str], ...]] = {
        1: ((1, 6, "minecraft:mangrove_stairs"), (6, 7, "minecraft:jungle_stairs"), (3, 8, "minecraft:mangrove_stairs")),
        2: ((7, 6, "minecraft:jungle_stairs"), (2, 7, "minecraft:mangrove_stairs"), (5, 8, "minecraft:jungle_stairs")),
        3: ((1, 6, "minecraft:mangrove_stairs"), (6, 7, "minecraft:jungle_stairs")),
        4: ((7, 6, "minecraft:jungle_stairs"), (2, 7, "minecraft:mangrove_stairs")),
    }
    for d in range(1, 6):
        z = mid - d
        if z <= 0:
            break
        for fx, fblk in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, fblk)
        for wy, wblk in wall_pattern.get(d, ()):
            props = M_ROOT if wblk == "minecraft:mangrove_roots" else None
            sb.set_block(0, wy, z, wblk, props)
            sb.set_block(8, wy, z, wblk, props)
        for sx, sy, sblk in stair_pattern.get(d, ()):
            sb.swap_block_preserving_props(sx, sy, z, sblk)
        # Creeping vines & hanging leaves encroaching into the Normal Library corridor!
        if d == 1:
            _place_hanging_leaf_propagule(sb, 4, 8, z, with_propagule=True)
            sb.set_block(2, 5, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(6, 5, z, "minecraft:vine", _vine_props("east"))
        elif d == 2:
            sb.set_block(2, 4, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(6, 4, z, "minecraft:vine", _vine_props("east"))


def _apply_natural_overgrowth_gallery_gradient(sb: StructureBuilder, mid: int) -> None:
    """Organic vine/root-overgrowth dithered gradient (NO man-made gate!) mirroring 0.3.4's `trans_u20_e`."""
    sb.set_block(2, 1, mid, "minecraft:dark_oak_planks")

    floor_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((2, "minecraft:jungle_planks"), (4, "minecraft:mangrove_planks")),
        2: ((1, "minecraft:muddy_mangrove_roots"), (5, "minecraft:jungle_planks")),
        3: ((1, "minecraft:mangrove_planks"),),
        4: ((4, "minecraft:jungle_planks"),),
        5: ((2, "minecraft:moss_block"),),
    }
    wall_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((3, "minecraft:jungle_planks"), (5, "minecraft:mangrove_roots")),
        2: ((2, "minecraft:mangrove_planks"), (4, "minecraft:jungle_planks")),
        3: ((2, "minecraft:mossy_stone_bricks"),),
    }
    stair_pattern: dict[int, tuple[tuple[int, int, str], ...]] = {
        1: ((1, 6, "minecraft:mangrove_stairs"), (4, 7, "minecraft:jungle_stairs")),
        2: ((5, 6, "minecraft:jungle_stairs"), (2, 7, "minecraft:mangrove_stairs")),
        3: ((1, 6, "minecraft:mangrove_stairs"), (4, 7, "minecraft:jungle_stairs")),
        4: ((5, 6, "minecraft:jungle_stairs"), (2, 7, "minecraft:mangrove_stairs")),
    }
    for d in range(1, 6):
        z = mid - d
        if z <= 0:
            break
        for fx, fblk in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, fblk)
        for wy, wblk in wall_pattern.get(d, ()):
            props = M_ROOT if wblk == "minecraft:mangrove_roots" else None
            sb.set_block(0, wy, z, wblk, props)
            sb.set_block(6, wy, z, wblk, props)
        for sx, sy, sblk in stair_pattern.get(d, ()):
            sb.swap_block_preserving_props(sx, sy, z, sblk)
        if d == 1:
            _place_hanging_leaf_propagule(sb, 3, 7, z, with_propagule=True)
            sb.set_block(1, 4, z, "minecraft:vine", _vine_props("west"))
            sb.set_block(5, 4, z, "minecraft:vine", _vine_props("east"))


def _build_undercroft_transition_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Pure Natural Vine-Overgrowth Ground Transition Corridor (9x11xlength).

    z = 0 (OUTER boundary facing Normal Library): 100% Normal Library (deepslate + green_carpet)!
    z = mid: Pure natural rot & root overgrowth (NO man-made gate!).
    z = length-1 (INNER end facing Undercroft): 100% Undercroft (jungle/mangrove wood + moss_carpet)!
    """
    sb = StructureBuilder(9, 11, length, name=f"_tmp_uctgarm_{length}")
    rng = random.Random(seed)
    cx = 4
    mid = length // 2
    for z in range(length):
        if z < mid:
            carve_ground_arch_slice(sb, cx, 0, z, carpet_center=True)
            if z > 0:
                for y in range(2, 6):
                    if z == mid - 1 and y in (3, 5):
                        sb.set_block(1, y, z, "minecraft:mangrove_roots", M_ROOT)
                        if y == 5:
                            sb.set_block(7, y, z, "minecraft:mangrove_roots", M_ROOT)
                        else:
                            sb.set_block(7, y, z, "minecraft:mangrove_leaves", M_LEAF)
                    else:
                        place_bookshelf_block(sb, 1, y, z, "east", rng)
                        place_bookshelf_block(sb, 7, y, z, "west", rng)
                if z == 2:
                    sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
                    sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _carve_undercroft_ground_slice(sb, cx, 0, z, rng, carpet="minecraft:moss_carpet")
            if z < length - 1:
                for y in range(2, 6):
                    if rng.random() < 0.72:
                        place_bookshelf_block(sb, 1, y, z, "east", rng)
                    else:
                        sb.set_block(1, y, z, "minecraft:mangrove_roots", M_ROOT)
                    if rng.random() < 0.72:
                        place_bookshelf_block(sb, 7, y, z, "west", rng)
                    elif z == mid and y in (4, 5):
                        sb.set_block(7, y, z, "minecraft:mangrove_roots", M_ROOT)
                    else:
                        sb.set_block(7, y, z, "minecraft:mangrove_leaves", M_LEAF)
                if z == mid:
                    # Pure organic root-and-leaf arch drape (no doors, no iron bars, no lecterns!)
                    _place_hanging_leaf_propagule(sb, cx - 1, 7, z, with_propagule=True)
                    _place_hanging_leaf_propagule(sb, cx + 1, 7, z, with_propagule=True)
                    sb.set_block(2, 5, z, "minecraft:vine", _vine_props("west"))
                    sb.set_block(2, 4, z, "minecraft:vine", _vine_props("west"))
                    sb.set_block(6, 5, z, "minecraft:vine", _vine_props("east"))
                    sb.set_block(6, 4, z, "minecraft:vine", _vine_props("east"))
                elif z == length - 3:
                    sb.set_block(cx, 8, z, "minecraft:mangrove_roots", M_ROOT)
                    sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    _apply_natural_overgrowth_ground_gradient(sb, mid)
    sb.auto_connect()
    return sb


def _build_undercroft_transition_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Pure Natural Vine-Overgrowth Upper Gallery Transition Corridor (7x11xlength)."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_uctuarm_{length}")
    rng = random.Random(seed)
    mid = length // 2
    for z in range(length):
        if z < mid:
            carve_gallery_arch_slice(sb, 3, 0, z, carpet_center=True)
            if z == 2:
                sb.set_block(3, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _carve_undercroft_gallery_slice(sb, 3, 0, z, rng, carpet="minecraft:moss_carpet")
            if z == mid:
                sb.set_block(1, 5, z, "minecraft:vine", _vine_props("west"))
                sb.set_block(5, 5, z, "minecraft:vine", _vine_props("east"))
                _place_hanging_leaf_propagule(sb, 3, 7, z, with_propagule=True)
            elif z == length - 3:
                sb.set_block(3, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    _apply_natural_overgrowth_gallery_gradient(sb, mid)
    sb.auto_connect()
    return sb


def _build_undercroft_ground_cap() -> StructureBuilder:
    """9x11x3 Root-Choked Collapsed Wooden Dead-End Cap (docking open face at z=2, sealed wall at z=0)."""
    sb = StructureBuilder(9, 11, 3, name="_tmp_ugcap")
    rng = random.Random(51901)
    _carve_undercroft_ground_slice(sb, 4, 0, 2, rng, carpet="minecraft:moss_carpet")
    _carve_undercroft_ground_slice(sb, 4, 0, 1, rng, carpet="minecraft:moss_carpet")
    for x in range(9):
        for y in range(11):
            if 2 <= x <= 6 and 3 <= y <= 7:
                sb.set_block(x, y, 0, "minecraft:mangrove_roots" if (x + y) % 2 == 0 else "minecraft:mangrove_leaves", M_ROOT if (x + y) % 2 == 0 else M_LEAF)
            else:
                sb.set_block(x, y, 0, "minecraft:mangrove_log" if x in (1, 7) else "minecraft:jungle_planks", {"axis": "y"} if x in (1, 7) else None)
    sb.set_block(4, 2, 1, "minecraft:potted_mangrove_propagule")
    sb.set_block(4, 1, 1, "minecraft:mangrove_planks")
    _place_hanging_leaf_propagule(sb, 4, 8, 1, with_propagule=True)
    sb.auto_connect()
    return sb


def _build_undercroft_gallery_cap() -> StructureBuilder:
    """7x11x3 Root-Choked Wooden Upper Gallery Cap (docking open face at z=2, sealed wall at z=0)."""
    sb = StructureBuilder(7, 11, 3, name="_tmp_uucap")
    rng = random.Random(51902)
    _carve_undercroft_gallery_slice(sb, 3, 0, 2, rng, carpet="minecraft:moss_carpet")
    _carve_undercroft_gallery_slice(sb, 3, 0, 1, rng, carpet="minecraft:moss_carpet")
    for x in range(7):
        for y in range(11):
            if 2 <= x <= 4 and 3 <= y <= 6:
                sb.set_block(x, y, 0, "minecraft:mangrove_roots" if (x + y) % 2 == 0 else "minecraft:mangrove_fence", M_ROOT if (x + y) % 2 == 0 else None)
            else:
                sb.set_block(x, y, 0, "minecraft:mangrove_planks" if (x + y) % 2 == 0 else "minecraft:jungle_planks")
    _place_hanging_leaf_propagule(sb, 3, 7, 1, with_propagule=True)
    sb.auto_connect()
    return sb


def build_all_undercroft() -> dict[str, StructureBuilder]:
    """Export Undercroft Grand Hall + 5 Medium Hubs (standalone + macro cores), Vault Core, Ruined & Transition Arms, and Caps."""
    out: dict[str, StructureBuilder] = {}

    grand = build_undercroft_grand_hall()
    h_flooded = build_flooded_stacks()
    h_ruin = build_collapsed_ruin_atrium()
    h_nursery = build_rotting_root_nursery()
    h_vault = build_forgotten_archive_vault()
    h_sunken = build_sunken_reading_hall()

    # Standalone Jigsaw-compatible structures + Jigsaw-free cores for macro-grid
    out["hall/undercroft_grand_hall"] = grand
    out["undercroft/flooded_stacks"] = h_flooded
    out["undercroft/collapsed_ruin_atrium"] = h_ruin
    out["undercroft/rotting_root_nursery"] = h_nursery
    out["undercroft/forgotten_archive_vault"] = h_vault
    out["undercroft/sunken_reading_hall"] = h_sunken

    out["rooms/uc_grand_hall_core"] = grand.rotated_copy(0, "rooms/uc_grand_hall_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/uc_flooded_core"] = h_flooded.rotated_copy(0, "rooms/uc_flooded_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/uc_ruin_core"] = h_ruin.rotated_copy(0, "rooms/uc_ruin_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/uc_nursery_core"] = h_nursery.rotated_copy(0, "rooms/uc_nursery_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/uc_vault_core"] = h_vault.rotated_copy(0, "rooms/uc_vault_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/uc_sunken_core"] = h_sunken.rotated_copy(0, "rooms/uc_sunken_core", replace_jigsaw_with="minecraft:moss_carpet")
    out["rooms/undercroft_vault_core"] = _build_undercroft_vault_core()

    # Pre-baked 4-way Undercroft Arms, Natural Overgrowth Transition Arms, and Caps (ALL stamped `none none`!)
    ug6 = _build_undercroft_ground_arm(6, seed=5201)
    uu6 = _build_undercroft_gallery_arm(6, seed=5202)
    ug13 = _build_undercroft_ground_arm(13, seed=5203)
    uu13 = _build_undercroft_gallery_arm(13, seed=5204)
    ug19 = _build_undercroft_ground_arm(19, seed=5205)
    uu20 = _build_undercroft_gallery_arm(20, seed=5206)

    utg13 = _build_undercroft_transition_ground_arm(13, seed=5301)
    utu13 = _build_undercroft_transition_gallery_arm(13, seed=5302)
    utg19 = _build_undercroft_transition_ground_arm(19, seed=5303)
    utu20 = _build_undercroft_transition_gallery_arm(20, seed=5304)

    ug_cap = _build_undercroft_ground_cap()
    uu_cap = _build_undercroft_gallery_cap()

    for d_name, rot in (("n", 0), ("e", 1), ("s", 2), ("w", 3)):
        out[f"arms/uc_g6_{d_name}"] = ug6.rotated_copy(rot, f"arms/uc_g6_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_u6_{d_name}"] = uu6.rotated_copy(rot, f"arms/uc_u6_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_g13_{d_name}"] = ug13.rotated_copy(rot, f"arms/uc_g13_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_u13_{d_name}"] = uu13.rotated_copy(rot, f"arms/uc_u13_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_g19_{d_name}"] = ug19.rotated_copy(rot, f"arms/uc_g19_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_u20_{d_name}"] = uu20.rotated_copy(rot, f"arms/uc_u20_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")

        out[f"arms/uc_trans_g13_{d_name}"] = utg13.rotated_copy(rot, f"arms/uc_trans_g13_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_trans_u13_{d_name}"] = utu13.rotated_copy(rot, f"arms/uc_trans_u13_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_trans_g19_{d_name}"] = utg19.rotated_copy(rot, f"arms/uc_trans_g19_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"arms/uc_trans_u20_{d_name}"] = utu20.rotated_copy(rot, f"arms/uc_trans_u20_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")

        out[f"caps_baked/uc_g_cap_{d_name}"] = ug_cap.rotated_copy(rot, f"caps_baked/uc_g_cap_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")
        out[f"caps_baked/uc_u_cap_{d_name}"] = uu_cap.rotated_copy(rot, f"caps_baked/uc_u_cap_{d_name}", replace_jigsaw_with="minecraft:moss_carpet")

    return out
