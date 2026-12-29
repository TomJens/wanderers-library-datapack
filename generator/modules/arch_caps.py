"""Standardized Jigsaw arch profiles and Fallback Arch Cap modules.

Socket Contract (Minecraft 1.20.1):
1. Ground Grand Arch (`wanderers_library:hall_arch_large`):
   - Outer frame: 9 wide (dx in -4..+4) x 11 tall (local y 0..10)
   - Floor at y=1, Jigsaw at (center_x, 2, boundary) with final_state="minecraft:air"
   - Clear opening: 7 wide (dx in -3..+3), 7 tall pointed Gothic arch (y=2..8)

2. Upper Gallery Arch (`wanderers_library:gallery_arch_medium`):
   - Outer frame: 7 wide (dx in -3..+3) x 11 tall (local y 0..10)
   - Floor at y=1, Jigsaw at (center_x, 2, boundary) with final_state="minecraft:air"
   - Clear opening: 5 wide (dx in -2..+2), 6 tall pointed Gothic arch (y=2..7)
"""

from __future__ import annotations

import random

from ..structure import StructureBuilder, make_written_book_nbt

SOCKET_GROUND_LARGE = "wanderers_library:hall_arch_large"
SOCKET_GALLERY_MEDIUM = "wanderers_library:gallery_arch_medium"

POOL_GROUND_CONN = "wanderers_library:connections/ground_arch"
POOL_GALLERY_CONN = "wanderers_library:connections/gallery_arch"
POOL_GROUND_CAPS = "wanderers_library:caps/ground_arch"
POOL_GALLERY_CAPS = "wanderers_library:caps/gallery_arch"


def glazed_facing(u: int, v: int) -> str:
    """Compute a crisp symmetrical 2x2 pinwheel facing for glazed terracotta murals."""
    return (("north", "east"), ("west", "south"))[v & 1][u & 1]


def place_chair(sb: StructureBuilder, x: int, y: int, z: int, facing: str, wood: str = "dark_oak") -> None:
    """Place a clean straight wooden stair chair facing `facing`."""
    sb.set_block(x, y, z, f"minecraft:{wood}_stairs", {"facing": facing, "half": "bottom", "shape": "straight", "waterlogged": "false"})


def place_bookshelf_block(
    sb: StructureBuilder,
    x: int,
    y: int,
    z: int,
    facing: str,
    rng: random.Random,
) -> None:
    """Place a rich mix of vanilla bookshelf and 1.20 chiseled_bookshelf facing into the room."""
    if rng.random() < 0.35:
        slots = {f"slot_{i}_occupied": ("true" if rng.random() < 0.72 else "false") for i in range(6)}
        if not any(v == "true" for v in slots.values()):
            slots["slot_1_occupied"] = "true"
            slots["slot_4_occupied"] = "true"
        props = {"facing": facing, **slots}
        sb.set_block(x, y, z, "minecraft:chiseled_bookshelf", props)
    else:
        sb.set_block(x, y, z, "minecraft:bookshelf")


def carve_ground_arch_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    *,
    floor_block: str = "minecraft:polished_deepslate",
    carpet_center: bool = True,
) -> None:
    """Draw one 9x11 cross-section slice of the standard Ground Grand Arch perpendicular to Z."""
    # y0+0: Foundation
    for dx in range(-4, 5):
        sb.set_block(cx + dx, y0, z, "minecraft:deepslate_bricks")

    # y0+1: Floor threshold
    for dx in range(-4, 5):
        if dx in (-4, 4):
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:deepslate_bricks")
        elif dx == 0:
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:green_terracotta")
        else:
            sb.set_block(cx + dx, y0 + 1, z, floor_block)

    # Clear interior opening first (y0+2 .. y0+8, dx -3..3)
    for y in range(y0 + 2, y0 + 9):
        for dx in range(-3, 4):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    # Optional green carpet runner at threshold (never placed on jigsaw cell itself)
    if carpet_center:
        for dx in (-1, 0, 1):
            sb.set_block(cx + dx, y0 + 2, z, "minecraft:green_carpet")

    # Outer jamb columns (dx = +-4)
    for y in range(y0 + 2, y0 + 10):
        blk = "minecraft:chiseled_deepslate" if y in (y0 + 2, y0 + 5, y0 + 8) else "minecraft:deepslate_bricks"
        sb.set_block(cx - 4, y, z, blk)
        sb.set_block(cx + 4, y, z, blk)

    # Pointed Gothic arch spandrels
    # y0+6: inverted stairs at dx = +-3
    sb.set_block(cx - 3, y0 + 6, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 3, y0 + 6, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # y0+7: solid at +-3, inverted stairs at +-2
    sb.set_block(cx - 3, y0 + 7, z, "minecraft:deepslate_bricks")
    sb.set_block(cx + 3, y0 + 7, z, "minecraft:deepslate_bricks")
    sb.set_block(cx - 2, y0 + 7, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 7, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # y0+8: solid at +-3, +-2, inverted stairs at +-1, apex air at dx=0
    for dx in (-3, -2, 2, 3):
        sb.set_block(cx + dx, y0 + 8, z, "minecraft:deepslate_bricks")
    sb.set_block(cx - 1, y0 + 8, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 8, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # y0+9: Keystone lintel
    for dx in range(-3, 4):
        blk = "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:deepslate_bricks"
        sb.set_block(cx + dx, y0 + 9, z, blk)

    # y0+10: Top cap/cornice
    for dx in range(-4, 5):
        blk = "minecraft:polished_deepslate" if dx in (-4, 0, 4) else "minecraft:deepslate_tiles"
        sb.set_block(cx + dx, y0 + 10, z, blk)


def carve_gallery_arch_slice(
    sb: StructureBuilder,
    cx: int,
    y0: int,
    z: int,
    *,
    floor_block: str = "minecraft:dark_oak_planks",
    carpet_center: bool = True,
) -> None:
    """Draw one 7x11 cross-section slice of the standard Upper Gallery Arch perpendicular to Z."""
    # y0+0: Subfloor support
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0, z, "minecraft:deepslate_bricks")

    # y0+1: Gallery floor
    for dx in range(-3, 4):
        if dx in (-3, 3):
            sb.set_block(cx + dx, y0 + 1, z, "minecraft:polished_deepslate")
        else:
            sb.set_block(cx + dx, y0 + 1, z, floor_block)

    # Clear opening (y0+2 .. y0+7, dx -2..2)
    for y in range(y0 + 2, y0 + 8):
        for dx in range(-2, 3):
            sb.set_block(cx + dx, y, z, "minecraft:air")

    if carpet_center:
        sb.set_block(cx, y0 + 2, z, "minecraft:green_carpet")

    # Jambs (dx = +-3)
    for y in range(y0 + 2, y0 + 9):
        blk = "minecraft:chiseled_deepslate" if y in (y0 + 2, y0 + 5, y0 + 8) else "minecraft:deepslate_bricks"
        sb.set_block(cx - 3, y, z, blk)
        sb.set_block(cx + 3, y, z, blk)

    # Pointed arch top
    # y0+6: inverted stairs at +-2
    sb.set_block(cx - 2, y0 + 6, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 2, y0 + 6, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # y0+7: solid at +-2, inverted stairs at +-1, apex air at 0
    sb.set_block(cx - 2, y0 + 7, z, "minecraft:deepslate_bricks")
    sb.set_block(cx + 2, y0 + 7, z, "minecraft:deepslate_bricks")
    sb.set_block(cx - 1, y0 + 7, z, "minecraft:deepslate_brick_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, y0 + 7, z, "minecraft:deepslate_brick_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})

    # y0+8: Keystone lintel
    for dx in range(-2, 3):
        blk = "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:deepslate_bricks"
        sb.set_block(cx + dx, y0 + 8, z, blk)

    # y0+9: Cornice
    for dx in range(-3, 4):
        blk = "minecraft:waxed_cut_copper" if dx in (-2, 0, 2) else "minecraft:polished_deepslate"
        sb.set_block(cx + dx, y0 + 9, z, blk)

    # y0+10: Top roof cap
    for dx in range(-3, 4):
        sb.set_block(cx + dx, y0 + 10, z, "minecraft:deepslate_tiles")


def build_ground_arch_window_cap() -> StructureBuilder:
    """9x11x3 Gothic Emerald-and-Gold Stained Glass Bay Window apse (fallback cap)."""
    sb = StructureBuilder(9, 11, 3, name="caps/ground_arch_window")
    cx = 4

    # z=2: Connector arch slice flush with parent room
    carve_ground_arch_slice(sb, cx, 0, 2, carpet_center=False)
    sb.set_block(cx - 1, 2, 2, "minecraft:green_carpet")
    sb.set_block(cx + 1, 2, 2, "minecraft:green_carpet")
    sb.set_jigsaw(
        cx,
        2,
        2,
        "south_up",
        name=SOCKET_GROUND_LARGE,
        target=SOCKET_GROUND_LARGE,
        pool="minecraft:empty",
        final_state="minecraft:air",
        joint="aligned",
    )

    # z=1: Recessed interior window bay
    carve_ground_arch_slice(sb, cx, 0, 1, carpet_center=False)
    # Stone sill & wooden bench seat along base (y=2)
    for dx in range(-3, 4):
        if dx in (-3, 3):
            sb.set_block(cx + dx, 2, 1, "minecraft:polished_deepslate")
            sb.set_block(cx + dx, 3, 1, "minecraft:yellow_candle", {"candles": "3", "lit": "true", "waterlogged": "false"})
        elif dx == 0:
            sb.set_block(cx, 2, 1, "minecraft:dark_oak_slab", {"type": "bottom", "waterlogged": "false"})
        else:
            sb.set_block(cx + dx, 2, 1, "minecraft:dark_oak_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
    # Hanging lantern inside window arch apex
    sb.set_block(cx, 8, 1, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(cx, 7, 1, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # z=0: Exterior stained glass rose/lancet window facade
    # Solid lower stone plinth y=0..2
    for y in range(0, 3):
        for dx in range(-4, 5):
            blk = "minecraft:chiseled_deepslate" if (y == 2 and dx in (-2, 0, 2)) else "minecraft:deepslate_bricks"
            sb.set_block(cx + dx, y, 0, blk)
    # Side buttresses
    for y in range(3, 10):
        for dx in (-4, 4):
            sb.set_block(cx + dx, y, 0, "minecraft:deepslate_bricks")
        for dx in (-3, 3):
            sb.set_block(cx + dx, y, 0, "minecraft:polished_deepslate" if y in (3, 6, 9) else "minecraft:deepslate_bricks")
    # Lancet mullions & stained glass overlooking the mystic twilight void (dx -2..2, y 3..8)
    for y in range(3, 9):
        for dx in range(-2, 3):
            if y == 8 and dx in (-2, 2):
                sb.set_block(cx + dx, y, 0, "minecraft:deepslate_bricks")
            elif y == 7 and dx in (-2, 2):
                sb.set_block(cx + dx, y, 0, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            elif y == 8 and dx in (-1, 1):
                sb.set_block(cx + dx, y, 0, "minecraft:deepslate_brick_stairs", {"facing": "west" if dx < 0 else "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            elif dx == 0 and y in (5, 6):
                sb.set_block(cx + dx, y, 0, "minecraft:yellow_stained_glass_pane")
            elif (abs(dx) == 1 and y == 5) or (dx == 0 and y in (4, 7)):
                sb.set_block(cx + dx, y, 0, "minecraft:cyan_stained_glass_pane")
            else:
                sb.set_block(cx + dx, y, 0, "minecraft:green_stained_glass_pane")
    # Arch crown & exterior copper mansard eaves (y=9..10)
    for dx in range(-3, 4):
        sb.set_block(cx + dx, 9, 0, "minecraft:chiseled_deepslate" if dx == 0 else "minecraft:deepslate_bricks")
    for dx in range(-4, 5):
        sb.set_block(cx + dx, 10, 0, "minecraft:waxed_oxidized_cut_copper_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_ground_arch_bookshelf_cap() -> StructureBuilder:
    """9x11x3 Monumental Recessed Library Bookcase Alcove (fallback cap)."""
    sb = StructureBuilder(9, 11, 3, name="caps/ground_arch_bookshelf")
    rng = random.Random(20261226)
    cx = 4

    # z=2: Connector arch slice
    carve_ground_arch_slice(sb, cx, 0, 2, carpet_center=False)
    sb.set_block(cx - 1, 2, 2, "minecraft:green_carpet")
    sb.set_block(cx + 1, 2, 2, "minecraft:green_carpet")
    sb.set_jigsaw(
        cx,
        2,
        2,
        "south_up",
        name=SOCKET_GROUND_LARGE,
        target=SOCKET_GROUND_LARGE,
        pool="minecraft:empty",
        final_state="minecraft:air",
        joint="aligned",
    )

    # z=1: Floor-to-ceiling recessed bookcase apse with central reading lectern
    carve_ground_arch_slice(sb, cx, 0, 1, carpet_center=False)
    # Bookcases at dx = -3..-1 and +1..+3 (y=2..5), with central alcove at dx=0
    for y in range(2, 7):
        for dx in range(-3, 4):
            if y == 6 and abs(dx) == 3:
                continue
            if y in (2, 3) and dx in (-1, 0, 1):
                continue
            place_bookshelf_block(sb, cx + dx, y, 1, "south", rng)
    # Central alcove framing & scholarly lectern (inverted stairs form flat side tables supporting pot & candles!)
    sb.set_block(cx - 1, 2, 1, "minecraft:dark_oak_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx + 1, 2, 1, "minecraft:dark_oak_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
    sb.set_block(cx, 2, 1, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=make_written_book_nbt(
        "馆藏索引残页",
        "书架管理员",
        [
            "本龛封存自第三纪元整理记录。",
        ],
    ))
    sb.set_block(cx - 1, 3, 1, "minecraft:potted_fern")
    sb.set_block(cx + 1, 3, 1, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    # Overhead warm lantern
    sb.set_block(cx, 8, 1, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # z=0: Solid exterior stone back wall with copper trim
    for y in range(0, 10):
        for dx in range(-4, 5):
            if y in (2, 5, 8) and dx in (-4, 0, 4):
                blk = "minecraft:chiseled_deepslate"
            elif y in (3, 4, 6, 7) and dx in (-2, 2):
                blk = "minecraft:deepslate_tiles"
            else:
                blk = "minecraft:deepslate_bricks"
            sb.set_block(cx + dx, y, 0, blk)
    for dx in range(-4, 5):
        sb.set_block(cx + dx, 10, 0, "minecraft:waxed_oxidized_cut_copper_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_gallery_arch_alcove_cap() -> StructureBuilder:
    """7x11x3 Upper Gallery Lancet Study Bay (fallback cap)."""
    sb = StructureBuilder(7, 11, 3, name="caps/gallery_arch_alcove")
    rng = random.Random(20261227)
    cx = 3

    # z=2: Connector arch slice
    carve_gallery_arch_slice(sb, cx, 0, 2, carpet_center=False)
    sb.set_jigsaw(
        cx,
        2,
        2,
        "south_up",
        name=SOCKET_GALLERY_MEDIUM,
        target=SOCKET_GALLERY_MEDIUM,
        pool="minecraft:empty",
        final_state="minecraft:air",
        joint="aligned",
    )

    # z=1: Cozy upper gallery reading bay with flanking shelves and lantern
    carve_gallery_arch_slice(sb, cx, 0, 1, carpet_center=False)
    for y in range(2, 6):
        place_bookshelf_block(sb, cx - 2, y, 1, "south", rng)
        place_bookshelf_block(sb, cx + 2, y, 1, "south", rng)
    sb.set_block(cx, 2, 1, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"})
    sb.set_block(cx - 1, 2, 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(cx - 1, 3, 1, "minecraft:potted_azalea_bush")
    sb.set_block(cx + 1, 2, 1, "minecraft:barrel", {"facing": "up", "open": "false"})
    sb.set_block(cx + 1, 3, 1, "minecraft:yellow_candle", {"candles": "2", "lit": "true", "waterlogged": "false"})
    sb.set_block(cx, 7, 1, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # z=0: Exterior stone apse with tall emerald/gold stained-glass lancet window overlooking the void
    for y in range(0, 10):
        for dx in range(-3, 4):
            if dx == 0 and y in (3, 4, 5, 6):
                blk = "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane"
                sb.set_block(cx + dx, y, 0, blk)
            elif abs(dx) == 1 and y in (3, 4, 5):
                sb.set_block(cx + dx, y, 0, "minecraft:cyan_stained_glass_pane")
            elif y == 9:
                sb.set_block(cx + dx, y, 0, "minecraft:waxed_cut_copper" if dx in (-2, 0, 2) else "minecraft:polished_deepslate")
            else:
                sb.set_block(cx + dx, y, 0, "minecraft:deepslate_bricks")
    for dx in range(-3, 4):
        sb.set_block(cx + dx, 10, 0, "minecraft:waxed_oxidized_cut_copper_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    sb.auto_connect()
    return sb
