"""10 Distinct Botanical Courtyard Atriums (22x25x22) & Walkable Garden Bridges (MC 1.20.1).

Stamped at grid vertices `(vx*47 - 11, 64, vz*47 - 11)` inside the 24x24 guaranteed-clear
void skywells between every 4 meeting 47x47 macro-tiles (zero collision even with Grand Hall
octagonal corners, Medium Hubs, and winding S-bend corridors!).

10 completely distinct handcrafted variants in exact 2 : 2 : 1 style ratio (10/13 = 76.9% coverage):
  Style A — Ancient Lush Conservatory (4/10 = 40%, 2 walkable + 2 scenic):
    0. `courtyards/cons_ancient_oak_walk`      — Gnarled ancient dark-oak/azalea tree, crescent pond & reading bench
    1. `courtyards/cons_weeping_ruins_scenic`  — Mossy ruined stone arches draped in glowing berry curtains & spore pool
    2. `courtyards/cons_terraced_cascade_walk` — 3-tier stepped hanging garden terrace, dual pools & azalea pergola
    3. `courtyards/cons_floating_arbor_scenic` — Twin-tier floating ancient tree with hovering upper islet at Y=12..23
  Style B — Mystic Bioluminescent Fungal Abyss (4/10 = 40%, 2 walkable + 2 scenic):
    4. `courtyards/fungal_twin_spires_walk`    — Giant warped/crimson fungi, amethyst outcrops & blackstone boardwalk
    5. `courtyards/fungal_crimson_geode_scenic`— Colossal crimson dome overlooking a glowing amethyst crystal geode
    6. `courtyards/fungal_warped_lagoon_walk`  — Expansive bioluminescent lagoon crossed by warped-plank bridge & pillars
    7. `courtyards/fungal_floating_spores_scenic` — Suspended dual-canopy fungal grove with hovering upper spore island
  Style C — Classical Cloister Garden (2/10 = 20%, 1 walkable + 1 scenic):
    8. `courtyards/cloister_fountain_walk`     — Symmetrical oxidized-copper fountain cloister, bamboo planters & benches
    9. `courtyards/cloister_bamboo_pavilion_scenic` — Tranquil copper-eaved tea pavilion with lore lectern & bamboo ring

Plus `courtyards/bridge_n` and `courtyards/bridge_s` (`5x8x11`) punching framed mossy-deepslate
garden archways directly into adjacent open East-West Ground corridors for walkable courtyards!
"""

from __future__ import annotations

import math
import random

from ..structure import StructureBuilder, make_written_book_nbt

COURT_SIZE = 22
COURT_H = 25
LEAF_PROPS = {"persistent": "true", "distance": "7", "waterlogged": "false"}


def _set_leaf(sb: StructureBuilder, x: int, y: int, z: int, block: str) -> None:
    if sb.in_bounds(x, y, z):
        existing = sb.get_block(x, y, z)
        if existing is None or existing.name == "minecraft:air":
            sb.set_block(x, y, z, block, LEAF_PROPS)


def _hang_vertical_vine(
    sb: StructureBuilder,
    x: int,
    z: int,
    top_solid_y: int,
    length: int,
    *,
    plant_block: str,
    tip_block: str,
    berries_rng: random.Random | None = None,
) -> None:
    """Hang cave_vines or weeping_vines strictly below a verified full solid block."""
    actual: list[int] = []
    for i in range(1, length + 1):
        y = top_solid_y - i
        if y <= 2:
            break
        cur = sb.get_block(x, y, z)
        if cur is not None and cur.name != "minecraft:air":
            break
        actual.append(y)
    if not actual:
        return
    for idx, y in enumerate(actual):
        is_tip = (idx == len(actual) - 1)
        if is_tip:
            props = {"age": "25"}
            if berries_rng is not None:
                props["berries"] = "true" if berries_rng.random() < 0.65 else "false"
            sb.set_block(x, y, z, tip_block, props)
        else:
            props = {}
            if berries_rng is not None:
                props["berries"] = "true" if berries_rng.random() < 0.45 else "false"
            sb.set_block(x, y, z, plant_block, props if props else None)


def _grow_twisting_vine(sb: StructureBuilder, x: int, z: int, floor_y: int, height: int) -> None:
    """Grow twisting_vines upward strictly from a verified solid block (tip age=25 stops overgrowth)."""
    actual: list[int] = []
    for i in range(1, height + 1):
        y = floor_y + i
        if y >= COURT_H - 1:
            break
        cur = sb.get_block(x, y, z)
        if cur is not None and cur.name != "minecraft:air":
            break
        actual.append(y)
    for idx, y in enumerate(actual):
        if idx == len(actual) - 1:
            sb.set_block(x, y, z, "minecraft:twisting_vines", {"age": "25"})
        else:
            sb.set_block(x, y, z, "minecraft:twisting_vines_plant")


def _enclose_water_pool(
    sb: StructureBuilder,
    cells: list[tuple[int, int]],
    *,
    y_water: int = 1,
    floor_block: str,
    light_block: str,
    rim_block: str,
    sub_block: str,
) -> None:
    """Fill a guaranteed leak-proof water pool (solid bottom + solid 4-neighbor rim at y_water)."""
    cell_set = set(cells)
    for x, z in cells:
        sb.set_block(x, y_water - 1, z, light_block if (x + z) % 3 == 0 else floor_block)
        sb.set_block(x, y_water, z, "minecraft:water", {"level": "0"})
    for x, z in cells:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if (nx, nz) not in cell_set and sb.in_bounds(nx, y_water, nz):
                sb.set_block(nx, y_water - 1, nz, sub_block)
                cur = sb.get_block(nx, y_water, nz)
                if cur is None or cur.name in ("minecraft:air", "minecraft:water"):
                    sb.set_block(nx, y_water, nz, rim_block)


def _build_island_base(
    sb: StructureBuilder,
    *,
    walkable: bool,
    rim_block: str,
    sub_block: str,
    top_blocks: tuple[str, ...],
    rng: random.Random,
    wall_block: str = "minecraft:mossy_stone_brick_wall",
    lantern_block: str = "minecraft:lantern",
    radius: float = 9.6,
) -> None:
    """Sculpt a rounded floating island deck at Y=0..1 (with flush N/S bridge docking pads if walkable)."""
    cx, cz = 10.5, 10.5
    for x in range(COURT_SIZE):
        for z in range(COURT_SIZE):
            dist = math.hypot(x - cx, z - cz)
            if dist <= radius:
                sb.set_block(x, 0, z, sub_block)
                if dist >= radius - 1.3:
                    sb.set_block(x, 1, z, rim_block)
                else:
                    sb.set_block(x, 1, z, rng.choice(top_blocks))
            elif dist <= radius + 0.8 and (x + z) % 2 == 0:
                sb.set_block(x, 0, z, sub_block)

    if walkable:
        for z in (0, 1, 2, 3, 18, 19, 20, 21):
            for x in range(9, 14):
                sb.set_block(x, 0, z, sub_block)
                if x in (9, 13):
                    sb.set_block(x, 1, z, rim_block)
                    if z in (0, 21):
                        sb.set_block(x, 2, z, wall_block)
                        sb.set_block(x, 3, z, lantern_block, {"hanging": "false", "waterlogged": "false"})
                else:
                    sb.set_block(x, 1, z, "minecraft:polished_deepslate" if x == 11 else rim_block)


def _scatter_lush_ground(
    sb: StructureBuilder,
    rng: random.Random,
    *,
    exclude_x: tuple[int, int] | None = None,
    y_floor: int = 1,
) -> None:
    """Populate moss/grass surfaces with flowering azaleas, ferns, and glowing moss carpets."""
    for x in range(2, 20):
        for z in range(2, 20):
            if exclude_x is not None and exclude_x[0] <= x <= exclude_x[1]:
                continue
            fl = sb.get_block(x, y_floor, z)
            ab = sb.get_block(x, y_floor + 1, z)
            if fl is None or ab is not None:
                continue
            if fl.name in ("minecraft:moss_block", "minecraft:grass_block", "minecraft:rooted_dirt", "minecraft:podzol"):
                r = rng.random()
                if r < 0.08:
                    sb.set_block(x, y_floor + 1, z, "minecraft:flowering_azalea")
                elif r < 0.16:
                    sb.set_block(x, y_floor + 1, z, "minecraft:azalea")
                elif r < 0.25:
                    sb.set_block(x, y_floor + 1, z, "minecraft:fern")
                elif r < 0.33:
                    sb.set_block(x, y_floor, z, "minecraft:ochre_froglight")
                    sb.set_block(x, y_floor + 1, z, "minecraft:moss_carpet")


def _build_giant_fungus(
    sb: StructureBuilder,
    sx: int,
    sz: int,
    height: int,
    *,
    base_y: int = 2,
    warped: bool,
    rng: random.Random,
    cap_rad: int | None = None,
) -> list[tuple[int, int, int]]:
    """Build a sculpted Giant Warped or Crimson Fungus with glowing shroomlight cores; return solid cap undersides."""
    stem = "minecraft:warped_stem" if warped else "minecraft:crimson_stem"
    wart = "minecraft:warped_wart_block" if warped else "minecraft:nether_wart_block"
    for y in range(base_y, min(COURT_H - 2, base_y + height)):
        sb.set_block(sx, y, sz, stem, {"axis": "y"})
        if y < base_y + 3 and sb.in_bounds(sx + 1, y, sz):
            sb.set_block(sx + 1, y, sz, stem, {"axis": "y"})

    cap_y = min(COURT_H - 3, base_y + height)
    rad = cap_rad if cap_rad is not None else (3 if height < 12 else 4)
    hang_spots: list[tuple[int, int, int]] = []
    for dy in range(-2, 3):
        r_layer = rad if dy <= 0 else max(1, rad - dy)
        for dx in range(-r_layer, r_layer + 1):
            for dz in range(-r_layer, r_layer + 1):
                if abs(dx) == r_layer and abs(dz) == r_layer:
                    continue
                px, py, pz = sx + dx, cap_y + dy, sz + dz
                if not sb.in_bounds(px, py, pz):
                    continue
                if dy == -2 and (abs(dx) < r_layer and abs(dz) < r_layer):
                    continue
                is_light = (dy == -1 and (abs(dx) + abs(dz) == 2)) or (dy == 0 and dx == 0 and dz == 0)
                sb.set_block(px, py, pz, "minecraft:shroomlight" if is_light else wart)
                if dy == -2 and (abs(dx) == r_layer or abs(dz) == r_layer) and rng.random() < 0.38:
                    hang_spots.append((px, py, pz))
    return hang_spots


def _scatter_fungal_ground(
    sb: StructureBuilder,
    rng: random.Random,
    *,
    exclude_x: tuple[int, int] | None = None,
    y_floor: int = 1,
) -> None:
    """Populate nylium floors with fungi, roots, sprouts, and twisting vines."""
    for x in range(2, 20):
        for z in range(2, 20):
            if exclude_x is not None and exclude_x[0] <= x <= exclude_x[1]:
                continue
            fl = sb.get_block(x, y_floor, z)
            ab = sb.get_block(x, y_floor + 1, z)
            if fl is None or ab is not None:
                continue
            if fl.name == "minecraft:warped_nylium":
                r = rng.random()
                if r < 0.09:
                    _grow_twisting_vine(sb, x, z, y_floor, rng.randint(2, 5))
                elif r < 0.17:
                    sb.set_block(x, y_floor + 1, z, "minecraft:warped_fungus")
                elif r < 0.28:
                    sb.set_block(x, y_floor + 1, z, "minecraft:warped_roots")
                elif r < 0.36:
                    sb.set_block(x, y_floor + 1, z, "minecraft:nether_sprouts")
            elif fl.name == "minecraft:crimson_nylium":
                r = rng.random()
                if r < 0.14:
                    sb.set_block(x, y_floor + 1, z, "minecraft:crimson_fungus")
                elif r < 0.28:
                    sb.set_block(x, y_floor + 1, z, "minecraft:crimson_roots")


# =============================================================================
# STYLE A (40% = 4 Variants): Ancient Lush Conservatory (幽邃古秘境温室风)
# =============================================================================

def _build_cons_ancient_oak_walk() -> StructureBuilder:
    """Variant 0 (Walkable Conservatory): Gnarled ancient dark-oak/azalea tree, crescent pond & bench."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cons_ancient_oak_walk")
    rng = random.Random(9101)
    _build_island_base(
        sb,
        walkable=True,
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
        top_blocks=("minecraft:moss_block", "minecraft:moss_block", "minecraft:rooted_dirt", "minecraft:grass_block"),
        rng=rng,
    )

    pond_cells = [(x, z) for x in range(14, 17) for z in range(8, 14) if not (x == 16 and z in (8, 13))]
    _enclose_water_pool(
        sb,
        pond_cells,
        floor_block="minecraft:mossy_cobblestone",
        light_block="minecraft:verdant_froglight",
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
    )

    for z in range(2, 20):
        wx = 11 if (z <= 5 or z >= 16) else (12 if z in (6, 15) else 13)
        sb.set_block(wx, 1, z, "minecraft:polished_deepslate" if z % 2 == 0 else "minecraft:mossy_stone_bricks")
        sb.set_block(wx - 1, 1, z, "minecraft:moss_block")

    for z in (9, 10, 11):
        sb.set_block(6, 1, z, "minecraft:polished_deepslate")
        sb.set_block(6, 2, z, "minecraft:dark_oak_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
    for bz in (8, 12):
        sb.set_block(6, 2, bz, "minecraft:mossy_stone_brick_wall")
        sb.set_block(6, 3, bz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    tx, tz = 8, 10
    for rx, rz in ((tx - 2, tz), (tx + 2, tz + 1), (tx, tz - 2), (tx + 1, tz + 2)):
        sb.set_block(rx, 2, rz, "minecraft:dark_oak_wood")
    for y in range(2, 14):
        ox = 0 if y < 7 else (1 if y < 11 else 2)
        oz = 0 if y < 8 else (1 if y < 12 else 0)
        for dx in (0, 1):
            for dz in (0, 1):
                if y > 10 and dx == 0 and dz == 1:
                    continue
                sb.set_block(tx + ox + dx, y, tz + oz + dz, "minecraft:dark_oak_wood")

    branches = [
        (tx + 2, 13, tz + 1, -4, 4, -3),
        (tx + 2, 14, tz + 1, 5, 4, -3),
        (tx + 2, 14, tz + 1, 5, 5, 4),
        (tx + 2, 13, tz + 1, -4, 5, 4),
        (tx + 2, 15, tz + 1, 0, 6, 0),
    ]
    solid_hangs: list[tuple[int, int, int]] = []
    for bx, by, bz, dx_t, dy_t, dz_t in branches:
        for s in range(1, 7):
            px = int(round(bx + dx_t * s / 6))
            py = int(round(by + dy_t * s / 6))
            pz = int(round(bz + dz_t * s / 6))
            if sb.in_bounds(px, py, pz):
                sb.set_block(px, py, pz, "minecraft:dark_oak_wood")
                if s in (3, 5):
                    solid_hangs.append((px, py, pz))
        cx_c, cy_c, cz_c, rad = bx + dx_t, by + dy_t, bz + dz_t, 4
        for dy in range(-2, 4):
            for dx in range(-rad, rad + 1):
                for dz in range(-rad, rad + 1):
                    if dx * dx + (dy * 1.45) ** 2 + dz * dz <= rad * rad + rng.uniform(-1.5, 1.2):
                        leaf = rng.choices(("minecraft:azalea_leaves", "minecraft:flowering_azalea_leaves", "minecraft:dark_oak_leaves"), weights=(4, 3, 3))[0]
                        _set_leaf(sb, cx_c + dx, cy_c + dy, cz_c + dz, leaf)
        if sb.in_bounds(cx_c, cy_c - 1, cz_c):
            sb.set_block(cx_c, cy_c - 1, cz_c, "minecraft:moss_block")
            sb.set_block(cx_c, cy_c - 2, cz_c, "minecraft:spore_blossom")
            for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if sb.in_bounds(cx_c + ox, cy_c - 1, cz_c + oz):
                    sb.set_block(cx_c + ox, cy_c - 1, cz_c + oz, "minecraft:moss_block")
                    solid_hangs.append((cx_c + ox, cy_c - 1, cz_c + oz))

    for idx, (ax, ay, az) in enumerate(solid_hangs):
        if idx % 3 == 0 and ay - 3 > 4:
            sb.set_block(ax, ay - 1, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 2, az, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _hang_vertical_vine(sb, ax, az, ay, rng.randint(3, 6), plant_block="minecraft:cave_vines_plant", tip_block="minecraft:cave_vines", berries_rng=rng)

    _scatter_lush_ground(sb, rng, exclude_x=(10, 13))
    for x, z in pond_cells:
        if rng.random() < 0.28 and sb.get_block(x, 2, z) is None:
            sb.set_block(x, 2, z, "minecraft:lily_pad")
    sb.auto_connect()
    return sb


def _build_cons_weeping_ruins_scenic() -> StructureBuilder:
    """Variant 1 (Scenic Conservatory): Overgrown ruined Gothic arches draped in glowing berry curtains over emerald pool."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cons_weeping_ruins_scenic")
    rng = random.Random(9102)
    _build_island_base(
        sb,
        walkable=False,
        rim_block="minecraft:mossy_cobblestone",
        sub_block="minecraft:cobbled_deepslate",
        top_blocks=("minecraft:moss_block", "minecraft:moss_block", "minecraft:podzol", "minecraft:rooted_dirt"),
        rng=rng,
    )

    # Large central emerald-lit reflecting basin (x=7..14, z=7..14)
    pool_cells = [(x, z) for x in range(7, 15) for z in range(7, 15) if math.hypot(x - 10.5, z - 10.5) <= 4.3]
    _enclose_water_pool(
        sb,
        pool_cells,
        floor_block="minecraft:mossy_stone_bricks",
        light_block="minecraft:verdant_froglight",
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
    )

    # Twin intersecting tall mossy Gothic ruin arches rising to Y=19 (dramatic silhouette from Floor 2!)
    hang_nodes: list[tuple[int, int, int]] = []
    # Four corner stone piers at (6,6), (15,6), (6,15), (15,15)
    for px, pz in ((6, 6), (15, 6), (6, 15), (15, 15)):
        for y in range(2, 14):
            blk = "minecraft:moss_block" if (y in (6, 11, 13)) else ("minecraft:mossy_stone_bricks" if y % 2 == 0 else "minecraft:cracked_deepslate_bricks")
            sb.set_block(px, y, pz, blk)
            if y == 2:
                for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if sb.get_block(px + ox, 1, pz + oz) is not None and sb.get_block(px + ox, 2, pz + oz) is None:
                        sb.set_block(px + ox, 2, pz + oz, "minecraft:mossy_cobblestone")

    # Crossed mossy stone sky-arches spanning diagonally across the pool (Y=13..20)
    for t in range(10):
        u = t / 9.0
        arch_y = int(round(13 + 7 * math.sin(u * math.pi)))
        x1 = int(round(6 + 9 * u))
        z1 = int(round(6 + 9 * u))
        x2 = int(round(15 - 9 * u))
        z2 = int(round(6 + 9 * u))
        for ax, az in ((x1, z1), (x2, z2)):
            sb.set_block(ax, arch_y, az, "minecraft:moss_block" if t % 2 == 0 else "minecraft:mossy_stone_bricks")
            sb.set_block(ax, arch_y + 1, az, "minecraft:moss_block")
            if t in (2, 4, 5, 7):
                hang_nodes.append((ax, arch_y, az))
            # Clinging flowering azalea leaves cascading off the stone ruin ribs
            for dx, dy, dz in ((-1, 1, 0), (1, 1, 0), (0, 2, 0), (0, 1, -1), (0, 1, 1)):
                if rng.random() < 0.72:
                    _set_leaf(sb, ax + dx, arch_y + dy, az + dz, "minecraft:flowering_azalea_leaves" if rng.random() < 0.45 else "minecraft:azalea_leaves")

    # Central keystone crown with spore blossom & hanging chandelier lantern over water
    sb.set_block(10, 20, 10, "minecraft:moss_block")
    sb.set_block(11, 20, 11, "minecraft:moss_block")
    sb.set_block(10, 19, 10, "minecraft:spore_blossom")
    for cy in range(15, 20):
        sb.set_block(11, cy, 11, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
    sb.set_block(11, 14, 11, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # Long curtains of glowing berry cave_vines cascading down toward the reflecting pool!
    for ax, ay, az in hang_nodes:
        _hang_vertical_vine(sb, ax, az, ay, rng.randint(5, 9), plant_block="minecraft:cave_vines_plant", tip_block="minecraft:cave_vines", berries_rng=rng)

    # Outer shrubs & lily pads
    _scatter_lush_ground(sb, rng)
    for x, z in pool_cells:
        if rng.random() < 0.24 and sb.get_block(x, 2, z) is None:
            sb.set_block(x, 2, z, "minecraft:lily_pad")
    sb.auto_connect()
    return sb


def _build_cons_terraced_cascade_walk() -> StructureBuilder:
    """Variant 2 (Walkable Conservatory): Stepped 3-tier mossy hanging garden with azalea pergola & twin pools."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cons_terraced_cascade_walk")
    rng = random.Random(9103)
    _build_island_base(
        sb,
        walkable=True,
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
        top_blocks=("minecraft:moss_block", "minecraft:grass_block", "minecraft:moss_block", "minecraft:rooted_dirt"),
        rng=rng,
    )

    # Straight central garden avenue (x=10..12, z=2..19) beneath a lush overhead dark-oak & flowering-azalea pergola!
    for z in range(2, 20):
        for x in (10, 11, 12):
            sb.set_block(x, 1, z, "minecraft:polished_deepslate" if x == 11 else "minecraft:mossy_stone_bricks")

    # Pergola wooden arches at z = 5, 10, 15 rising to Y=7, draped in leaves & hanging vines
    for pz in (5, 10, 15):
        for y in range(2, 7):
            sb.set_block(9, y, pz, "minecraft:stripped_dark_oak_log", {"axis": "y"})
            sb.set_block(13, y, pz, "minecraft:stripped_dark_oak_log", {"axis": "y"})
        for x in range(9, 14):
            sb.set_block(x, 7, pz, "minecraft:dark_oak_wood" if x in (9, 11, 13) else "minecraft:moss_block")
            for dz in (-1, 0, 1):
                _set_leaf(sb, x, 8, pz + dz, "minecraft:flowering_azalea_leaves" if (x + dz) % 2 == 0 else "minecraft:azalea_leaves")
        sb.set_block(11, 6, pz, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    # Overhead longitudinal pergola rafters + spore blossoms
    for z in range(5, 16):
        sb.set_block(9, 7, z, "minecraft:dark_oak_wood")
        sb.set_block(13, 7, z, "minecraft:dark_oak_wood")
        if z in (7, 13):
            sb.set_block(11, 7, z, "minecraft:moss_block")
            sb.set_block(11, 6, z, "minecraft:spore_blossom")

    # Raised Terraced Botanical Beds on BOTH West (x=3..7) and East (x=14..18) flanks!
    for side_xs in ((4, 5, 6, 7), (14, 15, 16, 17)):
        # Tier 2 (Y=2..3)
        for x in side_xs:
            for z in range(5, 17):
                sb.set_block(x, 2, z, "minecraft:mossy_stone_bricks" if (x in (side_xs[0], side_xs[-1]) or z in (5, 16)) else "minecraft:moss_block")
        # Tier 3 raised back planter (outermost 2 cols, Y=3..4)
        outer = side_xs[:2] if side_xs[0] < 10 else side_xs[-2:]
        for x in outer:
            for z in range(7, 15):
                sb.set_block(x, 3, z, "minecraft:mossy_stone_bricks" if z in (7, 14) else "minecraft:moss_block")
        # Small enclosed reflecting pool nested inside Tier 2!
        mid_x = side_xs[2] if side_xs[0] < 10 else side_xs[1]
        p_cells = [(mid_x, z) for z in range(8, 14)]
        _enclose_water_pool(
            sb,
            p_cells,
            y_water=2,
            floor_block="minecraft:mossy_cobblestone",
            light_block="minecraft:ochre_froglight",
            rim_block="minecraft:mossy_stone_bricks",
            sub_block="minecraft:cobbled_deepslate",
        )
        # Tall twin azalea orchard trees rising from Tier 3 up to Y=16 so Floor 2 enjoys lush treetops!
        tree_x = outer[0] if side_xs[0] < 10 else outer[1]
        for tz in (8, 13):
            th = rng.randint(8, 11)
            for y in range(4, 4 + th):
                sb.set_block(tree_x, y, tz, "minecraft:dark_oak_log", {"axis": "y"})
            top_y = 4 + th
            for dy in range(-2, 3):
                rad = 2 if dy < 2 else 1
                for dx in range(-rad, rad + 1):
                    for dz in range(-rad, rad + 1):
                        if abs(dx) + abs(dz) <= rad + 1:
                            _set_leaf(sb, tree_x + dx, top_y + dy, tz + dz, "minecraft:flowering_azalea_leaves" if rng.random() < 0.45 else "minecraft:azalea_leaves")
            sb.set_block(tree_x, top_y - 1, tz, "minecraft:moss_block")
            _hang_vertical_vine(sb, tree_x, tz, top_y - 1, rng.randint(3, 5), plant_block="minecraft:cave_vines_plant", tip_block="minecraft:cave_vines", berries_rng=rng)

    _scatter_lush_ground(sb, rng, exclude_x=(9, 13), y_floor=1)
    _scatter_lush_ground(sb, rng, exclude_x=(9, 13), y_floor=2)
    _scatter_lush_ground(sb, rng, exclude_x=(9, 13), y_floor=3)
    sb.auto_connect()
    return sb


def _build_cons_floating_arbor_scenic() -> StructureBuilder:
    """Variant 3 (Scenic Conservatory): Twin-tier floating ancient island — lower moss isle + hovering upper tree islet at Y=12..23!"""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cons_floating_arbor_scenic")
    rng = random.Random(9104)
    _build_island_base(
        sb,
        walkable=False,
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
        top_blocks=("minecraft:moss_block", "minecraft:rooted_dirt", "minecraft:grass_block"),
        rng=rng,
        radius=8.4,
    )

    # Lower emerald lantern shrine ring on Y=1..2
    pool_cells = [(x, z) for x in range(8, 14) for z in range(8, 14) if math.hypot(x - 10.5, z - 10.5) <= 3.2]
    _enclose_water_pool(
        sb,
        pool_cells,
        floor_block="minecraft:mossy_cobblestone",
        light_block="minecraft:verdant_froglight",
        rim_block="minecraft:mossy_stone_bricks",
        sub_block="minecraft:cobbled_deepslate",
    )

    # Four taut anchor iron chains linking lower rim up to the hovering upper botanical islet (Y=2..12)!
    for cx_c, cz_c in ((7, 7), (14, 7), (7, 14), (14, 14)):
        sb.set_block(cx_c, 1, cz_c, "minecraft:chiseled_deepslate")
        for y in range(2, 12):
            sb.set_block(cx_c, y, cz_c, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Hovering Upper Mossy Islet at Y=11..13 (right at Floor 2 eye-level!)
    upper_hangs: list[tuple[int, int, int]] = []
    for x in range(5, 17):
        for z in range(5, 17):
            d = math.hypot(x - 10.5, z - 10.5)
            if d <= 5.4:
                sb.set_block(x, 12, z, "minecraft:cobbled_deepslate" if d > 3.2 else "minecraft:mossy_cobblestone")
                sb.set_block(x, 13, z, "minecraft:moss_block" if d < 4.4 else "minecraft:mossy_stone_bricks")
                if d <= 3.5:
                    sb.set_block(x, 11, z, "minecraft:cobbled_deepslate")
                if 2.2 <= d <= 4.8 and rng.random() < 0.24:
                    upper_hangs.append((x, 12 if d > 3.5 else 11, z))

    # Hanging spore blossoms, lanterns & glowing berry curtains dripping from the floating upper islet!
    sb.set_block(10, 11, 10, "minecraft:moss_block")
    sb.set_block(10, 10, 10, "minecraft:spore_blossom")
    sb.set_block(11, 11, 11, "minecraft:moss_block")
    sb.set_block(11, 10, 11, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
    for ax, ay, az in upper_hangs[:14]:
        _hang_vertical_vine(sb, ax, az, ay, rng.randint(4, 8), plant_block="minecraft:cave_vines_plant", tip_block="minecraft:cave_vines", berries_rng=rng)

    # Crown Ancient Flowering Tree atop the hovering upper islet (Y=14..23!)
    for y in range(14, 20):
        sb.set_block(10, y, 10, "minecraft:dark_oak_wood")
        sb.set_block(11, y, 11, "minecraft:dark_oak_wood")
        if y < 17:
            sb.set_block(10, y, 11, "minecraft:dark_oak_wood")
    for dy in range(-1, 5):
        rad = 5 - abs(dy - 1)
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                if dx * dx + dz * dz <= rad * rad + rng.uniform(-1.0, 1.0):
                    leaf = rng.choices(("minecraft:flowering_azalea_leaves", "minecraft:azalea_leaves", "minecraft:oak_leaves"), weights=(4, 4, 2))[0]
                    _set_leaf(sb, 10 + dx, 19 + dy, 10 + dz, leaf)

    _scatter_lush_ground(sb, rng, y_floor=1)
    _scatter_lush_ground(sb, rng, y_floor=13)
    sb.auto_connect()
    return sb


# =============================================================================
# STYLE B (40% = 4 Variants): Mystic Bioluminescent Fungal Abyss (奇幻菌光深渊风)
# =============================================================================

def _build_fungal_twin_spires_walk() -> StructureBuilder:
    """Variant 4 (Walkable Fungal): Twin warped & crimson giant fungi, amethyst outcrops & boardwalk."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/fungal_twin_spires_walk")
    rng = random.Random(9201)
    _build_island_base(
        sb,
        walkable=True,
        rim_block="minecraft:polished_blackstone_bricks",
        sub_block="minecraft:blackstone",
        top_blocks=("minecraft:warped_nylium", "minecraft:warped_nylium", "minecraft:crimson_nylium", "minecraft:deepslate_tiles"),
        rng=rng,
        wall_block="minecraft:polished_blackstone_brick_wall",
        lantern_block="minecraft:soul_lantern",
    )

    pool_cells = [(x, z) for x in range(5, 8) for z in range(8, 14)]
    _enclose_water_pool(
        sb,
        pool_cells,
        floor_block="minecraft:amethyst_block",
        light_block="minecraft:sea_lantern",
        rim_block="minecraft:polished_blackstone_bricks",
        sub_block="minecraft:blackstone",
    )

    for z in range(2, 20):
        sb.set_block(10, 1, z, "minecraft:warped_planks" if z % 2 == 0 else "minecraft:polished_deepslate")
        sb.set_block(11, 1, z, "minecraft:polished_deepslate")
        sb.set_block(12, 1, z, "minecraft:warped_planks" if z % 2 == 1 else "minecraft:polished_deepslate")
    for pz in (5, 16):
        for px in (9, 13):
            sb.set_block(px, 2, pz, "minecraft:polished_blackstone_brick_wall")
            sb.set_block(px, 3, pz, "minecraft:soul_lantern", {"hanging": "false", "waterlogged": "false"})

    h1 = _build_giant_fungus(sb, 15, 11, 15, warped=True, rng=rng)
    h2 = _build_giant_fungus(sb, 6, 15, 10, warped=False, rng=rng)
    h3 = _build_giant_fungus(sb, 14, 6, 8, warped=False, rng=rng)
    for idx, (ax, ay, az) in enumerate(h1 + h2 + h3):
        if idx % 4 == 0 and ay - 3 > 4:
            sb.set_block(ax, ay - 1, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 2, az, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _hang_vertical_vine(sb, ax, az, ay, rng.randint(2, 5), plant_block="minecraft:weeping_vines_plant", tip_block="minecraft:weeping_vines")

    for cx_a, cz_a in ((4, 7), (17, 14), (8, 17)):
        sb.set_block(cx_a, 1, cz_a, "minecraft:amethyst_block")
        sb.set_block(cx_a, 2, cz_a, "minecraft:amethyst_block")
        sb.set_block(cx_a, 3, cz_a, "minecraft:amethyst_cluster", {"facing": "up", "waterlogged": "false"})

    _scatter_fungal_ground(sb, rng, exclude_x=(9, 13))
    sb.auto_connect()
    return sb


def _build_fungal_crimson_geode_scenic() -> StructureBuilder:
    """Variant 5 (Scenic Fungal): Colossal Crimson Fungus dome overhanging a glowing cracked Amethyst Geode crater."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/fungal_crimson_geode_scenic")
    rng = random.Random(9202)
    _build_island_base(
        sb,
        walkable=False,
        rim_block="minecraft:blackstone",
        sub_block="minecraft:deepslate",
        top_blocks=("minecraft:crimson_nylium", "minecraft:crimson_nylium", "minecraft:warped_nylium", "minecraft:blackstone"),
        rng=rng,
    )

    # Cracked open Amethyst Geode Crater on SW side (centered around x=8, z=12)
    for x in range(4, 13):
        for z in range(8, 17):
            d = math.hypot(x - 8.0, z - 12.0)
            if d <= 4.2:
                sb.set_block(x, 0, z, "minecraft:deepslate")
                if d >= 3.1:
                    # Raised geode rim wall (calcite + blackstone shell)
                    sb.set_block(x, 1, z, "minecraft:calcite")
                    if rng.random() < 0.7:
                        sb.set_block(x, 2, z, "minecraft:amethyst_block")
                        if rng.random() < 0.55:
                            sb.set_block(x, 3, z, "minecraft:amethyst_cluster", {"facing": "up", "waterlogged": "false"})
                else:
                    sb.set_block(x, 1, z, "minecraft:budding_amethyst" if (x + z) % 3 == 0 else "minecraft:amethyst_block")
                    if d <= 1.8:
                        sb.set_block(x, 2, z, "minecraft:amethyst_block")
                        sb.set_block(x, 3, z, "minecraft:amethyst_cluster", {"facing": "up", "waterlogged": "false"})
                    elif rng.random() < 0.45:
                        sb.set_block(x, 2, z, "minecraft:amethyst_cluster", {"facing": "up", "waterlogged": "false"})

    # Colossal Crimson Giant Fungus towering over the geode (reaching Y=22!) + companion small warped cap
    h1 = _build_giant_fungus(sb, 14, 9, 16, warped=False, rng=rng, cap_rad=5)
    h2 = _build_giant_fungus(sb, 6, 6, 9, warped=True, rng=rng, cap_rad=3)
    for idx, (ax, ay, az) in enumerate(h1 + h2):
        if idx % 3 == 0 and ay - 4 > 4:
            sb.set_block(ax, ay - 1, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 2, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 3, az, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _hang_vertical_vine(sb, ax, az, ay, rng.randint(4, 8), plant_block="minecraft:weeping_vines_plant", tip_block="minecraft:weeping_vines")

    _scatter_fungal_ground(sb, rng)
    sb.auto_connect()
    return sb


def _build_fungal_warped_lagoon_walk() -> StructureBuilder:
    """Variant 6 (Walkable Fungal): Expansive glowing twilight lagoon crossed by warped-plank bridge & twisting vine pillars."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/fungal_warped_lagoon_walk")
    rng = random.Random(9203)
    _build_island_base(
        sb,
        walkable=True,
        rim_block="minecraft:polished_blackstone_bricks",
        sub_block="minecraft:blackstone",
        top_blocks=("minecraft:warped_nylium", "minecraft:warped_nylium", "minecraft:deepslate_tiles"),
        rng=rng,
        wall_block="minecraft:polished_blackstone_brick_wall",
        lantern_block="minecraft:soul_lantern",
    )

    # Expansive circular bioluminescent twilight lagoon covering the whole interior (r <= 6.8), split by central boardwalk!
    lagoon = [
        (x, z)
        for x in range(4, 18)
        for z in range(4, 18)
        if math.hypot(x - 10.5, z - 10.5) <= 6.5 and not (9 <= x <= 13)
    ]
    _enclose_water_pool(
        sb,
        lagoon,
        floor_block="minecraft:deepslate_tiles",
        light_block="minecraft:sea_lantern",
        rim_block="minecraft:polished_blackstone_bricks",
        sub_block="minecraft:blackstone",
    )

    # Elevated warped-plank & blackstone boardwalk straight across the glowing lagoon (x=10..12, z=2..19)
    for z in range(2, 20):
        sb.set_block(9, 1, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(13, 1, z, "minecraft:polished_blackstone_bricks")
        sb.set_block(10, 1, z, "minecraft:warped_planks")
        sb.set_block(11, 1, z, "minecraft:polished_deepslate" if z % 2 == 0 else "minecraft:warped_planks")
        sb.set_block(12, 1, z, "minecraft:warped_planks")
        if z in (6, 10, 14):
            # Arching warped-hyphae lantern gates over the boardwalk
            for y in range(2, 7):
                sb.set_block(9, y, z, "minecraft:warped_stem", {"axis": "y"})
                sb.set_block(13, y, z, "minecraft:warped_stem", {"axis": "y"})
            for x in range(9, 14):
                sb.set_block(x, 7, z, "minecraft:warped_wart_block")
            sb.set_block(11, 6, z, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        elif 4 <= z <= 17:
            sb.set_block(9, 2, z, "minecraft:warped_fence")
            sb.set_block(13, 2, z, "minecraft:warped_fence")

    # Four stepping-stone warped mushroom islets rising out of the lagoon on NW/NE/SW/SE!
    for ix, iz, is_w, h in ((6, 7, True, 11), (15, 7, False, 9), (6, 14, False, 10), (15, 14, True, 13)):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if abs(dx) + abs(dz) <= 1 and sb.in_bounds(ix + dx, 1, iz + dz):
                    sb.set_block(ix + dx, 0, iz + dz, "minecraft:blackstone")
                    sb.set_block(ix + dx, 1, iz + dz, "minecraft:warped_nylium" if is_w else "minecraft:crimson_nylium")
        hangs = _build_giant_fungus(sb, ix, iz, h, warped=is_w, rng=rng, cap_rad=3)
        for ax, ay, az in hangs[:3]:
            _hang_vertical_vine(sb, ax, az, ay, rng.randint(2, 4), plant_block="minecraft:weeping_vines_plant", tip_block="minecraft:weeping_vines")

    _scatter_fungal_ground(sb, rng, exclude_x=(9, 13))
    sb.auto_connect()
    return sb


def _build_fungal_floating_spores_scenic() -> StructureBuilder:
    """Variant 7 (Scenic Fungal): Suspended Dual-Canopy Abyssal Grove with hovering upper spore island at Y=11..23!"""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/fungal_floating_spores_scenic")
    rng = random.Random(9204)
    _build_island_base(
        sb,
        walkable=False,
        rim_block="minecraft:polished_blackstone_bricks",
        sub_block="minecraft:blackstone",
        top_blocks=("minecraft:warped_nylium", "minecraft:crimson_nylium", "minecraft:warped_nylium"),
        rng=rng,
        radius=8.2,
    )

    # Lower glowing shroomlight & twisting-vine spire ring
    for ax, az in ((7, 10), (14, 10), (10, 7), (10, 14)):
        sb.set_block(ax, 1, az, "minecraft:amethyst_block")
        sb.set_block(ax, 2, az, "minecraft:amethyst_cluster", {"facing": "up", "waterlogged": "false"})
    for ax, az in ((6, 8), (15, 13), (8, 15), (13, 6)):
        sb.set_block(ax, 1, az, "minecraft:warped_nylium")
        _grow_twisting_vine(sb, ax, az, 1, rng.randint(5, 8))

    # Hovering Upper Spore Island at Y=11..12 (suspended in the twilight void at Floor 2 height!)
    upper_hangs: list[tuple[int, int, int]] = []
    for x in range(5, 17):
        for z in range(5, 17):
            d = math.hypot(x - 10.5, z - 10.5)
            if d <= 5.2:
                sb.set_block(x, 11, z, "minecraft:blackstone" if d > 2.5 else "minecraft:shroomlight")
                sb.set_block(x, 12, z, "minecraft:crimson_nylium" if (x + z) % 2 == 0 else "minecraft:warped_nylium")
                if d <= 3.0:
                    sb.set_block(x, 10, z, "minecraft:blackstone")
                if 2.0 <= d <= 4.8 and rng.random() < 0.28:
                    upper_hangs.append((x, 11 if d > 3.0 else 10, z))

    for idx, (ax, ay, az) in enumerate(upper_hangs[:14]):
        if idx % 4 == 0:
            sb.set_block(ax, ay - 1, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 2, az, "minecraft:chain", {"axis": "y", "waterlogged": "false"})
            sb.set_block(ax, ay - 3, az, "minecraft:soul_lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            _hang_vertical_vine(sb, ax, az, ay, rng.randint(4, 7), plant_block="minecraft:weeping_vines_plant", tip_block="minecraft:weeping_vines")

    # Twin fungal parasols crowning the floating upper island (Y=13..22!)
    _build_giant_fungus(sb, 9, 9, 8, base_y=13, warped=True, rng=rng, cap_rad=3)
    _build_giant_fungus(sb, 13, 12, 6, base_y=13, warped=False, rng=rng, cap_rad=2)
    _scatter_fungal_ground(sb, rng, y_floor=1)
    _scatter_fungal_ground(sb, rng, y_floor=12)
    sb.auto_connect()
    return sb


# =============================================================================
# STYLE C (20% = 2 Variants): Classical Cloister Garden (雅致古典修道院庭院风)
# =============================================================================

def _build_cloister_fountain_walk() -> StructureBuilder:
    """Variant 8 (Walkable Cloister): Symmetrical oxidized-copper fountain cloister, bamboo planters & benches."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cloister_fountain_walk")
    rng = random.Random(9301)

    for x in range(2, 20):
        for z in range(2, 20):
            if x in (2, 19) and z in (2, 19):
                continue
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            is_edge = x in (2, 19) or z in (2, 19)
            if is_edge:
                sb.set_block(x, 1, z, "minecraft:waxed_oxidized_cut_copper")
                if not (9 <= x <= 13):
                    sb.set_block(x, 2, z, "minecraft:deepslate_brick_wall")
            else:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate" if (x + z) % 2 == 0 else "minecraft:deepslate_tiles")

    for cx_p, cz_p in ((3, 3), (18, 3), (3, 18), (18, 18)):
        sb.set_block(cx_p, 2, cz_p, "minecraft:chiseled_deepslate")
        sb.set_block(cx_p, 3, cz_p, "minecraft:deepslate_brick_wall")
        sb.set_block(cx_p, 4, cz_p, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    for z in (0, 1, 2, 19, 20, 21):
        for x in range(9, 14):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            if x in (9, 13):
                sb.set_block(x, 1, z, "minecraft:waxed_oxidized_cut_copper")
                if z in (0, 21):
                    sb.set_block(x, 2, z, "minecraft:deepslate_brick_wall")
                    sb.set_block(x, 3, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
            else:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")
                sb.set_block(x, 2, z, "minecraft:air")

    # Central symmetrical copper-and-stone fountain (x=8..13, z=8..13)
    for x in range(8, 14):
        for z in range(8, 14):
            on_rim = x in (8, 13) or z in (8, 13)
            sb.set_block(x, 0, z, "minecraft:ochre_froglight" if not on_rim else "minecraft:deepslate_bricks")
            if on_rim:
                sb.set_block(x, 1, z, "minecraft:waxed_oxidized_cut_copper")
                sb.set_block(x, 2, z, "minecraft:polished_deepslate_slab", {"type": "bottom", "waterlogged": "false"})
            else:
                sb.set_block(x, 1, z, "minecraft:water", {"level": "0"})
    for x in (10, 11):
        for z in (10, 11):
            sb.set_block(x, 1, z, "minecraft:chiseled_deepslate")
            sb.set_block(x, 2, z, "minecraft:waxed_oxidized_cut_copper")
    sb.set_block(10, 3, 10, "minecraft:deepslate_brick_wall")
    sb.set_block(10, 4, 10, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(11, 3, 11, "minecraft:deepslate_brick_wall")
    sb.set_block(11, 4, 11, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    for px0, pz0 in ((4, 4), (15, 4), (4, 15), (15, 15)):
        for dx in range(3):
            for dz in range(3):
                px, pz = px0 + dx, pz0 + dz
                sb.set_block(px, 1, pz, "minecraft:moss_block")
                if dx == 1 and dz == 1:
                    bh = rng.randint(10, 14)
                    for by in range(2, 2 + bh):
                        leaves_st = "none" if by < bh - 2 else ("small" if by < bh else "large")
                        sb.set_block(px, by, pz, "minecraft:bamboo", {"age": "1", "leaves": leaves_st, "stage": "0"})
                elif (dx + dz) % 2 == 1:
                    sb.set_block(px, 2, pz, "minecraft:flowering_azalea" if dx == 1 else "minecraft:azalea")
                else:
                    sb.set_block(px, 2, pz, "minecraft:azalea_leaves", LEAF_PROPS)

    for z in (10, 11):
        sb.set_block(5, 2, z, "minecraft:dark_oak_stairs", {"facing": "west", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        sb.set_block(16, 2, z, "minecraft:dark_oak_stairs", {"facing": "east", "half": "bottom", "shape": "straight", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def _build_cloister_bamboo_pavilion_scenic() -> StructureBuilder:
    """Variant 9 (Scenic Cloister): Tranquil copper-eaved tea pavilion encircled by tall bamboo grove & calm moat."""
    sb = StructureBuilder(COURT_SIZE, COURT_H, COURT_SIZE, name="courtyards/cloister_bamboo_pavilion_scenic")
    rng = random.Random(9302)

    # Outer octagonal-chamfered stone terrace with tranquil ring moat
    for x in range(2, 20):
        for z in range(2, 20):
            if abs(x - 10.5) + abs(z - 10.5) > 15.5:
                continue
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            sb.set_block(x, 1, z, "minecraft:mossy_stone_bricks")

    # Ring water moat (5 <= max(|x-10.5|,|z-10.5|) <= 6, strictly enclosed!)
    moat_cells = [
        (x, z)
        for x in range(4, 18)
        for z in range(4, 18)
        if 4.2 <= max(abs(x - 10.5), abs(z - 10.5)) <= 5.6
    ]
    _enclose_water_pool(
        sb,
        moat_cells,
        floor_block="minecraft:polished_deepslate",
        light_block="minecraft:ochre_froglight",
        rim_block="minecraft:waxed_oxidized_cut_copper",
        sub_block="minecraft:deepslate_bricks",
    )

    # Central raised stone tea-pavilion island (x=7..14, z=7..14)
    for x in range(7, 15):
        for z in range(7, 15):
            sb.set_block(x, 1, z, "minecraft:polished_deepslate" if (x + z) % 2 == 0 else "minecraft:dark_oak_planks")
            if x in (7, 14) or z in (7, 14):
                sb.set_block(x, 1, z, "minecraft:waxed_oxidized_cut_copper")

    # Four dark-oak pavilion corner columns + sweeping dual-tier oxidized-copper pagoda roof (Y=2..14!)
    for px, pz in ((8, 8), (13, 8), (8, 13), (13, 13)):
        for y in range(2, 8):
            sb.set_block(px, y, pz, "minecraft:stripped_dark_oak_log", {"axis": "y"})
    # Lower copper eaves (Y=8, x=7..14, z=7..14)
    for x in range(7, 15):
        for z in range(7, 15):
            if x in (7, 14) or z in (7, 14):
                sb.set_block(x, 8, z, "minecraft:waxed_oxidized_cut_copper_slab", {"type": "bottom", "waterlogged": "false"})
            else:
                sb.set_block(x, 8, z, "minecraft:dark_oak_planks")
    # Upper copper roof tiers (Y=9..12) + gold finial spire
    for x in range(8, 14):
        for z in range(8, 14):
            sb.set_block(x, 9, z, "minecraft:waxed_oxidized_cut_copper")
    for x in range(9, 13):
        for z in range(9, 13):
            sb.set_block(x, 10, z, "minecraft:waxed_weathered_cut_copper")
    for x in (10, 11):
        for z in (10, 11):
            sb.set_block(x, 11, z, "minecraft:waxed_copper_block")
    sb.set_block(10, 12, 10, "minecraft:gold_block")
    sb.set_block(11, 12, 11, "minecraft:gold_block")
    sb.set_block(10, 13, 10, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
    sb.set_block(11, 13, 11, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    # Centerpiece readable garden lore lectern + hanging lantern inside the tea pavilion
    garden_book = make_written_book_nbt(
        "竹亭观星记",
        "放逐司书",
        [
            "虚空之中亦有四时草木。\n\n翠竹倚铜檐，幽灯映池水，倦读之余可凭窗静观。",
        ],
    )
    sb.set_block(10, 2, 10, "minecraft:lectern", {"facing": "south", "has_book": "true", "powered": "false"}, nbt=garden_book)
    sb.set_block(11, 2, 11, "minecraft:potted_bamboo")
    sb.set_block(10, 7, 11, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})

    # Outer symmetrical ring of tall graceful bamboo groves (Y=2..17!) & trimmed flowering azalea hedges
    bamboo_spots = [
        (3, 6), (3, 10), (3, 15), (18, 6), (18, 11), (18, 15),
        (6, 3), (11, 3), (15, 3), (6, 18), (10, 18), (15, 18),
    ]
    for bx, bz in bamboo_spots:
        sb.set_block(bx, 1, bz, "minecraft:moss_block")
        bh = rng.randint(11, 16)
        for by in range(2, 2 + bh):
            leaves_st = "none" if by < bh - 3 else ("small" if by < bh - 1 else "large")
            sb.set_block(bx, by, bz, "minecraft:bamboo", {"age": "1", "leaves": leaves_st, "stage": "0"})
    for hx, hz in ((3, 8), (3, 13), (18, 8), (18, 13), (8, 3), (13, 3), (8, 18), (13, 18)):
        sb.set_block(hx, 1, hz, "minecraft:moss_block")
        sb.set_block(hx, 2, hz, "minecraft:flowering_azalea")
    for lx, lz in ((4, 4), (17, 4), (4, 17), (17, 17)):
        sb.set_block(lx, 2, lz, "minecraft:deepslate_brick_wall")
        sb.set_block(lx, 3, lz, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    sb.auto_connect()
    return sb


# =============================================================================
# Walkable Garden Footbridges (`bridge_n`, `bridge_s`)
# =============================================================================

def _build_garden_bridge(direction: str) -> StructureBuilder:
    """Build a 5x8x11 arched stone-and-dark-oak garden footbridge + framed corridor archway."""
    sb = StructureBuilder(5, 8, 11, name=f"courtyards/bridge_{direction}")
    arch_zs = (9, 10) if direction == "s" else (0, 1)
    lamp_z = 5

    for z in range(11):
        is_arch = z in arch_zs
        for x in range(5):
            for y in range(2, 7):
                sb.set_block(x, y, z, "minecraft:air")

        for x in range(5):
            sb.set_block(x, 0, z, "minecraft:deepslate_bricks")
            if x in (0, 4):
                sb.set_block(x, 1, z, "minecraft:mossy_stone_bricks")
            elif x == 2:
                sb.set_block(x, 1, z, "minecraft:polished_deepslate")
                if not is_arch and z % 2 == 0:
                    sb.set_block(x, 2, z, "minecraft:moss_carpet")
            else:
                sb.set_block(x, 1, z, "minecraft:dark_oak_planks")

        if is_arch:
            for y in range(2, 6):
                sb.set_block(0, y, z, "minecraft:chiseled_deepslate" if y == 2 else "minecraft:mossy_stone_bricks")
                sb.set_block(4, y, z, "minecraft:chiseled_deepslate" if y == 2 else "minecraft:mossy_stone_bricks")
            sb.set_block(1, 5, z, "minecraft:polished_deepslate_stairs", {"facing": "west", "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_block(3, 5, z, "minecraft:polished_deepslate_stairs", {"facing": "east", "half": "top", "shape": "straight", "waterlogged": "false"})
            sb.set_block(2, 5, z, "minecraft:air")
            for x in range(5):
                sb.set_block(x, 6, z, "minecraft:waxed_oxidized_cut_copper" if x == 2 else "minecraft:deepslate_bricks")
            if z in (9, 1):
                sb.set_block(2, 5, z, "minecraft:lantern", {"hanging": "true", "waterlogged": "false"})
        else:
            sb.set_block(0, 2, z, "minecraft:mossy_stone_brick_wall")
            sb.set_block(4, 2, z, "minecraft:mossy_stone_brick_wall")
            if z == lamp_z:
                sb.set_block(0, 3, z, "minecraft:mossy_stone_brick_wall")
                sb.set_block(0, 4, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})
                sb.set_block(4, 3, z, "minecraft:mossy_stone_brick_wall")
                sb.set_block(4, 4, z, "minecraft:lantern", {"hanging": "false", "waterlogged": "false"})

    sb.auto_connect()
    return sb


def build_all_courtyards() -> dict[str, StructureBuilder]:
    return {
        # Style A: Ancient Lush Conservatory (4/10 = 40%, 2 walkable + 2 scenic)
        "courtyards/cons_ancient_oak_walk": _build_cons_ancient_oak_walk(),
        "courtyards/cons_weeping_ruins_scenic": _build_cons_weeping_ruins_scenic(),
        "courtyards/cons_terraced_cascade_walk": _build_cons_terraced_cascade_walk(),
        "courtyards/cons_floating_arbor_scenic": _build_cons_floating_arbor_scenic(),
        # Style B: Mystic Bioluminescent Fungal Abyss (4/10 = 40%, 2 walkable + 2 scenic)
        "courtyards/fungal_twin_spires_walk": _build_fungal_twin_spires_walk(),
        "courtyards/fungal_crimson_geode_scenic": _build_fungal_crimson_geode_scenic(),
        "courtyards/fungal_warped_lagoon_walk": _build_fungal_warped_lagoon_walk(),
        "courtyards/fungal_floating_spores_scenic": _build_fungal_floating_spores_scenic(),
        # Style C: Classical Cloister Garden (2/10 = 20%, 1 walkable + 1 scenic)
        "courtyards/cloister_fountain_walk": _build_cloister_fountain_walk(),
        "courtyards/cloister_bamboo_pavilion_scenic": _build_cloister_bamboo_pavilion_scenic(),
        # Walkable arched footbridges
        "courtyards/bridge_n": _build_garden_bridge("n"),
        "courtyards/bridge_s": _build_garden_bridge("s"),
    }
