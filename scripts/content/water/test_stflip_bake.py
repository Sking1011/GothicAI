"""Unit tests for the offline ST-FLIP waterfall extractor and DDS packer."""
from __future__ import annotations

import json
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().with_name("stflip_bake.py")


def _make_synthetic_site(site_dir: Path) -> None:
    site_dir.mkdir(parents=True, exist_ok=True)
    # Stepped cliff-ledge rock wall intersecting the synthetic falling stream so OWN_WFALL_LEDGE_SPLASH
    # collision detection (|d_stream - d_rock| < 0.35 m) is exercised by unit tests.
    rock_lines = []
    for z_val, y_val in ((0.0, 0.8), (3.5, -1.35), (6.5, -1.10), (9.5, -0.75), (12.0, 0.4)):
        for x_val in (-3.0, -1.5, 0.0, 1.5, 3.0):
            rock_lines.append(f"v {x_val:.2f} {y_val:.2f} {z_val:.2f}")
    (site_dir / "collider_rock.obj").write_text("\n".join(rock_lines) + "\n")
    (site_dir / "orig_waterfall.obj").write_text(
        "v -3.0 0.0 0.0\nv 3.0 0.0 0.0\nv -3.0 0.0 12.0\nv 3.0 0.0 12.0\n"
    )
    site_meta = {
        "world": "NEWWORLD",
        "chunks": ["4_-4", "5_-4"],
        "origin_blender_m": [-300.0, 240.0, 40.0],
        "pool_z_gothic_m": 40.0,
        "waterfall_material": "OWODWFALL_WATERFALL_01",
        "pool_material": "NW_MISC_SWAMPWATER_SEA_01",
        "waterfall_local_bbox": {"min": [-3.0, -1.0, 0.0], "max": [3.0, 1.0, 12.0]},
        "crest_local_bbox": {"min": [-2.5, -0.5, 11.5], "max": [2.5, 0.5, 12.0]},
        "flow_dir_blender_xy": [0.0, -1.0],
        "drop_height_m": 12.0,
        "legacy_decals": [{"key": "NEWWORLD.ZEN/base_gothic/87", "name": "OWODWFALL_STONE_A0.TGA"}],
    }
    (site_dir / "site.json").write_text(json.dumps(site_meta, indent=2))


def _make_synthetic_cache(cache_dir: Path) -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    for frame in range(10, 14):
        # Parabolic falling sheet: x in [-2.5..2.5], z in [-0.2..12.0], y = -0.15 * (12 - z)**0.5
        n_wf = 4000
        u = rng.uniform(-2.4, 2.4, n_wf).astype(np.float32)
        z = rng.uniform(-0.2, 12.0, n_wf).astype(np.float32)
        fall = np.maximum(12.0 - z, 0.0)
        y = (-0.5 * np.sqrt(fall) + rng.normal(0.0, 0.15, n_wf)).astype(np.float32)
        wf_pos = np.stack((u, y, z), axis=1)
        wf_vel = np.stack((
            rng.normal(0.0, 0.3, n_wf),
            np.full(n_wf, -1.5),
            -np.sqrt(2.0 * 9.81 * fall + 1.0),
        ), axis=1).astype(np.float32)

        # Plunge pool surface radial outflow around (0, -1.8)
        n_pool = 3000
        ang = rng.uniform(0.0, 2.0 * np.pi, n_pool)
        rad = rng.uniform(0.4, 7.0, n_pool)
        px = (rad * np.cos(ang)).astype(np.float32)
        py = (-1.8 + rad * np.sin(ang)).astype(np.float32)
        pz = rng.uniform(-0.3, 0.2, n_pool).astype(np.float32)
        pool_pos = np.stack((px, py, pz), axis=1)
        pool_vel = np.stack((2.5 * np.cos(ang), 2.5 * np.sin(ang), np.zeros(n_pool)), axis=1).astype(np.float32)

        pos = np.concatenate([wf_pos, pool_pos], axis=0)
        vel = np.concatenate([wf_vel, pool_vel], axis=0)
        # Include two distinct inflow sources (src == 1 and src == 2) as in twin-stream waterfalls
        src_wf = np.where(u < 0.0, 1, 2).astype(np.int32)
        src = np.concatenate([src_wf, np.zeros(n_pool, dtype=np.int32)])
        np.savez(cache_dir / f"stflip_{frame:06d}.npz", positions=pos, velocities=vel, attr_source=src)

        # Whitewater concentrated at plunge impact & crest
        n_ww = 1500
        ww_pos = np.stack((
            rng.normal(0.0, 1.5, n_ww),
            rng.normal(-1.8, 0.9, n_ww),
            rng.uniform(-0.3, 1.0, n_ww),
        ), axis=1).astype(np.float32)
        ww_kind = rng.integers(0, 3, size=n_ww, dtype=np.uint8)
        np.savez(cache_dir / f"stflip_ww_{frame:06d}.npz", pos=ww_pos, vel=np.zeros_like(ww_pos), kind=ww_kind)


def test_extract_and_pack_roundtrip(tmp_path: Path) -> None:
    site_dir = tmp_path / "site"
    cache_dir = tmp_path / "cache"
    baked_dir = tmp_path / "baked"
    staging_dir = tmp_path / "staging"
    preview_path = tmp_path / "preview.png"

    _make_synthetic_site(site_dir)
    _make_synthetic_cache(cache_dir)

    subprocess.run(
        [sys.executable, str(SCRIPT), "extract",
         "--site", str(site_dir), "--cache", str(cache_dir),
         "--start-frame", "10", "--end-frame", "13",
         "--grid-size", "32", "--mesh-u", "12", "--mesh-v", "16",
         "--out", str(baked_dir)],
        check=True,
    )
    assert (baked_dir / "baked_fields.npz").is_file()
    assert (baked_dir / "vat_frames.npz").is_file()
    assert (baked_dir / "water_velocity_field.npz").is_file()
    assert (baked_dir / "envelope_sheet_world.obj").is_file()
    assert (baked_dir / "envelope_veil_world.obj").is_file()
    assert (baked_dir / "envelope_crown_world.obj").is_file()
    assert (baked_dir / "envelope_crown_rock_world.obj").is_file()
    assert (baked_dir / "envelope_trickles_world.obj").is_file()
    assert (baked_dir / "envelope_collar_world.obj").is_file()
    hotspots = json.loads((baked_dir / "hotspots.json").read_text())
    assert hotspots["envelope_mesh"]["tris"] > 40
    assert hotspots["veil_mesh"]["tris"] > 40
    assert hotspots["crown_mesh"]["tris"] > 10
    assert hotspots["collar_mesh"]["tris"] > 40
    assert hotspots["trickle_mesh"]["tris"] > 20
    assert 4 <= len(hotspots["strands"]) <= 7
    pfx_names = {e["pfx"] for e in hotspots["emitters"]}
    assert "OWN_WFALL_CASCADE" not in pfx_names
    assert pfx_names == {
        "OWN_WFALL_CREST", "OWN_WFALL_LEDGE_SPLASH", "OWN_WFALL_SPLASH", "OWN_WFALL_SPRAY", "OWN_WFALL_MIST", "OWN_WFALL_EDGE_WISP",
    }
    mist_emitters = [e for e in hotspots["emitters"] if e["pfx"] == "OWN_WFALL_MIST"]
    assert 4 <= len(mist_emitters) <= 5
    assert len({e["yaw_deg"] for e in mist_emitters}) >= 4
    assert all(0.30 <= e["local_blender_m"][2] <= 0.65 for e in mist_emitters)
    assert 8 <= len(hotspots["wet_zones"]) <= 12
    assert hotspots["sheet_bounds"]["max_speed_m_s"] > 8.0
    assert hotspots["vat"]["frames"] == 64
    assert hotspots["vat"]["scale_cm"] >= 60.0
    assert hotspots["vat"]["fps"] > 0.0
    assert hotspots["velocity_field"]["dims"] == [32, 32, 32]
    assert hotspots["velocity_field"]["max_speed_m_s"] > 5.0

    # Pre-seed mock Cycles OptiX .dds files to prove pack preserves them byte-for-byte
    mat_dir = staging_dir / "materials" / "xardas-waterfall"
    mat_dir.mkdir(parents=True, exist_ok=True)
    sentinel_files = {}
    for fname in ("wfall_albedo.dds", "wfall_normal.dds",
                  "wfall_mist_fb.dds", "wfall_mist_6way_pos.dds", "wfall_mist_6way_neg.dds",
                  "wfall_splash_fb.dds", "wfall_splash_6way_pos.dds", "wfall_splash_6way_neg.dds",
                  "wfall_wisp_fb.dds", "wfall_wisp_6way_pos.dds", "wfall_wisp_6way_neg.dds"):
        payload = f"DDS-CYCLES-SENTINEL-{fname}".encode()
        (mat_dir / fname).write_bytes(payload)
        sentinel_files[fname] = payload
    # Seed a stale cascade flipbook to verify pack cleans it up
    (mat_dir / "wfall_cascade_fb.dds").write_bytes(b"STALE-CASCADE")

    subprocess.run(
        [sys.executable, str(SCRIPT), "pack",
         "--site", str(site_dir), "--baked", str(baked_dir),
         "--out", str(staging_dir), "--tex-size", "64",
         "--preview", str(preview_path)],
        check=True,
    )
    assert preview_path.is_file()
    assert not (mat_dir / "wfall_cascade_fb.dds").exists()

    # Verify lossless 512x512 16-bit RGBA PNG VAT header (IHDR: W=512, H=512, bit_depth=16, color_type=6)
    vat_png = (mat_dir / "wfall_vat.png").read_bytes()
    assert vat_png[:8] == b"\x89PNG\r\n\x1a\n"
    assert vat_png[12:16] == b"IHDR"
    vw, vh, vdepth, vctype = struct.unpack_from(">IIBB", vat_png, 16)
    assert (vw, vh, vdepth, vctype) == (512, 512, 16, 6)

    # Cycles OptiX DDS textures must remain completely untouched
    for fname, payload in sentinel_files.items():
        assert (mat_dir / fname).read_bytes() == payload, f"{fname} was overwritten!"

    # Check DDS headers for pack-generated flowmaps/bowl maps
    for name, expected_fourcc in (
        ("wfall_flow.dds", b"DXT5"),
        ("bowl_flow.dds", b"DXT5"),
        ("crown_flow.dds", b"DXT5"),
        ("collar_flow.dds", b"DXT5"),
        ("bowl_normal.dds", b"DXT5"),
        ("bowl_albedo.dds", b"DXT1"),
    ):
        raw = (mat_dir / name).read_bytes()
        assert raw[:4] == b"DDS "
        w, h = struct.unpack_from("<II", raw, 12)
        fourcc = raw[84:88]
        assert (w, h) == (64, 64)
        assert fourcc == expected_fourcc, f"{name}: expected {expected_fourcc!r}, got {fourcc!r}"

    # Verify smooth alpha in DXT5 flowmap (not binary 0/255 cutout hardened!)
    flow_raw = (mat_dir / "wfall_flow.dds").read_bytes()[128:]
    block_a0 = [flow_raw[i] for i in range(0, (64 // 4) ** 2 * 16, 16)]
    block_a1 = [flow_raw[i + 1] for i in range(0, (64 // 4) ** 2 * 16, 16)]
    mid_alphas = [a for a in block_a0 + block_a1 if 10 < a < 245]
    assert len(mid_alphas) > 5, "DXT5 flowmap alpha appears hard-quantized instead of smooth"

    # Verify materials.json, particles.d, vobs.d contracts
    mats = json.loads((staging_dir / "materials" / "materials.json").read_text())
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["kind"] == "waterfall"
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["flow"] == "xardas-waterfall/wfall_flow.dds"
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["vat"] == "xardas-waterfall/wfall_vat.png"
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["vat_scale_cm"] >= 60.0
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["vat_fps"] == 24.0
    assert mats["OWN_WFALL_XARDAS_01.TGA"]["water"]["curl_warp"] > 0.15
    assert mats["OWN_WFALL_XARDAS_VEIL.TGA"]["water"]["kind"] == "waterfall"
    assert mats["OWN_WFALL_XARDAS_VEIL.TGA"]["water"]["vat"] == "xardas-waterfall/wfall_vat.png"
    assert mats["OWN_WFALL_XARDAS_VEIL.TGA"]["water"]["opacity"] <= 0.25
    assert mats["OWN_WFALL_XARDAS_CROWN.TGA"]["water"]["flow"] == "xardas-waterfall/crown_flow.dds"
    assert mats["OWN_WFALL_XARDAS_TRICKLE.TGA"]["water"]["kind"] == "waterfall"
    assert mats["OWN_WFALL_XARDAS_COLLAR.TGA"]["water"]["flow"] == "xardas-waterfall/collar_flow.dds"
    assert mats["OWN_WFALL_XARDAS_BOWL.TGA"]["water"]["kind"] == "lake"
    assert mats["OWN_WFALL_XARDAS_BOWL.TGA"]["water"]["wave_scale"] <= 0.6
    assert 0.80 <= mats["OWN_WFALL_XARDAS_BOWL.TGA"]["water"]["foam_strength"] <= 1.35
    assert mats["OWN_WFALL_XARDAS_BOWL.TGA"]["water"]["boil_height_cm"] >= 35.0
    assert mats["OWN_WFALL_XARDAS_BOWL.TGA"]["water"]["foam_scatter"] >= 0.50
    assert "OWN_WFALL_CASCADE_FB.TGA" not in mats
    assert mats["OWN_WFALL_SPLASH_FB.TGA"]["albedo"] == "xardas-waterfall/wfall_splash_fb.dds"
    assert mats["OWN_WFALL_SPLASH_FB.TGA"]["normal"] == "xardas-waterfall/wfall_splash_6way_pos.dds"
    assert mats["OWN_WFALL_SPLASH_FB.TGA"]["orm"] == "xardas-waterfall/wfall_splash_6way_neg.dds"
    assert mats["OWN_WFALL_MIST_FB.TGA"]["albedo"] == "xardas-waterfall/wfall_mist_fb.dds"
    assert mats["OWN_WFALL_MIST_FB.TGA"]["normal"] == "xardas-waterfall/wfall_mist_6way_pos.dds"
    assert mats["OWN_WFALL_WISP_FB.TGA"]["albedo"] == "xardas-waterfall/wfall_wisp_fb.dds"
    assert mats["OWN_WFALL_WISP_FB.TGA"]["normal"] == "xardas-waterfall/wfall_wisp_6way_pos.dds"
    wz = json.loads((staging_dir / "worlds" / "NEWWORLD" / "wet-zones.d" / "xardas_waterfall.json").read_text())
    assert wz["format"] == 1 and 8 <= len(wz["zones"]) <= 12

    # Verify Block B 3D water velocity field (water-fields.d/*.json + binary .wvf)
    wf_dir = staging_dir / "worlds" / "NEWWORLD" / "water-fields.d"
    wf_doc = json.loads((wf_dir / "xardas_waterfall.json").read_text())
    assert wf_doc["format"] == 1 and len(wf_doc["volumes"]) == 1
    vol = wf_doc["volumes"][0]
    assert vol["dims"] == [32, 32, 32]
    assert vol["max_speed_m_s"] > 5.0
    wvf_bytes = (wf_dir / vol["data"]).read_bytes()
    assert len(wvf_bytes) == 32 * 32 * 32 * 3 * 2
    q_arr = np.frombuffer(wvf_bytes, dtype="<i2").reshape(32, 32, 32, 3)
    v_arr = q_arr.astype(np.float32) / 32767.0 * vol["max_speed_m_s"]
    # Falling stream must have strong negative Y velocity in Gothic axes
    assert float(v_arr[:, :, :, 1].min()) < -4.0
    # Outer boundary cells must taper cleanly to 0
    assert float(np.max(np.abs(v_arr[0]))) < 1e-4 and float(np.max(np.abs(v_arr[-1]))) < 1e-4

    pfx = json.loads((staging_dir / "particles.d" / "waterfalls.json").read_text())
    assert pfx["format"] == 1
    by_name = {e["name"]: e for e in pfx["effects"]}
    assert set(by_name) == {"OWN_WFALL_CREST", "OWN_WFALL_LEDGE_SPLASH", "OWN_WFALL_SPLASH", "OWN_WFALL_SPRAY", "OWN_WFALL_MIST", "OWN_WFALL_EDGE_WISP"}
    assert by_name["OWN_WFALL_EDGE_WISP"]["softDepth"] == 65.0
    assert by_name["OWN_WFALL_EDGE_WISP"]["set"]["visOrientation_S"] == "VELO"
    assert by_name["OWN_WFALL_MIST"]["softDepth"] == 30.0
    assert by_name["OWN_WFALL_MIST"]["set"]["dirFOR_S"] == "OBJECT"
    assert by_name["OWN_WFALL_CREST"]["softDepth"] == 90.0
    assert by_name["OWN_WFALL_SPLASH"]["softDepth"] == 30.0
    assert by_name["OWN_WFALL_LEDGE_SPLASH"]["softDepth"] == 30.0
    assert "stretch" not in by_name["OWN_WFALL_LEDGE_SPLASH"] and "minPixels" not in by_name["OWN_WFALL_LEDGE_SPLASH"]
    assert "softDepth" not in by_name["OWN_WFALL_SPRAY"]
    assert by_name["OWN_WFALL_SPRAY"]["set"]["visOrientation_S"] == "VELO"

    vobs = json.loads((staging_dir / "worlds" / "NEWWORLD" / "vobs.d" / "xardas_waterfall.json").read_text())
    assert vobs["format"] == 1
    assert vobs["remove"] == sorted(f"NEWWORLD.ZEN/base_gothic/{n}" for n in (87, 249, 255, 258))
    for keep_lily in (250, 252, 263):
        assert f"NEWWORLD.ZEN/base_gothic/{keep_lily}" not in vobs["remove"]
    assert len(vobs["add"]) == len(hotspots["emitters"])
    vob_mist = [e for e in vobs["add"] if e["pfx"] == "OWN_WFALL_MIST"]
    assert len({e["yaw_deg"] for e in vob_mist}) >= 4
