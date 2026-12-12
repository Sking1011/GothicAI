---
name: modding
description: Develop and test GothicAI Luau mods, including data, patches, HUD and panels. Build .gmod packages and maintain the mod catalog.
---

# Mode creation and verification GothicAI (SDK v1.4)

Start with [fashion-rules](../../../mods/AGENTS.md).  SDK capabilities are verified by [handbook](../../../docs/modding.md) and [type Luau](../../../sdk/v1/gothic_sdk.d.luau). To work with the directory only, go to the 5 section and catalog checks.

## 1. Comparison of task with capability SDK v1.4

Before writing the code, check which layer of SDK solves the problem without editing C++:

- **New items, weapons, consumables, recipes at stations (`BSANVIL`, `ALCHEMY`, `LAB`, `STOVE`):** `data/items.json` + `data/recipes.json` (Data Stage Pass 1). `CraftingMenu`  3D preview will automatically pick up recipes.
- **Balance or other people's recipes:** `patches/*.json` (`merge`, `add_ingredient`, `remove_ingredient` — Data Stage Pass 2) + `dependencies` or `load_after` in `mod.json`.
- **Quests, dialogues with vanilla NPC and AI response-NPC:** `data/quests.json` + `data/dialogs.json` + `tx:quest_start/entry/status`, `tx:modify_reputation`, `tx:emit_fact` (it works with the AI server and `GOTHIC_AI=0`).
- **Fight, magic, loot, trade, toultipes, use of objects:** `hooks.register` (`damage.calculate`, `spell.cast`, `loot.roll`, `trade.quote`, `item.tooltip`, `item.use`, `recipe.can_craft`, `recipe.compute_props`, `dialog.can_show`).
- **User interface and settings:**
  - modal panels: `tx:show_panel` (17 types of `UiNode`, `tabs`/`list`/`toggle`/`slider`/`input`, to 96 nodes, depth to 6);
  -  HUD: `tx:set_hud` / `tx:remove_hud` (8 anchors up to 24 nodes per widget, up to 4 widgets on mods);
  - integration into **Mod Hub (`F11` / `Alt+M`)**: `ui.register_panel` (with 3D `icon_item`), `ui.register_setting` (`toggle`/`slider`/`choice` in `ModState`), `ui.register_hotkey` (24 conflict-free keys in the `ModState`).
- **Visual Assets on Top VFS:** `content/` (`.dds`/`.png`, `materials.json`, `.glb`, `.wav`/`.ogg`). Proprietary formats Gothic (`.vdf`, `.zen`, `.dat`, `.mrm`, `.tex`, `.sav`, `.blend`) are prohibited.

If SDK does not support the mechanics, specify the missing hook or API and agree to expand to the engine edits. Complete the independent parts of fashion.

## 2. Frame and condition

For the new fashion, do it `python3 scripts/gothic_mod.py new <mod_id> --dir <parent_dir>`. Format `mod_id` — `^[a-z][a-z0-9_]{0,63}$`. Follow the rules of prefixes, registration with `mod reload` and storage of the state from `mods/AGENTS.md`.

Change the world only in `world.transaction(function(tx) ... end)`. When changing the format of the saved keys, increase `state_schema` to `mod.json` and add `scripts/migrations.luau`. Sandbox budgets – 8 MiB on fashion, 2 ms on regular callback, 0,25 ms on synchronous [read-only hook](../../../docs/modding.md#tight-security-budgets-modhostconfig).

## 3. Tested templates (from `mods/examples/`)

Before writing from scratch, check with working standards in the repository:
- Craft, patches, instance properties and `migrations.luau`: [`mods/examples/ember_smithing/`](../../../mods/examples/ember_smithing/)
- Intermodal interaction and `trade.quote`: [`mods/examples/guild_renown/`](../../../mods/examples/guild_renown/)
- Quests, NPC dialogues, reputation and facts for AI-NPC: [`mods/examples/forge_trial/`](../../../mods/examples/forge_trial/)
- Combat/magic hooks, tultips, 3 tab panel Mod-UI v1.4, HUD, settings and hotkey: [`mods/examples/ember_combat/`](../../../mods/examples/ember_combat/)

## 4. Mandatory pre-delivery check

1. Run `python3 scripts/gothic_mod.py validate <mods_dir>` and `python3 scripts/gothic_mod.py check <mods_dir>`. Check the download, namespaces and conflicts.
2. Make sure you're working `gothic-mod-runner`. Line `static manifest/data check` means that C++ check was missed even when the code was in place 0. Point the binary through `GOTHIC_MOD_RUNNER` or collect the `gothic-mod-runner` target and repeat the check. `check` it also runs `luau-analyze` if you have an analyzer, types and scripts.
3. **Live game check and screenshots (for any mod with UI, craft or assists):**
   - For changes to embedded examples or Mod-UI run `python3 scripts/check_modkit_ui.py --host local --no-build` and **check the results with your eyes PNG** to `.bench-out/modkit-ui/` (readability of text display of UTF-8 signs, layout, 3D preview, no overlaps).
   - For a new mod, check the download in the game with `--mods <mods_dir>`, opening the panel via Mod Hub (`F11` / `Alt+M`) and `mod reload` without errors in the log.
4. **Packaging inspection `.gmod`:**
   ```bash
   python3 scripts/gothic_mod.py pack <mods_dir>/<mod_id> /tmp/<mod_id>-<version>.gmod
   python3 scripts/gothic_mod.py verify /tmp/<mod_id>-<version>.gmod
   ```

## 5. Catalogue and publication in GitHub Mod Store

Publish the release only upon explicit request. To update the catalog, use the data of the verified package.

1. Get `sha256` and size in bytes from output `gothic-mod pack` / `verify`.
2. If you publish a third-party mod in the official GothicAI, add an object to [`mods/community-catalog.json`](../../../mods/community-catalog.json) with direct `https://` reference to GitHub Release `.gmod`, `sha256`, `size_bytes`, `dependencies` and check:
   ```bash
   python3 scripts/gothic_mod.py validate-catalog mods/community-catalog.json
   ```
3. If you are collecting a separate page in another repository:
   ```bash
   python3 scripts/gothic_mod.py pack-catalog <mods_dir> dist \
     --base-url "https://github.com/<owner>/<repo>/releases/download/mods-catalog"
   python3 scripts/gothic_mod.py validate-catalog dist/catalog.json
   ```
   After downloading `dist/*.gmod` and `dist/catalog.json` to the `mods-catalog` release, the store is connected to the launcher by the address `github:<owner>/<repo>`.
