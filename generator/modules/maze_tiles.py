"""Independent Split-Level Maze Tiles (Floor 1 & Floor 2) + Pre-Baked Room Cores, Arms & Caps (MC 1.20.1).

EVERY template built here is pre-rotated in Python so `stamp_tile.mcfunction` places ALL
structures with `~ ~ ~ none none` — mathematically guaranteeing ZERO rotation-pivot shifts!

Bitmask convention for 4-way edge connectivity (shared deterministically between neighbors):
  N = 1 (z=0 edge)
  E = 2 (x=46 edge)
  S = 4 (z=46 edge)
  W = 8 (x=0 edge)
Floor 1 (`Y=0..10`) and Floor 2 (`Y=11..21`) evaluate INDEPENDENT edge bitmasks `m1`, `m2` (1..15)
creating true non-Euclidean split-level skybridges crossing above winding lower-level corridors!
"""

from __future__ import annotations

import random

from ..structure import StructureBuilder, make_written_book_nbt
from .arch_caps import (
    build_gallery_arch_alcove_cap,
    build_ground_arch_bookshelf_cap,
    build_ground_arch_window_cap,
    carve_gallery_arch_slice,
    carve_ground_arch_slice,
    place_bookshelf_block,
)
from .corridors import (
    build_gallery_corner_corridor,
    build_gallery_crossroad_corridor,
    build_ground_corner_corridor,
    build_ground_crossroad_corridor,
    build_ground_portal_hall,
    build_ground_reading_corridor,
    build_ground_straight_corridor,
    build_ground_tjunction_corridor,
)
from .grand_reading_room import build_grand_reading_room
from .macro_tiles import TILE_SIZE, build_gallery_arm, build_ground_arm
from .medium_hubs import (
    build_escher_inverted_vault,
    build_reading_atrium,
    build_spiral_stair_atrium,
    build_suspension_bridge_chasm,
)
from .normal_hubs_extra import (
    build_bookshop_salon,
    build_cartography_orrery,
    build_library_reception,
    build_scriptorium_bindery,
    build_tea_room_lounge,
)


def _build_f1_center_hub(mask: int, rng: random.Random) -> StructureBuilder:
    """Build the 9x11x9 central Ground Floor (Y=0..10) junction matching bitmask (N=1,E=2,S=4,W=8)."""
    sb = StructureBuilder(9, 11, 9, name=f"_tmp_f1c_{mask}")
    has_n, has_e, has_s, has_w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    deg = int(has_n) + int(has_e) + int(has_s) + int(has_w)

    if deg == 4:
        sb.paste_from(build_ground_crossroad_corridor(), 0, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
        return sb

    # Solid 9x11x9 deepslate shell + dark oak ceiling
    for x in range(9):
        for z in range(9):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            sb.set_block(x, 1, z, "minecraft:polished_deepslate")
            sb.set_block(x, 9, z, "minecraft:dark_oak_planks")
            sb.set_block(x, 10, z, "minecraft:deepslate_bricks")
            if x in (0, 8) or z in (0, 8):
                for y in range(2, 9):
                    blk = "minecraft:chiseled_deepslate" if (x in (0, 8) and z in (0, 8) and y in (2, 5, 8)) else "minecraft:deepslate_bricks"
                    sb.set_block(x, y, z, blk)
            else:
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:air")

    # Starlit center floor inlay + carpet
    sb.set_block(4, 1, 4, "minecraft:ochre_froglight")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(4 + dx, 2, 4 + dz, "minecraft:green_carpet")

    # Open arches on active cardinal faces; stained glass windows or bookshelves on closed faces!
    def _carve_open(d_rot: int) -> None:
        sl = StructureBuilder(9, 11, 2, name="_tmp_sl")
        for zz in (0, 1):
            carve_ground_arch_slice(sl, 4, 0, zz, carpet_center=True)
        if d_rot == 0:  # North (z=0..1)
            sb.paste_from(sl, 0, 0, 0, rot_cw=0)
        elif d_rot == 2:  # South (z=7..8)
            sb.paste_from(sl, 0, 0, 7, rot_cw=2)
        elif d_rot == 1:  # East (x=7..8)
            sb.paste_from(sl, 7, 0, 0, rot_cw=1)
        elif d_rot == 3:  # West (x=0..1)
            sb.paste_from(sl, 0, 0, 0, rot_cw=3)

    def _decorate_closed_wall(side: str, is_window: bool) -> None:
        if side == "n":
            for x in range(2, 7):
                if is_window:
                    for y in range(3, 7):
                        sb.set_block(x, y, 0, "minecraft:yellow_stained_glass" if (x == 4 and y in (4, 5)) else "minecraft:green_stained_glass")
                    sb.set_block(x, 2, 1, "minecraft:dark_oak_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                else:
                    for y in range(2, 6):
                        place_bookshelf_block(sb, x, y, 1, "south", rng)
        elif side == "s":
            for x in range(2, 7):
                if is_window:
                    for y in range(3, 7):
                        sb.set_block(x, y, 8, "minecraft:yellow_stained_glass" if (x == 4 and y in (4, 5)) else "minecraft:green_stained_glass")
                    sb.set_block(x, 2, 7, "minecraft:dark_oak_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                else:
                    for y in range(2, 6):
                        place_bookshelf_block(sb, x, y, 7, "north", rng)
        elif side == "w":
            for z in range(2, 7):
                if is_window:
                    for y in range(3, 7):
                        sb.set_block(0, y, z, "minecraft:yellow_stained_glass" if (z == 4 and y in (4, 5)) else "minecraft:green_stained_glass")
                    sb.set_block(1, 2, z, "minecraft:dark_oak_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                else:
                    for y in range(2, 6):
                        place_bookshelf_block(sb, 1, y, z, "east", rng)
        elif side == "e":
            for z in range(2, 7):
                if is_window:
                    for y in range(3, 7):
                        sb.set_block(8, y, z, "minecraft:yellow_stained_glass" if (z == 4 and y in (4, 5)) else "minecraft:green_stained_glass")
                    sb.set_block(7, 2, z, "minecraft:dark_oak_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                else:
                    for y in range(2, 6):
                        place_bookshelf_block(sb, 7, y, z, "west", rng)

    if has_n:
        _carve_open(0)
    else:
        _decorate_closed_wall("n", is_window=(deg != 3))
    if has_e:
        _carve_open(1)
    else:
        _decorate_closed_wall("e", is_window=(deg == 1 or deg == 2))
    if has_s:
        _carve_open(2)
    else:
        _decorate_closed_wall("s", is_window=(deg == 1 or deg == 2))
    if has_w:
        _carve_open(3)
    else:
        _decorate_closed_wall("w", is_window=(deg == 1))

    # For Dead-End Sanctuaries (deg == 1): install a vertical dark-oak ladder pillar right at center!
    # Connects cleanly through `maze/stair_hatch` up into Floor 2's independent aerial skybridge!
    if deg == 1:
        for y in range(1, 11):
            sb.set_block(4, y, 3, "minecraft:stripped_dark_oak_log", {"axis": "y"})
        for y in range(2, 11):
            sb.set_block(4, y, 4, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
        # Cozy lore lectern beside the sanctuary climb
        lore_nbt = make_written_book_nbt(
            "秘阁拾阶录",
            "司书手记",
            [
                "凡行至书廊尽头者，莫叹无路。\n\n循中柱木梯直上，可通二层空中长桥，另辟幽径。",
                "图书馆之上下二层各自蜿蜒，彼此交错却永不断绝。",
            ],
        )
        sb.set_block(2, 2, 4, "minecraft:lectern", {"facing": "east", "has_book": "true", "powered": "false"}, nbt=lore_nbt)
        sb.set_block(6, 2, 4, "minecraft:potted_flowering_azalea_bush")
    else:
        # Hanging chandelier lantern in center of L-turn / T-junction
        sb.set_block(4, 8, 4, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        sb.set_block(4, 7, 4, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def _build_f1_maze_tile(mask: int) -> StructureBuilder:
    """Build a 47x11x47 Ground Floor (Y=0..10) Maze Tile for bitmask 1..15 (N=1,E=2,S=4,W=8)."""
    tile = StructureBuilder(TILE_SIZE, 11, TILE_SIZE, name=f"maze/f1_m{mask:02d}")
    rng = random.Random(8100 + mask)

    center = _build_f1_center_hub(mask, rng)
    tile.paste_from(center, 19, 0, 19, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    reading = build_ground_reading_corridor()
    straight = build_ground_straight_corridor()
    stub = build_ground_arm(6, seed=8200 + mask)

    # Open arms reach flush to 0 and 46 (13-block Reading/Stacks + 6-block connector = 19 blocks each!)
    if mask & 1:  # North (z=0..18)
        tile.paste_from(reading, 19, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
        tile.paste_from(stub, 19, 0, 13, rot_cw=0)
    if mask & 4:  # South (z=28..46)
        tile.paste_from(stub, 19, 0, 28, rot_cw=2)
        tile.paste_from(reading, 19, 0, 34, rot_cw=2, replace_jigsaw_with="minecraft:green_carpet")
    if mask & 8:  # West (x=0..18)
        tile.paste_from(straight, 0, 0, 19, rot_cw=3, replace_jigsaw_with="minecraft:green_carpet")
        tile.paste_from(stub, 13, 0, 19, rot_cw=3)
    if mask & 2:  # East (x=28..46)
        tile.paste_from(stub, 28, 0, 19, rot_cw=1)
        tile.paste_from(straight, 34, 0, 19, rot_cw=1, replace_jigsaw_with="minecraft:green_carpet")

    tile.auto_connect()
    return tile


def _build_f1_sbend_ns() -> StructureBuilder:
    """47x11x47 Winding S-Bend Ground Corridor (N=1 | S=4, shifts 7 blocks West to x_c=16!).

    Strictly stays inside x in [12..27], preserving full 12x12 corner clearance for courtyards!
    Entering from North you MUST turn West, walk past tall stained glass overlooking the garden,
    then turn East and South to exit cleanly at x=23, z=46!
    """
    tile = StructureBuilder(TILE_SIZE, 11, TILE_SIZE, name="maze/f1_m05_s")
    rng = random.Random(8401)

    # Helper to draw a solid-walled horizontal X-corridor or Z-corridor box cleanly
    # First stamp the 4 clean corridor segments:
    # 1) North straight (x=19..27, z=0..10)
    # 2) North-West jog (x=12..27, z=10..18) -> centerline z=14
    # 3) Shifted West gallery (x=12..20, z=10..36) -> centerline x=16
    # 4) South-East jog (x=12..27, z=28..36) -> centerline z=32
    # 5) South straight (x=19..27, z=36..46)
    boxes = [
        (19, 27, 0, 11),
        (12, 27, 10, 18),
        (12, 20, 10, 36),
        (12, 27, 28, 36),
        (19, 27, 35, 46),
    ]

    def in_any_box(x: int, z: int) -> bool:
        return any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in boxes)

    def in_any_interior(x: int, z: int) -> bool:
        return any((x0 + 1) <= x <= (x1 - 1) and (z0 + 1) <= z <= (z1 - 1) for x0, x1, z0, z1 in boxes)

    # Pass 1: Shell, floor, ceiling, roof eaves
    for x in range(12, 28):
        for z in range(TILE_SIZE):
            if not in_any_box(x, z):
                continue
            tile.set_block(x, 0, z, "minecraft:deepslate_bricks")
            tile.set_block(x, 1, z, "minecraft:polished_deepslate")
            tile.set_block(x, 9, z, "minecraft:dark_oak_planks")
            tile.set_block(x, 10, z, "minecraft:deepslate_bricks")
            if in_any_interior(x, z):
                for y in range(2, 9):
                    tile.set_block(x, y, z, "minecraft:air")
            else:
                for y in range(2, 9):
                    tile.set_block(x, y, z, "minecraft:deepslate_bricks")
                if (x + z) % 2 == 0:
                    tile.set_block(x, 10, z, "minecraft:waxed_oxidized_cut_copper")

    # Pass 2: Carve exact flush North (z=0..1) and South (z=45..46) arch thresholds centered at x=23!
    for z in (0, 1, 45, 46):
        carve_ground_arch_slice(tile, 23, 0, z, carpet_center=True)

    # Pass 3: Continuous green carpet runner tracing the exact S-bend centerline!
    carpet_path: list[tuple[int, int]] = []
    carpet_path += [(23, z) for z in range(0, 15)]
    carpet_path += [(x, 14) for x in range(16, 24)]
    carpet_path += [(16, z) for z in range(14, 33)]
    carpet_path += [(x, 32) for x in range(16, 24)]
    carpet_path += [(23, z) for z in range(32, 47)]
    for idx, (cx, cz) in enumerate(carpet_path):
        if idx % 4 == 0:
            tile.set_block(cx, 1, cz, "minecraft:ochre_froglight")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if abs(dx) + abs(dz) <= 1 and in_any_interior(cx + dx, cz + dz):
                    tile.set_block(cx + dx, 2, cz + dz, "minecraft:green_carpet")

    # Pass 4: Tall stained-glass viewing windows on West wall (x=12, z=19..27) overlooking the botanical courtyard
    # and on the East chicane bend wall (x=27, z=12..16 & 30..34), plus bookshelves along inner gallery walls!
    for z in range(19, 28):
        if z in (20, 21, 22, 24, 25, 26):
            for y in range(3, 7):
                tile.set_block(12, y, z, "minecraft:yellow_stained_glass" if (z in (21, 25) and y == 5) else "minecraft:green_stained_glass")
            tile.set_block(13, 2, z, "minecraft:dark_oak_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        else:
            for y in range(2, 7):
                tile.set_block(13, y, z, "minecraft:stripped_dark_oak_log", {"axis": "y"})
        # East interior wall of shifted gallery (x=19, z=19..27): floor-to-ceiling bookshelves!
        for y in range(2, 6):
            place_bookshelf_block(tile, 19, y, z, "west", rng)

    # Bookshelves in North & South straight entry runs (x=20 & x=26)
    for z in (3, 4, 5, 7, 8, 38, 39, 41, 42, 43):
        for y in range(2, 6):
            place_bookshelf_block(tile, 20, y, z, "east", rng)
            place_bookshelf_block(tile, 26, y, z, "west", rng)

    # Corner stained-glass windows at the 2 chicane turns so you see glowing windows straight ahead before turning!
    for x in (21, 22, 23, 24, 25):
        for y in range(3, 7):
            tile.set_block(x, y, 18, "minecraft:yellow_stained_glass" if (x == 23 and y == 5) else "minecraft:green_stained_glass")
            tile.set_block(x, y, 28, "minecraft:yellow_stained_glass" if (x == 23 and y == 5) else "minecraft:green_stained_glass")

    # Hanging lanterns along the S-bend ceiling (strictly hung from solid dark_oak_planks at Y=9!)
    for lx, lz in ((23, 6), (23, 14), (16, 14), (16, 23), (16, 32), (23, 32), (23, 40)):
        tile.set_block(lx, 8, lz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        tile.set_block(lx, 7, lz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    tile.auto_connect()
    return tile


def _build_f2_center_hub(mask: int, rng: random.Random) -> StructureBuilder:
    """Build the 7x11x7 central Upper Gallery (local Y=0..10, world Y=75..85) pavilion for bitmask 1..15."""
    sb = StructureBuilder(7, 11, 7, name=f"_tmp_f2c_{mask}")
    has_n, has_e, has_s, has_w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
    deg = int(has_n) + int(has_e) + int(has_s) + int(has_w)

    if deg == 4:
        sb.paste_from(build_gallery_crossroad_corridor(), 0, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
        return sb

    for x in range(7):
        for z in range(7):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            sb.set_block(x, 1, z, "minecraft:dark_oak_planks")
            sb.set_block(x, 9, z, "minecraft:deepslate_bricks")
            sb.set_block(x, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            if x in (0, 6) or z in (0, 6):
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:deepslate_bricks")
            else:
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:air")

    sb.set_block(3, 1, 3, "minecraft:ochre_froglight")
    sb.set_block(3, 2, 3, "minecraft:green_carpet")

    def _carve_open(d_rot: int) -> None:
        sl = StructureBuilder(7, 11, 2, name="_tmp_gsl")
        for zz in (0, 1):
            carve_gallery_arch_slice(sl, 3, 0, zz, carpet_center=True)
        if d_rot == 0:
            sb.paste_from(sl, 0, 0, 0, rot_cw=0)
        elif d_rot == 2:
            sb.paste_from(sl, 0, 0, 5, rot_cw=2)
        elif d_rot == 1:
            sb.paste_from(sl, 5, 0, 0, rot_cw=1)
        elif d_rot == 3:
            sb.paste_from(sl, 0, 0, 0, rot_cw=3)

    def _glass_wall(side: str) -> None:
        for i in range(2, 5):
            for y in range(3, 7):
                pane = "minecraft:yellow_stained_glass_pane" if (i == 3 and y == 5) else "minecraft:green_stained_glass_pane"
                if side == "n":
                    sb.set_block(i, y, 0, pane)
                elif side == "s":
                    sb.set_block(i, y, 6, pane)
                elif side == "w":
                    sb.set_block(0, y, i, pane)
                elif side == "e":
                    sb.set_block(6, y, i, pane)

    if has_n:
        _carve_open(0)
    else:
        _glass_wall("n")
    if has_e:
        _carve_open(1)
    else:
        _glass_wall("e")
    if has_s:
        _carve_open(2)
    else:
        _glass_wall("s")
    if has_w:
        _carve_open(3)
    else:
        _glass_wall("w")

    sb.set_block(3, 8, 3, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(3, 7, 3, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def _build_f2_maze_tile(mask: int) -> StructureBuilder:
    """Build a 47x11x47 Upper Gallery Skybridge (stamped at Y=75 = base+11) for bitmask 1..15."""
    tile = StructureBuilder(TILE_SIZE, 11, TILE_SIZE, name=f"maze/f2_m{mask:02d}")
    rng = random.Random(8600 + mask)

    center = _build_f2_center_hub(mask, rng)
    tile.paste_from(center, 20, 0, 20, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    arm = build_gallery_arm(20, seed=8700 + mask)
    if mask & 1:  # North (z=0..19)
        tile.paste_from(arm, 20, 0, 0, rot_cw=0)
    if mask & 4:  # South (z=27..46)
        tile.paste_from(arm, 20, 0, 27, rot_cw=2)
    if mask & 8:  # West (x=0..19)
        tile.paste_from(arm, 0, 0, 20, rot_cw=3)
    if mask & 2:  # East (x=27..46)
        tile.paste_from(arm, 27, 0, 20, rot_cw=1)

    tile.auto_connect()
    return tile


def _build_f2_sbend_ns() -> StructureBuilder:
    """47x11x47 Aerial S-Bend Skybridge (N=1 | S=4, swings 7 blocks EAST to x_c=30!).

    Interlocks like a floating Escher helix above Floor 1's West-swinging S-bend,
    strictly staying inside x in [20..33] -> 100% clear of all 12x12 courtyard corners!
    """
    tile = StructureBuilder(TILE_SIZE, 11, TILE_SIZE, name="maze/f2_m05_s")
    rng = random.Random(8801)
    boxes = [
        (20, 26, 0, 12),
        (20, 33, 11, 17),
        (27, 33, 11, 35),
        (20, 33, 29, 35),
        (20, 26, 34, 46),
    ]

    def in_any_box(x: int, z: int) -> bool:
        return any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in boxes)

    def in_any_interior(x: int, z: int) -> bool:
        return any((x0 + 1) <= x <= (x1 - 1) and (z0 + 1) <= z <= (z1 - 1) for x0, x1, z0, z1 in boxes)

    for x in range(20, 34):
        for z in range(TILE_SIZE):
            if not in_any_box(x, z):
                continue
            tile.set_block(x, 0, z, "minecraft:deepslate_bricks")
            tile.set_block(x, 1, z, "minecraft:dark_oak_planks")
            tile.set_block(x, 9, z, "minecraft:deepslate_bricks")
            tile.set_block(x, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            if in_any_interior(x, z):
                for y in range(2, 9):
                    tile.set_block(x, y, z, "minecraft:air")
            else:
                for y in range(2, 9):
                    tile.set_block(x, y, z, "minecraft:deepslate_bricks")

    for z in (0, 1, 45, 46):
        carve_gallery_arch_slice(tile, 23, 0, z, carpet_center=True)

    carpet_path: list[tuple[int, int]] = []
    carpet_path += [(23, z) for z in range(0, 15)]
    carpet_path += [(x, 14) for x in range(23, 31)]
    carpet_path += [(30, z) for z in range(14, 33)]
    carpet_path += [(x, 32) for x in range(23, 31)]
    carpet_path += [(23, z) for z in range(32, 47)]
    for idx, (cx, cz) in enumerate(carpet_path):
        if idx % 4 == 1:
            tile.set_block(cx, 1, cz, "minecraft:ochre_froglight")
        tile.set_block(cx, 2, cz, "minecraft:green_carpet")

    # Tall panoramic emerald-and-gold glass windows along the aerial skybridge overlooking the gardens below!
    for z in range(19, 28):
        if z % 2 == 0:
            for y in range(3, 7):
                tile.set_block(33, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                tile.set_block(27, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
        else:
            for y in range(2, 6):
                place_bookshelf_block(tile, 28, y, z, "east", rng)

    for lx, lz in ((23, 6), (23, 14), (30, 14), (30, 23), (30, 32), (23, 32), (23, 40)):
        tile.set_block(lx, 8, lz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        tile.set_block(lx, 7, lz, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    tile.auto_connect()
    return tile


def _build_stair_hatch() -> StructureBuilder:
    """3x5x3 Vertical Ladder Hatch stamped at (~22, ~11, ~22) linking Floor-1 Dead-End Sanctuary into Floor 2!"""
    sb = StructureBuilder(3, 5, 3, name="maze/stair_hatch")
    # Solid dark-oak pillar at (1, 0..2, 0) backing the continuous ladder at (1, 0..1, 1)!
    for y in range(0, 3):
        sb.set_block(1, y, 0, "minecraft:stripped_dark_oak_log", {"axis": "y"})
    sb.set_block(1, 3, 0, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    # Clear vertical climb chute at (1, 0..3, 1) with ladders through Floor 2 deck (y=0..1 -> world 75..76)
    sb.set_block(1, 0, 1, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    sb.set_block(1, 1, 1, "minecraft:ladder", {"facing": "south", "waterlogged": "false"})
    sb.set_block(1, 2, 1, "minecraft:air")
    sb.set_block(1, 3, 1, "minecraft:air")
    # Safety dark-oak fences on East & West flanks on Floor 2 deck (y=2 = world Y=77)
    sb.set_block(0, 0, 1, "minecraft:deepslate_bricks")
    sb.set_block(2, 0, 1, "minecraft:deepslate_bricks")
    sb.set_block(0, 1, 1, "minecraft:dark_oak_planks")
    sb.set_block(2, 1, 1, "minecraft:dark_oak_planks")
    sb.set_block(0, 2, 1, "minecraft:dark_oak_fence")
    sb.set_block(2, 2, 1, "minecraft:dark_oak_fence")
    sb.auto_connect()
    return sb


def build_all_maze_and_room_parts() -> dict[str, StructureBuilder]:
    """Build all Room Cores, Pre-Baked Cardinal Arms/Caps, and Independent Floor-1/Floor-2 Maze Tiles."""
    out: dict[str, StructureBuilder] = {}

    # 1. Room Cores (jigsaws replaced by green_carpet so open arms or caps snap seamlessly!)
    out["rooms/grand_hall_core"] = build_grand_reading_room(secondary=True).rotated_copy(0, "rooms/grand_hall_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/spiral_hub_core"] = build_spiral_stair_atrium().rotated_copy(0, "rooms/spiral_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/bridge_hub_core"] = build_suspension_bridge_chasm().rotated_copy(0, "rooms/bridge_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/escher_hub_core"] = build_escher_inverted_vault().rotated_copy(0, "rooms/escher_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/reading_hub_core"] = build_reading_atrium().rotated_copy(0, "rooms/reading_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/reception_hub_core"] = build_library_reception().rotated_copy(0, "rooms/reception_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/scriptorium_hub_core"] = build_scriptorium_bindery().rotated_copy(0, "rooms/scriptorium_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/orrery_hub_core"] = build_cartography_orrery().rotated_copy(0, "rooms/orrery_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/tea_hub_core"] = build_tea_room_lounge().rotated_copy(0, "rooms/tea_hub_core", replace_jigsaw_with="minecraft:green_carpet")
    out["rooms/salon_hub_core"] = build_bookshop_salon().rotated_copy(0, "rooms/salon_hub_core", replace_jigsaw_with="minecraft:green_carpet")

    pn_core = StructureBuilder(9, 22, 9, name="rooms/portal_nexus_core")
    pn_core.paste_from(build_ground_crossroad_corridor(), 0, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    pn_core.paste_from(build_gallery_crossroad_corridor(), 1, 11, 1, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    pn_core.auto_connect()
    out["rooms/portal_nexus_core"] = pn_core

    # 2. Pre-Baked Cardinal Arms (all stamped `none none`!)
    g6 = build_ground_arm(6, seed=7001)
    u6 = build_gallery_arm(6, seed=7002)
    g13_s = build_ground_straight_corridor()
    g13_r = build_ground_reading_corridor()
    u13 = build_gallery_arm(13, seed=7105)
    u20 = build_gallery_arm(20, seed=7205)

    for d_name, rot in (("n", 0), ("e", 1), ("s", 2), ("w", 3)):
        out[f"arms/g6_{d_name}"] = g6.rotated_copy(rot, f"arms/g6_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        out[f"arms/u6_{d_name}"] = u6.rotated_copy(rot, f"arms/u6_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        g13_src = g13_r if d_name in ("e", "w") else g13_s
        out[f"arms/g13_{d_name}"] = g13_src.rotated_copy(rot, f"arms/g13_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        out[f"arms/u13_{d_name}"] = u13.rotated_copy(rot, f"arms/u13_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        out[f"arms/u20_{d_name}"] = u20.rotated_copy(rot, f"arms/u20_{d_name}", replace_jigsaw_with="minecraft:green_carpet")

    # Portal Nexus 19-block Ground Arms (N/S keep exact 4+4=8 `wl_way_slot` markers with `wl_side_west`/`wl_side_east`!)
    portal_hall = build_ground_portal_hall()
    out["arms/g19_portal_n"] = portal_hall.rotated_copy(0, "arms/g19_portal_n", replace_jigsaw_with="minecraft:green_carpet")
    out["arms/g19_portal_s"] = portal_hall.rotated_copy(0, "arms/g19_portal_s", replace_jigsaw_with="minecraft:green_carpet")

    g19_read_w = StructureBuilder(19, 11, 9, name="arms/g19_read_w")
    g19_read_w.paste_from(g13_r, 0, 0, 0, rot_cw=3, replace_jigsaw_with="minecraft:green_carpet")
    g19_read_w.paste_from(g6, 13, 0, 0, rot_cw=3)
    g19_read_w.auto_connect()
    out["arms/g19_read_w"] = g19_read_w

    g19_read_e = StructureBuilder(19, 11, 9, name="arms/g19_read_e")
    g19_read_e.paste_from(g6, 0, 0, 0, rot_cw=1)
    g19_read_e.paste_from(g13_r, 6, 0, 0, rot_cw=1, replace_jigsaw_with="minecraft:green_carpet")
    g19_read_e.auto_connect()
    out["arms/g19_read_e"] = g19_read_e

    # 3. Pre-Baked Directional Arch Caps (seal closed Room arches with stained glass / bookshelves!)
    g_win = build_ground_arch_window_cap()
    g_book = build_ground_arch_bookshelf_cap()
    u_cap = build_gallery_arch_alcove_cap()
    for d_name, rot in (("n", 0), ("e", 1), ("s", 2), ("w", 3)):
        out[f"caps_baked/g_win_{d_name}"] = g_win.rotated_copy(rot, f"caps_baked/g_win_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        out[f"caps_baked/g_book_{d_name}"] = g_book.rotated_copy(rot, f"caps_baked/g_book_{d_name}", replace_jigsaw_with="minecraft:green_carpet")
        out[f"caps_baked/u_cap_{d_name}"] = u_cap.rotated_copy(rot, f"caps_baked/u_cap_{d_name}", replace_jigsaw_with="minecraft:green_carpet")

    # 4. All 15 Floor-1 Maze Templates + 2 S-Bends, and All 15 Floor-2 Aerial Skybridges + 2 Aerial S-Bends
    for mask in range(1, 16):
        out[f"maze/f1_m{mask:02d}"] = _build_f1_maze_tile(mask)
        out[f"maze/f2_m{mask:02d}"] = _build_f2_maze_tile(mask)

    f1_s_ns = _build_f1_sbend_ns()
    out["maze/f1_m05_s"] = f1_s_ns
    out["maze/f1_m10_s"] = f1_s_ns.rotated_copy(1, "maze/f1_m10_s", replace_jigsaw_with="minecraft:green_carpet")

    f2_s_ns = _build_f2_sbend_ns()
    out["maze/f2_m05_s"] = f2_s_ns
    out["maze/f2_m10_s"] = f2_s_ns.rotated_copy(1, "maze/f2_m10_s", replace_jigsaw_with="minecraft:green_carpet")

    out["maze/stair_hatch"] = _build_stair_hatch()
    return out
