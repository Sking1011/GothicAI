# Mod distribution (`.gmod`, SHA-256, HTTPS installation, export, catalog) and reassembly of the launcher

Date: 2026-11-30
The Domain: `launcher/core`, `launcher/app`, `scripts/gothic_mod.py`

## 1. Goal and quantitative reference

After the appearance of the mod manager in the launcher (`ModsPanel.svelte`), Mod-UI v1.2 and built-in In-Game Mod Hub (`PR #1901`, `F11` / `Alt+M`) lacks a closed cycle of mod distribution between author and player:
- the author can pack one mod with the `gothic-mod pack` command, but there is no `.gmod` check before publication, no mass release assembly (`catalog.json` + `.gmod`) and no export mod from the launcher;
- the player can put a local `.gmod`, but cannot insert a HTTPS link to the release (e.g. GitHub Releases) with verification SHA-256;
- you need to confirm a clean reassembly of the launcher bundle (`svelte-check`, `vite build`, `scripts/build-launcher.sh --no-install` with `codesign` and entitlement microphone check).

**Reference numbers and limits:**
- Archive format: deterministic ZIP (`.gmod`), fixed `(2026, 1, 1, 0, 0, 0)` write time, path sorting, `0o644 << 16` rights, `<mod_id>/` root folder with `mod.json`. Repackaging the same folder gives the same byte `sha256`.
- Installation security: `https://` only for remote links ( `http://`, `file://`, `ftp://`), streaming with `64 КиБ` bunks, hard download limit of `256 МиБ` (`MAX_ARCHIVE_DOWNLOAD_BYTES`),  `30 с` timeout, `512 МиБ` (`MAX_ARCHIVE_UNCOMPRESSED_BYTES`) unpacked size limit, zip-slip (`..`, absolute paths, `\`), banning simlinks, source and original formats Gothic (`FORBIDDEN_PACK_EXTS`).
- Integrity Check: Optional `expected_sha256` (strictly 64 hex character) is verified by **up to** unpacking in `mods_dir`.
- Release catalogue (`catalog.json`, `schema_version = 1`): list of mods with `id`, `version`, `sdk_api`, `title`, `description`, `dependencies`, `load_after`, `conflicts`, `file`, `url`, `sha256`, `size_bytes`.

## 2. How Others Solve It and Their Traps

| System system | Approach | Trap | Our solution |
|---|---|---|---|
| **Factorio Mod Portal / Thunderstore** | ZIP-archive with `info.json` + JSON directory SHA-1/SHA-256 | Undetermined ZIP Archives (mtime) break hash repeatability when reassembled | deterministic ZIP (`DETERMINISTIC_ZIP_TIME`, sorting `0o644`) in both places (`gothic_mod.py` and `launcher/core/mods.py`) |
| **Downloading modes by URL in launchers** | `urlopen(url).read()` memory | OOM / clogged disk on a bit or hostile server, SSRF via `file://` | Strict ban is not-HTTPS check-up `Content-Length` + streaming by chunks `64 КиБ` a time file with a fixed limit `256 МиБ` and guaranteed cleaning in `finally` |
| **Desktop launcher assembly** |  Svelte editing without running Tauri build |  TypeScript/Vite Regression or `com.apple.security.device.audio-input` Loss on Signature | Check `bun run check`, `bun run build` and `scripts/build-launcher.sh --no-install` (checks the `codesign --verify --strict` and entitlement microphone) |

## 3. Opportunities and gaps of current code

- **Already:** `install_archive`, `remove_mod`, `inspect_mods`, `toggle_mod` in `launcher/core/src/gothic_launcher/mods.py`; RPC `mods.list|toggle|install|remove|ensure_dir` in `control.py`; CLI `gothic-launcher mods ...`; `ModsPanel.svelte` locally installed `.gmod`; `scripts/gothic_mod.py pack`.
- **The gaps that we close:**
  1. `launcher/core/src/gothic_launcher/mods.py`: `verify_archive`, `expected_sha256`  `install_archive`, `install_from_url` (HTTPS + limit + SHA-256), `export_mod` (deterministic `.gmod` with `sha256`).
  2. `launcher/core/src/gothic_launcher/control.py` and `cli.py`: RPC `mods.install_url` and `mods.export`; CLI `gothic-launcher mods install <path|https-url> [--sha256 <hex>]` and `gothic-launcher mods export <mod_id> <out.gmod>`.
  3. `scripts/gothic_mod.py`:  `verify <archive.gmod> [--sha256 <hex>]` teams and `pack-catalog <mods_dir> <out_dir> [--base-url <url>]`.
  4. `launcher/app/src/`: the button "Install by URL…" (HTTPS + optional SHA-256), "export .gmod"button on each mode card via native `save()` dialogue and `F11 / Alt+M` hint in the game.

## 4. Acceptance criteria

1. **Python-test (`launcher/core/tests/test_mods.py`, `scripts/tests/test_gothic_mod.py`):**
   - `verify_archive`  `install_archive(..., expected_sha256=...)` (Success and Failure in Discordance SHA-256).
   - `install_from_url` (HTTPS + SHA-256, failure for `http://`/`file://`, SHA-256 mismatch, byte limit exceeding with deletion of temporary file).
   - `export_mod` (byte-byte determination and matching with `gothic_mod.py pack`, round-trip export → verification → installation).
   - `Control` RPC (`mods.install_url`, `mods.export`) and CLI (`gothic-launcher mods install --sha256`, `export`, `gothic-mod verify`, `pack-catalog`).
2. **Launcher assembly:**
   - `bun run check` (`svelte-check`) — 0 errors and warnings.
   - `bun run build` (`vite build`) — successfully.
   - `scripts/build-launcher.sh --no-install` — assembled and signed `Gothic AI.app` with a verified entitlement microphone (working `/Applications/Gothic AI.app` is not overwritten).
3. **Repository checks:** `python3 scripts/check.py run`, `engine_layers.py`, `debt.py` green `CI/tests`.
