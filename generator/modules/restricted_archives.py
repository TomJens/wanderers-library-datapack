"""The Restricted Archives (禁书区与密室档案馆 — MC 1.20.1):
4 Oppressive Blackstone/Iron-Bar Medium Hubs (21x27x21) + Restricted Vault Core +
Full Restricted Corridors + Style-Transition Checkpoint Corridors + Restricted Arch Caps!

Architectural identity:
- Heavy `polished_blackstone_bricks`, `cracked_polished_blackstone_bricks`, `obsidian`, `crying_obsidian`,
  `iron_bars`, hanging `chain`s, `red_carpet`, `crimson_planks`, `red_stained_glass`, `soul_lantern`s.
- EVERY border between a Restricted Archive tile and the Normal Library MUST connect via a
  Style-Transition Checkpoint Corridor (`arms/trans_*`) that seamlessly morphs from warm
  deepslate + green_carpet -> Rune-Sealed Iron Portcullis Checkpoint -> blackstone + red_carpet!
"""

from __future__ import annotations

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


def _rot_copy(src: StructureBuilder, rot_cw: int, name: str, *, replace_jigsaw: str | None = "minecraft:red_carpet") -> StructureBuilder:
    sx, sy, sz = src.sx, src.sy, src.sz
    out_sx, out_sz = (sz, sx) if (rot_cw % 2 == 1) else (sx, sz)
    dst = StructureBuilder(out_sx, sy, out_sz, name=name)
    dst.paste_from(src, 0, 0, 0, rot_cw=rot_cw, replace_jigsaw_with=replace_jigsaw)
    dst.auto_connect()
    return dst


def _carve_restricted_ground_slice(sb: StructureBuilder, cx: int, y0: int, z: int, *, carpet: str = "minecraft:red_carpet") -> None:
    """Draw one 9x11 cross-section slice of a Restricted Archive Ground Corridor."""
    for dx in range(-4, 5):
        sb.set_block(cx + dx, y0, z, "minecraft:polished_blackstone_bricks")
        if dx in (-4, 4):
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:polished_blackstone_bricks")
        elif dx == 0:
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:crying_obsidian" if z % 4 == 0 else "minecraft:obsidian")
        else:
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:polished_blackstone")

    for y in range(y0 + 2, y0 + 9):
        for dx in range(-3, 4):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    for dx in (-1, 0, 1):
        sb.set_block(cx + dx, y0 + 2, z, carpet)

    for y in range(y0 + 2, y0 + 10):
        blk = "minecraft:chiseled_polished_blackstone" if y in (y0 + 2, y0 + 5, y0 + 8) else "minecraft:polished_blackstone_bricks"
        sb.set_block(cx - 4, y, z, blk)
        sb.set_block(cx + 4, y, z, blk)

    sb.set_block(cx - 3, y0 + 6, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 3, y0 + 6, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx - 3, y0 + 7, z, "minecraft:polished_blackstone_bricks")
    sb.set_block(cx + 3, y0 + 7, z, "minecraft:polished_blackstone_bricks")
    sb.set_block(cx - 2, y0 + 7, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 7, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in (-3, -2, 2, 3):
        sb.set_block(cx + dx, y0 + 8, z, "minecraft:polished_blackstone_bricks")
    sb.set_block(cx - 1, y0 + 8, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 8, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in range(-4, 5):
        sb.set_block(cx + dx, y0 + 9, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(cx + dx, y0 + 10, z, "minecraft:deepslate_tiles")


def _carve_restricted_gallery_slice(sb: StructureBuilder, cx: int, y0: int, z: int, *, carpet: str = "minecraft:red_carpet") -> None:
    """Draw one 7x11 cross-section slice of a Restricted Archive Upper Gallery Corridor."""
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(cx + dx, y0 + 1, z, "minecraft:polished_blackstone_bricks" if dx in (-3, 3) else "minecraft:crimson_planks")
    for y in range(y0 + 2, y0 + 9):
        for dx in range(-2, 3):
            sb.set_block(cx + dx, y, z, "minecraft:air")
    sb.set_block(cx, y0 + 2, z, carpet)
    for y in range(y0 + 2, y0 + 10):
        sb.set_block(cx - 3, y, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(cx + 3, y, z, "minecraft:polished_blackstone_bricks")
    sb.set_block(cx - 2, y0 + 6, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 6, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in (-2, 2):
        sb.set_block(cx + dx, y0 + 7, z, "minecraft:polished_blackstone_bricks")
    sb.set_block(cx - 1, y0 + 7, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 7, z, "minecraft:polished_blackstone_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0 + 8, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(cx + dx, y0 + 9, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(cx + dx, y0 + 10, z, "minecraft:polished_blackstone_brick_slab", {"type": "bottom", "waterlogged": "false"})


def _build_restricted_hub_shell(sb: StructureBuilder, rng: random.Random) -> None:
    """Build heavy oppressive 21x27x21 Blackstone & Iron-Bar Restricted Hub shell with 8 standard sockets."""
    # Foundation & Floor 1 (Y=0..1)
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            sb.set_block(x, 0, z, "minecraft:polished_blackstone_bricks")
            sb.set_block(x, 1, z, "minecraft:polished_blackstone" if (x + z) % 2 == 0 else "minecraft:deepslate_tiles")
            for y in range(2, HUB_H - 2):
                sb.set_block(x, y, z, "minecraft:air")

    # Outer heavy blackstone fortress walls + red/purple stained lancets
    for y in range(1, HUB_H - 2):
        for i in range(HUB_SIZE):
            for x, z in ((i, 0), (i, HUB_SIZE - 1), (0, i), (HUB_SIZE - 1, i)):
                if y == 1:
                    sb.set_block(x, y, z, "minecraft:polished_blackstone_bricks")
                elif i in (0, 5, 15, HUB_SIZE - 1):
                    sb.set_block(x, y, z, "minecraft:chiseled_polished_blackstone" if y % 4 == 2 else "minecraft:polished_blackstone_bricks")
                elif i in (2, 3, 17, 18) and (3 <= y <= 7 or 14 <= y <= 18):
                    sb.set_block(x, y, z, "minecraft:red_stained_glass_pane" if y % 2 == 1 else "minecraft:purple_stained_glass_pane")
                else:
                    sb.set_block(x, y, z, "minecraft:cracked_polished_blackstone_bricks" if rng.random() < 0.22 else "minecraft:polished_blackstone_bricks")

    # Heavy coffered blackstone & crying-obsidian vault roof (Y=25..26)
    for x in range(HUB_SIZE):
        for z in range(HUB_SIZE):
            sb.set_block(x, 25, z, "minecraft:polished_blackstone_bricks")
            is_rim = x in (0, HUB_SIZE - 1) or z in (0, HUB_SIZE - 1)
            sb.set_block(x, 26, z, "minecraft:crying_obsidian" if (is_rim and (x + z) % 3 == 0) else "minecraft:deepslate_tiles")

    # Upper Gallery perimeter iron-bar catwalk balcony (Y=11..12, outer 4-block ring)
    for x in range(1, HUB_SIZE - 1):
        for z in range(1, HUB_SIZE - 1):
            on_ring = (x <= 4 or x >= HUB_SIZE - 5 or z <= 4 or z >= HUB_SIZE - 5)
            if on_ring:
                sb.set_block(x, 11, z, "minecraft:polished_blackstone_bricks")
                sb.set_block(x, 12, z, "minecraft:crimson_planks" if (x + z) % 2 == 0 else "minecraft:polished_blackstone")
                is_inner_edge = (
                    (x in (4, HUB_SIZE - 5) and 4 <= z <= HUB_SIZE - 5)
                    or (z in (4, HUB_SIZE - 5) and 4 <= x <= HUB_SIZE - 5)
                )
                if is_inner_edge:
                    sb.set_block(x, 13, z, "minecraft:iron_bars")

    # Carve all 4 Ground Arches (Y=0..10) & 4 Gallery Arches (Y=11..21) in Restricted Blackstone style
    g_sl = StructureBuilder(9, 11, 2, name="_tmp_rg")
    u_sl = StructureBuilder(7, 11, 2, name="_tmp_ru")
    for zz in (0, 1):
        _carve_restricted_ground_slice(g_sl, 4, 0, zz)
        _carve_restricted_gallery_slice(u_sl, 3, 0, zz)

    sb.paste_from(g_sl, HCX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, HCX - 4, 0, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(g_sl, HUB_SIZE - 2, 0, HCZ - 4, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, HCZ - 4, rot_cw=3)

    sb.paste_from(u_sl, HCX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_sl, HCX - 3, 11, HUB_SIZE - 2, rot_cw=2)
    sb.paste_from(u_sl, HUB_SIZE - 2, 11, HCZ - 3, rot_cw=1)
    sb.paste_from(u_sl, 0, 11, HCZ - 3, rot_cw=3)

    # Place 8 standard Jigsaw sockets (compatible with both Jigsaw & Macro-Grid!)
    for (jx, jz, orient) in ((HCX, 0, "north_up"), (HCX, HUB_SIZE - 1, "south_up"), (HUB_SIZE - 1, HCZ, "east_up"), (0, HCZ, "west_up")):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(jx, 13, jz, orient, name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN)


def _add_restricted_ladder(sb: StructureBuilder, px: int, pz: int) -> None:
    """Install a blackstone pillar + vertical ladder linking Floor 1 to Floor 2 catwalk."""
    for y in range(1, 13):
        sb.set_block(px, y, pz, "minecraft:polished_blackstone_bricks")
    lx = px + (1 if px < HCX else -1)
    facing = "east" if px < HCX else "west"
    for y in range(2, 13):
        sb.set_block(lx, y, pz, "minecraft:ladder", {"facing": facing, "waterlogged": "false"})
    sb.set_block(lx, 13, pz, "minecraft:air")
    sb.set_block(px, 13, pz, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})


# =============================================================================
# 4 RESTRICTED ARCHIVE MEDIUM HUBS (21x27x21)
# =============================================================================

def build_prison_containment() -> StructureBuilder:
    """Restricted Hub 1: 违禁旅客关押区 — 4 corner iron-barred rune cells + central soul-fire panopticon."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="restricted/prison_containment")
    rng = random.Random(40101)
    _build_restricted_hub_shell(sb, rng)

    # 4 Corner Iron-Barred Detention Cells on Floor 1 (NW, NE, SW, SE)
    cells = [(2, 2, 1, 1), (14, 2, -1, 1), (2, 14, 1, -1), (14, 14, -1, -1)]
    for x0, z0, sx, sz in cells:
        for dx in range(5):
            for dz in range(5):
                x, z = x0 + dx, z0 + dz
                on_inner_x = (dx == 4 and sx > 0) or (dx == 0 and sx < 0)
                on_inner_z = (dz == 4 and sz > 0) or (dz == 0 and sz < 0)
                if on_inner_x or on_inner_z:
                    for y in range(2, 6):
                        is_corner = on_inner_x and on_inner_z
                        if is_corner:
                            sb.set_block(x, y, z, "minecraft:crying_obsidian" if y in (2, 5) else "minecraft:polished_blackstone_bricks")
                        else:
                            sb.set_block(x, y, z, "minecraft:iron_bars")
                    sb.set_block(x, 6, z, "minecraft:polished_blackstone_bricks")
        # Cell interior: stone cot, hanging chain shackle & dim red candle
        cx = x0 + (1 if sx > 0 else 3)
        cz = z0 + (1 if sz > 0 else 3)
        sb.set_block(cx, 2, cz, "minecraft:polished_blackstone_slab", {"type": "bottom", "waterlogged": "false"})
        sb.set_block(cx + sx, 2, cz, "minecraft:polished_blackstone")
        sb.set_block(cx + sx, 3, cz, "minecraft:red_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
        sb.set_block(cx, 5, cz + sz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Central Panopticon Guard Inspection Ring + Soul-Fire Brazier (x=HCX-2..HCX+2, z=HCZ-2..HCZ+2)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 or abs(dz) == 2:
                sb.set_block(HCX + dx, 1, HCZ + dz, "minecraft:gilded_blackstone" if (dx == 0 or dz == 0) else "minecraft:obsidian")
    sb.set_block(HCX, 2, HCZ, "minecraft:soul_campfire", {"facing": "south", "lit": "true", "signal_fire": "false", "waterlogged": "false"})
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(HCX + dx, 2, HCZ + dz, "minecraft:iron_bars")

    # Suspended Solitary Containment Cage hanging from roof at Y=15..19 over center!
    for y in range(20, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(HCX + dx, 15, HCZ + dz, "minecraft:polished_blackstone_bricks")
            sb.set_block(HCX + dx, 19, HCZ + dz, "minecraft:polished_blackstone_bricks")
            if abs(dx) == 1 or abs(dz) == 1:
                for y in (16, 17, 18):
                    sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:iron_bars")
    sb.set_block(HCX, 18, HCZ, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    # Detention log lectern on Floor 2 watchtower balcony
    prison_book = make_written_book_nbt(
        "违禁旅客收押名录",
        "禁书区典狱长",
        [
            "凡私撕书页、偷携火种、或擅闯密室档案者，均暂押于此。\n\n待司书长审定罚期后，逐出归途门径。",
        ],
    )
    sb.set_block(HCX, 13, 3, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=prison_book)
    _add_restricted_ladder(sb, 3, HCZ - 4)
    sb.auto_connect()
    return sb


def build_guard_quarters() -> StructureBuilder:
    """Restricted Hub 2: 守卫休息室 — duty desk, weapon/armor lockers, soul hearth & upper bunk gallery."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="restricted/guard_quarters")
    rng = random.Random(40102)
    _build_restricted_hub_shell(sb, rng)

    # Central Guard Duty Table & Crimson Dining Benches
    for dx in (-2, -1, 0, 1, 2):
        sb.set_block(HCX + dx, 2, HCZ, "minecraft:crimson_planks")
        if dx in (-2, 2):
            sb.set_block(HCX + dx, 3, HCZ, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})
        elif dx == 0:
            sb.set_block(HCX, 3, HCZ, "minecraft:red_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
        sb.set_block(HCX + dx, 2, HCZ - 2, "minecraft:crimson_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        sb.set_block(HCX + dx, 2, HCZ + 2, "minecraft:crimson_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Armory & Equipment Racks on West & East flanks (anvils, grindstones, barrels, iron-bar lockers)
    for sz in (-4, 4):
        sb.set_block(4, 2, HCZ + sz, "minecraft:anvil", {"facing": "east"})
        sb.set_block(4, 2, HCZ + sz + (1 if sz < 0 else -1), "minecraft:grindstone", {"face": "floor", "facing": "east"})
        sb.set_block(16, 2, HCZ + sz, "minecraft:barrel", {"facing": "west", "open": "false"})
        sb.set_block(16, 3, HCZ + sz, "minecraft:barrel", {"facing": "west", "open": "false"})
        sb.set_block(16, 2, HCZ + sz + (1 if sz < 0 else -1), "minecraft:chest", {"facing": "west", "type": "single", "waterlogged": "false"})

    # Guard Warm Hearth (SE corner pier)
    sb.set_block(16, 2, 16, "minecraft:campfire", {"facing": "west", "lit": "true", "signal_fire": "false", "waterlogged": "false"})
    sb.set_block(15, 2, 16, "minecraft:iron_bars")
    sb.set_block(16, 2, 15, "minecraft:iron_bars")

    # Upper Gallery Guard Bunks (red & black wool mattresses on crimson wood frames + footlockers!)
    bunk_coords = [(2, 3), (2, 15), (17, 3), (17, 15)]
    for bx, bz in bunk_coords:
        for dz in (0, 1, 2):
            sb.set_block(bx, 13, bz + dz, "minecraft:red_wool" if dz > 0 else "minecraft:black_wool")
        sb.set_block(bx + (1 if bx < 10 else -1), 13, bz, "minecraft:barrel", {"facing": "up", "open": "false"})

    duty_book = make_written_book_nbt(
        "禁书区巡夜值守表",
        "守卫队长",
        [
            "子时：检查铁栅与封印符文。\n寅时：巡视机关室红石核心。\n辰时：清点锁链库房存货。",
        ],
    )
    sb.set_block(HCX, 13, 17, "minecraft:lectern", {"facing": "north", "has_book": "true", "powered": "false"}, nbt=duty_book)

    # Overhead iron chandelier
    for y in range(18, 25):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(HCX, 17, HCZ, "minecraft:iron_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(HCX + dx, 17, HCZ + dz, "minecraft:iron_bars")
        sb.set_block(HCX + dx, 16, HCZ + dz, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    _add_restricted_ladder(sb, 3, 16)
    sb.auto_connect()
    return sb


def build_mechanism_chamber() -> StructureBuilder:
    """Restricted Hub 3: 机关室 — towering central redstone-and-iron clockwork piston core & counterweights."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="restricted/mechanism_chamber")
    rng = random.Random(40103)
    _build_restricted_hub_shell(sb, rng)

    # Central Towering Arcane-Mechanical Redstone & Copper Clockwork Core (Y=2..22!)
    for y in range(2, 23):
        if y % 3 == 0:
            sb.set_block(HCX, y, HCZ, "minecraft:redstone_block")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:redstone_lamp", {"lit": "true"})
                sb.set_block(HCX + dx * 2, y, HCZ + dz * 2, "minecraft:piston", {"facing": "east" if dx > 0 else ("west" if dx < 0 else ("south" if dz > 0 else "north")), "extended": "false"})
        elif y % 3 == 1:
            sb.set_block(HCX, y, HCZ, "minecraft:iron_block")
            for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:observer", {"facing": "up", "powered": "false"})
        else:
            sb.set_block(HCX, y, HCZ, "minecraft:waxed_copper_block")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sb.set_block(HCX + dx, y, HCZ + dz, "minecraft:hopper", {"enabled": "true", "facing": "down"})

    # Four Heavy Hanging Iron Counterweights on vertical chains at diagonals (HCX+-5, HCZ+-5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            wx, wz = HCX + sx * 5, HCZ + sz * 5
            base_y = 6 if (sx * sz > 0) else 15
            for y in range(base_y + 2, 25):
                sb.set_block(wx, y, wz, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(wx, base_y, wz, "minecraft:iron_block")
            sb.set_block(wx, base_y + 1, wz, "minecraft:chiseled_polished_blackstone")
            sb.set_block(wx, base_y - 1, wz, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
            # Floor socket pad directly underneath each counterweight
            sb.set_block(wx, 1, wz, "minecraft:gilded_blackstone")

    # Control Console Lectern on Floor 1
    mech_book = make_written_book_nbt(
        "封印机关维护手册",
        "机关司书",
        [
            "主轴红石核心维系整座禁书区的暗门与符文锁。\n\n切勿擅自拆除配重铁块，以免触发全廊封锁。",
        ],
    )
    sb.set_block(HCX, 2, HCZ + 5, "minecraft:lectern", {"facing": "north", "has_book": "true", "powered": "false"}, nbt=mech_book)
    _add_restricted_ladder(sb, 17, 16)
    sb.auto_connect()
    return sb


def build_chains_iron_storage() -> StructureBuilder:
    """Restricted Hub 4: 铁栅栏和锁链的堆放储存室 — stacked iron-bar cages, dense hanging chain curtains & freight hoist."""
    sb = StructureBuilder(HUB_SIZE, HUB_H, HUB_SIZE, name="restricted/chains_iron_storage")
    rng = random.Random(40104)
    _build_restricted_hub_shell(sb, rng)

    # 4 Towering Floor-to-Ceiling Warehouse Racks packed with iron_bars, iron_blocks, anvils, barrels & hanging chains!
    rack_zones = [(3, 3), (15, 3), (3, 15), (15, 15)]
    for rx0, rz0 in rack_zones:
        for dx in range(3):
            for dz in range(3):
                x, z = rx0 + dx, rz0 + dz
                # Corner dark-oak/blackstone rack uprights
                if dx in (0, 2) and dz in (0, 2):
                    for y in range(2, 10):
                        sb.set_block(x, y, z, "minecraft:polished_basalt", {"axis": "y"})
                else:
                    # Shelf layers at Y=2, 5, 8 stocked with iron bars, iron blocks, barrels, cauldrons & anvils!
                    sb.set_block(x, 2, z, rng.choice(("minecraft:iron_block", "minecraft:barrel", "minecraft:cauldron", "minecraft:iron_bars")))
                    sb.set_block(x, 3, z, "minecraft:iron_bars" if (dx + dz) % 2 == 0 else "minecraft:chain")
                    sb.set_block(x, 5, z, "minecraft:polished_blackstone_slab", {"type": "top", "waterlogged": "false"})
                    sb.set_block(x, 6, z, "minecraft:iron_bars" if rng.random() < 0.6 else "minecraft:iron_block")
                    sb.set_block(x, 7, z, "minecraft:iron_bars")
                    sb.set_block(x, 8, z, "minecraft:polished_blackstone_slab", {"type": "top", "waterlogged": "false"})
                    sb.set_block(x, 9, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Central Overhead Crane Beam & Suspended Freight Hoist loaded with iron blocks & bundled iron bars!
    for x in range(5, 16):
        sb.set_block(x, 22, HCZ, "minecraft:polished_blackstone_bricks")
        sb.set_block(x, 23, HCZ, "minecraft:iron_block" if x in (7, 10, 13) else "minecraft:polished_blackstone_bricks")
    # Dense decorative curtains of hanging iron chains descending from the ceiling beam!
    for cx_c in (6, 8, 12, 14):
        for y in range(13, 22):
            sb.set_block(cx_c, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    # Central hoisted iron-and-bar cargo pallet hovering at Y=7..9
    for y in range(10, 22):
        sb.set_block(HCX, y, HCZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(HCX + dx, 7, HCZ + dz, "minecraft:crimson_planks")
            if abs(dx) + abs(dz) <= 1:
                sb.set_block(HCX + dx, 8, HCZ + dz, "minecraft:iron_block" if (dx == 0 and dz == 0) else "minecraft:iron_bars")
    sb.set_block(HCX, 9, HCZ, "minecraft:iron_block")
    # Floor loading crate pallets directly below hoist
    sb.set_block(HCX - 2, 2, HCZ, "minecraft:anvil", {"facing": "south"})
    sb.set_block(HCX + 2, 2, HCZ, "minecraft:iron_block")
    sb.set_block(HCX + 2, 3, HCZ, "minecraft:iron_bars")

    # Warehouse manifest lectern on Floor 2 gantry
    inv_book = make_written_book_nbt(
        "禁锢器械入库清单",
        "库房司书",
        [
            "精锻铁栅栏：三千二百组。\n符文重锁链：一千八百丈。\n备用封印黑曜石：四百方。",
        ],
    )
    sb.set_block(3, 13, HCZ, "minecraft:lectern", {"facing": "east", "has_book": "true", "powered": "false"}, nbt=inv_book)
    _add_restricted_ladder(sb, 17, 4)
    sb.auto_connect()
    return sb


# =============================================================================
# RESTRICTED VAULT CORE + FULL RESTRICTED ARMS + STYLE-TRANSITION ARMS + CAPS
# =============================================================================

def _build_restricted_vault_core() -> StructureBuilder:
    """9x22x9 Double-Decker Blackstone & Iron-Bar Crossroad Core for non-hub tiles inside a Restricted Wing."""
    sb = StructureBuilder(9, 22, 9, name="rooms/restricted_vault_core")
    # Floor 1 (Y=0..10)
    for x in range(9):
        for z in range(9):
            sb.set_block(x, 0, z, "minecraft:polished_blackstone_bricks")
            sb.set_block(x, 1, z, "minecraft:polished_blackstone")
            sb.set_block(x, 9, z, "minecraft:polished_blackstone_bricks")
            sb.set_block(x, 10, z, "minecraft:deepslate_tiles")
            if x in (0, 8) and z in (0, 8):
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:crying_obsidian" if y in (2, 5, 8) else "minecraft:polished_blackstone_bricks")
            else:
                for y in range(2, 9):
                    sb.set_block(x, y, z, "minecraft:air")
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            sb.set_block(4 + dx, 2, 4 + dz, "minecraft:red_carpet")
    sb.set_block(4, 8, 4, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(4, 7, 4, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    g_sl = StructureBuilder(9, 11, 1, name="_tmp_vcg")
    _carve_restricted_ground_slice(g_sl, 4, 0, 0)
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=0)
    sb.paste_from(g_sl, 0, 0, 8, rot_cw=2)
    sb.paste_from(g_sl, 8, 0, 0, rot_cw=1)
    sb.paste_from(g_sl, 0, 0, 0, rot_cw=3)

    # Floor 2 (Y=11..21, centered 7x11x7 at x=1..7, z=1..7)
    for x in range(1, 8):
        for z in range(1, 8):
            sb.set_block(x, 11, z, "minecraft:polished_blackstone_bricks")
            sb.set_block(x, 12, z, "minecraft:crimson_planks")
            sb.set_block(x, 20, z, "minecraft:polished_blackstone_bricks")
            sb.set_block(x, 21, z, "minecraft:polished_blackstone_brick_slab", {"type": "bottom", "waterlogged": "false"})
            if x in (1, 7) and z in (1, 7):
                for y in range(13, 20):
                    sb.set_block(x, y, z, "minecraft:polished_blackstone_bricks")
            else:
                for y in range(13, 20):
                    sb.set_block(x, y, z, "minecraft:air")
    sb.set_block(4, 13, 4, "minecraft:red_carpet")
    sb.set_block(4, 19, 4, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(4, 18, 4, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})

    u_sl = StructureBuilder(7, 11, 1, name="_tmp_vcu")
    _carve_restricted_gallery_slice(u_sl, 3, 0, 0)
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=0)
    sb.paste_from(u_sl, 1, 11, 7, rot_cw=2)
    sb.paste_from(u_sl, 7, 11, 1, rot_cw=1)
    sb.paste_from(u_sl, 1, 11, 1, rot_cw=3)

    sb.auto_connect()
    return sb


def _build_restricted_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Full Restricted Archive Ground Corridor (9x11xlength, red carpet, iron-caged shelves)."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_rgarm_{length}")
    rng = random.Random(seed)
    cx = 4
    for z in range(length):
        _carve_restricted_ground_slice(sb, cx, 0, z, carpet="minecraft:red_carpet")
        if z in (0, length - 1):
            continue
        is_rib = (z % 4 == 2)
        for y in range(2, 6):
            if is_rib:
                sb.set_block(1, y, z, "minecraft:crying_obsidian" if y == 2 else "minecraft:polished_basalt", None if y == 2 else {"axis": "y"})
                sb.set_block(7, y, z, "minecraft:crying_obsidian" if y == 2 else "minecraft:polished_basalt", None if y == 2 else {"axis": "y"})
            else:
                # Forbidden books locked behind iron bars!
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 7, y, z, "west", rng)
                if y in (3, 4):
                    sb.set_block(2, y, z, "minecraft:iron_bars")
                    sb.set_block(6, y, z, "minecraft:iron_bars")
        if is_rib:
            sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(cx, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        elif z % 4 == 0:
            # Hanging decorative chains along edges
            sb.set_block(2, 7, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(6, 7, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def _build_restricted_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Full Restricted Archive Upper Gallery Corridor (7x11xlength)."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_ruarm_{length}")
    for z in range(length):
        _carve_restricted_gallery_slice(sb, 3, 0, z, carpet="minecraft:red_carpet")
        if z in (0, length - 1):
            continue
        if z % 4 == 2:
            for xs in (0, 6):
                for y in range(3, 7):
                    sb.set_block(xs, y, z, "minecraft:red_stained_glass_pane" if y in (4, 5) else "minecraft:iron_bars")
        elif z % 4 == 0:
            sb.set_block(3, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def _swap_preserving_props(sb: StructureBuilder, x: int, y: int, z: int, new_block: str) -> None:
    """Replace block name at (x, y, z) while preserving its existing blockstate properties (e.g. stairs facing/half)."""
    cell = sb._blocks.get((x, y, z))
    props = dict(cell.props) if (cell is not None and cell.props) else None
    sb.set_block(x, y, z, new_block, props)


def _apply_ground_transition_gradient(sb: StructureBuilder, length: int, seam_z: int) -> None:
    """Apply organic blackstone/deepslate dithering gradient outward from `seam_z` into the Normal side (z < seam_z).

    Mirrors the handcrafted gradient in `overrides/structures/arms/trans_u20_e.nbt`:
    - d=0 (checkpoint seam): subtle 1-block deepslate bleed into the blackstone floor.
    - d=1..5 (moving into Normal side, strictly z > 0 so z=0 outer edge stays 100% Normal):
      - Exposed floor strips (x=2, 6) taper from blackstone back to polished_deepslate.
      - Outer jamb walls (x=0, 8) stagger y=3,5 -> y=2,4 -> y=2 into blackstone/chiseled_blackstone.
      - Vaulted arch stairs (y=6,7,8) alternate diagonally in a spiral dither.
      - Ceiling apex keystone (x=4, y=9) pulses at d=1 and d=3.
    """
    # d=0: subtle Normal bleed into checkpoint floor
    sb.set_block(2, 1, seam_z, "minecraft:polished_deepslate")

    # d=1..5 outward into Normal Library (never touch z=0 outer boundary)
    floor_pattern: dict[int, tuple[int, ...]] = {
        1: (2, 6),
        2: (2, 5),
        3: (6,),
        4: (2,),
        5: (6,),
    }
    wall_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((3, "minecraft:polished_blackstone_bricks"), (5, "minecraft:chiseled_polished_blackstone")),
        2: ((2, "minecraft:polished_blackstone_bricks"), (4, "minecraft:polished_blackstone_bricks")),
        3: ((2, "minecraft:polished_blackstone_bricks"),),
    }
    stair_pattern: dict[int, tuple[tuple[int, int], ...]] = {
        1: ((1, 6), (6, 7), (3, 8)),
        2: ((7, 6), (2, 7), (5, 8)),
        3: ((1, 6), (6, 7), (3, 8)),
        4: ((7, 6), (2, 7)),
        5: ((1, 6),),
    }
    for d in range(1, 6):
        z = seam_z - d
        if z <= 0:
            break
        for fx in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, "minecraft:polished_blackstone")
        for wy, wblk in wall_pattern.get(d, ()):
            sb.set_block(0, wy, z, wblk)
            sb.set_block(8, wy, z, wblk)
        for sx, sy in stair_pattern.get(d, ()):
            _swap_preserving_props(sb, sx, sy, z, "minecraft:polished_blackstone_brick_stairs")
        if d in (1, 3):
            sb.set_block(4, 9, z, "minecraft:chiseled_polished_blackstone")


def _apply_gallery_transition_gradient(sb: StructureBuilder, mid: int) -> None:
    """Apply exact handcrafted blackstone/crimson gradient from `overrides/structures/arms/trans_u20_e.nbt`.

    Canonical North-facing coordinates (width 7: x=0..6, checkpoint at z=mid, Normal side z < mid):
    - d=0 (z=mid): 1-block dark_oak_planks bleed at (x=2, y=1).
    - d=1..5 (z=mid-1..mid-5, strictly z > 0):
      - Floor (y=1): crimson_planks taper (2,4) -> (1,5) -> (1,) -> (4,) -> (2,).
      - Walls (x=0,6): d=1 y=3,5 (bricks, chiseled), d=2 y=2,4 (bricks), d=3 y=2 (bricks).
      - Arch stairs (y=6,7): alternating diagonal dither for d=1..4.
    """
    # d=0: subtle Normal bleed into checkpoint floor
    sb.set_block(2, 1, mid, "minecraft:dark_oak_planks")

    floor_pattern: dict[int, tuple[int, ...]] = {
        1: (2, 4),
        2: (1, 5),
        3: (1,),
        4: (4,),
        5: (2,),
    }
    wall_pattern: dict[int, tuple[tuple[int, str], ...]] = {
        1: ((3, "minecraft:polished_blackstone_bricks"), (5, "minecraft:chiseled_polished_blackstone")),
        2: ((2, "minecraft:polished_blackstone_bricks"), (4, "minecraft:polished_blackstone_bricks")),
        3: ((2, "minecraft:polished_blackstone_bricks"),),
    }
    stair_pattern: dict[int, tuple[tuple[int, int], ...]] = {
        1: ((1, 6), (4, 7)),
        2: ((5, 6), (2, 7)),
        3: ((1, 6), (4, 7)),
        4: ((5, 6), (2, 7)),
    }
    for d in range(1, 6):
        z = mid - d
        if z <= 0:
            break
        for fx in floor_pattern.get(d, ()):
            sb.set_block(fx, 1, z, "minecraft:crimson_planks")
        for wy, wblk in wall_pattern.get(d, ()):
            sb.set_block(0, wy, z, wblk)
            sb.set_block(6, wy, z, wblk)
        for sx, sy in stair_pattern.get(d, ()):
            _swap_preserving_props(sb, sx, sy, z, "minecraft:polished_blackstone_brick_stairs")


def _build_transition_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Style-Transition Checkpoint Corridor (9x11xlength).

    z = 0 (OUTER boundary facing Normal Library): 100% Normal Library style (deepslate + green_carpet)!
    z = mid (CHECKPOINT GATE): Rune-sealed crying_obsidian & iron_bars portcullis + warning lectern!
    z = length-1 (INNER end facing Restricted Hub/Vault): 100% Restricted Archive style (blackstone + red_carpet)!
    """
    sb = StructureBuilder(9, 11, length, name=f"_tmp_tgarm_{length}")
    rng = random.Random(seed)
    cx = 4
    mid = length // 2
    warn_book = make_written_book_nbt(
        "禁书区警戒通告",
        "司书议会",
        [
            "前方即步入【禁书区与密室档案馆】。\n\n此处封存危险与诅咒典籍，未经司书长许可严禁擅动铁栅后的卷宗。",
        ],
    )
    for z in range(length):
        if z < mid - 1:
            # Outer Normal Library segment (flush green_carpet at z=0!)
            carve_ground_arch_slice(sb, cx, 0, z, carpet_center=True)
            if z > 0:
                for y in range(2, 6):
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                    place_bookshelf_block(sb, 7, y, z, "west", rng)
                if z == 2:
                    sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
                    sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        elif z <= mid + 1:
            # Dramatic Rune-Sealed Iron Portcullis Checkpoint Gate!
            _carve_restricted_ground_slice(sb, cx, 0, z, carpet="minecraft:gray_carpet")
            if z == mid:
                # Heavy crying_obsidian & gilded_blackstone rune portal arch + half-raised iron_bars portcullis (Y=6..8)!
                for y in range(2, 9):
                    sb.set_block(1, y, z, "minecraft:crying_obsidian" if y in (2, 5, 8) else "minecraft:gilded_blackstone")
                    sb.set_block(7, y, z, "minecraft:crying_obsidian" if y in (2, 5, 8) else "minecraft:gilded_blackstone")
                for dx in (-2, -1, 0, 1, 2):
                    sb.set_block(cx + dx, 6, z, "minecraft:iron_bars")
                    sb.set_block(cx + dx, 7, z, "minecraft:iron_bars")
                sb.set_block(cx - 2, 2, z, "minecraft:polished_blackstone")
                sb.set_block(cx - 2, 3, z, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})
                sb.set_block(cx + 2, 2, z, "minecraft:lectern", {"facing": "west", "has_book": "true", "powered": "false"}, nbt=warn_book)
        else:
            # Inner Restricted Archive segment (flush red_carpet at z=length-1!)
            _carve_restricted_ground_slice(sb, cx, 0, z, carpet="minecraft:red_carpet")
            if z < length - 1:
                for y in range(2, 6):
                    place_bookshelf_block(sb, 1, y, z, "east", rng)
                    place_bookshelf_block(sb, 7, y, z, "west", rng)
                    if y in (3, 4):
                        sb.set_block(2, y, z, "minecraft:iron_bars")
                        sb.set_block(6, y, z, "minecraft:iron_bars")
                if z == length - 3:
                    sb.set_block(cx, 8, z, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
                    sb.set_block(cx, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    _apply_ground_transition_gradient(sb, length, mid - 1)
    sb.auto_connect()
    return sb


def _build_transition_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Canonical North-facing Style-Transition Upper Gallery Corridor (7x11xlength).

    z = 0 (OUTER boundary): 100% Normal Library gallery (green_carpet + warm deepslate/dark oak).
    z = mid: Iron-bar & crying_obsidian aerial checkpoint gate.
    z = length-1 (INNER end): 100% Restricted Archive gallery (red_carpet + blackstone + crimson).
    """
    sb = StructureBuilder(7, 11, length, name=f"_tmp_tuarm_{length}")
    mid = length // 2
    for z in range(length):
        if z < mid:
            carve_gallery_arch_slice(sb, 3, 0, z, carpet_center=True)
            if z == 2:
                sb.set_block(3, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        elif z == mid:
            _carve_restricted_gallery_slice(sb, 3, 0, z, carpet="minecraft:gray_carpet")
            for y in range(2, 7):
                sb.set_block(1, y, z, "minecraft:crying_obsidian" if y in (2, 5) else "minecraft:iron_bars")
                sb.set_block(5, y, z, "minecraft:crying_obsidian" if y in (2, 5) else "minecraft:iron_bars")
            for dx in (-1, 0, 1):
                sb.set_block(3 + dx, 6, z, "minecraft:iron_bars")
            sb.set_block(3, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _carve_restricted_gallery_slice(sb, 3, 0, z, carpet="minecraft:red_carpet")
            if z == length - 3:
                sb.set_block(3, 7, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    _apply_gallery_transition_gradient(sb, mid)
    sb.auto_connect()
    return sb


def _build_restricted_ground_cap() -> StructureBuilder:
    """9x11x3 Sealed Blackstone & Iron-Bar Rune Gate Cap (docking open face at z=2, sealed wall at z=0)."""
    sb = StructureBuilder(9, 11, 3, name="_tmp_rgcap")
    _carve_restricted_ground_slice(sb, 4, 0, 2)
    _carve_restricted_ground_slice(sb, 4, 0, 1)
    for x in range(9):
        for y in range(11):
            if 2 <= x <= 6 and 3 <= y <= 7:
                sb.set_block(x, y, 0, "minecraft:red_stained_glass_pane" if (x == 4 and y in (4, 5, 6)) else "minecraft:iron_bars")
            else:
                sb.set_block(x, y, 0, "minecraft:crying_obsidian" if (x in (1, 7) and y in (2, 5, 8)) else "minecraft:polished_blackstone_bricks")
    sb.set_block(4, 8, 1, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(4, 7, 1, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def _build_restricted_gallery_cap() -> StructureBuilder:
    """7x11x3 Sealed Blackstone Upper Gallery Cap (docking open face at z=2, sealed wall at z=0)."""
    sb = StructureBuilder(7, 11, 3, name="_tmp_rucap")
    _carve_restricted_gallery_slice(sb, 3, 0, 2)
    _carve_restricted_gallery_slice(sb, 3, 0, 1)
    for x in range(7):
        for y in range(11):
            if 2 <= x <= 4 and 3 <= y <= 6:
                sb.set_block(x, y, 0, "minecraft:red_stained_glass_pane" if x == 3 else "minecraft:iron_bars")
            else:
                sb.set_block(x, y, 0, "minecraft:polished_blackstone_bricks")
    sb.set_block(3, 7, 1, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def build_all_restricted_archives() -> dict[str, StructureBuilder]:
    """Export all 4 Restricted Medium Hubs (both standalone + macro cores), Vault Core, Restricted & Transition Arms, and Caps."""
    out: dict[str, StructureBuilder] = {}

    h_prison = build_prison_containment()
    h_guard = build_guard_quarters()
    h_mech = build_mechanism_chamber()
    h_chains = build_chains_iron_storage()

    # Standalone Jigsaw-compatible hubs + Jigsaw-free cores for macro-grid
    out["restricted/prison_containment"] = h_prison
    out["restricted/guard_quarters"] = h_guard
    out["restricted/mechanism_chamber"] = h_mech
    out["restricted/chains_iron_storage"] = h_chains

    out["rooms/rest_prison_core"] = _rot_copy(h_prison, 0, "rooms/rest_prison_core")
    out["rooms/rest_guard_core"] = _rot_copy(h_guard, 0, "rooms/rest_guard_core")
    out["rooms/rest_mech_core"] = _rot_copy(h_mech, 0, "rooms/rest_mech_core")
    out["rooms/rest_chains_core"] = _rot_copy(h_chains, 0, "rooms/rest_chains_core")
    out["rooms/restricted_vault_core"] = _build_restricted_vault_core()

    # Pre-baked 4-way Full Restricted Arms & Style-Transition Checkpoint Arms (ALL stamped `none none`!)
    rg13 = _build_restricted_ground_arm(13, seed=4101)
    ru13 = _build_restricted_gallery_arm(13, seed=4102)
    rg19 = _build_restricted_ground_arm(19, seed=4103)
    ru20 = _build_restricted_gallery_arm(20, seed=4104)

    tg13 = _build_transition_ground_arm(13, seed=4201)
    tu13 = _build_transition_gallery_arm(13, seed=4202)
    tg19 = _build_transition_ground_arm(19, seed=4203)
    tu20 = _build_transition_gallery_arm(20, seed=4204)

    rg_cap = _build_restricted_ground_cap()
    ru_cap = _build_restricted_gallery_cap()

    for d_name, rot in (("n", 0), ("e", 1), ("s", 2), ("w", 3)):
        out[f"arms/rest_g13_{d_name}"] = _rot_copy(rg13, rot, f"arms/rest_g13_{d_name}")
        out[f"arms/rest_u13_{d_name}"] = _rot_copy(ru13, rot, f"arms/rest_u13_{d_name}")
        out[f"arms/rest_g19_{d_name}"] = _rot_copy(rg19, rot, f"arms/rest_g19_{d_name}")
        out[f"arms/rest_u20_{d_name}"] = _rot_copy(ru20, rot, f"arms/rest_u20_{d_name}")

        out[f"arms/trans_g13_{d_name}"] = _rot_copy(tg13, rot, f"arms/trans_g13_{d_name}")
        out[f"arms/trans_u13_{d_name}"] = _rot_copy(tu13, rot, f"arms/trans_u13_{d_name}")
        out[f"arms/trans_g19_{d_name}"] = _rot_copy(tg19, rot, f"arms/trans_g19_{d_name}")
        out[f"arms/trans_u20_{d_name}"] = _rot_copy(tu20, rot, f"arms/trans_u20_{d_name}")

        out[f"caps_baked/rest_g_cap_{d_name}"] = _rot_copy(rg_cap, rot, f"caps_baked/rest_g_cap_{d_name}")
        out[f"caps_baked/rest_u_cap_{d_name}"] = _rot_copy(ru_cap, rot, f"caps_baked/rest_u_cap_{d_name}")

    return out
