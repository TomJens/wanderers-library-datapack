"""47x47 Odd-Symmetric Macro-Tiles for the Infinite Wanderers' Library Void Dimension (MC 1.20.1).

Why 47 x H x 47?
- 47 <= 48 (strictly within Minecraft 1.20.1 Structure Block / Template max size 48^3)
- 47 is ODD (center = 23), so ALL 4 rotations (0/90/180/270 deg) keep every edge archway
  strictly centered at 23 with ZERO 1-block alignment shift!
- Sacred geometry with our existing hand-crafted modules:
  * Grand Reading Room (35) + 6 + 6 = 47
  * Medium Vertical Hubs (21) + 13 + 13 = 47  (13 = exact length of ground_straight & ground_reading_corridor!)
  * Crossroad Hub (9) + 19 + 19 = 47          (19 = exact length of ground_portal_hall!)

Every Macro-Tile exposes 4 Ground Archways (Y=0..10, width 9 centered at 23) AND
4 Upper Gallery Archways (Y=11..21, width 7 centered at 23) flush on x=0, x=46, z=0, z=46!
"""

from __future__ import annotations

import random

from ..structure import StructureBuilder
from .arch_caps import carve_gallery_arch_slice, carve_ground_arch_slice, place_bookshelf_block
from .corridors import (
    build_gallery_crossroad_corridor,
    build_ground_crossroad_corridor,
    build_ground_portal_hall,
    build_ground_reading_corridor,
    build_ground_straight_corridor,
)
from .grand_reading_room import build_grand_reading_room
from .medium_hubs import (
    build_escher_inverted_vault,
    build_reading_atrium,
    build_spiral_stair_atrium,
    build_suspension_bridge_chasm,
)

TILE_SIZE = 47
TC = 23


def _build_ground_arm(length: int, seed: int) -> StructureBuilder:
    """Build a 9 x 11 x length Ground Stacks Corridor arm (open on both Z ends, no Jigsaw)."""
    sb = StructureBuilder(9, 11, length, name=f"_tmp_garm_{length}")
    rng = random.Random(seed)
    cx = 4
    for z in range(length):
        carve_ground_arch_slice(sb, cx, 0, z, carpet_center=True)
        if z in (0, length - 1):
            continue
        if z % 3 == 0:
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        sb.set_block(1, 1, z, "minecraft:dark_oak_planks")
        sb.set_block(7, 1, z, "minecraft:dark_oak_planks")
        is_rib = (z == length // 2)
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
    sb.auto_connect()
    return sb


def _build_gallery_arm(length: int, seed: int) -> StructureBuilder:
    """Build a 7 x 11 x length Upper Gallery Skybridge arm overlooking the mystic twilight void."""
    sb = StructureBuilder(7, 11, length, name=f"_tmp_uarm_{length}")
    rng = random.Random(seed)
    cx = 3
    for z in range(length):
        carve_gallery_arch_slice(sb, cx, 0, z, carpet_center=True)
        if z in (0, length - 1):
            continue
        if z % 3 == 1:
            sb.set_block(cx, 1, z, "minecraft:ochre_froglight")
            sb.set_block(cx, 2, z, "minecraft:green_carpet")
        if z % 4 == 2:
            # Tall emerald & gold stained-glass window bay overlooking the void!
            for x_side in (0, 6):
                for y in range(3, 7):
                    sb.set_block(x_side, y, z, "minecraft:yellow_stained_glass_pane" if y == 5 else "minecraft:green_stained_glass_pane")
                sb.set_block(x_side, 2, z, "minecraft:polished_deepslate")
        elif z % 4 == 0:
            sb.set_block(cx, 7, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            for y in range(2, 6):
                place_bookshelf_block(sb, 1, y, z, "east", rng)
                place_bookshelf_block(sb, 5, y, z, "west", rng)
        if z % 2 == 0:
            sb.set_block(0, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            sb.set_block(6, 10, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
    sb.auto_connect()
    return sb


def _attach_4_gallery_arms(tile: StructureBuilder, arm_len: int, seed: int) -> None:
    """Attach 4 symmetrical Upper Gallery Skybridge arms (N, E, S, W) reaching edges 0 and 46."""
    arm = _build_gallery_arm(arm_len, seed)
    # North: x=20..26, z=0..arm_len-1
    tile.paste_from(arm, 20, 11, 0, rot_cw=0)
    # South: x=20..26, z=47-arm_len..46
    tile.paste_from(arm, 20, 11, TILE_SIZE - arm_len, rot_cw=2)
    # West: x=0..arm_len-1, z=20..26
    tile.paste_from(arm, 0, 11, 20, rot_cw=3)
    # East: x=47-arm_len..46, z=20..26
    tile.paste_from(arm, TILE_SIZE - arm_len, 11, 20, rot_cw=1)


def build_grand_hall_tile() -> StructureBuilder:
    """47x39x47 Macro-Tile: Grand Reading Room (35x39x35) + four 6-block double-decker corridor arms."""
    tile = StructureBuilder(TILE_SIZE, 39, TILE_SIZE, name="tiles/grand_hall_tile")
    hall = build_grand_reading_room(secondary=True)
    tile.paste_from(hall, 6, 0, 6, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    garm = _build_ground_arm(6, seed=7001)
    tile.paste_from(garm, 19, 0, 0, rot_cw=0)
    tile.paste_from(garm, 19, 0, 41, rot_cw=2)
    tile.paste_from(garm, 0, 0, 19, rot_cw=3)
    tile.paste_from(garm, 41, 0, 19, rot_cw=1)

    _attach_4_gallery_arms(tile, 6, seed=7002)
    tile.auto_connect()
    return tile


def _build_medium_hub_tile(name: str, hub: StructureBuilder, *, all_reading: bool = False, seed: int = 7100) -> StructureBuilder:
    """47x27x47 Macro-Tile: 21x27x21 Medium Hub centered + four 13-block double-decker corridor arms."""
    tile = StructureBuilder(TILE_SIZE, 27, TILE_SIZE, name=name)
    tile.paste_from(hub, 13, 0, 13, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    straight = build_ground_straight_corridor()
    reading = build_ground_reading_corridor()
    ns_arm = reading if all_reading else straight
    ew_arm = reading

    # Ground 13-block arms flush on all 4 boundaries (0..12 and 34..46)
    tile.paste_from(ns_arm, 19, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(ns_arm, 19, 0, 34, rot_cw=2, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(ew_arm, 0, 0, 19, rot_cw=3, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(ew_arm, 34, 0, 19, rot_cw=1, replace_jigsaw_with="minecraft:green_carpet")

    _attach_4_gallery_arms(tile, 13, seed=seed)
    tile.auto_connect()
    return tile


def build_spiral_hub_tile() -> StructureBuilder:
    return _build_medium_hub_tile("tiles/spiral_hub_tile", build_spiral_stair_atrium(), seed=7101)


def build_bridge_hub_tile() -> StructureBuilder:
    return _build_medium_hub_tile("tiles/bridge_hub_tile", build_suspension_bridge_chasm(), seed=7102)


def build_escher_hub_tile() -> StructureBuilder:
    return _build_medium_hub_tile("tiles/escher_hub_tile", build_escher_inverted_vault(), seed=7103)


def build_reading_hub_tile() -> StructureBuilder:
    return _build_medium_hub_tile("tiles/reading_hub_tile", build_reading_atrium(), all_reading=True, seed=7104)


def build_portal_nexus_tile() -> StructureBuilder:
    """47x22x47 Macro-Tile: Crossroad Hub + TWO full 19-block Portal Halls (8 staggered Ways!) + Reading Wings.

    Used at origin (0, 0) of the Library Dimension so entering players immediately arrive inside a
    Portal Hall with 8 staggered chiseled-bookshelf/obsidian Way portals, one of which converts to
    full chiseled_bookshelf & activates in glowing orange!
    """
    tile = StructureBuilder(TILE_SIZE, 22, TILE_SIZE, name="tiles/portal_nexus_tile")

    # Central double-decker crossroad (19..27 ground, 20..26 gallery)
    tile.paste_from(build_ground_crossroad_corridor(), 19, 0, 19, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(build_gallery_crossroad_corridor(), 20, 11, 20, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    # North (z=0..18) & South (z=28..46): TWO full 19-block Portal Halls (8 staggered Ways total!)
    portal_hall = build_ground_portal_hall()
    tile.paste_from(portal_hall, 19, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(portal_hall, 19, 0, 28, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    # West (x=0..18) & East (x=28..46): 13-block Reading Corridors + 6-block stacks connectors
    reading = build_ground_reading_corridor()
    stub = _build_ground_arm(6, seed=7201)
    tile.paste_from(reading, 0, 0, 19, rot_cw=3, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(stub, 13, 0, 19, rot_cw=3)
    tile.paste_from(stub, 28, 0, 19, rot_cw=1)
    tile.paste_from(reading, 34, 0, 19, rot_cw=1, replace_jigsaw_with="minecraft:green_carpet")

    # 20-block Upper Gallery Skybridges on all 4 arms (0..19 and 27..46) meeting central 20..26 crossroad
    _attach_4_gallery_arms(tile, 20, seed=7202)
    tile.auto_connect()
    return tile


def build_stacks_grid_tile() -> StructureBuilder:
    """47x22x47 Macro-Tile: Double-decker Infinite Stacks & Reading Corridor 4-way network."""
    tile = StructureBuilder(TILE_SIZE, 22, TILE_SIZE, name="tiles/stacks_grid_tile")

    tile.paste_from(build_ground_crossroad_corridor(), 19, 0, 19, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(build_gallery_crossroad_corridor(), 20, 11, 20, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")

    reading = build_ground_reading_corridor()
    straight = build_ground_straight_corridor()
    stub = _build_ground_arm(6, seed=7301)

    # North & South: Reading Corridors (13) + stacks stub (6)
    tile.paste_from(reading, 19, 0, 0, rot_cw=0, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(stub, 19, 0, 13, rot_cw=0)
    tile.paste_from(stub, 19, 0, 28, rot_cw=2)
    tile.paste_from(reading, 19, 0, 34, rot_cw=2, replace_jigsaw_with="minecraft:green_carpet")

    # West & East: Straight Stacks (13) + stacks stub (6)
    tile.paste_from(straight, 0, 0, 19, rot_cw=3, replace_jigsaw_with="minecraft:green_carpet")
    tile.paste_from(stub, 13, 0, 19, rot_cw=3)
    tile.paste_from(stub, 28, 0, 19, rot_cw=1)
    tile.paste_from(straight, 34, 0, 19, rot_cw=1, replace_jigsaw_with="minecraft:green_carpet")

    _attach_4_gallery_arms(tile, 20, seed=7302)
    tile.auto_connect()
    return tile


def build_stacks_grid_tile_ew() -> StructureBuilder:
    """47x22x47 Macro-Tile: Pre-rotated 90-deg variant of stacks_grid_tile (E/W Reading, N/S Straight).

    Pre-baking this variant lets `stamp_tile.mcfunction` place EVERY macro-tile with
    `~ ~ ~ none none`, completely eliminating Minecraft `place template` rotation-pivot offsets!
    """
    base = build_stacks_grid_tile()
    tile = StructureBuilder(TILE_SIZE, 22, TILE_SIZE, name="tiles/stacks_grid_tile_ew")
    tile.paste_from(base, 0, 0, 0, rot_cw=1)
    tile.auto_connect()
    return tile


def build_all_macro_tiles() -> dict[str, StructureBuilder]:
    return {
        "tiles/grand_hall_tile": build_grand_hall_tile(),
        "tiles/spiral_hub_tile": build_spiral_hub_tile(),
        "tiles/bridge_hub_tile": build_bridge_hub_tile(),
        "tiles/escher_hub_tile": build_escher_hub_tile(),
        "tiles/reading_hub_tile": build_reading_hub_tile(),
        "tiles/portal_nexus_tile": build_portal_nexus_tile(),
        "tiles/stacks_grid_tile": build_stacks_grid_tile(),
        "tiles/stacks_grid_tile_ew": build_stacks_grid_tile_ew(),
    }
