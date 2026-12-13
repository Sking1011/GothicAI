#!/usr/bin/env python3
"""Generate 64-frame (8x8, 1024x1024) ST-FLIP + Blender Cycles OptiX flipbook atlases
(wfall_splash_fb, wfall_mist_fb, wfall_cascade_fb).

Zero NumPy procedural stand-ins: all atlases are real Blender 5.2.5 LTS Cycles OptiX
path-traced renders from ST-FLIP (create_surface=True) and Principled Volume.

Two subcommands:
  1. sim (runs on dev-ubuntu inside Blender 5.2 with CUDA ST-FLIP, create_surface=True):
       ~/gothic-ai/st-flip/blender/blender -b --python scripts/content/water/stflip_splash_atlas.py -- \
           sim --out ~/gothic-ai/st-flip/splash_burst --resolution 112 --frames 88 --fps 48 --backend cuda

  2. render (runs on dev-ubuntu inside Blender 5.2 Cycles OptiX via stflip_cycles_render.py):
       ~/gothic-ai/st-flip/blender/blender -b --python scripts/content/water/stflip_splash_atlas.py -- \
           render --cache ~/gothic-ai/st-flip/splash_burst/cache \
                  --cascade-cache ~/gothic-ai/st-flip/cascade_sim/cache \
                  --ww-cache ~/gothic-ai/st-flip/xardas_twin_v2/cache \
                  --out ~/gothic-ai/st-flip/cycles_out
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path


# ---------------------------------------------------------------------------
# Subcommand 1: SIM (Headless Blender + ST-FLIP CUDA high-res splash burst)
# ---------------------------------------------------------------------------

def cmd_sim(args: argparse.Namespace) -> int:
    import bpy

    out_dir = Path(args.out).expanduser().resolve()
    cache_dir = out_dir / "cache"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)

    scene = bpy.context.scene
    scene.render.fps = args.fps
    scene.frame_start = 1
    scene.frame_end = args.frames
    scene.frame_current = 1

    def make_box(name: str, bmin: tuple[float, float, float], bmax: tuple[float, float, float]):
        cx, cy, cz = 0.5 * (bmin[0] + bmax[0]), 0.5 * (bmin[1] + bmax[1]), 0.5 * (bmin[2] + bmax[2])
        sx, sy, sz = bmax[0] - bmin[0], bmax[1] - bmin[1], bmax[2] - bmin[2]
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        o = bpy.context.active_object
        o.name = name
        o.scale = (sx, sy, sz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return o

    # Domain: 4.4 x 4.4 x 4.6 m -> at res=112, dx = 4.1 cm (rich liquid ligaments & droplets)
    domain = make_box("Splash_Domain", (-2.2, -2.2, -0.65), (2.2, 2.2, 3.75))

    # Shallow plunge pool at Z = -0.55 .. 0.0 m
    pool = make_box("Splash_Pool", (-2.05, -2.05, -0.55), (2.05, 2.05, 0.0))
    pool.stflip.role = "LIQUID"

    # Asymmetric sculpted splash-deflector rock rim just beneath the impact to fling jagged vertical plumes
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.42, location=(0.12, -0.08, -0.28))
    rock = bpy.context.active_object
    rock.name = "Splash_Deflector"
    rock.scale = (1.35, 1.15, 0.65)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    rock.stflip.role = "OBSTACLE"

    # Impactor cluster: staggered asymmetrical water slugs falling from Z=0.45..2.35 m
    slugs = [
        ("Slug_Main",  (-0.04,  0.02, 0.62), (0.34, 0.30, 0.42)),
        ("Slug_SideA", ( 0.24, -0.10, 1.05), (0.24, 0.22, 0.36)),
        ("Slug_SideB", (-0.22,  0.14, 1.38), (0.26, 0.22, 0.40)),
        ("Slug_Top",   ( 0.05,  0.04, 1.88), (0.28, 0.26, 0.44)),
    ]
    for name, loc, rad in slugs:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=1.0, location=loc)
        s = bpy.context.active_object
        s.name = name
        s.scale = rad
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        s.stflip.role = "LIQUID"

    st = scene.stflip
    st.domain = domain
    st.resolution = args.resolution
    st.cfl_target = 2.5
    st.particles_per_cell = 8
    st.st_enabled = True
    st.transfer = "apic"
    st.pressure_solver = "multigrid"
    st.sparse = True
    st.whitewater = True
    st.whitewater_rate = 2.4
    st.whitewater_max = 180000
    st.backend = args.backend
    st.create_surface = True
    st.surface_method = args.surface_method
    st.paper_mcf_iterations = 12
    st.fluid_material = "WATER"
    st.cache_dir = str(cache_dir)

    blend_path = out_dir / "splash_burst.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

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
    print(f"[splash_sim] bake() returned {res} in {elapsed:.1f}s; state={st.bake_state} err={st.bake_error}")
    (out_dir / "sim_meta.json").write_text(json.dumps({
        "resolution": args.resolution,
        "frames": args.frames,
        "fps": args.fps,
        "create_surface": True,
        "surface_method": args.surface_method,
        "elapsed_s": round(elapsed, 2),
        "bake_error": str(st.bake_error),
    }, indent=2) + "\n")
    return 0 if str(st.bake_error) == "" else 1


# ---------------------------------------------------------------------------
# Subcommand 2: RENDER (Delegates to Cycles OptiX via stflip_cycles_render.py)
# ---------------------------------------------------------------------------

def cmd_render(args: argparse.Namespace) -> int:
    try:
        import bpy  # noqa: F401
    except ImportError as exc:
        raise SystemExit(
            "stflip_splash_atlas.py render requires Blender 5.2.5 LTS Cycles OptiX "
            "(run via `blender -b --python scripts/content/water/stflip_splash_atlas.py -- render ...`)"
        ) from exc

    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import stflip_cycles_render as scr

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.cache:
        scr.cmd_render_splash(argparse.Namespace(
            cache=args.cache, out=str(out_dir), cell=args.cell, samples=args.samples,
            start_frame=args.start_frame,
        ))
    scr.cmd_render_mist(argparse.Namespace(
        ww_cache=args.ww_cache, out=str(out_dir), cell=args.cell, samples=max(args.samples, 32),
    ))
    if args.cascade_cache:
        scr.cmd_render_cascade(argparse.Namespace(
            cache=args.cascade_cache, out=str(out_dir), cell=args.cell, samples=args.samples,
        ))
    return 0


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sim")
    s.add_argument("--out", required=True)
    s.add_argument("--resolution", type=int, default=112)
    s.add_argument("--frames", type=int, default=88)
    s.add_argument("--fps", type=int, default=48)
    s.add_argument("--backend", choices=("auto", "cuda", "cpu"), default="cuda")
    s.add_argument("--surface-method", choices=("FAST_PREVIEW", "PAPER_MCF"), default="PAPER_MCF")

    r = sub.add_parser("render")
    r.add_argument("--cache", default=None, help="ST-FLIP splash burst cache directory")
    r.add_argument("--cascade-cache", default=None, help="ST-FLIP falling cascade cluster cache directory")
    r.add_argument("--ww-cache", default=None, help="ST-FLIP plunge whitewater cache directory for mist VDB")
    r.add_argument("--out", required=True)
    r.add_argument("--cell", type=int, default=128)
    r.add_argument("--samples", type=int, default=24)
    r.add_argument("--start-frame", type=int, default=3,
                   help="First splash cache frame index forwarded to stflip_cycles_render.cmd_render_splash")

    args = ap.parse_args(argv)
    return cmd_sim(args) if args.cmd == "sim" else cmd_render(args)


if __name__ == "__main__":
    raise SystemExit(main())
