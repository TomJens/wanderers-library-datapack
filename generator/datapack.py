"""Minecraft 1.20.1 Datapack exporter (pack_format 15, DataVersion 3465)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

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
from .modules.grand_reading_room import build_grand_reading_room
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
from .structure import StructureBuilder

NAMESPACE = "wanderers_library"
PACK_FORMAT_1_20_1 = 15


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


def build_all_structures() -> dict[str, StructureBuilder]:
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
    out.update(build_all_restricted_archives())
    return out


def export_datapack(out_dir: Path, zip_path: Path | None = None) -> dict[str, StructureBuilder]:
    """Generate a complete Minecraft 1.20.1 Jigsaw datapack directory (and optional .zip)."""
    structures = build_all_structures()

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

    data_root = out_dir / "data" / NAMESPACE

    # 2. Save .nbt structure templates under plural `structures/` (MC 1.20.1 standard)
    for rel_name, sb in structures.items():
        sb.save(data_root / "structures" / f"{rel_name}.nbt")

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
    # and Chiseled-Bookshelf + Nether Star Orange Way Portal mcfunctions!
    export_dimension_and_portal_system(out_dir)

    # 7. Optional ready-to-drop .zip bundle
    if zip_path is not None:
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_path in sorted(out_dir.rglob("*")):
                if file_path.is_file():
                    zf.write(file_path, file_path.relative_to(out_dir).as_posix())

    return structures
