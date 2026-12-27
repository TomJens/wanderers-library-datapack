"""Librarians' & Docents' Outposts (馆员岗哨与管理处 — MC 1.20.1):
A Grand Reading Room variant (35x39x35, 8 standard Jigsaw sockets) serving as the
administrative headquarters of a Library sector:
- Central Octagonal Circulation Desk (借还书登记台) with bells, ledgers & book-return chutes.
- Enclosed Docent Duty Quarters & Offices (馆员值班室) on NW & SE bays + Upper Gallery watch desks.
- Temporary Holding & Disciplinary Detention Area (临时违规者拘留/惩罚区) on NE & SW bays
  (iron-bar holding cells awaiting transfer to the Restricted Archives).
- Full Upper Gallery Mezzanine, Stained-Glass Clerestory Drum & Ribbed Oxidized-Copper Dome.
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

SX, SY, SZ = 35, 39, 35
CX, CZ = 17, 17


def _is_inner_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 14 and az <= 14 and (ax + az) <= 21


def _is_shell_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 15 and az <= 15 and (ax + az) <= 22


def _oct_dist(dx: int, dz: int) -> float:
    ax, az = abs(dx), abs(dz)
    return max(float(ax), float(az), (ax + az) / math.sqrt(2.0))


def _place_chair(sb: StructureBuilder, x: int, y: int, z: int, facing: str, wood: str = "dark_oak") -> None:
    sb.set_block(x, y, z, f"minecraft:{wood}_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})


def build_librarians_outpost() -> StructureBuilder:
    """Build the 35x39x35 Librarians' & Docents' Outpost Grand Hall variant (8 sockets)."""
    sb = StructureBuilder(SX, SY, SZ, name="hall/librarians_outpost")
    rng = random.Random(60101)

    # 1. Octagonal Foundation (Y=0..1) & Clear Double-Story Atrium (Y=2..22)
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not _is_shell_oct(dx, dz):
                continue
            x, z = CX + dx, CZ + dz
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            checker = (dx + dz) % 2 == 0
            sb.set_block(x, 1, z, "minecraft:polished_deepslate" if checker else "minecraft:deepslate_tiles")
            if _is_inner_oct(dx, dz):
                for y in range(2, 23):
                    sb.set_block(x, y, z, "minecraft:air")

    # Cardinal emerald carpet promenades leading into the central circulation ring
    for d in range(-14, 15):
        if abs(d) >= 5:
            for w in (-1, 0, 1):
                sb.set_block(CX + d, 2, CZ + w, "minecraft:green_carpet")
                sb.set_block(CX + w, 2, CZ + d, "minecraft:green_carpet")

    # 2. Octagonal Outer Walls (Y=1..22) with Emerald/Amber Stained-Glass Windows & Gold Trim
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not (_is_shell_oct(dx, dz) and not _is_inner_oct(dx, dz)):
                continue
            x, z = CX + dx, CZ + dz
            is_pilaster = (abs(dx) in (0, 5, 10, 15) and abs(dz) in (0, 5, 10, 15)) or (abs(dx) == 15 and dz % 4 == 0) or (abs(dz) == 15 and dx % 4 == 0)
            for y in range(1, 23):
                if y in (1, 11, 22):
                    sb.set_block(x, y, z, "minecraft:chiseled_deepslate" if (dx + dz) % 2 == 0 else "minecraft:deepslate_bricks")
                elif is_pilaster:
                    sb.set_block(x, y, z, "minecraft:gold_block" if y in (6, 17) else "minecraft:polished_deepslate")
                elif (3 <= y <= 8 or 14 <= y <= 19) and (dx + dz) % 2 == 0:
                    sb.set_block(x, y, z, "minecraft:green_stained_glass" if y % 2 == 0 else "minecraft:yellow_stained_glass")
                else:
                    sb.set_block(x, y, z, "minecraft:deepslate_bricks")

    # 3. Upper Gallery Watch Mezzanine Ring (Y=11..12, 9.5 <= oct_dist <= 14.5)
    for dx in range(-14, 15):
        for dz in range(-14, 15):
            if not _is_inner_oct(dx, dz):
                continue
            od = _oct_dist(dx, dz)
            if 9.8 <= od <= 14.5:
                x, z = CX + dx, CZ + dz
                sb.set_block(x, 11, z, "minecraft:deepslate_bricks")
                sb.set_block(x, 12, z, "minecraft:dark_oak_planks" if (dx + dz) % 2 == 0 else "minecraft:spruce_planks")
                if od < 10.6:
                    sb.set_block(x, 13, z, "minecraft:dark_oak_fence")
                    if (abs(dx) == 10 and dz == 0) or (abs(dz) == 10 and dx == 0) or (abs(dx) == 7 and abs(dz) == 7):
                        sb.set_block(x, 14, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # 4. CENTRAL FEATURE: Grand Octagonal Check-In / Check-Out Circulation Desk (借还书登记台, radius 3..4)
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            ax, az = abs(dx), abs(dz)
            if ax + az > 6:
                continue
            x, z = CX + dx, CZ + dz
            is_ring = (ax == 4 or az == 4 or ax + az == 6)
            # Leave staff entry openings on West & East inner counter gates (dx=+-4, dz=0)
            if is_ring:
                sb.set_block(x, 1, z, "minecraft:gold_block" if (ax == 4 and az == 2) or (az == 4 and ax == 2) else "minecraft:polished_deepslate")
                if not (az == 0 and ax == 4):
                    sb.set_block(x, 2, z, "minecraft:dark_oak_planks" if (dx + dz) % 2 == 0 else "minecraft:chiseled_bookshelf", None if (dx + dz) % 2 == 0 else {"facing": "south" if dz > 0 else ("north" if dz < 0 else ("east" if dx > 0 else "west")), "slot_0_occupied": "true", "slot_1_occupied": "true", "slot_2_occupied": "false", "slot_3_occupied": "true", "slot_4_occupied": "true", "slot_5_occupied": "false"})
                    if (dx, dz) in ((0, -4), (0, 4)):
                        sb.set_block(x, 3, z, "minecraft:bell", {"attachment": "floor", "facing": "north" if dz < 0 else "south", "powered": "false"})
                    elif (ax == 2 and az == 4) or (ax == 4 and az == 2):
                        sb.set_block(x, 3, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
                    else:
                        sb.set_block(x, 3, z, "minecraft:spruce_slab", {"type": "bottom", "waterlogged": "false"})
            else:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks")
                sb.set_block(x, 2, z, "minecraft:cyan_carpet" if (dx + dz) % 2 == 0 else "minecraft:green_carpet")

    # Central Circulation Ledger Pedestal + Book-Return Chute Hoppers & Sorting Barrels inside the counter!
    reg_book = make_written_book_nbt(
        "馆员借还书登记簿",
        "值班总管司书",
        [
            "【借阅须知】\n1. 每次最多借阅三卷，归还请投入东侧回收槽。\n2. 严禁折损、涂鸦或携火入馆。\n3. 违规者将暂押于本处临时拘留室，待司书长签发移送令后押往禁书区。",
        ],
    )
    sb.set_block(CX, 2, CZ, "minecraft:polished_deepslate")
    sb.set_block(CX, 3, CZ, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=reg_book)
    sb.set_block(CX - 2, 2, CZ - 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(CX - 2, 2, CZ + 1, "minecraft:chest", {"facing": "east", "type": "single", "waterlogged": "false"})
    sb.set_block(CX + 2, 2, CZ - 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(CX + 2, 3, CZ - 1, "minecraft:hopper", {"enabled": "true", "facing": "down"})
    sb.set_block(CX + 2, 2, CZ + 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(CX + 2, 3, CZ + 1, "minecraft:hopper", {"enabled": "true", "facing": "down"})
    _place_chair(sb, CX, 2, CZ - 2, "south")
    _place_chair(sb, CX, 2, CZ + 2, "north")

    # 5. DOCENT DUTY QUARTERS (馆员值班室) in NW (-11..-6, -11..-6) & SE (+6..+11, +6..+11) Ground Bays!
    for sign, office_facing in ((-1, "south"), (1, "north")):
        ox0, oz0 = CX + sign * 8, CZ + sign * 8
        # Semi-enclosed dark-oak & cyan-glass office partition walls (with open doorway facing center!)
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                x, z = ox0 + dx, oz0 + dz
                if not _is_inner_oct(x - CX, z - CZ):
                    continue
                on_edge = (abs(dx) == 2 or abs(dz) == 2)
                is_door = (dx == -sign * 2 and dz == 0) or (dz == -sign * 2 and dx == 0)
                if on_edge and not is_door:
                    sb.set_block(x, 2, z, "minecraft:dark_oak_planks")
                    sb.set_block(x, 3, z, "minecraft:cyan_stained_glass_pane" if (dx + dz) % 2 == 0 else "minecraft:dark_oak_log", None if (dx + dz) % 2 == 0 else {"axis": "y"})
                    sb.set_block(x, 4, z, "minecraft:cyan_stained_glass_pane" if (dx + dz) % 2 == 0 else "minecraft:dark_oak_log", None if (dx + dz) % 2 == 0 else {"axis": "y"})
                    sb.set_block(x, 5, z, "minecraft:dark_oak_planks")
                elif not on_edge:
                    sb.set_block(x, 1, z, "minecraft:spruce_planks")
        # Duty Desk, Tea Station, Filing Chest & Rest Bunk inside each Duty Room
        sb.set_block(ox0, 2, oz0, "minecraft:dark_oak_planks")
        sb.set_block(ox0, 3, oz0, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
        sb.set_block(ox0 + sign, 2, oz0, "minecraft:cartography_table" if sign < 0 else "minecraft:barrel")
        sb.set_block(ox0, 2, oz0 + sign, "minecraft:brewing_stand" if sign < 0 else "minecraft:chest")
        _place_chair(sb, ox0 - sign, 2, oz0, "east" if sign < 0 else "west", "spruce")
        # Duty rest bunk (cyan & white wool)
        sb.set_block(ox0 + sign, 2, oz0 - sign, "minecraft:cyan_wool")
        sb.set_block(ox0 + sign, 2, oz0 - sign * 2 if abs(oz0 - sign * 2 - oz0) <= 1 else oz0 + sign, "minecraft:white_wool")

    # 6. TEMPORARY HOLDING & DISCIPLINARY CELLS (临时违规者拘留/惩罚区) in NE (+6..+11, -11..-6) & SW (-11..-6, +6..+11)!
    detain_book = make_written_book_nbt(
        "临时拘留与惩罚登记卡",
        "馆员巡逻队",
        [
            "本拘留区仅用于临时看管违反馆规之旅客（如损毁书页、大声喧哗、私藏禁书）。\n\n经复核属实者，将于次日押送至禁书区关押。",
        ],
    )
    for sx, sz in ((1, -1), (-1, 1)):
        px0, pz0 = CX + sx * 8, CZ + sz * 8
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                x, z = px0 + dx, pz0 + dz
                if not _is_inner_oct(x - CX, z - CZ):
                    continue
                on_edge = (abs(dx) == 2 or abs(dz) == 2)
                if on_edge:
                    is_corner = (abs(dx) == 2 and abs(dz) == 2)
                    for y in range(2, 6):
                        if is_corner:
                            sb.set_block(x, y, z, "minecraft:chiseled_deepslate" if y in (2, 5) else "minecraft:polished_deepslate")
                        else:
                            sb.set_block(x, y, z, "minecraft:iron_bars")
                    sb.set_block(x, 6, z, "minecraft:deepslate_bricks")
                else:
                    sb.set_block(x, 1, z, "minecraft:cobbled_deepslate")
        # Holding bench & dim solitary candle inside cell
        sb.set_block(px0, 2, pz0 + sz, "minecraft:polished_deepslate_slab", {"type": "bottom", "waterlogged": "false"})
        sb.set_block(px0 + sx, 2, pz0, "minecraft:polished_deepslate")
        sb.set_block(px0 + sx, 3, pz0, "minecraft:red_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
        # Guard inspection lectern & warning lantern directly outside cell facing center
        gx, gz = px0 - sx * 3, pz0
        if _is_inner_oct(gx - CX, gz - CZ):
            sb.set_block(gx, 2, gz, "minecraft:lectern", {"facing": "west" if sx > 0 else "east", "has_book": "true", "powered": "false"}, nbt=detain_book)
        lx, lz = px0, pz0 - sz * 3
        if _is_inner_oct(lx - CX, lz - CZ):
            sb.set_block(lx, 2, lz, "minecraft:polished_deepslate")
            sb.set_block(lx, 3, lz, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})

    # 7. Two Sweeping Timber Staircases (North-West flank & South-East flank along outer ring) linking Floor 1 -> Floor 2
    for sign in (1, -1):
        for i in range(10):
            sx_s = CX + sign * 12
            sz_s = CZ - sign * (5 - i)
            if _is_inner_oct(sx_s - CX, sz_s - CZ):
                y_step = 2 + i
                sb.set_block(sx_s, y_step, sz_s, "minecraft:dark_oak_planks")
                for hy in (1, 2, 3):
                    sb.set_block(sx_s, y_step + hy, sz_s, "minecraft:air")

    # Upper Gallery Archive Bookshelves & Docent Observation Desks
    for sx, sz in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        bx, bz = CX + sx * 10, CZ + sz * 9
        if _is_inner_oct(bx - CX, bz - CZ):
            for y in range(13, 18):
                place_bookshelf_block(sb, bx, y, bz, "west" if sx > 0 else "east", rng)
        dx_d, dz_d = CX + sx * 8, CZ + sz * 8
        if _is_inner_oct(dx_d - CX, dz_d - CZ):
            sb.set_block(dx_d, 13, dz_d, "minecraft:dark_oak_planks")
            sb.set_block(dx_d, 14, dz_d, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})

    # 8. Complete Outer Ring Ceiling (Y=22) & Oxidized Copper Mansard Roof (Y=23) bridging outer octagon -> drum!
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not _is_shell_oct(dx, dz):
                continue
            od = _oct_dist(dx, dz)
            x, z = CX + dx, CZ + dz
            if od >= 10.2:
                # Y=22: Solid coffered ceiling & structural ring beam supporting the Clerestory Drum
                is_beam = (abs(dx) <= 1 or abs(dz) <= 1 or abs(abs(dx) - abs(dz)) <= 1 or od <= 11.6 or not _is_inner_oct(dx, dz))
                sb.set_block(x, 22, z, "minecraft:deepslate_bricks" if is_beam else "minecraft:dark_oak_planks")
            if od > 11.6:
                # Y=23: Stepped oxidized/weathered copper exterior mansard roof
                if od >= 14.6:
                    sb.set_block(x, 23, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
                else:
                    sb.set_block(x, 23, z, "minecraft:waxed_weathered_cut_copper" if (dx + dz) % 3 == 0 else "minecraft:waxed_oxidized_cut_copper")

    # 9. Clerestory Drum (Y=23..27) + Ribbed Oxidized-Copper & Brass Dome (Y=28..38) + Sealed Cupola Skylight!
    for y in range(23, 28):
        for dx in range(-12, 13):
            for dz in range(-12, 13):
                od = _oct_dist(dx, dz)
                if 10.2 <= od <= 11.6:
                    is_rib = (abs(dx) <= 1 or abs(dz) <= 1 or abs(abs(dx) - abs(dz)) <= 1)
                    if is_rib or y in (23, 27):
                        sb.set_block(CX + dx, y, CZ + dz, "minecraft:deepslate_bricks")
                    else:
                        sb.set_block(CX + dx, y, CZ + dz, "minecraft:cyan_stained_glass" if y == 25 else "minecraft:green_stained_glass")

    for y in range(28, 38):
        t = (y - 28) / 9.5
        r_outer = max(2.2, 11.6 * math.cos(t * math.pi * 0.48))
        r_inner = max(0.0, r_outer - 1.8)
        for dx in range(-12, 13):
            for dz in range(-12, 13):
                od = _oct_dist(dx, dz)
                if r_inner <= od <= r_outer:
                    is_rib = (abs(dx) <= 1 or abs(dz) <= 1 or abs(abs(dx) - abs(dz)) <= 1)
                    if is_rib:
                        sb.set_block(CX + dx, y, CZ + dz, "minecraft:gold_block" if y in (31, 35) else "minecraft:deepslate_bricks")
                    else:
                        sb.set_block(CX + dx, y, CZ + dz, "minecraft:waxed_oxidized_cut_copper" if (dx + dz + y) % 2 == 0 else "minecraft:waxed_weathered_cut_copper")

    # Seal cupola oculus & top lantern finial (Y=37..38) so zero sky gaps remain
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 3:
                sb.set_block(CX + dx, 37, CZ + dz, "minecraft:gold_block" if (dx == 0 and dz == 0) else "minecraft:yellow_stained_glass")
                if abs(dx) + abs(dz) <= 1:
                    sb.set_block(CX + dx, 38, CZ + dz, "minecraft:gold_block" if (dx == 0 and dz == 0) else "minecraft:waxed_oxidized_cut_copper_slab", None if (dx == 0 and dz == 0) else {"type": "bottom", "waterlogged": "false"})

    # Central Brass-and-Copper Admin Chandelier hanging over the Circulation Desk
    for y in range(20, 36):
        sb.set_block(CX, y, CZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(CX, 19, CZ, "minecraft:gold_block")
    for dx in (-2, -1, 0, 1, 2):
        sb.set_block(CX + dx, 19, CZ, "minecraft:waxed_cut_copper")
        sb.set_block(CX, 19, CZ + dx, "minecraft:waxed_cut_copper")
    for dx, dz in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        sb.set_block(CX + dx, 18, CZ + dz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_block(CX, 18, CZ, "minecraft:ochre_froglight")

    # 9. Carve all 4 Protruding Cardinal Portals (Ground Y=0..10 + Gallery Y=11..21) flush at 0 and 34!
    g_port = StructureBuilder(9, 11, 3, name="_tmp_outpost_g")
    u_port = StructureBuilder(7, 11, 3, name="_tmp_outpost_u")
    for zz in (0, 1, 2):
        carve_ground_arch_slice(g_port, 4, 0, zz, carpet_center=True)
        carve_gallery_arch_slice(u_port, 3, 0, zz, carpet_center=True)

    sb.paste_from(g_port, CX - 4, 0, 0, rot_cw=0)
    sb.paste_from(g_port, CX - 4, 0, SZ - 3, rot_cw=2)
    sb.paste_from(g_port, SX - 3, 0, CZ - 4, rot_cw=1)
    sb.paste_from(g_port, 0, 0, CZ - 4, rot_cw=3)

    sb.paste_from(u_port, CX - 3, 11, 0, rot_cw=0)
    sb.paste_from(u_port, CX - 3, 11, SZ - 3, rot_cw=2)
    sb.paste_from(u_port, SX - 3, 11, CZ - 3, rot_cw=1)
    sb.paste_from(u_port, 0, 11, CZ - 3, rot_cw=3)

    # 8 Standard Jigsaw Sockets at outer bounding box
    for (jx, jz, orient) in ((CX, 0, "north_up"), (CX, SZ - 1, "south_up"), (SX - 1, CZ, "east_up"), (0, CZ, "west_up")):
        sb.set_jigsaw(jx, 2, jz, orient, name=SOCKET_GROUND_LARGE, target=SOCKET_GROUND_LARGE, pool=POOL_GROUND_CONN)
        sb.set_jigsaw(jx, 13, jz, orient, name=SOCKET_GALLERY_MEDIUM, target=SOCKET_GALLERY_MEDIUM, pool=POOL_GALLERY_CONN)

    sb.auto_connect()
    return sb


def build_all_outpost_parts() -> dict[str, StructureBuilder]:
    outpost = build_librarians_outpost()
    core = StructureBuilder(SX, SY, SZ, name="rooms/outpost_hall_core")
    core.paste_from(outpost, 0, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    core.auto_connect()
    return {
        "hall/librarians_outpost": outpost,
        "rooms/outpost_hall_core": core,
    }
