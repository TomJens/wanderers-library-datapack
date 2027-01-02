"""Minecraft 1.20.1 Datapack exporter (pack_format 15, DataVersion 3465)."""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

from .books import (
    apply_books_to_structures,
    export_book_loot_tables,
    prepare_books_config,
    write_books_json,
)
from .nbt import Compound, String
from .dimension_pack import export_dimension_and_portal_system
from .modules.arch_caps import (
    POOL_GALLERY_CAPS,
    POOL_GROUND_CAPS,
    build_gallery_arch_alcove_cap,
    build_ground_arch_bookshelf_cap,
    build_ground_arch_window_cap,
)
from .modules.corridors import (
    build_gallery_corner_corridor,
    build_gallery_crossroad_corridor,
    build_gallery_hub_bridge,
    build_gallery_straight_corridor,
    build_ground_corner_corridor,
    build_ground_crossroad_corridor,
    build_ground_hub_bridge,
    build_ground_hub_link,
    build_ground_portal_hall,
    build_ground_reading_corridor,
    build_ground_straight_corridor,
    build_ground_tjunction_corridor,
)
from .modules.courtyards import build_all_courtyards
from .modules.courtyard_rooms import build_all_courtyard_rooms
from .modules.grand_reading_room import build_grand_reading_room
from .modules.librarians_outpost import build_all_outpost_parts
from .modules.macro_tiles import build_all_macro_tiles
from .modules.maze_tiles import build_all_maze_and_room_parts
from .modules.medium_hubs import (
    build_escher_inverted_vault,
    build_reading_atrium,
    build_spiral_stair_atrium,
    build_suspension_bridge_chasm,
)
from .modules.normal_hubs_extra import (
    build_bookshop_salon,
    build_cartography_orrery,
    build_library_reception,
    build_scriptorium_bindery,
    build_tea_room_lounge,
)
from .modules.restricted_archives import build_all_restricted_archives
from .modules.undercroft import build_all_undercroft
from .modules.modern_wing import build_all_modern_wing
from .structure import StructureBuilder

NAMESPACE = "wanderers_library"
PACK_FORMAT_1_20_1 = 15
REPO_ROOT = Path(__file__).resolve().parent.parent
OVERRIDES_DIR = REPO_ROOT / "overrides" / "structures"
LOOT_TABLES_SRC_DIR = REPO_ROOT / "overrides" / "loot_tables"

# Maps source hub/hall templates to their Jigsaw-stripped macro-grid room core & threshold carpet.
_DERIVED_ROOM_CORES: dict[str, tuple[str, str]] = {
    "hall/grand_reading_room_secondary": ("rooms/grand_hall_core", "minecraft:green_carpet"),
    "hall/librarians_outpost": ("rooms/outpost_hall_core", "minecraft:green_carpet"),
    "hubs/spiral_stair_atrium": ("rooms/spiral_hub_core", "minecraft:green_carpet"),
    "hubs/suspension_bridge_chasm": ("rooms/bridge_hub_core", "minecraft:green_carpet"),
    "hubs/escher_inverted_vault": ("rooms/escher_hub_core", "minecraft:green_carpet"),
    "hubs/reading_atrium": ("rooms/reading_hub_core", "minecraft:green_carpet"),
    "hubs/library_reception": ("rooms/reception_hub_core", "minecraft:green_carpet"),
    "hubs/scriptorium_bindery": ("rooms/scriptorium_hub_core", "minecraft:green_carpet"),
    "hubs/cartography_orrery": ("rooms/orrery_hub_core", "minecraft:green_carpet"),
    "hubs/tea_room_lounge": ("rooms/tea_hub_core", "minecraft:green_carpet"),
    "hubs/bookshop_salon": ("rooms/salon_hub_core", "minecraft:green_carpet"),
    "restricted/prison_containment": ("rooms/rest_prison_core", "minecraft:red_carpet"),
    "restricted/guard_quarters": ("rooms/rest_guard_core", "minecraft:red_carpet"),
    "restricted/mechanism_chamber": ("rooms/rest_mech_core", "minecraft:red_carpet"),
    "restricted/chains_iron_storage": ("rooms/rest_chains_core", "minecraft:red_carpet"),
    "hall/undercroft_grand_hall": ("rooms/uc_grand_hall_core", "minecraft:moss_carpet"),
    "undercroft/flooded_stacks": ("rooms/uc_flooded_core", "minecraft:moss_carpet"),
    "undercroft/collapsed_ruin_atrium": ("rooms/uc_ruin_core", "minecraft:moss_carpet"),
    "undercroft/rotting_root_nursery": ("rooms/uc_nursery_core", "minecraft:moss_carpet"),
    "undercroft/forgotten_archive_vault": ("rooms/uc_vault_core", "minecraft:moss_carpet"),
    "undercroft/sunken_reading_hall": ("rooms/uc_sunken_core", "minecraft:moss_carpet"),
    "hall/modern_grand_hall": ("rooms/mod_grand_hall_core", "minecraft:white_carpet"),
    "modern/silent_study_pods": ("rooms/mod_pods_core", "minecraft:white_carpet"),
    "modern/catalog_terminal_hall": ("rooms/mod_terminal_core", "minecraft:white_carpet"),
    "modern/stepped_lecture_hall": ("rooms/mod_lecture_core", "minecraft:white_carpet"),
    "modern/dishu_iconography_gallery": ("rooms/mod_gallery_core", "minecraft:white_carpet"),
}


def _apply_structure_overrides(out: dict[str, StructureBuilder]) -> None:
    """Apply hand-edited .nbt overrides from `overrides/structures/` and sync derived `rooms/*` cores."""
    if not OVERRIDES_DIR.exists():
        return
    direct_keys: set[str] = set()
    for nbt_path in sorted(OVERRIDES_DIR.rglob("*.nbt")):
        rel = nbt_path.relative_to(OVERRIDES_DIR).as_posix()[:-4]
        out[rel] = StructureBuilder.from_nbt(nbt_path, name=rel)
        direct_keys.add(rel)

    for src_key, (room_key, carpet) in _DERIVED_ROOM_CORES.items():
        if src_key in direct_keys and room_key not in direct_keys:
            src = out[src_key]
            dst = StructureBuilder(src.sx, src.sy, src.sz, name=room_key)
            dst.paste_from(src, 0, 0, 0, rot_cw=0, replace_jigsaw_with=carpet)
            out[room_key] = dst

    if "hubs/escher_inverted_vault" in direct_keys and "tiles/escher_hub_tile" not in direct_keys:
        from .modules.macro_tiles import build_medium_hub_tile
        out["tiles/escher_hub_tile"] = build_medium_hub_tile(
            "tiles/escher_hub_tile", out["hubs/escher_inverted_vault"], seed=7103
        )


def _resolve_container_loot_table(struct_key: str, block_name: str) -> str:
    """Choose the zone-appropriate 1.20.1 loot table for a chest or barrel."""
    if struct_key.startswith(("restricted/", "rooms/rest_", "rooms/restricted_")):
        return f"{NAMESPACE}:chests/restricted_chest"
    if struct_key.startswith(("undercroft/", "hall/undercroft_", "rooms/uc_", "rooms/undercroft_")):
        return f"{NAMESPACE}:chests/undercroft_chest"
    if struct_key.startswith(("modern/", "hall/modern_", "rooms/mod_")):
        if block_name == "minecraft:chest":
            return f"{NAMESPACE}:chests/modern_chest"
        return f"{NAMESPACE}:chests/stacks_barrel"
    if struct_key in ("hall/librarians_outpost", "rooms/outpost_hall_core"):
        if block_name == "minecraft:chest":
            return f"{NAMESPACE}:chests/outpost_chest"
        return f"{NAMESPACE}:chests/stacks_barrel"
    if block_name == "minecraft:chest":
        return f"{NAMESPACE}:chests/normal_chest"
    return f"{NAMESPACE}:chests/stacks_barrel"


def _apply_container_loot_tables(out: dict[str, StructureBuilder]) -> None:
    """Enforce clean zone-routed 1.20.1 LootTable NBT on every chest & barrel without fixed Items or LootTableSeed."""
    for rel_key, sb in out.items():
        for pos, entry in list(sb.iter_blocks()):
            if entry.name not in ("minecraft:chest", "minecraft:barrel"):
                continue
            table_id = _resolve_container_loot_table(rel_key, entry.name)
            loot_nbt = Compound({
                "id": String(entry.name),
                "LootTable": String(table_id),
            })
            sb.set_block_nbt(pos, loot_nbt)


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _single_element(location: str, weight: int = 1) -> dict:
    return {
        "weight": weight,
        "element": {
            "element_type": "minecraft:single_pool_element",
            "location": location,
            "projection": "rigid",
            "processors": "minecraft:empty",
        },
    }


def build_all_structures(
    *,
    rebuild_books: bool = False,
    apply_book_config: bool = True,
    pending_books_out: list[dict] | None = None,
) -> tuple[dict[str, StructureBuilder], dict | None]:
    """Build all modular structures + 47x47 infinite-dimension macro-tiles."""
    out: dict[str, StructureBuilder] = {
        "hall/grand_reading_room": build_grand_reading_room(secondary=False),
        "hall/grand_reading_room_secondary": build_grand_reading_room(secondary=True),
        "hubs/spiral_stair_atrium": build_spiral_stair_atrium(),
        "hubs/suspension_bridge_chasm": build_suspension_bridge_chasm(),
        "hubs/escher_inverted_vault": build_escher_inverted_vault(),
        "hubs/reading_atrium": build_reading_atrium(),
        "hubs/library_reception": build_library_reception(),
        "hubs/scriptorium_bindery": build_scriptorium_bindery(),
        "hubs/cartography_orrery": build_cartography_orrery(),
        "hubs/tea_room_lounge": build_tea_room_lounge(),
        "hubs/bookshop_salon": build_bookshop_salon(),
        "corridors/ground_hub_bridge": build_ground_hub_bridge(),
        "corridors/gallery_hub_bridge": build_gallery_hub_bridge(),
        "corridors/ground_hub_link": build_ground_hub_link(),
        "corridors/ground_reading_corridor": build_ground_reading_corridor(),
        "corridors/ground_portal_hall": build_ground_portal_hall(),
        "corridors/ground_straight": build_ground_straight_corridor(),
        "corridors/ground_corner": build_ground_corner_corridor(),
        "corridors/ground_tjunction": build_ground_tjunction_corridor(),
        "corridors/ground_crossroad": build_ground_crossroad_corridor(),
        "corridors/gallery_straight": build_gallery_straight_corridor(),
        "corridors/gallery_corner": build_gallery_corner_corridor(),
        "corridors/gallery_crossroad": build_gallery_crossroad_corridor(),
        "caps/ground_arch_window": build_ground_arch_window_cap(),
        "caps/ground_arch_bookshelf": build_ground_arch_bookshelf_cap(),
        "caps/gallery_arch_alcove": build_gallery_arch_alcove_cap(),
    }
    out.update(build_all_macro_tiles())
    out.update(build_all_maze_and_room_parts())
    out.update(build_all_courtyards())
    out.update(build_all_courtyard_rooms())
    out.update(build_all_outpost_parts())
    out.update(build_all_restricted_archives())
    out.update(build_all_undercroft())
    out.update(build_all_modern_wing())
    _apply_structure_overrides(out)
    books_config: dict | None = None
    if apply_book_config:
        books_config, need_write = prepare_books_config(out, rebuild_corpus=rebuild_books)
        if need_write:
            if pending_books_out is not None:
                pending_books_out.append(books_config)
            else:
                write_books_json(books_config)
        apply_books_to_structures(out, books_config)
    _apply_container_loot_tables(out)
    return out, books_config


def export_datapack(
    out_dir: Path,
    zip_path: Path | None = None,
    *,
    rebuild_books: bool = False,
    pending_books_out: list[dict] | None = None,
) -> dict[str, StructureBuilder]:
    """Generate a complete Minecraft 1.20.1 Jigsaw datapack directory (and optional .zip)."""
    structures, books_config = build_all_structures(
        rebuild_books=rebuild_books,
        apply_book_config=True,
        pending_books_out=pending_books_out,
    )

    # 1. pack.mcmeta (MC 1.20.1 -> pack_format 15)
    _write_json(
        out_dir / "pack.mcmeta",
        {
            "pack": {
                "pack_format": PACK_FORMAT_1_20_1,
                "description": "The Wanderers' Library — Modular Jigsaw Prototype (MC 1.20.1)",
            }
        },
    )

    # 1b. Bundle LICENSE & CC BY-SA 3.0 ATTRIBUTION notice into the datapack root
    for notice_name in ("LICENSE", "ATTRIBUTION.md"):
        src_notice = REPO_ROOT / notice_name
        if src_notice.exists():
            shutil.copy2(src_notice, out_dir / notice_name)

    data_root = out_dir / "data" / NAMESPACE

    # 2. Save .nbt structure templates under plural `structures/` (MC 1.20.1 standard)
    for rel_name, sb in structures.items():
        sb.save(data_root / "structures" / f"{rel_name}.nbt")

    # 2b. Copy editable vanilla 1.20.1 Loot Tables from `overrides/loot_tables/` into plural `loot_tables/`
    if LOOT_TABLES_SRC_DIR.exists():
        lt_dst_root = data_root / "loot_tables"
        for json_path in sorted(LOOT_TABLES_SRC_DIR.rglob("*.json")):
            rel_lt = json_path.relative_to(LOOT_TABLES_SRC_DIR)
            dst_path = lt_dst_root / rel_lt
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(json_path, dst_path)

    # 2c. Compile `overrides/books.json` into sharded pure-1.20.1 written_book loot tables
    export_book_loot_tables(data_root / "loot_tables" / "books", books_config)

    # 3. Template Pools
    tp_root = data_root / "worldgen" / "template_pool"

    _write_json(
        tp_root / "start_hall.json",
        {
            "fallback": "minecraft:empty",
            "elements": [
                _single_element(f"{NAMESPACE}:hall/grand_reading_room", weight=1),
            ],
        },
    )

    # Fallback cap pools (always available to seal dead-ends cleanly)
    _write_json(
        tp_root / "caps" / "ground_arch.json",
        {
            "fallback": "minecraft:empty",
            "elements": [
                _single_element(f"{NAMESPACE}:caps/ground_arch_window", weight=2),
                _single_element(f"{NAMESPACE}:caps/ground_arch_bookshelf", weight=2),
            ],
        },
    )
    _write_json(
        tp_root / "caps" / "gallery_arch.json",
        {
            "fallback": "minecraft:empty",
            "elements": [
                _single_element(f"{NAMESPACE}:caps/gallery_arch_alcove", weight=1),
            ],
        },
    )

    # Dedicated pools guaranteeing 2 Medium Hubs per Grand Reading Room (2N : N ratio)
    _write_json(
        tp_root / "connections" / "hub_approach_ground.json",
        {
            "fallback": POOL_GROUND_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:corridors/ground_hub_bridge", weight=1),
            ],
        },
    )
    _write_json(
        tp_root / "connections" / "hub_approach_gallery.json",
        {
            "fallback": POOL_GALLERY_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:corridors/gallery_hub_bridge", weight=1),
            ],
        },
    )
    _write_json(
        tp_root / "hubs" / "medium_hub.json",
        {
            "fallback": POOL_GROUND_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:hubs/spiral_stair_atrium", weight=1),
                _single_element(f"{NAMESPACE}:hubs/suspension_bridge_chasm", weight=1),
                _single_element(f"{NAMESPACE}:hubs/escher_inverted_vault", weight=1),
                _single_element(f"{NAMESPACE}:hubs/reading_atrium", weight=1),
                _single_element(f"{NAMESPACE}:hubs/library_reception", weight=1),
                _single_element(f"{NAMESPACE}:hubs/scriptorium_bindery", weight=1),
                _single_element(f"{NAMESPACE}:hubs/cartography_orrery", weight=1),
                _single_element(f"{NAMESPACE}:hubs/tea_room_lounge", weight=1),
                _single_element(f"{NAMESPACE}:hubs/bookshop_salon", weight=1),
            ],
        },
    )

    # Inter-hub chaining pools: Medium Hub -> `ground_hub_link` -> another Medium Hub OR Secondary Grand Hall
    # (Strictly enforces: 1..3 Grand Halls max, and NO two Grand Halls can ever connect directly!)
    _write_json(
        tp_root / "connections" / "hub_chain_ground.json",
        {
            "fallback": POOL_GROUND_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:corridors/ground_hub_link", weight=4),
                _single_element(f"{NAMESPACE}:corridors/ground_reading_corridor", weight=1),
                _single_element(f"{NAMESPACE}:corridors/ground_portal_hall", weight=1),
            ],
        },
    )
    _write_json(
        tp_root / "hubs" / "secondary_hub_or_hall.json",
        {
            "fallback": POOL_GROUND_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:hall/grand_reading_room_secondary", weight=2),
                _single_element(f"{NAMESPACE}:hubs/spiral_stair_atrium", weight=1),
                _single_element(f"{NAMESPACE}:hubs/suspension_bridge_chasm", weight=1),
                _single_element(f"{NAMESPACE}:hubs/escher_inverted_vault", weight=1),
                _single_element(f"{NAMESPACE}:hubs/reading_atrium", weight=1),
                _single_element(f"{NAMESPACE}:hubs/library_reception", weight=1),
                _single_element(f"{NAMESPACE}:hubs/scriptorium_bindery", weight=1),
                _single_element(f"{NAMESPACE}:hubs/cartography_orrery", weight=1),
                _single_element(f"{NAMESPACE}:hubs/tea_room_lounge", weight=1),
                _single_element(f"{NAMESPACE}:hubs/bookshop_salon", weight=1),
            ],
        },
    )

    # Primary connection pools: Infinite Stacks corridors, Reading Corridors & Portal Halls
    _write_json(
        tp_root / "connections" / "ground_arch.json",
        {
            "fallback": POOL_GROUND_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:corridors/ground_straight", weight=4),
                _single_element(f"{NAMESPACE}:corridors/ground_reading_corridor", weight=3),
                _single_element(f"{NAMESPACE}:corridors/ground_portal_hall", weight=2),
                _single_element(f"{NAMESPACE}:corridors/ground_corner", weight=3),
                _single_element(f"{NAMESPACE}:corridors/ground_tjunction", weight=2),
                _single_element(f"{NAMESPACE}:corridors/ground_crossroad", weight=1),
                _single_element(f"{NAMESPACE}:caps/ground_arch_window", weight=1),
                _single_element(f"{NAMESPACE}:caps/ground_arch_bookshelf", weight=1),
            ],
        },
    )
    _write_json(
        tp_root / "connections" / "gallery_arch.json",
        {
            "fallback": POOL_GALLERY_CAPS,
            "elements": [
                _single_element(f"{NAMESPACE}:corridors/gallery_straight", weight=5),
                _single_element(f"{NAMESPACE}:corridors/gallery_corner", weight=3),
                _single_element(f"{NAMESPACE}:corridors/gallery_crossroad", weight=1),
                _single_element(f"{NAMESPACE}:caps/gallery_arch_alcove", weight=2),
            ],
        },
    )

    # 4. Biome tag so `/place structure` works cleanly across the entire Overworld (including Superflat)
    _write_json(
        data_root / "tags" / "worldgen" / "biome" / "has_structure" / "grand_reading_room.json",
        {
            "replace": False,
            "values": [
                "#minecraft:is_overworld",
            ],
        },
    )

    # 5. Standalone Jigsaw Structure definition (still usable via `/place structure` in creative!)
    _write_json(
        data_root / "worldgen" / "structure" / "grand_reading_room.json",
        {
            "type": "minecraft:jigsaw",
            "biomes": f"#{NAMESPACE}:has_structure/grand_reading_room",
            "step": "surface_structures",
            "spawn_overrides": {},
            "terrain_adaptation": "none",
            "start_pool": f"{NAMESPACE}:start_hall",
            "size": 7,
            "start_height": {
                "absolute": 0,
            },
            "project_start_to_heightmap": "WORLD_SURFACE_WG",
            "max_distance_from_center": 116,
            "use_expansion_hack": False,
        },
    )

    # 6. Export Infinite Void Dimension (`wanderers_library:library`), 47x47 Macro-Grid Generator,
    # and Chiseled-Bookshelf + Heart of the Sea Orange Way Portal mcfunctions!
    export_dimension_and_portal_system(out_dir)

    # 7. Optional ready-to-drop .zip bundle
    if zip_path is not None:
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_path in sorted(out_dir.rglob("*")):
                if file_path.is_file():
                    zf.write(file_path, file_path.relative_to(out_dir).as_posix())

    return structures
