# mods/ — Luau mod kit and mod catalog

See the [modding guide](../docs/modding.md), [API reference](../sdk/v1/api-v1.md), [types](../sdk/v1/gothic_sdk.d.luau), [standalone reference for external agents](../sdk/v1/llms.txt), [step-by-step modding skill](../.agents/skills/modding/SKILL.md) and the root [AGENTS.md](../AGENTS.md).

- **Namespaces and validation.** Every mod must use its own `<mod_id>:*` prefix for entities (`items`, `recipes`, `quests`, `dialogs`, `factions`, panels, HUD, settings, hotkeys and events). Modify other entities only through `patches/*.json` (Data Stage Pass 2). Do not copy their JSON.
- **Checks after any mod or catalog change**
  - Run `python3 scripts/gothic_mod.py validate mods/examples` or use the target mod directory.
  - Run `python3 scripts/gothic_mod.py check mods/examples`. This also runs `gothic-mod-runner` if available.
  - Changes to [mods/community-catalog.json](community-catalog.json) require `python3 scripts/gothic_mod.py validate-catalog mods/community-catalog.json`.
  - For changes to `scripts/gothic_mod.py` or `launcher/`, run `python3 scripts/check.py run`.
- **Common Luau sandbox and engine pitfalls**
  - Synchronous read-only hooks (`damage.calculate`, `spell.cast`, `item.tooltip`) have a `0.25 ms` budget. Calling `world.transaction` or `state.set` inside them causes a rollback and counts toward quarantine. Five consecutive faults disable the mod. Move side effects to `modkit:combat_hit` or `modkit:spell_cast` events.
  - Pass UI text as UTF-8. The game and fallback atlases cover Cyrillic and punctuation, including `Ёё«»—…№`. Check glyphs for other scripts in a captured frame.
  - `tx:set_state` and `state.set` accept only scalars (`number | boolean | string`). Store table fields under separate keys. The keys `cfg:*` and `hotkey:*` are reserved for `ui.register_setting` and `ui.register_hotkey`.
  - On `mod reload`, the engine closes `lua_State`, clears the panel, settings and hotkey registries and runs `scripts/main.luau` again. Make all `ui.register_*`, `hooks.register` and `events.on` registrations idempotent at the top level of `main.luau`.
  - Verify all changes to in-game mod UI with PNG screenshots from `python3 scripts/check_modkit_ui.py --host local --no-build` or the target `.bench`. Reading the code alone is insufficient.
- **Files excluded from git and `.gmod`**
  - Keep original Gothic resources (`.vdf`, `.zen`, `.dat`, `.bik`, `.mrm`, `.mdm`, `.man`, `.mdh`, `.mms`, `.tex`, `.sgt`, `.dls`), `.sav` and `.blend` files out of both. The `gothic-mod pack/verify` commands and CI enforce this.
  - Exclude `mods/examples/faulty_listener` from the production catalog. It tests fault quarantine. The `mods-catalog.yml` workflow uses `--exclude faulty_listener`.
