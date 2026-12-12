# Catalogue-stor of mods via GitHub (`catalog.json`, GitHub Releases + Catalog "tab" in launcher)

Date: 2026-11-30
The Domain: `launcher/core`, `launcher/app`, `scripts/gothic_mod.py`, `.github/workflows/mods-catalog.yml`, `mods/community-catalog.json`

## 1. Goal and quantitative reference

After adding `.gmod` setup over HTTPS URL and `gothic-mod pack-catalog` (`PR #1904`), the player still has to search for links and manually place dependencies. We need a full **catalogue-store mods right in the launcher** that runs entirely on GitHub infrastructure without a backend or database.

**Storage architecture on GitHub:**
- **Official fashions** (`mods/examples/*`, without `faulty_listener`) test, workflow `.github/workflows/mods-catalog.yml` automatically packs into deterministic `.gmod` and published in the GitHub Release `mods-catalog` sliding with the final `catalog.json`.
- **Third-party community fashions** added by the authors via ordinary Pull Request to `mods/community-catalog.json` (link  `.gmod` from their own GitHub Release + `sha256` + metadata). CI validates each PR (`gothic-mod validate-catalog`) and, when merged into `main` workflow combines official and third-party records into a common `catalog.json`.
- **Alternative catalogues:** the player can specify in `mods.catalog_url` any HTTPS address `catalog.json` or short alias `github:<owner>/<repo>` (`github:<owner>/<repo>@<tag>`).

**Reference numbers and limits:**
- URL default catalog: `https://github.com/kaifaty/GothicAI/releases/download/mods-catalog/catalog.json` (`github:kaifaty/GothicAI`).
- Maximum `catalog.json`: `2 МиБ` (`MAX_CATALOG_BYTES`), catalog reading timeout `15 с`.
- Security of each directory record: strict `https://` URL, mandatory `sha256` (64 hex character), valid `id` (`[a-z][a-z0-9_]*`), `schema_version == 1`.
- Dependency Auto-Installation: Topological order of installing missing dependencies from the catalog with detection of cycles and missing packets; each archive is placed via `install_from_url(..., expected_sha256=entry.sha256)` with atomic replacement.

## 2. How Others Solve It and Their Traps

| System system | Approach | Trap | Our solution |
|---|---|---|---|
| **Obsidian Community Plugins / Homebrew Taps** | JSON-register in GitHub-repositories + binary in GitHub Releases | No hash check when downloading the release (asset tag substitution) | Mandatory `sha256` in each `catalog.json` record, checked before unpacking |
| **Own fashion portal** | Separate server, database, S3, account moderation | Cost, support, point of failure | 100% GitHub Releases + Actions + PR-moderation `mods/community-catalog.json` |
| **PR-workflow with `contents: write`** | Launch of publication on events PR | The risk of `GITHUB_TOKEN` leaking from forks | On `pull_request`, only read-only `validate`; release (`contents: write`) – only on `push` in `main` / `workflow_dispatch` and only when `github.repository == 'kaifaty/GothicAI'` |

## 3. What do we add

1. `mods/community-catalog.json` — third-party mode (`schema_version = 1`).
2. `scripts/gothic_mod.py` — `--exclude` and `--merge-catalog` in `pack-catalog` + team `validate-catalog <path>`.
3. `.github/workflows/mods-catalog.yml` —  PR + Automatic Publication GitHub Release `mods-catalog`.
4. `launcher/core/src/gothic_launcher/catalog.py` + `settings.py` (`mods.catalog_url`) + `control.py` (`mods.catalog`, `mods.install_catalog`) + `cli.py` (`mods catalog`, `mods install-catalog`).
5. `launcher/app/src/components/ModsPanel.svelte` —  **Installed / Catalogue (GitHub)** switch with search, status (`Установлен` / `Обновление`), dependency setup in 1 click and directory source setting.

## 4. Acceptance criteria

1. **Python-test (`launcher/core/tests/test_catalog.py`, `scripts/tests/test_gothic_mod.py`):**
   - `resolve_catalog_url` (default, `github:owner/repo`, `github:owner/repo@tag`, HTTPS, refuse `http://`/`file://`).
   - `fetch_catalog` (parsing, `not_installed`/`installed`/`update_available` statuses, denial of non--HTTPS, SHA-256 bit and exceedance `2 МиБ`).
   - `install_from_catalog` (topological setup of the dependency chain with SHA-256 check, failure on the cycle and no dependence).
   - RPC `mods.catalog` / `mods.install_catalog`, CLI `gothic-launcher mods catalog` / `install-catalog`, `gothic-mod pack-catalog --exclude --merge-catalog` and `validate-catalog`.
2. **Launcher assembly:** `bun run check`, `bun run build`, `scripts/build-launcher.sh --no-install` — 0 mistake.
3. **Repository checks:** `python3 scripts/check.py run`, `engine_layers.py`, `debt.py` green `CI/tests`.
