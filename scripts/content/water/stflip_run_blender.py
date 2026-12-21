#!/usr/bin/env python3
"""Headless Blender script to build and bake an ST-FLIP waterfall simulation on real world geometry.

Run on dev-ubuntu (RTX 3090):
    ~/gothic-ai/st-flip/blender/blender -b --python scripts/content/water/stflip_run_blender.py -- \
        --site ~/gothic-ai/st-flip/xardas_site \
        --out  ~/gothic-ai/st-flip/xardas_bake \
        --resolution 192 --frames 150 --backend cuda
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True, help="Directory with site.json and collider_rock.obj")
    ap.add_argument("--out", required=True, help="Output directory for .blend and ST-FLIP .npz cache")
    ap.add_argument("--resolution", type=int, default=192, help="Domain longest-axis grid resolution")
    ap.add_argument("--frames", type=int, default=150, help="Total frames at 30 fps (first ~75 warmup)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--cfl", type=float, default=3.0, help="ST-FLIP target CFL number")
    ap.add_argument("--inflow-speed", type=float, default=3.0, help="Crest approach speed (m/s)")
    ap.add_argument("--inflow-depth", type=float, default=1.9, help="Inflow box thickness along flow (m)")
    ap.add_argument("--inflow-height", type=float, default=1.55, help="Inflow box vertical height (m)")
    ap.add_argument("--backend", choices=("auto", "cuda", "cpu"), default="cuda")
    ap.add_argument("--whitewater-max", type=int, default=150000)
    ap.add_argument("--create-surface", action=argparse.BooleanOptionalAction, default=True,
                    help="Enable ST-FLIP liquid surface meshing (default: True)")
    ap.add_argument("--surface-method", choices=("FAST_PREVIEW", "PAPER_MCF"), default="PAPER_MCF",
                    help="ST-FLIP surface reconstruction method")
    ap.add_argument("--particle-radius", type=float, default=0.5)
    ap.add_argument("--surface-voxel", type=float, default=0.5)
    ap.add_argument("--mcf-iterations", type=int, default=30)
    ap.add_argument("--mesh-adaptivity", type=float, default=0.0)
    return ap.parse_args(argv)


def clear_scene() -> None:
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)


def make_box(name: str, bmin: tuple[float, float, float], bmax: tuple[float, float, float]) -> bpy.types.Object:
    cx = 0.5 * (bmin[0] + bmax[0])
    cy = 0.5 * (bmin[1] + bmax[1])
    cz = 0.5 * (bmin[2] + bmax[2])
    sx = max(bmax[0] - bmin[0], 0.1)
    sy = max(bmax[1] - bmin[1], 0.1)
    sz = max(bmax[2] - bmin[2], 0.1)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def make_oriented_box(name: str, u0: float, u1: float, d0: float, d1: float, z0: float, z1: float,
                      right_xy: tuple[float, float], flow_xy: tuple[float, float]) -> bpy.types.Object:
    """Create a box aligned with (right_xy, flow_xy, +Z) so inflow hugs angled cliff notches."""
    cu, cd, cz = 0.5 * (u0 + u1), 0.5 * (d0 + d1), 0.5 * (z0 + z1)
    su, sd, sz = max(u1 - u0, 0.2), max(d1 - d0, 0.2), max(z1 - z0, 0.2)
    loc = (cu * right_xy[0] + cd * flow_xy[0], cu * right_xy[1] + cd * flow_xy[1], cz)
    yaw = math.atan2(right_xy[1], right_xy[0])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=(0.0, 0.0, yaw))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (su, sd, sz)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj


def detect_stream_crests(orig_wf_path: Path, right_xy: tuple[float, float],
                         flow_xy: tuple[float, float],
                         inflow_depth: float = 1.9,
                         inflow_height: float = 1.55) -> list[tuple[float, float, float, float, float, float]]:
    """Find connected components of orig_waterfall.obj and return (u0, u1, d0, d1, z0, z1) for each crest."""
    verts: list[tuple[float, float, float]] = []
    faces: list[list[int]] = []
    for line in orig_wf_path.read_text().splitlines():
        if line.startswith("v "):
            p = line.split()
            verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("f "):
            faces.append([int(tok.split("/")[0]) - 1 for tok in line.split()[1:]])
    if not verts:
        return []
    adj: list[set[int]] = [set() for _ in range(len(verts))]
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            adj[a].add(b)
            adj[b].add(a)
    seen: set[int] = set()
    comps: list[list[int]] = []
    for i in range(len(verts)):
        if i in seen:
            continue
        q = [i]
        seen.add(i)
        comp = []
        while q:
            v = q.pop()
            comp.append(v)
            for nb in adj[v]:
                if nb not in seen:
                    seen.add(nb)
                    q.append(nb)
        if len(comp) >= 6:
            comps.append(comp)
    crests = []
    for comp in comps:
        pts = [verts[i] for i in comp]
        zmax = max(p[2] for p in pts)
        top = [p for p in pts if p[2] >= zmax - 1.8]
        us = sorted(p[0] * right_xy[0] + p[1] * right_xy[1] for p in top)
        ds = sorted(p[0] * flow_xy[0] + p[1] * flow_xy[1] for p in top)
        # Slight inset so water fills each rock notch richly without spilling across central rock pillar
        u_lo = us[0] + 0.15
        u_hi = us[-1] - 0.15
        if u_hi - u_lo < 1.4:
            u_mid = 0.5 * (us[0] + us[-1])
            u_lo, u_hi = u_mid - 0.85, u_mid + 0.85
        # Place inflow just forward of the crest rock lip (70th percentile of crest d)
        d_lip = ds[int(0.7 * (len(ds) - 1))]
        crests.append((
            u_lo, u_hi,
            d_lip - 0.35 * inflow_depth, d_lip + 0.65 * inflow_depth,
            zmax - 0.35 * inflow_height, zmax + 0.65 * inflow_height,
        ))
    # Some world meshes have two overlapping faces per lip (front and
    # back). Do not inject twice into the same volume.
    distinct = []
    for box in sorted(crests, key=lambda c: c[2], reverse=True):
        if not any(max(abs(a-b) for a, b in zip(box[:2], old[:2])) < 0.4
                   and abs(box[2]-old[2]) < inflow_depth and abs(box[4]-old[4]) < 0.5
                   for old in distinct):
            distinct.append(box)
    return sorted(distinct, key=lambda c: c[0])


def import_obj(path: Path, name: str) -> bpy.types.Object:
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(path), forward_axis="Y", up_axis="Z")
    added = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not added:
        raise RuntimeError(f"Failed to import mesh from {path}")
    obj = added[0]
    obj.name = name
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def main() -> int:
    args = parse_args()
    site_dir = Path(args.site).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve()
    cache_dir = out_dir / "cache"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    meta = json.loads((site_dir / "site.json").read_text())
    wf_min = meta["waterfall_local_bbox"]["min"]
    wf_max = meta["waterfall_local_bbox"]["max"]
    crest_min = meta["crest_local_bbox"]["min"]
    crest_max = meta["crest_local_bbox"]["max"]
    flow_xy = meta["flow_dir_blender_xy"]

    clear_scene()
    scene = bpy.context.scene
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = args.frames
    scene.frame_current = 1

    # 1. Domain box enclosing waterfall drop + plunge pool
    dom_min = (wf_min[0] - 4.5, wf_min[1] - 11.0, -2.5)
    dom_max = (wf_max[0] + 4.5, wf_max[1] + 5.5, wf_max[2] + 2.5)
    domain = make_box("STFLIP_Domain", dom_min, dom_max)

    # 2. Real cliff/bed geometry solidified backward (-1.0) so front rock face stays exact and watertight
    rock = import_obj(site_dir / "collider_rock.obj", "Cliff_Collider")
    mod = rock.modifiers.new("SolidifyCliff", type="SOLIDIFY")
    mod.thickness = 0.6
    mod.offset = -1.0
    mod.use_even_offset = True
    bpy.context.view_layer.objects.active = rock
    bpy.ops.object.modifier_apply(modifier=mod.name)
    rock.stflip.role = "OBSTACLE"

    # 3. Initial plunge pool water volume (Z = -2.2 .. 0.0 m)
    pool_min = (dom_min[0] + 0.5, dom_min[1] + 0.5, -2.2)
    pool_max = (dom_max[0] - 0.5, wf_max[1] + 1.0, 0.0)
    pool = make_box("Plunge_Pool_Liquid", pool_min, pool_max)
    pool.stflip.role = "LIQUID"

    # 4. Outflow drain at far end of the pool so water level stays at Z = 0
    out_min = (dom_min[0] + 0.2, dom_min[1] + 0.2, -2.2)
    out_max = (dom_max[0] - 0.2, dom_min[1] + 2.2, 1.5)
    outflow = make_box("Pool_Outflow", out_min, out_max)
    outflow.stflip.role = "OUTFLOW"
    outflow.stflip.outflow_mode = "VOLUME"

    # 5. Per-stream crest inflow emitters matched to connected components of orig_waterfall.obj
    flen = math.hypot(flow_xy[0], flow_xy[1])
    fxy = (flow_xy[0] / flen, flow_xy[1] / flen)
    rxy = (fxy[1], -fxy[0])
    inflow_vel = (fxy[0] * args.inflow_speed, fxy[1] * args.inflow_speed, -0.6)
    crest_boxes = detect_stream_crests(site_dir / "orig_waterfall.obj", rxy, fxy,
                                       inflow_depth=args.inflow_depth, inflow_height=args.inflow_height)
    inflow_summary = []
    if crest_boxes:
        # One physical lip can feed several sources. Keep their identity for
        # flux accounting, even where the falling sheets later reconnect.
        sections = []
        for lip, (u0, u1, d0, d1, z0, z1) in enumerate(crest_boxes, 1):
            span = u1-u0
            if span < 2.8:
                sections.append((lip, u0, u1, d0, d1, z0, z1, inflow_vel))
                continue
            # A deeper channel and two shallower shoulders. Normalize the
            # area-weighted forward velocity to preserve approach discharge.
            cuts = (0., .21, .73, 1.) if lip % 2 else (0., .29, .78, 1.)
            depth = (.72, 1.12, .83)
            speed = (.82, 1.14, .91)
            normal = sum((b-a)*h*v for a,b,h,v in zip(cuts, cuts[1:], depth, speed))
            for i, (a,b) in enumerate(zip(cuts, cuts[1:])):
                forward = speed[i]/normal
                side = (i-1)*.19
                vel = tuple(args.inflow_speed*(forward*f+side*r)
                            for f,r in zip(fxy, rxy)) + (-.6,)
                sections.append((lip, u0+a*span, u0+b*span, d0,
                                 d0+(d1-d0)*depth[i], z0, z0+(z1-z0)*depth[i], vel))
        for k, (lip, u0, u1, d0, d1, z0, z1, vel_k) in enumerate(sections, 1):
            inflow = make_oriented_box(f"Crest_Inflow_{k:03}", u0, u1, d0, d1, z0, z1, rxy, fxy)
            inflow.stflip.role = "INFLOW"
            inflow.stflip.inflow_velocity_mode = "UNIFORM"
            inflow.stflip.inflow_velocity = vel_k
            inflow_summary.append({"name": inflow.name, "lip": lip, "velocity": vel_k, "u": [round(u0, 2), round(u1, 2)],
                                   "d": [round(d0, 2), round(d1, 2)], "z": [round(z0, 2), round(z1, 2)]})
    else:
        lip_z_bot = crest_max[2] - 0.8
        lip_z_top = crest_max[2] + 0.9
        in_x0 = crest_min[0] + 0.3
        in_x1 = crest_max[0] - 0.3
        in_y_center = 0.5 * (crest_min[1] + crest_max[1]) + fxy[1] * 0.6
        in_min = (in_x0, in_y_center - 1.1, lip_z_bot)
        in_max = (in_x1, in_y_center + 1.1, lip_z_top)
        inflow = make_box("Crest_Inflow", in_min, in_max)
        inflow.stflip.role = "INFLOW"
        inflow.stflip.inflow_velocity_mode = "UNIFORM"
        inflow.stflip.inflow_velocity = inflow_vel
        inflow_summary.append({"name": inflow.name, "min": list(in_min), "max": list(in_max)})

    # 6. Configure ST-FLIP solver
    st = scene.stflip
    st.domain = domain
    st.resolution = args.resolution
    st.cfl_target = args.cfl
    st.particles_per_cell = 8
    st.st_enabled = True
    st.transfer = "apic"
    st.pressure_solver = "multigrid"
    st.sparse = True
    st.whitewater = True
    st.whitewater_rate = 1.0
    st.whitewater_max = args.whitewater_max
    st.backend = args.backend
    st.create_surface = bool(args.create_surface)
    st.surface_method = args.surface_method
    st.fluid_material = "WATER"
    st.particle_radius = args.particle_radius
    st.surface_voxel = args.surface_voxel
    st.paper_mcf_iterations = args.mcf_iterations
    st.paper_mesh_adaptivity = args.mesh_adaptivity
    st.cache_dir = str(cache_dir)

    blend_path = out_dir / "xardas_waterfall_stflip.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    extent = [dom_max[i] - dom_min[i] for i in range(3)]
    dx = max(extent) / args.resolution
    print(f"[stflip_run] Domain extent={tuple(round(v,2) for v in extent)} m, res={args.resolution}, dx={dx*100:.1f} cm")
    print(f"[stflip_run] Inflows ({len(inflow_summary)}): {inflow_summary}, vel={tuple(round(v,2) for v in inflow_vel)}")
    print(f"[stflip_run] Starting ST-FLIP bake ({args.frames} frames @ {args.fps} fps, backend={args.backend})...")

    import os
    limit_bytes = int(3.5 * (1024 ** 3))
    os.environ.setdefault("CUPY_GPU_MEMORY_LIMIT", str(limit_bytes))
    try:
        import cupy
        cupy.get_default_memory_pool().set_limit(size=limit_bytes)
    except Exception:
        pass

    t0 = time.monotonic()
    res = bpy.ops.stflip.bake()
    elapsed = time.monotonic() - t0
    print(f"[stflip_run] bake() returned {res} in {elapsed:.1f}s; state={st.bake_state} status={st.bake_status} err={st.bake_error}")

    if str(st.bake_state) != "COMPLETE" or st.bake_error:
        raise RuntimeError(f"ST-FLIP did not finish: {st.bake_state} {st.bake_error}")
    by_name = {i["name"]: i for i in inflow_summary}
    records = json.loads((cache_dir / "stflip_meta.json").read_text())["inflow_sources"]
    inflow_summary = [by_name[i["name"]] for i in records if i["cell_count"]]
    run_meta = {
        "blend": str(blend_path),
        "cache_dir": str(cache_dir),
        "domain_min": list(dom_min),
        "domain_max": list(dom_max),
        "inflows": inflow_summary,
        "resolution": args.resolution,
        "dx_m": round(dx, 5),
        "frames": args.frames,
        "fps": args.fps,
        "cfl": args.cfl,
        "backend": args.backend,
        "create_surface": bool(args.create_surface),
        "surface_method": args.surface_method,
        "elapsed_s": round(elapsed, 2),
        "bake_state": str(st.bake_state),
        "bake_error": str(st.bake_error),
    }
    (out_dir / "run_meta.json").write_text(json.dumps(run_meta, indent=2) + "\n")
    return 0 if str(st.bake_error) == "" else 1


if __name__ == "__main__":
    raise SystemExit(main())
