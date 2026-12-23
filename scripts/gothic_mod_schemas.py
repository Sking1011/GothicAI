#!/usr/bin/env python3
"""Standalone JSON Schema (Draft 2020-12 subset) validator for GothicAI Modkit SDK v4.

Validates `mod.json`, all 21 `data/*.json` domains, `patches/*.json`, `ui/*.json`,
M1 media/system JSONs (`sfx`, `music`, `vfx`, `particles`, `cameras`, `fight_ai`,
`meshes`, `materials`, `fonts`), `ai/*.json` (`WorldPack`), and `catalog.json`
without requiring external Python packages.
"""

from __future__ import annotations

import fnmatch
import json
import re
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMAS_DIR = REPO_ROOT / "sdk" / "v4" / "schemas"
DEFAULT_MAX_ERRORS = 50


@lru_cache(maxsize=512)
def _compile_regex(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern)


@lru_cache(maxsize=128)
def _load_json_cached(path_str: str) -> Any:
    return json.loads(Path(path_str).read_text(encoding="utf-8"))


def load_schema_index(schemas_dir: Path | None = None) -> dict[str, Any]:
    root = (schemas_dir or DEFAULT_SCHEMAS_DIR).resolve()
    index_path = root / "index.json"
    if not index_path.is_file():
        raise FileNotFoundError(f"schema index not found: {index_path}")
    data = _load_json_cached(str(index_path))
    if not isinstance(data, dict):
        raise ValueError(f"{index_path}: schema index must be a JSON object")
    return data


def load_schema(schema_rel: str, schemas_dir: Path | None = None) -> dict[str, Any]:
    root = (schemas_dir or DEFAULT_SCHEMAS_DIR).resolve()
    path = (root / schema_rel).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"schema path escapes schemas root: {schema_rel!r}") from exc
    if not path.is_file():
        raise FileNotFoundError(f"schema file not found: {path}")
    data = _load_json_cached(str(path))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: JSON schema must be an object")
    return data


def _type_name(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "boolean"
    if isinstance(val, int):
        return "integer"
    if isinstance(val, float):
        return "number"
    if isinstance(val, str):
        return "string"
    if isinstance(val, list):
        return "array"
    if isinstance(val, dict):
        return "object"
    return type(val).__name__


def _matches_type(val: Any, expected: str) -> bool:
    if expected == "null":
        return val is None
    if expected == "boolean":
        return isinstance(val, bool)
    if expected == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if expected == "string":
        return isinstance(val, str)
    if expected == "array":
        return isinstance(val, list)
    if expected == "object":
        return isinstance(val, dict)
    return True


def _resolve_ref(ref: str, root_schema: dict[str, Any]) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"unsupported external $ref: {ref!r}")
    node: Any = root_schema
    for raw_part in ref[2:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            raise ValueError(f"unresolvable $ref: {ref!r}")
        node = node[part]
    if not isinstance(node, dict):
        raise ValueError(f"$ref target is not an object schema: {ref!r}")
    return node


def _validate_node(
    val: Any,
    schema: dict[str, Any],
    root_schema: dict[str, Any],
    path: str,
    label: str,
    errors: list[str],
    max_errors: int,
) -> None:
    if len(errors) >= max_errors:
        return

    if "$ref" in schema:
        target = _resolve_ref(str(schema["$ref"]), root_schema)
        _validate_node(val, target, root_schema, path, label, errors, max_errors)
        if len(schema) == 1 or len(errors) >= max_errors:
            return

    if "const" in schema:
        const_val = schema["const"]
        if type(val) is not type(const_val) or val != const_val:
            errors.append(f"{label}: {path}: expected {const_val!r}, got {val!r}")
            return

    if "enum" in schema:
        allowed = schema["enum"]
        if not any(type(val) is type(a) and val == a for a in allowed):
            errors.append(f"{label}: {path}: invalid value {val!r}; expected one of {allowed!r}")
            return

    expected_type = schema.get("type")
    if expected_type is not None:
        if isinstance(expected_type, str):
            if not _matches_type(val, expected_type):
                errors.append(f"{label}: {path}: expected {expected_type}, got {_type_name(val)}")
                return
        elif isinstance(expected_type, list):
            if not any(_matches_type(val, t) for t in expected_type):
                joined = " | ".join(expected_type)
                errors.append(f"{label}: {path}: expected {joined}, got {_type_name(val)}")
                return

    if isinstance(val, str):
        min_len = schema.get("minLength")
        if isinstance(min_len, int) and len(val) < min_len:
            errors.append(f"{label}: {path}: string shorter than minLength {min_len}")
        max_len = schema.get("maxLength")
        if isinstance(max_len, int) and len(val) > max_len:
            errors.append(f"{label}: {path}: string longer than maxLength {max_len}")
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and not _compile_regex(pattern).search(val):
            errors.append(f"{label}: {path}: value {val!r} does not match pattern {pattern!r}")

    if isinstance(val, (int, float)) and not isinstance(val, bool):
        minimum = schema.get("minimum")
        if isinstance(minimum, (int, float)) and val < minimum:
            errors.append(f"{label}: {path}: value {val} is less than minimum {minimum}")
        maximum = schema.get("maximum")
        if isinstance(maximum, (int, float)) and val > maximum:
            errors.append(f"{label}: {path}: value {val} exceeds maximum {maximum}")
        ex_min = schema.get("exclusiveMinimum")
        if isinstance(ex_min, (int, float)) and val <= ex_min:
            errors.append(f"{label}: {path}: value {val} must be > {ex_min}")
        ex_max = schema.get("exclusiveMaximum")
        if isinstance(ex_max, (int, float)) and val >= ex_max:
            errors.append(f"{label}: {path}: value {val} must be < {ex_max}")

    if isinstance(val, list):
        min_items = schema.get("minItems")
        if isinstance(min_items, int) and len(val) < min_items:
            errors.append(f"{label}: {path}: array has {len(val)} items, minimum is {min_items}")
        max_items = schema.get("maxItems")
        if isinstance(max_items, int) and len(val) > max_items:
            errors.append(f"{label}: {path}: array has {len(val)} items, maximum is {max_items}")
        prefix_items = schema.get("prefixItems")
        start_idx = 0
        if isinstance(prefix_items, list):
            for idx, sub in enumerate(prefix_items):
                if idx < len(val) and isinstance(sub, dict):
                    _validate_node(val[idx], sub, root_schema, f"{path}[{idx}]", label, errors, max_errors)
            start_idx = len(prefix_items)
        items_schema = schema.get("items")
        if isinstance(items_schema, dict):
            for idx in range(start_idx, len(val)):
                _validate_node(val[idx], items_schema, root_schema, f"{path}[{idx}]", label, errors, max_errors)
                if len(errors) >= max_errors:
                    return
        elif items_schema is False and len(val) > start_idx:
            errors.append(f"{label}: {path}: unexpected additional array items beyond index {start_idx}")

    if isinstance(val, dict):
        min_props = schema.get("minProperties")
        if isinstance(min_props, int) and len(val) < min_props:
            errors.append(f"{label}: {path}: object has {len(val)} properties, minimum is {min_props}")
        max_props = schema.get("maxProperties")
        if isinstance(max_props, int) and len(val) > max_props:
            errors.append(f"{label}: {path}: object has {len(val)} properties, maximum is {max_props}")

        required = schema.get("required")
        if isinstance(required, list):
            for req in required:
                if req not in val:
                    errors.append(f"{label}: {path}: missing required property '{req}'")
                    if len(errors) >= max_errors:
                        return

        dep_req = schema.get("dependentRequired")
        if isinstance(dep_req, dict):
            for trigger_key, req_keys in dep_req.items():
                if trigger_key in val and isinstance(req_keys, list):
                    for rk in req_keys:
                        if rk not in val:
                            errors.append(
                                f"{label}: {path}: property '{trigger_key}' requires property '{rk}'"
                            )

        props = schema.get("properties")
        pat_props = schema.get("patternProperties")
        addl = schema.get("additionalProperties", True)

        for key, child_val in val.items():
            matched = False
            child_path = f"{path}.{key}"
            if isinstance(props, dict) and key in props:
                matched = True
                if isinstance(props[key], dict):
                    _validate_node(child_val, props[key], root_schema, child_path, label, errors, max_errors)
            if isinstance(pat_props, dict):
                for pat, pschema in pat_props.items():
                    if _compile_regex(pat).search(key):
                        matched = True
                        if isinstance(pschema, dict):
                            _validate_node(child_val, pschema, root_schema, child_path, label, errors, max_errors)
            if not matched:
                if addl is False:
                    errors.append(f"{label}: {child_path}: unexpected property '{key}'")
                elif isinstance(addl, dict):
                    _validate_node(child_val, addl, root_schema, child_path, label, errors, max_errors)
            if len(errors) >= max_errors:
                return

    if "allOf" in schema and isinstance(schema["allOf"], list):
        for sub in schema["allOf"]:
            if isinstance(sub, dict):
                _validate_node(val, sub, root_schema, path, label, errors, max_errors)
                if len(errors) >= max_errors:
                    return

    if "anyOf" in schema and isinstance(schema["anyOf"], list):
        branch_errors: list[list[str]] = []
        matched_any = False
        for sub in schema["anyOf"]:
            if not isinstance(sub, dict):
                continue
            sub_errs: list[str] = []
            _validate_node(val, sub, root_schema, path, label, sub_errs, max_errors=5)
            if not sub_errs:
                matched_any = True
                break
            branch_errors.append(sub_errs)
        if not matched_any:
            hint = branch_errors[0][0] if branch_errors and branch_errors[0] else "no matching variant"
            errors.append(f"{label}: {path}: value does not match any allowed schema ({hint})")
            return

    if "oneOf" in schema and isinstance(schema["oneOf"], list):
        matches = 0
        first_err: str | None = None
        for sub in schema["oneOf"]:
            if not isinstance(sub, dict):
                continue
            sub_errs: list[str] = []
            _validate_node(val, sub, root_schema, path, label, sub_errs, max_errors=5)
            if not sub_errs:
                matches += 1
            elif first_err is None:
                first_err = sub_errs[0]
        if matches != 1:
            detail = first_err if matches == 0 and first_err else f"matched {matches} variants, expected 1"
            errors.append(f"{label}: {path}: value does not match oneOf constraint ({detail})")
            return

    if "not" in schema and isinstance(schema["not"], dict):
        sub_errs = []
        _validate_node(val, schema["not"], root_schema, path, label, sub_errs, max_errors=1)
        if not sub_errs:
            errors.append(f"{label}: {path}: value matches forbidden 'not' schema")
            return

    if "if" in schema and isinstance(schema["if"], dict):
        cond_errs: list[str] = []
        _validate_node(val, schema["if"], root_schema, path, label, cond_errs, max_errors=1)
        if not cond_errs:
            if "then" in schema and isinstance(schema["then"], dict):
                _validate_node(val, schema["then"], root_schema, path, label, errors, max_errors)
        else:
            if "else" in schema and isinstance(schema["else"], dict):
                _validate_node(val, schema["else"], root_schema, path, label, errors, max_errors)


def validate_instance(
    data: Any,
    schema: dict[str, Any],
    *,
    label: str = "<input>",
    max_errors: int = DEFAULT_MAX_ERRORS,
) -> list[str]:
    errors: list[str] = []
    _validate_node(data, schema, schema, "$", label, errors, max_errors)
    return errors


def validate_with_schema_file(
    data: Any,
    schema_rel: str,
    *,
    label: str,
    schemas_dir: Path | None = None,
    max_errors: int = DEFAULT_MAX_ERRORS,
) -> list[str]:
    schema = load_schema(schema_rel, schemas_dir)
    return validate_instance(data, schema, label=label, max_errors=max_errors)


def is_base_cache_dir(mod_dir: Path, index: dict[str, Any]) -> bool:
    for marker in index.get("base_cache_ignore_files", []):
        if (mod_dir / marker).is_file():
            return True
    return False


def is_ignored_base_artifact(rel_posix: str, index: dict[str, Any]) -> bool:
    ignore_files = set(index.get("base_cache_ignore_files", []))
    if rel_posix in ignore_files:
        return True
    parts = PurePosixPath(rel_posix).parts
    for ign_dir in index.get("base_cache_ignore_dirs", []):
        ign_parts = PurePosixPath(ign_dir).parts
        if len(parts) >= len(ign_parts) and parts[: len(ign_parts)] == ign_parts:
            return True
    return False


def _match_media_schema(rel_posix: str, index: dict[str, Any]) -> str | None:
    media_globs = index.get("media_globs", {})
    if rel_posix in media_globs:
        return str(media_globs[rel_posix])
    for pattern, schema_rel in media_globs.items():
        if fnmatch.fnmatch(rel_posix, pattern):
            return str(schema_rel)
    return None


def resolve_data_schemas(rel_posix: str, payload: Any, index: dict[str, Any]) -> list[str]:
    """Determine schema file(s) for a `data/*.json` file by section keys and path."""
    matched: list[str] = []
    seen: set[str] = set()

    def add(srel: str) -> None:
        if srel not in seen:
            seen.add(srel)
            matched.append(srel)

    media_match = _match_media_schema(rel_posix, index)
    if media_match is not None:
        add(media_match)
        return matched

    if isinstance(payload, dict):
        section_map = index.get("data_sections", {})
        for key in payload:
            if key in section_map:
                add(str(section_map[key]))

    if not matched:
        data_files = index.get("data_files", {})
        if rel_posix in data_files:
            add(str(data_files[rel_posix]))
    return matched


def validate_catalog_schema(
    data: Any,
    *,
    label: str = "catalog.json",
    schemas_dir: Path | None = None,
) -> list[str]:
    index = load_schema_index(schemas_dir)
    return validate_with_schema_file(data, str(index["catalog"]), label=label, schemas_dir=schemas_dir)


def validate_mod_schemas(
    mod_dir: Path,
    manifest: dict[str, Any],
    *,
    schemas_dir: Path | None = None,
) -> list[str]:
    """Validate mod.json, data/*, patches/*, ui/*, M1 media JSONs, and ai/* against SDK v4 schemas."""
    index = load_schema_index(schemas_dir)
    errors: list[str] = []

    manifest_label = str(mod_dir / "mod.json")
    errors.extend(
        validate_with_schema_file(manifest, str(index["manifest"]), label=manifest_label, schemas_dir=schemas_dir)
    )

    validated_rels: set[str] = {"mod.json"}

    # 1. Manifest-declared data/*.json
    data_list = manifest.get("data", [])
    if isinstance(data_list, list):
        for rel in data_list:
            if not isinstance(rel, str):
                continue
            target = mod_dir / rel
            if not target.is_file():
                continue
            rel_posix = PurePosixPath(rel).as_posix()
            validated_rels.add(rel_posix)
            try:
                payload = json.loads(target.read_text(encoding="utf-8"))
            except Exception:
                continue  # JSON parse error already reported by caller
            if isinstance(payload, dict) and "vob_physics" in payload:
                errors.append(f"{target}: use placements or physics_rules in SDK 4")
            schema_rels = resolve_data_schemas(rel_posix, payload, index)
            for srel in schema_rels:
                errors.extend(
                    validate_with_schema_file(payload, srel, label=str(target), schemas_dir=schemas_dir)
                )

    # 2. Manifest-declared patches/*.json
    patches_list = manifest.get("patches", [])
    if isinstance(patches_list, list):
        patch_schema = str(index["patches"])
        for rel in patches_list:
            if not isinstance(rel, str):
                continue
            target = mod_dir / rel
            if not target.is_file():
                continue
            validated_rels.add(PurePosixPath(rel).as_posix())
            try:
                payload = json.loads(target.read_text(encoding="utf-8"))
            except Exception:
                continue
            errors.extend(
                validate_with_schema_file(payload, patch_schema, label=str(target), schemas_dir=schemas_dir)
            )

    # 3. Manifest-declared ui/*.json
    ui_list = manifest.get("ui", [])
    if isinstance(ui_list, list):
        ui_schema = str(index["ui"])
        for rel in ui_list:
            if not isinstance(rel, str):
                continue
            target = mod_dir / rel
            if not target.is_file():
                continue
            validated_rels.add(PurePosixPath(rel).as_posix())
            try:
                payload = json.loads(target.read_text(encoding="utf-8"))
            except Exception:
                continue
            errors.extend(
                validate_with_schema_file(payload, ui_schema, label=str(target), schemas_dir=schemas_dir)
            )

    # 4. M1 media/system JSON files (data/sfx.json, content/sfx.d/*.json, content/particles.d/*.json, ...)
    for pattern, schema_rel in index.get("media_globs", {}).items():
        if "*" in pattern:
            matches = sorted(mod_dir.glob(pattern))
        else:
            cand = mod_dir / pattern
            matches = [cand] if cand.is_file() else []
        for target in matches:
            if not target.is_file():
                continue
            rel_posix = target.relative_to(mod_dir).as_posix()
            if rel_posix in validated_rels:
                continue
            validated_rels.add(rel_posix)
            try:
                payload = json.loads(target.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{target}: invalid JSON ({exc})")
                continue
            errors.extend(
                validate_with_schema_file(payload, str(schema_rel), label=str(target), schemas_dir=schemas_dir)
            )
            if rel_posix.startswith("content/particles.d/") and not isinstance(payload, dict):
                errors.append(f"{target}: $: content/particles.d files must have a JSON object root with 'effects'")

    # 5. WorldPack ai/*.json (honors game.ai_pack if specified, defaults to ai/)
    ai_rel = "ai"
    game_cfg = manifest.get("game")
    if isinstance(game_cfg, dict) and isinstance(game_cfg.get("ai_pack"), str) and game_cfg["ai_pack"].strip():
        ai_rel = game_cfg["ai_pack"].strip()
    ai_dir = mod_dir / ai_rel
    if ai_dir.is_dir():
        ai_map = index.get("ai_files", {})
        for fname, schema_rel in sorted(ai_map.items()):
            target = ai_dir / fname
            if not target.is_file():
                continue
            try:
                payload = json.loads(target.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{target}: invalid JSON ({exc})")
                continue
            errors.extend(
                validate_with_schema_file(payload, str(schema_rel), label=str(target), schemas_dir=schemas_dir)
            )

    return errors
