"""Infinite Stacks Corridor Modules (无尽书廊连廊体系) for Minecraft 1.20.1.

All Level-1 Ground Corridors match `wanderers_library:hall_arch_large` (9 wide x 11 tall, Y=0..10).
All Level-2 Gallery Corridors match `wanderers_library:gallery_arch_medium` (7 wide x 11 tall, Y=0..10).

Because Level-1 spans world Y=0..10 and Level-2 spans world Y=11..21 when attached to the
Grand Reading Room, both tiers can grow concurrently into a 2-story stacked library network
with ZERO bounding-box collisions.
"""

from __future__ import annotations

import random

from ..nbt import Compound, List, String, TAG_STRING
from ..structure import StructureBuilder, make_written_book_nbt
from .arch_caps import (
    POOL_GALLERY_CONN,
    POOL_GROUND_CONN,
    SOCKET_GALLERY_MEDIUM,
    SOCKET_GROUND_LARGE,
    carve_gallery_arch_slice,
    carve_ground_arch_slice,
    glazed_facing,
    place_bookshelf_block,
)


def _carve_ground_arch_x(sb: StructureBuilder, x: int, cz: int, *, carpet_center: bool = True) -> None:
    """Carve a 9x11 standard Ground Grand Arch cross-section perpendicular to X (facing East/West)."""
    for dz in range(-4, 5):
        sb.set_block(x, 0, cz + dz, "minecraft:deepslate_bricks")
        if dz in (-4, 4):
            sb.set_block(x, 1, cz + dz, "minecraft:deepslate_bricks")
        elif dz == 0:
            sb.set_block(x, 1, cz + dz, "minecraft:green_terracotta")
        else:
            sb.set_block(x, 1, cz + dz, "minecraft:polished_deepslate")

    for y in range(2, 9):
        for dz in range(-3, 4):
            sb.set_block(x, y, cz + dz, "minecraft:air")

    if carpet_center:
        for dz in (-1, 0, 1):
            sb.set_block(x, 2, cz + dz, "minecraft:green_carpet")

    for y in range(2, 10):
        blk = "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks"
        sb.set_block(x, y, cz - 4, blk)
        sb.set_block(x, y, cz + 4, blk)

    sb.set_block(x, 6, cz - 3, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(x, 6, cz + 3, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    sb.set_block(x, 7, cz - 3, "minecraft:deepslate_bricks")
    sb.set_block(x, 7, cz + 3, "minecraft:deepslate_bricks")
    sb.set_block(x, 7, cz - 2, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(x, 7, cz + 2, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    for dz in (-3, -2, 2, 3):
        sb.set_block(x, 8, cz + dz, "minecraft:deepslate_bricks")
    sb.set_block(x, 8, cz - 1, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(x, 8, cz + 1, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    for dz in range(-3, 4):
        sb.set_block(x, 9, cz + dz, "minecraft:chiseled_deepslate" if dz == 0 else "minecraft:deepslate_bricks")
    for dz in range(-4, 5):
        sb.set_block(x, 10, cz + dz, "minecraft:polished_deepslate" if dz in (-4, 0, 4) else "minecraft:deepslate_tiles")


def _carve_gallery_arch_x(sb: StructureBuilder, x: int, cz: int, *, carpet_center: bool = True) -> None:
    """Carve a 7x11 standard Upper Gallery Arch cross-section perpendicular to X (facing East/West)."""
    for dz in range(-3, 4):
        sb.set_block(x, 0, cz + dz, "minecraft:deepslate_bricks")
        sb.set_block(x, 1, cz + dz, "minecraft:polished_deepslate" if dz in (-3, 3) else "minecraft:dark_oak_planks")

    for y in range(2, 8):
        for dz in range(-2, 3):
            sb.set_block(x, y, cz + dz, "minecraft:air")

    if carpet_center:
        sb.set_block(x, 2, cz, "minecraft:green_carpet")

    for y in range(2, 9):
        blk = "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks"
        sb.set_block(x, y, cz - 3, blk)
        sb.set_block(x, y, cz + 3, blk)

    sb.set_block(x, 6, cz - 2, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(x, 6, cz + 2, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    sb.set_block(x, 7, cz - 2, "minecraft:deepslate_bricks")
    sb.set_block(x, 7, cz + 2, "minecraft:deepslate_bricks")
    sb.set_block(x, 7, cz - 1, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(x, 7, cz + 1, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    for dz in range(-2, 3):
        sb.set_block(x, 8, cz + dz, "minecraft:chiseled_deepslate" if dz == 0 else "minecraft:deepslate_bricks")
    for dz in range(-3, 4):
        sb.set_block(x, 9, cz + dz, "minecraft:waxed_cut_copper" if dz in (-2, 0, 2) else "minecraft:polished_deepslate")
        sb.set_block(x, 10, cz + dz, "minecraft:deepslate_tiles")


# =============================================================================
# LEVEL 1: GROUND GRAND STACKS CORRIDORS (9 wide x 11 tall)
# =============================================================================

def build_ground_straight_corridor() -> StructureBuilder:
    """9x11x13 Infinite Stacks Straight Corridor (无尽书廊直廊)."""
    sb = StructureBuilder(9, 11, 13, name="corridors/ground_straight")
    rng = random.Random(20261231)
    cx = 4

    # 1. Base extruded Gothic arch tunnel along Z = 0..12
    for z in range(13):
        is_end = z in (0, 12)
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=not is_end)
        if is_end:
            sb.set_block(cx - 1, 2, z, "minecraft:green_carpet")
            sb.set_block(cx + 1, 2, z, "minecraft:green_carpet")

    # 2. Interior vault detailing, bookcases, pilasters & warm lighting (z = 1..11)
    for z in range(1, 12):
        # Concealed froglight under carpet runner
        if z in (3, 6, 9):
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        # Dark oak border strips along bookcase bases
        sb.set_block(1, 1, z, "minecraft:dark_oak_planks")
        sb.set_block(7, 1, z, "minecraft:dark_oak_planks")

        # Side walls at x=1 and x=7: towering double-height bookcases divided by pilasters at z=4, 8
        is_rib = z in (4, 8)
        for y in range(2, 6):
            if is_rib:
                blk = "minecraft:chiseled_deepslate" if y == 2 else "minecraft:stripped_dark_oak_log"
                props = None if y == 2 else {"axis": "y"}
                sb.set_block(1, y, z, blk, props)
                sb.set_block(7, y, z, blk, props)
            else:
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 7, y, z, "west", rng)

        # Recessed wooden ceiling coffers between stone ribs
        if not is_rib:
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 9, z, "minecraft:dark_oak_planks")
        else:
            # Hanging warm lantern from each transverse rib
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

        # Copper patina trim along exterior roofline
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper")
            sb.set_block(8, 10, z, "minecraft:waxed_oxidized_cut_copper")

    # Central study bay (z = 6): recessed lectern on West, candle & fern on East + rolling ladders
    sb.set_block(1, 2, 6, "minecraft:dark_oak_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(1, 3, 6, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(7, 2, 6, "minecraft:dark_oak_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(7, 3, 6, "minecraft:potted_fern")

    for y in range(2, 6):
        sb.set_block(2, y, 2, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
        sb.set_block(6, y, 10, "minecraft:ladder", {"facing": "west", "waterlogged": "false"})

    # 3. Two Jigsaw sockets flush at z=0 (North) and z=12 (South)
    sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 12, "south_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")

    sb.auto_connect()
    return sb


def _build_ground_hub_base(name: str, open_dirs: set[str], seed: int) -> StructureBuilder:
    """Shared 9x11x9 vaulted pavilion builder for Ground Corner, T-Junction, and Crossroad."""
    sb = StructureBuilder(9, 11, 9, name=name)
    rng = random.Random(seed)
    cx = cz = 4

    # 1. Foundation, ornate floor mosaic, and solid corner piers
    for x in range(9):
        for z in range(9):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            dx, dz = x - cx, z - cz
            ax, az = abs(dx), abs(dz)
            if ax == 4 or az == 4:
                sb.set_block(x, 1, z, "minecraft:deepslate_bricks")
            elif ax == 0 and az == 0:
                sb.set_block(x, 1, z, "minecraft:verdant_froglight")
            elif ax <= 1 and az <= 1:
                sb.set_block(x, 1, z, "minecraft:gilded_blackstone" if (ax == 1 and az == 1) else "minecraft:green_terracotta")
            else:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")

            # Interior air
            if ax <= 3 and az <= 3:
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:air")

            # Top roof slab Y=9..10
            sb.set_block(x, 9, z, "minecraft:dark_oak_planks" if (ax <= 2 and az <= 2) else "minecraft:deepslate_bricks")
            sb.set_block(x, 10, z, "minecraft:waxed_oxidized_cut_copper" if (ax == 4 or az == 4) else "minecraft:deepslate_tiles")

    # 2. Four corner monumental stone columns (0,0), (8,0), (0,8), (8,8)
    for px in (0, 8):
        for pz in (0, 8):
            for y in range(2, 10):
                blk = "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks"
                sb.set_block(px, y, pz, blk)

    # 3. Build each of the 4 cardinal sides as either an OPEN ARCHWAY or CLOSED BOOKCASE WALL
    # North (z=0), South (z=8), East (x=8), West (x=0)
    if "north" in open_dirs:
        carve_ground_arch_slice(sb, cx, 0, 0, carpet_center=False)
        sb.set_block(cx - 1, 2, 0, "minecraft:green_carpet")
        sb.set_block(cx + 1, 2, 0, "minecraft:green_carpet")
        for z in (1, 2, 3):
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 2, z, "minecraft:green_carpet")
        sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for x in range(1, 8):
            for y in range(2, 10):
                sb.set_block(x, y, 0, "minecraft:deepslate_bricks")
            for y in range(2, 7):
                place_bookshelf_block(sb, x, y, 1, "south", rng)
            sb.set_block(x, 7, 1, "minecraft:dark_oak_planks")
            sb.set_block(x, 8, 1, "minecraft:deepslate_brick_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})

    if "south" in open_dirs:
        carve_ground_arch_slice(sb, cx, 0, 8, carpet_center=False)
        sb.set_block(cx - 1, 2, 8, "minecraft:green_carpet")
        sb.set_block(cx + 1, 2, 8, "minecraft:green_carpet")
        for z in (5, 6, 7):
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 2, z, "minecraft:green_carpet")
        sb.set_jigsaw(cx, 2, 8, "south_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for x in range(1, 8):
            for y in range(2, 10):
                sb.set_block(x, y, 8, "minecraft:deepslate_bricks")
            for y in range(2, 7):
                place_bookshelf_block(sb, x, y, 7, "north", rng)
            sb.set_block(x, 7, 7, "minecraft:dark_oak_planks")
            sb.set_block(x, 8, 7, "minecraft:deepslate_brick_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    if "east" in open_dirs:
        _carve_ground_arch_x(sb, 8, cz, carpet_center=False)
        sb.set_block(8, 2, cz - 1, "minecraft:green_carpet")
        sb.set_block(8, 2, cz + 1, "minecraft:green_carpet")
        for x in (5, 6, 7):
            for dz in (-1, 0, 1):
                sb.set_block(x, 2, cz + dz, "minecraft:green_carpet")
        sb.set_jigsaw(8, 2, cz, "east_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for z in range(1, 8):
            for y in range(2, 10):
                sb.set_block(8, y, z, "minecraft:deepslate_bricks")
            for y in range(2, 7):
                place_bookshelf_block(sb, 7, y, z, "west", rng)
            sb.set_block(7, 7, z, "minecraft:dark_oak_planks")
            sb.set_block(7, 8, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    if "west" in open_dirs:
        _carve_ground_arch_x(sb, 0, cz, carpet_center=False)
        sb.set_block(0, 2, cz - 1, "minecraft:green_carpet")
        sb.set_block(0, 2, cz + 1, "minecraft:green_carpet")
        for x in (1, 2, 3):
            for dz in (-1, 0, 1):
                sb.set_block(x, 2, cz + dz, "minecraft:green_carpet")
        sb.set_jigsaw(0, 2, cz, "west_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for z in range(1, 8):
            for y in range(2, 10):
                sb.set_block(0, y, z, "minecraft:deepslate_bricks")
            for y in range(2, 7):
                place_bookshelf_block(sb, 1, y, z, "east", rng)
            sb.set_block(1, 7, z, "minecraft:dark_oak_planks")
            sb.set_block(1, 8, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})

    # Center carpet / glass compass inlay & suspended chandelier lantern
    sb.set_block(cx, 2, cz, "minecraft:green_carpet")
    sb.set_block(cx, 9, cz, "minecraft:gold_block")
    sb.set_block(cx, 8, cz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(cx, 7, cz, "minecraft:soul_lantern" if len(open_dirs) == 4 else "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    return sb


def build_ground_corner_corridor() -> StructureBuilder:
    """9x11x9 Infinite Stacks Corner Pavilion (书廊转角亭: South <-> East)."""
    sb = _build_ground_hub_base("corridors/ground_corner", {"south", "east"}, seed=20261232)
    # Cozy reading corner at NW inner alcove (x=2, z=2)
    sb.set_block(2, 2, 2, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"})
    sb.set_block(3, 2, 2, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(3, 3, 2, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.set_block(2, 2, 3, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(2, 3, 3, "minecraft:potted_azalea_bush")
    sb.auto_connect()
    return sb


def build_ground_tjunction_corridor() -> StructureBuilder:
    """9x11x9 Infinite Stacks T-Junction Pavilion (书廊 T 形分岔亭: South/East/West)."""
    sb = _build_ground_hub_base("corridors/ground_tjunction", {"south", "east", "west"}, seed=20261233)
    # Focal scholarly desk against the closed North bookcase wall
    sb.set_block(4, 2, 2, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "无尽书廊路标",
        "巡廊司书",
        [
            "向东：星象与异界地理志书区。\n向西：古代工艺与装订工坊方向。\n\n若迷失方向，请寻找地面翡翠绒毯的中心指引线。",
        ],
    ))
    sb.set_block(3, 2, 2, "minecraft:dark_oak_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(3, 3, 2, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(5, 2, 2, "minecraft:dark_oak_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(5, 3, 2, "minecraft:potted_fern")
    sb.auto_connect()
    return sb


def build_ground_crossroad_corridor() -> StructureBuilder:
    """9x11x9 Infinite Stacks 4-Way Crossroad Pavilion (书廊十字星象交汇亭)."""
    sb = _build_ground_hub_base("corridors/ground_crossroad", {"north", "south", "east", "west"}, seed=20261234)
    # 4 corner hanging lanterns on stone brackets
    for lx, lz in ((1, 1), (7, 1), (1, 7), (7, 7)):
        sb.set_block(lx, 7, lz, "minecraft:dark_oak_fence")
        sb.set_block(lx, 6, lz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


# =============================================================================
# LEVEL 2: UPPER GALLERY SKYBRIDGE CORRIDORS (7 wide x 11 tall)
# =============================================================================

def build_gallery_straight_corridor() -> StructureBuilder:
    """7x11x11 Upper Gallery Skybridge Corridor (二层空中书廊直廊)."""
    sb = StructureBuilder(7, 11, 11, name="corridors/gallery_straight")
    rng = random.Random(20261235)
    cx = 3

    for z in range(11):
        is_end = z in (0, 10)
        carve_gallery_arch_slice(sb, cx, 0, z, carpet_center=not is_end)

    for z in range(1, 10):
        if z in (3, 5, 7):
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")

        # Alternating symmetrical Glazed Terracotta Wall Murals (z=3, 7) and bookshelf bays (z=2, 4, 6, 8)
        if z in (3, 7):
            for x_side in (0, 6):
                for y in range(3, 7):
                    sb.set_block(x_side, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                sb.set_block(x_side, 2, z, "minecraft:polished_deepslate")
        elif z == 5:
            # Central dark oak rib with hanging lantern
            for y in range(2, 8):
                sb.set_block(0, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:deepslate_bricks")
                sb.set_block(6, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:deepslate_bricks")
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for y in range(2, 6):
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 5, y, z, "west", rng)

        # Copper patina trim on roof eaves
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            sb.set_block(6, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})

    sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 10, "south_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")

    sb.auto_connect()
    return sb


def _build_gallery_hub_base(name: str, open_dirs: set[str], seed: int) -> StructureBuilder:
    """Shared 7x11x7 vaulted skybridge hub for Upper Gallery Corner & Crossroad."""
    sb = StructureBuilder(7, 11, 7, name=name)
    rng = random.Random(seed)
    cx = cz = 3

    for x in range(7):
        for z in range(7):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            dx, dz = x - cx, z - cz
            ax, az = abs(dx), abs(dz)
            if ax == 3 or az == 3:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")
            elif ax == 0 and az == 0:
                sb.set_block(x, 1, z, "minecraft:ochre_froglight")
            elif ax <= 1 and az <= 1:
                sb.set_block(x, 1, z, "minecraft:gilded_blackstone" if (ax == 1 and az == 1) else "minecraft:spruce_planks")
            else:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks")

            if ax <= 2 and az <= 2:
                for y in range(2, 8):
                    sb.set_block(x, y, z, "minecraft:air")

            sb.set_block(x, 8, z, "minecraft:dark_oak_planks" if (ax <= 1 and az <= 1) else "minecraft:deepslate_bricks")
            sb.set_block(x, 9, z, "minecraft:waxed_cut_copper" if (ax == 3 or az == 3) else "minecraft:polished_deepslate")
            sb.set_block(x, 10, z, "minecraft:waxed_oxidized_cut_copper_slab" if (ax == 3 or az == 3) else "minecraft:deepslate_tiles",
                         {"type": "bottom", "waterlogged": "false"} if (ax == 3 or az == 3) else None)

    for px in (0, 6):
        for pz in (0, 6):
            for y in range(2, 9):
                sb.set_block(px, y, pz, "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks")

    if "north" in open_dirs:
        carve_gallery_arch_slice(sb, cx, 0, 0, carpet_center=False)
        for z in (1, 2):
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for x in range(1, 6):
            for y in range(2, 9):
                if x == cx and y in (3, 4, 5, 6):
                    sb.set_block(x, y, 0, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                elif x in (1, 5) and y in (2, 3, 4, 5):
                    sb.set_block(x, y, 0, "minecraft:deepslate_bricks")
                    place_bookshelf_block(sb, x, y, 1, "south", rng)
                else:
                    sb.set_block(x, y, 0, "minecraft:deepslate_bricks")

    if "south" in open_dirs:
        carve_gallery_arch_slice(sb, cx, 0, 6, carpet_center=False)
        for z in (4, 5):
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_jigsaw(cx, 2, 6, "south_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for x in range(1, 6):
            for y in range(2, 9):
                if x == cx and y in (3, 4, 5, 6):
                    sb.set_block(x, y, 6, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                else:
                    sb.set_block(x, y, 6, "minecraft:deepslate_bricks")

    if "east" in open_dirs:
        _carve_gallery_arch_x(sb, 6, cz, carpet_center=False)
        for x in (4, 5):
            sb.set_block(x, 2, cz, "minecraft:green_carpet")
        sb.set_jigsaw(6, 2, cz, "east_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for z in range(1, 6):
            for y in range(2, 9):
                if z == cz and y in (3, 4, 5, 6):
                    sb.set_block(6, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                else:
                    sb.set_block(6, y, z, "minecraft:deepslate_bricks")

    if "west" in open_dirs:
        _carve_gallery_arch_x(sb, 0, cz, carpet_center=False)
        for x in (1, 2):
            sb.set_block(x, 2, cz, "minecraft:green_carpet")
        sb.set_jigsaw(0, 2, cz, "west_up", name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")
    else:
        for z in range(1, 6):
            for y in range(2, 9):
                if z == cz and y in (3, 4, 5, 6):
                    sb.set_block(0, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                elif z in (1, 5) and y in (2, 3, 4, 5):
                    sb.set_block(0, y, z, "minecraft:deepslate_bricks")
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                else:
                    sb.set_block(0, y, z, "minecraft:deepslate_bricks")

    sb.set_block(cx, 2, cz, "minecraft:green_carpet")
    sb.set_block(cx, 8, cz, "minecraft:gold_block")
    sb.set_block(cx, 7, cz, "minecraft:soul_lantern" if len(open_dirs) == 4 else "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    return sb


def build_gallery_corner_corridor() -> StructureBuilder:
    """7x11x7 Upper Gallery Corner Pavilion (二层书廊转角亭: South <-> East)."""
    sb = _build_gallery_hub_base("corridors/gallery_corner", {"south", "east"}, seed=20261236)
    sb.set_block(1, 2, 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(1, 3, 1, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


SOCKET_HUB_APPROACH_GROUND = "wanderers_library:hub_approach_ground"
SOCKET_HUB_APPROACH_GALLERY = "wanderers_library:hub_approach_gallery"
POOL_HUB_APPROACH_GROUND = "wanderers_library:connections/hub_approach_ground"
POOL_HUB_APPROACH_GALLERY = "wanderers_library:connections/hub_approach_gallery"
POOL_MEDIUM_HUBS = "wanderers_library:hubs/medium_hub"
POOL_SECONDARY_HUB_OR_HALL = "wanderers_library:hubs/secondary_hub_or_hall"


def build_ground_reading_corridor() -> StructureBuilder:
    """9x11x13 Reading Corridor (阅读走廊): towering bookshelves on West, continuous wooden bench & windows on East."""
    sb = StructureBuilder(9, 11, 13, name="corridors/ground_reading_corridor")
    rng = random.Random(20261251)
    cx = 4

    for z in range(13):
        is_end = z in (0, 12)
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=not is_end)
        if is_end:
            sb.set_block(cx - 1, 2, z, "minecraft:green_carpet")
            sb.set_block(cx + 1, 2, z, "minecraft:green_carpet")

    for z in range(1, 12):
        if z in (3, 6, 9):
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_block(1, 1, z, "minecraft:dark_oak_planks")
        sb.set_block(7, 1, z, "minecraft:dark_oak_planks")

        is_rib = z in (4, 8)
        # WEST SIDE (x=1): Continuous double-height library bookshelves!
        for y in range(2, 6):
            if is_rib:
                blk = "minecraft:chiseled_deepslate" if y == 2 else "minecraft:stripped_dark_oak_log"
                sb.set_block(1, y, z, blk, None if y == 2 else {"axis": "y"})
            else:
                place_bookshelf_block(sb, 1, y, z, "east", rng)

        # EAST SIDE (x=7 & x=8): Continuous wooden bench backed by tall emerald stained-glass windows!
        if is_rib:
            # Side table / armrest pedestal breaking the bench neatly into cozy bays
            sb.set_block(7, 2, z, "minecraft:dark_oak_planks")
            sb.set_block(7, 3, z, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
            for y in range(2, 7):
                sb.set_block(8, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:deepslate_bricks")
        else:
            # Continuous bench seat facing West into the corridor!
            sb.set_block(7, 2, z, "minecraft:spruce_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            # Tall emerald & gold stained-glass windows overlooking the mystic void (x=8, y=3..5)
            for y in range(3, 6):
                pane = "minecraft:yellow_stained_glass_pane" if (y == 4 and z in (2, 6, 10)) else "minecraft:green_stained_glass_pane"
                sb.set_block(8, y, z, pane)

        if is_rib:
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 9, z, "minecraft:dark_oak_planks")

        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper")
            sb.set_block(8, 10, z, "minecraft:waxed_oxidized_cut_copper")

    # Rolling ladders on the bookshelf side + potted fern at bench ends
    for y in range(2, 6):
        sb.set_block(2, y, 2, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
        sb.set_block(2, y, 10, "minecraft:ladder", {"facing": "east", "waterlogged": "false"})
    sb.set_block(7, 2, 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(7, 3, 1, "minecraft:potted_fern")
    sb.set_block(7, 2, 11, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(7, 3, 11, "minecraft:potted_azalea_bush")

    sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 12, "south_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    sb.auto_connect()
    return sb


def build_ground_portal_hall() -> StructureBuilder:
    """9x11x19 Hall of Ways / Portal Corridor (传送门厅):
    4 staggered unlit obsidian/crying-obsidian portals (2 West, 2 East) separated by bookshelves,
    strictly guaranteeing NO two portals ever face each other across the corridor.
    """
    sb = StructureBuilder(9, 11, 19, name="corridors/ground_portal_hall")
    rng = random.Random(20261255)
    cx = 4

    for z in range(19):
        is_end = z in (0, 18)
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=not is_end)
        if is_end:
            sb.set_block(cx - 1, 2, z, "minecraft:green_carpet")
            sb.set_block(cx + 1, 2, z, "minecraft:green_carpet")

    # Floor arcane lighting, vaulted ceiling & outer masonry backing
    for z in range(1, 18):
        if z in (3, 7, 11, 15):
            sb.set_block(cx, 1, z, "minecraft:verdant_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 9, z, "minecraft:deepslate_tiles")
        for y in range(2, 7):
            sb.set_block(0, y, z, "minecraft:deepslate_bricks")
            sb.set_block(8, y, z, "minecraft:deepslate_bricks")
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper")
            sb.set_block(8, 10, z, "minecraft:waxed_oxidized_cut_copper")

    def _place_portal_frame(x_portal: int, z0: int, crying_coords: set[tuple[int, int]], shelf_facing: str, side_tag: str) -> None:
        """Place a 4-wide x 5-tall Ways portal built of INTERLEAVED chiseled_bookshelf & obsidian/crying_obsidian,
        and embed a `wl_way_slot` marker at its lower-center opening so entering players can activate it!
        """
        def _put_frame_block(dz: int, y: int) -> None:
            # Interleave chiseled_bookshelf (book-filled) and obsidian/crying_obsidian in a crisp checkerboard
            if (dz + y) % 2 == 0:
                slots = {f"slot_{i}_occupied": ("true" if (i + dz + y) % 3 != 0 else "false") for i in range(6)}
                slots["slot_0_occupied"] = "true"
                slots["slot_3_occupied"] = "true"
                sb.set_block(x_portal, y, z0 + dz, "minecraft:chiseled_bookshelf", {"facing": shelf_facing, **slots})
            else:
                blk = "minecraft:crying_obsidian" if (dz, y) in crying_coords else "minecraft:obsidian"
                sb.set_block(x_portal, y, z0 + dz, blk)

        for dz in range(4):
            for y in (1, 5):
                _put_frame_block(dz, y)
        for y in range(2, 5):
            for dz in (0, 3):
                _put_frame_block(dz, y)
            sb.set_block(x_portal, y, z0 + 1, "minecraft:air")
            sb.set_block(x_portal, y, z0 + 2, "minecraft:air")

        # Embed marker at the lower-North inner cell of the 2x3 portal opening (z0 + 1, y = 2)
        sb.add_entity(
            x_portal + 0.5,
            2.0,
            z0 + 1.5,
            (x_portal, 2, z0 + 1),
            Compound({
                "id": String("minecraft:marker"),
                "Tags": List(TAG_STRING, [String("wl_way_slot"), String(side_tag)]),
            }),
        )

    def _place_bookshelf_bay(x_shelf: int, z_start: int, z_end: int, face_dir: str) -> None:
        """Fill a floor-to-ceiling bookshelf bay between/opposite portals."""
        for z in range(z_start, z_end + 1):
            sb.set_block(x_shelf, 1, z, "minecraft:dark_oak_planks")
            for y in range(2, 6):
                place_bookshelf_block(sb, x_shelf, y, z, face_dir, rng)

    # STRICT STAGGERED LAYOUT (zero face-to-face portals, bookshelves between every pair):
    # West (x=1): Portal W1 [1..4] | Bookshelves [5..8] | Portal W2 [9..12] | Bookshelves [13..17]
    # East (x=7): Bookshelves [1..4] | Portal E1 [5..8] | Bookshelves [9..12] | Portal E2 [13..16] | Pillar [17]
    _place_portal_frame(1, 1, {(0, 5), (3, 3)}, "east", "wl_side_west")
    _place_bookshelf_bay(1, 5, 8, "east")
    _place_portal_frame(1, 9, {(0, 2), (1, 5), (3, 4)}, "east", "wl_side_west")
    _place_bookshelf_bay(1, 13, 17, "east")

    _place_bookshelf_bay(7, 1, 4, "west")
    _place_portal_frame(7, 5, {(0, 4), (2, 5), (3, 1)}, "west", "wl_side_east")
    _place_bookshelf_bay(7, 9, 12, "west")
    _place_portal_frame(7, 13, {(0, 1), (0, 5), (3, 2), (2, 5)}, "west", "wl_side_east")
    for y in range(2, 6):
        sb.set_block(7, y, 17, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:stripped_dark_oak_log",
                     None if y in (2, 5) else {"axis": "y"})

    # Cozy study lectern & candles tucked into bookshelf bays (never obstructing portals)
    sb.set_block(2, 2, 15, "minecraft:lectern", {"facing": "east", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "门径走廊登记册",
        "司门官",
        [
            "本廊东西错落安放四座异界门径（未启封状态），彼此以典籍书墙相隔，避免相邻门径的维度余波互相干扰。\n\n部分古老门框已渗出哭泣黑曜石的微光，请勿擅自点燃。",
        ],
    ))
    sb.set_block(6, 2, 2, "minecraft:dark_oak_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(6, 3, 2, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(2, 2, 6, "minecraft:dark_oak_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(2, 3, 6, "minecraft:potted_fern")

    sb.set_jigsaw(cx, 2, 0, "north_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 18, "south_up", name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
    sb.auto_connect()
    return sb


def build_ground_hub_link() -> StructureBuilder:
    """9x11x11 Dedicated Inter-Hub Corridor linking Medium Hub -> another Medium Hub OR Secondary Hall."""
    sb = StructureBuilder(9, 11, 11, name="corridors/ground_hub_link")
    rng = random.Random(20261252)
    cx = 4

    for z in range(11):
        is_end = z in (0, 10)
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=not is_end)
        if is_end:
            sb.set_block(cx - 1, 2, z, "minecraft:green_carpet")
            sb.set_block(cx + 1, 2, z, "minecraft:green_carpet")

    for z in range(1, 10):
        if z in (3, 5, 7):
            sb.set_block(cx, 1, z, "minecraft:verdant_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_block(1, 1, z, "minecraft:gilded_blackstone" if z in (3, 7) else "minecraft:polished_deepslate")
        sb.set_block(7, 1, z, "minecraft:gilded_blackstone" if z in (3, 7) else "minecraft:polished_deepslate")

        is_rib = z in (3, 7)
        for y in range(2, 6):
            if is_rib:
                blk = "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:polished_deepslate"
                sb.set_block(1, y, z, blk)
                sb.set_block(7, y, z, blk)
            elif z == 5:
                # Ornate stained glass grand gallery window in the center of the inter-hub link
                pane = "minecraft:yellow_stained_glass_pane" if y == 4 else "minecraft:cyan_stained_glass_pane"
                sb.set_block(0, y, z, pane)
                sb.set_block(8, y, z, pane)
            else:
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 7, y, z, "west", rng)

        if is_rib:
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 9, z, "minecraft:dark_oak_planks")
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_cut_copper")
            sb.set_block(8, 10, z, "minecraft:waxed_cut_copper")

    # South entry docks to Medium Hub's `hub_chain_out`; North exit spawns either a chained Medium Hub OR Secondary Grand Reading Room!
    sb.set_jigsaw(cx, 2, 10, "south_up", name=SOCKET_GROUND_LARGE, target="minecraft:empty", pool="minecraft:empty", final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 0, "north_up", name="wanderers_library:hub_link_exit_only", target=SOCKET_GROUND_LARGE, pool=POOL_SECONDARY_HUB_OR_HALL, final_state="minecraft:air", joint="aligned")
    sb.auto_connect()
    return sb


def build_ground_hub_bridge() -> StructureBuilder:
    """9x11x11 Dedicated Hub-Approach Ground Bridge linking Grand Reading Room to 1 Medium Hub."""
    sb = StructureBuilder(9, 11, 11, name="corridors/ground_hub_bridge")
    rng = random.Random(20261238)
    cx = 4

    for z in range(11):
        is_end = z in (0, 10)
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=not is_end)
        if is_end:
            sb.set_block(cx - 1, 2, z, "minecraft:green_carpet")
            sb.set_block(cx + 1, 2, z, "minecraft:green_carpet")

    for z in range(1, 10):
        if z in (3, 5, 7):
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_block(1, 1, z, "minecraft:dark_oak_planks")
        sb.set_block(7, 1, z, "minecraft:dark_oak_planks")
        is_rib = z in (3, 7)
        for y in range(2, 6):
            if is_rib:
                blk = "minecraft:chiseled_deepslate" if y == 2 else "minecraft:stripped_dark_oak_log"
                sb.set_block(1, y, z, blk, None if y == 2 else {"axis": "y"})
                sb.set_block(7, y, z, blk, None if y == 2 else {"axis": "y"})
            else:
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 7, y, z, "west", rng)
        if is_rib:
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for dx in (-1, 0, 1):
                sb.set_block(cx + dx, 9, z, "minecraft:dark_oak_planks")
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper")
            sb.set_block(8, 10, z, "minecraft:waxed_oxidized_cut_copper")

    # South entry matches standard `hall_arch_large` so the bridge always orients outward and fallback caps work;
    # North exit uses distinct self-name `hub_exit_only` (won't dock backwards) and targets `hall_arch_large` in `hubs/medium_hub`!
    sb.set_jigsaw(cx, 2, 10, "south_up", name=SOCKET_GROUND_LARGE, target="minecraft:empty", pool="minecraft:empty", final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(cx, 2, 0, "north_up", name="wanderers_library:hub_exit_only", target=SOCKET_GROUND_LARGE, pool=POOL_MEDIUM_HUBS, final_state="minecraft:air", joint="aligned")
    sb.auto_connect()
    return sb


def build_gallery_hub_bridge() -> StructureBuilder:
    """7x11x11 Dedicated Upper Gallery Bridge (open far end) matching ground_hub_bridge length."""
    sb = StructureBuilder(7, 11, 11, name="corridors/gallery_hub_bridge")
    rng = random.Random(20261239)
    cx = 3

    for z in range(11):
        carve_gallery_arch_slice(sb, cx, 0, z, carpet_center=(z != 10))

    for z in range(1, 10):
        if z in (3, 5, 7):
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        if z in (3, 7):
            for x_side in (0, 6):
                for y in range(3, 7):
                    sb.set_block(x_side, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                sb.set_block(x_side, 2, z, "minecraft:polished_deepslate")
        elif z == 5:
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for y in range(2, 6):
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 5, y, z, "west", rng)
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            sb.set_block(6, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})

    # South entry docks to Grand Reading Room's gallery_arch_medium; North far end is intentionally open (no Jigsaw)
    # so it seamlessly meets the Medium Hub's South Gallery archway without blocking hub placement!
    sb.set_jigsaw(cx, 2, 10, "south_up", name=SOCKET_GALLERY_MEDIUM, target="minecraft:empty", pool="minecraft:empty", final_state="minecraft:air", joint="aligned")
    sb.auto_connect()
    return sb


def build_gallery_crossroad_corridor() -> StructureBuilder:
    """7x11x7 Upper Gallery 4-Way Crossroad Pavilion (二层书廊十字悬空亭)."""
    sb = _build_gallery_hub_base("corridors/gallery_crossroad", {"north", "south", "east", "west"}, seed=20261237)
    sb.auto_connect()
    return sb
