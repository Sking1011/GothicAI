#!/usr/bin/env python3
"""Export a world waterfall or stream region into local Z-up metres for offline ST-FLIP simulation.

    python3 scripts/content/water/export_site.py \
        --world NEWWORLD --chunks 4_-4,5_-4 \
        --box 285,30,-255,330,78,-210 \
        --waterfall-mat OWODWFALL_WATERFALL_01 \
        --pool-mat NW_MISC_SWAMPWATER_SEA_01 \
        --out <dir>

Coordinates in exported OBJ files are Blender Z-up metres shifted by `origin_blender_m`:
    blender_m = (-gothic_x/100, -gothic_z/100, gothic_y/100) - origin_blender_m
so float32 ST-FLIP grids sit cleanly around the origin and round-trip back to glTF/Gothic exactly.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scene_records import placements  # noqa: E402

import numpy as np

WORLD_DIR = Path(__file__).resolve().parents[1] / "world"
sys.path.insert(0, str(WORLD_DIR))
import world_census as wc  # noqa: E402


def write_obj(path: Path, tris: np.ndarray, uv: np.ndarray | None = None) -> tuple[int, int]:
    """Write triangle list (N, 3, 3) into Wavefront OBJ with deduplicated vertices."""
    if len(tris) == 0:
        path.write_text("# empty\n")
        return 0, 0
    flat = tris.reshape(-1, 3)
    # Quantise to 0.1 mm for clean vertex welding in OBJ
    q = np.round(flat * 1e4).astype(np.int64)
    _, uniq_idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    verts = flat[uniq_idx]
    faces = inv.reshape(-1, 3) + 1
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {len(verts)} vertices, {len(faces)} triangles\n")
        for x, y, z in verts:
            f.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        if uv is not None and len(uv) == len(tris):
            uv_flat = uv.reshape(-1, 2)
            for u, v in uv_flat:
                f.write(f"vt {u:.5f} {v:.5f}\n")
            for idx, (a, b, c) in enumerate(faces):
                t0 = idx * 3 + 1
                f.write(f"f {a}/{t0} {b}/{t0+1} {c}/{t0+2}\n")
        else:
            for a, b, c in faces:
                f.write(f"f {a} {b} {c}\n")
    return len(verts), len(faces)


def to_blender_m(gltf_cm: np.ndarray) -> np.ndarray:
    """Convert glTF cm (gx_gltf = -gothic_x, y = up, z = gothic_z) to Blender Z-up metres."""
    m = gltf_cm.astype(np.float64) / 100.0
    out = np.empty_like(m)
    out[..., 0] = m[..., 0]
    out[..., 1] = -m[..., 2]
    out[..., 2] = m[..., 1]
    return out


def gothic_m_from_gltf_cm(gltf_cm: np.ndarray) -> np.ndarray:
    m = gltf_cm.astype(np.float64) / 100.0
    out = m.copy()
    out[..., 0] *= -1.0
    return out


def find_decals(vobs_path: Path, box: tuple[float, float, float, float, float, float]) -> list[dict]:
    if not vobs_path.is_file():
        return []
    x0, y0, z0, x1, y1, z1 = box
    found = []

    for n in placements(vobs_path):
        pos = n.get("position")
        vis = n.get("model")
        if pos and isinstance(vis, dict) and vis.get("type") == "DECAL":
            gx, gy, gz = [c / 100.0 for c in pos]
            if x0 <= gx <= x1 and y0 <= gy <= y1 and z0 <= gz <= z1:
                if "WFALL" in str(vis.get("name", "")).upper():
                    found.append({
                        "key": n["key"],
                        "name": vis.get("name"),
                        "gothic_m": [round(gx, 3), round(gy, 3), round(gz, 3)],
                        "dimension_cm": vis.get("dimension"),
                    })
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", default="NEWWORLD")
    ap.add_argument("--site-id", help="Identifier for an additional waterfall in the same world")
    ap.add_argument("--chunks", required=True, help="Comma-separated chunk names, e.g. 4_-4,5_-4")
    ap.add_argument("--box", required=True, help="Gothic metres x0,y0,z0,x1,y1,z1")
    ap.add_argument("--waterfall-mat", default="OWODWFALL_WATERFALL_01")
    ap.add_argument("--skirt-mat", default="OWODWFALL_HITSURFACE_A0")
    ap.add_argument("--pool-mat", default="NW_MISC_SWAMPWATER_SEA_01")
    ap.add_argument("--base", default=None)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    base = wc.resolve_base(args.base)
    chunks = {s.strip() for s in args.chunks.split(",") if s.strip()}
    x0, y0, z0, x1, y1, z1 = [float(v) for v in args.box.split(",")]
    out_dir = Path(args.out).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    rock_tris, wfall_tris, wfall_uv, skirt_tris, pool_tris = [], [], [], [], []
    rock_mats: dict[str, int] = {}

    for cf in wc.chunk_files(base, args.world):
        if cf.name not in chunks:
            continue
        for rec, pos, uv in wc.read_triangles(cf.path):
            gm = gothic_m_from_gltf_cm(pos)
            cent = gm.mean(axis=1)
            mask = ((cent[:, 0] >= x0) & (cent[:, 0] <= x1) &
                    (cent[:, 1] >= y0) & (cent[:, 1] <= y1) &
                    (cent[:, 2] >= z0) & (cent[:, 2] <= z1))
            # A large lake face can span the whole grid while its centre
            # belongs to another part of the pond. Keep intersecting faces
            # for the wet mask, without expanding the rock or fall selection.
            if rec.get("name") == args.pool_mat:
                mask = ((gm.max(axis=1) >= (x0, y0, z0)).all(axis=1) &
                        (gm.min(axis=1) <= (x1, y1, z1)).all(axis=1))
            if not mask.any():
                continue
            bm = to_blender_m(pos[mask])
            mname = rec.get("name", "")
            if mname == args.waterfall_mat:
                wfall_tris.append(bm)
                wfall_uv.append(uv[mask])
            elif mname == args.skirt_mat:
                skirt_tris.append(bm)
            elif mname == args.pool_mat:
                pool_tris.append(bm)
            elif rec.get("group") != 5 and not rec.get("disable_collision"):
                rock_tris.append(bm)
                rock_mats[mname] = rock_mats.get(mname, 0) + int(mask.sum())

    all_wfall = np.concatenate(wfall_tris) if wfall_tris else np.zeros((0, 3, 3))
    all_wfall_uv = np.concatenate(wfall_uv) if wfall_uv else np.zeros((0, 3, 2))
    all_skirt = np.concatenate(skirt_tris) if skirt_tris else np.zeros((0, 3, 3))
    all_pool = np.concatenate(pool_tris) if pool_tris else np.zeros((0, 3, 3))
    all_rock = np.concatenate(rock_tris) if rock_tris else np.zeros((0, 3, 3))

    if len(all_wfall) == 0:
        raise SystemExit(f"No triangles found for waterfall material {args.waterfall_mat!r}")

    # Shift origin to waterfall XY centre and pool Z level
    wf_pts = all_wfall.reshape(-1, 3)
    # A sloping feeder and the lower lake can share the same material.
    foot = float(wf_pts[:, 2].min())
    if len(all_pool):
        levels = np.median(all_pool[:, :, 2], axis=1)
        nearest = levels[np.argmin(abs(levels - foot))]
        all_pool = all_pool[abs(levels - nearest) < 0.75]
    pool_z = float(np.median(all_pool[:, :, 2])) if len(all_pool) else foot
    origin = np.array([
        float(0.5 * (wf_pts[:, 0].min() + wf_pts[:, 0].max())),
        float(0.5 * (wf_pts[:, 1].min() + wf_pts[:, 1].max())),
        pool_z,
    ])

    rock_local = all_rock - origin
    wfall_local = all_wfall - origin
    skirt_local = all_skirt - origin
    pool_local = all_pool - origin

    nv_r, nf_r = write_obj(out_dir / "collider_rock.obj", rock_local)
    nv_w, nf_w = write_obj(out_dir / "orig_waterfall.obj", wfall_local, all_wfall_uv)
    nv_s, nf_s = write_obj(out_dir / "orig_skirt.obj", skirt_local)
    nv_p, nf_p = write_obj(out_dir / "orig_pool.obj", pool_local)

    # Analyse waterfall crest (top 1.5 m) and outflow direction (top XY -> bottom XY)
    wlp = wfall_local.reshape(-1, 3)
    z_top = float(wlp[:, 2].max())
    z_bot = float(wlp[:, 2].min())
    top_pts = wlp[wlp[:, 2] >= z_top - 1.5]
    bot_pts = wlp[wlp[:, 2] <= z_bot + 2.0]
    top_center = top_pts.mean(axis=0)
    bot_center = bot_pts.mean(axis=0)
    horiz_dir = bot_center[:2] - top_center[:2]
    # Across a wide lip, different tessellation at the top and bottom can
    # bias the inferred direction along the ridge. Remove that component.
    if args.site_id and len(top_pts) > 2:
        values, axes = np.linalg.eigh(np.cov(top_pts[:, :2].T))
        if values[1] > 4 * values[0]:
            horiz_dir = axes[:, 0] * np.sign(axes[:, 0] @ horiz_dir)
    horiz_norm = float(np.linalg.norm(horiz_dir))
    flow_dir_xy = (horiz_dir / horiz_norm).tolist() if horiz_norm > 1e-4 else [0.0, -1.0]

    decals = find_decals(base / "worlds" / args.world / "scene.json", (x0, y0, z0, x1, y1, z1))

    meta = {
        "world": args.world,
        **({"site_id": args.site_id} if args.site_id else {}),
        "chunks": sorted(chunks),
        "base": str(base),
        "box_gothic_m": [x0, y0, z0, x1, y1, z1],
        "origin_blender_m": [round(float(v), 5) for v in origin],
        "pool_z_gothic_m": round(pool_z, 4),
        "waterfall_material": args.waterfall_mat,
        "pool_material": args.pool_mat,
        "waterfall_local_bbox": {
            "min": [round(float(v), 3) for v in wlp.min(axis=0)],
            "max": [round(float(v), 3) for v in wlp.max(axis=0)],
        },
        "crest_local_bbox": {
            "min": [round(float(v), 3) for v in top_pts.min(axis=0)],
            "max": [round(float(v), 3) for v in top_pts.max(axis=0)],
        },
        "flow_dir_blender_xy": [round(float(v), 4) for v in flow_dir_xy],
        "drop_height_m": round(z_top - z_bot, 3),
        "counts": {
            "collider_rock": {"verts": nv_r, "tris": nf_r, "materials": rock_mats},
            "orig_waterfall": {"verts": nv_w, "tris": nf_w},
            "orig_skirt": {"verts": nv_s, "tris": nf_s},
            "orig_pool": {"verts": nv_p, "tris": nf_p},
        },
        "legacy_decals": decals,
    }
    (out_dir / "site.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Exported site to {out_dir}")
    print(f"  collider_rock: {nf_r} tris, orig_waterfall: {nf_w} tris (drop {meta['drop_height_m']} m), orig_pool: {nf_p} tris")
    print(f"  origin_blender_m: {meta['origin_blender_m']}, flow_dir_xy: {meta['flow_dir_blender_xy']}")
    print(f"  crest_local_bbox: {meta['crest_local_bbox']}")
    print(f"  legacy_decals: {len(decals)} ({[d['key'] for d in decals]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
