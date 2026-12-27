"""5 Courtyard-Well Functional Rooms (22x13x22) & 4-Way Enclosed Room Connector Bridges (MC 1.20.1).

Spawned at grid vertices `(vx*47 - 11, 64, vz*47 - 11)` inside the 24x24 void skywells with
EXACT 50% share alongside the 10 Botanical Courtyard Gardens (50% Functional Rooms / 50% Gardens!).
Connects to surrounding Ground corridors in 1-way, 2-way, or up to 4-way configurations via
pre-baked `courtyards/room_bridge_{n,e,s,w}` enclosed bridges that seamlessly carve framed
doorways into both the room's outer wall and the adjacent corridor wall!

5 Functional Room Types:
  1. `courtyards/room_single_office` — 单人办公室 (Executive Scholar/Docent Office)
  2. `courtyards/room_quad_office`   — 四人办公室 (Four-Person Shared Administrative Studio)
  3. `courtyards/room_dense_study`   — 集中自习室与读书区 (High-Density Study & Reading Hall)
  4. `courtyards/room_tea_house`     — 茶室 (Tranquil Library Tea House with Wool Cushions)
  5. `courtyards/room_lecture_hall`  — 阶梯教室 (Tiered Amphitheater Lecture Hall)
"""

from __future__ import annotations

import random

from ..structure import StructureBuilder, make_written_book_nbt
from .arch_caps import place_bookshelf_block

ROOM_SIZE = 22
ROOM_H = 13


def _place_chair(sb: StructureBuilder, x: int, y: int, z: int, facing: str, wood: str = "dark_oak") -> None:
    sb.set_block(x, y, z, f"minecraft:{wood}_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})


def _build_functional_room_shell(
    sb: StructureBuilder,
    *,
    floor_a: str = "minecraft:dark_oak_planks",
    floor_b: str = "minecraft:spruce_planks",
    carpet_border: str = "minecraft:green_carpet",
    glass_a: str = "minecraft:green_stained_glass_pane",
    glass_b: str = "minecraft:yellow_stained_glass_pane",
) -> None:
    """Build an enclosed 22x13x22 library room shell with stained-glass windows & copper cornice.

    Keeps all 4 potential bridge entry zones (`x=9..13, z=1..2`, `z=19..20`, `z=9..13, x=1..2`, `x=19..20`)
    clean so any 1-way, 2-way, or 4-way `room_bridge_{n,e,s,w}` connects with zero obstruction!
    """
    # Foundation, floor (Y=0..1), interior air (Y=2..9), ceiling & roof (Y=10..12)
    for x in range(ROOM_SIZE):
        for z in range(ROOM_SIZE):
            is_edge = x in (0, ROOM_SIZE - 1) or z in (0, ROOM_SIZE - 1)
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            if is_edge:
                sb.set_block(x, 1, z, "minecraft:deepslate_bricks")
            else:
                sb.set_block(x, 1, z, floor_a if (x + z) % 2 == 0 else floor_b)
            for y in range(2, 10):
                sb.set_block(x, y, z, "minecraft:air")
            # Coffered timber + deepslate ceiling (Y=10), oxidized copper roof cap (Y=11..12)
            sb.set_block(x, 10, z, "minecraft:deepslate_bricks" if (is_edge or x % 5 == 0 or z % 5 == 0) else "minecraft:dark_oak_planks")
            if is_edge:
                sb.set_block(x, 11, z, "minecraft:waxed_oxidized_cut_copper")
                if (x + z) % 2 == 0:
                    sb.set_block(x, 12, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            else:
                sb.set_block(x, 11, z, "minecraft:deepslate_tiles" if (x in (1, ROOM_SIZE - 2) or z in (1, ROOM_SIZE - 2)) else "minecraft:waxed_weathered_cut_copper")

    # Outer walls (Y=2..9) with pilasters & stained-glass lancets
    for y in range(2, 10):
        for i in range(ROOM_SIZE):
            for x, z in ((i, 0), (i, ROOM_SIZE - 1), (0, i), (ROOM_SIZE - 1, i)):
                if i in (0, 5, 9, 13, 16, ROOM_SIZE - 1):
                    sb.set_block(x, y, z, "minecraft:chiseled_deepslate" if y in (2, 5, 9) else "minecraft:polished_deepslate")
                elif y in (2, 9):
                    sb.set_block(x, y, z, "minecraft:deepslate_bricks")
                elif 3 <= y <= 7 and (i in (2, 3, 6, 7, 10, 11, 12, 14, 15, 18, 19)):
                    sb.set_block(x, y, z, glass_a if (i + y) % 2 == 0 else glass_b)
                else:
                    sb.set_block(x, y, z, "minecraft:deepslate_bricks")

    # Subtle green carpet welcome mats inside all 4 potential bridge entryways
    for i in (10, 11, 12):
        sb.set_block(i, 2, 1, carpet_border)
        sb.set_block(i, 2, 20, carpet_border)
        sb.set_block(1, 2, i, carpet_border)
        sb.set_block(20, 2, i, carpet_border)

    # Overhead warm lanterns in 4 quadrants (guaranteed solid ceiling at Y=10)
    for lx, lz in ((6, 6), (15, 6), (6, 15), (15, 15)):
        sb.set_block(lx, 9, lz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        sb.set_block(lx, 8, lz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})


# =============================================================================
# 1. 单人办公室 (Single Executive Scholar Office)
# =============================================================================

def _build_room_single_office() -> StructureBuilder:
    sb = StructureBuilder(ROOM_SIZE, ROOM_H, ROOM_SIZE, name="courtyards/room_single_office")
    rng = random.Random(61001)
    _build_functional_room_shell(sb, floor_a="minecraft:dark_oak_planks", floor_b="minecraft:dark_oak_planks")

    # Grand emerald & gold-trimmed study rug in the middle (x=6..15, z=6..15)
    for x in range(6, 16):
        for z in range(6, 16):
            is_rim = x in (6, 15) or z in (6, 15)
            sb.set_block(x, 2, z, "minecraft:yellow_carpet" if is_rim else "minecraft:green_carpet")

    # Large Executive Dark-Oak Desk (x=8..13, z=7..8) with readable office log, candle & potted fern
    office_book = make_written_book_nbt(
        "馆员个人研究笔记",
        "驻馆学者",
        [
            "今日整理中庭偏室卷宗三十册。\n\n窗外虚空静谧，极宜潜心批注古籍。",
        ],
    )
    for x in range(8, 14):
        sb.set_block(x, 2, 7, "minecraft:dark_oak_planks")
        sb.set_block(x, 2, 8, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
    sb.set_block(10, 3, 7, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=office_book)
    sb.set_block(8, 3, 7, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.set_block(13, 3, 7, "minecraft:potted_fern")
    # Executive chair behind desk + 2 visitor chairs in front
    _place_chair(sb, 10, 2, 6, "north")
    _place_chair(sb, 9, 2, 10, "south", "spruce")
    _place_chair(sb, 12, 2, 10, "south", "spruce")

    # Private Lounge Corner (SW: x=3..6, z=14..18) with wool sofa & coffee table
    for x in (3, 4, 5):
        sb.set_block(x, 2, 18, "minecraft:brown_wool")
    sb.set_block(3, 2, 17, "minecraft:brown_wool")
    sb.set_block(5, 2, 16, "minecraft:spruce_planks")
    sb.set_block(5, 3, 16, "minecraft:potted_azalea_bush")

    # Private Floor-to-Ceiling Bookshelves & Filing Cabinets in 4 Corners (clear of all 4 doorway lanes!)
    for (bx0, bz0, face) in ((2, 2, "south"), (15, 2, "south"), (15, 19, "north")):
        for dx in range(5):
            for y in range(2, 7):
                place_bookshelf_block(sb, bx0 + dx, y, bz0, face, rng)
    # Filing chests & barrels in NW & SE corners
    sb.set_block(2, 2, 4, "minecraft:barrel", {"facing": "east", "open": "false"})
    sb.set_block(2, 3, 4, "minecraft:barrel", {"facing": "east", "open": "false"})
    sb.set_block(19, 2, 15, "minecraft:chest", {"facing": "west", "type": "single", "waterlogged": "false"})
    sb.set_block(19, 2, 16, "minecraft:cartography_table")

    sb.auto_connect()
    return sb


# =============================================================================
# 2. 四人办公室 (Four-Person Shared Administrative Studio)
# =============================================================================

def _build_room_quad_office() -> StructureBuilder:
    sb = StructureBuilder(ROOM_SIZE, ROOM_H, ROOM_SIZE, name="courtyards/room_quad_office")
    rng = random.Random(61002)
    _build_functional_room_shell(sb, floor_a="minecraft:spruce_planks", floor_b="minecraft:dark_oak_planks")

    # 4 Distinct Quadrant Workstations (NW, NE, SW, SE), separated by low dark-oak & glass dividers!
    quads = [
        (4, 4, 1, 1, "south", "east"),
        (14, 4, -1, 1, "south", "west"),
        (4, 14, 1, -1, "north", "east"),
        (14, 14, -1, -1, "north", "west"),
    ]
    for qx, qz, sx, sz, chair_face, shelf_face in quads:
        # L-shaped desk in each cubicle
        for dx in range(4):
            sb.set_block(qx + dx, 2, qz + (0 if sz > 0 else 3), "minecraft:dark_oak_planks")
        sb.set_block(qx + (0 if sx > 0 else 3), 2, qz + (1 if sz > 0 else 2), "minecraft:spruce_planks")
        # Desk chair + warm desk candle + flower pot
        _place_chair(sb, qx + (2 if sx > 0 else 1), 2, qz + (1 if sz > 0 else 2), chair_face, "spruce")
        sb.set_block(qx + (3 if sx > 0 else 0), 3, qz + (0 if sz > 0 else 3), "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
        sb.set_block(qx + (0 if sx > 0 else 3), 3, qz + (1 if sz > 0 else 2), "minecraft:potted_fern")
        # Personal filing barrel & mini bookshelf divider
        bx = qx + (0 if sx > 0 else 3)
        bz = qz + (2 if sz > 0 else 1)
        sb.set_block(bx, 2, bz, "minecraft:barrel", {"facing": shelf_face, "open": "false"})
        sb.set_block(bx, 3, bz, "minecraft:bookshelf")
        # Cubicle carpet mat
        sb.set_block(qx + 1, 2, qz + (2 if sz > 0 else 1), "minecraft:cyan_carpet")
        sb.set_block(qx + 2, 2, qz + (2 if sz > 0 else 1), "minecraft:cyan_carpet")

    # Shared Central Collaboration & Coffee Table (x=10..11, z=10..11)
    for x in (10, 11):
        for z in (10, 11):
            sb.set_block(x, 2, z, "minecraft:dark_oak_planks")
    sb.set_block(10, 3, 10, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(11, 3, 11, "minecraft:potted_flowering_azalea_bush")

    # Corner tall shared archive shelves
    for cx_s, cz_s in ((2, 2), (19, 2), (2, 19), (19, 19)):
        for y in range(2, 7):
            place_bookshelf_block(sb, cx_s, y, cz_s, "south" if cz_s == 2 else "north", rng)

    sb.auto_connect()
    return sb


# =============================================================================
# 3. 集中自习室与读书区 (High-Density Study & Reading Hall)
# =============================================================================

def _build_room_dense_study() -> StructureBuilder:
    sb = StructureBuilder(ROOM_SIZE, ROOM_H, ROOM_SIZE, name="courtyards/room_dense_study")
    rng = random.Random(61003)
    _build_functional_room_shell(sb, floor_a="minecraft:dark_oak_planks", floor_b="minecraft:spruce_planks")

    # High-density grid of 4 long study tables packed with 24 chairs!
    # Placed in 4 neat blocks (x=4..8 & 13..17, z=5..7 & 14..16), keeping central cross aisles (x=9..12, z=9..12) 100% clear!
    for tx0 in (4, 13):
        for tz in (6, 15):
            for x in range(tx0, tx0 + 5):
                sb.set_block(x, 2, tz, "minecraft:dark_oak_planks")
                if x in (tx0, tx0 + 4):
                    sb.set_block(x, 3, tz, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
                elif x == tx0 + 2:
                    sb.set_block(x, 3, tz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
                # Dense double-sided seating on every single column (north & south sides of every table!)
                _place_chair(sb, x, 2, tz - 1, "north", "spruce")
                _place_chair(sb, x, 2, tz + 1, "south", "spruce")

    # Quiet floor carpet runner along the central cross aisles
    for i in range(2, 20):
        sb.set_block(10, 2, i, "minecraft:green_carpet")
        sb.set_block(11, 2, i, "minecraft:green_carpet")
        sb.set_block(i, 2, 10, "minecraft:green_carpet")
        sb.set_block(i, 2, 11, "minecraft:green_carpet")

    # Perimeter Reference Bookshelves packed into all 4 wall wings (clear of all 4 doorway lanes 9..13!)
    for (x0, x1, z, face) in ((2, 8, 1, "south"), (14, 20, 1, "south"), (2, 8, 20, "north"), (14, 20, 20, "north")):
        for x in range(x0, x1):
            for y in range(2, 7):
                place_bookshelf_block(sb, x, y, z, face, rng)
    for (z0, z1, x, face) in ((2, 8, 1, "east"), (14, 20, 1, "east"), (2, 8, 20, "west"), (14, 20, 20, "west")):
        for z in range(z0, z1):
            for y in range(2, 7):
                place_bookshelf_block(sb, x, y, z, face, rng)

    sb.auto_connect()
    return sb


# =============================================================================
# 4. 茶室 (Tranquil Library Tea House)
# =============================================================================

def _build_room_tea_house() -> StructureBuilder:
    sb = StructureBuilder(ROOM_SIZE, ROOM_H, ROOM_SIZE, name="courtyards/room_tea_house")
    rng = random.Random(61004)
    _build_functional_room_shell(
        sb,
        floor_a="minecraft:spruce_planks",
        floor_b="minecraft:oak_planks",
        carpet_border="minecraft:moss_carpet",
        glass_a="minecraft:lime_stained_glass_pane",
        glass_b="minecraft:yellow_stained_glass_pane",
    )

    # Central Warm Bamboo & Moss Tea Sanctuary Carpet (x=7..14, z=7..14)
    for x in range(7, 15):
        for z in range(7, 15):
            sb.set_block(x, 2, z, "minecraft:moss_carpet" if (x in (7, 14) or z in (7, 14)) else "minecraft:brown_carpet")

    # Tea Brewing Counter on North-West Quadrant (x=3..7, z=3..4)
    for x in range(3, 8):
        sb.set_block(x, 2, 3, "minecraft:spruce_planks")
    sb.set_block(3, 3, 3, "minecraft:brewing_stand")
    sb.set_block(4, 2, 3, "minecraft:cauldron")
    sb.set_block(5, 3, 3, "minecraft:potted_bamboo")
    sb.set_block(6, 3, 3, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(7, 3, 3, "minecraft:brewing_stand")
    sb.set_block(3, 2, 2, "minecraft:barrel", {"facing": "south", "open": "false"})
    sb.set_block(4, 2, 2, "minecraft:barrel", {"facing": "south", "open": "false"})

    # 3 Intimate Low Tea Tables surrounded by soft Wool Beanbag Cushions!
    tea_spots = [
        (15, 5, "minecraft:orange_wool", "minecraft:yellow_wool"),
        (6, 15, "minecraft:green_wool", "minecraft:cyan_wool"),
        (15, 15, "minecraft:red_wool", "minecraft:orange_wool"),
    ]
    for tx, tz, c1, c2 in tea_spots:
        # Low spruce tea table (2x2)
        for dx in (0, 1):
            for dz in (0, 1):
                sb.set_block(tx + dx, 2, tz + dz, "minecraft:spruce_slab", {"type": "bottom", "waterlogged": "false"})
        sb.set_block(tx, 2, tz, "minecraft:spruce_planks")
        sb.set_block(tx, 3, tz, "minecraft:lantern" if tx == 15 else "minecraft:potted_azalea_bush", {"hanging": "false", "waterlogged": "false"} if tx == 15 else None)
        # Surrounding plush wool beanbag pillows
        sb.set_block(tx - 1, 2, tz, c1)
        sb.set_block(tx + 2, 2, tz + 1, c2)
        sb.set_block(tx, 2, tz - 1, c2)
        sb.set_block(tx + 1, 2, tz + 2, c1)

    # Central Warm Hearth Brazier / Tea Lantern Island (x=10..11, z=10..11)
    sb.set_block(10, 2, 10, "minecraft:ochre_froglight")
    sb.set_block(11, 2, 11, "minecraft:spruce_planks")
    sb.set_block(11, 3, 11, "minecraft:potted_bamboo")
    sb.set_block(10, 2, 11, "minecraft:moss_block")
    sb.set_block(10, 3, 11, "minecraft:flowering_azalea")

    # Potted indoor bamboo planters in corners
    for bx, bz in ((2, 18), (19, 3), (19, 18)):
        sb.set_block(bx, 1, bz, "minecraft:moss_block")
        for y in range(2, 8):
            sb.set_block(bx, y, bz, "minecraft:bamboo", {"age": "1", "leaves": "small" if y < 7 else "large", "stage": "0"})
    for y in range(2, 6):
        place_bookshelf_block(sb, 18, y, 2, "south", rng)
        place_bookshelf_block(sb, 17, y, 2, "south", rng)

    sb.auto_connect()
    return sb


# =============================================================================
# 5. 阶梯教室 (Tiered Amphitheater Lecture Hall)
# =============================================================================

def _build_room_lecture_hall() -> StructureBuilder:
    sb = StructureBuilder(ROOM_SIZE, ROOM_H, ROOM_SIZE, name="courtyards/room_lecture_hall")
    rng = random.Random(61005)
    _build_functional_room_shell(sb, floor_a="minecraft:dark_oak_planks", floor_b="minecraft:dark_oak_planks")

    # Front Lecturer's Stage & Slate Chalkboard (North side: x=5..16, z=3..5, keeping z=1..2 clear for North door!)
    for x in range(6, 16):
        sb.set_block(x, 2, 4, "minecraft:spruce_planks")
        sb.set_block(x, 2, 5, "minecraft:spruce_slab", {"type": "bottom", "waterlogged": "false"})
    # Dark Slate Chalkboard panel behind lecturer (x=7..14, y=3..6, z=3) framed in gold/spruce
    for x in range(7, 15):
        for y in range(3, 6):
            sb.set_block(x, y, 3, "minecraft:black_wool" if (8 <= x <= 13 and y in (4, 5)) else "minecraft:polished_deepslate")
    lecture_book = make_written_book_nbt(
        "多元宇宙几何公开课讲义",
        "客座讲师",
        [
            "今日课题：被放逐者之图书馆的非欧拓扑与门径折跃原理。\n\n请各位旅人按阶梯就座，保持肃静。",
        ],
    )
    sb.set_block(10, 3, 4, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=lecture_book)
    sb.set_block(7, 3, 4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(14, 3, 4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # 4 Ascending Amphitheater Tiers (z=8..17, x=4..17; keeping x=1..3 & x=18..20 & z=18..20 clear for W/E/S doors!)
    # Tier 1: z=8..9 (Y=2), Tier 2: z=11..12 (Y=3), Tier 3: z=14..15 (Y=4), Tier 4: z=17 (Y=5)
    tiers = [(8, 2), (11, 3), (14, 4), (17, 5)]
    for tz, ty in tiers:
        for x in range(4, 18):
            # Solid riser platform underneath
            for fy in range(2, ty):
                sb.set_block(x, fy, tz, "minecraft:dark_oak_planks")
                if tz + 1 <= 17:
                    sb.set_block(x, fy, tz + 1, "minecraft:dark_oak_planks")
            if x in (10, 11):
                # Central stepped carpeted aisle leading up the tiers!
                sb.set_block(x, ty - 1, tz, "minecraft:dark_oak_planks")
                sb.set_block(x, ty, tz, "minecraft:red_carpet" if ty > 2 else "minecraft:green_carpet")
                if tz - 1 >= 7 and ty > 2:
                    sb.set_block(x, ty - 1, tz - 1, "minecraft:dark_oak_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            else:
                # Amphitheater bench seats facing North toward the stage!
                sb.set_block(x, ty, tz, "minecraft:spruce_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                # Narrow desk ledge in front of upper tiers
                if tz - 1 >= 7 and ty > 2:
                    sb.set_block(x, ty - 1, tz - 1, "minecraft:dark_oak_planks")

    # Side aisle stairs at x=3 and x=18 connecting W/E doorways smoothly into the tiers
    for sx_a in (3, 18):
        sb.set_block(sx_a, 2, 10, "minecraft:green_carpet")
        sb.set_block(sx_a, 2, 11, "minecraft:green_carpet")

    # Rear acoustic bookshelves on far corners
    for x in (2, 3, 18, 19):
        for y in range(2, 7):
            place_bookshelf_block(sb, x, y, 2, "south", rng)

    sb.auto_connect()
    return sb


# =============================================================================
# 4-Way Enclosed Functional Room Connector Bridges (`room_bridge_{n,e,s,w}`)
# =============================================================================

def _build_room_bridge_n() -> StructureBuilder:
    """Canonical North-facing Enclosed Library Bridge (5x8x11):
    - z = 0, 1: punches a framed 3x4 archway into the North Ground Corridor!
    - z = 2..9: enclosed roofed bridge with emerald/gold stained-glass side slits & lantern!
    - z = 10:   punches a framed 3x4 doorway archway right through the room's North wall!
    Rotating CW by 0, 1, 2, 3 produces exact N, E, S, W bridges stamped with `none none`!
    """
    sb = StructureBuilder(5, 8, 11, name="courtyards/room_bridge_n")
    for z in range(11):
        is_end_arch = z in (0, 1, 10)
        for x in range(5):
            for y in range(2, 7):
                sb.set_block(x, y, z, "minecraft:air")

        # Floor & Foundation
        for x in range(5):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            if x in (0, 4):
                sb.set_block(x, 1, z, "minecraft:deepslate_bricks")
            elif x == 2:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")
                sb.set_block(x, 2, z, "minecraft:green_carpet")
            else:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks")

        # Walls (X=0, 4) & Roof (Y=6..7)
        for y in range(2, 6):
            if is_end_arch:
                sb.set_block(0, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:polished_deepslate")
                sb.set_block(4, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:polished_deepslate")
            elif z % 2 == 1 and y in (3, 4):
                sb.set_block(0, y, z, "minecraft:green_stained_glass_pane" if y == 3 else "minecraft:yellow_stained_glass_pane")
                sb.set_block(4, y, z, "minecraft:green_stained_glass_pane" if y == 3 else "minecraft:yellow_stained_glass_pane")
            else:
                sb.set_block(0, y, z, "minecraft:deepslate_bricks")
                sb.set_block(4, y, z, "minecraft:deepslate_bricks")

        # Vaulted ceiling cornice & roof
        sb.set_block(1, 5, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        sb.set_block(3, 5, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        for x in range(5):
            sb.set_block(x, 6, z, "minecraft:dark_oak_planks" if x == 2 else "minecraft:deepslate_bricks")
            sb.set_block(x, 7, z, "minecraft:waxed_oxidized_cut_copper_slab" if x in (0, 4) else "minecraft:deepslate_tiles", {"type": "bottom", "waterlogged": "false"} if x in (0, 4) else None)

        if z in (1, 5, 9):
            sb.set_block(2, 5, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def _rot_copy_bridge(src: StructureBuilder, rot_cw: int, name: str) -> StructureBuilder:
    sx, sy, sz = src.sx, src.sy, src.sz
    out_sx, out_sz = (sz, sx) if (rot_cw % 2 == 1) else (sx, sz)
    dst = StructureBuilder(out_sx, sy, out_sz, name=name)
    dst.paste_from(src, 0, 0, 0, rot_cw=rot_cw)
    dst.auto_connect()
    return dst


def build_all_courtyard_rooms() -> dict[str, StructureBuilder]:
    bn = _build_room_bridge_n()
    return {
        "courtyards/room_single_office": _build_room_single_office(),
        "courtyards/room_quad_office": _build_room_quad_office(),
        "courtyards/room_dense_study": _build_room_dense_study(),
        "courtyards/room_tea_house": _build_room_tea_house(),
        "courtyards/room_lecture_hall": _build_room_lecture_hall(),
        "courtyards/room_bridge_n": bn,
        "courtyards/room_bridge_e": _rot_copy_bridge(bn, 1, "courtyards/room_bridge_e"),
        "courtyards/room_bridge_s": _rot_copy_bridge(bn, 2, "courtyards/room_bridge_s"),
        "courtyards/room_bridge_w": _rot_copy_bridge(bn, 3, "courtyards/room_bridge_w"),
    }
