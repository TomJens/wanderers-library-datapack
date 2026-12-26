"""Wanderers' Library — Grand Reading Room (中央穹顶阅读大厅).

Size: 35 (X) x 39 (Y) x 35 (Z) — strictly within Minecraft 1.20.1's 48^3 Structure Block limit.
Features:
- Octagonal double-story rotunda with deep deepslate masonry, dark oak bookcases, and verdigris copper dome.
- Floor 1 (Y=1 floor, Y=2..11 atrium): Central Arcane Dais with 4 readable Chinese lore lecterns,
  4 cardinal emerald-carpeted promenades, 2 grand scholarly reading table bays (NW & SE),
  2 sweeping L-shaped staircases to the Upper Gallery (NE & SW), and towering diagonal bookcases.
- Floor 2 (Y=12 floor, Y=13..22 gallery): Octagonal cantilevered mezzanine ring with fence balustrades,
  4 diagonal double-height bookcase alcoves, and 4 cardinal Upper Gallery archways.
- Clerestory Drum (Y=23..28): 8-sided drum with emerald/cyan/gold Gothic stained glass windows.
- Ribbed Dome & Cupola (Y=29..38): Brunelleschi-style 8-faceted oxidized copper dome with dark stone
  and brass ribs, starry interior vault, skylight oculus, and suspended Celestial Chandelier.
- 8 Standardized Jigsaw Sockets flush on outer bounding box (0 and 34):
  * 4 Ground Grand Archways (`wanderers_library:hall_arch_large`, Y=2, N/S/E/W)
  * 4 Upper Gallery Archways (`wanderers_library:gallery_arch_medium`, Y=13, N/S/E/W)
"""

from __future__ import annotations

import math
import random

from ..structure import StructureBuilder, make_written_book_nbt, rotate_props_cw
from .arch_caps import (
    POOL_GALLERY_CONN,
    POOL_GROUND_CONN,
    SOCKET_GALLERY_MEDIUM,
    SOCKET_GROUND_LARGE,
    glazed_facing,
    place_bookshelf_block,
)

SX = 35
SY = 39
SZ = 35
CX = 17
CZ = 17


def _is_interior_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 14 and az <= 14 and (ax + az) <= 21


def _is_inner_shell_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 15 and az <= 15 and (ax + az) <= 22


def _is_outer_shell_oct(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 16 and az <= 16 and (ax + az) <= 23


def _is_drum_interior(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 10 and az <= 10 and (ax + az) <= 15


def _is_drum_wall(dx: int, dz: int) -> bool:
    ax, az = abs(dx), abs(dz)
    return ax <= 11 and az <= 11 and (ax + az) <= 16 and not _is_drum_interior(dx, dz)


def _oct_dist(dx: int, dz: int) -> float:
    ax, az = abs(dx), abs(dz)
    return max(float(ax), float(az), (ax + az) / math.sqrt(2.0))


def _place_cardinal_arch_portals(sb: StructureBuilder, *, secondary: bool = False) -> None:
    """Build all 4 protruding cardinal portal vestibules (ground + gallery) and their 8 Jigsaw blocks."""
    # We construct the North portal (dz = -17, -16, -15) and rotate 4 times around (CX, CZ)
    # so N, E, S, W are 100% identical with exact rotated stair/jigsaw orientations!

    def put4(dx: int, y: int, dz: int, block: str, props: dict[str, str] | None = None) -> None:
        sb.set_rot4(CX, CZ, dx, y, dz, block, props)

    for dz in (-17, -16, -15):
        # --- GROUND FLOOR GRAND ARCH (Y = 0..10, width 9: dx in -4..4) ---
        for dx in range(-4, 5):
            put4(dx, 0, dz, "minecraft:deepslate_bricks")
            if dx in (-4, 4):
                put4(dx, 1, dz, "minecraft:deepslate_bricks")
            elif dx == 0:
                put4(dx, 1, dz, "minecraft:green_terracotta")
            else:
                put4(dx, 1, dz, "minecraft:polished_deepslate")

        # Clear interior tunnel air
        for y in range(2, 9):
            for dx in range(-3, 4):
                put4(dx, y, dz, "minecraft:air")

        # Emerald carpet runner through archway (avoid outer jigsaw cell at dx=0, dz=-17)
        for dx in (-1, 0, 1):
            if not (dz == -17 and dx == 0):
                put4(dx, 2, dz, "minecraft:green_carpet")

        # Outer jamb pillars
        for y in range(2, 10):
            blk = "minecraft:chiseled_deepslate" if y in (2, 5, 8) else "minecraft:deepslate_bricks"
            put4(-4, y, dz, blk)
            put4(4, y, dz, blk)

        # Pointed Gothic arch spandrels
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

        # --- UPPER GALLERY ARCH (Y = 11..21, width 7: dx in -3..3) ---
        for dx in range(-3, 4):
            put4(dx, 11, dz, "minecraft:deepslate_bricks")
            put4(dx, 12, dz, "minecraft:polished_deepslate" if dx in (-3, 3) else "minecraft:dark_oak_planks")

        for y in range(13, 19):
            for dx in range(-2, 3):
                put4(dx, y, dz, "minecraft:air")

        if dz != -17:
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

    # Hanging portal lanterns in inner vestibule reveal (dz = -15) anchored to solid keystone blocks!
    put4(0, 8, -15, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    put4(0, 7, -15, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    put4(0, 18, -15, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # Place the 8 standardized Jigsaw blocks flush on the outer bounding box (0 and 34).
    # Primary hall: North & South wings connect via dedicated Hub-Approach Bridges to Medium Hubs;
    # Secondary hall: all 4 wings connect ONLY to normal corridors (guarantees max 3 Halls & no H-H direct link).
    if secondary:
        hub_wing_cardinals = []
        corridor_wing_cardinals = [
            (CX, 0, "north_up"),
            (SX - 1, CZ, "east_up"),
            (CX, SZ - 1, "south_up"),
            (0, CZ, "west_up"),
        ]
    else:
        hub_wing_cardinals = [
            (CX, 0, "north_up"),
            (CX, SZ - 1, "south_up"),
        ]
        corridor_wing_cardinals = [
            (SX - 1, CZ, "east_up"),
            (0, CZ, "west_up"),
        ]
    for jx, jz, orient in hub_wing_cardinals:
        sb.set_jigsaw(
            jx,
            2,
            jz,
            orient,
            name=SOCKET_GROUND_LARGE,
            target=SOCKET_GROUND_LARGE,
            pool="wanderers_library:connections/hub_approach_ground",
            final_state="minecraft:air",
            joint="aligned",
        )
        sb.set_jigsaw(
            jx,
            13,
            jz,
            orient,
            name=SOCKET_GALLERY_MEDIUM,
            target=SOCKET_GALLERY_MEDIUM,
            pool="wanderers_library:connections/hub_approach_gallery",
            final_state="minecraft:air",
            joint="aligned",
        )
    for jx, jz, orient in corridor_wing_cardinals:
        sb.set_jigsaw(
            jx,
            2,
            jz,
            orient,
            name=SOCKET_GROUND_LARGE,
            target=SOCKET_GROUND_LARGE,
            pool=POOL_GROUND_CONN,
            final_state="minecraft:air",
            joint="aligned",
        )
        sb.set_jigsaw(
            jx,
            13,
            jz,
            orient,
            name=SOCKET_GALLERY_MEDIUM,
            target=SOCKET_GALLERY_MEDIUM,
            pool=POOL_GALLERY_CONN,
            final_state="minecraft:air",
            joint="aligned",
        )


def _build_floor1_foundation_and_mosaic(sb: StructureBuilder) -> None:
    """Build Y=0 foundation, Y=1 ornate compass floor mosaic, and carve interior air."""
    for dx in range(-16, 17):
        for dz in range(-16, 17):
            if not _is_outer_shell_oct(dx, dz):
                continue
            x, z = CX + dx, CZ + dz
            # Foundation layer Y=0
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")

            if not _is_interior_oct(dx, dz):
                sb.set_block(x, 1, z, "minecraft:deepslate_bricks")
                continue

            # Clear interior vertical space (Y=2..22) first
            for y in range(2, 23):
                sb.set_block(x, y, z, "minecraft:air")

            # Ornate Floor 1 Mosaic at Y=1
            ax, az = abs(dx), abs(dz)
            dist = _oct_dist(dx, dz)

            # Hidden warm froglight grid under carpets/glass to ensure mob-safe warm glow
            if (ax == 0 and az in (5, 10, 13)) or (az == 0 and ax in (5, 10, 13)):
                sb.set_block(x, 1, z, "minecraft:ochre_froglight")
            elif ax <= 1 or az <= 1:
                # Cardinal grand promenade strips
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")
            elif ax == 2 or az == 2:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks")
            elif 8.5 <= dist <= 9.5:
                # Ring linking the 8 monumental arcade piers
                sb.set_block(x, 1, z, "minecraft:gilded_blackstone" if (ax + az) % 3 == 0 else "minecraft:green_terracotta")
            elif dist < 5.0:
                # Central sanctuary mandala
                if (ax + az) % 2 == 0:
                    sb.set_block(x, 1, z, "minecraft:deepslate_tiles")
                else:
                    sb.set_block(x, 1, z, "minecraft:polished_deepslate")
            elif (dx + dz) % 4 == 0 and (dx - dz) % 4 == 0:
                sb.set_block(x, 1, z, "minecraft:chiseled_deepslate")
            else:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks" if dist > 9.5 else "minecraft:polished_deepslate")

    # Cardinal emerald carpet runners (Y=2) from dais edge (r=4) out to portals (r=14)
    for r in range(4, 15):
        for w in (-1, 0, 1):
            carpet = "minecraft:green_carpet" if w == 0 or r % 2 == 0 else "minecraft:moss_carpet"
            sb.set_rot4(CX, CZ, w, 2, -r, carpet)


def _build_perimeter_walls_and_bookcases(sb: StructureBuilder, rng: random.Random) -> None:
    """Build the 2-story octagonal masonry shell, diagonal double-height bookcases, and pilasters."""
    for y in range(2, 23):
        for dx in range(-16, 17):
            for dz in range(-16, 17):
                if _is_interior_oct(dx, dz):
                    continue
                if not _is_outer_shell_oct(dx, dz):
                    continue
                x, z = CX + dx, CZ + dz
                ax, az = abs(dx), abs(dz)

                # Outer masonry casing (ax==16 or az==16 or ax+az==23)
                is_outer = (ax == 16 or az == 16 or (ax + az) == 23)
                if is_outer:
                    # Exterior architectural banding & subtle weathered accents
                    if y in (2, 11, 12, 21, 22):
                        blk = "minecraft:polished_deepslate"
                    elif y == 20 and (ax + az) % 2 == 0:
                        blk = "minecraft:waxed_cut_copper"
                    elif y in (6, 16) and (ax == 7 or az == 7 or ax == 16 and az == 0 or az == 16 and ax == 0):
                        blk = "minecraft:chiseled_deepslate"
                    elif (x + y + z) % 13 == 0:
                        blk = "minecraft:cracked_deepslate_bricks"
                    else:
                        blk = "minecraft:deepslate_bricks"
                    sb.set_block(x, y, z, blk)
                    continue

                # Inner lining shell (ax==15 or az==15 or ax+az==22)
                # Structural bands at floor/ceiling heights
                if y in (11, 12, 21, 22):
                    sb.set_block(x, y, z, "minecraft:stripped_dark_oak_log" if y in (11, 21) else "minecraft:polished_deepslate",
                                 {"axis": "y"} if y in (11, 21) else None)
                    continue

                # Diagonal faces (ax + az == 22, ax in 8..14, az in 8..14)
                if (ax + az) == 22 and ax < 15 and az < 15:
                    # Wooden pilaster dividers at the ends & midpoint of each diagonal bookcase bay
                    if ax in (8, 11, 14):
                        if y in (2, 10, 13, 20):
                            sb.set_block(x, y, z, "minecraft:chiseled_deepslate")
                        else:
                            sb.set_block(x, y, z, "minecraft:stripped_dark_oak_log", {"axis": "y"})
                    else:
                        # Choose inward-facing direction for chiseled_bookshelf
                        if ax >= az:
                            face = "west" if dx > 0 else "east"
                        else:
                            face = "north" if dz > 0 else "south"
                        if y in (10, 20):
                            sb.set_block(x, y, z, "minecraft:dark_oak_planks")
                        else:
                            place_bookshelf_block(sb, x, y, z, face, rng)
                else:
                    # Cardinal inner wall flanking the portals (|dx| in 5..7 on N/S, |dz| in 5..7 on E/W)
                    side = ax if az == 15 else az
                    if side == 7:
                        sb.set_block(x, y, z, "minecraft:stripped_dark_oak_log", {"axis": "y"})
                    elif side in (5, 6) and y not in (10, 20):
                        if az == 15:
                            face = "south" if dz < 0 else "north"
                        else:
                            face = "east" if dx < 0 else "west"
                        place_bookshelf_block(sb, x, y, z, face, rng)
                    else:
                        sb.set_block(x, y, z, "minecraft:deepslate_bricks")

    # Add rolling library ladders & warm wall sconces on the diagonal bookcase pilasters
    # (NW & SE on floor 1, and all 4 diagonals on floor 2)
    for sx_sign, sz_sign in ((-1, -1), (1, 1)):
        # Floor 1 ladders hugging the bookcase faces
        bx, bz = CX + sx_sign * 10, CZ + sz_sign * 11
        lface = "east" if sx_sign < 0 else "west"
        for y in range(2, 10):
            sb.set_block(bx, y, bz, "minecraft:ladder", {"facing": lface, "waterlogged": "false"})
        # Glowing wall lanterns hanging from dark oak wall brackets near bookcase top
        lx, lz = CX + sx_sign * 11, CZ + sz_sign * 10
        sb.set_block(lx, 10, lz, "minecraft:dark_oak_fence")
        sb.set_block(lx, 9, lz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # Floor 2 ladders & reading sconces on all 4 diagonal bays
    for sx_sign in (-1, 1):
        for sz_sign in (-1, 1):
            bx, bz = CX + sx_sign * 10, CZ + sz_sign * 11
            lface = "east" if sx_sign < 0 else "west"
            for y in range(13, 20):
                sb.set_block(bx, y, bz, "minecraft:ladder", {"facing": lface, "waterlogged": "false"})
            lx, lz = CX + sx_sign * 11, CZ + sz_sign * 10
            sb.set_block(lx, 20, lz, "minecraft:dark_oak_fence")
            sb.set_block(lx, 19, lz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})


def _build_arcade_piers_and_gallery(sb: StructureBuilder) -> None:
    """Build 8 monumental arcade piers, Gothic connecting arches, and the Floor 2 mezzanine ring."""
    # 1. Floor 2 Mezzanine Ring Balcony (Y = 12) + under-corbels (Y = 11)
    for dx in range(-14, 15):
        for dz in range(-14, 15):
            if not _is_interior_oct(dx, dz):
                continue
            dist = _oct_dist(dx, dz)
            if dist >= 8.4:
                x, z = CX + dx, CZ + dz
                ax, az = abs(dx), abs(dz)
                # Structural rim at inner edge, dark oak deck elsewhere
                if dist < 9.3:
                    sb.set_block(x, 12, z, "minecraft:polished_deepslate")
                    sb.set_block(x, 11, z, "minecraft:deepslate_brick_slab", {"type": "top", "waterlogged": "false"})
                else:
                    # Concealed warm froglight under carpet stripes
                    if (ax == 0 and az == 12) or (az == 0 and ax == 12) or (ax == 9 and az == 9):
                        sb.set_block(x, 12, z, "minecraft:ochre_froglight")
                        sb.set_block(x, 13, z, "minecraft:green_carpet")
                    elif ax <= 1 or az <= 1:
                        sb.set_block(x, 12, z, "minecraft:spruce_planks")
                        if ax == 0 or az == 0:
                            sb.set_block(x, 13, z, "minecraft:green_carpet")
                    else:
                        sb.set_block(x, 12, z, "minecraft:dark_oak_planks")
                    # Support beams at Y=11 along cardinal & diagonal joists
                    if ax in (4, 8, 12) or az in (4, 8, 12):
                        sb.set_block(x, 11, z, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})

    # 2. Inner Gallery Balustrade (Y = 13) along the octagonal atrium edge
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            if not _is_interior_oct(dx, dz):
                continue
            dist = _oct_dist(dx, dz)
            if 8.4 <= dist < 9.3:
                x, z = CX + dx, CZ + dz
                ax, az = abs(dx), abs(dz)
                if (ax == 0 and az == 9) or (az == 0 and ax == 9):
                    # Cardinal balcony overlook lantern pedestal
                    sb.set_block(x, 13, z, "minecraft:polished_deepslate_wall")
                    sb.set_block(x, 14, z, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})
                elif (ax == 6 and az == 6):
                    sb.set_block(x, 13, z, "minecraft:polished_deepslate_wall")
                    sb.set_block(x, 14, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
                else:
                    sb.set_block(x, 13, z, "minecraft:dark_oak_fence")

    # 3. 8 Monumental Arcade Piers at (+-4, +-8) and (+-8, +-4), rising Y=2..22
    pier_offsets = [
        (4, -8), (-4, -8),
        (8, -4), (8, 4),
        (4, 8), (-4, 8),
        (-8, 4), (-8, -4),
    ]
    for pdx, pdz in pier_offsets:
        px, pz = CX + pdx, CZ + pdz
        for y in range(2, 23):
            if y in (2, 12, 22):
                blk = "minecraft:chiseled_deepslate"
            elif y in (3, 11, 13, 21):
                blk = "minecraft:polished_deepslate"
            elif y in (7, 17):
                blk = "minecraft:gilded_blackstone"
            else:
                blk = "minecraft:deepslate_bricks"
            sb.set_block(px, y, pz, blk)

        # Pier plinth collar (Y=2) and capital flares (Y=11, Y=21)
        for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = px + ox, pz + oz
            # Base molding on Floor 1
            if sb.get_block(nx, 2, nz) and sb.get_block(nx, 2, nz).name == "minecraft:air":
                fdir = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(ox, oz)]
                sb.set_block(nx, 2, nz, "minecraft:deepslate_brick_stairs", {"facing": fdir, "half": "bottom", "shape": "straight", "waterlogged": "false"})
            # Upper capital corbels under gallery & drum
            fdir = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(ox, oz)]
            sb.set_block(nx, 11, nz, "minecraft:deepslate_brick_stairs", {"facing": fdir, "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_block(nx, 21, nz, "minecraft:deepslate_brick_stairs", {"facing": fdir, "half": "top", "shape": "straight", "waterlogged": "false"})

        # Inward-facing warm lantern sconces on every pier (Floor 1 & Floor 2)
        in_x = -1 if pdx > 0 else 1
        in_z = -1 if pdz > 0 else 1
        if abs(pdx) < abs(pdz):
            sx, sz = px, pz + in_z
        else:
            sx, sz = px + in_x, pz
        sb.set_block(sx, 7, sz, "minecraft:dark_oak_fence")
        sb.set_block(sx, 6, sz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        sb.set_block(sx, 18, sz, "minecraft:dark_oak_fence")
        sb.set_block(sx, 17, sz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # 4. Connecting Gothic Arcade Arches between the 8 piers (at Y=10..11 and Y=20..22)
    # Cardinal spans: dx in -3..+3 at dz = -8 (rotated 4x)
    for dx in range(-3, 4):
        # Lower arcade lintel under balcony edge
        if abs(dx) == 3:
            sb.set_rot4(CX, CZ, dx, 10, -8, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_rot4(CX, CZ, dx, 11, -8, "minecraft:deepslate_bricks")
        elif abs(dx) == 2:
            sb.set_rot4(CX, CZ, dx, 11, -8, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
        else:
            sb.set_rot4(CX, CZ, dx, 11, -8, "minecraft:deepslate_brick_slab", {"type": "top", "waterlogged": "false"})

        # Upper monumental drum-supporting Gothic arch (Y=20..22)
        if abs(dx) == 3:
            sb.set_rot4(CX, CZ, dx, 20, -8, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_rot4(CX, CZ, dx, 21, -8, "minecraft:deepslate_bricks")
            sb.set_rot4(CX, CZ, dx, 22, -8, "minecraft:deepslate_bricks")
        elif abs(dx) == 2:
            sb.set_rot4(CX, CZ, dx, 21, -8, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_rot4(CX, CZ, dx, 22, -8, "minecraft:deepslate_bricks")
        else:
            sb.set_rot4(CX, CZ, dx, 22, -8, "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:polished_deepslate")

    # Diagonal spans between (4, -8) and (8, -4) -> points (5,-7), (6,-6), (7,-5) (rotated 4x)
    for k, (ddx, ddz) in enumerate(((5, -7), (6, -6), (7, -5))):
        sb.set_rot4(CX, CZ, ddx, 11, ddz, "minecraft:deepslate_bricks" if k != 1 else "minecraft:deepslate_brick_slab",
                    None if k != 1 else {"type": "top", "waterlogged": "false"})
        sb.set_rot4(CX, CZ, ddx, 21, ddz, "minecraft:deepslate_bricks" if k != 1 else "minecraft:deepslate_brick_slab",
                    None if k != 1 else {"type": "top", "waterlogged": "false"})
        sb.set_rot4(CX, CZ, ddx, 22, ddz, "minecraft:chiseled_deepslate" if k == 1 else "minecraft:deepslate_bricks")

    # Ceiling & Drum Pendentive Deck (Y=22) spanning cleanly from inner arcade rim out to outer octagon
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            if not _is_inner_shell_oct(dx, dz):
                continue
            dist = _oct_dist(dx, dz)
            if dist < 8.4:
                continue
            x, z = CX + dx, CZ + dz
            if dist < 9.3:
                sb.set_block(x, 22, z, "minecraft:polished_deepslate")
            else:
                sb.set_block(x, 22, z, "minecraft:deepslate_tiles")


def _build_twin_staircases(sb: StructureBuilder) -> None:
    """Build two symmetric L-shaped staircases (NE and SW) climbing smoothly from Y=1 to Y=12."""
    # Rot2 helper: places block in NE (step 0) and SW (step 2 = 180 deg)
    def put2(dx: int, y: int, dz: int, block: str, props: dict[str, str] | None = None) -> None:
        base = dict(props or {})
        sb.set_block(CX + dx, y, CZ + dz, block, base)
        sb.set_block(CX - dx, y, CZ - dz, block, rotate_props_cw(base, 2))

    # 1. Cut clean stairwell opening in Floor 2 (Y=12) and clear any carpet/blocks above steps
    stairwell_cells = (
        [(dx, dz) for dx in range(6, 12) for dz in (-10, -9)]
        + [(dx, dz) for dx in (10, 11) for dz in range(-8, -3)]
    )
    for dx, dz in stairwell_cells:
        for y in range(2, 16):
            put2(dx, y, dz, "minecraft:air")
    # Also clear approach headroom at dx=5, dz=-10..-9
    for dz in (-10, -9):
        for y in range(2, 11):
            put2(5, y, dz, "minecraft:air")

    # 2. Flight 1: climbing Eastward (+X) along dz = -10, -9 (dx=5..9 -> y=2..6)
    for i, dx in enumerate(range(5, 10)):
        step_y = 2 + i
        for dz in (-10, -9):
            put2(dx, step_y, dz, "minecraft:dark_oak_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            # Solid wooden under-stair carriage
            for uy in range(2, step_y):
                put2(dx, uy, dz, "minecraft:dark_oak_planks" if (uy == step_y - 1 or dx == 9) else "minecraft:bookshelf")

    # 3. Mid-Landing at Y=6 (dx=10..11, dz=-10..-9)
    for dx in (10, 11):
        for dz in (-10, -9):
            put2(dx, 6, dz, "minecraft:polished_deepslate" if (dx == 11 and dz == -10) else "minecraft:dark_oak_planks")
            # Under-landing storage / bookshelf niche
            for uy in range(2, 6):
                put2(dx, uy, dz, "minecraft:stripped_dark_oak_log" if (dx == 10 and dz == -9) else "minecraft:bookshelf",
                     {"axis": "y"} if (dx == 10 and dz == -9) else None)
    # Lantern newel post right beside the mid-landing at (10, -11), leaving the full 2x2 landing clear
    for uy in range(2, 7):
        put2(10, uy, -11, "minecraft:stripped_dark_oak_log", {"axis": "y"})
    put2(10, 7, -11, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # 4. Flight 2: climbing Southward (+Z) along dx = 10, 11 (dz=-8..-4 -> y=7..11)
    for i, dz in enumerate(range(-8, -3)):
        step_y = 7 + i
        for dx in (10, 11):
            put2(dx, step_y, dz, "minecraft:dark_oak_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
            # Clean arched underside support
            if step_y - 1 >= 2:
                put2(dx, step_y - 1, dz, "minecraft:dark_oak_stairs", {"facing": "north", "half": "top", "shape": "straight", "waterlogged": "false"})

    # 5. Floor 2 Stairwell safety railings (Y=13) around the opening without blocking exit at dz=-3
    railing_cells = [
        (5, -10), (5, -9), (5, -8),
        (6, -11), (7, -11), (8, -11), (9, -11), (10, -11),
        (6, -8), (7, -8), (8, -8), (9, -8),
        (9, -7), (9, -6), (9, -5), (9, -4),
        (12, -9), (12, -8), (12, -7), (12, -6), (12, -5), (12, -4),
    ]
    for dx, dz in railing_cells:
        if _is_interior_oct(dx, dz):
            blk = sb.get_block(CX + dx, 12, CZ + dz)
            if blk is not None and blk.name != "minecraft:air":
                put2(dx, 13, dz, "minecraft:dark_oak_fence")
    # Newel lantern posts flanking the top of Flight 2
    put2(9, 14, -4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    put2(12, 14, -4, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})


def _build_central_dais_and_furniture(sb: StructureBuilder) -> None:
    """Build the Central Arcane Dais with 4 readable Chinese lore books & NW/SE Reading Tables."""
    # 1. Central Raised Octagonal Dais (Y=2)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            ax, az = abs(dx), abs(dz)
            if ax + az > 4:
                continue
            x, z = CX + dx, CZ + dz
            if ax == 2 and az == 2:
                # Solid sculpted corner pedestals for the 4 readable lore lecterns
                sb.set_block(x, 2, z, "minecraft:chiseled_deepslate")
            elif ax == 3 or az == 3:
                # Smooth step-up rim slabs on all 4 cardinal approaches
                sb.set_block(x, 2, z, "minecraft:deepslate_brick_slab", {"type": "bottom", "waterlogged": "false"})
            elif ax == 0 and az == 0:
                sb.set_block(x, 1, z, "minecraft:verdant_froglight")
                sb.set_block(x, 2, z, "minecraft:chiseled_deepslate")
            elif (ax == 2 and az == 0) or (ax == 0 and az == 2):
                sb.set_block(x, 1, z, "minecraft:verdant_froglight")
                sb.set_block(x, 2, z, "minecraft:green_stained_glass")
            elif ax <= 1 and az <= 1:
                sb.set_block(x, 2, z, "minecraft:gilded_blackstone" if (ax == 1 and az == 1) else "minecraft:polished_deepslate")
            else:
                sb.set_block(x, 2, z, "minecraft:polished_deepslate")

    # Center Enchanting Sanctuary Pedestal
    sb.set_block(CX, 3, CZ, "minecraft:enchanting_table")

    # 4 Diagonal Lore Lecterns with real Minecraft 1.20.1 Chinese Written Books!
    lore_books = [
        (
            2, -2, "east",
            "被放逐者之图书馆入馆须知",
            "档案馆长",
            [
                "欢迎踏入被放逐者之图书馆。\n\n凡持善意与求知欲而来者，皆受本馆庇护。请务必谨记四条铁律：",
                "一、按期归还所借典籍。\n二、切勿损毁任何书卷与建筑。\n三、严禁窃取馆藏。\n四、馆内严禁一切暴力与争斗。",
                "违背铁律者，将由馆员与巡守者永久追责。\n\n愿诸界知识照亮你的前路。",
            ],
        ),
        (
            -2, 2, "west",
            "中央穹顶大厅空间札记",
            "测绘司书",
            [
                "你此刻身处图书馆的枢纽之一——中央穹顶阅读大厅。\n\n东西南北四座底层大拱门可通往主干书廊与门径厅；登上双侧阶梯至二层环形回廊，另有四道空中通道连接无尽书廊。",
                "所有拱门均已按照统一拼图接口标准修建，供后续任意扩建与程序化拼接。",
            ],
        ),
        (
            -2, -2, "north",
            "门径通行手记",
            "行者留书",
            [
                "切记：并非每一扇雕花门后都是熟悉的世界。\n\n离开图书馆前，务必核对门径旁的星象与铭牌，并在行囊中备好归途的敲门暗号。",
            ],
        ),
        (
            2, 2, "south",
            "旅人茶室留言簿",
            "无名访客",
            [
                "若在无尽书架间迷路，抬头寻找翡翠铜穹顶的微光，或顺着绿绒地毯的主轴前行，总能回到阅读中庭。\n\n—— 某位躲雨的异界旅人",
            ],
        ),
    ]
    for dx, dz, facing, title, author, pages in lore_books:
        sb.set_block(
            CX + dx,
            3,
            CZ + dz,
            "minecraft:lectern",
            {"facing": facing, "has_book": "true", "powered": "false"},
            nbt=make_written_book_nbt(title, author, pages),
        )

    # 4 Corner Arcane Candles on the Dais
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        sb.set_block(CX + dx, 3, CZ + dz, "minecraft:green_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})

    # 2. Grand Scholarly Reading Tables in NW (dx < 0, dz < 0) and SE (dx > 0, dz > 0) Quadrants
    def put_nw_se(dx: int, y: int, dz: int, block: str, props: dict[str, str] | None = None) -> None:
        base = dict(props or {})
        sb.set_block(CX + dx, y, CZ + dz, block, base)
        sb.set_block(CX - dx, y, CZ - dz, block, rotate_props_cw(base, 2))

    # Long reading table oriented N-S in NW quadrant at dx = -10..-9, dz = -9..-5
    # Wait: check octagon boundary: (-10, -9) -> 10+9=19 <= 21; (-10, -10) -> 20 <= 21; pier is (-8, -4) & (-4, -8)
    for dz in range(-9, -4):
        if dz in (-9, -5):
            put_nw_se(-10, 2, dz, "minecraft:dark_oak_stairs", {"facing": "south" if dz == -9 else "north", "half": "top", "shape": "straight", "waterlogged": "false"})
            put_nw_se(-9, 2, dz, "minecraft:dark_oak_stairs", {"facing": "south" if dz == -9 else "north", "half": "top", "shape": "straight", "waterlogged": "false"})
        else:
            put_nw_se(-10, 2, dz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
            put_nw_se(-9, 2, dz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})

    # Table-top library items (candles, potted fern, green desk runner)
    put_nw_se(-10, 3, -9, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
    put_nw_se(-9, 3, -7, "minecraft:green_carpet")
    put_nw_se(-10, 3, -7, "minecraft:potted_fern")
    put_nw_se(-9, 3, -5, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})

    # Scholarly chairs on both sides of the reading table
    for dz in (-8, -6):
        put_nw_se(-11, 2, dz, "minecraft:spruce_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        put_nw_se(-8, 2, dz, "minecraft:spruce_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    # Cozy corner study alcove near (-6, -12) in NW and (6, 12) in SE
    put_nw_se(-6, 2, -12, "minecraft:cartography_table")
    put_nw_se(-5, 2, -13, "minecraft:barrel", {"facing": "up", "open": "false"})
    put_nw_se(-5, 3, -13, "minecraft:potted_flowering_azalea_bush")

    # 3. Upper Gallery Study Furniture on all 4 diagonal corners (Floor 2, Y=13)
    for sx_sign, sz_sign in ((-1, -1), (1, 1)):
        # NW & SE upper gallery reading desks
        tx, tz = CX + sx_sign * 10, CZ + sz_sign * 9
        sb.set_block(tx, 13, tz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
        sb.set_block(tx, 14, tz, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
        sb.set_block(tx + sx_sign, 13, tz, "minecraft:barrel", {"facing": "up", "open": "false"})
        sb.set_block(tx + sx_sign, 14, tz, "minecraft:potted_azalea_bush")
        sb.set_block(tx, 13, tz + sz_sign, "minecraft:lectern", {
            "facing": "east" if sx_sign < 0 else "west",
            "has_book": "true",
            "powered": "false",
        })


def _build_exterior_mansard_and_drum(sb: StructureBuilder) -> None:
    """Build the oxidized copper mansard transition roof (Y=23) and Clerestory Drum (Y=23..28)."""
    # 1. Exterior Oxidized Copper Mansard Roof stepping from outer octagon (r=16) up to drum (r=11)
    for dx in range(-16, 17):
        for dz in range(-16, 17):
            if not _is_outer_shell_oct(dx, dz):
                continue
            if _is_drum_interior(dx, dz) or _is_drum_wall(dx, dz):
                continue
            x, z = CX + dx, CZ + dz
            ax, az = abs(dx), abs(dz)
            dist = _oct_dist(dx, dz)
            if dist >= 14.8:
                # Outer eaves: oxidized copper slabs & dark trim
                sb.set_block(x, 23, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            elif dist >= 13.0:
                blk = "minecraft:waxed_weathered_cut_copper" if (ax + az) % 3 == 0 else "minecraft:waxed_oxidized_cut_copper"
                sb.set_block(x, 23, z, blk)
            else:
                # Stepped higher copper collar hugging the drum base
                sb.set_block(x, 23, z, "minecraft:waxed_oxidized_cut_copper")
                sb.set_block(x, 24, z, "minecraft:waxed_weathered_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})

    # 2. Clerestory Drum (Y = 23..28)
    for y in range(23, 29):
        for dx in range(-11, 12):
            for dz in range(-11, 12):
                x, z = CX + dx, CZ + dz
                if _is_drum_interior(dx, dz):
                    sb.set_block(x, y, z, "minecraft:air")
                    continue
                if not _is_drum_wall(dx, dz):
                    continue

                ax, az = abs(dx), abs(dz)
                # Base & Crown cornices of the drum
                if y == 23:
                    sb.set_block(x, y, z, "minecraft:chiseled_deepslate" if (ax + az) % 2 == 0 else "minecraft:polished_deepslate")
                elif y == 28:
                    sb.set_block(x, y, z, "minecraft:waxed_cut_copper" if (ax + az) % 2 == 0 else "minecraft:polished_deepslate")
                else:
                    # Tall Gothic Stained-Glass Clerestory Windows overlooking the dark void (Y = 24..27)
                    # Full stained_glass blocks on 45-deg diagonal faces (zero gaps!), recessed panes on cardinals.
                    is_corner = (ax == 11 and az >= 4) or (az == 11 and ax >= 4) or (ax + az == 16 and ax in (5, 11))
                    is_diag_face = (ax < 11 and az < 11 and (ax + az) == 16)
                    if is_corner:
                        sb.set_block(x, y, z, "minecraft:deepslate_bricks")
                    else:
                        suffix = "" if is_diag_face else "_pane"
                        is_center_axis = (ax == 0 or az == 0 or ax == az)
                        if y == 27 and not is_center_axis and (ax in (3, 7, 9) or az in (3, 7, 9)):
                            sb.set_block(x, y, z, "minecraft:deepslate_bricks")
                        elif is_center_axis and y in (25, 26):
                            sb.set_block(x, y, z, f"minecraft:yellow_stained_glass{suffix}")
                        elif y == 25 and (ax == 1 or az == 1 or abs(ax - az) == 2):
                            sb.set_block(x, y, z, f"minecraft:cyan_stained_glass{suffix}")
                        else:
                            sb.set_block(x, y, z, f"minecraft:green_stained_glass{suffix}")

    # Warm rim lanterns along the interior clerestory ledge (Y=23) so stained glass glows day & night
    for r_dx, r_dz in ((0, -10), (7, -7)):
        sb.set_rot4(CX, CZ, r_dx, 23, r_dz, "minecraft:ochre_froglight")
        sb.set_rot4(CX, CZ, r_dx, 24, r_dz, "minecraft:green_carpet")


def _build_ribbed_dome_and_chandelier(sb: StructureBuilder) -> None:
    """Build the 8-faceted Brunelleschi emerald-copper ribbed dome (Y=29..38) and grand chandelier."""
    # Exact watertight octagonal-dome profile from Y=29 (r=11.0) to Y=36 (oculus r=2.5)
    # Using smooth cosine profile with integer layer continuity so there are zero holes!
    dome_radii = {
        29: (9.6, 11.2),
        30: (8.8, 10.5),
        31: (7.8, 9.6),
        32: (6.7, 8.6),
        33: (5.5, 7.4),
        34: (4.2, 6.1),
        35: (2.8, 4.7),
        36: (1.6, 3.3),
    }

    for y, (r_in, r_out) in dome_radii.items():
        for dx in range(-12, 13):
            for dz in range(-12, 13):
                d = _oct_dist(dx, dz)
                x, z = CX + dx, CZ + dz
                if d < r_in:
                    sb.set_block(x, y, z, "minecraft:air")
                elif d <= r_out:
                    ax, az = abs(dx), abs(dz)
                    # Detect the 8 structural octagon ribs (where cardinal meets diagonal: ax/az ~ tan(22.5 deg) = 0.414)
                    # Specifically, along the 8 octagon vertices: max(ax, az) approx 2.414 * min(ax, az)
                    hi, lo = max(ax, az), min(ax, az)
                    is_rib = (hi >= 2 and abs(lo - hi * 0.414) <= 0.65)
                    is_inner_face = (d < r_in + 0.95)

                    if is_rib:
                        if y in (30, 33, 36):
                            sb.set_block(x, y, z, "minecraft:gold_block")
                        else:
                            sb.set_block(x, y, z, "minecraft:deepslate_tiles")
                    elif is_inner_face:
                        # Starry celestial interior vault
                        if (dx * 7 + dz * 13 + y * 5) % 19 == 0 and y >= 31:
                            sb.set_block(x, y, z, "minecraft:sea_lantern")
                        elif (dx * 11 + dz * 3 + y * 7) % 17 == 0 and y >= 30:
                            sb.set_block(x, y, z, "minecraft:amethyst_block")
                        else:
                            sb.set_block(x, y, z, "minecraft:deepslate_tiles" if y % 2 == 0 else "minecraft:dark_oak_planks")
                    else:
                        # Exterior aged verdigris oxidized copper patina
                        if y == 36:
                            sb.set_block(x, y, z, "minecraft:waxed_cut_copper")
                        elif (ax + az + y) % 5 == 0:
                            sb.set_block(x, y, z, "minecraft:waxed_weathered_cut_copper")
                        else:
                            sb.set_block(x, y, z, "minecraft:waxed_oxidized_cut_copper")

    # Crown Skylight Oculus (Y=36) & Lantern Cupola Spire (Y=37..38)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            ax, az = abs(dx), abs(dz)
            if ax + az > 3:
                continue
            x, z = CX + dx, CZ + dz
            if ax == 0 and az == 0:
                sb.set_block(x, 36, z, "minecraft:verdant_froglight")
            elif ax + az <= 2:
                sb.set_block(x, 36, z, "minecraft:yellow_stained_glass" if (ax + az == 1) else "minecraft:green_stained_glass")
            else:
                sb.set_block(x, 36, z, "minecraft:gold_block")

    # Cupola turret at Y=37
    sb.set_block(CX, 37, CZ, "minecraft:verdant_froglight")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(CX + dx, 37, CZ + dz, "minecraft:iron_bars")
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        sb.set_block(CX + dx, 37, CZ + dz, "minecraft:waxed_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
    # Final spire pinnacle at Y=38
    sb.set_block(CX, 38, CZ, "minecraft:gold_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sb.set_block(CX + dx, 38, CZ + dz, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})

    # Monumental Suspended Celestial Astrolabe Chandelier (Y=19..35)
    for y in range(21, 36):
        sb.set_block(CX, y, CZ, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Upper Brass Halo Ring (Y=27, radius 2)
    sb.set_block(CX, 27, CZ, "minecraft:gold_block")
    for dx, dz in ((1, 0), (2, 0)):
        sb.set_rot4(CX, CZ, dx, 27, dz, "minecraft:iron_bars" if dx == 1 else "minecraft:gold_block")
    sb.set_rot4(CX, CZ, 2, 26, 0, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 1, 27, 1, "minecraft:waxed_cut_copper_slab", {"type": "top", "waterlogged": "false"})

    # Main Grand Astrolabe Chandelier Ring (Y=22..24, radius 4)
    sb.set_block(CX, 23, CZ, "minecraft:ochre_froglight")
    sb.set_block(CX, 22, CZ, "minecraft:gold_block")
    sb.set_block(CX, 21, CZ, "minecraft:verdant_froglight")
    sb.set_block(CX, 20, CZ, "minecraft:amethyst_block")
    sb.set_block(CX, 19, CZ, "minecraft:end_rod", {"facing": "down"})

    # 4 Spokes + Suspension Chains
    for r in range(1, 5):
        sb.set_rot4(CX, CZ, r, 23, 0, "minecraft:iron_bars" if r < 4 else "minecraft:gold_block")
    sb.set_rot4(CX, CZ, 4, 24, 0, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 4, 25, 0, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 4, 26, 0, "minecraft:iron_bars")
    sb.set_rot4(CX, CZ, 3, 27, 0, "minecraft:iron_bars")

    # Octagonal Chandelier Ring at Y=23
    ring_pts = [(4, -1), (4, 1), (3, -2), (3, 2), (2, -3), (2, 3)]
    for rdx, rdz in ring_pts:
        sb.set_rot4(CX, CZ, rdx, 23, rdz, "minecraft:dark_oak_slab", {"type": "top", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 3, 23, 3, "minecraft:gold_block")

    # Hanging warm lanterns & mystical emerald/soul lanterns around the chandelier
    sb.set_rot4(CX, CZ, 4, 22, 0, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 3, 22, 3, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 3, 21, 3, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 2, 22, 0, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
    sb.set_rot4(CX, CZ, 3, 24, 3, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})


def build_grand_reading_room(*, secondary: bool = False) -> StructureBuilder:
    """Construct the complete 35x39x35 Grand Reading Room with all 8 Jigsaw sockets."""
    mod_name = "hall/grand_reading_room_secondary" if secondary else "hall/grand_reading_room"
    sb = StructureBuilder(SX, SY, SZ, name=mod_name)
    rng = random.Random(20260401)

    _build_floor1_foundation_and_mosaic(sb)
    _build_perimeter_walls_and_bookcases(sb, rng)
    _build_arcade_piers_and_gallery(sb)
    _build_twin_staircases(sb)
    _build_central_dais_and_furniture(sb)
    _place_cardinal_arch_portals(sb, secondary=secondary)
    _build_exterior_mansard_and_drum(sb)
    _build_ribbed_dome_and_chandelier(sb)

    sb.auto_connect()
    return sb
