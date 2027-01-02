"""Minecraft 1.20.1 Infinite Void Dimension, Macro-Grid Generator & Chiseled-Bookshelf Orange Way Portal System.

Everything generated here uses strictly verified Minecraft Java Edition 1.20.1 syntax:
- Plural `functions/` and `tags/functions/` directories (pack_format 15)
- Pre-1.20.5 item NBT (`Count:1b,tag:{CustomModelData:7701}`) and `particle dust r g b size`
- Zero 1.20.2+ command macros (`$...`); uses `execute store result entity ... Pos` + scoreboards!
"""

from __future__ import annotations

import json
from pathlib import Path

NAMESPACE = "wanderers_library"
TILE_STRIDE = 47
TILE_BASE_Y = 64
ORANGE_PORTAL_CMD = 7701


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_fn(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def _empty_shelf_pred() -> str:
    return (
        "minecraft:chiseled_bookshelf["
        "slot_0_occupied=false,slot_1_occupied=false,slot_2_occupied=false,"
        "slot_3_occupied=false,slot_4_occupied=false,slot_5_occupied=false]"
    )


def _filled_shelf_state(facing: str) -> str:
    return (
        f"minecraft:chiseled_bookshelf[facing={facing},"
        "slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,"
        "slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]"
    )


def _make_frame_check_lines(axis: str) -> list[str]:
    """Generate 1.20.1 commands verifying a 4x5 (2x3 interior) book-filled chiseled_bookshelf frame.

    Origin `~ ~ ~` is the lower-West (axis='x') or lower-North (axis='z') interior cell of the 2x3 opening.
    Like a vanilla Nether Portal, the 4 corner blocks are purely optional (even if empty chiseled_bookshelf);
    only the 10 mandatory edge shelves must be `chiseled_bookshelf` with >=1 book each!
    Tracks `#wl_shape` (valid frame + clear interior + no existing portal) and `#wl_books` (all 10 shelves have >=1 book)
    separately so we can give clear Actionbar feedback if a player forgets to put a book in one shelf.
    """
    lines = [
        f"# Verify 2x3 interior chiseled_bookshelf frame along {axis.upper()}-axis (10 mandatory edge shelves >=1 book)",
        "scoreboard players set #wl_shape wl_tmp 1",
        "scoreboard players set #wl_books wl_tmp 1",
        "scoreboard players set #wl_ok wl_tmp 0",
    ]
    empty_shelf = _empty_shelf_pred()

    def coord(u: int, y: int) -> str:
        return f"~{u} ~{y} ~0" if axis == "x" else f"~0 ~{y} ~{u}"

    # 10 mandatory edge blocks: bottom (u=0,1 y=-1), top (u=0,1 y=3), sides (u=-1,2 y=0,1,2)
    mandatory = [(0, -1), (1, -1), (0, 3), (1, 3), (-1, 0), (-1, 1), (-1, 2), (2, 0), (2, 1), (2, 2)]
    for u, y in mandatory:
        c = coord(u, y)
        lines.append(f"execute unless block {c} minecraft:chiseled_bookshelf run scoreboard players set #wl_shape wl_tmp 0")
        lines.append(f"execute if block {c} {empty_shelf} run scoreboard players set #wl_books wl_tmp 0")

    # 6 interior blocks must be air / light
    for u in (0, 1):
        for y in (0, 1, 2):
            c = coord(u, y)
            lines.append(f"execute unless block {c} #{NAMESPACE}:portal_replaceable run scoreboard players set #wl_shape wl_tmp 0")

    # Must not already have an active portal anchor here
    center = "~1.0 ~0.0 ~0.5" if axis == "x" else "~0.5 ~0.0 ~1.0"
    lines.append(f"execute positioned {center} if entity @e[type=marker,tag=wl_portal_anchor,distance=..1.2] run scoreboard players set #wl_shape wl_tmp 0")
    lines.append("execute if score #wl_shape wl_tmp matches 1 if score #wl_books wl_tmp matches 1 run scoreboard players set #wl_ok wl_tmp 1")
    lines.append("execute if score #wl_shape wl_tmp matches 1 if score #wl_books wl_tmp matches 0 run scoreboard players set #wl_missing_books wl_tmp 1")
    return lines


def _make_supercell_hash_lines() -> list[str]:
    """Generate shared world-seeded 5x5 super-cell hash lines computing raw `#rsh wl_tmp`."""
    return [
        "scoreboard players operation #rsx wl_tmp = #sx wl_tmp",
        "scoreboard players operation #rsx wl_tmp += #world_seed wl_const",
        "scoreboard players add #rsx wl_tmp 817263541",
        "scoreboard players operation #rsx wl_tmp *= #p1 wl_const",
        "scoreboard players operation #rsz wl_tmp = #sz wl_tmp",
        "scoreboard players add #rsz wl_tmp 314159265",
        "scoreboard players operation #rsz wl_tmp *= #p2 wl_const",
        "scoreboard players operation #rsh wl_tmp = #rsx wl_tmp",
        "scoreboard players operation #rsh wl_tmp *= #rsz wl_tmp",
        "scoreboard players operation #rsh wl_tmp /= #256 wl_const",
        "scoreboard players operation #rsh wl_tmp += #rsx wl_tmp",
        "scoreboard players operation #rsh wl_tmp += #rsz wl_tmp",
        "scoreboard players operation #rsh wl_tmp *= #p3 wl_const",
        "scoreboard players operation #rsh wl_tmp /= #256 wl_const",
    ]


def _make_spawn_orange_curtain_lines(axis: str, side_role_tag: str) -> list[str]:
    """Generate 1.20.1 commands spawning the glowing animated orange Way portal curtain (2x3).

    Origin `~ ~ ~` is the lower-West (x) or lower-North (z) interior block corner.
    """
    lines = [
        f"# Spawn glowing animated ORANGE Way portal curtain ({axis.upper()}-axis, {side_role_tag})",
    ]
    if axis == "x":
        center = "~1.0 ~0.0 ~0.5"
        rot_quat = "[0f,0f,0f,1f]"
        axis_tag = "wl_axis_x"
    else:
        center = "~0.5 ~0.0 ~1.0"
        rot_quat = "[0f,0.7071068f,0f,0.7071068f]"
        axis_tag = "wl_axis_z"

    lines.append(
        f'summon minecraft:marker {center} {{Tags:["wl_portal_anchor","{side_role_tag}","{axis_tag}"]}}'
    )

    for u in (0, 1):
        for y in (0, 1, 2):
            if axis == "x":
                bpos = f"~{u} ~{y} ~0"
                dpos = f"~{u + 0.5} ~{y + 0.5} ~0.5"
            else:
                bpos = f"~0 ~{y} ~{u}"
                dpos = f"~0.5 ~{y + 0.5} ~{u + 0.5}"
            lines.append(f"setblock {bpos} minecraft:light[level=12]")
            lines.append(
                f"summon minecraft:item_display {dpos} "
                f'{{Tags:["wl_portal_fx","{axis_tag}"],'
                f'item:{{id:"minecraft:orange_stained_glass_pane",Count:1b,tag:{{CustomModelData:{ORANGE_PORTAL_CMD}}}}},'
                f'item_display:"fixed",'
                f'brightness:{{block:15,sky:15}},'
                f'transformation:{{left_rotation:{rot_quat},right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.0f,1.0f,1.0f]}}}}'
            )

    lines.append(f"playsound minecraft:block.portal.trigger block @a[distance=..24] {center} 1.0 1.15")
    lines.append(f"playsound minecraft:block.end_portal.spawn block @a[distance=..24] {center} 0.7 1.35")
    lines.append(f"particle minecraft:dust 1.0 0.48 0.05 1.6 {center} 0.8 1.2 0.8 0.02 45 force")
    lines.append(f"particle minecraft:flame {center} 0.7 1.1 0.7 0.03 24 force")
    return lines


def export_dimension_and_portal_system(out_dir: Path) -> None:
    """Write custom Void Dimension, Biome, Dimension Type, Tags, and all 1.20.1 mcfunctions."""
    data_ns = out_dir / "data" / NAMESPACE
    fn_root = data_ns / "functions"

    # -------------------------------------------------------------------------
    # 1. Custom Biome (`wanderers_library:library_void`) — Mystic Twilight Void
    # -------------------------------------------------------------------------
    _write_json(
        data_ns / "worldgen" / "biome" / "library_void.json",
        {
            "has_precipitation": False,
            "temperature": 0.5,
            "downfall": 0.0,
            "effects": {
                "sky_color": 658454,
                "fog_color": 594458,
                "water_color": 1933915,
                "water_fog_color": 665630,
                "mood_sound": {
                    "sound": "minecraft:ambient.cave",
                    "tick_delay": 6000,
                    "block_search_extent": 8,
                    "offset": 2.0,
                },
                "particle": {
                    "options": {
                        "type": "minecraft:warped_spore",
                    },
                    "probability": 0.0025,
                },
            },
            "spawners": {},
            "spawn_costs": {},
            "carvers": {},
            "features": [],
        },
    )

    # -------------------------------------------------------------------------
    # 2. Custom Dimension Type & Pure Void Dimension (`wanderers_library:library`)
    # -------------------------------------------------------------------------
    _write_json(
        data_ns / "dimension_type" / "library_type.json",
        {
            "ultrawarm": False,
            "natural": False,
            "coordinate_scale": 1.0,
            "has_skylight": False,
            "has_ceiling": False,
            "ambient_light": 0.14,
            "fixed_time": 18000,
            "piglin_safe": True,
            "bed_works": True,
            "respawn_anchor_works": True,
            "has_raids": False,
            "logical_height": 256,
            "min_y": 0,
            "height": 256,
            "infiniburn": "#minecraft:infiniburn_overworld",
            "effects": "minecraft:the_end",
            "monster_spawn_light_level": 0,
            "monster_spawn_block_light_limit": 0,
        },
    )

    _write_json(
        data_ns / "dimension" / "library.json",
        {
            "type": f"{NAMESPACE}:library_type",
            "generator": {
                "type": "minecraft:flat",
                "settings": {
                    "biome": f"{NAMESPACE}:library_void",
                    "lakes": False,
                    "features": False,
                    "layers": [],
                    "structure_overrides": [],
                },
            },
        },
    )

    # -------------------------------------------------------------------------
    # 3. Tags (load/tick function tags + portal_replaceable block tag)
    # -------------------------------------------------------------------------
    _write_json(
        out_dir / "data" / "minecraft" / "tags" / "functions" / "load.json",
        {"values": [f"{NAMESPACE}:load"]},
    )
    _write_json(
        out_dir / "data" / "minecraft" / "tags" / "functions" / "tick.json",
        {"values": [f"{NAMESPACE}:tick"]},
    )
    _write_json(
        data_ns / "tags" / "blocks" / "portal_replaceable.json",
        {
            "replace": False,
            "values": [
                "minecraft:air",
                "minecraft:cave_air",
                "minecraft:void_air",
                "minecraft:light",
            ],
        },
    )
    _write_json(
        data_ns / "tags" / "blocks" / "gaze_passable.json",
        {
            "replace": False,
            "values": [
                "minecraft:air",
                "minecraft:cave_air",
                "minecraft:void_air",
                "minecraft:light",
                "#minecraft:wool_carpets",
                "minecraft:moss_carpet",
                "#minecraft:candles",
                "#minecraft:climbable",
                "#minecraft:flower_pots",
                "#minecraft:banners",
                "#minecraft:signs",
                "#minecraft:all_hanging_signs",
                "#minecraft:flowers",
                "#minecraft:buttons",
                "#minecraft:pressure_plates",
                "#minecraft:rails",
                "minecraft:lantern",
                "minecraft:soul_lantern",
                "minecraft:chain",
                "minecraft:torch",
                "minecraft:wall_torch",
                "minecraft:soul_torch",
                "minecraft:soul_wall_torch",
                "minecraft:redstone_torch",
                "minecraft:redstone_wall_torch",
                "minecraft:end_rod",
                "minecraft:fern",
                "minecraft:grass",
                "minecraft:tall_grass",
                "minecraft:large_fern",
                "minecraft:hanging_roots",
                "minecraft:glow_lichen",
                "minecraft:spore_blossom",
                "minecraft:mangrove_propagule",
                "minecraft:water",
                "minecraft:lever",
                "minecraft:tripwire",
                "minecraft:tripwire_hook",
                "minecraft:redstone_wire",
                "minecraft:cobweb",
            ],
        },
    )

    # -------------------------------------------------------------------------
    # 4. Core Load & Tick Functions
    # -------------------------------------------------------------------------
    _write_fn(
        fn_root / "load.mcfunction",
        [
            "# Wanderers' Library 1.20.1 Infinite Dimension & 1:1 Orange Way Portal Setup",
            "scoreboard objectives add wl_tmp dummy",
            "scoreboard objectives add wl_const dummy",
            "scoreboard objectives add wl_clock dummy",
            "scoreboard objectives add wl_sfx_clock dummy",
            "scoreboard objectives add wl_anim dummy",
            "scoreboard objectives add wl_in_portal dummy",
            "scoreboard objectives add wl_p_charge dummy",
            "scoreboard objectives add wl_p_locked dummy",
            "scoreboard objectives add wl_p_grace dummy",
            "scoreboard objectives add wl_has_ret dummy",
            "scoreboard objectives add wl_ret_x dummy",
            "scoreboard objectives add wl_ret_y dummy",
            "scoreboard objectives add wl_ret_z dummy",
            "scoreboard objectives add wl_arrive_t dummy",
            f"scoreboard players set #stride wl_const {TILE_STRIDE}",
            "scoreboard players set #2 wl_const 2",
            "scoreboard players set #3 wl_const 3",
            "scoreboard players set #4 wl_const 4",
            "scoreboard players set #5 wl_const 5",
            "scoreboard players set #6 wl_const 6",
            "scoreboard players set #7 wl_const 7",
            "scoreboard players set #8 wl_const 8",
            "scoreboard players set #9 wl_const 9",
            "scoreboard players set #13 wl_const 13",
            "scoreboard players set #16 wl_const 16",
            "scoreboard players set #26 wl_const 26",
            "scoreboard players set #256 wl_const 256",
            "scoreboard players set #p1 wl_const 73856093",
            "scoreboard players set #p2 wl_const 19349663",
            "scoreboard players set #p3 wl_const 224682251",
            "scoreboard players set #1 wl_const 1",
            "# Capture actual Minecraft World Seed (lower 32 bits) so every world gets a unique deterministic Library layout!",
            "execute store result score #world_seed wl_const run seed",
            "scoreboard players operation #seed_p wl_const = #world_seed wl_const",
            "scoreboard players operation #seed_p wl_const %= #2 wl_const",
            "execute if score #seed_p wl_const matches ..-1 run scoreboard players add #seed_p wl_const 2",
            'tellraw @a [{"text":"[被放逐者之图书馆] ","color":"gold","bold":true},{"text":"混合迷宫双层虚空维度、植物中庭与 1:1 橙色门径系统已就绪（MC 1.20.1）","color":"green"}]',
        ],
    )

    _write_fn(
        fn_root / "tick.mcfunction",
        [
            "# Main tick loop (MC 1.20.1)",
            "scoreboard players add #tick wl_clock 1",
            "execute if score #tick wl_clock matches 20.. run scoreboard players set #tick wl_clock 0",
            "scoreboard players add #anim wl_anim 1",
            "execute if score #anim wl_anim matches 16.. run scoreboard players set #anim wl_anim 0",
            "",
            "# Initialize per-player portal state scores & reset current-tick inside flag",
            "scoreboard players set @a wl_in_portal 0",
            "scoreboard players add @a wl_p_charge 0",
            "scoreboard players add @a wl_p_locked 0",
            "scoreboard players add @a wl_p_grace 0",
            "scoreboard players add @a wl_has_ret 0",
            "scoreboard players add @a wl_arrive_t 0",
            "scoreboard players remove @a[scores={wl_p_grace=1..}] wl_p_grace 1",
            "",
            "# 1. Detect Heart of the Sea dropped/thrown into ANY cell of a book-filled chiseled_bookshelf frame in Overworld",
            f"execute in minecraft:overworld as @e[type=item,nbt={{Item:{{id:\"minecraft:heart_of_the_sea\"}}}}] at @s run function {NAMESPACE}:portal/try_activate_item",
            "",
            "# 2. Ambient particles & frame integrity check for active Orange Way Portals (every 4 ticks)",
            f"execute if score #tick wl_clock matches 0 run function {NAMESPACE}:portal/tick_portals",
            f"execute if score #tick wl_clock matches 4 run function {NAMESPACE}:portal/tick_portals",
            f"execute if score #tick wl_clock matches 8 run function {NAMESPACE}:portal/tick_portals",
            f"execute if score #tick wl_clock matches 12 run function {NAMESPACE}:portal/tick_portals",
            f"execute if score #tick wl_clock matches 16 run function {NAMESPACE}:portal/tick_portals",
            "",
            "# 3. Infinite 47x47 Macro-Grid Generation (5x5 radius, 4x/sec) around players inside wanderers_library:library",
            f"execute if score #tick wl_clock matches 0 in {NAMESPACE}:library as @a[nbt={{Dimension:\"{NAMESPACE}:library\"}}] at @s run function {NAMESPACE}:gen/update_around_player",
            f"execute if score #tick wl_clock matches 5 in {NAMESPACE}:library as @a[nbt={{Dimension:\"{NAMESPACE}:library\"}}] at @s run function {NAMESPACE}:gen/update_around_player",
            f"execute if score #tick wl_clock matches 10 in {NAMESPACE}:library as @a[nbt={{Dimension:\"{NAMESPACE}:library\"}}] at @s run function {NAMESPACE}:gen/update_around_player",
            f"execute if score #tick wl_clock matches 15 in {NAMESPACE}:library as @a[nbt={{Dimension:\"{NAMESPACE}:library\"}}] at @s run function {NAMESPACE}:gen/update_around_player",
            "",
            "# 3b. Clear stale wl_arriving if a player died or left wanderers_library:library mid-arrival",
            f'execute as @a[tag=wl_arriving] unless entity @s[nbt={{Dimension:"{NAMESPACE}:library"}}] run scoreboard players set @s wl_arrive_t 0',
            f'execute as @a[tag=wl_arriving] unless entity @s[nbt={{Dimension:"{NAMESPACE}:library"}}] run tag @s remove wl_arriving',
            "",
            "# 4. Complete arriving player placement inside a randomly activated Portal Hall Way",
            f"execute in {NAMESPACE}:library as @a[tag=wl_arriving,nbt={{Dimension:\"{NAMESPACE}:library\"}}] at @s run function {NAMESPACE}:portal/finish_arrival",
            "",
            "# 5. Strict 2x3 interior doorway detection (exact 1-block-deep portal column + light[level=12] center check!)",
            "#    Note: MC 1.20.1 dx/dy/dz adds +1, so dx=1,dy=2,dz=0 = exact 2x3x1 volume; block check requires player center INSIDE portal!",
            "execute in minecraft:overworld as @e[type=marker,tag=wl_portal_overworld,tag=wl_axis_x] at @s positioned ~-1.0 ~0.0 ~-0.5 as @a[dx=1,dy=2,dz=0] at @s if block ~ ~0.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 1",
            "execute in minecraft:overworld as @e[type=marker,tag=wl_portal_overworld,tag=wl_axis_x] at @s positioned ~-1.0 ~0.0 ~-0.5 as @a[dx=1,dy=2,dz=0] at @s if block ~ ~1.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 1",
            "execute in minecraft:overworld as @e[type=marker,tag=wl_portal_overworld,tag=wl_axis_z] at @s positioned ~-0.5 ~0.0 ~-1.0 as @a[dx=0,dy=2,dz=1] at @s if block ~ ~0.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 1",
            "execute in minecraft:overworld as @e[type=marker,tag=wl_portal_overworld,tag=wl_axis_z] at @s positioned ~-0.5 ~0.0 ~-1.0 as @a[dx=0,dy=2,dz=1] at @s if block ~ ~1.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 1",
            f"execute in {NAMESPACE}:library as @e[type=marker,tag=wl_portal_library,tag=wl_axis_z] at @s positioned ~-0.5 ~0.0 ~-1.0 as @a[dx=0,dy=2,dz=1] at @s if block ~ ~0.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 2",
            f"execute in {NAMESPACE}:library as @e[type=marker,tag=wl_portal_library,tag=wl_axis_z] at @s positioned ~-0.5 ~0.0 ~-1.0 as @a[dx=0,dy=2,dz=1] at @s if block ~ ~1.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 2",
            f"execute in {NAMESPACE}:library as @e[type=marker,tag=wl_portal_library,tag=wl_axis_x] at @s positioned ~-1.0 ~0.0 ~-0.5 as @a[dx=1,dy=2,dz=0] at @s if block ~ ~0.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 2",
            f"execute in {NAMESPACE}:library as @e[type=marker,tag=wl_portal_library,tag=wl_axis_x] at @s positioned ~-1.0 ~0.0 ~-0.5 as @a[dx=1,dy=2,dz=0] at @s if block ~ ~1.2 ~ minecraft:light[level=12] run scoreboard players set @s wl_in_portal 2",
            "",
            "# 6. Run 1:1 Vanilla Nether-Portal Charge, Orange Swirl Distortion VFX & Step-Out Re-Arm State Machine",
            f"execute as @a[tag=!wl_arriving] at @s run function {NAMESPACE}:portal/tick_player_portal",
            "",
            "# 7. Inject random 2,102-work library books into empty-book lecterns (`wl_book_slot`) & gaze-fill chiseled bookshelves",
            f"execute if score #tick wl_clock matches 0 in {NAMESPACE}:library as @e[type=marker,tag=wl_book_slot] at @s run function {NAMESPACE}:books/fill_lectern",
            f"execute if score #tick wl_clock matches 5 in {NAMESPACE}:library as @e[type=marker,tag=wl_book_slot] at @s run function {NAMESPACE}:books/fill_lectern",
            f"execute if score #tick wl_clock matches 10 in {NAMESPACE}:library as @e[type=marker,tag=wl_book_slot] at @s run function {NAMESPACE}:books/fill_lectern",
            f"execute if score #tick wl_clock matches 15 in {NAMESPACE}:library as @e[type=marker,tag=wl_book_slot] at @s run function {NAMESPACE}:books/fill_lectern",
            f"execute if score #tick wl_clock matches 0 in minecraft:overworld as @e[type=marker,tag=wl_book_slot] at @s run function {NAMESPACE}:books/fill_lectern",
            f"execute if score #tick wl_clock matches 2 in {NAMESPACE}:library as @e[type=marker,tag=wl_painting_slot] at @s run function {NAMESPACE}:decor/spawn_painting",
            f"execute if score #tick wl_clock matches 12 in {NAMESPACE}:library as @e[type=marker,tag=wl_painting_slot] at @s run function {NAMESPACE}:decor/spawn_painting",
            f"execute if score #tick wl_clock matches 2 in minecraft:overworld as @e[type=marker,tag=wl_painting_slot] at @s run function {NAMESPACE}:decor/spawn_painting",
            "# Lazy gaze-fill for chiseled bookshelves: Library every 4 ticks (staggered off tick_portals), Overworld every 10 ticks, Nether/End skipped",
            *[
                f'execute if score #tick wl_clock matches {t} in {NAMESPACE}:library as @a[nbt={{Dimension:"{NAMESPACE}:library"}}] at @s anchored eyes positioned ^ ^ ^0.5 anchored feet run function {NAMESPACE}:books/gaze_start'
                for t in (1, 5, 9, 13, 17)
            ],
            *[
                f'execute if score #tick wl_clock matches {t} in minecraft:overworld as @a[nbt={{Dimension:"minecraft:overworld"}}] at @s anchored eyes positioned ^ ^ ^0.5 anchored feet run function {NAMESPACE}:books/gaze_start'
                for t in (3, 13)
            ],
            "",
            "# Safety net: if a player falls below Y=20 anywhere in the Library dimension, return them gently to the origin hall",
            f"execute in {NAMESPACE}:library as @a[nbt={{Dimension:\"{NAMESPACE}:library\"}},tag=!wl_arriving] at @s if entity @s[y=-64,dy=84] run tp @s 23.5 {TILE_BASE_Y + 2} 23.5",
        ],
    )

    # -------------------------------------------------------------------------
    # 4b. Random Lectern Injection & Lazy Gaze-Fill for Chiseled Bookshelves (MC 1.20.1)
    # -------------------------------------------------------------------------
    _write_fn(
        fn_root / "books" / "fill_lectern.mcfunction",
        [
            "# One-shot random written_book injection from 2,102-work library pool for tagged lecterns",
            "execute unless block ~ ~ ~ minecraft:lectern run kill @s",
            "execute unless block ~ ~ ~ minecraft:lectern run return 0",
            'summon minecraft:armor_stand ~ ~ ~ {Invisible:1b,Marker:1b,NoGravity:1b,Silent:1b,Invulnerable:1b,Tags:["wl_book_tmp"]}',
            f"loot replace entity @e[type=minecraft:armor_stand,tag=wl_book_tmp,distance=..1.5,sort=nearest,limit=1] weapon.mainhand 1 loot {NAMESPACE}:books/wanderers_all",
            "data modify block ~ ~ ~ Book set from entity @e[type=minecraft:armor_stand,tag=wl_book_tmp,distance=..1.5,sort=nearest,limit=1] HandItems[0]",
            "data modify block ~ ~ ~ Page set value 0",
            "kill @e[type=minecraft:armor_stand,tag=wl_book_tmp,distance=..2]",
            "kill @s",
        ],
    )
    _write_fn(
        fn_root / "books" / "gaze_start.mcfunction",
        [
            "scoreboard players set #gaze_step wl_tmp 14",
            f"execute anchored feet run function {NAMESPACE}:books/gaze_step",
        ],
    )
    _write_fn(
        fn_root / "books" / "gaze_step.mcfunction",
        [
            f"execute if block ~ ~ ~ minecraft:chiseled_bookshelf run function {NAMESPACE}:books/fill_shelf",
            "execute if block ~ ~ ~ minecraft:chiseled_bookshelf run return 1",
            f"execute unless block ~ ~ ~ #{NAMESPACE}:gaze_passable run return 0",
            "scoreboard players remove #gaze_step wl_tmp 1",
            f"execute if score #gaze_step wl_tmp matches 1.. positioned ^ ^ ^0.5 run function {NAMESPACE}:books/gaze_step",
        ],
    )
    _write_fn(
        fn_root / "books" / "fill_shelf.mcfunction",
        [
            f"execute align xyz run function {NAMESPACE}:books/_fill_shelf_aligned",
        ],
    )
    fill_shelf_lines = [
        "# Executed aligned at (bx.0, by.0, bz.0) of a targeted minecraft:chiseled_bookshelf",
        "# Protect Way portal frames (both dormant `wl_way_slot` & active `wl_portal_library`) across all Portal Nexus Halls",
        "execute positioned ~-0.1 ~-3.1 ~-1.6 if entity @e[type=minecraft:marker,tag=wl_way_slot,dx=0,dy=4,dz=3] run return 0",
        "execute positioned ~-0.1 ~-3.1 ~-1.2 if entity @e[type=minecraft:marker,tag=wl_portal_library,tag=wl_axis_z,dx=0,dy=4,dz=3] run return 0",
        "execute positioned ~-1.2 ~-3.1 ~-0.1 if entity @e[type=minecraft:marker,tag=wl_portal_library,tag=wl_axis_x,dx=3,dy=4,dz=0] run return 0",
        "",
        "# Snapshot ALL 6 visual occupied slots lacking `Items[{Slot:kb}]` BEFORE calling loot replace (updateState preserves siblings!)",
        "scoreboard players set #s_any wl_tmp 0",
    ]
    for slot_i in range(6):
        fill_shelf_lines.append(f"scoreboard players set #s{slot_i} wl_tmp 0")
        fill_shelf_lines.append(
            f"execute if block ~ ~ ~ minecraft:chiseled_bookshelf[slot_{slot_i}_occupied=true] "
            f"unless data block ~ ~ ~ Items[{{Slot:{slot_i}b}}] run scoreboard players set #s{slot_i} wl_tmp 1"
        )
        fill_shelf_lines.append(
            f"execute if score #s{slot_i} wl_tmp matches 1 run scoreboard players set #s_any wl_tmp 1"
        )
    fill_shelf_lines.extend([
        "execute if score #s_any wl_tmp matches 0 run return 0",
        "",
        "# Populate empty visual slots on demand from the 2,102-work library corpus!",
    ])
    for slot_i in range(6):
        fill_shelf_lines.append(
            f"execute if score #s{slot_i} wl_tmp matches 1 run loot replace block ~ ~ ~ container.{slot_i} 1 loot {NAMESPACE}:books/wanderers_all"
        )
    _write_fn(fn_root / "books" / "_fill_shelf_aligned.mcfunction", fill_shelf_lines)

    # -------------------------------------------------------------------------
    # 5. Overworld Chiseled-Bookshelf Orange Portal Activation Functions
    # -------------------------------------------------------------------------
    _write_fn(fn_root / "portal" / "check_frame_x.mcfunction", _make_frame_check_lines("x"))
    _write_fn(fn_root / "portal" / "check_frame_z.mcfunction", _make_frame_check_lines("z"))
    _write_fn(fn_root / "portal" / "spawn_overworld_x.mcfunction", _make_spawn_orange_curtain_lines("x", "wl_portal_overworld"))
    _write_fn(fn_root / "portal" / "spawn_overworld_z.mcfunction", _make_spawn_orange_curtain_lines("z", "wl_portal_overworld"))
    _write_fn(fn_root / "portal" / "spawn_library_z.mcfunction", _make_spawn_orange_curtain_lines("z", "wl_portal_library"))

    _write_fn(
        fn_root / "portal" / "consume_one_heart.mcfunction",
        [
            "# Consume exactly 1 Heart of the Sea from the dropped item stack",
            "execute store result score #cnt wl_tmp run data get entity @s Item.Count 1",
            "scoreboard players remove #cnt wl_tmp 1",
            "execute if score #cnt wl_tmp matches ..0 run kill @s",
            "execute if score #cnt wl_tmp matches 1.. store result entity @s Item.Count byte 1 run scoreboard players get #cnt wl_tmp",
        ],
    )

    # Scan ALL 6 interior cells (2 wide x 3 tall!) along both X and Z axes so a thrown Heart of the Sea
    # activates IMMEDIATELY even while flying mid-air through the middle or upper doorway cells!
    try_act_lines = [
        "# Test all 12 possible 2x3 interior doorway positions (X-axis 6 cells + Z-axis 6 cells)",
        "scoreboard players set #wl_activated wl_tmp 0",
        "scoreboard players set #wl_missing_books wl_tmp 0",
    ]
    for axis_name, offsets in (
        ("x", [(0, 0, 0), (-1, 0, 0), (0, -1, 0), (-1, -1, 0), (0, -2, 0), (-1, -2, 0)]),
        ("z", [(0, 0, 0), (0, 0, -1), (0, -1, 0), (0, -1, -1), (0, -2, 0), (0, -2, -1)]),
    ):
        for dx, dy, dz in offsets:
            pos_str = f"~{dx} ~{dy} ~{dz}"
            try_act_lines.extend([
                f"execute if score #wl_activated wl_tmp matches 0 align xyz positioned {pos_str} run function {NAMESPACE}:portal/check_frame_{axis_name}",
                f"execute if score #wl_activated wl_tmp matches 0 if score #wl_ok wl_tmp matches 1 align xyz positioned {pos_str} run function {NAMESPACE}:portal/spawn_overworld_{axis_name}",
                "execute if score #wl_activated wl_tmp matches 0 if score #wl_ok wl_tmp matches 1 run scoreboard players set #wl_activated wl_tmp 1",
            ])
    try_act_lines.extend([
        "",
        f"execute if score #wl_activated wl_tmp matches 1 run function {NAMESPACE}:portal/consume_one_heart",
        'execute if score #wl_activated wl_tmp matches 1 run title @a[distance=..16] actionbar {"text":"✦ 门径已开启 —— 通往被放逐者之图书馆","color":"gold","bold":true}',
        'execute if score #wl_activated wl_tmp matches 0 if score #wl_missing_books wl_tmp matches 1 if score #tick wl_clock matches 0 run title @a[distance=..10] actionbar {"text":"✦ 门框已识别，但仍有边栏雕纹书架未放入书籍（每格至少 1 本）","color":"yellow"}',
    ])
    _write_fn(fn_root / "portal" / "try_activate_item.mcfunction", try_act_lines)

    # Ambient orange swirling particles & integrity maintenance
    _write_fn(
        fn_root / "portal" / "tick_portals.mcfunction",
        [
            "# Advance calm vanilla-paced ambient sound clock (runs every 4 ticks; 80 steps = 16.0s dual-pitch cycle -> 1 chime every 8.0s!)",
            "scoreboard players add #sfx wl_sfx_clock 1",
            "execute if score #sfx wl_sfx_clock matches 80.. run scoreboard players set #sfx wl_sfx_clock 0",
            "# Emit swirling orange portal particles & verify frame integrity",
            f"execute in minecraft:overworld as @e[type=marker,tag=wl_portal_anchor] at @s run function {NAMESPACE}:portal/tick_one_portal",
            f"execute in {NAMESPACE}:library as @e[type=marker,tag=wl_portal_anchor] at @s run function {NAMESPACE}:portal/tick_one_portal",
        ],
    )

    _write_fn(
        fn_root / "portal" / "tick_one_portal.mcfunction",
        [
            "# Clean sparse glowing ORANGE & AMBER portal motes (matches vanilla Nether Portal density, zero purple particles!)",
            "execute if entity @s[tag=wl_axis_x] run particle minecraft:dust 1.0 0.45 0.04 0.95 ~ ~1.5 ~ 0.72 1.15 0.22 0.01 3 normal",
            "execute if entity @s[tag=wl_axis_x] run particle minecraft:dust 1.0 0.76 0.16 0.75 ~ ~1.5 ~ 0.65 1.05 0.18 0.01 2 normal",
            "execute if entity @s[tag=wl_axis_x] if score #tick wl_clock matches 0 run particle minecraft:small_flame ~ ~1.5 ~ 0.65 1.05 0.18 0.012 2 normal",
            "execute if entity @s[tag=wl_axis_z] run particle minecraft:dust 1.0 0.45 0.04 0.95 ~ ~1.5 ~ 0.22 1.15 0.72 0.01 3 normal",
            "execute if entity @s[tag=wl_axis_z] run particle minecraft:dust 1.0 0.76 0.16 0.75 ~ ~1.5 ~ 0.18 1.05 0.65 0.01 2 normal",
            "execute if entity @s[tag=wl_axis_z] if score #tick wl_clock matches 0 run particle minecraft:small_flame ~ ~1.5 ~ 0.18 1.05 0.65 0.012 2 normal",
            "# Vanilla-paced ambient portal hum: strictly once every 8.0 seconds with subtle pitch variation (0.92 / 1.08)!",
            "execute if score #sfx wl_sfx_clock matches 0 run playsound minecraft:block.portal.ambient block @a[distance=..10] ~ ~1 ~ 0.35 0.92",
            "execute if score #sfx wl_sfx_clock matches 40 run playsound minecraft:block.portal.ambient block @a[distance=..10] ~ ~1 ~ 0.35 1.08",
            "",
            "# Break portal if ANY of the 10 mandatory sill/lintel/jamb chiseled_bookshelf blocks is destroyed",
            "scoreboard players set #intact wl_tmp 1",
            "execute if entity @s[tag=wl_axis_x] unless block ~-1 ~-1 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~0 ~-1 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~-1 ~3 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~0 ~3 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~-2 ~0 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~-2 ~1 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~-2 ~2 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~1 ~0 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~1 ~1 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_x] unless block ~1 ~2 ~ minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~-1 ~-1 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~-1 ~0 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~3 ~-1 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~3 ~0 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~0 ~-2 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~1 ~-2 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~2 ~-2 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~0 ~1 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~1 ~1 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            "execute if entity @s[tag=wl_axis_z] unless block ~ ~2 ~1 minecraft:chiseled_bookshelf run scoreboard players set #intact wl_tmp 0",
            f"execute if score #intact wl_tmp matches 0 run function {NAMESPACE}:portal/destroy_portal",
        ],
    )

    _write_fn(
        fn_root / "portal" / "destroy_portal.mcfunction",
        [
            "execute if entity @s[tag=wl_axis_x] run fill ~-1 ~0 ~0 ~0 ~2 ~0 minecraft:air replace minecraft:light",
            "execute if entity @s[tag=wl_axis_z] run fill ~0 ~0 ~-1 ~0 ~2 ~0 minecraft:air replace minecraft:light",
            "execute if entity @s[tag=wl_axis_x] positioned ~-1.0 ~0.0 ~-0.5 run kill @e[type=item_display,tag=wl_portal_fx,tag=wl_axis_x,dx=1,dy=2,dz=0]",
            "execute if entity @s[tag=wl_axis_z] positioned ~-0.5 ~0.0 ~-1.0 run kill @e[type=item_display,tag=wl_portal_fx,tag=wl_axis_z,dx=0,dy=2,dz=1]",
            "playsound minecraft:block.glass.break block @a[distance=..16] ~ ~1 ~ 0.9 0.85",
            "# Return broken Library Way portals to the dormant `wl_way_slot` pool so origin slots never exhaust!",
            'execute if entity @s[tag=wl_portal_library,tag=wl_axis_z,tag=wl_out_east] positioned ~0.0 ~0.0 ~-0.5 unless entity @e[type=marker,tag=wl_way_slot,distance=..1.5] run summon minecraft:marker ~ ~ ~ {Tags:["wl_way_slot","wl_side_west"]}',
            'execute if entity @s[tag=wl_portal_library,tag=wl_axis_z,tag=wl_out_west] positioned ~0.0 ~0.0 ~-0.5 unless entity @e[type=marker,tag=wl_way_slot,distance=..1.5] run summon minecraft:marker ~ ~ ~ {Tags:["wl_way_slot","wl_side_east"]}',
            "kill @s",
        ],
    )

    # -------------------------------------------------------------------------
    # 6. 1:1 Vanilla Nether-Portal State Machine, Orange Distortion Overlay & Teleport
    # -------------------------------------------------------------------------
    _write_fn(
        fn_root / "portal" / "clear_overlay.mcfunction",
        [
            "# Cleanly stop vanilla nausea camera warp & clear fullscreen orange portal overlay",
            "effect clear @s minecraft:nausea",
            "title @s clear",
            "title @s reset",
            "tag @s remove wl_portal_fx_active",
        ],
    )

    _write_fn(
        fn_root / "portal" / "render_overlay.mcfunction",
        [
            "# Refresh animated orange swirling fullscreen HUD overlay on tick 1 or every 2 ticks (10 FPS)",
            "scoreboard players set #draw wl_tmp 0",
            "execute if score @s wl_p_charge matches 1 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 0 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 2 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 4 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 6 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 8 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 10 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 12 run scoreboard players set #draw wl_tmp 1",
            "execute if score #anim wl_anim matches 14 run scoreboard players set #draw wl_tmp 1",
            "execute if score #draw wl_tmp matches 0 run return 0",
            "title @s times 0 6 4",
            f"execute if score @s wl_p_charge matches 1..15 run function {NAMESPACE}:portal/overlay_s0",
            f"execute if score @s wl_p_charge matches 16..31 run function {NAMESPACE}:portal/overlay_s1",
            f"execute if score @s wl_p_charge matches 32..47 run function {NAMESPACE}:portal/overlay_s2",
            f"execute if score @s wl_p_charge matches 48..63 run function {NAMESPACE}:portal/overlay_s3",
            f"execute if score @s wl_p_charge matches 64.. run function {NAMESPACE}:portal/overlay_s4",
        ],
    )

    # 5 progressive opacity stages x 8 swirling animation frames (U+E700 .. U+E727)
    for stage in range(5):
        stage_lines = [f"# Orange portal fullscreen overlay stage {stage} (8 animation frames)"]
        for f_idx in range(8):
            cp = 0xE700 + stage * 8 + f_idx
            lo = f_idx * 2
            hi = lo + 1
            stage_lines.append(
                f'execute if score #anim wl_anim matches {lo}..{hi} run title @s title {{"text":"\\u{cp:04X}","font":"{NAMESPACE}:portal_overlay"}}'
            )
        _write_fn(fn_root / "portal" / f"overlay_s{stage}.mcfunction", stage_lines)

    _write_fn(
        fn_root / "portal" / "trigger_jump.mcfunction",
        [
            "# Reached 80-tick full charge -> clear VFX, lock arrival portal, and jump dimension!",
            "scoreboard players set @s wl_p_charge 0",
            "scoreboard players set @s wl_p_locked 1",
            "scoreboard players set @s wl_p_grace 15",
            f"function {NAMESPACE}:portal/clear_overlay",
            f"execute if score @s wl_in_portal matches 1 run function {NAMESPACE}:portal/enter_library",
            f"execute if score @s wl_in_portal matches 2 run function {NAMESPACE}:portal/return_overworld",
        ],
    )

    _write_fn(
        fn_root / "portal" / "tick_player_portal.mcfunction",
        [
            "# 1:1 Vanilla Nether Portal State Machine (executed per player outside wl_arriving)",
            "",
            "# Case A: Player is OUTSIDE all portals (wl_in_portal == 0)",
            "# Unlock re-entry once post-arrival grace period has elapsed (exact vanilla step-out rule!)",
            "execute if score @s wl_in_portal matches 0 if score @s wl_p_grace matches ..0 run scoreboard players set @s wl_p_locked 0",
            "# If player stepped out early, immediately stop nausea wobble & smoothly fade out orange portal overlay",
            "execute if score @s wl_in_portal matches 0 if entity @s[tag=wl_portal_fx_active] run effect clear @s minecraft:nausea",
            "execute if score @s wl_in_portal matches 0 if score @s wl_p_charge matches 1.. run scoreboard players remove @s wl_p_charge 4",
            "execute if score @s wl_in_portal matches 0 if score @s wl_p_charge matches ..-1 run scoreboard players set @s wl_p_charge 0",
            f"execute if score @s wl_in_portal matches 0 if score @s wl_p_charge matches 1.. run function {NAMESPACE}:portal/render_overlay",
            f"execute if score @s wl_in_portal matches 0 if score @s wl_p_charge matches 0 if entity @s[tag=wl_portal_fx_active] run function {NAMESPACE}:portal/clear_overlay",
            "",
            "# Case B: Player is INSIDE a portal AND locked (just arrived) -> wait calmly until they step out!",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_locked matches 1 run return 0",
            "",
            "# Case C: Player is INSIDE a portal AND armed -> charge 1..80 ticks (4.0s) with orange swirl & screen warp!",
            "execute if score @s wl_in_portal matches 1.. run scoreboard players add @s wl_p_charge 1",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1 run playsound minecraft:block.portal.trigger master @s ~ ~ ~ 0.9 1.05",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1..79 run tag @s add wl_portal_fx_active",
            "",
            "# Apply genuine vanilla screen-warp distortion (nausea) + progressive animated orange HUD swirl",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1 run effect give @s minecraft:nausea 6 0 true",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 2..79 if score #tick wl_clock matches 0 run effect give @s minecraft:nausea 6 0 true",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 2..79 if score #tick wl_clock matches 5 run effect give @s minecraft:nausea 6 0 true",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 2..79 if score #tick wl_clock matches 10 run effect give @s minecraft:nausea 6 0 true",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 2..79 if score #tick wl_clock matches 15 run effect give @s minecraft:nausea 6 0 true",
            f"execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1..79 run function {NAMESPACE}:portal/render_overlay",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1..79 if score #anim wl_anim matches 0 run particle minecraft:dust 1.0 0.48 0.04 1.2 ~ ~1.2 ~ 0.32 0.55 0.32 0.01 4 normal @s",
            "execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 1..79 if score #anim wl_anim matches 8 run particle minecraft:dust 1.0 0.74 0.14 1.05 ~ ~1.2 ~ 0.32 0.55 0.32 0.01 4 normal @s",
            "",
            "# Tick 80: Execute dimension jump!",
            f"execute if score @s wl_in_portal matches 1.. if score @s wl_p_charge matches 80.. run function {NAMESPACE}:portal/trigger_jump",
        ],
    )

    _write_fn(
        fn_root / "portal" / "enter_library.mcfunction",
        [
            "# Save player's floored Overworld portal block coordinates (`align xyz` avoids negative-coord truncation drift!)",
            'execute align xyz run summon minecraft:marker ~ ~ ~ {Tags:["wl_ret_tmp"]}',
            "execute store result score @s wl_ret_x run data get entity @e[type=minecraft:marker,tag=wl_ret_tmp,distance=..3,sort=nearest,limit=1] Pos[0] 1",
            "execute store result score @s wl_ret_y run data get entity @e[type=minecraft:marker,tag=wl_ret_tmp,distance=..3,sort=nearest,limit=1] Pos[1] 1",
            "execute store result score @s wl_ret_z run data get entity @e[type=minecraft:marker,tag=wl_ret_tmp,distance=..3,sort=nearest,limit=1] Pos[2] 1",
            "kill @e[type=minecraft:marker,tag=wl_ret_tmp,distance=..3]",
            "scoreboard players set @s wl_has_ret 1",
            "scoreboard players set @s wl_p_locked 1",
            "scoreboard players set @s wl_p_grace 15",
            "tag @s add wl_arriving",
            "scoreboard players set @s wl_arrive_t 0",
            "effect give @s minecraft:slow_falling 2 0 true",
            "playsound minecraft:block.portal.travel master @s ~ ~ ~ 0.9 1.08",
            f"execute in {NAMESPACE}:library run tp @s 23.5 {TILE_BASE_Y + 2} 10.5",
        ],
    )

    _write_fn(
        fn_root / "portal" / "finish_arrival.mcfunction",
        [
            "# Keep arriving player safely suspended at origin hall center until tile (0,0) finishes stamping!",
            f"execute unless entity @e[type=marker,tag=wl_tile_done,x=0,y={TILE_BASE_Y},z=0,distance=..4] run tp @s 23.5 {TILE_BASE_Y + 2}.0 10.5",
            f"execute unless entity @e[type=marker,tag=wl_tile_done,x=0,y={TILE_BASE_Y},z=0,distance=..4] run effect give @s minecraft:slow_falling 2 0 true",
            f"execute unless entity @e[type=marker,tag=wl_tile_done,x=0,y={TILE_BASE_Y},z=0,distance=..4] at @s run function {NAMESPACE}:gen/update_around_player",
            f"execute unless entity @e[type=marker,tag=wl_tile_done,x=0,y={TILE_BASE_Y},z=0,distance=..4] run return 0",
            "",
            "scoreboard players add @s wl_arrive_t 1",
            "",
            "# If no active return portal exists in the origin Portal Hall yet, pick ONE RANDOM Way slot (absolute origin coords!),",
            "# convert its entire 4x5 frame to book-filled chiseled_bookshelf, and ignite it in orange!",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] as @e[type=marker,tag=wl_way_slot,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30,sort=random,limit=1] at @s run function {NAMESPACE}:portal/convert_and_activate_way",
            "",
            "# Guard: wait up to 60 ticks (3s) for an active origin portal marker; on timeout, release safely at origin hall floor instead of soft-locking!",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches ..59 run tp @s 23.5 {TILE_BASE_Y + 2}.0 10.5",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches ..59 run effect give @s minecraft:slow_falling 2 0 true",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches ..59 run return 0",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run tp @s 23.5 {TILE_BASE_Y + 2}.0 10.5",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run scoreboard players set @s wl_p_locked 0",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run scoreboard players set @s wl_p_grace 15",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run scoreboard players set @s wl_p_charge 0",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run tag @s remove wl_arriving",
            f'execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run tellraw @s [{{"text":"[被放逐者之图书馆] ","color":"gold","bold":true}},{{"text":"起始门径大厅未找到可用返回门径，已将你安全释放至大厅中央。","color":"yellow"}}]',
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] if score @s wl_arrive_t matches 60.. run scoreboard players set @s wl_arrive_t 0",
            f"execute unless entity @e[type=marker,tag=wl_portal_library,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] run return 0",
            "",
            "# Place arriving player cleanly INSIDE the active orange Library portal facing outward into the Portal Hall!",
            "# (wl_p_locked=1 keeps them safely unlocked until they physically walk out of the portal — 1:1 vanilla behavior!)",
            f"execute if entity @e[type=marker,tag=wl_portal_library,tag=wl_out_east,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] at @e[type=marker,tag=wl_portal_library,tag=wl_out_east,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30,sort=nearest,limit=1] run tp @s ~0.0 ~0.0 ~0.0 -90 0",
            f"execute if entity @e[type=marker,tag=wl_portal_library,tag=wl_out_west,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30] at @e[type=marker,tag=wl_portal_library,tag=wl_out_west,x=23,y={TILE_BASE_Y + 2},z=23,distance=..30,sort=nearest,limit=1] run tp @s ~0.0 ~0.0 ~0.0 90 0",
            "scoreboard players set @s wl_p_locked 1",
            "scoreboard players set @s wl_p_grace 15",
            "scoreboard players set @s wl_p_charge 0",
            "scoreboard players set @s wl_arrive_t 0",
            "tag @s remove wl_arriving",
            'title @s actionbar {"text":"✦ 已穿越门径 —— 被放逐者之图书馆","color":"gold","bold":true}',
        ],
    )

    # Convert the chosen random Way slot's 4x5 interleaved frame into FULL book-filled chiseled_bookshelf & activate!
    west_shelf = _filled_shelf_state("east")
    east_shelf = _filled_shelf_state("west")
    convert_lines = [
        "# Executed AS and AT the randomly selected `wl_way_slot` marker (positioned at lower-North opening cell z0+1, y=2)",
        "tag @s remove wl_way_slot",
    ]
    # Frame offsets relative to marker at (x_portal, y=2, z0+1):
    # Frame z spans -1..+2 (z0..z0+3), y spans -1..+3 (y=1..5)
    frame_offsets = [
        (y, dz)
        for y in (-1, 0, 1, 2, 3)
        for dz in (-1, 0, 1, 2)
        if y in (-1, 3) or dz in (-1, 2)
    ]
    for y, dz in frame_offsets:
        convert_lines.append(f"execute if entity @s[tag=wl_side_west] align xyz run setblock ~0 ~{y} ~{dz} {west_shelf}")
        convert_lines.append(f"execute if entity @s[tag=wl_side_east] align xyz run setblock ~0 ~{y} ~{dz} {east_shelf}")
    convert_lines.extend([
        f"execute align xyz run function {NAMESPACE}:portal/spawn_library_z",
        "execute if entity @s[tag=wl_side_west] run tag @e[type=marker,tag=wl_portal_library,distance=..2,sort=nearest,limit=1] add wl_out_east",
        "execute if entity @s[tag=wl_side_east] run tag @e[type=marker,tag=wl_portal_library,distance=..2,sort=nearest,limit=1] add wl_out_west",
        "kill @s",
    ])
    _write_fn(fn_root / "portal" / "convert_and_activate_way.mcfunction", convert_lines)

    # Chunk-independent Binary Teleport back to exact saved Overworld coordinates (works at ANY coord +-1,000,000!)
    ret_lines = [
        "# Return player to exact saved Overworld Way Portal using zero-marker binary TP (works even if chunks unloaded!)",
        "scoreboard players set @s wl_p_locked 1",
        "scoreboard players set @s wl_p_grace 15",
        "scoreboard players set @s wl_p_charge 0",
        "playsound minecraft:block.portal.travel master @s ~ ~ ~ 0.9 0.95",
        "",
        "execute unless score @s wl_has_ret matches 1 run effect give @s minecraft:slow_falling 25 0 true",
        "execute unless score @s wl_has_ret matches 1 in minecraft:overworld run tp @s 0.5 120.0 0.5",
        "execute unless score @s wl_has_ret matches 1 in minecraft:overworld run spreadplayers 0 0 0 16 false @s",
        'execute unless score @s wl_has_ret matches 1 run title @s actionbar {"text":"✦ 已通过门径返回主世界","color":"gold"}',
        "execute unless score @s wl_has_ret matches 1 run return 0",
        "",
        "scoreboard players operation #dx wl_tmp = @s wl_ret_x",
        "scoreboard players operation #dy wl_tmp = @s wl_ret_y",
        "scoreboard players operation #dz wl_tmp = @s wl_ret_z",
        "execute in minecraft:overworld run tp @s 0.5 0.0 0.5",
    ]
    for step in (524288, 262144, 131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1):
        ret_lines.append(f"execute if score #dx wl_tmp matches {step}.. in minecraft:overworld at @s run tp @s ~{step} ~ ~")
        ret_lines.append(f"execute if score #dx wl_tmp matches {step}.. run scoreboard players remove #dx wl_tmp {step}")
        ret_lines.append(f"execute if score #dx wl_tmp matches ..-{step} in minecraft:overworld at @s run tp @s ~-{step} ~ ~")
        ret_lines.append(f"execute if score #dx wl_tmp matches ..-{step} run scoreboard players add #dx wl_tmp {step}")
    for step in (524288, 262144, 131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1):
        ret_lines.append(f"execute if score #dz wl_tmp matches {step}.. in minecraft:overworld at @s run tp @s ~ ~ ~{step}")
        ret_lines.append(f"execute if score #dz wl_tmp matches {step}.. run scoreboard players remove #dz wl_tmp {step}")
        ret_lines.append(f"execute if score #dz wl_tmp matches ..-{step} in minecraft:overworld at @s run tp @s ~ ~ ~-{step}")
        ret_lines.append(f"execute if score #dz wl_tmp matches ..-{step} run scoreboard players add #dz wl_tmp {step}")
    for step in (256, 128, 64, 32, 16, 8, 4, 2, 1):
        ret_lines.append(f"execute if score #dy wl_tmp matches {step}.. in minecraft:overworld at @s run tp @s ~ ~{step} ~")
        ret_lines.append(f"execute if score #dy wl_tmp matches {step}.. run scoreboard players remove #dy wl_tmp {step}")
        ret_lines.append(f"execute if score #dy wl_tmp matches ..-{step} in minecraft:overworld at @s run tp @s ~ ~-{step} ~")
        ret_lines.append(f"execute if score #dy wl_tmp matches ..-{step} run scoreboard players add #dy wl_tmp {step}")
    ret_lines.append('title @s actionbar {"text":"✦ 已通过门径返回主世界","color":"gold"}')
    _write_fn(fn_root / "portal" / "return_overworld.mcfunction", ret_lines)

    # -------------------------------------------------------------------------
    # 7. Infinite 47x47 World-Seeded Hybrid Grid/Maze + Split-Level Skybridge + Courtyard Generator
    # -------------------------------------------------------------------------
    # 7a. Shared deterministic edge evaluators (guarantees 100% neighbor agreement & global connectivity!)
    _write_fn(
        fn_root / "gen" / "eval_edge_h.mcfunction",
        [
            "# Evaluate horizontal edge E_H(#ex, #ez) between (#ex,#ez) and (#ex+1,#ez) for floor salt #lsalt",
            "scoreboard players set #edge_open wl_tmp 0",
            "# Origin Portal Nexus (0,0) always opens all 4 cardinal exits",
            "execute if score #ez wl_tmp matches 0 if score #ex wl_tmp matches -1..0 run scoreboard players set #edge_open wl_tmp 1",
            "execute if score #edge_open wl_tmp matches 1 run return 0",
            "",
            "# Guaranteed-connected spanning-tree backbone: dir_bit(ex, ez, lsalt) == 0 -> East open",
            "scoreboard players operation #ax wl_tmp = #ex wl_tmp",
            "scoreboard players operation #ax wl_tmp += #world_seed wl_const",
            "scoreboard players operation #ax wl_tmp += #lsalt wl_tmp",
            "scoreboard players operation #ax wl_tmp *= #p1 wl_const",
            "scoreboard players operation #az wl_tmp = #ez wl_tmp",
            "scoreboard players add #az wl_tmp 668265263",
            "scoreboard players operation #az wl_tmp *= #p2 wl_const",
            "scoreboard players operation #d wl_tmp = #ax wl_tmp",
            "scoreboard players operation #d wl_tmp *= #az wl_tmp",
            "scoreboard players operation #d wl_tmp /= #256 wl_const",
            "scoreboard players operation #d wl_tmp += #ax wl_tmp",
            "scoreboard players operation #d wl_tmp += #az wl_tmp",
            "scoreboard players operation #d wl_tmp *= #p3 wl_const",
            "scoreboard players operation #d wl_tmp /= #256 wl_const",
            "scoreboard players operation #d wl_tmp %= #2 wl_const",
            "execute if score #d wl_tmp matches ..-1 run scoreboard players add #d wl_tmp 2",
            "execute if score #d wl_tmp matches 0 run scoreboard players set #edge_open wl_tmp 1",
            "",
            "# Extra ~31% edge density (5/16) -> balanced ~50% grid & ~50% winding maze with cycles!",
            "scoreboard players operation #eh wl_tmp = #ax wl_tmp",
            "scoreboard players add #eh wl_tmp 1140071481",
            "scoreboard players operation #eh wl_tmp *= #az wl_tmp",
            "scoreboard players operation #eh wl_tmp /= #256 wl_const",
            "scoreboard players operation #eh wl_tmp += #ax wl_tmp",
            "scoreboard players operation #eh wl_tmp *= #p1 wl_const",
            "scoreboard players operation #eh wl_tmp /= #256 wl_const",
            "scoreboard players operation #eh wl_tmp %= #16 wl_const",
            "execute if score #eh wl_tmp matches ..-1 run scoreboard players add #eh wl_tmp 16",
            "execute if score #eh wl_tmp matches 0..4 run scoreboard players set #edge_open wl_tmp 1",
        ],
    )

    _write_fn(
        fn_root / "gen" / "eval_edge_v.mcfunction",
        [
            "# Evaluate vertical edge E_V(#ex, #ez) between (#ex,#ez) and (#ex,#ez+1) for floor salt #lsalt",
            "scoreboard players set #edge_open wl_tmp 0",
            "# Origin Portal Nexus (0,0) always opens all 4 cardinal exits",
            "execute if score #ex wl_tmp matches 0 if score #ez wl_tmp matches -1..0 run scoreboard players set #edge_open wl_tmp 1",
            "execute if score #edge_open wl_tmp matches 1 run return 0",
            "",
            "# Guaranteed-connected spanning-tree backbone: dir_bit(ex, ez, lsalt) == 1 -> South open",
            "scoreboard players operation #ax wl_tmp = #ex wl_tmp",
            "scoreboard players operation #ax wl_tmp += #world_seed wl_const",
            "scoreboard players operation #ax wl_tmp += #lsalt wl_tmp",
            "scoreboard players operation #ax wl_tmp *= #p1 wl_const",
            "scoreboard players operation #az wl_tmp = #ez wl_tmp",
            "scoreboard players add #az wl_tmp 668265263",
            "scoreboard players operation #az wl_tmp *= #p2 wl_const",
            "scoreboard players operation #d wl_tmp = #ax wl_tmp",
            "scoreboard players operation #d wl_tmp *= #az wl_tmp",
            "scoreboard players operation #d wl_tmp /= #256 wl_const",
            "scoreboard players operation #d wl_tmp += #ax wl_tmp",
            "scoreboard players operation #d wl_tmp += #az wl_tmp",
            "scoreboard players operation #d wl_tmp *= #p3 wl_const",
            "scoreboard players operation #d wl_tmp /= #256 wl_const",
            "scoreboard players operation #d wl_tmp %= #2 wl_const",
            "execute if score #d wl_tmp matches ..-1 run scoreboard players add #d wl_tmp 2",
            "execute if score #d wl_tmp matches 1 run scoreboard players set #edge_open wl_tmp 1",
            "",
            "# Extra ~31% edge density (5/16) -> balanced ~50% grid & ~50% winding maze with cycles!",
            "scoreboard players operation #eh wl_tmp = #ax wl_tmp",
            "scoreboard players add #eh wl_tmp 1609587929",
            "scoreboard players operation #eh wl_tmp *= #az wl_tmp",
            "scoreboard players operation #eh wl_tmp /= #256 wl_const",
            "scoreboard players operation #eh wl_tmp += #az wl_tmp",
            "scoreboard players operation #eh wl_tmp *= #p1 wl_const",
            "scoreboard players operation #eh wl_tmp /= #256 wl_const",
            "scoreboard players operation #eh wl_tmp %= #16 wl_const",
            "execute if score #eh wl_tmp matches ..-1 run scoreboard players add #eh wl_tmp 16",
            "execute if score #eh wl_tmp matches 0..4 run scoreboard players set #edge_open wl_tmp 1",
        ],
    )

    _write_fn(
        fn_root / "gen" / "eval_tile_masks.mcfunction",
        [
            "# Compute independent Floor 1 (#n1,#e1,#s1,#w1 -> #m1) and Floor 2 (#n2,#e2,#s2,#w2 -> #m2) bitmasks",
            "scoreboard players set #lsalt wl_tmp 0",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            "scoreboard players remove #ez wl_tmp 1",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #n1 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #e1 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #s1 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players remove #ex wl_tmp 1",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #w1 wl_tmp = #edge_open wl_tmp",
            "scoreboard players set #m1 wl_tmp 0",
            "execute if score #n1 wl_tmp matches 1 run scoreboard players add #m1 wl_tmp 1",
            "execute if score #e1 wl_tmp matches 1 run scoreboard players add #m1 wl_tmp 2",
            "execute if score #s1 wl_tmp matches 1 run scoreboard players add #m1 wl_tmp 4",
            "execute if score #w1 wl_tmp matches 1 run scoreboard players add #m1 wl_tmp 8",
            "",
            "# Independent Floor 2 (Upper Aerial Skybridge) edge bitmask with distinct layer salt",
            "scoreboard players set #lsalt wl_tmp 135792468",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            "scoreboard players remove #ez wl_tmp 1",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #n2 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #e2 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #s2 wl_tmp = #edge_open wl_tmp",
            "scoreboard players operation #ex wl_tmp = #tx wl_tmp",
            "scoreboard players remove #ex wl_tmp 1",
            "scoreboard players operation #ez wl_tmp = #tz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #w2 wl_tmp = #edge_open wl_tmp",
            "scoreboard players set #m2 wl_tmp 0",
            "execute if score #n2 wl_tmp matches 1 run scoreboard players add #m2 wl_tmp 1",
            "execute if score #e2 wl_tmp matches 1 run scoreboard players add #m2 wl_tmp 2",
            "execute if score #s2 wl_tmp matches 1 run scoreboard players add #m2 wl_tmp 4",
            "execute if score #w2 wl_tmp matches 1 run scoreboard players add #m2 wl_tmp 8",
        ],
    )

    # 7b. Room arm/cap stamper helpers (ALL `none none`, zero rotation pivot shift!)
    _write_fn(
        fn_root / "gen" / "stamp_grand_hall_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/grand_hall_core ~6 ~0 ~6 none none",
            f"execute if score #n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_n ~19 ~0 ~3 none none",
            f"execute if score #s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_s ~19 ~0 ~41 none none",
            f"execute if score #w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_w ~3 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_e ~41 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_n ~20 ~11 ~3 none none",
            f"execute if score #s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_s ~20 ~11 ~41 none none",
            f"execute if score #w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_w ~3 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_e ~41 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_outpost_hall_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/outpost_hall_core ~6 ~0 ~6 none none",
            f"execute if score #n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_n ~19 ~0 ~3 none none",
            f"execute if score #s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_s ~19 ~0 ~41 none none",
            f"execute if score #w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_w ~3 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_e ~41 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_n ~20 ~11 ~3 none none",
            f"execute if score #s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_s ~20 ~11 ~41 none none",
            f"execute if score #w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_w ~3 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_e ~41 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_hub_arms.mcfunction",
        [
            f"execute if score #n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_n ~19 ~0 ~10 none none",
            f"execute if score #s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_s ~19 ~0 ~34 none none",
            f"execute if score #w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_w ~10 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_e ~34 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_n ~20 ~11 ~10 none none",
            f"execute if score #s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_s ~20 ~11 ~34 none none",
            f"execute if score #w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_w ~10 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_e ~34 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_portal_nexus_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/portal_nexus_core ~19 ~0 ~19 none none",
            f"execute if score #n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g19_portal_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_n ~19 ~0 ~16 none none",
            f"execute if score #s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g19_portal_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_win_s ~19 ~0 ~28 none none",
            f"execute if score #w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g19_read_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_w ~16 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/g19_read_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/g_book_e ~28 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_n ~20 ~11 ~17 none none",
            f"execute if score #s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_s ~20 ~11 ~27 none none",
            f"execute if score #w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_w ~17 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/u_cap_e ~27 ~11 ~20 none none",
        ],
    )

    # 7b-2. Restricted Archive 8.0% Zone Detector & Mandatory Style-Transition Stamper!
    _write_fn(
        fn_root / "gen" / "check_restricted_zone.mcfunction",
        [
            "# Determine if tile (#tx, #tz) belongs to a 3x2 Restricted Archive Wing (exact 8.0% area = 2/6 * 6/25!)",
            "scoreboard players set #is_rest wl_tmp 0",
            "scoreboard players set #tr_n wl_tmp 0",
            "scoreboard players set #tr_s wl_tmp 0",
            "scoreboard players set #tr_w wl_tmp 0",
            "scoreboard players set #tr_e wl_tmp 0",
            "scoreboard players operation #sx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #sz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #sx wl_tmp /= #5 wl_const",
            "scoreboard players operation #sz wl_tmp /= #5 wl_const",
            "# Never place a Restricted Archive inside the origin super-cell (0, 0)",
            "execute if score #sx wl_tmp matches 0 if score #sz wl_tmp matches 0 run return 0",
            "scoreboard players operation #lx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #lx wl_tmp %= #5 wl_const",
            "execute if score #lx wl_tmp matches ..-1 run scoreboard players add #lx wl_tmp 5",
            "scoreboard players operation #lz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #lz wl_tmp %= #5 wl_const",
            "execute if score #lz wl_tmp matches ..-1 run scoreboard players add #lz wl_tmp 5",
            "execute unless score #lx wl_tmp matches 1..3 run return 0",
            "execute unless score #lz wl_tmp matches 1..2 run return 0",
            "",
            "# World-seeded super-cell hash -> 2/6 super-cells (rsh in 0..1) become a 6-tile Restricted Archive Wing (8.0%)!",
            *_make_supercell_hash_lines(),
            "scoreboard players operation #rrot wl_tmp = #rsh wl_tmp",
            "scoreboard players operation #rrot wl_tmp /= #6 wl_const",
            "scoreboard players operation #rrot wl_tmp %= #6 wl_const",
            "execute if score #rrot wl_tmp matches ..-1 run scoreboard players add #rrot wl_tmp 6",
            "scoreboard players operation #rsh wl_tmp %= #6 wl_const",
            "execute if score #rsh wl_tmp matches ..-1 run scoreboard players add #rsh wl_tmp 6",
            "execute unless score #rsh wl_tmp matches 0..1 run return 0",
            "",
            "# Confirmed Restricted Archive tile! Set mandatory Style-Transition flags for outer boundary sides:",
            "scoreboard players set #is_rest wl_tmp 1",
            "execute if score #lz wl_tmp matches 1 run scoreboard players set #tr_n wl_tmp 1",
            "execute if score #lz wl_tmp matches 2 run scoreboard players set #tr_s wl_tmp 1",
            "execute if score #lx wl_tmp matches 1 run scoreboard players set #tr_w wl_tmp 1",
            "execute if score #lx wl_tmp matches 3 run scoreboard players set #tr_e wl_tmp 1",
            "# Compute unique wing slot (0..5) shifted by world-seeded #rrot so every wing showcases all 4 Restricted Hubs!",
            "scoreboard players operation #rslot wl_tmp = #lx wl_tmp",
            "scoreboard players remove #rslot wl_tmp 1",
            "execute if score #lz wl_tmp matches 2 run scoreboard players add #rslot wl_tmp 3",
            "scoreboard players operation #rslot wl_tmp += #rrot wl_tmp",
            "scoreboard players operation #rslot wl_tmp %= #6 wl_const",
            "execute if score #rslot wl_tmp matches ..-1 run scoreboard players add #rslot wl_tmp 6",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_restricted_hub_arms.mcfunction",
        [
            "# Stamp Restricted Hub arms: Style-Transition Corridor on Normal borders, Full Restricted inside wing, Caps when closed!",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_n ~19 ~0 ~10 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_s ~19 ~0 ~34 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_w ~10 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_e ~34 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_n ~20 ~11 ~10 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_s ~20 ~11 ~34 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_w ~10 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_e ~34 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_restricted_vault_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/restricted_vault_core ~19 ~0 ~19 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_n ~19 ~0 ~16 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_s ~19 ~0 ~28 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_w ~16 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_g_cap_e ~28 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_n ~20 ~11 ~17 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_s ~20 ~11 ~27 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_w ~17 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/trans_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/rest_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/rest_u_cap_e ~27 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_restricted_tile.mcfunction",
        [
            "# Every 6-tile Restricted Archive Wing places all 4 Restricted Medium Hubs + 2 Restricted Vault Crossroads!",
            f"execute if score #rslot wl_tmp matches 0 run place template {NAMESPACE}:rooms/rest_prison_core ~13 ~0 ~13 none none",
            f"execute if score #rslot wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_restricted_hub_arms",
            f"execute if score #rslot wl_tmp matches 1 run place template {NAMESPACE}:rooms/rest_guard_core ~13 ~0 ~13 none none",
            f"execute if score #rslot wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_restricted_hub_arms",
            f"execute if score #rslot wl_tmp matches 2 run place template {NAMESPACE}:rooms/rest_mech_core ~13 ~0 ~13 none none",
            f"execute if score #rslot wl_tmp matches 2 run function {NAMESPACE}:gen/stamp_restricted_hub_arms",
            f"execute if score #rslot wl_tmp matches 3 run place template {NAMESPACE}:rooms/rest_chains_core ~13 ~0 ~13 none none",
            f"execute if score #rslot wl_tmp matches 3 run function {NAMESPACE}:gen/stamp_restricted_hub_arms",
            f"execute if score #rslot wl_tmp matches 4..5 run function {NAMESPACE}:gen/stamp_restricted_vault_arms",
        ],
    )

    # 7b-3. The Undercroft 12.0% Zone Detector (3x3 wings in 2/6 super-cells, mutually exclusive with Restricted!)
    _write_fn(
        fn_root / "gen" / "check_undercroft_zone.mcfunction",
        [
            "# Determine if tile (#tx, #tz) belongs to a 3x3 Undercroft Wing (exact 12.0% area = 2/6 * 9/25!)",
            "# Mutually exclusive with Restricted Archives (uses rsh in 2..3 vs Restricted 0..1; >=2 Normal buffer tiles!)",
            "scoreboard players set #is_uc wl_tmp 0",
            "scoreboard players set #tr_n wl_tmp 0",
            "scoreboard players set #tr_s wl_tmp 0",
            "scoreboard players set #tr_w wl_tmp 0",
            "scoreboard players set #tr_e wl_tmp 0",
            "scoreboard players operation #sx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #sz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #sx wl_tmp /= #5 wl_const",
            "scoreboard players operation #sz wl_tmp /= #5 wl_const",
            "# Never place an Undercroft wing inside the origin super-cell (0, 0)",
            "execute if score #sx wl_tmp matches 0 if score #sz wl_tmp matches 0 run return 0",
            "scoreboard players operation #lx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #lx wl_tmp %= #5 wl_const",
            "execute if score #lx wl_tmp matches ..-1 run scoreboard players add #lx wl_tmp 5",
            "scoreboard players operation #lz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #lz wl_tmp %= #5 wl_const",
            "execute if score #lz wl_tmp matches ..-1 run scoreboard players add #lz wl_tmp 5",
            "execute unless score #lx wl_tmp matches 1..3 run return 0",
            "execute unless score #lz wl_tmp matches 1..3 run return 0",
            "",
            "# Same deterministic world-seeded super-cell hash -> rsh in 2..3 becomes a 3x3 Undercroft Wing (12.0%)!",
            *_make_supercell_hash_lines(),
            "scoreboard players operation #urot wl_tmp = #rsh wl_tmp",
            "scoreboard players operation #urot wl_tmp /= #6 wl_const",
            "scoreboard players operation #urot wl_tmp %= #8 wl_const",
            "execute if score #urot wl_tmp matches ..-1 run scoreboard players add #urot wl_tmp 8",
            "scoreboard players operation #rsh wl_tmp %= #6 wl_const",
            "execute if score #rsh wl_tmp matches ..-1 run scoreboard players add #rsh wl_tmp 6",
            "execute unless score #rsh wl_tmp matches 2..3 run return 0",
            "",
            "# Confirmed Undercroft tile! Set mandatory Natural Vine-Overgrowth Transition flags on outer boundary sides:",
            "scoreboard players set #is_uc wl_tmp 1",
            "execute if score #lz wl_tmp matches 1 run scoreboard players set #tr_n wl_tmp 1",
            "execute if score #lz wl_tmp matches 3 run scoreboard players set #tr_s wl_tmp 1",
            "execute if score #lx wl_tmp matches 1 run scoreboard players set #tr_w wl_tmp 1",
            "execute if score #lx wl_tmp matches 3 run scoreboard players set #tr_e wl_tmp 1",
            "",
            "# Center tile (lx=2, lz=2) -> #uslot=8 (Undercroft Grand Reading Room, guaranteed non-adjacent to any other Grand Hall!)",
            "# Surrounding 8 ring tiles -> unique slots 0..7 shifted by #urot (all 5 Undercroft Medium Hubs + 3 Ruined Vaults!)",
            "scoreboard players set #uslot wl_tmp 8",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 1 run scoreboard players set #uslot wl_tmp 0",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 1 run scoreboard players set #uslot wl_tmp 1",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 1 run scoreboard players set #uslot wl_tmp 2",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 2 run scoreboard players set #uslot wl_tmp 3",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 3 run scoreboard players set #uslot wl_tmp 4",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 3 run scoreboard players set #uslot wl_tmp 5",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 3 run scoreboard players set #uslot wl_tmp 6",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 2 run scoreboard players set #uslot wl_tmp 7",
            "execute if score #uslot wl_tmp matches 0..7 run scoreboard players operation #uslot wl_tmp += #urot wl_tmp",
            "execute if score #uslot wl_tmp matches 0..15 run scoreboard players operation #uslot wl_tmp %= #8 wl_const",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 2 run scoreboard players set #uslot wl_tmp 8",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_undercroft_grand_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/uc_grand_hall_core ~6 ~0 ~6 none none",
            f"execute if score #n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_n ~19 ~0 ~3 none none",
            f"execute if score #s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_s ~19 ~0 ~41 none none",
            f"execute if score #w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_w ~3 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_e ~41 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_n ~20 ~11 ~3 none none",
            f"execute if score #s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_s ~20 ~11 ~41 none none",
            f"execute if score #w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_w ~3 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_e ~41 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_undercroft_hub_arms.mcfunction",
        [
            "# Stamp Undercroft Hub arms: Natural Vine-Overgrowth Transition on Normal borders, Ruined Wood inside wing, Caps when closed!",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_n ~19 ~0 ~10 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_s ~19 ~0 ~34 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_w ~10 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_e ~34 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_n ~20 ~11 ~10 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_s ~20 ~11 ~34 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_w ~10 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_e ~34 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_undercroft_vault_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/undercroft_vault_core ~19 ~0 ~19 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_n ~19 ~0 ~16 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_s ~19 ~0 ~28 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_w ~16 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_g_cap_e ~28 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_n ~20 ~11 ~17 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_s ~20 ~11 ~27 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_w ~17 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/uc_trans_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 run place template {NAMESPACE}:arms/uc_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/uc_u_cap_e ~27 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_undercroft_tile.mcfunction",
        [
            "# Every 9-tile 3x3 Undercroft Wing places 1 Undercroft Grand Hall (center) + all 5 Medium Hubs + 3 Ruined Vaults!",
            f"execute if score #uslot wl_tmp matches 8 run function {NAMESPACE}:gen/stamp_undercroft_grand_arms",
            f"execute if score #uslot wl_tmp matches 0 run place template {NAMESPACE}:rooms/uc_flooded_core ~13 ~0 ~13 none none",
            f"execute if score #uslot wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_undercroft_hub_arms",
            f"execute if score #uslot wl_tmp matches 1 run place template {NAMESPACE}:rooms/uc_ruin_core ~13 ~0 ~13 none none",
            f"execute if score #uslot wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_undercroft_hub_arms",
            f"execute if score #uslot wl_tmp matches 2 run place template {NAMESPACE}:rooms/uc_nursery_core ~13 ~0 ~13 none none",
            f"execute if score #uslot wl_tmp matches 2 run function {NAMESPACE}:gen/stamp_undercroft_hub_arms",
            f"execute if score #uslot wl_tmp matches 3 run place template {NAMESPACE}:rooms/uc_vault_core ~13 ~0 ~13 none none",
            f"execute if score #uslot wl_tmp matches 3 run function {NAMESPACE}:gen/stamp_undercroft_hub_arms",
            f"execute if score #uslot wl_tmp matches 4 run place template {NAMESPACE}:rooms/uc_sunken_core ~13 ~0 ~13 none none",
            f"execute if score #uslot wl_tmp matches 4 run function {NAMESPACE}:gen/stamp_undercroft_hub_arms",
            f"execute if score #uslot wl_tmp matches 5..7 run function {NAMESPACE}:gen/stamp_undercroft_vault_arms",
        ],
    )

    # 7b-4. The Modern Wing 12.0% Zone Detector (3x3 wings in 2/6 super-cells, mutually exclusive with Restricted & Undercroft!)
    _write_fn(
        fn_root / "gen" / "check_modern_zone.mcfunction",
        [
            "# Determine if tile (#tx, #tz) belongs to a 3x3 Modern Wing (exact 12.0% area = 2/6 * 9/25!)",
            "# Mutually exclusive with Restricted (0..1) & Undercroft (2..3); uses free rsh in 4..5 (>=2 Normal buffer tiles!)",
            "scoreboard players set #is_mod wl_tmp 0",
            "scoreboard players set #tr_n wl_tmp 0",
            "scoreboard players set #tr_s wl_tmp 0",
            "scoreboard players set #tr_w wl_tmp 0",
            "scoreboard players set #tr_e wl_tmp 0",
            "scoreboard players operation #sx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #sz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #sx wl_tmp /= #5 wl_const",
            "scoreboard players operation #sz wl_tmp /= #5 wl_const",
            "# Never place a Modern Wing inside the origin super-cell (0, 0)",
            "execute if score #sx wl_tmp matches 0 if score #sz wl_tmp matches 0 run return 0",
            "scoreboard players operation #lx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #lx wl_tmp %= #5 wl_const",
            "execute if score #lx wl_tmp matches ..-1 run scoreboard players add #lx wl_tmp 5",
            "scoreboard players operation #lz wl_tmp = #tz wl_tmp",
            "scoreboard players operation #lz wl_tmp %= #5 wl_const",
            "execute if score #lz wl_tmp matches ..-1 run scoreboard players add #lz wl_tmp 5",
            "execute unless score #lx wl_tmp matches 1..3 run return 0",
            "execute unless score #lz wl_tmp matches 1..3 run return 0",
            "",
            "# Same deterministic world-seeded super-cell hash -> rsh in 4..5 becomes a 3x3 Modern Wing (12.0%)!",
            *_make_supercell_hash_lines(),
            "scoreboard players operation #mrot wl_tmp = #rsh wl_tmp",
            "scoreboard players operation #mrot wl_tmp /= #6 wl_const",
            "scoreboard players operation #mrot wl_tmp %= #8 wl_const",
            "execute if score #mrot wl_tmp matches ..-1 run scoreboard players add #mrot wl_tmp 8",
            "scoreboard players operation #rsh wl_tmp %= #6 wl_const",
            "execute if score #rsh wl_tmp matches ..-1 run scoreboard players add #rsh wl_tmp 6",
            "execute unless score #rsh wl_tmp matches 4..5 run return 0",
            "",
            "# Confirmed Modern Wing tile! Set mandatory Material-Bleed Transition flags on outer boundary sides:",
            "scoreboard players set #is_mod wl_tmp 1",
            "execute if score #lz wl_tmp matches 1 run scoreboard players set #tr_n wl_tmp 1",
            "execute if score #lz wl_tmp matches 3 run scoreboard players set #tr_s wl_tmp 1",
            "execute if score #lx wl_tmp matches 1 run scoreboard players set #tr_w wl_tmp 1",
            "execute if score #lx wl_tmp matches 3 run scoreboard players set #tr_e wl_tmp 1",
            "",
            "# Center tile (lx=2, lz=2) -> #mslot=8 (Modern Grand Hall, guaranteed non-adjacent to any other Grand Hall!)",
            "# Surrounding 8 ring tiles -> unique slots 0..7 shifted by #mrot (all 5 Modern Medium Hubs + 3 Panoramic Stacks Islands!)",
            "scoreboard players set #mslot wl_tmp 8",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 1 run scoreboard players set #mslot wl_tmp 0",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 1 run scoreboard players set #mslot wl_tmp 1",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 1 run scoreboard players set #mslot wl_tmp 2",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 2 run scoreboard players set #mslot wl_tmp 3",
            "execute if score #lx wl_tmp matches 3 if score #lz wl_tmp matches 3 run scoreboard players set #mslot wl_tmp 4",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 3 run scoreboard players set #mslot wl_tmp 5",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 3 run scoreboard players set #mslot wl_tmp 6",
            "execute if score #lx wl_tmp matches 1 if score #lz wl_tmp matches 2 run scoreboard players set #mslot wl_tmp 7",
            "execute if score #mslot wl_tmp matches 0..7 run scoreboard players operation #mslot wl_tmp += #mrot wl_tmp",
            "execute if score #mslot wl_tmp matches 0..15 run scoreboard players operation #mslot wl_tmp %= #8 wl_const",
            "execute if score #lx wl_tmp matches 2 if score #lz wl_tmp matches 2 run scoreboard players set #mslot wl_tmp 8",
        ],
    )

    # 4c. Runtime MC 1.20.1 Painting Slot Spawner (Modern Art Exhibition Corridors)
    painting_pools: tuple[tuple[str, str, list[str]], ...] = (
        ("wl_ps_1x1", "#p7", ["kebab", "aztec", "alban", "aztec2", "bomb", "plant", "wasteland"]),
        ("wl_ps_2x1", "#p5", ["pool", "courbet", "sea", "sunset", "creebet"]),
        ("wl_ps_1x2", "#p2", ["wanderer", "graham"]),
        ("wl_ps_2x2", "#p6", ["match", "bust", "stage", "void", "skull_and_roses", "wither"]),
    )
    _write_fn(
        fn_root / "decor" / "spawn_painting.mcfunction",
        [
            "# Deterministically pick a vanilla 1.20.1 painting variant matching the slot size & facing",
            "execute store result score #px wl_tmp run data get entity @s Pos[0] 1",
            "execute store result score #py wl_tmp run data get entity @s Pos[1] 1",
            "execute store result score #pz wl_tmp run data get entity @s Pos[2] 1",
            "scoreboard players operation #ph wl_tmp = #px wl_tmp",
            "scoreboard players operation #ph wl_tmp += #world_seed wl_const",
            "scoreboard players operation #ph wl_tmp *= #p1 wl_const",
            "scoreboard players operation #pt wl_tmp = #pz wl_tmp",
            "scoreboard players operation #pt wl_tmp *= #p2 wl_const",
            "scoreboard players operation #ph wl_tmp += #pt wl_tmp",
            "scoreboard players operation #pt wl_tmp = #py wl_tmp",
            "scoreboard players operation #pt wl_tmp *= #p3 wl_const",
            "scoreboard players operation #ph wl_tmp += #pt wl_tmp",
            "scoreboard players operation #ph wl_tmp /= #256 wl_const",
            "scoreboard players operation #ph wl_tmp *= #p3 wl_const",
            "scoreboard players operation #ph wl_tmp /= #256 wl_const",
            "scoreboard players operation #p7 wl_tmp = #ph wl_tmp",
            "scoreboard players operation #p7 wl_tmp %= #7 wl_const",
            "execute if score #p7 wl_tmp matches ..-1 run scoreboard players add #p7 wl_tmp 7",
            "scoreboard players operation #p6 wl_tmp = #ph wl_tmp",
            "scoreboard players operation #p6 wl_tmp %= #6 wl_const",
            "execute if score #p6 wl_tmp matches ..-1 run scoreboard players add #p6 wl_tmp 6",
            "scoreboard players operation #p5 wl_tmp = #ph wl_tmp",
            "scoreboard players operation #p5 wl_tmp %= #5 wl_const",
            "execute if score #p5 wl_tmp matches ..-1 run scoreboard players add #p5 wl_tmp 5",
            "scoreboard players operation #p2 wl_tmp = #ph wl_tmp",
            "scoreboard players operation #p2 wl_tmp %= #2 wl_const",
            "execute if score #p2 wl_tmp matches ..-1 run scoreboard players add #p2 wl_tmp 2",
            f"execute if entity @s[tag=wl_pf_0] run function {NAMESPACE}:decor/paint_0",
            f"execute if entity @s[tag=wl_pf_1] run function {NAMESPACE}:decor/paint_1",
            f"execute if entity @s[tag=wl_pf_2] run function {NAMESPACE}:decor/paint_2",
            f"execute if entity @s[tag=wl_pf_3] run function {NAMESPACE}:decor/paint_3",
            "kill @s",
        ],
    )
    for pf in range(4):
        p_lines = [f"# Spawn vanilla MC 1.20.1 painting facing={pf} (0=S, 1=W, 2=N, 3=E)"]
        for size_tag, score_var, variants in painting_pools:
            for idx, variant in enumerate(variants):
                p_lines.append(
                    f"execute if entity @s[tag={size_tag}] if score {score_var} wl_tmp matches {idx} "
                    f'run summon minecraft:painting ~ ~ ~ {{facing:{pf}b,variant:"minecraft:{variant}"}}'
                )
        _write_fn(fn_root / "decor" / f"paint_{pf}.mcfunction", p_lines)

    def _make_mod_arm_style_lines(ex_delta: int, ez_delta: int, salt1: int, salt2: int, out_var: str) -> list[str]:
        lines = ["scoreboard players operation #ex wl_tmp = #tx wl_tmp"]
        if ex_delta > 0:
            lines.append(f"scoreboard players add #ex wl_tmp {ex_delta}")
        elif ex_delta < 0:
            lines.append(f"scoreboard players remove #ex wl_tmp {-ex_delta}")
        lines.append("scoreboard players operation #ez wl_tmp = #tz wl_tmp")
        if ez_delta > 0:
            lines.append(f"scoreboard players add #ez wl_tmp {ez_delta}")
        elif ez_delta < 0:
            lines.append(f"scoreboard players remove #ez wl_tmp {-ez_delta}")
        lines.extend([
            "scoreboard players operation #ex wl_tmp += #world_seed wl_const",
            f"scoreboard players add #ex wl_tmp {salt1}",
            "scoreboard players operation #ex wl_tmp *= #p1 wl_const",
            f"scoreboard players add #ez wl_tmp {salt2}",
            "scoreboard players operation #ez wl_tmp *= #p2 wl_const",
            f"scoreboard players operation {out_var} wl_tmp = #ex wl_tmp",
            f"scoreboard players operation {out_var} wl_tmp += #ez wl_tmp",
            f"scoreboard players operation {out_var} wl_tmp *= #p3 wl_const",
            f"scoreboard players operation {out_var} wl_tmp /= #256 wl_const",
            f"scoreboard players operation {out_var} wl_tmp %= #3 wl_const",
            f"execute if score {out_var} wl_tmp matches ..-1 run scoreboard players add {out_var} wl_tmp 3",
        ])
        return lines

    _write_fn(
        fn_root / "gen" / "eval_modern_arm_styles.mcfunction",
        [
            "# Deterministic shared-edge Modern corridor style selector (0=panoramic, 1=clerestory+books, 2=art gallery)",
            "# Adjacent tiles evaluate the exact same (ex, ez, salt) so doorway styles ALWAYS match across seams!",
            *_make_mod_arm_style_lines(0, -1, 101, 503, "#ms_n1"),
            *_make_mod_arm_style_lines(0, 0, 101, 503, "#ms_s1"),
            *_make_mod_arm_style_lines(-1, 0, 211, 617, "#ms_w1"),
            *_make_mod_arm_style_lines(0, 0, 211, 617, "#ms_e1"),
            *_make_mod_arm_style_lines(0, -1, 307, 727, "#ms_n2"),
            *_make_mod_arm_style_lines(0, 0, 307, 727, "#ms_s2"),
            *_make_mod_arm_style_lines(-1, 0, 419, 839, "#ms_w2"),
            *_make_mod_arm_style_lines(0, 0, 419, 839, "#ms_e2"),
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_modern_grand_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/mod_grand_hall_core ~6 ~0 ~6 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #ms_n1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #ms_n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #ms_n1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g6_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_n ~19 ~0 ~3 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #ms_s1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #ms_s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #ms_s1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g6_s ~19 ~0 ~41 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_s ~19 ~0 ~41 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #ms_w1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #ms_w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #ms_w1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g6_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_w ~3 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #ms_e1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #ms_e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #ms_e1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g6_e ~41 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_e ~41 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #ms_n2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #ms_n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #ms_n2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u6_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_n ~20 ~11 ~3 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #ms_s2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #ms_s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #ms_s2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u6_s ~20 ~11 ~41 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_s ~20 ~11 ~41 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #ms_w2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #ms_w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #ms_w2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u6_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_w ~3 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #ms_e2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #ms_e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #ms_e2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u6_e ~41 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_e ~41 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_modern_hub_arms.mcfunction",
        [
            "# Stamp Modern Hub arms: Material-Bleed Transition on Normal borders, 3 Modern corridor styles inside wing, Caps when closed!",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g13_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_n ~19 ~0 ~10 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g13_s ~19 ~0 ~34 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_s ~19 ~0 ~34 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g13_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_w ~10 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g13_e ~34 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_e ~34 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u13_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_n ~20 ~11 ~10 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u13_s ~20 ~11 ~34 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_s ~20 ~11 ~34 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u13_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_w ~10 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u13_e ~34 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_e ~34 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_modern_stacks_arms.mcfunction",
        [
            f"place template {NAMESPACE}:rooms/modern_stacks_core ~19 ~0 ~19 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g19_n ~19 ~0 ~0 none none",
            f"execute if score #n1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_n ~19 ~0 ~16 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g19_s ~19 ~0 ~28 none none",
            f"execute if score #s1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_s ~19 ~0 ~28 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g19_w ~0 ~0 ~19 none none",
            f"execute if score #w1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_w ~16 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e1 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_g19_e ~28 ~0 ~19 none none",
            f"execute if score #e1 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_g_cap_e ~28 ~0 ~19 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 1 if score #tr_n wl_tmp matches 0 if score #ms_n2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u20_n ~20 ~11 ~0 none none",
            f"execute if score #n2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_n ~20 ~11 ~17 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 1 if score #tr_s wl_tmp matches 0 if score #ms_s2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u20_s ~20 ~11 ~27 none none",
            f"execute if score #s2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_s ~20 ~11 ~27 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 1 if score #tr_w wl_tmp matches 0 if score #ms_w2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u20_w ~0 ~11 ~20 none none",
            f"execute if score #w2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_w ~17 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_trans_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 0 run place template {NAMESPACE}:arms/mod_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 1 run place template {NAMESPACE}:arms/mod_books_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 1 if score #tr_e wl_tmp matches 0 if score #ms_e2 wl_tmp matches 2 run place template {NAMESPACE}:arms/mod_art_u20_e ~27 ~11 ~20 none none",
            f"execute if score #e2 wl_tmp matches 0 run place template {NAMESPACE}:caps_baked/mod_u_cap_e ~27 ~11 ~20 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_modern_tile.mcfunction",
        [
            "# Every 9-tile 3x3 Modern Wing places 1 Modern Grand Hall (center) + all 4 Modern Medium Hubs + 4 Panoramic Stacks Islands!",
            f"function {NAMESPACE}:gen/eval_modern_arm_styles",
            f"execute if score #mslot wl_tmp matches 8 run function {NAMESPACE}:gen/stamp_modern_grand_arms",
            f"execute if score #mslot wl_tmp matches 0 run place template {NAMESPACE}:rooms/mod_pods_core ~13 ~0 ~13 none none",
            f"execute if score #mslot wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_modern_hub_arms",
            f"execute if score #mslot wl_tmp matches 1 run place template {NAMESPACE}:rooms/mod_terminal_core ~13 ~0 ~13 none none",
            f"execute if score #mslot wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_modern_hub_arms",
            f"execute if score #mslot wl_tmp matches 2 run place template {NAMESPACE}:rooms/mod_lecture_core ~13 ~0 ~13 none none",
            f"execute if score #mslot wl_tmp matches 2 run function {NAMESPACE}:gen/stamp_modern_hub_arms",
            f"execute if score #mslot wl_tmp matches 3 run place template {NAMESPACE}:rooms/mod_gallery_core ~13 ~0 ~13 none none",
            f"execute if score #mslot wl_tmp matches 3 run function {NAMESPACE}:gen/stamp_modern_hub_arms",
            f"execute if score #mslot wl_tmp matches 4..7 run function {NAMESPACE}:gen/stamp_modern_stacks_arms",
        ],
    )

    # 7c. Independent Split-Level Maze Stamper (Floor 1 + Floor 2 + Dead-End Sanctuary Vertical Ladder Hatch!)
    maze_lines = [
        "# Stamp Floor 1 (Y=0..10) based on #m1 (1..15); 50% of straight corridors become winding S-bends!",
    ]
    for m in range(1, 16):
        if m == 5:
            maze_lines.append(f"execute if score #m1 wl_tmp matches 5 if score #sb wl_tmp matches 0 run place template {NAMESPACE}:maze/f1_m05 ~0 ~0 ~0 none none")
            maze_lines.append(f"execute if score #m1 wl_tmp matches 5 if score #sb wl_tmp matches 1 run place template {NAMESPACE}:maze/f1_m05_s ~0 ~0 ~0 none none")
        elif m == 10:
            maze_lines.append(f"execute if score #m1 wl_tmp matches 10 if score #sb wl_tmp matches 0 run place template {NAMESPACE}:maze/f1_m10 ~0 ~0 ~0 none none")
            maze_lines.append(f"execute if score #m1 wl_tmp matches 10 if score #sb wl_tmp matches 1 run place template {NAMESPACE}:maze/f1_m10_s ~0 ~0 ~0 none none")
        else:
            maze_lines.append(f"execute if score #m1 wl_tmp matches {m} run place template {NAMESPACE}:maze/f1_m{m:02d} ~0 ~0 ~0 none none")
    maze_lines.append("")
    maze_lines.append("# Stamp INDEPENDENT Floor 2 Aerial Skybridge (Y=11..21) based on #m2 (1..15)!")
    for m in range(1, 16):
        if m == 5:
            maze_lines.append(f"execute if score #m2 wl_tmp matches 5 if score #sb2 wl_tmp matches 0 run place template {NAMESPACE}:maze/f2_m05 ~0 ~11 ~0 none none")
            maze_lines.append(f"execute if score #m2 wl_tmp matches 5 if score #sb2 wl_tmp matches 1 run place template {NAMESPACE}:maze/f2_m05_s ~0 ~11 ~0 none none")
        elif m == 10:
            maze_lines.append(f"execute if score #m2 wl_tmp matches 10 if score #sb2 wl_tmp matches 0 run place template {NAMESPACE}:maze/f2_m10 ~0 ~11 ~0 none none")
            maze_lines.append(f"execute if score #m2 wl_tmp matches 10 if score #sb2 wl_tmp matches 1 run place template {NAMESPACE}:maze/f2_m10_s ~0 ~11 ~0 none none")
        else:
            maze_lines.append(f"execute if score #m2 wl_tmp matches {m} run place template {NAMESPACE}:maze/f2_m{m:02d} ~0 ~11 ~0 none none")
    maze_lines.append("")
    maze_lines.append("# On Floor-1 Dead-End Reading Sanctuaries (m1 in {1,2,4,8}), open vertical ladder hatch into Floor 2!")
    for dm in (1, 2, 4, 8):
        maze_lines.append(f"execute if score #m1 wl_tmp matches {dm} run place template {NAMESPACE}:maze/stair_hatch ~22 ~11 ~22 none none")
    _write_fn(fn_root / "gen" / "stamp_maze_tile.mcfunction", maze_lines)

    # 7d. Player-centered 5x5 Tile + 4x4 Botanical Courtyard Vertex Scanner
    offsets_5x5 = sorted(
        [(ox, oz) for ox in (-2, -1, 0, 1, 2) for oz in (-2, -1, 0, 1, 2)],
        key=lambda p: (max(abs(p[0]), abs(p[1])), abs(p[0]) + abs(p[1]), p[0], p[1]),
    )
    offsets_4x4_court = sorted(
        [(vx, vz) for vx in (-1, 0, 1, 2) for vz in (-1, 0, 1, 2)],
        key=lambda p: (abs(p[0] - 0.5) + abs(p[1] - 0.5), p[0], p[1]),
    )
    update_lines = [
        "# Compute player's current 47x47 tile indices (gx, gz) using MC floor division",
        "execute store result score #px wl_tmp run data get entity @s Pos[0] 1",
        "execute store result score #pz wl_tmp run data get entity @s Pos[2] 1",
        "scoreboard players operation #gx wl_tmp = #px wl_tmp",
        "scoreboard players operation #gz wl_tmp = #pz wl_tmp",
        "scoreboard players operation #gx wl_tmp /= #stride wl_const",
        "scoreboard players operation #gz wl_tmp /= #stride wl_const",
        "",
        "# Pass 1: Ensure 5x5 surrounding 47x47 macro-tiles (235x235 blocks, inside-out) are seamlessly stamped!",
    ]
    for ox, oz in offsets_5x5:
        update_lines.append("scoreboard players operation #tx wl_tmp = #gx wl_tmp")
        update_lines.append("scoreboard players operation #tz wl_tmp = #gz wl_tmp")
        if ox > 0:
            update_lines.append(f"scoreboard players add #tx wl_tmp {ox}")
        elif ox < 0:
            update_lines.append(f"scoreboard players remove #tx wl_tmp {-ox}")
        if oz > 0:
            update_lines.append(f"scoreboard players add #tz wl_tmp {oz}")
        elif oz < 0:
            update_lines.append(f"scoreboard players remove #tz wl_tmp {-oz}")
        update_lines.append(f"function {NAMESPACE}:gen/check_and_place_tile")

    update_lines.append("")
    update_lines.append("# Pass 2: Stamp Botanical Courtyards (75% coverage, 2:2:1 three styles, scenic + walkable) at inner 4x4 void vertices!")
    for vx, vz in offsets_4x4_court:
        update_lines.append("scoreboard players operation #vx wl_tmp = #gx wl_tmp")
        update_lines.append("scoreboard players operation #vz wl_tmp = #gz wl_tmp")
        if vx > 0:
            update_lines.append(f"scoreboard players add #vx wl_tmp {vx}")
        elif vx < 0:
            update_lines.append(f"scoreboard players remove #vx wl_tmp {-vx}")
        if vz > 0:
            update_lines.append(f"scoreboard players add #vz wl_tmp {vz}")
        elif vz < 0:
            update_lines.append(f"scoreboard players remove #vz wl_tmp {-vz}")
        update_lines.append(f"function {NAMESPACE}:gen/check_and_place_courtyard")
    _write_fn(fn_root / "gen" / "update_around_player.mcfunction", update_lines)

    _write_fn(
        fn_root / "gen" / "check_and_place_tile.mcfunction",
        [
            f"# Summon cursor at ~ ~ ~ (player's loaded chunk!) so generation works infinitely to +-30,000,000 blocks!",
            'summon minecraft:marker ~ ~ ~ {Tags:["wl_gen_cursor"]}',
            f"execute store result entity @e[type=marker,tag=wl_gen_cursor,limit=1] Pos[0] double {TILE_STRIDE} run scoreboard players get #tx wl_tmp",
            f"data modify entity @e[type=marker,tag=wl_gen_cursor,limit=1] Pos[1] set value {TILE_BASE_Y}.0d",
            f"execute store result entity @e[type=marker,tag=wl_gen_cursor,limit=1] Pos[2] double {TILE_STRIDE} run scoreboard players get #tz wl_tmp",
            (
                f"execute at @e[type=marker,tag=wl_gen_cursor,limit=1] "
                f"if loaded ~0 ~ ~0 if loaded ~{TILE_STRIDE - 1} ~ ~0 "
                f"if loaded ~0 ~ ~{TILE_STRIDE - 1} if loaded ~{TILE_STRIDE - 1} ~ ~{TILE_STRIDE - 1} "
                f"unless entity @e[type=marker,tag=wl_tile_done,distance=..3] "
                f"run function {NAMESPACE}:gen/stamp_tile"
            ),
            "kill @e[type=marker,tag=wl_gen_cursor]",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_tile.mcfunction",
        [
            "# Mark this 47x47 tile permanently generated (ALL templates placed with `~ ~ ~ none none` -> ZERO pivot shift!)",
            'summon minecraft:marker ~ ~ ~ {Tags:["wl_tile_done"]}',
            "scoreboard players set #placed wl_tmp 0",
            "",
            "# Evaluate independent shared Floor-1 (#m1) and Floor-2 (#m2) edge connectivity masks",
            f"function {NAMESPACE}:gen/eval_tile_masks",
            "",
            "# Origin (0, 0) is always the Portal Nexus Hall (8 Way portals, all 4 exits open)",
            f"execute if score #tx wl_tmp matches 0 if score #tz wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_portal_nexus_arms",
            "execute if score #tx wl_tmp matches 0 if score #tz wl_tmp matches 0 run scoreboard players set #placed wl_tmp 1",
            "execute if score #placed wl_tmp matches 1 run return 0",
            "",
            "# Check if this tile falls inside an 8.0% Restricted Archive Wing (strictly connected via Transition Corridors!)",
            f"function {NAMESPACE}:gen/check_restricted_zone",
            f"execute if score #is_rest wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_restricted_tile",
            "execute if score #is_rest wl_tmp matches 1 run return 0",
            "",
            "# Check if this tile falls inside a 12.0% Undercroft Wing (strictly connected via Natural Vine-Overgrowth Corridors!)",
            f"function {NAMESPACE}:gen/check_undercroft_zone",
            f"execute if score #is_uc wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_undercroft_tile",
            "execute if score #is_uc wl_tmp matches 1 run return 0",
            "",
            "# Check if this tile falls inside a 12.0% Modern Wing (strictly connected via Material-Bleed Transition Corridors!)",
            f"function {NAMESPACE}:gen/check_modern_zone",
            f"execute if score #is_mod wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_modern_tile",
            "execute if score #is_mod wl_tmp matches 1 run return 0",
            "",
            "# Non-Linear World-Seeded 2D Coordinate Hash -> #h in [0..15], #hub_pick in [0..8], S-bend toggles #sb/#sb2",
            "scoreboard players operation #hx wl_tmp = #tx wl_tmp",
            "scoreboard players operation #hx wl_tmp += #world_seed wl_const",
            "scoreboard players operation #hx wl_tmp *= #p1 wl_const",
            "scoreboard players operation #hz wl_tmp = #tz wl_tmp",
            "scoreboard players add #hz wl_tmp 668265263",
            "scoreboard players operation #hz wl_tmp *= #p2 wl_const",
            "scoreboard players operation #h wl_tmp = #hx wl_tmp",
            "scoreboard players operation #h wl_tmp *= #hz wl_tmp",
            "scoreboard players operation #h wl_tmp /= #256 wl_const",
            "scoreboard players operation #h wl_tmp += #hx wl_tmp",
            "scoreboard players operation #h wl_tmp += #hz wl_tmp",
            "scoreboard players operation #h wl_tmp *= #p3 wl_const",
            "scoreboard players operation #h wl_tmp /= #256 wl_const",
            "scoreboard players operation #sb wl_tmp = #h wl_tmp",
            "scoreboard players operation #sb wl_tmp /= #16 wl_const",
            "scoreboard players operation #hub_pick wl_tmp = #sb wl_tmp",
            "scoreboard players operation #hub_pick wl_tmp %= #9 wl_const",
            "execute if score #hub_pick wl_tmp matches ..-1 run scoreboard players add #hub_pick wl_tmp 9",
            "scoreboard players operation #sb2 wl_tmp = #sb wl_tmp",
            "scoreboard players operation #sb2 wl_tmp /= #2 wl_const",
            "scoreboard players operation #sb wl_tmp %= #2 wl_const",
            "execute if score #sb wl_tmp matches ..-1 run scoreboard players add #sb wl_tmp 2",
            "scoreboard players operation #sb2 wl_tmp %= #2 wl_const",
            "execute if score #sb2 wl_tmp matches ..-1 run scoreboard players add #sb2 wl_tmp 2",
            "scoreboard players operation #h wl_tmp %= #16 wl_const",
            "execute if score #h wl_tmp matches ..-1 run scoreboard players add #h wl_tmp 16",
            "",
            "# Seeded Checkerboard Parity for Grand Reading Rooms (NEVER adjacent orthogonally or diagonally!)",
            "scoreboard players operation #px2 wl_tmp = #tx wl_tmp",
            "scoreboard players operation #px2 wl_tmp %= #2 wl_const",
            "execute if score #px2 wl_tmp matches ..-1 run scoreboard players add #px2 wl_tmp 2",
            "scoreboard players operation #pz2 wl_tmp = #tz wl_tmp",
            "scoreboard players operation #pz2 wl_tmp %= #2 wl_const",
            "execute if score #pz2 wl_tmp matches ..-1 run scoreboard players add #pz2 wl_tmp 2",
            "scoreboard players set #hall_ok wl_tmp 0",
            "execute if score #seed_p wl_const matches 0 if score #px2 wl_tmp matches 0 if score #pz2 wl_tmp matches 1 run scoreboard players set #hall_ok wl_tmp 1",
            "execute if score #seed_p wl_const matches 1 if score #px2 wl_tmp matches 1 if score #pz2 wl_tmp matches 0 run scoreboard players set #hall_ok wl_tmp 1",
            "",
            "# Guarantee 1 Grand Reading Room right beside origin Portal Hall (direction chosen by world seed!)",
            f"execute if score #placed wl_tmp matches 0 if score #seed_p wl_const matches 0 if score #tx wl_tmp matches 0 if score #tz wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_grand_hall_arms",
            "execute if score #placed wl_tmp matches 0 if score #seed_p wl_const matches 0 if score #tx wl_tmp matches 0 if score #tz wl_tmp matches 1 run scoreboard players set #placed wl_tmp 1",
            f"execute if score #placed wl_tmp matches 0 if score #seed_p wl_const matches 1 if score #tx wl_tmp matches 1 if score #tz wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_grand_hall_arms",
            "execute if score #placed wl_tmp matches 0 if score #seed_p wl_const matches 1 if score #tx wl_tmp matches 1 if score #tz wl_tmp matches 0 run scoreboard players set #placed wl_tmp 1",
            "",
            "# World-seeded Grand Reading Rooms (0..3) & Librarians' Outposts (4..5) on valid parity slots (~37.5% of valid slots)",
            f"execute if score #placed wl_tmp matches 0 if score #hall_ok wl_tmp matches 1 if score #h wl_tmp matches 0..3 run function {NAMESPACE}:gen/stamp_grand_hall_arms",
            f"execute if score #placed wl_tmp matches 0 if score #hall_ok wl_tmp matches 1 if score #h wl_tmp matches 4..5 run function {NAMESPACE}:gen/stamp_outpost_hall_arms",
            "execute if score #placed wl_tmp matches 0 if score #hall_ok wl_tmp matches 1 if score #h wl_tmp matches 0..5 run scoreboard players set #placed wl_tmp 1",
            "",
            "# All 9 Normal Medium Hubs (~2x Grand Hall frequency, evenly distributed via #hub_pick 0..8!)",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 0 run place template {NAMESPACE}:rooms/spiral_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 1 run place template {NAMESPACE}:rooms/bridge_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 2 run place template {NAMESPACE}:rooms/escher_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 3 run place template {NAMESPACE}:rooms/reading_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 4 run place template {NAMESPACE}:rooms/reception_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 5 run place template {NAMESPACE}:rooms/scriptorium_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 6 run place template {NAMESPACE}:rooms/orrery_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 7 run place template {NAMESPACE}:rooms/tea_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 if score #hub_pick wl_tmp matches 8 run place template {NAMESPACE}:rooms/salon_hub_core ~13 ~0 ~13 none none",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 run function {NAMESPACE}:gen/stamp_hub_arms",
            "execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 0..3 run scoreboard players set #placed wl_tmp 1",
            "",
            "# Distant Portal Nexus Halls (1/16)",
            f"execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 4 run function {NAMESPACE}:gen/stamp_portal_nexus_arms",
            "execute if score #placed wl_tmp matches 0 if score #h wl_tmp matches 4 run scoreboard players set #placed wl_tmp 1",
            "",
            "# All remaining tiles (~62%): Split-Level Independent Floor-1 & Floor-2 Hybrid Maze/Grid Corridors!",
            f"execute if score #placed wl_tmp matches 0 run function {NAMESPACE}:gen/stamp_maze_tile",
        ],
    )

    # 7e. Botanical Courtyard Atriums at Void Vertices (75% coverage, 2:2:1 three styles, scenic + walkable!)
    _write_fn(
        fn_root / "gen" / "check_and_place_courtyard.mcfunction",
        [
            f"# Summon courtyard cursor at ~ ~ ~ (player's loaded chunk!) so courtyards generate infinitely!",
            'summon minecraft:marker ~ ~ ~ {Tags:["wl_court_cursor"]}',
            f"execute store result entity @e[type=marker,tag=wl_court_cursor,limit=1] Pos[0] double {TILE_STRIDE} run scoreboard players get #vx wl_tmp",
            f"data modify entity @e[type=marker,tag=wl_court_cursor,limit=1] Pos[1] set value {TILE_BASE_Y}.0d",
            f"execute store result entity @e[type=marker,tag=wl_court_cursor,limit=1] Pos[2] double {TILE_STRIDE} run scoreboard players get #vz wl_tmp",
            # Only stamp courtyard AFTER all 4 surrounding tiles exist so walkable garden arches are NEVER overwritten!
            (
                "execute at @e[type=marker,tag=wl_court_cursor,limit=1] "
                "if loaded ~-11 ~ ~-11 if loaded ~10 ~ ~-11 if loaded ~-11 ~ ~10 if loaded ~10 ~ ~10 "
                "unless entity @e[type=marker,tag=wl_court_done,distance=..3] "
                "if entity @e[type=marker,tag=wl_tile_done,distance=..3] "
                f"positioned ~-{TILE_STRIDE} ~0 ~0 if entity @e[type=marker,tag=wl_tile_done,distance=..3] "
                f"positioned ~0 ~0 ~-{TILE_STRIDE} if entity @e[type=marker,tag=wl_tile_done,distance=..3] "
                f"positioned ~{TILE_STRIDE} ~0 ~0 if entity @e[type=marker,tag=wl_tile_done,distance=..3] "
                f"positioned ~0 ~0 ~{TILE_STRIDE} "
                f"run function {NAMESPACE}:gen/stamp_courtyard"
            ),
            "kill @e[type=marker,tag=wl_court_cursor]",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_modern_courtyard.mcfunction",
        [
            "# Place one of 4 compact 10x18x10 pure-white floating scenic islands at inner Modern Wing vertices (~-5 ~0 ~-5)",
            "# Zero intrusion into the 35x35 modern_grand_hall and ZERO bridges!",
            "scoreboard players operation #mvx wl_tmp = #vx wl_tmp",
            "scoreboard players operation #mvx wl_tmp %= #5 wl_const",
            "execute if score #mvx wl_tmp matches ..-1 run scoreboard players add #mvx wl_tmp 5",
            "scoreboard players operation #mvz wl_tmp = #vz wl_tmp",
            "scoreboard players operation #mvz wl_tmp %= #5 wl_const",
            "execute if score #mvz wl_tmp matches ..-1 run scoreboard players add #mvz wl_tmp 5",
            "scoreboard players set #mc_pick wl_tmp 0",
            "execute if score #mvx wl_tmp matches 2 if score #mvz wl_tmp matches 2 run scoreboard players set #mc_pick wl_tmp 0",
            "execute if score #mvx wl_tmp matches 3 if score #mvz wl_tmp matches 2 run scoreboard players set #mc_pick wl_tmp 1",
            "execute if score #mvx wl_tmp matches 3 if score #mvz wl_tmp matches 3 run scoreboard players set #mc_pick wl_tmp 2",
            "execute if score #mvx wl_tmp matches 2 if score #mvz wl_tmp matches 3 run scoreboard players set #mc_pick wl_tmp 3",
            "scoreboard players operation #mc_pick wl_tmp += #mrot wl_tmp",
            "scoreboard players operation #mc_pick wl_tmp %= #4 wl_const",
            "execute if score #mc_pick wl_tmp matches ..-1 run scoreboard players add #mc_pick wl_tmp 4",
            f"execute if score #mc_pick wl_tmp matches 0 run place template {NAMESPACE}:courtyards/mod_zen_birch ~-5 ~0 ~-5 none none",
            f"execute if score #mc_pick wl_tmp matches 1 run place template {NAMESPACE}:courtyards/mod_mirror_pool ~-5 ~0 ~-5 none none",
            f"execute if score #mc_pick wl_tmp matches 2 run place template {NAMESPACE}:courtyards/mod_dishu_monolith ~-5 ~0 ~-5 none none",
            f"execute if score #mc_pick wl_tmp matches 3 run place template {NAMESPACE}:courtyards/mod_glass_conservatory ~-5 ~0 ~-5 none none",
        ],
    )

    _write_fn(
        fn_root / "gen" / "stamp_courtyard.mcfunction",
        [
            "# Mark this void courtyard vertex permanently evaluated",
            'summon minecraft:marker ~ ~ ~ {Tags:["wl_court_done"]}',
            "",
            "# Probe all 4 surrounding tiles for Modern Wing membership (Scheme 1B + Scheme 2A)",
            "scoreboard players operation #tx wl_tmp = #vx wl_tmp",
            "scoreboard players remove #tx wl_tmp 1",
            "scoreboard players operation #tz wl_tmp = #vz wl_tmp",
            "scoreboard players remove #tz wl_tmp 1",
            f"function {NAMESPACE}:gen/check_modern_zone",
            "scoreboard players operation #m_nw wl_tmp = #is_mod wl_tmp",
            "scoreboard players operation #tx wl_tmp = #vx wl_tmp",
            "scoreboard players operation #tz wl_tmp = #vz wl_tmp",
            "scoreboard players remove #tz wl_tmp 1",
            f"function {NAMESPACE}:gen/check_modern_zone",
            "scoreboard players operation #m_ne wl_tmp = #is_mod wl_tmp",
            "scoreboard players operation #tx wl_tmp = #vx wl_tmp",
            "scoreboard players remove #tx wl_tmp 1",
            "scoreboard players operation #tz wl_tmp = #vz wl_tmp",
            f"function {NAMESPACE}:gen/check_modern_zone",
            "scoreboard players operation #m_sw wl_tmp = #is_mod wl_tmp",
            "scoreboard players operation #tx wl_tmp = #vx wl_tmp",
            "scoreboard players operation #tz wl_tmp = #vz wl_tmp",
            f"function {NAMESPACE}:gen/check_modern_zone",
            "scoreboard players operation #m_se wl_tmp = #is_mod wl_tmp",
            "",
            "# Scheme 1B: Inner Modern Wing vertices spawn compact 10x18x10 pure-white floating scenic islands (zero bridges!)",
            f"execute if score #m_nw wl_tmp matches 1 if score #m_ne wl_tmp matches 1 if score #m_sw wl_tmp matches 1 if score #m_se wl_tmp matches 1 run function {NAMESPACE}:gen/stamp_modern_courtyard",
            "execute if score #m_nw wl_tmp matches 1 if score #m_ne wl_tmp matches 1 if score #m_sw wl_tmp matches 1 if score #m_se wl_tmp matches 1 run return 0",
            "",
            "# Non-linear world-seeded courtyard hash -> #ch in [0..25] (exact 50% Botanical Gardens / 50% Functional Rooms!)",
            "#   0..9   (10/26 = 38.5% -> 50% of occupied wells): 10 Botanical Courtyard Gardens (2:2:1 style ratio)",
            "#   10..19 (10/26 = 38.5% -> 50% of occupied wells): 5 Enclosed Functional Rooms (1-way, 2-way, or 4-way bridges!)",
            "#   20..25 (6/26  = 23.1%): Open twilight void abyss!",
            "scoreboard players operation #cx wl_tmp = #vx wl_tmp",
            "scoreboard players operation #cx wl_tmp += #world_seed wl_const",
            "scoreboard players add #cx wl_tmp 519283741",
            "scoreboard players operation #cx wl_tmp *= #p1 wl_const",
            "scoreboard players operation #cz wl_tmp = #vz wl_tmp",
            "scoreboard players add #cz wl_tmp 918273645",
            "scoreboard players operation #cz wl_tmp *= #p2 wl_const",
            "scoreboard players operation #ch wl_tmp = #cx wl_tmp",
            "scoreboard players operation #ch wl_tmp *= #cz wl_tmp",
            "scoreboard players operation #ch wl_tmp /= #256 wl_const",
            "scoreboard players operation #ch wl_tmp += #cx wl_tmp",
            "scoreboard players operation #ch wl_tmp += #cz wl_tmp",
            "scoreboard players operation #ch wl_tmp *= #p3 wl_const",
            "scoreboard players operation #ch wl_tmp /= #256 wl_const",
            "# Extract independent connection mode (#rm_mode 0..3) & priority rotation (#rm_rot 0..3) for functional rooms!",
            "scoreboard players operation #rm_mode wl_tmp = #ch wl_tmp",
            "scoreboard players operation #rm_mode wl_tmp /= #26 wl_const",
            "scoreboard players operation #rm_rot wl_tmp = #rm_mode wl_tmp",
            "scoreboard players operation #rm_rot wl_tmp /= #4 wl_const",
            "scoreboard players operation #rm_mode wl_tmp %= #4 wl_const",
            "execute if score #rm_mode wl_tmp matches ..-1 run scoreboard players add #rm_mode wl_tmp 4",
            "scoreboard players operation #rm_rot wl_tmp %= #4 wl_const",
            "execute if score #rm_rot wl_tmp matches ..-1 run scoreboard players add #rm_rot wl_tmp 4",
            "scoreboard players operation #ch wl_tmp %= #26 wl_const",
            "execute if score #ch wl_tmp matches ..-1 run scoreboard players add #ch wl_tmp 26",
            "execute if score #ch wl_tmp matches 20..25 run return 0",
            "",
            "scoreboard players set #walk wl_tmp 0",
            "scoreboard players set #is_room wl_tmp 0",
            "# --- 50%: 10 Botanical Courtyard Gardens (0..9) ---",
            f"execute if score #ch wl_tmp matches 0 run place template {NAMESPACE}:courtyards/cons_ancient_oak_walk ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 0 run scoreboard players set #walk wl_tmp 1",
            f"execute if score #ch wl_tmp matches 1 run place template {NAMESPACE}:courtyards/cons_weeping_ruins_scenic ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 2 run place template {NAMESPACE}:courtyards/cons_terraced_cascade_walk ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 2 run scoreboard players set #walk wl_tmp 1",
            f"execute if score #ch wl_tmp matches 3 run place template {NAMESPACE}:courtyards/cons_floating_arbor_scenic ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 4 run place template {NAMESPACE}:courtyards/fungal_twin_spires_walk ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 4 run scoreboard players set #walk wl_tmp 1",
            f"execute if score #ch wl_tmp matches 5 run place template {NAMESPACE}:courtyards/fungal_crimson_geode_scenic ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 6 run place template {NAMESPACE}:courtyards/fungal_warped_lagoon_walk ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 6 run scoreboard players set #walk wl_tmp 1",
            f"execute if score #ch wl_tmp matches 7 run place template {NAMESPACE}:courtyards/fungal_floating_spores_scenic ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 8 run place template {NAMESPACE}:courtyards/cloister_fountain_walk ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 8 run scoreboard players set #walk wl_tmp 1",
            f"execute if score #ch wl_tmp matches 9 run place template {NAMESPACE}:courtyards/cloister_bamboo_pavilion_scenic ~-11 ~0 ~-11 none none",
            "",
            "# --- 50%: 5 Enclosed Courtyard Functional Rooms (10..19) ---",
            f"execute if score #ch wl_tmp matches 10..11 run place template {NAMESPACE}:courtyards/room_single_office ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 12..13 run place template {NAMESPACE}:courtyards/room_quad_office ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 14..15 run place template {NAMESPACE}:courtyards/room_dense_study ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 16..17 run place template {NAMESPACE}:courtyards/room_tea_house ~-11 ~0 ~-11 none none",
            f"execute if score #ch wl_tmp matches 18..19 run place template {NAMESPACE}:courtyards/room_lecture_hall ~-11 ~0 ~-11 none none",
            "execute if score #ch wl_tmp matches 10..19 run scoreboard players set #is_room wl_tmp 1",
            "",
            "# Walkable botanical gardens: connect arched garden footbridges ONLY to existing open North/South Ground corridors",
            "scoreboard players set #lsalt wl_tmp 0",
            "# Evaluate all 4 adjacent Floor-1 corridors around this vertex:",
            "# South corridor edge E_H(vx-1, vz) at z_rel = +19..+27",
            "scoreboard players operation #ex wl_tmp = #vx wl_tmp",
            "scoreboard players remove #ex wl_tmp 1",
            "scoreboard players operation #ez wl_tmp = #vz wl_tmp",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #es wl_tmp = #edge_open wl_tmp",
            "# North corridor edge E_H(vx-1, vz-1) at z_rel = -28..-20",
            "scoreboard players operation #ex wl_tmp = #vx wl_tmp",
            "scoreboard players remove #ex wl_tmp 1",
            "scoreboard players operation #ez wl_tmp = #vz wl_tmp",
            "scoreboard players remove #ez wl_tmp 1",
            f"function {NAMESPACE}:gen/eval_edge_h",
            "scoreboard players operation #en wl_tmp = #edge_open wl_tmp",
            "# East corridor edge E_V(vx, vz-1) at x_rel = +19..+27",
            "scoreboard players operation #ex wl_tmp = #vx wl_tmp",
            "scoreboard players operation #ez wl_tmp = #vz wl_tmp",
            "scoreboard players remove #ez wl_tmp 1",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #ee wl_tmp = #edge_open wl_tmp",
            "# West corridor edge E_V(vx-1, vz-1) at x_rel = -28..-20",
            "scoreboard players operation #ex wl_tmp = #vx wl_tmp",
            "scoreboard players remove #ex wl_tmp 1",
            "scoreboard players operation #ez wl_tmp = #vz wl_tmp",
            "scoreboard players remove #ez wl_tmp 1",
            f"function {NAMESPACE}:gen/eval_edge_v",
            "scoreboard players operation #ew wl_tmp = #edge_open wl_tmp",
            "",
            "# Scheme 2A: Never attach dark-deepslate Normal courtyard bridges to pure-white Modern corridors!",
            "execute if score #m_nw wl_tmp matches 1 if score #m_ne wl_tmp matches 1 run scoreboard players set #en wl_tmp 0",
            "execute if score #m_sw wl_tmp matches 1 if score #m_se wl_tmp matches 1 run scoreboard players set #es wl_tmp 0",
            "execute if score #m_nw wl_tmp matches 1 if score #m_sw wl_tmp matches 1 run scoreboard players set #ew wl_tmp 0",
            "execute if score #m_ne wl_tmp matches 1 if score #m_se wl_tmp matches 1 run scoreboard players set #ee wl_tmp 0",
            "",
            f"execute if score #walk wl_tmp matches 1 if score #es wl_tmp matches 1 run place template {NAMESPACE}:courtyards/bridge_s ~-2 ~0 ~10 none none",
            f"execute if score #walk wl_tmp matches 1 if score #en wl_tmp matches 1 run place template {NAMESPACE}:courtyards/bridge_n ~-2 ~0 ~-21 none none",
            "execute if score #is_room wl_tmp matches 0 run return 0",
            "",
            "# Functional Rooms: connect 1-way (#rm_mode=0), 2-way (#rm_mode=1..2), or up to 4-way (#rm_mode=3) enclosed bridges!",
            "scoreboard players set #need wl_tmp 2",
            "execute if score #rm_mode wl_tmp matches 0 run scoreboard players set #need wl_tmp 1",
            "execute if score #rm_mode wl_tmp matches 3 run scoreboard players set #need wl_tmp 4",
            f"function {NAMESPACE}:gen/connect_room_bridges",
        ],
    )

    # Helper stamping 1-way, 2-way (prefers opposite pass-through pair!), or 4-way enclosed room bridges
    rb_orders = [
        ("n", "s", "e", "w"),
        ("e", "w", "s", "n"),
        ("s", "n", "w", "e"),
        ("w", "e", "n", "s"),
    ]
    rb_cmd = {
        "n": ("#en", f"place template {NAMESPACE}:courtyards/room_bridge_n ~-2 ~0 ~-21 none none"),
        "s": ("#es", f"place template {NAMESPACE}:courtyards/room_bridge_s ~-2 ~0 ~10 none none"),
        "e": ("#ee", f"place template {NAMESPACE}:courtyards/room_bridge_e ~10 ~0 ~-2 none none"),
        "w": ("#ew", f"place template {NAMESPACE}:courtyards/room_bridge_w ~-21 ~0 ~-2 none none"),
    }
    rb_lines = ["# Connect up to #need open adjacent Ground corridors in world-seeded priority order #rm_rot (0..3)"]
    for rot_idx, order in enumerate(rb_orders):
        for d in order:
            flag, cmd = rb_cmd[d]
            rb_lines.append(
                f"execute if score #rm_rot wl_tmp matches {rot_idx} if score #need wl_tmp matches 1.. if score {flag} wl_tmp matches 1 run {cmd}"
            )
            rb_lines.append(
                f"execute if score #rm_rot wl_tmp matches {rot_idx} if score #need wl_tmp matches 1.. if score {flag} wl_tmp matches 1 run scoreboard players remove #need wl_tmp 1"
            )
    _write_fn(fn_root / "gen" / "connect_room_bridges.mcfunction", rb_lines)

    # 7f. Built-in World-Seeded Locate Commands (`/function wanderers_library:locate/undercroft` & `locate/restricted`)
    # Spiral-searches 7x7 super-cells around the player using the exact same hash, prints exact coords + one-click TP!
    _write_fn(
        fn_root / "locate" / "_probe_supercell.mcfunction",
        [
            "# Evaluate candidate super-cell (#sx, #sz) against target zone (#loc_target: 1=Restricted, 2=Undercroft, 3=Modern)",
            "execute if score #loc_found wl_tmp matches 1 run return 0",
            "execute if score #sx wl_tmp matches 0 if score #sz wl_tmp matches 0 run return 0",
            *_make_supercell_hash_lines(),
            "scoreboard players operation #rsh wl_tmp %= #6 wl_const",
            "execute if score #rsh wl_tmp matches ..-1 run scoreboard players add #rsh wl_tmp 6",
            "execute if score #loc_target wl_tmp matches 1 if score #rsh wl_tmp matches 0..1 run scoreboard players set #loc_found wl_tmp 1",
            "execute if score #loc_target wl_tmp matches 2 if score #rsh wl_tmp matches 2..3 run scoreboard players set #loc_found wl_tmp 1",
            "execute if score #loc_target wl_tmp matches 3 if score #rsh wl_tmp matches 4..5 run scoreboard players set #loc_found wl_tmp 1",
            "execute unless score #loc_found wl_tmp matches 1 run return 0",
            "# Compute exact world block center of the matched wing!",
            "scoreboard players operation #loc_tx wl_tmp = #sx wl_tmp",
            "scoreboard players operation #loc_tx wl_tmp *= #5 wl_const",
            "scoreboard players add #loc_tx wl_tmp 2",
            "scoreboard players operation #loc_tz wl_tmp = #sz wl_tmp",
            "scoreboard players operation #loc_tz wl_tmp *= #5 wl_const",
            "execute if score #loc_target wl_tmp matches 1 run scoreboard players add #loc_tz wl_tmp 1",
            "execute if score #loc_target wl_tmp matches 2 run scoreboard players add #loc_tz wl_tmp 2",
            "execute if score #loc_target wl_tmp matches 3 run scoreboard players add #loc_tz wl_tmp 2",
            "scoreboard players operation #loc_x wl_tmp = #loc_tx wl_tmp",
            "scoreboard players operation #loc_x wl_tmp *= #stride wl_const",
            "scoreboard players add #loc_x wl_tmp 23",
            "scoreboard players operation #loc_z wl_tmp = #loc_tz wl_tmp",
            "scoreboard players operation #loc_z wl_tmp *= #stride wl_const",
            "# Per-zone verified unobstructed landing Z inside the target room (solid floor at y=65, 2-block clearance at y=66..67):",
            "#   Restricted (1): tile(23, 20) -> clear across ALL 5 rooms (rest_{prison,guard,mech,chains}_core + restricted_vault_core)",
            "#   Undercroft (2): tile(23, 15) -> open northern nave of uc_grand_hall_core overlooking central tree",
            "#   Modern     (3): tile(23, 23) -> central white carpet floor of mod_grand_hall_core",
            "execute if score #loc_target wl_tmp matches 1 run scoreboard players add #loc_z wl_tmp 20",
            "execute if score #loc_target wl_tmp matches 2 run scoreboard players add #loc_z wl_tmp 15",
            "execute if score #loc_target wl_tmp matches 3 run scoreboard players add #loc_z wl_tmp 23",
        ],
    )

    spiral_sc = sorted(
        [(ox, oz) for ox in range(-3, 4) for oz in range(-3, 4)],
        key=lambda p: (p[0] * p[0] + p[1] * p[1], abs(p[0]) + abs(p[1]), p[0], p[1]),
    )
    locate_search_lines = [
        "# Compute player's current 5x5 super-cell (#csx, #csz)",
        "execute store result score #px wl_tmp run data get entity @s Pos[0] 1",
        "execute store result score #pz wl_tmp run data get entity @s Pos[2] 1",
        "scoreboard players operation #csx wl_tmp = #px wl_tmp",
        "scoreboard players operation #csz wl_tmp = #pz wl_tmp",
        "scoreboard players operation #csx wl_tmp /= #stride wl_const",
        "scoreboard players operation #csz wl_tmp /= #stride wl_const",
        "scoreboard players operation #csx wl_tmp /= #5 wl_const",
        "scoreboard players operation #csz wl_tmp /= #5 wl_const",
        "scoreboard players set #loc_found wl_tmp 0",
    ]
    for ox, oz in spiral_sc:
        locate_search_lines.append("execute if score #loc_found wl_tmp matches 0 run scoreboard players operation #sx wl_tmp = #csx wl_tmp")
        locate_search_lines.append("execute if score #loc_found wl_tmp matches 0 run scoreboard players operation #sz wl_tmp = #csz wl_tmp")
        if ox > 0:
            locate_search_lines.append(f"execute if score #loc_found wl_tmp matches 0 run scoreboard players add #sx wl_tmp {ox}")
        elif ox < 0:
            locate_search_lines.append(f"execute if score #loc_found wl_tmp matches 0 run scoreboard players remove #sx wl_tmp {-ox}")
        if oz > 0:
            locate_search_lines.append(f"execute if score #loc_found wl_tmp matches 0 run scoreboard players add #sz wl_tmp {oz}")
        elif oz < 0:
            locate_search_lines.append(f"execute if score #loc_found wl_tmp matches 0 run scoreboard players remove #sz wl_tmp {-oz}")
        locate_search_lines.append(f"execute if score #loc_found wl_tmp matches 0 run function {NAMESPACE}:locate/_probe_supercell")
    _write_fn(fn_root / "locate" / "_search_spiral.mcfunction", locate_search_lines)

    _write_fn(
        fn_root / "locate" / "restricted.mcfunction",
        [
            "scoreboard players set #loc_target wl_tmp 1",
            f"function {NAMESPACE}:locate/_search_spiral",
            (
                'execute if score #loc_found wl_tmp matches 1 run tellraw @s ['
                '{"text":"[被放逐者之图书馆] ","color":"gold","bold":true},'
                '{"text":"最近的【禁书区】位于: ","color":"red"},'
                '{"text":"[","color":"green"},{"score":{"name":"#loc_x","objective":"wl_tmp"},"color":"green"},'
                '{"text":", 66, ","color":"green"},{"score":{"name":"#loc_z","objective":"wl_tmp"},"color":"green"},'
                '{"text":"] ","color":"green"},'
                '{"text":"[点击直接传送]","color":"aqua","bold":true,"underlined":true,'
                f'"clickEvent":{{"action":"run_command","value":"/function {NAMESPACE}:locate/tp_last"}},'
                '"hoverEvent":{"action":"show_text","contents":"点击传送到该禁书区中心"}}]'
            ),
            'execute unless score #loc_found wl_tmp matches 1 run tellraw @s {"text":"[被放逐者之图书馆] 附近 7x7 超级网格内未找到禁书区","color":"yellow"}',
        ],
    )

    _write_fn(
        fn_root / "locate" / "undercroft.mcfunction",
        [
            "scoreboard players set #loc_target wl_tmp 2",
            f"function {NAMESPACE}:locate/_search_spiral",
            (
                'execute if score #loc_found wl_tmp matches 1 run tellraw @s ['
                '{"text":"[被放逐者之图书馆] ","color":"gold","bold":true},'
                '{"text":"最近的【被遗忘的旧馆（旧馆中央大厅）】位于: ","color":"dark_green"},'
                '{"text":"[","color":"green"},{"score":{"name":"#loc_x","objective":"wl_tmp"},"color":"green"},'
                '{"text":", 66, ","color":"green"},{"score":{"name":"#loc_z","objective":"wl_tmp"},"color":"green"},'
                '{"text":"] ","color":"green"},'
                '{"text":"[点击直接传送]","color":"aqua","bold":true,"underlined":true,'
                f'"clickEvent":{{"action":"run_command","value":"/function {NAMESPACE}:locate/tp_last"}},'
                '"hoverEvent":{"action":"show_text","contents":"点击传送到该旧馆中央大厅"}}]'
            ),
            'execute unless score #loc_found wl_tmp matches 1 run tellraw @s {"text":"[被放逐者之图书馆] 附近 7x7 超级网格内未找到被遗忘的旧馆","color":"yellow"}',
        ],
    )

    _write_fn(
        fn_root / "locate" / "modern.mcfunction",
        [
            "scoreboard players set #loc_target wl_tmp 3",
            f"function {NAMESPACE}:locate/_search_spiral",
            (
                'execute if score #loc_found wl_tmp matches 1 run tellraw @s ['
                '{"text":"[被放逐者之图书馆] ","color":"gold","bold":true},'
                '{"text":"最近的【纯白翼区 / 现代馆（纯白柱阵大阅览厅）】位于: ","color":"white"},'
                '{"text":"[","color":"aqua"},{"score":{"name":"#loc_x","objective":"wl_tmp"},"color":"aqua"},'
                '{"text":", 66, ","color":"aqua"},{"score":{"name":"#loc_z","objective":"wl_tmp"},"color":"aqua"},'
                '{"text":"] ","color":"aqua"},'
                '{"text":"[点击直接传送]","color":"aqua","bold":true,"underlined":true,'
                f'"clickEvent":{{"action":"run_command","value":"/function {NAMESPACE}:locate/tp_last"}},'
                '"hoverEvent":{"action":"show_text","contents":"点击传送到该现代馆中央大厅"}}]'
            ),
            'execute unless score #loc_found wl_tmp matches 1 run tellraw @s {"text":"[被放逐者之图书馆] 附近 7x7 超级网格内未找到纯白翼区 / 现代馆","color":"yellow"}',
        ],
    )

    tp_last_lines = [
        "# Chunk-independent binary TP in wanderers_library:library to the last located (#loc_x, 66, #loc_z)",
        'execute unless score #loc_found wl_tmp matches 1 run tellraw @s {"text":"[被放逐者之图书馆] 请先运行 locate/undercroft、locate/restricted 或 locate/modern","color":"yellow"}',
        "execute unless score #loc_found wl_tmp matches 1 run return 0",
        "scoreboard players operation #dx wl_tmp = #loc_x wl_tmp",
        "scoreboard players operation #dz wl_tmp = #loc_z wl_tmp",
        "effect give @s minecraft:slow_falling 4 0 true",
        f"execute in {NAMESPACE}:library run tp @s 0.5 {TILE_BASE_Y + 2}.0 0.5",
    ]
    for step in (524288, 262144, 131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1):
        tp_last_lines.append(f"execute if score #dx wl_tmp matches {step}.. in {NAMESPACE}:library at @s run tp @s ~{step} ~ ~")
        tp_last_lines.append(f"execute if score #dx wl_tmp matches {step}.. run scoreboard players remove #dx wl_tmp {step}")
        tp_last_lines.append(f"execute if score #dx wl_tmp matches ..-{step} in {NAMESPACE}:library at @s run tp @s ~-{step} ~ ~")
        tp_last_lines.append(f"execute if score #dx wl_tmp matches ..-{step} run scoreboard players add #dx wl_tmp {step}")
    for step in (524288, 262144, 131072, 65536, 32768, 16384, 8192, 4096, 2048, 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1):
        tp_last_lines.append(f"execute if score #dz wl_tmp matches {step}.. in {NAMESPACE}:library at @s run tp @s ~ ~ ~{step}")
        tp_last_lines.append(f"execute if score #dz wl_tmp matches {step}.. run scoreboard players remove #dz wl_tmp {step}")
        tp_last_lines.append(f"execute if score #dz wl_tmp matches ..-{step} in {NAMESPACE}:library at @s run tp @s ~ ~ ~-{step}")
        tp_last_lines.append(f"execute if score #dz wl_tmp matches ..-{step} run scoreboard players add #dz wl_tmp {step}")
    tp_last_lines.append(f"execute in {NAMESPACE}:library at @s run function {NAMESPACE}:gen/update_around_player")
    _write_fn(fn_root / "locate" / "tp_last.mcfunction", tp_last_lines)

    # -------------------------------------------------------------------------
    # 8. Convenient Creative Test Helper Functions
    # -------------------------------------------------------------------------
    _write_fn(
        fn_root / "debug" / "give_portal_kit.mcfunction",
        [
            "# Give all materials needed to build & ignite a Chiseled-Bookshelf Orange Way Portal in Overworld",
            "give @s minecraft:chiseled_bookshelf 14",
            "give @s minecraft:book 16",
            "give @s minecraft:heart_of_the_sea 1",
            'tellraw @s [{"text":"[门径工具包] ","color":"gold","bold":true},{"text":"用雕纹书架搭 4×5 传送门框架（4个角可选），10格边栏雕纹书架各放至少 1 本书，再往门洞内丢入 1 个海洋之心即可激活！","color":"yellow"}]',
        ],
    )
