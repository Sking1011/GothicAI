"""Read the compiled placement table for offline inspection and layer authoring."""
import json
from pathlib import Path
from zlib import crc32


def placements(path: Path) -> list[dict]:
    rows = json.loads(path.read_text(encoding="utf-8"))["placements"]
    models = {}
    seen = set()
    for i, row in enumerate(rows):
        key = row["key"]
        if not isinstance(key, str) or not key or key in seen:
            raise ValueError(f"{path}: invalid or duplicate placement key {key!r}")
        seen.add(key)
        if row["parent"] != 0xffffffff and not 0 <= row["parent"] < i:
            raise ValueError(f"{path}: invalid transform parent for {key}")
        model = row.get("model") or {}
        if "ref" in model:
            model = models[model["ref"]]
            row["model"] = model
        elif "object_id" in model:
            models[model["object_id"]] = model
        row["visual_name"] = model.get("name", "")
    return rows


def groups(path: Path) -> list[dict]:
    """Index direct dependents for recipes that process a fixture and its lamps together."""
    rows = placements(path)
    roots = []
    for row in rows:
        key = row["key"]
        row["label"] = key.replace("/", "-")
        row["variation"] = crc32(key.encode()) & 0x0fffffff
        if row["parent"] == 0xffffffff:
            roots.append(row)
        else:
            rows[row["parent"]].setdefault("children", []).append(row)
    return roots
