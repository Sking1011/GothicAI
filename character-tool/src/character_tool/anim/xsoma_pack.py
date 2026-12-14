"""Package native X-SOMA clips into <content>/animations/xsoma/ (gothic-xsoma-animations v1).

Validates path safety, rejects BIP01* tracks, verifies bone names against HUM_RIG_SOMA.MDH.json,
optionally validates STEM:ANI keys against base HUMANS*.MSB.json, copies clip files into
<content>/animations/xsoma/, and deterministically merges the manifest.

Examples:
    # Pack from a JSON spec:
    python3 scripts/content/anim/xsoma_pack.py <content_dir> pack.json

    # Pack a single clip directly from CLI:
    python3 scripts/content/anim/xsoma_pack.py <content_dir> \\
        --key HUMANS:T_1HROLLF --file out/T_1HROLLF.json --clip T_1HROLLF \\
        --layer-mask full_body --fps 60 --blend-in-ms 80 --blend-out-ms 120

    # Remove (roll back) a clip key from a manifest:
    python3 scripts/content/anim/xsoma_pack.py <content_dir> --remove HUMANS:T_1HROLLF
"""
from __future__ import annotations

import argparse
import json
import shutil
import struct
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

ALLOWED_CLIP_EXTS = {".json", ".glb", ".parkourclips"}
MANIFEST_FORMAT = "gothic-xsoma-animations"
MANIFEST_VERSION = 1


def _is_safe_rel_path(rel: str) -> bool:
    if not rel or "\x00" in rel:
        return False
    p = Path(rel)
    if p.is_absolute():
        return False
    if len(rel) >= 2 and rel[1] == ":":
        return False
    for part in p.parts:
        if part in ("", ".", ".."):
            return False
    return p.suffix.lower() in ALLOWED_CLIP_EXTS


def _validate_clip_file(clip_path: Path, want_clip: Optional[str], rig_bones: Optional[Set[str]]) -> List[str]:
    """Validate a .json / .glb / .parkourclips clip file and return list of matched bone names."""
    if not clip_path.is_file():
        raise ValueError(f"clip file does not exist: {clip_path}")
    ext = clip_path.suffix.lower()
    if ext not in ALLOWED_CLIP_EXTS:
        raise ValueError(f"unsupported clip extension '{ext}' for {clip_path}")

    if ext == ".json":
        doc = json.loads(clip_path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict) or doc.get("format") != 1:
            raise ValueError(f"JSON clip must have format=1: {clip_path}")
        skel = doc.get("skeleton")
        clips = doc.get("clips")
        if not isinstance(skel, list) or not skel:
            raise ValueError(f"JSON clip missing skeleton: {clip_path}")
        if not isinstance(clips, list) or not clips:
            raise ValueError(f"JSON clip missing clips: {clip_path}")
        skel_bones = [str(n.get("name", "")) for n in skel]
        for b in skel_bones:
            if b.upper().startswith("BIP01"):
                raise ValueError(f"BIP01 bone '{b}' forbidden in X-SOMA clip: {clip_path}")
        selected = None
        if want_clip:
            want_u = want_clip.upper()
            for c in clips:
                if str(c.get("name", "")).upper() == want_u:
                    selected = c
                    break
            if selected is None:
                avail = [str(c.get("name", "")) for c in clips]
                raise ValueError(f"clip '{want_clip}' not found in {clip_path} (available: {avail})")
        else:
            selected = clips[0]
        track_bones = [str(t.get("bone", "")) for t in selected.get("tracks", [])]
        if not track_bones:
            raise ValueError(f"clip '{selected.get('name')}' has no tracks in {clip_path}")
        for b in track_bones:
            if b.upper().startswith("BIP01"):
                raise ValueError(f"BIP01 track '{b}' forbidden in X-SOMA clip: {clip_path}")
        if rig_bones is not None:
            matched = [b for b in track_bones if b.upper() in rig_bones]
            if not matched:
                raise ValueError(f"zero tracks in {clip_path} match target rig bones")
            return matched
        return track_bones

    if ext == ".glb":
        raw = clip_path.read_bytes()
        if len(raw) < 20:
            raise ValueError(f"truncated GLB file: {clip_path}")
        magic, version, _length = struct.unpack_from("<III", raw, 0)
        if magic != 0x46546C67 or version != 2:
            raise ValueError(f"invalid GLB header in {clip_path}")
        chunk_len, chunk_type = struct.unpack_from("<II", raw, 12)
        if chunk_type != 0x4E4F534A or 20 + chunk_len > len(raw):
            raise ValueError(f"missing GLB JSON chunk in {clip_path}")
        doc = json.loads(raw[20:20 + chunk_len].decode("utf-8"))
        nodes = doc.get("nodes", [])
        anims = doc.get("animations", [])
        if not anims:
            raise ValueError(f"GLB has no animations: {clip_path}")
        selected = None
        if want_clip:
            want_u = want_clip.upper()
            for a in anims:
                if str(a.get("name", "")).upper() == want_u:
                    selected = a
                    break
            if selected is None:
                avail = [str(a.get("name", "")) for a in anims]
                raise ValueError(f"clip '{want_clip}' not found in GLB {clip_path} (available: {avail})")
        else:
            selected = anims[0]
        track_bones: List[str] = []
        seen: Set[str] = set()
        for ch in selected.get("channels", []):
            ni = ch.get("target", {}).get("node")
            if ni is None or ni < 0 or ni >= len(nodes):
                continue
            bname = str(nodes[ni].get("name", ""))
            if bname.upper().startswith("BIP01"):
                raise ValueError(f"BIP01 channel '{bname}' forbidden in GLB {clip_path}")
            if bname and bname not in seen:
                seen.add(bname)
                track_bones.append(bname)
        if not track_bones:
            raise ValueError(f"GLB clip has no valid node channels: {clip_path}")
        if rig_bones is not None:
            matched = [b for b in track_bones if b.upper() in rig_bones]
            if not matched:
                raise ValueError(f"zero GLB channels in {clip_path} match target rig bones")
            return matched
        return track_bones

    # .parkourclips (SNET0001 header line + binary payload)
    with open(clip_path, "rb") as f:
        hdr_line = f.readline()
    hdr = json.loads(hdr_line.decode("utf-8"))
    if hdr.get("format") != "locomatch.v1":
        raise ValueError(f"unsupported motion bank format in {clip_path}: {hdr.get('format')}")
    bone_names = [str(b) for b in hdr.get("bone_names", [])]
    for b in bone_names:
        if b.upper().startswith("BIP01"):
            raise ValueError(f"BIP01 bone '{b}' forbidden in motion bank: {clip_path}")
    clip_names = [str(c) for c in hdr.get("clip_names", [])]
    if want_clip and want_clip.upper() not in {c.upper() for c in clip_names}:
        raise ValueError(f"clip '{want_clip}' not found in bank {clip_path} (available: {clip_names[:10]}...)")
    if rig_bones is not None:
        matched = [b for b in bone_names if b.upper() in rig_bones]
        if not matched:
            raise ValueError(f"zero bank bones in {clip_path} match target rig bones")
        return matched
    return bone_names


def _load_rig_bones(rig_path: Optional[Path]) -> Optional[Set[str]]:
    if rig_path is None or not rig_path.is_file():
        return None
    doc = json.loads(rig_path.read_text(encoding="utf-8"))
    nodes = doc.get("data", {}).get("nodes", [])
    return {str(n.get("name", "")).upper() for n in nodes if n.get("name")}


def _load_msb_keys(base_models_dir: Optional[Path]) -> Optional[Set[str]]:
    if base_models_dir is None or not base_models_dir.is_dir():
        return None
    keys: Set[str] = set()
    for p in base_models_dir.glob("*.MSB.json"):
        if p.name.startswith("._"):
            continue
        stem = p.name[:-len(".MSB.json")].upper()
        doc = json.loads(p.read_text(encoding="utf-8"))
        data = doc.get("data", {})
        for a in data.get("animations", []):
            if a.get("name"):
                keys.add(f"{stem}:{str(a['name']).upper()}")
        for a in data.get("aliases", []):
            if a.get("name"):
                keys.add(f"{stem}:{str(a['name']).upper()}")
    return keys


def _canonical_key(key: str) -> str:
    if ":" not in key:
        raise ValueError(f"clip key must be 'STEM:ANI_NAME', got '{key}'")
    stem, ani = key.split(":", 1)
    stem, ani = stem.strip().upper(), ani.strip().upper()
    if not stem or not ani:
        raise ValueError(f"invalid clip key '{key}'")
    return f"{stem}:{ani}"


def pack_xsoma_clips(
    content_dir: Path,
    entries: Sequence[dict],
    *,
    manifest_name: str = "manifest.json",
    skeleton: str = "HUM_RIG_SOMA.MDH",
    rig_path: Optional[Path] = None,
    base_models_dir: Optional[Path] = None,
    strict_keys: bool = False,
) -> Tuple[Path, dict]:
    """Validate, copy clip files into <content>/animations/xsoma/, and merge manifest."""
    if "/" in manifest_name or "\\" in manifest_name or not manifest_name.lower().endswith(".json"):
        raise ValueError(f"manifest_name must be a plain .json filename, got '{manifest_name}'")

    xsoma_dir = content_dir / "animations" / "xsoma"
    xsoma_dir.mkdir(parents=True, exist_ok=True)
    xsoma_root_canon = xsoma_dir.resolve()

    if rig_path is None:
        candidate = content_dir / "models" / f"{skeleton}.json"
        if candidate.is_file():
            rig_path = candidate
    rig_bones = _load_rig_bones(rig_path)
    msb_keys = _load_msb_keys(base_models_dir)
    if strict_keys and (msb_keys is None or not msb_keys):
        raise ValueError(
            f"--strict-keys requires an existing --base-models directory containing *.MSB.json (got: {base_models_dir})"
        )

    manifest_path = xsoma_dir / manifest_name
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("format") != MANIFEST_FORMAT or manifest.get("version") != MANIFEST_VERSION:
            raise ValueError(f"existing {manifest_path} is not {MANIFEST_FORMAT} v{MANIFEST_VERSION}")
    else:
        manifest = {
            "format": MANIFEST_FORMAT,
            "version": MANIFEST_VERSION,
            "skeleton": skeleton.upper(),
            "clips": {},
        }

    clips_map: Dict[str, dict] = dict(manifest.get("clips", {}))
    # Map normalized relative destination -> (owning keys, resolved source path if packed in this batch).
    dest_owners: Dict[str, Set[str]] = {}
    for k, entry in clips_map.items():
        f_rel = entry.get("file")
        if f_rel:
            dest_owners.setdefault(Path(str(f_rel)).as_posix(), set()).add(k)

    # Phase 1: Validate all entries and check destination collisions before copying any files.
    prepared: List[Tuple[str, Path, str, Path, dict]] = []
    batch_sources: Dict[str, Path] = {}
    warnings: List[str] = []

    for raw in entries:
        key = _canonical_key(str(raw["key"]))
        if msb_keys is not None and key not in msb_keys:
            msg = f"key '{key}' not found in base MSB scripts under {base_models_dir}"
            if strict_keys:
                raise ValueError(msg)
            warnings.append(msg)

        src = Path(raw["file"])
        dest_rel = Path(str(raw.get("dest") or src.name)).as_posix()
        if not _is_safe_rel_path(dest_rel):
            raise ValueError(f"unsafe destination path '{dest_rel}' for '{key}'")

        want_clip = raw.get("clip")
        _validate_clip_file(src, want_clip, rig_bones)

        src_canon = src.resolve()
        dst = xsoma_dir / dest_rel
        dst_canon = dst.resolve()
        try:
            dst_canon.relative_to(xsoma_root_canon)
        except ValueError as exc:
            raise ValueError(f"destination '{dst}' escapes {xsoma_root_canon}") from exc

        if dst_canon == manifest_path.resolve() or dest_rel.lower() == manifest_name.lower():
            raise ValueError(
                f"destination '{dest_rel}' for '{key}' collides with manifest '{manifest_name}'; "
                f"specify an explicit distinct --dest"
            )

        # Prevent silently overwriting a destination file owned by another manifest key
        # unless both keys intentionally reference the exact same source bundle.
        other_owners = dest_owners.get(dest_rel, set()) - {key}
        if other_owners:
            prev_batch_src = batch_sources.get(dest_rel)
            same_bundle = (src_canon == dst_canon) or (prev_batch_src is not None and prev_batch_src == src_canon)
            if not same_bundle:
                owners_str = ", ".join(sorted(other_owners))
                raise ValueError(
                    f"destination '{dest_rel}' for '{key}' collides with existing key(s) [{owners_str}]; "
                    f"specify an explicit distinct --dest"
                )

        clip_entry: dict = {"file": dest_rel}
        if want_clip:
            clip_entry["clip"] = str(want_clip).upper()
        layer_mask = raw.get("layer_mask", "full_body")
        if layer_mask not in ("full_body", "upper_body"):
            raise ValueError(f"invalid layer_mask '{layer_mask}' for '{key}'")
        clip_entry["layer_mask"] = layer_mask
        if layer_mask == "upper_body":
            clip_entry["mask_root"] = str(raw.get("mask_root", "Spine1"))
        if raw.get("fps") is not None:
            fps = float(raw["fps"])
            if not (0.0 < fps <= 240.0):
                raise ValueError(f"invalid fps {fps} for '{key}'")
            clip_entry["fps"] = fps
        if raw.get("loop") is not None:
            clip_entry["loop"] = bool(raw["loop"])
        if raw.get("blend_in_ms") is not None:
            v = int(raw["blend_in_ms"])
            if v < 0:
                raise ValueError(f"invalid blend_in_ms {v} for '{key}'")
            clip_entry["blend_in_ms"] = v
        if raw.get("blend_out_ms") is not None:
            v = int(raw["blend_out_ms"])
            if v < 0:
                raise ValueError(f"invalid blend_out_ms {v} for '{key}'")
            clip_entry["blend_out_ms"] = v
        if raw.get("root_motion") is not None:
            clip_entry["root_motion"] = raw["root_motion"]
        if raw.get("events") is not None:
            clip_entry["events"] = raw["events"]

        # Update ownership for subsequent entries in the same batch (removing key's previous dest if moved).
        old_entry = clips_map.get(key)
        if old_entry and old_entry.get("file"):
            old_dest = Path(str(old_entry["file"])).as_posix()
            if old_dest != dest_rel and old_dest in dest_owners:
                dest_owners[old_dest].discard(key)
        dest_owners.setdefault(dest_rel, set()).add(key)
        batch_sources[dest_rel] = src_canon
        prepared.append((key, src_canon, dest_rel, dst, clip_entry))

    # Phase 2: Copy validated files and update manifest.
    packed_count = 0
    for key, src_canon, _dest_rel, dst, clip_entry in prepared:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src_canon != dst.resolve():
            shutil.copyfile(src_canon, dst)
        clips_map[key] = clip_entry
        packed_count += 1

    manifest["format"] = MANIFEST_FORMAT
    manifest["version"] = MANIFEST_VERSION
    manifest["skeleton"] = str(manifest.get("skeleton") or skeleton).upper()
    manifest["clips"] = {k: clips_map[k] for k in sorted(clips_map.keys())}

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest_path, {
        "manifest": str(manifest_path),
        "packed": packed_count,
        "total_clips": len(manifest["clips"]),
        "warnings": warnings,
    }


def remove_xsoma_keys(
    content_dir: Path,
    keys: Iterable[str],
    *,
    manifest_name: str = "manifest.json",
) -> dict:
    manifest_path = content_dir / "animations" / "xsoma" / manifest_name
    if not manifest_path.is_file():
        return {"manifest": str(manifest_path), "removed": 0, "total_clips": 0}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    clips_map: Dict[str, dict] = dict(manifest.get("clips", {}))
    removed = 0
    for k in keys:
        ck = _canonical_key(k)
        if ck in clips_map:
            del clips_map[ck]
            removed += 1
    manifest["clips"] = {k: clips_map[k] for k in sorted(clips_map.keys())}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"manifest": str(manifest_path), "removed": removed, "total_clips": len(manifest["clips"])}


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Package native X-SOMA clips into <content>/animations/xsoma/")
    ap.add_argument("content_dir", type=Path, help="Target content root directory")
    ap.add_argument("pack_json", nargs="?", type=Path, default=None, help="Optional JSON pack specification")
    ap.add_argument("--manifest", default="manifest.json", help="Manifest filename under animations/xsoma/")
    ap.add_argument("--skeleton", default="HUM_RIG_SOMA.MDH", help="Target skeleton name")
    ap.add_argument("--rig", type=Path, default=None, help="HUM_RIG_SOMA.MDH.json for bone validation")
    ap.add_argument("--base-models", type=Path, default=None, help="Base models dir with *.MSB.json for key validation")
    ap.add_argument("--strict-keys", action="store_true", help="Fail if any STEM:ANI key is absent from --base-models")
    ap.add_argument("--remove", action="append", default=[], help="Remove STEM:ANI key from manifest")
    # Single-clip CLI mode
    ap.add_argument("--key", default=None, help="Single-clip key STEM:ANI_NAME")
    ap.add_argument("--file", type=Path, default=None, help="Single-clip source .json/.glb/.parkourclips")
    ap.add_argument("--dest", default=None, help="Optional relative destination filename under animations/xsoma/")
    ap.add_argument("--clip", default=None, help="Clip name inside source file")
    ap.add_argument("--layer-mask", choices=("full_body", "upper_body"), default="full_body")
    ap.add_argument("--mask-root", default="Spine1")
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--loop", choices=("true", "false"), default=None)
    ap.add_argument("--blend-in-ms", type=int, default=None)
    ap.add_argument("--blend-out-ms", type=int, default=None)
    args = ap.parse_args(argv)

    if args.remove:
        res = remove_xsoma_keys(args.content_dir, args.remove, manifest_name=args.manifest)
        print(json.dumps(res, ensure_ascii=False))
        return 0

    entries: List[dict] = []
    manifest_name = args.manifest
    skeleton = args.skeleton

    if args.pack_json is not None:
        spec = json.loads(args.pack_json.read_text(encoding="utf-8"))
        manifest_name = spec.get("manifest", manifest_name)
        skeleton = spec.get("skeleton", skeleton)
        for item in spec.get("clips", []):
            item_copy = dict(item)
            f = Path(item_copy["file"])
            if not f.is_absolute():
                item_copy["file"] = str((args.pack_json.parent / f).resolve())
            entries.append(item_copy)
    elif args.key and args.file:
        entry: dict = {
            "key": args.key,
            "file": str(args.file),
            "layer_mask": args.layer_mask,
            "mask_root": args.mask_root,
        }
        if args.dest:
            entry["dest"] = args.dest
        if args.clip:
            entry["clip"] = args.clip
        if args.fps is not None:
            entry["fps"] = args.fps
        if args.loop is not None:
            entry["loop"] = args.loop == "true"
        if args.blend_in_ms is not None:
            entry["blend_in_ms"] = args.blend_in_ms
        if args.blend_out_ms is not None:
            entry["blend_out_ms"] = args.blend_out_ms
        entries.append(entry)
    else:
        ap.error("provide either pack_json, --key + --file, or --remove")

    _path, summary = pack_xsoma_clips(
        args.content_dir,
        entries,
        manifest_name=manifest_name,
        skeleton=skeleton,
        rig_path=args.rig,
        base_models_dir=args.base_models,
        strict_keys=args.strict_keys,
    )
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
