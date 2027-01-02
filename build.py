"""Build & verify the Wanderers' Library Minecraft 1.20.1 Jigsaw Datapack.

Usage:
    python build.py --version 0.2.5
    python build.py --version 0.2.6 --update-rp
Always writes TWO copies of the datapack:
  1. Rolling latest (overwrites):
       datapack/wanderers_library_1_20_1/
       dist/wanderers_library_1.20.1_datapack.zip
  2. Immutable versioned backup (clean 0.X.X format in dist/):
       datapack/wanderers_library_1_20_1_<version>/
       dist/wanderers_library_1.20.1_datapack_<version>.zip

Resource pack does NOT use versioned backups; pass `--update-rp` when textures/models/fonts
change to refresh the single rolling `dist/wanderers_library_1.20.1_resourcepack.zip`.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import zipfile
from pathlib import Path

from generator.books import write_books_json
from generator.datapack import export_datapack
from generator.preview import generate_preview_html
from generator.resourcepack import export_resourcepack
from generator.verify import render_ascii_views, verify_datapack

ROOT = Path(__file__).resolve().parent
DEFAULT_VERSION = "0.5.2"
SEMVER_RE = re.compile(r"^0\.\d+\.\d+$")


def _zip_directory(src_dir: Path, zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_zip = zip_path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(src_dir.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, file_path.relative_to(src_dir).as_posix())
    os.replace(tmp_zip, zip_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & verify Wanderers' Library 1.20.1 Datapack")
    parser.add_argument(
        "--version",
        default=DEFAULT_VERSION,
        help="Semantic dev version in 0.X.X format (default bumps patch digit only).",
    )
    parser.add_argument(
        "--update-rp",
        action="store_true",
        help="Rebuild & overwrite dist/wanderers_library_1.20.1_resourcepack.zip (no versioned backup).",
    )
    parser.add_argument(
        "--ascii",
        action="store_true",
        help="Also print ASCII floorplans & cross-section of grand_reading_room.",
    )
    parser.add_argument(
        "--rebuild-books",
        action="store_true",
        help="Re-import & re-paginate all `.txt` files from `books/wanderers_txt/` into `overrides/books.json` (preserving fixed & short_books edits).",
    )
    args = parser.parse_args()
    version = args.version.strip()
    if not SEMVER_RE.match(version):
        parser.error(f"Invalid version '{version}': expected 0.X.X format")

    staging_dp = ROOT / "datapack" / ".staging"
    staging_rp = ROOT / "resourcepack" / ".staging"
    latest_dir = ROOT / "datapack" / "wanderers_library_1_20_1"
    latest_zip = ROOT / "dist" / "wanderers_library_1.20.1_datapack.zip"
    backup_dir = ROOT / "datapack" / f"wanderers_library_1_20_1_{version}"
    backup_zip = ROOT / "dist" / f"wanderers_library_1.20.1_datapack_{version}.zip"
    rp_dir = ROOT / "resourcepack" / "wanderers_library_1_20_1"
    rp_zip = ROOT / "dist" / "wanderers_library_1.20.1_resourcepack.zip"
    preview_html = ROOT / "preview" / "index.html"

    # 1. Build into isolated staging dirs FIRST so verification failure NEVER leaves corrupt archives in dist/ or backup/!
    if staging_dp.exists():
        shutil.rmtree(staging_dp)
    if staging_rp.exists():
        shutil.rmtree(staging_rp)

    need_rp = bool(args.update_rp or not rp_zip.exists() or not rp_dir.exists())
    pending_books: list[dict] = []
    try:
        structures = export_datapack(
            staging_dp,
            zip_path=None,
            rebuild_books=args.rebuild_books,
            pending_books_out=pending_books,
        )
        if need_rp:
            export_resourcepack(staging_rp, zip_path=None)
        rp_check_dir = staging_rp if need_rp else rp_dir
        report = verify_datapack(staging_dp, resourcepack_dir=rp_check_dir)

        # 2. Verification passed cleanly -> persist deferred books.json, promote staging dirs & package archives atomically!
        if pending_books:
            write_books_json(pending_books[-1])
        if latest_dir.exists():
            shutil.rmtree(latest_dir)
        os.replace(staging_dp, latest_dir)
        _zip_directory(latest_dir, latest_zip)

        rp_updated = False
        if need_rp:
            if rp_dir.exists():
                shutil.rmtree(rp_dir)
            os.replace(staging_rp, rp_dir)
            _zip_directory(rp_dir, rp_zip)
            rp_updated = True

        # Write versioned datapack backup (datapack only; resourcepack is rolling-only)
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        shutil.copytree(latest_dir, backup_dir)
        shutil.copy2(latest_zip, backup_zip)

        generate_preview_html(structures, preview_html)
    except Exception:
        shutil.rmtree(staging_dp, ignore_errors=True)
        shutil.rmtree(staging_rp, ignore_errors=True)
        raise

    print("\n".join(report))
    print(f"[OK] Version:        {version}")
    print(f"[OK] Latest folder:  {latest_dir}")
    print(f"[OK] Latest zip:     {latest_zip}")
    print(f"[OK] Backup folder:  {backup_dir}")
    print(f"[OK] Backup zip:     {backup_zip}")
    if rp_updated:
        print(f"[OK] Resource pack:  {rp_zip} (UPDATED - remind user to update resourcepack!)")
    else:
        print(f"[OK] Resource pack:  {rp_zip} (unchanged)")
    print(f"[OK] Offline preview:{preview_html}\n")
    if args.ascii:
        print(render_ascii_views(latest_dir))


if __name__ == "__main__":
    main()
