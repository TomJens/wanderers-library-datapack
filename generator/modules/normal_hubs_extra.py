"""5 New Normal Library Medium Hubs (21x27x21, 8 Jigsaw sockets each — MC 1.20.1).

1. `hubs/library_reception`    — Grand Reception Desk, visitor guide lecterns & card-catalog walls
2. `hubs/scriptorium_bindery`  — Scribing desks, paper-cutters, alchemy ink vats & drying racks
3. `hubs/cartography_orrery`   — Starlit map hall crowned by a monumental floating metallic Celestial Orrery
4. `hubs/tea_room_lounge`      — Cozy hearth fireplace, wool beanbag lounges, low tea tables & tea racks
5. `hubs/bookshop_salon`       — Tiered amphitheater reading salon with speaker dais & wool beanbag seating
"""

from __future__ import annotations

import math
import random

from ..structure import StructureBuilder, make_written_book_nbt
from .arch_caps import place_bookshelf_block
from .medium_hubs import HCX, HCZ, HSX, HSY, _build_medium_hub_shell


def _add_corner_stair_link(sb: StructureBuilder, side_x: int, side_z: int) -> None:
    """Add a clean compact dark-oak ladder pillar linking Floor 1 (Y=2) to Floor 2 gallery (Y=13) in a safe corner."""
    for y in range(1, 13):
        sb.set_block(side_x, y, side_z, "minecraft:stripped_dark_oak_log", {"axis": "y"})
    lx = side_x + (1 if side_x < HCX else -1)
    facing = "east" if side_x < HCX else "west"
    for y in range(2, 13):
        sb.set_block(lx, y, side_z, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
    # Clear headroom on Floor 2 deck
    for y in (11, 12, 13, 14):
        if y >= 13:
            sb.set_block(lx, y, side_z, "minecraft:air")
    sb.set_block(side_x, 13, side_z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})


def build_library_reception() -> StructureBuilder:
    """21x27x21 Medium Hub: Grand Library Reception Desk & Card-Catalog Atrium."""
    sb, rng = _build_medium_hub_shell("hubs/library_reception", 30101)

    # Grand golden-inlaid reception carpet & floor star
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if abs(dx) + abs(dz) <= 5:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:polished_deepslate")
                if abs(dx) in (0, 4) or abs(dz) in (0, 4):
                    sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:ochre_froglight" if (dx == 0 and dz == 0) else "minecraft:green_terracotta")

    # Sweeping U-shaped Reception Counter centered at (HCX, HCZ-1), facing South visitors!
    counter_cells = (
        [(HCX + dx, HCZ - 2) for dx in range(-3, 4)]
        + [(HCX - 3, HCZ - 1), (HCX + 3, HCZ - 1), (HCX - 3, HCZ), (HCX + 3, HCZ)]
    )
    for cx, cz in counter_cells:
        sb.set_block(cx, 2, cz, "minecraft:gilded_blackstone" if (cx in (HCX - 3, HCX + 3) and cz == HCZ - 2) else "minecraft:dark_oak_planks")
        sb.set_block(cx, 3, cz, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})

    # Center Librarian Reception Lectern with readable Visitor Guide + service bell + warm candles
    guide_book = make_written_book_nbt(
        "被放逐者之图书馆入馆须知",
        "前台司书",
        [
            "欢迎踏入被放逐者之图书馆。\n\n第一条：归还所借之书。\n第二条：爱护馆藏典籍。\n第三条：切勿在馆内挑起争斗。",
            "如需查询跨界星图，请移步星象地图室；若感倦意，茶室随时备有热茶。\n\n警告：勿擅闯黑石铁栅所封之禁书区！",
        ],
    )
    sb.set_block(HCX, 3, HCZ - 2, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=guide_book)
    sb.set_block(HCX - 2, 3, HCZ - 2, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(HCX + 2, 3, HCZ - 2, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(HCX - 3, 3, HCZ, "minecraft:potted_flowering_azalea_bush")
    sb.set_block(HCX + 3, 3, HCZ, "minecraft:potted_fern")

    # Behind-the-desk Card Catalog Archive (chiseled bookshelves + barrels + warm lamp)
    for dx in (-2, -1, 0, 1, 2):
        for y in (2, 3, 4):
            sb.set_block(
                HCX + dx,
                y,
                HCZ - 5,
                "minecraft:chiseled_bookshelf",
                {
                    "facing": "south",
                    "slot_0_occupied": "true",
                    "slot_1_occupied": "true",
                    "slot_2_occupied": "false" if (dx + y) % 2 == 0 else "true",
                    "slot_3_occupied": "true",
                    "slot_4_occupied": "true",
                    "slot_5_occupied": "true",
                },
            )
    sb.set_block(HCX, 2, HCZ - 3, "minecraft:dark_oak_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Four corner waiting lounge benches & potted trees
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx, bz = HCX + sx * 6, HCZ + sz * 6
            sb.set_block(bx, 2, bz, "minecraft:potted_azalea_bush")
            sb.set_block(bx - sx, 2, bz, "minecraft:dark_oak_stairs", {"facing": "south" if sz < 0 else "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Vertical ladder link to Floor 2 mezzanine in NW corner
    _add_corner_stair_link(sb, 3, 3)

    # Grand central hanging lantern chandelier descending from the copper skylight roof
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:gold_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(HCX + dx, 17, HCZ + dz, "minecraft:dark_oak_planks")
        sb.set_block(HCX + dx, 16, HCZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_block(HCX, 16, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_scriptorium_bindery() -> StructureBuilder:
    """21x27x21 Medium Hub: Scriptorium & Bindery — scribing desks, cutters, alchemy ink vats & drying racks."""
    sb, rng = _build_medium_hub_shell("hubs/scriptorium_bindery", 30102)

    # Central Parchment & Ink Workbench Island (HCX-2..HCX+2, HCZ-2..HCZ+2)
    # Ink vats (cauldrons), alchemy ink stands (brewing_stands), and paper cutters (stonecutters & looms)!
    sb.set_block(HCX, 2, HCZ, "minecraft:crafting_table")
    sb.set_block(HCX, 3, HCZ, "minecraft:brewing_stand")
    sb.set_block(HCX - 1, 2, HCZ, "minecraft:cauldron")
    sb.set_block(HCX + 1, 2, HCZ, "minecraft:cauldron")
    sb.set_block(HCX, 2, HCZ - 1, "minecraft:loom", {"facing": "north"})
    sb.set_block(HCX, 2, HCZ + 1, "minecraft:stonecutter", {"facing": "south"})
    sb.set_block(HCX - 1, 2, HCZ - 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(HCX + 1, 2, HCZ + 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(HCX - 1, 3, HCZ - 1, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    sb.set_block(HCX + 1, 3, HCZ + 1, "minecraft:white_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})

    # 4 Symmetrical Scribing Desks (West & East wings of the workshop)
    scribe_book = make_written_book_nbt(
        "古籍修复与魔墨配方",
        "装订匠人",
        [
            "一、羊皮纸须以荧光墨囊与紫水晶粉浸润晾干，方能经千年而不腐。\n二、断页须以细麻线穿孔压平，不可强胶。",
        ],
    )
    for sx in (-1, 1):
        for sz in (-1, 1):
            dx = HCX + sx * 5
            dz = HCZ + sz * 5
            sb.set_block(dx, 2, dz, "minecraft:cartography_table")
            sb.set_block(dx - sx, 2, dz, "minecraft:lectern", {"facing": "east" if sx < 0 else "west", "has_book": "true", "powered": "false"}, nbt=scribe_book)
            sb.set_block(dx, 2, dz - sz, "minecraft:dark_oak_stairs", {"facing": "north" if sz > 0 else "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            sb.set_block(dx, 3, dz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # Overhead Parchment Drying Racks (suspended chains + dark-oak beams + white wool parchment sheets at Y=7..9!)
    for rz in (HCZ - 3, HCZ + 3):
        for x in range(HCX - 3, HCX + 4):
            sb.set_block(x, 9, rz, "minecraft:dark_oak_planks")
            if x in (HCX - 2, HCX, HCX + 2):
                sb.set_block(x, 8, rz, "minecraft:white_wool")
        sb.set_block(HCX - 3, 10, rz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
        sb.set_block(HCX + 3, 10, rz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Floor 2 bindery stock shelves along gallery corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            gx, gz = HCX + sx * 6, HCZ + sz * 6
            sb.set_block(gx, 13, gz, "minecraft:barrel", {"facing": "up", "open": "false"})
            sb.set_block(gx, 14, gz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    _add_corner_stair_link(sb, 17, 3)

    # Central warm workshop chandelier
    for y in range(19, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 18, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_cartography_orrery() -> StructureBuilder:
    """21x27x21 Medium Hub: Cartography & Celestial Orrery Room — giant suspended metallic Armillary Sphere!"""
    sb, rng = _build_medium_hub_shell("hubs/cartography_orrery", 30103, open_chasm_floor=True)

    # Starlit obsidian & lapis celestial compass rose floor (radius 5)
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            d = math.hypot(dx, dz)
            if d <= 5.2:
                if dx == 0 or dz == 0:
                    sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:gold_block" if (abs(dx) + abs(dz)) % 2 == 0 else "minecraft:polished_deepslate")
                elif abs(dx) == abs(dz):
                    sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:waxed_copper_block")
                elif d <= 4.4:
                    sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:sea_lantern" if (dx * dx + dz * dz) in (5, 13) else "minecraft:obsidian")

    # Monumental Suspended Metallic Celestial Orrery (centered at HCX, Y=13, HCZ — visible from BOTH floors!)
    oy = 13
    # Incandescent Sun Core
    sb.set_block(HCX, oy, HCZ, "minecraft:ochre_froglight")
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        sb.set_block(HCX + dx, oy + dy, HCZ + dz, "minecraft:gold_block")

    # Three interlocking inclined metallic armillary rings (radius 5: horizontal equatorial + 2 vertical meridian rings!)
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        c = int(round(5.0 * math.cos(rad)))
        s = int(round(5.0 * math.sin(rad)))
        # Horizontal copper-and-gold equatorial ring
        sb.set_block(HCX + c, oy, HCZ + s, "minecraft:gold_block" if deg % 48 == 0 else "minecraft:waxed_copper_block")
        # Vertical N-S meridian ring (oxidized copper & iron bars)
        sb.set_block(HCX, oy + s, HCZ + c, "minecraft:waxed_oxidized_copper" if deg % 36 == 0 else "minecraft:waxed_weathered_cut_copper")
        # Vertical E-W meridian ring (slanted slightly via iron_bars accents)
        sb.set_block(HCX + c, oy + s, HCZ, "minecraft:waxed_copper_block" if deg % 36 == 0 else "minecraft:iron_bars")

    # Orbiting dimensional planet spheres suspended on the armillary rings!
    sb.set_block(HCX + 4, oy + 2, HCZ + 3, "minecraft:emerald_block")
    sb.set_block(HCX - 4, oy - 2, HCZ + 3, "minecraft:amethyst_block")
    sb.set_block(HCX + 3, oy - 3, HCZ - 4, "minecraft:lapis_block")
    sb.set_block(HCX - 3, oy + 3, HCZ - 4, "minecraft:sea_lantern")

    # Heavy vertical chain suspending the orrery from the copper dome ceiling
    for y in range(oy + 5, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # 4 Corner Cartography Drafting Stations on Ground Floor
    map_book = make_written_book_nbt(
        "万界星图与门径航志",
        "星象司书",
        [
            "凡世界皆有其经纬。以浑天仪校对门径之橙光，可免迷失于无名裂隙。",
        ],
    )
    for sx in (-1, 1):
        for sz in (-1, 1):
            mx, mz = HCX + sx * 6, HCZ + sz * 6
            sb.set_block(mx, 2, mz, "minecraft:cartography_table")
            sb.set_block(mx - sx, 2, mz, "minecraft:lectern", {"facing": "south" if sz < 0 else "north", "has_book": "true", "powered": "false"}, nbt=map_book)
            sb.set_block(mx, 3, mz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    _add_corner_stair_link(sb, 3, 17)
    sb.auto_connect()
    return sb


def build_tea_room_lounge() -> StructureBuilder:
    """21x27x21 Medium Hub: Tea Room & Traveler Lounge — hearth fireplace, wool beanbag sofas & low tea tables!"""
    sb, rng = _build_medium_hub_shell("hubs/tea_room_lounge", 30104)

    # Warm Hearth Fireplace built into the NW interior pier (safe enclosed campfire, zero fire spread!)
    fx, fz = HCX - 5, HCZ - 5
    for dx in (-1, 0, 1):
        for y in (2, 3, 4, 5):
            sb.set_block(fx + dx, y, fz - 1, "minecraft:deepslate_bricks")
        sb.set_block(fx + dx, 4, fz, "minecraft:polished_deepslate_slab", {"type": "top", "waterlogged": "false"})
    sb.set_block(fx - 1, 2, fz, "minecraft:chiseled_deepslate")
    sb.set_block(fx + 1, 2, fz, "minecraft:chiseled_deepslate")
    sb.set_block(fx - 1, 3, fz, "minecraft:deepslate_bricks")
    sb.set_block(fx + 1, 3, fz, "minecraft:deepslate_bricks")
    sb.set_block(fx, 2, fz, "minecraft:campfire", {"facing": "south", "lit": "true", "signal_fire": "false", "waterlogged": "false"})
    sb.set_block(fx, 3, fz, "minecraft:iron_bars")

    # Central Warm Rug & Tea Lounge Cluster (low dark-oak tea table + plush WOOL BEANBAG SOFAS!)
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            if abs(dx) <= 3 and abs(dz) <= 3:
                sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:brown_carpet" if (dx + dz) % 2 == 0 else "minecraft:red_carpet")

    # Low Tea Table at center (2x2 dark oak slabs + tea pot / flower pot / warm candle!)
    for dx in (0, 1):
        for dz in (0, 1):
            sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:dark_oak_planks")
    sb.set_block(HCX, 3, HCZ, "minecraft:decorated_pot")
    sb.set_block(HCX + 1, 3, HCZ, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.set_block(HCX, 3, HCZ + 1, "minecraft:potted_bamboo")
    sb.set_block(HCX + 1, 3, HCZ + 1, "minecraft:potted_flowering_azalea_bush")

    # Plush Wool Beanbag Sofas arranged cozily around the central tea table (wool blocks + matching carpet cushions!)
    beanbags = [
        (HCX - 2, HCZ, "minecraft:red_wool", "minecraft:red_carpet"),
        (HCX - 2, HCZ + 1, "minecraft:red_wool", "minecraft:red_carpet"),
        (HCX + 3, HCZ, "minecraft:cyan_wool", "minecraft:cyan_carpet"),
        (HCX + 3, HCZ + 1, "minecraft:cyan_wool", "minecraft:cyan_carpet"),
        (HCX, HCZ - 2, "minecraft:yellow_wool", "minecraft:yellow_carpet"),
        (HCX + 1, HCZ - 2, "minecraft:orange_wool", "minecraft:orange_carpet"),
        (HCX, HCZ + 3, "minecraft:green_wool", "minecraft:green_carpet"),
        (HCX + 1, HCZ + 3, "minecraft:green_wool", "minecraft:green_carpet"),
    ]
    for bx, bz, w_blk, c_blk in beanbags:
        sb.set_block(bx, 2, bz, w_blk)
        sb.set_block(bx, 3, bz, c_blk)

    # Tea Caddy & Kettle Bar along SE corner (barrels, chiseled shelves, cauldron kettle, lanterns)
    for dz in (4, 5, 6):
        sb.set_block(HCX + 6, 2, HCZ + dz, "minecraft:barrel", {"facing": "west", "open": "false"})
        if dz == 5:
            sb.set_block(HCX + 6, 3, HCZ + dz, "minecraft:cauldron")
        else:
            sb.set_block(HCX + 6, 3, HCZ + dz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # Cozy Upper Gallery Tea Beanbag Nooks
    for sx, sz, w_blk in ((-1, 1, "minecraft:orange_wool"), (1, -1, "minecraft:cyan_wool"), (1, 1, "minecraft:red_wool")):
        gx, gz = HCX + sx * 6, HCZ + sz * 6
        sb.set_block(gx, 13, gz, w_blk)
        sb.set_block(gx - sx, 13, gz, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})

    _add_corner_stair_link(sb, 17, 17)

    # Warm golden hanging lantern cluster
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:ochre_froglight")
    sb.set_block(HCX, 16, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_bookshop_salon() -> StructureBuilder:
    """21x27x21 Medium Hub: Bookshop Salon & Tiered Lecture Amphitheater with Wool Beanbag Seating!"""
    sb, rng = _build_medium_hub_shell("hubs/bookshop_salon", 30105)

    # North Raised Speaker Stage (x=HCX-4..HCX+4, z=HCZ-6..HCZ-3, elevated at Y=2)
    for x in range(HCX - 4, HCX + 5):
        for z in range(HCZ - 5, HCZ - 2):
            sb.set_block(x, 2, z, "minecraft:ochre_froglight" if (z == HCZ - 3 and x in (HCX - 3, HCX, HCX + 3)) else "minecraft:dark_oak_planks")
            if z == HCZ - 3 and x in (HCX - 3, HCX, HCX + 3):
                sb.set_block(x, 3, z, "minecraft:red_carpet")
    # Stage step
    for x in range(HCX - 2, HCX + 3):
        sb.set_block(x, 2, HCZ - 2, "minecraft:dark_oak_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Speaker Lectern with readable Salon Talk manuscript + warm stage lanterns
    salon_book = make_written_book_nbt(
        "今夜沙龙讲稿：虚空书海的边界",
        "特邀讲者",
        [
            "诸位旅人，晚上好。\n\n有人问我：图书馆究竟有没有尽头？答案是——当你以为走到墙边时，墙后只是尚未翻开的下一章。",
            "请在懒人沙发上随意落座，讲后可到隔壁茶室续谈。",
        ],
    )
    sb.set_block(HCX, 3, HCZ - 4, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=salon_book)
    sb.set_block(HCX - 4, 3, HCZ - 4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(HCX + 4, 3, HCZ - 4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    # Backdrop curated salon bookshop shelves behind speaker
    for x in range(HCX - 3, HCX + 4):
        if x != HCX:
            for y in (3, 4, 5):
                place_bookshelf_block(sb, x, y, HCZ - 5, "south", rng)

    # 3 Ascending Amphitheater Seating Tiers facing North stage (z = HCZ+1, HCZ+3, HCZ+5; leaving central aisle x=HCX clear!)
    tier_specs = [
        (HCZ + 1, 2, ("minecraft:red_wool", "minecraft:yellow_wool", "minecraft:cyan_wool")),
        (HCZ + 3, 3, ("minecraft:orange_wool", "minecraft:green_wool", "minecraft:red_wool")),
        (HCZ + 5, 4, ("minecraft:cyan_wool", "minecraft:yellow_wool", "minecraft:brown_wool")),
    ]
    wool_to_carpet = {
        "minecraft:red_wool": "minecraft:red_carpet",
        "minecraft:yellow_wool": "minecraft:yellow_carpet",
        "minecraft:cyan_wool": "minecraft:cyan_carpet",
        "minecraft:orange_wool": "minecraft:orange_carpet",
        "minecraft:green_wool": "minecraft:green_carpet",
        "minecraft:brown_wool": "minecraft:brown_carpet",
    }
    for tz, top_y, palette in tier_specs:
        # Build stepped wooden amphitheater deck beneath this tier
        for x in range(HCX - 5, HCX + 6):
            if abs(x - HCX) <= 1:
                continue  # keep central walk aisle open to South doorway!
            for y in range(2, top_y):
                sb.set_block(x, y, tz, "minecraft:dark_oak_planks")
            # Plush wool beanbag seats spaced neatly along the stepped rows!
            if (x - HCX) in (-5, -3, 3, 5):
                w = palette[abs(x) % len(palette)]
                sb.set_block(x, top_y, tz, w)
                sb.set_block(x, top_y + 1, tz, wool_to_carpet[w])
            else:
                sb.set_block(x, top_y, tz, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})

    _add_corner_stair_link(sb, 3, 17)

    # Salon chandelier above stage & seating
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:dark_oak_planks")
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        sb.set_block(HCX + dx, 17, HCZ + dz, "minecraft:dark_oak_planks")
        sb.set_block(HCX + dx, 16, HCZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_block(HCX, 16, HCZ, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    sb.auto_connect()
    return sb
