"""Three Medium Vertical Hub Modules (21 x 27 x 21) for the Wanderers' Library (MC 1.20.1).

Each Medium Hub is larger than corridors (9x11x13) and smaller than the Grand Reading Room (35x39x35),
and preserves the EXACT SAME 8 standardized Jigsaw sockets:
- 4 Ground Grand Archways (`wanderers_library:hall_arch_large`, Y=2, N/E/S/W)
- 4 Upper Gallery Archways (`wanderers_library:gallery_arch_medium`, Y=13, N/E/S/W)

Modules:
1. `hubs/spiral_stair_atrium`   — 旋转楼梯与滑轮书架塔 (Spiral Staircase & Rolling-Ladder Tower)
2. `hubs/suspension_bridge_chasm` — 悬空吊桥与悬浮阅读平台 (Suspension Bridges & Floating Reading Platforms)
3. `hubs/escher_inverted_vault`  — 非欧几里得倒悬书库与反转楼梯间 (Non-Euclidean Inverted Library & Escher Stairs)
"""

from __future__ import annotations

import random

from ..structure import StructureBuilder, make_written_book_nbt
from .arch_caps import (
    POOL_GALLERY_CONN,
    POOL_GROUND_CONN,
    SOCKET_GALLERY_MEDIUM,
    SOCKET_GROUND_LARGE,
    glazed_facing,
    place_bookshelf_block,
)

HSX = 21
HSY = 27
HSZ = 21
HCX = 10
HCZ = 10


def _build_medium_hub_shell(name: str, seed: int, *, open_chasm_floor: bool = False) -> tuple[StructureBuilder, random.Random]:
    """Build the shared 21x27x21 two-story perimeter shell, 8 Jigsaw archways, Floor 2 ring, and copper roof."""
    sb = StructureBuilder(HSX, HSY, HSZ, name=name)
    rng = random.Random(seed)

    # 1. Foundation (Y=0), Floor 1 (Y=1), Interior air (Y=2..21), Perimeter masonry & corner bookcases
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            x, z = HCX + dx, HCZ + dz
            ax, az = abs(dx), abs(dz)
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")

            if ax <= 8 and az <= 8:
                # Interior space
                for y in range(2, 22):
                    sb.set_block(x, y, z, "minecraft:air")
                if open_chasm_floor and ax <= 5 and az <= 5:
                    # Starlit abyssal mirror floor for Suspension Bridge Chasm
                    if (dx * 7 + dz * 13) % 11 == 0:
                        sb.set_block(x, 0, z, "minecraft:sea_lantern")
                    elif (dx * 5 + dz * 3) % 9 == 0:
                        sb.set_block(x, 0, z, "minecraft:amethyst_block")
                    else:
                        sb.set_block(x, 0, z, "minecraft:crying_obsidian" if (ax + az) % 4 == 0 else "minecraft:deepslate_tiles")
                    sb.set_block(x, 1, z, "minecraft:tinted_glass" if (ax + az) % 2 == 0 else "minecraft:black_stained_glass")
                else:
                    if (ax == 0 and az in (4, 7)) or (az == 0 and ax in (4, 7)):
                        sb.set_block(x, 1, z, "minecraft:ochre_froglight")
                    elif ax <= 1 or az <= 1:
                        sb.set_block(x, 1, z, "minecraft:polished_deepslate")
                    elif ax == 6 or az == 6:
                        sb.set_block(x, 1, z, "minecraft:green_terracotta")
                    else:
                        sb.set_block(x, 1, z, "minecraft:dark_oak_planks" if max(ax, az) >= 7 else "minecraft:polished_deepslate")
            elif ax == 10 or az == 10:
                # Outer stone facade (Y=1..22)
                for y in range(1, 23):
                    if y in (1, 11, 12, 21, 22):
                        blk = "minecraft:polished_deepslate"
                    elif y == 20 and (ax + az) % 2 == 0:
                        blk = "minecraft:waxed_cut_copper"
                    elif y in (6, 16) and (ax == 10 and az in (5, 10) or az == 10 and ax in (5, 10)):
                        blk = "minecraft:chiseled_deepslate"
                    else:
                        blk = "minecraft:deepslate_bricks"
                    sb.set_block(x, y, z, blk)
            else:
                # Inner lining wall (ax==9 or az==9): towering corner bookcases + pilasters
                sb.set_block(x, 1, z, "minecraft:deepslate_bricks")
                for y in range(2, 23):
                    if y in (11, 12, 21, 22):
                        sb.set_block(x, y, z, "minecraft:polished_deepslate" if y in (12, 22) else "minecraft:stripped_dark_oak_log",
                                     None if y in (12, 22) else {"axis": "y"})
                    elif ax == 9 and az == 9:
                        sb.set_block(x, y, z, "minecraft:stripped_dark_oak_log", {"axis": "y"})
                    elif (ax == 9 and az in (5, 6, 7, 8)) or (az == 9 and ax in (5, 6, 7, 8)):
                        if ax == 9:
                            face = "west" if dx > 0 else "east"
                        else:
                            face = "north" if dz > 0 else "south"
                        if y in (10, 20):
                            sb.set_block(x, y, z, "minecraft:dark_oak_planks")
                        else:
                            place_bookshelf_block(sb, x, y, z, face, rng)
                    else:
                        sb.set_block(x, y, z, "minecraft:deepslate_bricks")

    # 2. Floor 2 Mezzanine Ring Balcony (Y=12, width 3: max(ax, az) in 6..8) + Balustrade (Y=13)
    for dx in range(-8, 9):
        for dz in range(-8, 9):
            ax, az = abs(dx), abs(dz)
            m = max(ax, az)
            if m < 6:
                continue
            x, z = HCX + dx, HCZ + dz
            if m == 6:
                sb.set_block(x, 12, z, "minecraft:polished_deepslate")
                sb.set_block(x, 11, z, "minecraft:deepslate_brick_slab", {"type": "top", "waterlogged": "false"})
                if ax == 6 and az == 6:
                    sb.set_block(x, 13, z, "minecraft:polished_deepslate_wall")
                    sb.set_block(x, 14, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
                elif (ax == 0 and az == 6) or (az == 0 and ax == 6):
                    sb.set_block(x, 13, z, "minecraft:polished_deepslate_wall")
                    sb.set_block(x, 14, z, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})
                else:
                    sb.set_block(x, 13, z, "minecraft:dark_oak_fence")
            else:
                if (ax == 0 and az == 7) or (az == 0 and ax == 7):
                    sb.set_block(x, 12, z, "minecraft:ochre_froglight")
                    sb.set_block(x, 13, z, "minecraft:green_carpet")
                else:
                    sb.set_block(x, 12, z, "minecraft:dark_oak_planks")

    # 3. Four Cardinal Portal Vestibules (Ground + Upper Gallery) & 8 Jigsaw Sockets via rot4
    def put4(dx: int, y: int, dz: int, block: str, props: dict[str, str] | None = None) -> None:
        sb.set_rot4(HCX, HCZ, dx, y, dz, block, props)

    for dz in (-10, -9):
        # Ground Archway (Y=0..10, width 9: dx in -4..4)
        for dx in range(-4, 5):
            put4(dx, 0, dz, "minecraft:deepslate_bricks")
            if dx in (-4, 4):
                put4(dx, 1, dz, "minecraft:deepslate_bricks")
            elif dx == 0:
                put4(dx, 1, dz, "minecraft:green_terracotta")
            else:
                put4(dx, 1, dz, "minecraft:polished_deepslate")

        for y in range(2, 9):
            for dx in range(-3, 4):
                put4(dx, y, dz, "minecraft:air")

        for dx in (-1, 0, 1):
            if not (dz == -10 and dx == 0):
                put4(dx, 2, dz, "minecraft:green_carpet")

        for y in range(2, 10):
            blk = "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks"
            put4(-4, y, dz, blk)
            put4(4, y, dz, blk)

        put4(-3, 6, dz, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(3, 6, dz, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(-3, 7, dz, "minecraft:deepslate_bricks")
        put4(3, 7, dz, "minecraft:deepslate_bricks")
        put4(-2, 7, dz, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(2, 7, dz, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        for dx in (-3, -2, 2, 3):
            put4(dx, 8, dz, "minecraft:deepslate_bricks")
        put4(-1, 8, dz, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(1, 8, dz, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        for dx in range(-3, 4):
            put4(dx, 9, dz, "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:deepslate_bricks")
        for dx in range(-4, 5):
            put4(dx, 10, dz, "minecraft:polished_deepslate" if dx in (-4, 0, 4) else "minecraft:deepslate_tiles")

        # Upper Gallery Archway (Y=11..21, width 7: dx in -3..3)
        for dx in range(-3, 4):
            put4(dx, 11, dz, "minecraft:deepslate_bricks")
            put4(dx, 12, dz, "minecraft:polished_deepslate" if dx in (-3, 3) else "minecraft:dark_oak_planks")
        for y in range(13, 19):
            for dx in range(-2, 3):
                put4(dx, y, dz, "minecraft:air")
        if dz != -10:
            put4(0, 13, dz, "minecraft:green_carpet")
        for y in range(13, 20):
            blk = "minecraft:chiseled_deepslate" if y in (13, 16, 19) else "minecraft:deepslate_bricks"
            put4(-3, y, dz, blk)
            put4(3, y, dz, blk)
        put4(-2, 17, dz, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(2, 17, dz, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(-2, 18, dz, "minecraft:deepslate_bricks")
        put4(2, 18, dz, "minecraft:deepslate_bricks")
        put4(-1, 18, dz, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        put4(1, 18, dz, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        for dx in range(-2, 3):
            put4(dx, 19, dz, "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:deepslate_bricks")
        for dx in range(-3, 4):
            put4(dx, 20, dz, "minecraft:waxed_cut_copper" if dx in (-2, 0, 2) else "minecraft:polished_deepslate")
            put4(dx, 21, dz, "minecraft:deepslate_tiles")

    # 8 Standardized Jigsaw Sockets flush on outer bounding box (0 and 20).
    # South, East, West dock to normal corridors (or incoming hub bridges);
    # North (`z=0`) is a dedicated outgoing-only hub chain socket (`hub_chain_out`) so Medium Hubs
    # can link to another Medium Hub OR a Secondary Grand Reading Room via `ground_hub_link`!
    sb.set_jigsaw(HCX, 2, 0, "north_up", name="wanderers_library:hub_chain_out", target=SOCKET_GROUND_LARGE, pool="wanderers_library:connections/hub_chain_ground", final_state="minecraft:air", joint="aligned")
    sb.set_jigsaw(HCX, 13, 0, "north_up", name="wanderers_library:hub_chain_gallery_out", target=SOCKET_GALLERY_MEDIUM, pool="wanderers_library:connections/hub_approach_gallery", final_state="minecraft:air", joint="aligned")

    for jx, jz, orient in (
        (HSX - 1, HCZ, "east_up"),
        (HCX, HSZ - 1, "south_up"),
        (0, HCZ, "west_up"),
    ):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN, final_state="minecraft:air", joint="aligned")
        sb.set_jigsaw(jx, 13, jz, orient, name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN, final_state="minecraft:air", joint="aligned")

    # 4. Stepped Copper & Skylight Vault Roof (Y=22..26)
    for y, r_max, r_in in ((22, 10, 6), (23, 9, 5), (24, 7, 3), (25, 5, 2)):
        for dx in range(-r_max, r_max + 1):
            for dz in range(-r_max, r_max + 1):
                x, z = HCX + dx, HCZ + dz
                m = max(abs(dx), abs(dz))
                if m < r_in:
                    sb.set_block(x, y, z, "minecraft:air")
                elif m == r_max:
                    blk = "minecraft:waxed_weathered_cut_copper" if (abs(dx) + abs(dz)) % 3 == 0 else "minecraft:waxed_oxidized_cut_copper"
                    sb.set_block(x, y, z, blk)
                else:
                    sb.set_block(x, y, z, "minecraft:deepslate_tiles" if y % 2 == 0 else "minecraft:dark_oak_planks")

    # Crown Stained Glass Skylight & copper finial at Y=25..26 overlooking the twilight void
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            x, z = HCX + dx, HCZ + dz
            if abs(dx) <= 1 and abs(dz) <= 1:
                sb.set_block(x, 25, z, "minecraft:yellow_stained_glass" if (dx == 0 and dz == 0) else "minecraft:green_stained_glass")
            else:
                sb.set_block(x, 25, z, "minecraft:waxed_cut_copper")
    sb.set_block(HCX, 26, HCZ, "minecraft:gold_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(HCX + dx, 26, HCZ + dz, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})

    return sb, rng


def _add_rolling_ladder_bay(sb: StructureBuilder, x_rail: int, z_rail: int, facing: str, y_bot: int = 2, y_top: int = 20) -> None:
    """Place a floor-to-ceiling rolling library ladder with overhead pulley bar track."""
    for y in range(y_bot, y_top + 1):
        if y in (11, 12):
            continue
        sb.set_block(x_rail, y, z_rail, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
    sb.set_block(x_rail, y_top + 1, z_rail, "minecraft:iron_bars")


# =============================================================================
# HUB 1: SPIRAL STAIRCASE & ROLLING-LADDER TOWER (旋转楼梯与滑轮书架塔)
# =============================================================================

def build_spiral_stair_atrium() -> StructureBuilder:
    """21x27x21 Spiral Staircase & Rolling-Ladder Tower with 8 Jigsaw sockets."""
    sb, _ = _build_medium_hub_shell("hubs/spiral_stair_atrium", seed=20261241)

    # 1. Central Illuminated Core Column (|dx|<=1, |dz|<=1, Y=2..24)
    for y in range(2, 25):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                x, z = HCX + dx, HCZ + dz
                if dx == 0 and dz == 0:
                    sb.set_block(x, y, z, "minecraft:verdant_froglight" if y % 3 == 0 else "minecraft:chiseled_deepslate")
                elif abs(dx) == 1 and abs(dz) == 1:
                    sb.set_block(x, y, z, "minecraft:gilded_blackstone" if y in (2, 12, 22) else "minecraft:deepslate_bricks")
                else:
                    sb.set_block(x, y, z, "minecraft:green_stained_glass" if y % 3 == 0 else "minecraft:polished_deepslate")

    # 2. Grand 360-degree Spiral Staircase wrapping around the core from Y=2 up to Y=12 (Floor 2)
    # 11 clean walkable steps around radius 2..3 (each step 2 blocks wide for comfortable climbing!)
    spiral_steps = [
        # (inner_dx, inner_dz, outer_dx, outer_dz, y, stair_facing)
        (0, -2, 0, -3, 2, "east"),
        (1, -2, 1, -3, 3, "east"),
        (2, -2, 3, -2, 4, "south"),
        (2, -1, 3, -1, 5, "south"),
        (2, 0, 3, 0, 6, "south"),
        (2, 1, 3, 1, 7, "south"),
        (2, 2, 2, 3, 8, "west"),
        (1, 2, 1, 3, 9, "west"),
        (0, 2, 0, 3, 10, "west"),
        (-1, 2, -1, 3, 11, "west"),
        (-2, 2, -3, 2, 12, "north"),
    ]
    for idx, idz, odx, odz, sy, facing in spiral_steps:
        sb.set_block(HCX + idx, sy, HCZ + idz, "minecraft:dark_oak_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        sb.set_block(HCX + odx, sy, HCZ + odz, "minecraft:dark_oak_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        # Sculpted underside bracket
        sb.set_block(HCX + idx, sy - 1, HCZ + idz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
        sb.set_block(HCX + odx, sy - 1, HCZ + odz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
        # Outer handrail post on every other step
        if sy % 2 == 0:
            sb.set_block(HCX + odx, sy + 1, HCZ + odz, "minecraft:dark_oak_fence")

    # Upper landing bridge linking top of spiral (-3, 2, Y=12) to West Gallery (-6, 0..2, Y=12)
    for dx in range(-6, -2):
        for dz in (0, 1, 2):
            sb.set_block(HCX + dx, 12, HCZ + dz, "minecraft:dark_oak_planks")
            sb.set_block(HCX + dx, 13, HCZ + dz, "minecraft:air")
            sb.set_block(HCX + dx, 14, HCZ + dz, "minecraft:air")
    # Clear railing where bridge meets West Gallery (-6, 0..2)
    for dz in (0, 1, 2):
        sb.set_block(HCX - 6, 13, HCZ + dz, "minecraft:air")
        sb.set_block(HCX - 6, 14, HCZ + dz, "minecraft:air")
    # Bridge side railings
    for dx in range(-5, -2):
        sb.set_block(HCX + dx, 13, HCZ - 1, "minecraft:dark_oak_fence")
        sb.set_block(HCX + dx, 13, HCZ + 3, "minecraft:dark_oak_fence")

    # 3. High Scenic Upper Spiral Extension (Y=13..18) to a hanging scholar's crow's nest!
    upper_steps = [
        (-2, 1, -3, 1, 13, "north"),
        (-2, 0, -3, 0, 14, "north"),
        (-2, -1, -3, -1, 15, "north"),
        (-2, -2, -2, -3, 16, "east"),
        (-1, -2, -1, -3, 17, "east"),
        (0, -2, 0, -3, 18, "east"),
    ]
    for idx, idz, odx, odz, sy, facing in upper_steps:
        sb.set_block(HCX + idx, sy, HCZ + idz, "minecraft:spruce_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        sb.set_block(HCX + odx, sy, HCZ + odz, "minecraft:spruce_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
    # High Crow's Nest reading platform at (1..3, 18, -3..-1)
    for dx in (1, 2, 3):
        for dz in (-3, -2, -1):
            sb.set_block(HCX + dx, 18, HCZ + dz, "minecraft:dark_oak_planks")
    sb.set_block(HCX + 2, 19, HCZ - 2, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "螺旋塔高台手记",
        "高架司书",
        [
            "螺旋塔连接底层主干与二层回廊，四隅配有滑轮轨道长梯，可直达二十格高处的顶层古籍书龛。",
        ],
    ))
    sb.set_block(HCX + 3, 19, HCZ - 3, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})

    # 4. Rolling Ladders & Overhead Iron Pulley Tracks along all 4 bookcase corners!
    for sx_s, sz_s in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        # Horizontal iron pulley rail at Y=10 and Y=20 hugging the bookcase walls
        for offset in (5, 6, 7, 8):
            sb.set_block(HCX + sx_s * 8, 10, HCZ + sz_s * offset, "minecraft:iron_bars")
            sb.set_block(HCX + sx_s * 8, 20, HCZ + sz_s * offset, "minecraft:iron_bars")
        # Vertical rolling ladder mounted at offset 7
        lface = "west" if sx_s > 0 else "east"
        _add_rolling_ladder_bay(sb, HCX + sx_s * 8, HCZ + sz_s * 7, lface, y_bot=2, y_top=19)

    # 5. Vertical hanging lanterns suspended on chains down the atrium corners
    for dx, dz in ((4, -4), (-4, -4), (4, 4), (-4, 4)):
        for y in range(18, 24):
            sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        sb.set_block(HCX + dx, 17, HCZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


# =============================================================================
# HUB 2: SUSPENSION BRIDGES & FLOATING READING PLATFORMS (悬空吊桥与悬浮阅读平台)
# =============================================================================

def build_suspension_bridge_chasm() -> StructureBuilder:
    """21x27x21 Suspension Bridges & Floating Reading Platforms Hub with 8 Jigsaw sockets."""
    sb, _ = _build_medium_hub_shell("hubs/suspension_bridge_chasm", seed=20261242, open_chasm_floor=True)

    # 1. Floor 1 Crossed Arched Timber Suspension Bridges (N-S and E-W over the starlit abyss!)
    # Central octagonal timber hub platform (|dx|<=2, |dz|<=2, Y=2)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) > 3:
                continue
            sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:gilded_blackstone" if (dx == 0 and dz == 0) else "minecraft:dark_oak_planks")
    sb.set_block(HCX, 3, HCZ, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "吊桥深渊观察志",
        "星图绘师",
        [
            "脚下并非实地，而是映照诸界星空的深渊镜面。\n\n四座悬浮阅读台借翡翠晶石滞空，上方另有交叉空中吊桥直通四方二层书廊。",
        ],
    ))

    # Four Floor-1 bridge spans radiating N/E/S/W (r = 3..6) with fence rails & chain cables
    for r in range(3, 7):
        deck_y = 2
        for w in (-1, 0, 1):
            blk = "minecraft:spruce_planks" if w == 0 else "minecraft:dark_oak_planks"
            sb.set_rot4(HCX, HCZ, w, deck_y, -r, blk)
            if w == 0 and r in (4, 5):
                sb.set_rot4(HCX, HCZ, 0, deck_y + 1, -r, "minecraft:green_carpet")
        # Side suspension rope posts & chains rising toward the upper gallery underside
        sb.set_rot4(HCX, HCZ, -2, deck_y + 1, -r, "minecraft:dark_oak_fence")
        sb.set_rot4(HCX, HCZ, 2, deck_y + 1, -r, "minecraft:dark_oak_fence")
        if r in (3, 6):
            for cy in range(deck_y + 2, 12):
                sb.set_rot4(HCX, HCZ, -2, cy, -r, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
                sb.set_rot4(HCX, HCZ, 2, cy, -r, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Smooth step-up slabs from perimeter floor (Y=1) onto bridge deck (Y=2) at r=7
    for w in (-1, 0, 1):
        sb.set_rot4(HCX, HCZ, w, 2, -7, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})

    # 2. Floor 2 High Crossed Sky-Suspension Bridges (Y=12..13, suspended by chains from the roof!)
    for r in range(0, 7):
        for w in (-1, 0, 1):
            blk = "minecraft:spruce_planks" if w == 0 else "minecraft:dark_oak_planks"
            sb.set_rot4(HCX, HCZ, w, 12, -r, blk)
            sb.set_rot4(HCX, HCZ, w, 13, -r, "minecraft:air")
            sb.set_rot4(HCX, HCZ, w, 14, -r, "minecraft:air")
        # Clear gallery railing where skybridge meets the Floor 2 ring at r=6
        if r >= 2 and r <= 5:
            sb.set_rot4(HCX, HCZ, -2, 13, -r, "minecraft:dark_oak_fence")
            sb.set_rot4(HCX, HCZ, 2, 13, -r, "minecraft:dark_oak_fence")
        if r in (2, 5):
            for cy in range(14, 24):
                sb.set_rot4(HCX, HCZ, -2, cy, -r, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
                sb.set_rot4(HCX, HCZ, 2, cy, -r, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    # Central chandelier hanging above the skybridge intersection
    for cy in range(18, 25):
        sb.set_block(HCX, cy, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:gold_block")
    sb.set_block(HCX, 16, HCZ, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    # 3. Four Non-Euclidean Floating Reading Platforms hovering in the 4 chasm quadrants!
    for sx_s, sz_s, py in ((-1, -1, 6), (1, -1, 15), (-1, 1, 15), (1, 1, 6)):
        pcx, pcz = HCX + sx_s * 4, HCZ + sz_s * 4
        # Levitation crystal core underneath
        sb.set_block(pcx, py - 2, pcz, "minecraft:end_rod", {"facing": "down"})
        sb.set_block(pcx, py - 1, pcz, "minecraft:verdant_froglight")
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                blk = "minecraft:amethyst_block" if (dx == 0 and dz == 0) else "minecraft:dark_oak_planks"
                sb.set_block(pcx + dx, py, pcz + dz, blk)
        # Floating reading sanctuary furniture
        sb.set_block(pcx, py + 1, pcz, "minecraft:lectern", {"facing": "south" if sz_s < 0 else "north", "has_book": "true", "powered": "false"})
        sb.set_block(pcx + sx_s, py + 1, pcz, "minecraft:bookshelf")
        sb.set_block(pcx + sx_s, py + 2, pcz, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
        sb.set_block(pcx, py + 1, pcz + sz_s, "minecraft:potted_azalea_bush")

    # 4. Walkable Side Wooden Staircase along the SE perimeter (dx=7..8, dz=2..8 -> Floor 1 to Floor 2)
    # Clean straight climb along x = HCX+8, z = HCZ-2 .. HCZ+8 (11 steps!)
    # Wait: keep clear of East archway (dz in -4..4 -> use corner stairwell at dx=6..7, dz=5..8 + dx=7..8!)
    # Let's place a clean L-staircase in the SE corner (dx=6..8, dz=5..8, outside East/South archways!):
    se_steps = [
        (5, 8, 2, "east"),
        (6, 8, 3, "east"),
        (7, 8, 4, "east"),
        (8, 8, 5, "north"),
        (8, 7, 6, "north"),
        (8, 6, 7, "north"),
        (8, 5, 8, "north"),
        (7, 5, 9, "west"),
        (6, 5, 10, "west"),
        (5, 5, 11, "west"),
    ]
    for dx, dz, sy, facing in se_steps:
        sb.set_block(HCX + dx, sy, HCZ + dz, "minecraft:dark_oak_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        for hy in range(1, 5):
            if sy + hy <= 15:
                sb.set_block(HCX + dx, sy + hy, HCZ + dz, "minecraft:air")
    # Ensure Floor 2 exit landing at (4, 12, 5) connects smoothly to South Gallery
    for dx in (4, 5):
        sb.set_block(HCX + dx, 12, HCZ + 6, "minecraft:dark_oak_planks")
        sb.set_block(HCX + dx, 13, HCZ + 6, "minecraft:air")

    # 5. Rolling ladders on the 4 corner bookcases
    for sx_s, sz_s in ((-1, -1), (1, -1), (-1, 1)):
        _add_rolling_ladder_bay(sb, HCX + sx_s * 8, HCZ + sz_s * 7, "west" if sx_s > 0 else "east", y_bot=2, y_top=19)

    sb.auto_connect()
    return sb


# =============================================================================
# HUB 3: NON-EUCLIDEAN INVERTED LIBRARY & ESCHER STAIRS (非欧几里得倒悬书库)
# =============================================================================

def build_escher_inverted_vault() -> StructureBuilder:
    """21x27x21 Non-Euclidean Inverted Library & Gravity-Reversed Stairwell with 8 Jigsaw sockets."""
    sb, rng = _build_medium_hub_shell("hubs/escher_inverted_vault", seed=20261243)

    # 1. Upside-Down Ceiling Library (倒悬书架与倒置阅读厅, hanging from Y=23..24!)
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            x, z = HCX + dx, HCZ + dz
            ax, az = abs(dx), abs(dz)
            # Upside-down floor ceiling deck at Y=23
            if ax <= 1 or az <= 1:
                sb.set_block(x, 23, z, "minecraft:green_wool")
            else:
                sb.set_block(x, 23, z, "minecraft:dark_oak_planks" if (ax + az) % 2 == 0 else "minecraft:polished_deepslate")

    # Hanging inverted bookcase stalactites descending from Y=22 down to Y=19!
    for sx_s in (-1, 1):
        for sz_s in (-1, 1):
            for bx, bz in ((sx_s * 4, sz_s * 4), (sx_s * 4, sz_s * 3), (sx_s * 3, sz_s * 4)):
                for y in range(19, 23):
                    place_bookshelf_block(sb, HCX + bx, y, HCZ + bz, "west" if sx_s > 0 else "east", rng)
                # Hanging soul lantern at tip of outer inverted shelf
                if abs(bx) == 4 and abs(bz) == 4:
                    sb.set_block(HCX + bx, 18, HCZ + bz, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    # Upside-down reading table & chairs glued to the ceiling at Y=22!
    for dz in (-2, -1, 0, 1, 2):
        sb.set_block(HCX, 22, HCZ + dz, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})
    sb.set_block(HCX, 21, HCZ, "minecraft:end_rod", {"facing": "down"})
    for dz in (-1, 1):
        sb.set_block(HCX - 2, 22, HCZ + dz, "minecraft:spruce_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
        sb.set_block(HCX + 2, 22, HCZ + dz, "minecraft:spruce_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # 2. Four Gravity-Reversed Escher Inverted Stairways spiraling upside-down across Y=14..21!
    for step_i, (dx, dz, sy) in enumerate((
        (3, -1, 15), (3, 0, 16), (3, 1, 17), (2, 2, 18), (1, 3, 19),
    )):
        if step_i == 2:
            # Solid landing block so the hanging lantern underneath is 100% Minecraft-supported!
            sb.set_rot4(HCX, HCZ, dx, sy, dz, "minecraft:dark_oak_planks")
            sb.set_rot4(HCX, HCZ, dx, sy - 1, dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            sb.set_rot4(HCX, HCZ, dx, sy, dz, "minecraft:dark_oak_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})

    # 3. Central Levitating Arcane Library Island (Y=8..12) connected to all 4 Floor-2 Galleries!
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            ax, az = abs(dx), abs(dz)
            if ax + az > 3:
                continue
            sb.set_block(HCX + dx, 12, HCZ + dz, "minecraft:gilded_blackstone" if (ax == 1 and az == 1) else "minecraft:polished_deepslate")
            if ax + az <= 2:
                sb.set_block(HCX + dx, 11, HCZ + dz, "minecraft:deepslate_tiles")
            if ax + az <= 1:
                sb.set_block(HCX + dx, 10, HCZ + dz, "minecraft:crying_obsidian")
    sb.set_block(HCX, 9, HCZ, "minecraft:verdant_froglight")
    sb.set_block(HCX, 8, HCZ, "minecraft:amethyst_block")
    sb.set_block(HCX, 7, HCZ, "minecraft:end_rod", {"facing": "down"})

    # Central Escher Lore Lectern & glowing arcane candles on the floating island
    sb.set_block(HCX, 13, HCZ, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "倒悬书库重力警示",
        "维度测绘官",
        [
            "警告：本区域存在局部非欧几里得重力畸变。\n\n请勿尝试翻越护栏踏上头顶的倒悬阶梯，亦勿试图取阅天花板上的书卷——那里的重力方向与你完全相反。",
            "如需往返底层与二层，请使用西南角标有绿灯的常规木梯。",
        ],
    ))
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        sb.set_block(HCX + dx, 13, HCZ + dz, "minecraft:green_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})

    # 4 Narrow floating stone bridges connecting the Levitating Island to all 4 Floor-2 Gallery sides
    for r in (3, 4, 5, 6):
        sb.set_rot4(HCX, HCZ, 0, 12, -r, "minecraft:polished_deepslate")
        sb.set_rot4(HCX, HCZ, 0, 13, -r, "minecraft:green_carpet" if r < 6 else "minecraft:air")
        sb.set_rot4(HCX, HCZ, 0, 14, -r, "minecraft:air")

    # 4. Floor 1 Arcane Mirror Mandala directly beneath the levitating island
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 2:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:verdant_froglight" if (dx == 0 and dz == 0) else "minecraft:green_stained_glass")
    for r in range(3, 9):
        sb.set_rot4(HCX, HCZ, 0, 2, -r, "minecraft:green_carpet")

    # 5. Walkable SW Corner Staircase (Floor 1 -> Floor 2) marked with soul lantern
    sw_steps = [
        (-5, 8, 2, "west"),
        (-6, 8, 3, "west"),
        (-7, 8, 4, "west"),
        (-8, 8, 5, "north"),
        (-8, 7, 6, "north"),
        (-8, 6, 7, "north"),
        (-8, 5, 8, "north"),
        (-7, 5, 9, "east"),
        (-6, 5, 10, "east"),
        (-5, 5, 11, "east"),
    ]
    for dx, dz, sy, facing in sw_steps:
        sb.set_block(HCX + dx, sy, HCZ + dz, "minecraft:dark_oak_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        for hy in range(1, 5):
            if sy + hy <= 15:
                sb.set_block(HCX + dx, sy + hy, HCZ + dz, "minecraft:air")
    for dx in (-5, -4):
        sb.set_block(HCX + dx, 12, HCZ + 6, "minecraft:dark_oak_planks")
        sb.set_block(HCX + dx, 13, HCZ + 6, "minecraft:air")

    sb.auto_connect()
    return sb


# =============================================================================
# HUB 4: READING ATRIUM (阅读中庭 — 8 张阅读桌 & 24 把座椅，比中央大厅更密集！)
# =============================================================================

def build_reading_atrium() -> StructureBuilder:
    """21x27x21 Bustling Reading Atrium packed with 8 reading tables & 24 chairs across 2 floors."""
    sb, _ = _build_medium_hub_shell("hubs/reading_atrium", seed=20261244)

    # 1. Floor 1 Cardinal Emerald Carpet Runners leading to a warm Central Librarian's Kiosk
    for r in range(2, 9):
        sb.set_rot4(HCX, HCZ, 0, 2, -r, "minecraft:green_carpet")

    # Central Librarian's Lantern & Notice Pedestal (|dx|<=1, |dz|<=1)
    sb.set_block(HCX, 1, HCZ, "minecraft:verdant_froglight")
    sb.set_block(HCX, 2, HCZ, "minecraft:chiseled_deepslate")
    sb.set_block(HCX, 3, HCZ, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "阅读中庭座位与借阅簿",
        "中庭司书",
        [
            "本中庭共设八座长桌、二十四席研读座，供四方旅人静心翻阅馆藏。\n\n请轻声交流，离席时请吹熄桌面余烛并将典籍放回推车。",
        ],
    ))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
    sb.set_block(HCX + 1, 3, HCZ, "minecraft:potted_fern")
    sb.set_block(HCX - 1, 3, HCZ, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})

    # 2. Floor 1: FOUR Large Reading Tables (1 in each quadrant = 4 tables, 16 chairs!)
    # Each quadrant table sits cleanly at (sx*3..sx*5, sz*3..sz*4) with 4 chairs flanking it!
    for sx_s in (-1, 1):
        for sz_s in (-1, 1):
            # Table top (3 blocks wide x 1 block deep along X, or 3x2) -> 3 wide (3,4,5) x 2 deep (3,4)
            # Chairs along z = sz_s*2 (facing into table) and z = sz_s*5 (facing into table) -> 4 chairs per table!
            tx_vals = [HCX + sx_s * 3, HCX + sx_s * 4, HCX + sx_s * 5]
            tz_inner = HCZ + sz_s * 3
            tz_outer = HCZ + sz_s * 4

            for i, tx in enumerate(tx_vals):
                if i == 1:
                    sb.set_block(tx, 2, tz_inner, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
                    sb.set_block(tx, 2, tz_outer, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
                else:
                    face_leg = "west" if (tx < tx_vals[1]) else "east"
                    sb.set_block(tx, 2, tz_inner, "minecraft:dark_oak_stairs", {"facing": face_leg, "half": "top", "shape": "straight", "waterlogged": "false"})
                    sb.set_block(tx, 2, tz_outer, "minecraft:dark_oak_stairs", {"facing": face_leg, "half": "top", "shape": "straight", "waterlogged": "false"})

            # Tabletop study decor (candles, potted plant, emerald runner)
            sb.set_block(tx_vals[1], 3, tz_inner, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
            sb.set_block(tx_vals[1], 3, tz_outer, "minecraft:green_carpet")
            sb.set_block(tx_vals[0], 3, tz_outer, "minecraft:potted_fern" if sx_s < 0 else "minecraft:potted_azalea_bush")

            # 4 Scholarly Chairs per table (2 on inner side, 2 on outer side) -> 4 x 4 = 16 chairs on Floor 1!
            chair_inner_z = HCZ + sz_s * 2
            chair_outer_z = HCZ + sz_s * 5
            inner_facing = "north" if sz_s > 0 else "south"
            outer_facing = "south" if sz_s > 0 else "north"
            for tx in (tx_vals[0], tx_vals[2]):
                sb.set_block(tx, 2, chair_inner_z, "minecraft:spruce_stairs", {"facing": inner_facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
                sb.set_block(tx, 2, chair_outer_z, "minecraft:spruce_stairs", {"facing": outer_facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # 3. Floor 2: FOUR Upper Gallery Corner Study Tables & 8 Chairs (total 8 tables, 24 chairs!)
    for sx_s in (-1, 1):
        for sz_s in (-1, 1):
            # Corner desk at (sx*7, sz*7) and (sx*7, sz*6) with 2 chairs facing it
            dx_t = HCX + sx_s * 7
            dz_t1 = HCZ + sz_s * 7
            dz_t2 = HCZ + sz_s * 8
            # Skip NE corner where staircase lands? We'll place compact staircase at SE outer wall (dx=8, dz=5..8)
            if sx_s == 1 and sz_s == 1:
                # Place SE gallery desk slightly shifted to (6, 7) so stairwell stays wide open
                sb.set_block(HCX + 5, 13, HCZ + 7, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
                sb.set_block(HCX + 5, 14, HCZ + 7, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
                sb.set_block(HCX + 4, 13, HCZ + 7, "minecraft:spruce_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                sb.set_block(HCX + 5, 13, HCZ + 8, "minecraft:spruce_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
                continue
            sb.set_block(dx_t, 13, dz_t1, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
            sb.set_block(dx_t, 13, dz_t2, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
            sb.set_block(dx_t, 14, dz_t1, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
            sb.set_block(dx_t, 14, dz_t2, "minecraft:potted_flowering_azalea_bush")
            # Two chairs per upper study desk (4 x 2 = 8 chairs on Floor 2!)
            cface = "west" if sx_s > 0 else "east"
            sb.set_block(dx_t + sx_s, 13, dz_t1, "minecraft:spruce_stairs", {"facing": "east" if sx_s > 0 else "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            sb.set_block(dx_t - sx_s, 13, dz_t2, "minecraft:spruce_stairs", {"facing": cface, "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # 4. Grand Warm Overhead Chandelier illuminating the entire Reading Atrium (Y=16..24)
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:ochre_froglight")
    sb.set_block(HCX, 16, HCZ, "minecraft:gold_block")
    for r in (1, 2):
        sb.set_rot4(HCX, HCZ, r, 17, 0, "minecraft:iron_bars" if r == 1 else "minecraft:gold_block")
    sb.set_rot4(HCX, HCZ, 2, 16, 0, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_rot4(HCX, HCZ, 1, 17, 1, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
    sb.set_rot4(HCX, HCZ, 1, 18, 1, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})

    # 5. Walkable SE Corner Staircase (Floor 1 -> Floor 2, strictly clear of all 4 reading tables!)
    se_steps = [
        (6, 8, 2, "east"),
        (7, 8, 3, "east"),
        (8, 8, 4, "north"),
        (8, 7, 5, "north"),
        (8, 6, 6, "north"),
        (8, 5, 7, "north"),
        (7, 5, 8, "west"),
        (7, 6, 9, "south"),
        (7, 7, 10, "south"),
        (6, 7, 11, "west"),
    ]
    for dx, dz, sy, facing in se_steps:
        sb.set_block(HCX + dx, sy, HCZ + dz, "minecraft:dark_oak_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})
        for hy in range(1, 5):
            if sy + hy <= 15:
                sb.set_block(HCX + dx, sy + hy, HCZ + dz, "minecraft:air")
    sb.set_block(HCX + 6, 12, HCZ + 6, "minecraft:dark_oak_planks")
    sb.set_block(HCX + 6, 13, HCZ + 6, "minecraft:air")
    sb.set_block(HCX + 6, 14, HCZ + 6, "minecraft:air")

    sb.auto_connect()
    return sb
