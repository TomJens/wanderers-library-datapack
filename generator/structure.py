"""Minecraft 1.20.1 Structure Template Builder with Jigsaw sockets, 4-way rotation,
auto-connection of fences/walls/panes, and strict 1.20.1 block validation.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from .nbt import (
    Byte,
    Compound,
    Double,
    Int,
    List,
    String,
    TAG_COMPOUND,
    TAG_DOUBLE,
    TAG_END,
    TAG_INT,
    TAG_STRING,
    Tag,
    read_nbt,
    unwrap,
    write_nbt,
)

MC_1_20_1_DATA_VERSION = 3465
MC_MAX_STRUCTURE_SIZE = 48

# Strictly verified Minecraft Java Edition 1.20.1 vanilla block IDs allowed by this builder.
VALID_1_20_1_BLOCKS: frozenset[str] = frozenset({
    # Air & Technical
    "minecraft:air",
    "minecraft:cave_air",
    "minecraft:structure_void",
    "minecraft:jigsaw",
    "minecraft:light",
    # Deepslate family
    "minecraft:deepslate",
    "minecraft:cobbled_deepslate",
    "minecraft:cobbled_deepslate_wall",
    "minecraft:polished_deepslate",
    "minecraft:polished_deepslate_stairs",
    "minecraft:polished_deepslate_slab",
    "minecraft:polished_deepslate_wall",
    "minecraft:deepslate_bricks",
    "minecraft:cracked_deepslate_bricks",
    "minecraft:deepslate_brick_stairs",
    "minecraft:deepslate_brick_slab",
    "minecraft:deepslate_brick_wall",
    "minecraft:deepslate_tiles",
    "minecraft:cracked_deepslate_tiles",
    "minecraft:deepslate_tile_stairs",
    "minecraft:deepslate_tile_slab",
    "minecraft:deepslate_tile_wall",
    "minecraft:chiseled_deepslate",
    # Blackstone & Stone accents
    "minecraft:blackstone",
    "minecraft:polished_blackstone",
    "minecraft:polished_blackstone_stairs",
    "minecraft:polished_blackstone_slab",
    "minecraft:polished_blackstone_bricks",
    "minecraft:cracked_polished_blackstone_bricks",
    "minecraft:polished_blackstone_brick_stairs",
    "minecraft:polished_blackstone_brick_slab",
    "minecraft:polished_blackstone_brick_wall",
    "minecraft:chiseled_polished_blackstone",
    "minecraft:gilded_blackstone",
    "minecraft:basalt",
    "minecraft:polished_basalt",
    "minecraft:stone_bricks",
    "minecraft:mossy_stone_bricks",
    "minecraft:cracked_stone_bricks",
    "minecraft:chiseled_stone_bricks",
    "minecraft:stone_brick_stairs",
    "minecraft:stone_brick_slab",
    "minecraft:stone_brick_wall",
    "minecraft:mossy_stone_brick_stairs",
    "minecraft:mossy_stone_brick_slab",
    "minecraft:mossy_stone_brick_wall",
    "minecraft:mossy_cobblestone",
    "minecraft:mossy_cobblestone_wall",
    "minecraft:mud_bricks",
    "minecraft:mud_brick_stairs",
    "minecraft:mud_brick_slab",
    "minecraft:mud_brick_wall",
    "minecraft:packed_mud",
    "minecraft:smooth_stone",
    "minecraft:smooth_stone_slab",
    "minecraft:polished_andesite",
    "minecraft:polished_andesite_stairs",
    "minecraft:polished_andesite_slab",
    "minecraft:calcite",
    "minecraft:smooth_quartz",
    "minecraft:quartz_pillar",
    "minecraft:quartz_stairs",
    "minecraft:quartz_slab",
    "minecraft:chiseled_quartz_block",
    "minecraft:lodestone",
    # Copper & Metals (1.17+ waxed copper variants)
    "minecraft:waxed_copper_block",
    "minecraft:waxed_cut_copper",
    "minecraft:waxed_cut_copper_stairs",
    "minecraft:waxed_cut_copper_slab",
    "minecraft:waxed_exposed_cut_copper",
    "minecraft:waxed_exposed_cut_copper_stairs",
    "minecraft:waxed_exposed_cut_copper_slab",
    "minecraft:waxed_weathered_cut_copper",
    "minecraft:waxed_weathered_cut_copper_stairs",
    "minecraft:waxed_weathered_cut_copper_slab",
    "minecraft:waxed_oxidized_copper",
    "minecraft:waxed_oxidized_cut_copper",
    "minecraft:waxed_oxidized_cut_copper_stairs",
    "minecraft:waxed_oxidized_cut_copper_slab",
    "minecraft:gold_block",
    "minecraft:raw_gold_block",
    "minecraft:iron_block",
    "minecraft:lapis_block",
    "minecraft:redstone_block",
    "minecraft:redstone_lamp",
    "minecraft:piston",
    "minecraft:sticky_piston",
    "minecraft:observer",
    "minecraft:hopper",
    "minecraft:anvil",
    "minecraft:grindstone",
    "minecraft:cauldron",
    "minecraft:iron_trapdoor",
    "minecraft:emerald_block",
    "minecraft:amethyst_block",
    "minecraft:budding_amethyst",
    "minecraft:amethyst_cluster",
    "minecraft:iron_bars",
    "minecraft:chain",
    "minecraft:bell",
    # Wood & Library furniture (1.20.1)
    "minecraft:dark_oak_planks",
    "minecraft:dark_oak_log",
    "minecraft:birch_log",
    "minecraft:birch_leaves",
    "minecraft:stripped_dark_oak_log",
    "minecraft:dark_oak_wood",
    "minecraft:stripped_dark_oak_wood",
    "minecraft:dark_oak_stairs",
    "minecraft:dark_oak_slab",
    "minecraft:dark_oak_fence",
    "minecraft:dark_oak_trapdoor",
    "minecraft:dark_oak_button",
    "minecraft:dark_oak_pressure_plate",
    "minecraft:spruce_planks",
    "minecraft:spruce_log",
    "minecraft:stripped_spruce_log",
    "minecraft:spruce_stairs",
    "minecraft:spruce_slab",
    "minecraft:spruce_fence",
    "minecraft:spruce_trapdoor",
    "minecraft:mangrove_planks",
    "minecraft:mangrove_log",
    "minecraft:stripped_mangrove_log",
    "minecraft:mangrove_wood",
    "minecraft:stripped_mangrove_wood",
    "minecraft:mangrove_stairs",
    "minecraft:mangrove_slab",
    "minecraft:mangrove_fence",
    "minecraft:mangrove_trapdoor",
    "minecraft:mangrove_leaves",
    "minecraft:mangrove_roots",
    "minecraft:muddy_mangrove_roots",
    "minecraft:mangrove_propagule",
    "minecraft:potted_mangrove_propagule",
    "minecraft:mud",
    "minecraft:jungle_planks",
    "minecraft:jungle_log",
    "minecraft:stripped_jungle_log",
    "minecraft:jungle_wood",
    "minecraft:stripped_jungle_wood",
    "minecraft:jungle_stairs",
    "minecraft:jungle_slab",
    "minecraft:jungle_fence",
    "minecraft:jungle_trapdoor",
    "minecraft:jungle_leaves",
    "minecraft:vine",
    "minecraft:glow_lichen",
    "minecraft:brown_mushroom",
    "minecraft:red_mushroom",
    "minecraft:brown_mushroom_block",
    "minecraft:red_mushroom_block",
    "minecraft:mushroom_stem",
    "minecraft:oak_planks",
    "minecraft:oak_stairs",
    "minecraft:oak_slab",
    "minecraft:oak_fence",
    "minecraft:oak_trapdoor",
    "minecraft:birch_trapdoor",
    "minecraft:birch_door",
    "minecraft:crimson_trapdoor",
    "minecraft:bookshelf",
    "minecraft:chiseled_bookshelf",
    "minecraft:lectern",
    "minecraft:enchanting_table",
    "minecraft:cartography_table",
    "minecraft:crafting_table",
    "minecraft:loom",
    "minecraft:stonecutter",
    "minecraft:brewing_stand",
    "minecraft:campfire",
    "minecraft:soul_campfire",
    "minecraft:barrel",
    "minecraft:chest",
    "minecraft:ender_chest",
    "minecraft:ladder",
    # Lighting
    "minecraft:lantern",
    "minecraft:soul_lantern",
    "minecraft:candle",
    "minecraft:white_candle",
    "minecraft:yellow_candle",
    "minecraft:green_candle",
    "minecraft:red_candle",
    "minecraft:ochre_froglight",
    "minecraft:verdant_froglight",
    "minecraft:pearlescent_froglight",
    "minecraft:shroomlight",
    "minecraft:glowstone",
    "minecraft:sea_lantern",
    "minecraft:end_rod",
    "minecraft:obsidian",
    "minecraft:crying_obsidian",
    # Stained Glass, Terracotta, Carpets & Botanical
    "minecraft:green_stained_glass",
    "minecraft:green_stained_glass_pane",
    "minecraft:lime_stained_glass",
    "minecraft:lime_stained_glass_pane",
    "minecraft:cyan_stained_glass",
    "minecraft:cyan_stained_glass_pane",
    "minecraft:yellow_stained_glass",
    "minecraft:yellow_stained_glass_pane",
    "minecraft:black_stained_glass",
    "minecraft:black_stained_glass_pane",
    "minecraft:red_stained_glass",
    "minecraft:red_stained_glass_pane",
    "minecraft:purple_stained_glass",
    "minecraft:purple_stained_glass_pane",
    "minecraft:tinted_glass",
    "minecraft:green_glazed_terracotta",
    "minecraft:cyan_glazed_terracotta",
    "minecraft:yellow_glazed_terracotta",
    "minecraft:green_terracotta",
    "minecraft:cyan_terracotta",
    "minecraft:brown_terracotta",
    "minecraft:green_wool",
    "minecraft:red_wool",
    "minecraft:black_wool",
    "minecraft:brown_wool",
    "minecraft:cyan_wool",
    "minecraft:yellow_wool",
    "minecraft:orange_wool",
    "minecraft:white_wool",
    "minecraft:light_gray_wool",
    "minecraft:white_concrete",
    "minecraft:light_gray_concrete",
    "minecraft:gray_concrete",
    "minecraft:black_concrete",
    "minecraft:quartz_block",
    "minecraft:quartz_bricks",
    "minecraft:smooth_quartz_stairs",
    "minecraft:smooth_quartz_slab",
    "minecraft:snow_block",
    "minecraft:bone_block",
    "minecraft:white_stained_glass",
    "minecraft:white_stained_glass_pane",
    "minecraft:light_gray_stained_glass",
    "minecraft:light_gray_stained_glass_pane",
    "minecraft:glass",
    "minecraft:glass_pane",
    "minecraft:light_gray_carpet",
    # Modern details & signage (1.20.1 vanilla)
    "minecraft:birch_sign",
    "minecraft:birch_wall_sign",
    "minecraft:birch_hanging_sign",
    "minecraft:birch_wall_hanging_sign",
    "minecraft:heavy_weighted_pressure_plate",
    "minecraft:polished_blackstone_pressure_plate",
    "minecraft:polished_blackstone_button",
    "minecraft:potted_lily_of_the_valley",
    "minecraft:potted_white_tulip",
    "minecraft:green_carpet",
    "minecraft:moss_carpet",
    "minecraft:yellow_carpet",
    "minecraft:brown_carpet",
    "minecraft:red_carpet",
    "minecraft:gray_carpet",
    "minecraft:cyan_carpet",
    "minecraft:orange_carpet",
    "minecraft:white_carpet",
    "minecraft:black_carpet",
    "minecraft:moss_block",
    "minecraft:dirt",
    "minecraft:rooted_dirt",
    "minecraft:grass_block",
    "minecraft:podzol",
    "minecraft:mycelium",
    "minecraft:water",
    "minecraft:lily_pad",
    "minecraft:azalea_leaves",
    "minecraft:flowering_azalea_leaves",
    "minecraft:oak_leaves",
    "minecraft:dark_oak_leaves",
    "minecraft:azalea",
    "minecraft:flowering_azalea",
    "minecraft:fern",
    "minecraft:large_fern",
    "minecraft:spore_blossom",
    "minecraft:cave_vines",
    "minecraft:cave_vines_plant",
    "minecraft:bamboo",
    # Mystic Fungal Abyss flora (1.16+ Nether fungi, 100% 1.20.1 vanilla)
    "minecraft:netherrack",
    "minecraft:soul_soil",
    "minecraft:warped_nylium",
    "minecraft:crimson_nylium",
    "minecraft:warped_stem",
    "minecraft:stripped_warped_stem",
    "minecraft:warped_hyphae",
    "minecraft:warped_wart_block",
    "minecraft:warped_planks",
    "minecraft:warped_stairs",
    "minecraft:warped_slab",
    "minecraft:warped_fence",
    "minecraft:crimson_stem",
    "minecraft:stripped_crimson_stem",
    "minecraft:crimson_hyphae",
    "minecraft:nether_wart_block",
    "minecraft:crimson_planks",
    "minecraft:crimson_stairs",
    "minecraft:crimson_slab",
    "minecraft:crimson_fence",
    "minecraft:warped_fungus",
    "minecraft:crimson_fungus",
    "minecraft:warped_roots",
    "minecraft:crimson_roots",
    "minecraft:nether_sprouts",
    "minecraft:twisting_vines",
    "minecraft:twisting_vines_plant",
    "minecraft:weeping_vines",
    "minecraft:weeping_vines_plant",
    "minecraft:flower_pot",
    "minecraft:potted_fern",
    "minecraft:potted_azalea_bush",
    "minecraft:potted_flowering_azalea_bush",
    "minecraft:potted_oak_sapling",
    "minecraft:potted_bamboo",
    "minecraft:decorated_pot",
    # Banners (1.20.1 vanilla)
    "minecraft:white_banner",
    "minecraft:white_wall_banner",
    "minecraft:orange_banner",
    "minecraft:orange_wall_banner",
    "minecraft:magenta_banner",
    "minecraft:magenta_wall_banner",
    "minecraft:light_blue_banner",
    "minecraft:light_blue_wall_banner",
    "minecraft:yellow_banner",
    "minecraft:yellow_wall_banner",
    "minecraft:lime_banner",
    "minecraft:lime_wall_banner",
    "minecraft:pink_banner",
    "minecraft:pink_wall_banner",
    "minecraft:gray_banner",
    "minecraft:gray_wall_banner",
    "minecraft:light_gray_banner",
    "minecraft:light_gray_wall_banner",
    "minecraft:cyan_banner",
    "minecraft:cyan_wall_banner",
    "minecraft:purple_banner",
    "minecraft:purple_wall_banner",
    "minecraft:blue_banner",
    "minecraft:blue_wall_banner",
    "minecraft:brown_banner",
    "minecraft:brown_wall_banner",
    "minecraft:green_banner",
    "minecraft:green_wall_banner",
    "minecraft:red_banner",
    "minecraft:red_wall_banner",
    "minecraft:black_banner",
    "minecraft:black_wall_banner",
})

CW_DIR = {"north": "east", "east": "south", "south": "west", "west": "north"}
DIR_VEC = {
    "north": (0, 0, -1),
    "south": (0, 0, 1),
    "east": (1, 0, 0),
    "west": (-1, 0, 0),
    "up": (0, 1, 0),
    "down": (0, -1, 0),
}
OPPOSITE_DIR = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "up": "down",
    "down": "up",
}

NON_FULL_CONNECT_BLOCKS: frozenset[str] = frozenset({
    "minecraft:air",
    "minecraft:cave_air",
    "minecraft:structure_void",
    "minecraft:light",
    "minecraft:lantern",
    "minecraft:soul_lantern",
    "minecraft:chain",
    "minecraft:candle",
    "minecraft:white_candle",
    "minecraft:yellow_candle",
    "minecraft:green_candle",
    "minecraft:end_rod",
    "minecraft:ladder",
    "minecraft:birch_door",
    "minecraft:lectern",
    "minecraft:enchanting_table",
    "minecraft:bell",
    "minecraft:flower_pot",
    "minecraft:potted_fern",
    "minecraft:potted_azalea_bush",
    "minecraft:potted_flowering_azalea_bush",
    "minecraft:potted_oak_sapling",
    "minecraft:potted_bamboo",
    "minecraft:potted_mangrove_propagule",
    "minecraft:mangrove_propagule",
    "minecraft:vine",
    "minecraft:glow_lichen",
    "minecraft:brown_mushroom",
    "minecraft:red_mushroom",
    "minecraft:decorated_pot",
    "minecraft:chest",
    "minecraft:ender_chest",
    "minecraft:dark_oak_button",
    "minecraft:dark_oak_pressure_plate",
    "minecraft:heavy_weighted_pressure_plate",
    "minecraft:polished_blackstone_pressure_plate",
    "minecraft:polished_blackstone_button",
    "minecraft:potted_lily_of_the_valley",
    "minecraft:potted_white_tulip",
    "minecraft:red_candle",
    "minecraft:brewing_stand",
    "minecraft:stonecutter",
    "minecraft:anvil",
    "minecraft:grindstone",
    "minecraft:campfire",
    "minecraft:soul_campfire",
    "minecraft:hopper",
    "minecraft:water",
    "minecraft:lily_pad",
    "minecraft:azalea",
    "minecraft:flowering_azalea",
    "minecraft:fern",
    "minecraft:large_fern",
    "minecraft:spore_blossom",
    "minecraft:cave_vines",
    "minecraft:cave_vines_plant",
    "minecraft:bamboo",
    "minecraft:warped_fungus",
    "minecraft:crimson_fungus",
    "minecraft:warped_roots",
    "minecraft:crimson_roots",
    "minecraft:nether_sprouts",
    "minecraft:twisting_vines",
    "minecraft:twisting_vines_plant",
    "minecraft:weeping_vines",
    "minecraft:weeping_vines_plant",
    "minecraft:amethyst_cluster",
})


def rotate_dir_cw(direction: str, steps: int) -> str:
    d = direction
    for _ in range(steps % 4):
        d = CW_DIR.get(d, d)
    return d


def rotate_props_cw(props: dict[str, str], steps: int) -> dict[str, str]:
    steps = steps % 4
    if steps == 0 or not props:
        return dict(props)
    out = dict(props)
    if "facing" in out and out["facing"] in CW_DIR:
        out["facing"] = rotate_dir_cw(out["facing"], steps)
    if "rotation" in out and out["rotation"].isdigit():
        out["rotation"] = str((int(out["rotation"]) + 4 * steps) % 16)
    if "axis" in out and out["axis"] in ("x", "z") and (steps % 2 == 1):
        out["axis"] = "z" if out["axis"] == "x" else "x"
    if "orientation" in out:
        parts = out["orientation"].split("_", 1)
        if len(parts) == 2:
            front, top = parts
            front = rotate_dir_cw(front, steps) if front in CW_DIR else front
            top = rotate_dir_cw(top, steps) if top in CW_DIR else top
            out["orientation"] = f"{front}_{top}"
    if any(k in props for k in ("north", "east", "south", "west")):
        for d in ("north", "east", "south", "west"):
            out.pop(d, None)
        for d in ("north", "east", "south", "west"):
            if d in props:
                out[rotate_dir_cw(d, steps)] = props[d]
    return out


def _is_full_solid_for_connect(name: str, props: dict[str, str]) -> bool:
    if name in NON_FULL_CONNECT_BLOCKS or name.startswith("minecraft:potted_"):
        return False
    if name.endswith(("_sign", "_hanging_sign", "_pressure_plate", "_button")):
        return False
    if name.endswith(("_carpet", "_trapdoor", "_slab", "_stairs", "_fence", "_wall", "_pane", "_banner", "_wall_banner", "_leaves")):
        if name.endswith("_slab") and props.get("type") == "double":
            return True
        return False
    if name in ("minecraft:iron_bars", "minecraft:jigsaw"):
        return False
    return True


def make_written_book_nbt(title: str, author: str, pages: list[str]) -> Tag:
    """Create a 1.20.1 minecraft:lectern block entity NBT holding a readable written_book."""
    page_tags = [
        String(json.dumps({"text": page}, ensure_ascii=True))
        for page in pages
    ]
    return Compound({
        "id": String("minecraft:lectern"),
        "Book": Compound({
            "id": String("minecraft:written_book"),
            "Count": Byte(1),
            "tag": Compound({
                "title": String(title),
                "author": String(author),
                "resolved": Byte(1),
                "pages": List(TAG_STRING, page_tags),
            }),
        }),
        "Page": Int(0),
    })


def _dishu_sign_messages(lines: list[str | list[dict]] | None, color: str) -> list[Tag]:
    padded: list[str | list[dict]] = list(lines or [])
    padded = padded[:4]
    while len(padded) < 4:
        padded.append("")
    out: list[Tag] = []
    for line in padded:
        if isinstance(line, list):
            payload: dict[str, Any] = {"text": "", "extra": line}
        else:
            payload = {"text": str(line), "font": "wanderers_library:dishu", "color": color}
        out.append(String(json.dumps(payload, ensure_ascii=True)))
    return out


def make_dishu_sign_nbt(
    front_lines: list[str | list[dict]],
    back_lines: list[str | list[dict]] | None = None,
    *,
    hanging: bool = False,
    color: str = "black",
    glowing: bool = False,
) -> Tag:
    """Create a 1.20.1 sign (or hanging sign) block entity NBT with Dishu-font messages."""
    front = Compound({
        "has_glowing_text": Byte(1 if glowing else 0),
        "color": String(color),
        "messages": List(TAG_STRING, _dishu_sign_messages(front_lines, color)),
    })
    back = Compound({
        "has_glowing_text": Byte(1 if glowing else 0),
        "color": String(color),
        "messages": List(TAG_STRING, _dishu_sign_messages(back_lines, color)),
    })
    return Compound({
        "id": String("minecraft:hanging_sign" if hanging else "minecraft:sign"),
        "is_waxed": Byte(1),
        "front_text": front,
        "back_text": back,
    })


def make_banner_nbt(patterns: list[tuple[int, str]]) -> Tag:
    """Create a valid 1.20.1 banner block entity NBT with the given patterns."""
    return Compound({
        "id": String("minecraft:banner"),
        "Patterns": List(
            TAG_COMPOUND,
            [Compound({"Color": Int(c), "Pattern": String(p)}) for c, p in patterns],
        ),
    })


PAINTING_SIZE_DIMS: dict[str, tuple[int, int]] = {
    "1x1": (1, 1),
    "2x1": (2, 1),
    "1x2": (1, 2),
    "2x2": (2, 2),
}


def make_painting_slot_marker_nbt(facing: int, size_class: str) -> Tag:
    """Create a marker entity NBT for a runtime 1.20.1 painting slot (0=S, 1=W, 2=N, 3=E)."""
    if facing not in (0, 1, 2, 3):
        raise ValueError(f"Invalid painting facing {facing}; expected 0, 1, 2, or 3")
    if size_class not in PAINTING_SIZE_DIMS:
        raise ValueError(f"Invalid painting size_class '{size_class}'; expected one of {sorted(PAINTING_SIZE_DIMS)}")
    return Compound({
        "id": String("minecraft:marker"),
        "Tags": List(
            TAG_STRING,
            [String("wl_painting_slot"), String(f"wl_pf_{facing}"), String(f"wl_ps_{size_class}")],
        ),
    })


def _rotate_entity_nbt_cw(nbt: Tag, steps: int) -> Tag:
    """Rotate directional entity NBT fields clockwise by `steps` quarter turns."""
    rot = steps % 4
    if rot == 0 or not isinstance(nbt.value, dict):
        return nbt
    cloned = copy.deepcopy(nbt)
    fields: dict[str, Tag] = dict(cloned.value)
    ent_id_tag = fields.get("id")
    ent_id = str(ent_id_tag.value) if ent_id_tag is not None else ""
    if ent_id == "minecraft:marker" and "Tags" in fields:
        tags_tag = fields["Tags"]
        if isinstance(tags_tag.value, tuple) and len(tags_tag.value) == 2:
            elem_type, items = tags_tag.value
            new_items: list[Tag] = []
            changed = False
            for item in items:
                val = str(item.value)
                if len(val) == 7 and val.startswith("wl_pf_") and val[6] in "0123":
                    new_items.append(String(f"wl_pf_{(int(val[6]) + rot) % 4}"))
                    changed = True
                else:
                    new_items.append(item)
            if changed:
                fields["Tags"] = List(elem_type, new_items)
                return Compound(fields)
    elif ent_id == "minecraft:painting" and "facing" in fields:
        facing_val = int(fields["facing"].value)
        fields["facing"] = Byte((facing_val + rot) % 4)
        return Compound(fields)
    return cloned


@dataclass(frozen=True)
class BlockEntry:
    name: str
    props: tuple[tuple[str, str], ...]
    nbt: Tag | None = None

    def props_dict(self) -> dict[str, str]:
        return dict(self.props)


@dataclass(frozen=True)
class JigsawSocket:
    pos: tuple[int, int, int]
    orientation: str
    name: str
    target: str
    pool: str
    final_state: str
    joint: str


class StructureBuilder:
    """3D voxel builder targeting Minecraft Java Edition 1.20.1 .nbt structures."""

    def __init__(self, sx: int, sy: int, sz: int, name: str = "unnamed") -> None:
        if not (1 <= sx <= MC_MAX_STRUCTURE_SIZE and 1 <= sy <= MC_MAX_STRUCTURE_SIZE and 1 <= sz <= MC_MAX_STRUCTURE_SIZE):
            raise ValueError(
                f"Structure '{name}' size {(sx, sy, sz)} exceeds vanilla Structure Block max ({MC_MAX_STRUCTURE_SIZE})"
            )
        self.sx = sx
        self.sy = sy
        self.sz = sz
        self.name = name
        self._blocks: dict[tuple[int, int, int], BlockEntry] = {}
        self.sockets: list[JigsawSocket] = []
        self.entities: list[dict[str, Any]] = []

    def add_entity(self, x: float, y: float, z: float, block_pos: tuple[int, int, int], entity_nbt: Tag) -> None:
        """Embed an entity (e.g. minecraft:marker) inside this .nbt template."""
        self.entities.append({
            "pos": (float(x), float(y), float(z)),
            "blockPos": tuple(int(c) for c in block_pos),
            "nbt": entity_nbt,
        })

    def paste_from(
        self,
        other: "StructureBuilder",
        ox: int,
        oy: int,
        oz: int,
        *,
        rot_cw: int = 0,
        replace_jigsaw_with: str | None = "minecraft:air",
        copy_entities: bool = True,
        strict: bool = True,
    ) -> None:
        """Stamp another StructureBuilder into this canvas at (ox, oy, oz) with optional 90-deg CW rotation."""
        steps = rot_cw % 4
        sx, sy, sz = other.sx, other.sy, other.sz
        for (bx, by, bz), entry in other._blocks.items():
            rx, rz = bx, bz
            cur_sx, cur_sz = sx, sz
            for _ in range(steps):
                rx, rz = cur_sz - 1 - rz, rx
                cur_sx, cur_sz = cur_sz, cur_sx
            tx, ty, tz = ox + rx, oy + by, oz + rz
            if not self.in_bounds(tx, ty, tz):
                if strict:
                    raise IndexError(
                        f"paste_from('{other.name}' -> '{self.name}') pos {(tx, ty, tz)} out of bounds {(self.sx, self.sy, self.sz)}"
                    )
                continue
            if entry.name == "minecraft:jigsaw":
                if replace_jigsaw_with is not None:
                    self.set_block(tx, ty, tz, replace_jigsaw_with)
                elif entry.nbt is not None:
                    rprops = rotate_props_cw(entry.props_dict(), steps)
                    nv = unwrap(entry.nbt)
                    self.set_jigsaw(
                        tx,
                        ty,
                        tz,
                        rprops.get("orientation", "north_up"),
                        name=str(nv.get("name", "")),
                        target=str(nv.get("target", "")),
                        pool=str(nv.get("pool", "minecraft:empty")),
                        final_state=str(nv.get("final_state", "minecraft:air")),
                        joint=str(nv.get("joint", "aligned")),
                    )
                else:
                    rprops = rotate_props_cw(entry.props_dict(), steps)
                    self.set_block(tx, ty, tz, entry.name, rprops, nbt=entry.nbt)
            else:
                rprops = rotate_props_cw(entry.props_dict(), steps)
                self.set_block(tx, ty, tz, entry.name, rprops, nbt=entry.nbt)
        if copy_entities:
            for ent in other.entities:
                ex, ey, ez = ent["pos"]
                bpx, bpy, bpz = ent["blockPos"]
                cur_sx, cur_sz = sx, sz
                for _ in range(steps):
                    ex, ez = cur_sz - ez, ex
                    bpx, bpz = cur_sz - 1 - bpz, bpx
                    cur_sx, cur_sz = cur_sz, cur_sx
                self.add_entity(
                    ox + ex,
                    oy + ey,
                    oz + ez,
                    (ox + bpx, oy + bpy, oz + bpz),
                    _rotate_entity_nbt_cw(ent["nbt"], steps),
                )

    def iter_blocks(self) -> Iterator[tuple[tuple[int, int, int], BlockEntry]]:
        """Yield `(pos, BlockEntry)` pairs without exposing internal storage directly."""
        return iter(self._blocks.items())

    def set_block_nbt(self, pos: tuple[int, int, int], nbt: Tag | None) -> None:
        """Update the NBT compound attached to an existing block at `pos`."""
        entry = self._blocks.get(pos)
        if entry is None:
            raise KeyError(f"No block at {pos} in '{self.name}'")
        self._blocks[pos] = BlockEntry(entry.name, entry.props, nbt)

    def swap_block_preserving_props(self, x: int, y: int, z: int, new_block: str) -> None:
        """Replace the block ID at `(x, y, z)` while keeping existing blockstate properties intact."""
        cell = self._blocks.get((x, y, z))
        props = dict(cell.props) if (cell is not None and cell.props) else None
        self.set_block(x, y, z, new_block, props)

    def rotated_copy(
        self,
        rot_cw: int,
        name: str,
        *,
        replace_jigsaw_with: str | None = "minecraft:air",
        copy_entities: bool = True,
    ) -> "StructureBuilder":
        """Create a cleanly pre-rotated StructureBuilder copy with auto-connected fences/panes/walls."""
        out_sx, out_sz = (self.sz, self.sx) if (rot_cw % 2 == 1) else (self.sx, self.sz)
        dst = StructureBuilder(out_sx, self.sy, out_sz, name=name)
        dst.paste_from(
            self,
            0,
            0,
            0,
            rot_cw=rot_cw,
            replace_jigsaw_with=replace_jigsaw_with,
            copy_entities=copy_entities,
        )
        dst.auto_connect()
        return dst

    def in_bounds(self, x: int, y: int, z: int) -> bool:
        return 0 <= x < self.sx and 0 <= y < self.sy and 0 <= z < self.sz

    def set_block(
        self,
        x: int,
        y: int,
        z: int,
        block: str,
        props: dict[str, str] | None = None,
        nbt: Tag | None = None,
        *,
        overwrite: bool = True,
    ) -> None:
        if not self.in_bounds(x, y, z):
            raise IndexError(f"Block pos {(x, y, z)} out of bounds for {(self.sx, self.sy, self.sz)} in '{self.name}'")
        if block not in VALID_1_20_1_BLOCKS:
            raise ValueError(f"Block '{block}' is not in the verified 1.20.1 block whitelist!")
        if not overwrite and (x, y, z) in self._blocks:
            return
        norm_props = tuple(sorted((str(k), str(v)) for k, v in (props or {}).items()))
        self._blocks[(x, y, z)] = BlockEntry(block, norm_props, nbt)

    def clear_block(self, x: int, y: int, z: int) -> None:
        """Remove block entry (leaves world block untouched like structure_void)."""
        self._blocks.pop((x, y, z), None)

    def get_block(self, x: int, y: int, z: int) -> BlockEntry | None:
        return self._blocks.get((x, y, z))

    def fill(
        self,
        x1: int,
        y1: int,
        z1: int,
        x2: int,
        y2: int,
        z2: int,
        block: str,
        props: dict[str, str] | None = None,
        *,
        overwrite: bool = True,
    ) -> None:
        xa, xb = min(x1, x2), max(x1, x2)
        ya, yb = min(y1, y2), max(y1, y2)
        za, zb = min(z1, z2), max(z1, z2)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                for z in range(za, zb + 1):
                    self.set_block(x, y, z, block, props, overwrite=overwrite)

    def set_rot4(
        self,
        cx: int,
        cz: int,
        dx: int,
        y: int,
        dz: int,
        block: str,
        props: dict[str, str] | None = None,
        nbt: Tag | None = None,
        *,
        overwrite: bool = True,
    ) -> None:
        """Place a block at all 4 rotational symmetries around (cx, cz), rotating directional properties."""
        base_props = dict(props or {})
        offsets = [
            (dx, dz),
            (-dz, dx),
            (-dx, -dz),
            (dz, -dx),
        ]
        seen: set[tuple[int, int]] = set()
        for step, (ox, oz) in enumerate(offsets):
            rx, rz = cx + ox, cz + oz
            if (rx, rz) in seen:
                continue
            seen.add((rx, rz))
            rprops = rotate_props_cw(base_props, step)
            self.set_block(rx, y, rz, block, rprops, nbt=nbt, overwrite=overwrite)

    def set_jigsaw(
        self,
        x: int,
        y: int,
        z: int,
        orientation: str,
        *,
        name: str,
        target: str,
        pool: str,
        final_state: str = "minecraft:air",
        joint: str = "aligned",
    ) -> None:
        """Place a Minecraft 1.20.1 Jigsaw block and record its socket metadata."""
        if joint not in ("aligned", "rollable"):
            raise ValueError(f"Invalid jigsaw joint: {joint}")
        jigsaw_nbt = Compound({
            "id": String("minecraft:jigsaw"),
            "name": String(name),
            "target": String(target),
            "pool": String(pool),
            "final_state": String(final_state),
            "joint": String(joint),
        })
        self.set_block(x, y, z, "minecraft:jigsaw", {"orientation": orientation}, nbt=jigsaw_nbt)
        self.sockets.append(
            JigsawSocket(
                pos=(x, y, z),
                orientation=orientation,
                name=name,
                target=target,
                pool=pool,
                final_state=final_state,
                joint=joint,
            )
        )

    def auto_connect(self) -> None:
        """Compute accurate blockstate connections for fences, glass panes, iron bars, and walls.

        Minecraft Structure Templates do not trigger neighbor updates on load, so setting
        exact connection states in the .nbt prevents disconnected fences, panes, and walls.
        """
        snapshot = dict(self._blocks)
        horiz_dirs = ("north", "south", "east", "west")

        for (x, y, z), entry in snapshot.items():
            name = entry.name
            props = entry.props_dict()
            is_fence = name.endswith("_fence")
            is_pane_or_bars = name.endswith("_stained_glass_pane") or name in ("minecraft:iron_bars", "minecraft:glass_pane")
            is_wall = name.endswith("_wall")
            if not (is_fence or is_pane_or_bars or is_wall):
                continue

            if is_wall:
                above = snapshot.get((x, y + 1, z))
                above_solid = above is not None and (
                    above.name.endswith("_wall") or _is_full_solid_for_connect(above.name, above.props_dict())
                )
                conn_dirs: list[str] = []
                for d in horiz_dirs:
                    vx, vy, vz = DIR_VEC[d]
                    nb = snapshot.get((x + vx, y + vy, z + vz))
                    if nb is not None and (nb.name.endswith("_wall") or _is_full_solid_for_connect(nb.name, nb.props_dict())):
                        props[d] = "tall" if above_solid else "low"
                        conn_dirs.append(d)
                    else:
                        props[d] = "none"
                straight_ns = set(conn_dirs) == {"north", "south"}
                straight_ew = set(conn_dirs) == {"east", "west"}
                has_post_above = above is not None and (
                    above.name.endswith("_wall")
                    or above.name in ("minecraft:lantern", "minecraft:soul_lantern", "minecraft:end_rod")
                )
                props["up"] = "true" if (has_post_above or not (straight_ns or straight_ew)) else "false"
            else:
                for d in horiz_dirs:
                    vx, vy, vz = DIR_VEC[d]
                    nb = snapshot.get((x + vx, y + vy, z + vz))
                    connected = False
                    if nb is not None:
                        if is_fence:
                            connected = nb.name.endswith("_fence") or _is_full_solid_for_connect(nb.name, nb.props_dict())
                        else:
                            connected = (
                                nb.name.endswith(("_stained_glass_pane", "_stained_glass", "_wall"))
                                or nb.name in (
                                    "minecraft:iron_bars",
                                    "minecraft:tinted_glass",
                                    "minecraft:glass",
                                    "minecraft:glass_pane",
                                )
                                or _is_full_solid_for_connect(nb.name, nb.props_dict())
                            )
                    props[d] = "true" if connected else "false"

            props.setdefault("waterlogged", "false")
            self.set_block(x, y, z, name, props, nbt=entry.nbt)

    def to_nbt(self) -> Tag:
        """Serialize structure into a valid Minecraft 1.20.1 Structure Template NBT Compound."""
        palette_index: dict[tuple[str, tuple[tuple[str, str], ...]], int] = {}
        palette_tags: list[Tag] = []
        block_tags: list[Tag] = []

        for (x, y, z) in sorted(self._blocks.keys(), key=lambda p: (p[1], p[2], p[0])):
            entry = self._blocks[(x, y, z)]
            key = (entry.name, entry.props)
            idx = palette_index.get(key)
            if idx is None:
                idx = len(palette_tags)
                palette_index[key] = idx
                p_fields: dict[str, Tag] = {"Name": String(entry.name)}
                if entry.props:
                    p_fields["Properties"] = Compound({k: String(v) for k, v in entry.props})
                palette_tags.append(Compound(p_fields))

            b_fields: dict[str, Tag] = {
                "pos": List(TAG_INT, [Int(x), Int(y), Int(z)]),
                "state": Int(idx),
            }
            if entry.nbt is not None:
                b_fields["nbt"] = entry.nbt
            block_tags.append(Compound(b_fields))

        entity_tags: list[Tag] = []
        for ent in self.entities:
            ex, ey, ez = ent["pos"]
            bpx, bpy, bpz = ent["blockPos"]
            entity_tags.append(Compound({
                "pos": List(TAG_DOUBLE, [Double(ex), Double(ey), Double(ez)]),
                "blockPos": List(TAG_INT, [Int(bpx), Int(bpy), Int(bpz)]),
                "nbt": ent["nbt"],
            }))

        return Compound({
            "DataVersion": Int(MC_1_20_1_DATA_VERSION),
            "size": List(TAG_INT, [Int(self.sx), Int(self.sy), Int(self.sz)]),
            "palette": List(TAG_COMPOUND, palette_tags),
            "blocks": List(TAG_COMPOUND, block_tags),
            "entities": List(TAG_COMPOUND, entity_tags) if entity_tags else List(TAG_END, []),
        })

    def save(self, path: str | Path) -> None:
        write_nbt(path, self.to_nbt(), root_name="", compress=True)

    @classmethod
    def from_nbt(cls, path: str | Path, name: str = "structure") -> "StructureBuilder":
        """Load a Minecraft 1.20.1 .nbt Structure Template into a StructureBuilder."""
        _, root = read_nbt(path)
        data = unwrap(root)
        sx, sy, sz = (int(v) for v in data["size"])
        sb = cls(sx, sy, sz, name=name)

        palette: list[tuple[str, dict[str, str]]] = []
        for entry in data["palette"]:
            bname = str(entry["Name"])
            props = {str(k): str(v) for k, v in entry.get("Properties", {}).items()}
            palette.append((bname, props))

        raw_blocks = root.value["blocks"].value[1]
        for blk_dict, blk_tag in zip(data["blocks"], raw_blocks):
            bx, by, bz = (int(v) for v in blk_dict["pos"])
            bname, props = palette[int(blk_dict["state"])]
            bnbt = blk_tag.value.get("nbt")
            if bname == "minecraft:jigsaw" and bnbt is not None:
                nv = blk_dict.get("nbt", {})
                sb.set_jigsaw(
                    bx,
                    by,
                    bz,
                    props.get("orientation", "north_up"),
                    name=str(nv.get("name", "")),
                    target=str(nv.get("target", "")),
                    pool=str(nv.get("pool", "minecraft:empty")),
                    final_state=str(nv.get("final_state", "minecraft:air")),
                    joint=str(nv.get("joint", "aligned")),
                )
            else:
                sb.set_block(bx, by, bz, bname, props or None, nbt=bnbt)

        raw_entities = root.value["entities"].value[1] if "entities" in root.value else []
        for ent_dict, ent_tag in zip(data.get("entities", []), raw_entities):
            epos = [float(v) for v in ent_dict["pos"]]
            ebpos = [int(v) for v in ent_dict["blockPos"]]
            sb.entities.append({
                "pos": (epos[0], epos[1], epos[2]),
                "blockPos": (ebpos[0], ebpos[1], ebpos[2]),
                "nbt": ent_tag.value["nbt"],
            })
        return sb

    def export_compact_json(self) -> dict[str, Any]:
        """Export lightweight palette+voxel structure for offline HTML 3D/slice preview."""
        palette: list[str] = []
        pal_idx: dict[str, int] = {}
        voxels: list[list[int]] = []
        for (x, y, z), entry in self._blocks.items():
            if entry.name in ("minecraft:air", "minecraft:cave_air", "minecraft:structure_void"):
                continue
            idx = pal_idx.get(entry.name)
            if idx is None:
                idx = len(palette)
                pal_idx[entry.name] = idx
                palette.append(entry.name)
            voxels.append([x, y, z, idx])
        return {
            "name": self.name,
            "size": [self.sx, self.sy, self.sz],
            "palette": palette,
            "voxels": voxels,
            "sockets": [
                {
                    "pos": list(s.pos),
                    "orientation": s.orientation,
                    "name": s.name,
                    "target": s.target,
                    "pool": s.pool,
                    "final_state": s.final_state,
                    "joint": s.joint,
                }
                for s in self.sockets
            ],
        }
