"""Static patch provenance and conflict analysis for GothicAI mods.

Mirrors the engine's `ContentRegistry` patch normalization, bounded domain inference,
and field-level conflict detection.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAX_PATCH_PROVENANCE_EDITS = 4096
MAX_PATCH_FIELD_LEN = 256
MAX_PATCH_FIELD_DEPTH = 16
MAX_PATCH_FILE_BYTES = 2 * 1024 * 1024
MAX_INFER_JSON_BYTES = 4 * 1024 * 1024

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
