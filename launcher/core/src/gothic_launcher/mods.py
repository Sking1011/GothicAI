"""Mod discovery, topological load-order resolution, and `.gmod`/`.zip` package management.

Mirrors the engine's `ContentRegistry::resolveLoadOrder` and `modkit::discoverMods` rules
(dependencies, optional load_after, conflicts, deterministic lexicographic Kahn ordering) and
`scripts/gothic_mod.py`'s `FORBIDDEN_PACK_EXTS` guard against original Gothic or source assets.
"""

from __future__ import annotations

import hashlib
import heapq
import json
import os
import re
import shutil
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlsplit

from .settings import Config

MODS_DIR = Path.home() / ".local" / "share" / "gothic-ai" / "mods"
MOD_ID_RE = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
SDK_API_RE = re.compile(r"^\^?[123](?:\.\d+){1,2}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
# Kept in sync with scripts/gothic_mod.py (checked by launcher/core/tests/test_mods.py).
FORBIDDEN_PACK_EXTS = frozenset({
    ".vdf", ".zen", ".dat", ".bik", ".sav", ".blend",
    ".mrm", ".mdm", ".man", ".mdh", ".mms", ".tex", ".sgt", ".dls",
})
DETERMINISTIC_ZIP_TIME = (2026, 1, 1, 0, 0, 0)
MAX_ARCHIVE_UNCOMPRESSED_BYTES = 512 * 1024 * 1024
MAX_ARCHIVE_DOWNLOAD_BYTES = 256 * 1024 * 1024
MAX_PATCH_PROVENANCE_EDITS = 4096
MAX_PATCH_FIELD_LEN = 256
MAX_PATCH_FIELD_DEPTH = 16
MAX_PATCH_FILE_BYTES = 2 * 1024 * 1024
MAX_INFER_JSON_BYTES = 4 * 1024 * 1024
_DOWNLOAD_CHUNK_BYTES = 64 * 1024


class ModError(Exception):
    """User-facing mod installation, removal, or manifest error."""


@dataclass(frozen=True)
class PatchProvenanceEntry:
    domain: str
    target_id: str
    field: str
    mod_id: str
    op: str
    order: int
    previous_mod_id: str = ""
    overwrote_previous: bool = False

    def plain(self) -> dict[str, Any]:
        return {
            "domain": self.domain,
            "target_id": self.target_id,
            "field": self.field,
            "mod_id": self.mod_id,
            "op": self.op,
            "order": self.order,
            "previous_mod_id": self.previous_mod_id,
            "overwrote_previous": self.overwrote_previous,
        }


@dataclass(frozen=True)
class PatchConflictEntry:
    domain: str
    target_id: str
    field: str
    previous_field: str
    previous_mod_id: str
    mod_id: str
    op: str
    order: int

    def plain(self) -> dict[str, Any]:
        return {
            "domain": self.domain,
            "target_id": self.target_id,
            "field": self.field,
            "previous_field": self.previous_field,
            "previous_mod_id": self.previous_mod_id,
            "mod_id": self.mod_id,
            "op": self.op,
            "order": self.order,
        }


@dataclass(frozen=True)
class PatchDiagnostics:
    provenance: list[PatchProvenanceEntry] = field(default_factory=list)
    conflicts: list[PatchConflictEntry] = field(default_factory=list)
    total_edits: int = 0
    conflict_count: int = 0

    def plain(self) -> dict[str, Any]:
        return {
            "provenance": [p.plain() for p in self.provenance],
            "conflicts": [c.plain() for c in self.conflicts],
            "total_edits": self.total_edits,
            "conflict_count": self.conflict_count,
        }


@dataclass(frozen=True)
class ModInfo:
    id: str
    version: str
    sdk_api: str
    title: str
    description: str
    dependencies: list[str]
    load_after: list[str]
    conflicts: list[str]
    enabled: bool
    load_order: int | None
    has_content: bool
    path: str
    errors: list[str] = field(default_factory=list)
    kind: str = "mod"
    patch_count: int = 0
    conflict_count: int = 0

    def plain(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "version": self.version,
            "sdk_api": self.sdk_api,
            "kind": self.kind,
            "title": self.title,
            "description": self.description,
            "dependencies": list(self.dependencies),
            "load_after": list(self.load_after),
            "conflicts": list(self.conflicts),
            "enabled": self.enabled,
            "load_order": self.load_order,
            "has_content": self.has_content,
            "path": self.path,
            "errors": list(self.errors),
            "patch_count": self.patch_count,
            "conflict_count": self.conflict_count,
        }


@dataclass(frozen=True)
class ModInventory:
    dir: Path
    enabled: bool
    mods: list[ModInfo]
    load_order: list[str]
    errors: list[str]
    patches: PatchDiagnostics = field(default_factory=PatchDiagnostics)

    def plain(self) -> dict[str, Any]:
        return {
            "dir": str(self.dir),
            "enabled": self.enabled,
            "mods": [m.plain() for m in self.mods],
            "load_order": list(self.load_order),
            "errors": list(self.errors),
            "patches": self.patches.plain(),
        }


@dataclass(frozen=True)
class ArchiveMeta:
    id: str
    version: str
    sdk_api: str
    title: str
    description: str
    sha256: str
    size_bytes: int
    file_count: int

    def plain(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "version": self.version,
            "sdk_api": self.sdk_api,
            "title": self.title,
            "description": self.description,
            "sha256": self.sha256,
            "size_bytes": self.size_bytes,
            "file_count": self.file_count,
        }


@dataclass(frozen=True)
class ExportResult:
    id: str
    version: str
    path: str
    sha256: str
    size_bytes: int

    def plain(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "version": self.version,
            "path": self.path,
            "sha256": self.sha256,
            "size_bytes": self.size_bytes,
        }


@dataclass(frozen=True)
class _ParsedManifest:
    id: str
    version: str
    sdk_api: str
    title: str
    description: str
    dependencies: list[str]
    load_after: list[str]
    conflicts: list[str]
    path: Path
    has_content: bool
    kind: str = "mod"


def ensure_mods_dir(mods_dir: Path) -> Path:
    if mods_dir.exists() and not mods_dir.is_dir():
        raise ModError(
            f"Папка модов указывает на файл вместо каталога: {mods_dir}. "
            "Сбросьте «Папку модов» по умолчанию или выберите каталог."
        )
    try:
        mods_dir.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        raise ModError(f"Не удалось создать папку модов '{mods_dir}': {err}") from None
    return mods_dir


def effective_mods_dir(configured: Path | None) -> Path:
    return configured.expanduser() if configured is not None else MODS_DIR


def has_installed_mods(mods_dir: Path | None) -> bool:
    if mods_dir is None or not mods_dir.is_dir():
        return False
    try:
        return any(child.is_dir() and (child / "mod.json").is_file() for child in mods_dir.iterdir())
    except OSError:
        return False


def installed_games(mods_dir: Path) -> list[ModInfo]:
    """Return every installed standalone RPG package (`kind == 'game'`) in `mods_dir`."""
    inv = inspect_mods(mods_dir, include_games=True)
    games = [m for m in inv.mods if m.kind == "game"]
    games.sort(key=lambda m: (m.title.lower(), m.id))
    return games


def resolve_game_profile(
    profile: str | None,
    mods_dir: Path,
    repo: Path | None = None,
) -> tuple[Path, ModInfo] | None:
    """Resolve `game.profile` to a standalone game directory `(path, ModInfo)`.

    Returns `None` when `profile` is empty or `'gothic2'` (use Gothic II).
    Accepts an installed game id in `mods_dir`, a direct filesystem path containing
    `mod.json` (`kind == 'game'`), or an example game under `<repo>/mods/examples/<id>`.
    """
    if profile is None:
        return None
    raw = profile.strip()
    if not raw or raw.lower() == "gothic2":
        return None

    direct = Path(raw).expanduser()
    if direct.is_dir() and (direct / "mod.json").is_file():
        try:
            data = json.loads((direct / "mod.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            raise ModError(f"Не удалось прочитать {direct / 'mod.json'}: {err}") from None
        parsed = _parse_manifest_dict(data, direct.name, direct)
        if parsed.kind != "game":
            raise ModError(
                f"Пакет '{parsed.id}' в {direct} является модом, а не автономной игрой (kind != 'game')"
            )
        info = ModInfo(
            id=parsed.id,
            version=parsed.version,
            sdk_api=parsed.sdk_api,
            kind=parsed.kind,
            title=parsed.title,
            description=parsed.description,
            dependencies=parsed.dependencies,
            load_after=parsed.load_after,
            conflicts=parsed.conflicts,
            enabled=True,
            load_order=0,
            has_content=parsed.has_content,
            path=str(direct.resolve()),
            errors=[],
        )
        return direct.resolve(), info

    for g in installed_games(mods_dir):
        if g.id == raw:
            return Path(g.path), g

    if repo is not None:
        example_dir = repo / "mods" / "examples" / raw
        if example_dir.is_dir() and (example_dir / "mod.json").is_file():
            return resolve_game_profile(str(example_dir), mods_dir, repo=None)

    raise ModError(
        f"Автономная игра '{raw}' не найдена в {mods_dir}. "
        "Установите её из «Каталога (GitHub)» или сбросьте game.profile для запуска Gothic II."
    )


def _str_list(raw: Any, field_name: str, label: str) -> list[str]:
    if raw is None:
        return []
    if not isinstance(raw, list) or not all(isinstance(x, str) and x for x in raw):
        raise ModError(f"{label}: поле '{field_name}' должно быть списком строк")
    return list(raw)


def _dependencies_list(raw: Any, label: str) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, dict):
        keys = list(raw.keys())
        if not all(isinstance(k, str) and k for k in keys):
            raise ModError(f"{label}: ключи 'dependencies' должны быть непустыми строками")
        return keys
    return _str_list(raw, "dependencies", label)


def _parse_manifest_dict(data: Any, label: str, mod_path: Path) -> _ParsedManifest:
    if not isinstance(data, dict):
        raise ModError(f"{label}: mod.json должен быть JSON-объектом")
    mod_id = data.get("id")
    if not isinstance(mod_id, str) or not MOD_ID_RE.fullmatch(mod_id):
        raise ModError(f"{label}: некорректный id мода {mod_id!r} (ожидается [a-z][a-z0-9_]*)")
    version = data.get("version")
    if not isinstance(version, str) or not version.strip():
        raise ModError(f"{label}: отсутствует строка 'version'")
    sdk_api = data.get("sdk_api")
    if not isinstance(sdk_api, str) or not SDK_API_RE.fullmatch(sdk_api):
        raise ModError(f"{label}: неподдерживаемый sdk_api {sdk_api!r} (требуется 1.x, 2.x или 3.x)")
    kind_raw = data.get("kind", "mod")
    if not isinstance(kind_raw, str) or kind_raw not in ("mod", "game"):
        raise ModError(f"{label}: поле 'kind' должно быть 'mod' или 'game'")
    title_raw = data.get("title") or data.get("name") or mod_id
    title = title_raw if isinstance(title_raw, str) and title_raw.strip() else mod_id
    desc_raw = data.get("description") or ""
    description = desc_raw if isinstance(desc_raw, str) else ""
    return _ParsedManifest(
        id=mod_id,
        version=version.strip(),
        sdk_api=sdk_api,
        title=title.strip(),
        description=description.strip(),
        dependencies=_dependencies_list(data.get("dependencies"), label),
        load_after=_str_list(data.get("load_after"), "load_after", label),
        conflicts=_str_list(data.get("conflicts"), "conflicts", label),
        path=mod_path,
        has_content=(mod_path / "content").is_dir(),
        kind=kind_raw,
    )


_MERGE_EXPAND_KEYS = frozenset({
    "damage", "protection", "attrs", "protections", "start_attrs", "max_attrs",
    "combat", "combat_formula", "progression", "trade", "crime",
    "crime.perception_distances", "crime.jurisdictions", "crime.disguises",
    "crime.disguises.guild_armors", "crime.empty_loot_thresholds",
    "crime.beliar_penalty", "progression.attr_learn_brackets",
    "progression.fixed_talent_costs", "transfer", "transfer.notice_keys",
    "guild_config", "values", "modifiers", "hooks", "text",
    "default_props", "default_props.custom", "armor_set", "item_set",
    "document", "map_preset", "summon", "collision",
})

_DOMAIN_ALIASES = {"ou": "strings", "svm": "strings"}

_KNOWN_PATCH_OPS = frozenset({
    "merge", "set", "remove", "array_add", "array_remove",
    "disable", "add_ingredient", "remove_ingredient",
})


def canonical_alias_id(target_id: str) -> str:
    """Normalize `gothic:*` <-> `base_gothic:*` aliases to a shared canonical key."""
    if target_id.startswith("gothic:"):
        return "base_gothic:" + target_id[len("gothic:") :]
    return target_id


def is_field_prefix_conflict(prefix: str, path: str) -> bool:
    """Return True when `prefix` is a proper parent path of `path` (matching C++ ContentRegistry)."""
    if not prefix or len(path) <= len(prefix):
        return False
    if not path.startswith(prefix):
        return False
    nxt = path[len(prefix)]
    return nxt in (".", "[")


def fields_conflict(a: str, b: str) -> bool:
    return (
        a == b
        or a == "*"
        or b == "*"
        or is_field_prefix_conflict(a, b)
        or is_field_prefix_conflict(b, a)
    )


def _should_expand_merge_sub_object(top_key: str, val: Any) -> bool:
    if not isinstance(val, dict):
        return False
    if top_key in ("pos", "start_point"):
        return not ("x" in val and "y" in val and "z" in val)
    if top_key.startswith("crime.jurisdictions.") and top_key.count(".") == 2:
        return True
    return top_key in _MERGE_EXPAND_KEYS


def _normalize_patch_target(
    domain_hint: str,
    raw_target: str,
    active_rules_id: str = "base_gothic:rules",
) -> tuple[str, str]:
    """Resolve singleton aliases (`rules`, `guilds`) and `gothic:*` -> `base_gothic:*`."""
    domain = _DOMAIN_ALIASES.get(domain_hint, domain_hint)
    target = raw_target.strip()
    lower = target.lower()

    if domain == "rules" or lower in ("rules", "gothic:rules", "base_gothic:rules"):
        if not target or lower in ("rules", "gothic:rules", "base_gothic:rules"):
            resolved = active_rules_id
        else:
            resolved = canonical_alias_id(target)
        return "rules", resolved
    if lower in ("guild_config", "gothic:guild_config", "base_gothic:guild_config"):
        return "guilds", "guild_config"
    if lower in ("attitudes", "guild_attitudes", "gothic:attitudes", "base_gothic:attitudes",
                 "gothic:guild_attitudes", "base_gothic:guild_attitudes"):
        return "guilds", "attitudes"
    if lower in ("monster_attitudes", "gothic:monster_attitudes", "base_gothic:monster_attitudes"):
        return "guilds", "monster_attitudes"

    return domain, canonical_alias_id(target)


def _collect_patch_files(mod_dir: Path, manifest_data: dict[str, Any] | None) -> list[Path]:
    if isinstance(manifest_data, dict):
        declared = manifest_data.get("patches")
        if not isinstance(declared, list):
            return []
        files: list[Path] = []
        root_resolved = mod_dir.resolve()
        for rel in declared:
            if isinstance(rel, str) and rel.strip():
                p = (mod_dir / rel).resolve()
                try:
                    p.relative_to(root_resolved)
                except ValueError:
                    continue
                if p.is_file():
                    files.append(p)
        return files
    patches_dir = mod_dir / "patches"
    if not patches_dir.is_dir():
        return []
    return sorted(p for p in patches_dir.iterdir() if p.is_file() and p.suffix == ".json")


def _collect_manifest_json_files(
    mod_dir: Path,
    manifest_data: dict[str, Any] | None,
    manifest_key: str,
    fallback_subdir: str,
) -> list[Path]:
    declared = manifest_data.get(manifest_key) if isinstance(manifest_data, dict) else None
    if isinstance(declared, list):
        files: list[Path] = []
        root_resolved = mod_dir.resolve()
        for rel in declared:
            if isinstance(rel, str) and rel.strip():
                p = (mod_dir / rel).resolve()
                try:
                    p.relative_to(root_resolved)
                except ValueError:
                    continue
                if p.is_file():
                    files.append(p)
        return files
    sub_dir = mod_dir / fallback_subdir
    if not sub_dir.is_dir():
        return []
    return sorted(p for p in sub_dir.iterdir() if p.is_file() and p.suffix == ".json")


def _infer_target_domains_and_rules_id(
    mod_dirs: Iterable[Path],
    needed_targets: set[str],
    need_rules_id: bool,
    *,
    max_bytes: int = MAX_INFER_JSON_BYTES,
) -> tuple[dict[str, str], str]:
    """Bounded scan of manifest-declared `data`/`ui` files.

    Retains only requested targets and active `rules.id`.
    """
    id_to_domain: dict[str, str] = {}
    active_rules_id = "base_gothic:rules"
    if not needed_targets and not need_rules_id:
        return id_to_domain, active_rules_id

    collection_domains = (
        ("items", "items"),
        ("recipes", "recipes"),
        ("quests", "quests"),
        ("dialogs", "dialogs"),
        ("factions", "factions"),
        ("worlds", "worlds"),
        ("npcs", "npcs"),
        ("mobs", "mobs"),
        ("spells", "spells"),
        ("statuses", "statuses"),
        ("trades", "trades"),
        ("trophies", "trophies"),
        ("placements", "placements"),
        ("routines", "routines"),
        ("activities", "activities"),
        ("strings", "strings"),
        ("chapters", "chapters"),
        ("triggers", "triggers"),
    )
    ui_collections = (
        ("ui_screens", "ui_screens"),
        ("screens", "ui_screens"),
        ("ui_themes", "ui_themes"),
        ("themes", "ui_themes"),
    )

    def register_needed(raw: Any, key: str, domain: str) -> None:
        if not isinstance(raw, dict) or not needed_targets:
            return
        entries = raw.get(key)
        if isinstance(entries, list):
            for item in entries:
                if isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"]:
                    cid = canonical_alias_id(item["id"])
                    if cid in needed_targets:
                        id_to_domain[cid] = domain
        elif isinstance(entries, dict):
            for k in entries:
                if isinstance(k, str) and k:
                    cid = canonical_alias_id(k)
                    if cid in needed_targets:
                        id_to_domain[cid] = domain

    bytes_read = 0
    for mod_dir in mod_dirs:
        if bytes_read >= max_bytes:
            break
        manifest_data: dict[str, Any] | None = None
        manifest_path = mod_dir / "mod.json"
        if manifest_path.is_file():
            try:
                loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    manifest_data = loaded
            except (OSError, ValueError):
                manifest_data = None
        for fpath in _collect_manifest_json_files(mod_dir, manifest_data, "data", "data"):
            try:
                fsize = fpath.stat().st_size
            except OSError:
                continue
            if bytes_read + fsize > max_bytes:
                continue
            bytes_read += fsize
            try:
                raw = json.loads(fpath.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if need_rules_id and isinstance(raw, dict):
                rules_val = raw.get("rules")
                if (
                    isinstance(rules_val, dict)
                    and isinstance(rules_val.get("id"), str)
                    and rules_val["id"].strip()
                ):
                    active_rules_id = canonical_alias_id(rules_val["id"].strip())
            if needed_targets:
                for key, domain in collection_domains:
                    register_needed(raw, key, domain)
        if needed_targets:
            for fpath in _collect_manifest_json_files(mod_dir, manifest_data, "ui", "ui"):
                try:
                    fsize = fpath.stat().st_size
                except OSError:
                    continue
                if bytes_read + fsize > max_bytes:
                    continue
                bytes_read += fsize
                try:
                    raw = json.loads(fpath.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                for key, domain in ui_collections:
                    register_needed(raw, key, domain)
    return id_to_domain, active_rules_id


def _expand_patch_fields(
    domain: str,
    op: str,
    entry: dict[str, Any],
    *,
    max_fields: int | None = None,
) -> list[tuple[str, str]]:
    """Expand a single JSON patch entry into `(field_path, op)` tuples matching C++ `ContentRegistry`."""
    if max_fields is not None and max_fields <= 0:
        return []
    if op == "remove":
        return [("*", op)]
    if op == "disable":
        return [("disabled", op)]
    if op == "add_ingredient":
        src = entry.get("value") if isinstance(entry.get("value"), dict) else entry
        item_id = src.get("item") if isinstance(src, dict) and isinstance(src.get("item"), str) else ""
        norm_id = canonical_alias_id(item_id) if item_id else ""
        return [(f"ingredients[{norm_id}]" if norm_id else "ingredients", op)]
    if op == "remove_ingredient":
        rem_id = entry.get("item") if isinstance(entry.get("item"), str) else ""
        if not rem_id and isinstance(entry.get("value"), str):
            rem_id = entry["value"]
        norm_id = canonical_alias_id(rem_id) if rem_id else ""
        return [(f"ingredients[{norm_id}]" if norm_id else "ingredients", op)]
    if op in ("array_add", "array_remove"):
        field_name = entry.get("field")
        if isinstance(field_name, str) and field_name:
            return [(field_name, op)]
        return []

    out: list[tuple[str, str]] = []

    def emit(field_path: str, val: Any) -> None:
        if max_fields is not None and len(out) >= max_fields:
            return
        if op == "merge" and _should_expand_merge_sub_object(field_path, val):
            for sub_key, sub_val in val.items():
                if max_fields is not None and len(out) >= max_fields:
                    break
                emit(f"{field_path}.{sub_key}", sub_val)
            return
        if domain == "strings" and field_path == "text" and isinstance(val, str):
            out.append(("text.default", op))
            return
        out.append((field_path, op))

    if isinstance(entry.get("field"), str) and entry["field"]:
        if "value" in entry:
            emit(entry["field"], entry["value"])
        return out

    set_obj = entry.get("set")
    if set_obj is None and op == "set":
        set_obj = entry.get("value")
    if domain == "guilds" and isinstance(set_obj, list):
        target_str = str(entry.get("target", "")).lower()
        fp = "monster_attitudes" if "monster" in target_str else "attitudes"
        return [(fp, op)]
    if isinstance(set_obj, dict):
        for k, v in set_obj.items():
            if max_fields is not None and len(out) >= max_fields:
                break
            if isinstance(k, str) and k:
                emit(k, v)
    return out


def _field_ancestors(field_path: str) -> list[str]:
    """Return bounded proper ancestor prefixes of `field_path` split on `.` and `[`."""
    bounded = field_path[:MAX_PATCH_FIELD_LEN]
    ancestors: list[str] = []
    for idx, ch in enumerate(bounded):
        if idx > 0 and ch in (".", "["):
            ancestors.append(bounded[:idx])
            if len(ancestors) >= MAX_PATCH_FIELD_DEPTH:
                break
    return ancestors


def _record_last_two_mods(
    bucket: list[tuple[str, str, int]],
    mod_id: str,
    field_path: str,
    order: int,
) -> None:
    """Keep at most the 2 most-recent distinct mods editing a node/subtree (O(1) memory & lookup)."""
    filtered = [row for row in bucket if row[0] != mod_id]
    filtered.insert(0, (mod_id, field_path, order))
    del filtered[2:]
    bucket[:] = filtered


def scan_patch_provenance(
    ordered_mod_dirs: Iterable[tuple[str, Path]],
    active_game_dir: Path | None = None,
    *,
    max_edits: int = MAX_PATCH_PROVENANCE_EDITS,
) -> PatchDiagnostics:
    """Statically scan `patches/*.json` in load order with C++ `ContentRegistry` parity.

    Uses O(depth) indexed prefix/subtree lookup, bounded field length/depth, lazy bounded
    domain inference, and caps total tracked edits (`max_edits`).
    """
    addon_list = list(ordered_mod_dirs)
    mod_list: list[tuple[str, Path]] = []
    if active_game_dir is not None and active_game_dir.is_dir():
        game_resolved = active_game_dir.resolve()
        game_id = active_game_dir.name
        game_manifest_path = active_game_dir / "mod.json"
        if game_manifest_path.is_file():
            try:
                gdata = json.loads(game_manifest_path.read_text(encoding="utf-8"))
                if isinstance(gdata, dict) and isinstance(gdata.get("id"), str) and gdata["id"].strip():
                    game_id = gdata["id"].strip()
            except (OSError, ValueError):
                pass
        already_present = any(
            mid == game_id or p.resolve() == game_resolved for mid, p in addon_list
        )
        if not already_present:
            mod_list.append((game_id, active_game_dir))
    mod_list.extend(addon_list)

    # First collect bounded patch entries so we only run bounded domain/rules inference when needed.
    collected_entries: list[tuple[str, str, str, str, dict[str, Any]]] = []
    needed_targets: set[str] = set()
    need_rules_id = False
    estimated_edits = 0

    for mod_id, mod_dir in mod_list:
        if estimated_edits >= max_edits:
            break
        manifest_data: dict[str, Any] | None = None
        manifest_path = mod_dir / "mod.json"
        if manifest_path.is_file():
            try:
                loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    manifest_data = loaded
            except (OSError, ValueError):
                manifest_data = None
        for pfile in _collect_patch_files(mod_dir, manifest_data):
            if estimated_edits >= max_edits:
                break
            try:
                if pfile.stat().st_size > MAX_PATCH_FILE_BYTES:
                    continue
                doc = json.loads(pfile.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(doc, dict) or not isinstance(doc.get("patches"), list):
                continue
            for entry in doc["patches"]:
                if estimated_edits >= max_edits:
                    break
                if not isinstance(entry, dict):
                    continue
                op_raw = entry.get("op", "merge")
                op = op_raw if isinstance(op_raw, str) else "merge"
                if op not in _KNOWN_PATCH_OPS:
                    continue
                domain_hint = entry.get("domain", "")
                if not isinstance(domain_hint, str):
                    domain_hint = ""
                raw_target = entry.get("target", "")
                if not isinstance(raw_target, str):
                    raw_target = ""
                if not raw_target and domain_hint != "rules":
                    continue
                collected_entries.append((mod_id, op, domain_hint, raw_target, entry))
                prelim_dom, prelim_tid = _normalize_patch_target(domain_hint, raw_target)
                if prelim_dom == "rules":
                    need_rules_id = True
                elif not prelim_dom and op not in ("add_ingredient", "remove_ingredient") and prelim_tid:
                    needed_targets.add(prelim_tid)
                estimated_edits += 1

    if not collected_entries:
        return PatchDiagnostics()

    inferred_domains, active_rules_id = _infer_target_domains_and_rules_id(
        (p for _, p in mod_list),
        needed_targets,
        need_rules_id,
    )

    provenance: list[PatchProvenanceEntry] = []
    conflicts: list[PatchConflictEntry] = []
    target_exact: dict[tuple[str, str], dict[str, tuple[str, int]]] = {}
    target_children: dict[tuple[str, str], dict[str, list[tuple[str, str, int]]]] = {}
    target_any: dict[tuple[str, str], list[tuple[str, str, int]]] = {}
    order = 0

    for mod_id, op, domain_hint, raw_target, entry in collected_entries:
        if order >= max_edits:
            break
        domain, target_id = _normalize_patch_target(domain_hint, raw_target, active_rules_id=active_rules_id)
        if not domain:
            if op in ("add_ingredient", "remove_ingredient"):
                domain = "recipes"
            else:
                domain = inferred_domains.get(target_id, "")
        if not domain:
            lower_tid = target_id.lower()
            if ":it" in lower_tid or lower_tid.startswith("it"):
                domain = "items"
            else:
                domain = "unknown"

        expanded = _expand_patch_fields(domain, op, entry, max_fields=max_edits - order)
        key = (domain, target_id)
        exact_map = target_exact.setdefault(key, {})
        child_map = target_children.setdefault(key, {})
        any_list = target_any.setdefault(key, [])

        for raw_field_path, field_op in expanded:
            if order >= max_edits:
                break
            order += 1
            field_path = raw_field_path[:MAX_PATCH_FIELD_LEN]
            ancestors = _field_ancestors(field_path) if field_path != "*" else []

            same_stop_order = -1
            best_other_order = -1
            prev_mod = ""
            prev_field = ""

            check_exact_fields = ["*", field_path, *ancestors] if field_path != "*" else ["*"]
            for cf in check_exact_fields:
                hit = exact_map.get(cf)
                if hit is None:
                    continue
                hit_mod, hit_order = hit
                if hit_mod == mod_id:
                    if hit_order > same_stop_order:
                        same_stop_order = hit_order
                elif hit_order > best_other_order:
                    best_other_order = hit_order
                    prev_mod = hit_mod
                    prev_field = cf

            desc_candidates = any_list if field_path == "*" else child_map.get(field_path, ())
            for d_mod, d_field, d_order in desc_candidates:
                if d_mod != mod_id and d_order > best_other_order:
                    best_other_order = d_order
                    prev_mod = d_mod
                    prev_field = d_field

            overwrote = best_other_order > same_stop_order and bool(prev_mod)

            provenance.append(
                PatchProvenanceEntry(
                    domain=domain,
                    target_id=target_id,
                    field=field_path,
                    mod_id=mod_id,
                    op=field_op,
                    order=order,
                    previous_mod_id=prev_mod if overwrote else "",
                    overwrote_previous=overwrote,
                )
            )
            if overwrote and prev_mod != mod_id:
                conflicts.append(
                    PatchConflictEntry(
                        domain=domain,
                        target_id=target_id,
                        field=field_path,
                        previous_field=prev_field,
                        previous_mod_id=prev_mod,
                        mod_id=mod_id,
                        op=field_op,
                        order=order,
                    )
                )

            exact_map[field_path] = (mod_id, order)
            _record_last_two_mods(any_list, mod_id, field_path, order)
            for anc in ancestors:
                _record_last_two_mods(child_map.setdefault(anc, []), mod_id, field_path, order)

    return PatchDiagnostics(
        provenance=provenance,
        conflicts=conflicts,
        total_edits=len(provenance),
        conflict_count=len(conflicts),
    )


def inspect_mods(
    mods_dir: Path,
    disabled: Iterable[str] = (),
    *,
    master_enabled: bool = True,
    include_games: bool = False,
    active_game_dir: Path | None = None,
) -> ModInventory:
    disabled_set = {m.strip() for m in disabled if m and m.strip()}
    discovered: dict[str, _ParsedManifest] = {}
    global_errors: list[str] = []

    if mods_dir.exists() and not mods_dir.is_dir():
        global_errors.append(
            f"Папка модов указывает на файл вместо каталога: {mods_dir}. "
            "Сбросьте «Папку модов» по умолчанию или выберите каталог."
        )
    elif mods_dir.is_dir():
        try:
            subdirs = sorted(p for p in mods_dir.iterdir() if p.is_dir())
        except OSError as err:
            global_errors.append(f"Не удалось прочитать папку модов {mods_dir}: {err}")
            subdirs = []
        for subdir in subdirs:
            manifest_path = subdir / "mod.json"
            if not manifest_path.is_file():
                continue
            try:
                raw = json.loads(manifest_path.read_text(encoding="utf-8"))
                parsed = _parse_manifest_dict(raw, subdir.name, subdir)
            except (OSError, ValueError, ModError) as err:
                global_errors.append(f"{subdir.name}/mod.json: {err}")
                continue
            if parsed.kind == "game" and not include_games:
                continue
            if parsed.id in discovered:
                global_errors.append(
                    f"Дублирующийся id мода '{parsed.id}' в папках "
                    f"'{discovered[parsed.id].path.name}' и '{subdir.name}'"
                )
                continue
            discovered[parsed.id] = parsed

    per_mod_errors: dict[str, list[str]] = {mid: [] for mid in discovered}
    active_ids = {mid for mid in discovered if mid not in disabled_set}

    for mid in sorted(active_ids):
        m = discovered[mid]
        for dep in m.dependencies:
            if dep not in discovered:
                msg = f"Требует отсутствующий мод '{dep}'"
                per_mod_errors[mid].append(msg)
                global_errors.append(f"{mid}: {msg}")
            elif dep in disabled_set:
                msg = f"Требует отключённый мод '{dep}'"
                per_mod_errors[mid].append(msg)
                global_errors.append(f"{mid}: {msg}")
        for conflict in m.conflicts:
            if conflict in active_ids and conflict != mid:
                msg = f"Конфликтует с включённым модом '{conflict}'"
                if msg not in per_mod_errors[mid]:
                    per_mod_errors[mid].append(msg)
                    global_errors.append(f"{mid}: {msg}")
                rev = f"Конфликтует с включённым модом '{mid}'"
                if rev not in per_mod_errors[conflict]:
                    per_mod_errors[conflict].append(rev)

    # Topological load order (Kahn's algorithm with lexicographic tie-breaking, matching C++ ContentRegistry).
    active_games = sorted(mid for mid in active_ids if discovered[mid].kind == "game")
    if len(active_games) > 1:
        msg = f"Одновременно включено несколько игровых пакетов (kind='game'): {', '.join(active_games)}"
        global_errors.append(msg)
        for mid in active_games:
            per_mod_errors[mid].append(msg)
    primary_game = active_games[0] if len(active_games) == 1 else None

    indegree: dict[str, int] = {mid: 0 for mid in active_ids}
    edges: dict[str, set[str]] = {mid: set() for mid in active_ids}
    for mid in active_ids:
        if primary_game is not None and mid != primary_game and mid not in edges[primary_game]:
            edges[primary_game].add(mid)
            indegree[mid] += 1
        if (
            "base_gothic" in active_ids
            and mid != "base_gothic"
            and mid != primary_game
            and mid not in edges["base_gothic"]
        ):
            edges["base_gothic"].add(mid)
            indegree[mid] += 1
        m = discovered[mid]
        for target in (*m.dependencies, *m.load_after):
            if target in active_ids and target != mid and mid not in edges[target]:
                edges[target].add(mid)
                indegree[mid] += 1

    ready = [mid for mid, deg in indegree.items() if deg == 0]
    heapq.heapify(ready)
    load_order: list[str] = []
    while ready:
        current = heapq.heappop(ready)
        load_order.append(current)
        for nxt in edges[current]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, nxt)

    cyclic = sorted(active_ids - set(load_order))
    if cyclic:
        msg = f"Циклическая зависимость модов: {', '.join(cyclic)}"
        global_errors.append(msg)
        for mid in cyclic:
            per_mod_errors[mid].append(msg)

    order_index = {mid: idx for idx, mid in enumerate(load_order)}
    ordered_ids = [*load_order, *cyclic, *sorted(mid for mid in discovered if mid in disabled_set)]
    ordered_dirs = [(mid, discovered[mid].path) for mid in load_order]
    patch_diag = scan_patch_provenance(ordered_dirs, active_game_dir=active_game_dir)
    patch_count_by_mod: dict[str, int] = {}
    conflict_count_by_mod: dict[str, int] = {}
    for p in patch_diag.provenance:
        patch_count_by_mod[p.mod_id] = patch_count_by_mod.get(p.mod_id, 0) + 1
    for c in patch_diag.conflicts:
        conflict_count_by_mod[c.mod_id] = conflict_count_by_mod.get(c.mod_id, 0) + 1
        if c.previous_mod_id and c.previous_mod_id != c.mod_id:
            conflict_count_by_mod[c.previous_mod_id] = conflict_count_by_mod.get(c.previous_mod_id, 0) + 1

    mods = [
        ModInfo(
            id=m.id,
            version=m.version,
            sdk_api=m.sdk_api,
            title=m.title,
            description=m.description,
            dependencies=m.dependencies,
            load_after=m.load_after,
            conflicts=m.conflicts,
            enabled=m.id in active_ids,
            load_order=order_index.get(m.id),
            has_content=m.has_content,
            path=str(m.path),
            errors=per_mod_errors[m.id],
            kind=m.kind,
            patch_count=patch_count_by_mod.get(m.id, 0),
            conflict_count=conflict_count_by_mod.get(m.id, 0),
        )
        for m in (discovered[mid] for mid in ordered_ids)
    ]
    return ModInventory(
        dir=mods_dir,
        enabled=master_enabled,
        mods=mods,
        load_order=load_order,
        errors=global_errors,
        patches=patch_diag,
    )


def toggle_mod(config: Config, mod_id: str, enabled: bool) -> list[str]:
    if not MOD_ID_RE.fullmatch(mod_id):
        raise ModError(f"Некорректный id мода: {mod_id!r}")
    disabled = set(config.settings.mods.disabled)
    if enabled:
        disabled.discard(mod_id)
    else:
        disabled.add(mod_id)
    updated = sorted(disabled)
    config.set("mods.disabled", updated)
    config.save()
    return updated


def normalize_sha256(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().lower()
    if not cleaned:
        return None
    if cleaned.startswith("sha256:"):
        cleaned = cleaned[len("sha256:") :].strip()
    if not SHA256_RE.fullmatch(cleaned):
        raise ModError("Некорректный SHA-256: ожидается 64 шестнадцатеричных символа")
    return cleaned


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(_DOWNLOAD_CHUNK_BYTES):
            h.update(chunk)
    return h.hexdigest()


def _validate_zip_member(info: zipfile.ZipInfo) -> PurePosixPath:
    name = info.filename
    if not name or "\0" in name or "\\" in name:
        raise ModError(f"Небезопасный путь в архиве: {name!r}")
    if (info.external_attr >> 16) & 0o170000 == 0o120000:
        raise ModError(f"Символические ссылки в архивах модов запрещены: {name!r}")
    rel = PurePosixPath(name)
    if rel.is_absolute() or any(part in ("..", "") or ":" in part for part in rel.parts):
        raise ModError(f"Небезопасный путь в архиве: {name!r}")
    return rel


def _read_and_validate_archive(
    archive_path: Path,
    *,
    expected_sha256: str | None = None,
) -> tuple[_ParsedManifest, list[tuple[PurePosixPath, bytes]], str, int]:
    archive_path = archive_path.expanduser()
    if not archive_path.is_file():
        raise ModError(f"Файл архива не найден: {archive_path}")

    expected = normalize_sha256(expected_sha256)
    digest = sha256_file(archive_path)
    if expected is not None and digest != expected:
        raise ModError(
            f"Несовпадение SHA-256 для '{archive_path.name}': "
            f"ожидалось {expected[:16]}…, получено {digest[:16]}…"
        )
    size_bytes = archive_path.stat().st_size

    try:
        zf_ctx = zipfile.ZipFile(archive_path, "r")
    except (OSError, zipfile.BadZipFile) as err:
        raise ModError(f"Не удалось открыть архив мода '{archive_path.name}': {err}") from None

    with zf_ctx as zf:
        files: list[tuple[zipfile.ZipInfo, PurePosixPath]] = []
        total_size = 0
        for info in zf.infolist():
            if info.is_dir():
                _validate_zip_member(info)
                continue
            rel = _validate_zip_member(info)
            total_size += info.file_size
            if total_size > MAX_ARCHIVE_UNCOMPRESSED_BYTES:
                raise ModError("Архив мода превышает допустимый размер (512 МБ)")
            ext = rel.suffix.lower()
            if ext in FORBIDDEN_PACK_EXTS:
                raise ModError(f"Архив содержит запрещённый формат файла ({ext}): {rel.as_posix()}")
            files.append((info, rel))

        if not files:
            raise ModError("Архив мода пуст")

        root_manifest = next((rel for _, rel in files if rel.parts == ("mod.json",)), None)
        nested_manifests = [rel for _, rel in files if len(rel.parts) == 2 and rel.parts[1] == "mod.json"]
        if root_manifest is not None:
            strip_prefix: str | None = None
            manifest_rel = root_manifest
        elif len(nested_manifests) == 1:
            strip_prefix = nested_manifests[0].parts[0]
            manifest_rel = nested_manifests[0]
            if any(rel.parts[0] != strip_prefix for _, rel in files):
                raise ModError("Все файлы архива должны лежать внутри одной папки мода")
        elif len(nested_manifests) > 1:
            raise ModError("Архив содержит несколько mod.json; устанавливайте по одному моду за раз")
        else:
            raise ModError("В архиве не найден mod.json")

        try:
            manifest_data = json.loads(zf.read(manifest_rel.as_posix()).decode("utf-8"))
        except Exception as err:
            raise ModError(f"Некорректный mod.json: {err}") from None
        parsed = _parse_manifest_dict(manifest_data, archive_path.name, archive_path.parent / "placeholder")

        # Validate all JSON files in the archive before writing to disk.
        extracted: list[tuple[PurePosixPath, bytes]] = []
        for info, rel in files:
            dest_rel = PurePosixPath(*rel.parts[1:]) if strip_prefix is not None else rel
            if not dest_rel.parts:
                continue
            payload = zf.read(info)
            if dest_rel.suffix.lower() == ".json":
                try:
                    json.loads(payload.decode("utf-8"))
                except Exception as err:
                    raise ModError(f"Некорректный JSON '{dest_rel.as_posix()}': {err}") from None
            extracted.append((dest_rel, payload))

    return parsed, extracted, digest, size_bytes


def verify_archive(archive_path: Path, *, expected_sha256: str | None = None) -> ArchiveMeta:
    parsed, extracted, digest, size_bytes = _read_and_validate_archive(
        archive_path, expected_sha256=expected_sha256
    )
    return ArchiveMeta(
        id=parsed.id,
        version=parsed.version,
        sdk_api=parsed.sdk_api,
        title=parsed.title,
        description=parsed.description,
        sha256=digest,
        size_bytes=size_bytes,
        file_count=len(extracted),
    )


def install_archive(
    archive_path: Path,
    mods_dir: Path,
    *,
    expected_sha256: str | None = None,
) -> ModInfo:
    parsed, extracted, _digest, _size = _read_and_validate_archive(
        archive_path, expected_sha256=expected_sha256
    )

    ensure_mods_dir(mods_dir)
    target = mods_dir / parsed.id
    staging = mods_dir / f".install-{parsed.id}-{os.getpid()}"
    backup = mods_dir / f".backup-{parsed.id}-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    if backup.exists():
        shutil.rmtree(backup)

    try:
        staging.mkdir(parents=True, exist_ok=True)
        for dest_rel, payload in extracted:
            out_file = staging / Path(*dest_rel.parts)
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(payload)
        if target.exists():
            os.replace(target, backup)
        os.replace(staging, target)
    except Exception as err:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        if backup.exists() and not target.exists():
            os.replace(backup, target)
        raise ModError(f"Не удалось установить мод '{parsed.id}': {err}") from None
    else:
        if backup.exists():
            shutil.rmtree(backup, ignore_errors=True)

    inventory = inspect_mods(mods_dir, include_games=(parsed.kind == "game"))
    installed = next((m for m in inventory.mods if m.id == parsed.id), None)
    if installed is None:
        raise ModError(f"Мод '{parsed.id}' установлен, но не прошёл повторную проверку")
    return installed


def install_from_url(
    url: str,
    mods_dir: Path,
    *,
    expected_sha256: str | None = None,
    timeout_s: float = 30.0,
    max_bytes: int = MAX_ARCHIVE_DOWNLOAD_BYTES,
    _opener: Callable[..., Any] | None = None,
) -> tuple[ModInfo, str]:
    cleaned_url = url.strip()
    parts = urlsplit(cleaned_url)
    if parts.scheme.lower() != "https" or not parts.netloc:
        raise ModError("Поддерживаются только защищённые ссылки https:// на архив .gmod или .zip")
    expected = normalize_sha256(expected_sha256)

    ensure_mods_dir(mods_dir)
    tmp_path = mods_dir / f".download-{os.getpid()}-{os.urandom(4).hex()}.gmod"
    opener = _opener or urllib.request.urlopen
    req = urllib.request.Request(
        cleaned_url,
        headers={"User-Agent": "GothicAI-Launcher/1.3"},
    )
    h = hashlib.sha256()
    written = 0
    try:
        try:
            resp_ctx = opener(req, timeout=timeout_s)
        except urllib.error.HTTPError as err:
            raise ModError(f"Сервер вернул ошибку HTTP {err.code} при скачивании мода") from None
        except urllib.error.URLError as err:
            raise ModError(f"Не удалось скачать архив мода: {err.reason}") from None
        except OSError as err:
            raise ModError(f"Не удалось скачать архив мода: {err}") from None

        with resp_ctx as resp:
            headers = getattr(resp, "headers", None)
            if headers is not None:
                cl_raw = headers.get("Content-Length")
                if cl_raw is not None:
                    try:
                        if int(cl_raw) > max_bytes:
                            raise ModError(
                                f"Размер архива превышает лимит скачивания ({max_bytes // (1024 * 1024)} МБ)"
                            )
                    except ValueError:
                        pass
            with tmp_path.open("wb") as out:
                while True:
                    chunk = resp.read(_DOWNLOAD_CHUNK_BYTES)
                    if not chunk:
                        break
                    written += len(chunk)
                    if written > max_bytes:
                        raise ModError(
                            f"Размер скачиваемого архива превышает лимит ({max_bytes // (1024 * 1024)} МБ)"
                        )
                    h.update(chunk)
                    out.write(chunk)

        digest = h.hexdigest()
        if expected is not None and digest != expected:
            raise ModError(f"Несовпадение SHA-256: ожидалось {expected[:16]}…, получено {digest[:16]}…")
        installed = install_archive(tmp_path, mods_dir, expected_sha256=digest)
        return installed, digest
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _locate_mod_dir(mod_id: str, mods_dir: Path) -> Path:
    if not MOD_ID_RE.fullmatch(mod_id):
        raise ModError(f"Некорректный id мода: {mod_id!r}")
    if not mods_dir.is_dir():
        raise ModError(f"Мод '{mod_id}' не найден")

    root_resolved = mods_dir.resolve()
    target: Path | None = None
    direct = mods_dir / mod_id
    if direct.is_dir() and (direct / "mod.json").is_file():
        target = direct
    else:
        for subdir in sorted(p for p in mods_dir.iterdir() if p.is_dir()):
            manifest_path = subdir / "mod.json"
            if not manifest_path.is_file():
                continue
            try:
                raw = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(raw, dict) and raw.get("id") == mod_id:
                target = subdir
                break

    if target is None:
        raise ModError(f"Мод '{mod_id}' не найден в {mods_dir}")
    resolved = target.resolve()
    if resolved.parent != root_resolved:
        raise ModError(f"Отказ доступа к пути вне папки модов: {target}")
    return resolved


def export_mod(mod_id: str, mods_dir: Path, out_path: Path) -> ExportResult:
    mod_dir = _locate_mod_dir(mod_id, mods_dir)
    manifest_path = mod_dir / "mod.json"
    try:
        manifest_raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as err:
        raise ModError(f"Некорректный mod.json у '{mod_id}': {err}") from None
    parsed = _parse_manifest_dict(manifest_raw, mod_dir.name, mod_dir)

    files: list[Path] = []
    for path in sorted(mod_dir.rglob("*")):
        if path.is_symlink():
            raise ModError(f"Символические ссылки в моде запрещены: {path.relative_to(mod_dir)}")
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        if ext in FORBIDDEN_PACK_EXTS:
            raise ModError(f"Мод содержит запрещённый формат файла ({ext}): {path.relative_to(mod_dir)}")
        if ext == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except Exception as err:
                raise ModError(f"Некорректный JSON '{path.relative_to(mod_dir)}': {err}") from None
        files.append(path)

    out_path = out_path.expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_zip = out_path.parent / f".export-{parsed.id}-{os.getpid()}.tmp"
    try:
        with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for path in files:
                rel = f"{parsed.id}/{path.relative_to(mod_dir).as_posix()}"
                zi = zipfile.ZipInfo(rel, date_time=DETERMINISTIC_ZIP_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                zf.writestr(zi, path.read_bytes())
        os.replace(tmp_zip, out_path)
    except Exception as err:
        if tmp_zip.exists():
            tmp_zip.unlink(missing_ok=True)
        raise ModError(f"Не удалось экспортировать мод '{parsed.id}': {err}") from None

    digest = sha256_file(out_path)
    return ExportResult(
        id=parsed.id,
        version=parsed.version,
        path=str(out_path),
        sha256=digest,
        size_bytes=out_path.stat().st_size,
    )


def remove_mod(mod_id: str, mods_dir: Path) -> None:
    resolved = _locate_mod_dir(mod_id, mods_dir)
    shutil.rmtree(resolved)
