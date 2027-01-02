---
trigger: always_on
description: Standing project rules for Wanderers' Library MC 1.20.1 Datapack & Resource Pack development
---

# Wanderers' Library (MC 1.20.1) Workspace Rules

## 1. Target Version & Pure-Vanilla Compatibility
- Target **Minecraft Java Edition 1.20.1** strictly (`pack_format: 15`, `DataVersion: 3465`, zero Mods required).
- Always use 1.20.1 plural directories (`structures/`, `functions/`, `loot_tables/`, `tags/functions/`, `tags/blocks/`).
- NEVER use 1.20.2+ command macros (`$...`), 1.20.3+ Jigsaw `selection_priority`/`placement_priority`, 1.20.5+ item components, or 1.21+ blocks.

## 2. Datapack Versioning & Dual-Output Backup Policy
- Every datapack release MUST write TWO copies:
  1. Rolling latest (overwrite): `datapack/wanderers_library_1_20_1/` and `dist/wanderers_library_1.20.1_datapack.zip`
  2. Immutable versioned backup: `datapack/wanderers_library_1_20_1_<version>/` and `dist/wanderers_library_1.20.1_datapack_<version>.zip`
- `dist/` filenames MUST strictly follow `wanderers_library_1.20.1_datapack_0.X.X.zip` — NEVER append feature description words after the version number.
- Semantic dev version format is `0.X.X`:
  - **NEVER bump the version number (neither patch nor minor) unless the user explicitly mentions updating/bumping the version number!** Keep the current `DEFAULT_VERSION` in `build.py` (overwriting the current version) when the user does not ask to increment it.
  - When the user DOES ask to bump the version, increment the **patch** digit (`0.4.3 -> 0.4.4`) by default, and increment the **minor** digit (`0.4.x -> 0.5.1`) only when explicitly instructed.

## 3. Resource Pack Policy (No Versioned Backups)
- `resourcepack` does **NOT** use `0.X.X` versioning in `dist/`.
- Maintain ONLY the single rolling `dist/wanderers_library_1.20.1_resourcepack.zip` (built from `resourcepack/wanderers_library_1_20_1/`).
- Only rebuild/update `dist/wanderers_library_1.20.1_resourcepack.zip` when textures, models, or fonts actually change (`python build.py --version 0.X.X --update-rp`).
- Whenever `dist/wanderers_library_1.20.1_resourcepack.zip` IS updated, **explicitly tell the user in the reply that they need to update their resource pack**.

## 4. Architecture, Worldgen & Portal Invariants
- **Dimension**: Pure void dimension `wanderers_library:library` with twilight void sky and stained-glass windows (NOT underground terracotta murals).
- **World Seed**: Layout must incorporate the real Minecraft world seed (`/seed`), unique per world and deterministic per save.
- **Hall Spacing**: Two Grand Reading Rooms may NEVER be directly adjacent; Medium Hubs spawn at roughly 2× Grand Hall frequency.
- **Zero Pivot-Shift Alignment**: Never use uncompensated `clockwise_90` / `counterclockwise_90` / `clockwise_180` in `place template`; pre-bake rotated macro-tiles in Python and stamp with `~ ~ ~ none none` so zero 1-block shifts or void holes can occur.
- **Orange Way Portal**:
  - Overworld activation: 4×5 `chiseled_bookshelf` frame (10 mandatory edge shelves ≥1 book; 4 corners optional) + drop/throw 1 `minecraft:heart_of_the_sea` into any of the 6 interior doorway cells.
  - 1:1 Nether Portal behavior: strict 2×3 interior doorway detection, 80-tick charge, vanilla screen distortion + animated orange fullscreen overlay, step-out re-arm lock, seamless `north/south`-only orange portal curtain, pure orange/amber particles (zero purple `minecraft:portal` particles), calm ~8s ambient sound spacing.
  - Library Portal Hall (`ground_portal_hall`): staggered non-face-to-face portals separated by bookshelves, interleaved `chiseled_bookshelf` + `obsidian`/`crying_obsidian`; on player arrival, convert 1 random Way to full book-filled `chiseled_bookshelf` and ignite it in orange for return to Overworld.
- **Verification**: Always run `python build.py` (which runs `verify_datapack`: strict 1.20.1 blocklist, Jigsaw zero-collision, macro-tile edge alignment, and `canSurvive` checks so zero lanterns/candles/ladders/carpets drop).

## 5. Communication & Workflow Discipline
- **Local Git Checkpoints**: After every completed round of file edits (and after passing `python build.py` verification when code/structures change), automatically stage and create a small, descriptive local `git commit` to record history. NEVER run `git push` or create GitHub Releases unless the user explicitly asks.
- **GitHub Push vs. Release Policy**:
  - When the user asks to push to GitHub ("推送到 GitHub") without explicitly asking for a Release, push `main` and push the version tag (`v0.X.X`) ONLY — do **NOT** create or publish a GitHub Release.
  - Only create/publish a GitHub Release when the user explicitly asks to push/publish a Release ("推送 Release" / "发布 Release"), and **always let the user write/provide the release notes (更新日志)** before running `gh release create` (complete the build, local commit, tag, and `git push` first, then pause and wait for the user's release notes text before creating the Release).
- When the user asks for opinions or feasibility before acting ("只回答好不好/做不做得到，不要直接开干"), answer concisely and wait for confirmation without modifying gameplay code or bumping versions.
- Respond concisely in Chinese with clickable `file:///` links to referenced files.
