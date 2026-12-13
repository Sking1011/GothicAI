"""Unit and staging-DDS verification tests for the ST-FLIP + Cycles OptiX pipeline."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import numpy as np
import pytest

WATER_DIR = Path(__file__).resolve().parent
if str(WATER_DIR) not in sys.path:
    sys.path.insert(0, str(WATER_DIR))

import stflip_cycles_render as scr  # noqa: E402

STAGING_MAT_DIR = (
    Path.home()
    / ".local/share/gothic-ai/content-staging/xardas-waterfall/materials/xardas-waterfall"
)
REQUIRED_DDS = (
    "wfall_albedo.dds",
    "wfall_normal.dds",
    "wfall_mist_fb.dds",
    "wfall_splash_fb.dds",
)


def _decode_dxt5_level0(dds_path: Path) -> tuple[int, int, int, bytes, np.ndarray]:
    """Read DDS header and decode mip level 0 BC3/DXT5 blocks into float32 RGBA (H, W, 4)."""
    raw = dds_path.read_bytes()
    assert raw[:4] == b"DDS ", f"{dds_path.name}: missing DDS magic"
    h, w = struct.unpack_from("<II", raw, 12)
    mip_count = struct.unpack_from("<I", raw, 28)[0]
    fourcc = raw[84:88]
    assert fourcc == b"DXT5", f"{dds_path.name}: expected DXT5, got {fourcc!r}"

    bx, by = max(1, w // 4), max(1, h // 4)
    n_blocks = bx * by
    data = np.frombuffer(raw[128:128 + n_blocks * 16], dtype=np.uint8).reshape(n_blocks, 16)

    # Decode BC3 8-byte alpha block
    a0 = data[:, 0].astype(np.int32)
    a1 = data[:, 1].astype(np.int32)
    a_pal = np.zeros((n_blocks, 8), dtype=np.int32)
    a_pal[:, 0] = a0
    a_pal[:, 1] = a1
    gt = a0 > a1
    for i in range(1, 7):
        v_gt = ((7 - i) * a0 + i * a1) // 7
        v_le = ((5 - i) * a0 + i * a1) // 5 if i <= 4 else (0 if i == 5 else 255)
        a_pal[:, 1 + i] = np.where(gt, v_gt, v_le)

    a_bits = np.zeros((n_blocks,), dtype=np.uint64)
    for b_idx in range(6):
        a_bits |= data[:, 2 + b_idx].astype(np.uint64) << (8 * b_idx)
    a_sel = ((a_bits[:, None] >> (3 * np.arange(16, dtype=np.uint64)[None, :])) & 0x7).astype(np.int32)
    alpha_u8 = np.take_along_axis(a_pal, a_sel, axis=1)

    # Decode BC1 8-byte color block
    c0 = data[:, 8].astype(np.uint16) | (data[:, 9].astype(np.uint16) << 8)
    c1 = data[:, 10].astype(np.uint16) | (data[:, 11].astype(np.uint16) << 8)

    def _u565(c: np.ndarray) -> np.ndarray:
        r = ((c >> 11) & 31).astype(np.int32)
        g = ((c >> 5) & 63).astype(np.int32)
        b = (c & 31).astype(np.int32)
        return np.stack(((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)), axis=1)

    p0 = _u565(c0)
    p1 = _u565(c1)
    c_gt = (c0 > c1)[:, None]
    p2 = np.where(c_gt, (2 * p0 + p1) // 3, (p0 + p1) // 2)
    p3 = np.where(c_gt, (p0 + 2 * p1) // 3, 0)
    c_pal = np.stack((p0, p1, p2, p3), axis=1)  # (N, 4, 3)

    c_bits = (
        data[:, 12].astype(np.uint32)
        | (data[:, 13].astype(np.uint32) << 8)
        | (data[:, 14].astype(np.uint32) << 16)
        | (data[:, 15].astype(np.uint32) << 24)
    )
    c_sel = ((c_bits[:, None] >> (2 * np.arange(16, dtype=np.uint32)[None, :])) & 0x3).astype(np.int32)
    rgb_u8 = np.take_along_axis(c_pal, c_sel[:, :, None], axis=1)  # (N, 16, 3)

    rgba_blocks = np.concatenate((rgb_u8, alpha_u8[:, :, None]), axis=2).astype(np.float32) / 255.0
    img = rgba_blocks.reshape(by, bx, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(h, w, 4)
    return w, h, mip_count, fourcc, img


# ---------------------------------------------------------------------------
# Unit tests (always run, no external data required)
# ---------------------------------------------------------------------------

def test_dxt5nm_encoding_and_roundtrip(tmp_path: Path) -> None:
    """Verify DXT5nm encodes X in Alpha (A), Y in Green (G), R=255, B=0 matching main_frag_sampling.glsl."""
    yy, xx = np.mgrid[:64, :64].astype(np.float32)
    nx = 0.55 * np.sin(xx / 64.0 * 2.0 * np.pi)
    ny = 0.45 * np.cos(yy / 64.0 * 2.0 * np.pi)
    nz = np.sqrt(np.maximum(0.0, 1.0 - nx * nx - ny * ny))
    n_xyz = np.stack((nx, ny, nz), axis=2).astype(np.float32)

    out = tmp_path / "test_nrm.dds"
    scr.write_dds_dxt5nm(out, n_xyz)
    w, h, mips, fourcc, dec = _decode_dxt5_level0(out)
    assert (w, h, mips, fourcc) == (64, 64, 7, b"DXT5")

    assert np.all(dec[:, :, 0] > 0.98), "R channel must be 255 in DXT5nm"
    assert np.all(dec[:, :, 2] < 0.02), "B channel must be 0 in DXT5nm"
    dec_nx = dec[:, :, 3] * 2.0 - 1.0
    dec_ny = dec[:, :, 1] * 2.0 - 1.0
    assert np.max(np.abs(dec_nx - nx)) < 0.04
    assert np.max(np.abs(dec_ny - ny)) < 0.04


def test_flipbook_cell_border_alpha_zero() -> None:
    """Ensure outer 2px margin of all 64 cells in an 8x8 atlas is strictly alpha == 0."""
    atlas = np.ones((1024, 1024, 4), dtype=np.float32)
    masked = scr.enforce_flipbook_cell_border_alpha_zero(atlas, grid=8, border_px=2, feather_px=4)
    for r in range(8):
        for c in range(8):
            cell = masked[r * 128:(r + 1) * 128, c * 128:(c + 1) * 128, 3]
            assert np.all(cell[:2, :] == 0.0)
            assert np.all(cell[-2:, :] == 0.0)
            assert np.all(cell[:, :2] == 0.0)
            assert np.all(cell[:, -2:] == 0.0)
            assert float(cell[64, 64]) == pytest.approx(1.0)


def test_seamless_overscan_tiling_continuity() -> None:
    """Verify seamless wrap produces zero seam discontinuity across top/bottom and left/right."""
    yy, xx = np.mgrid[:128, :128].astype(np.float32)
    img = np.stack((
        0.5 + 0.4 * np.sin(xx * 0.1 + yy * 0.05),
        0.6 + 0.3 * np.cos(xx * 0.08 - yy * 0.11),
        0.8 + 0.1 * np.sin(yy * 0.2),
        np.full((128, 128), 0.9, dtype=np.float32),
    ), axis=2).astype(np.float32)
    tiled = scr.make_seamless_tile_from_overscan(img, 64, 64, overlap_y=24, overlap_x=24, is_normal=False)
    assert tiled.shape == (64, 64, 4)
    # Periodic wrap boundary at row 0 / row 63 and col 0 / col 63 should be C1 continuous
    v_jump = np.max(np.abs(tiled[0, :, :3] - tiled[-1, :, :3]))
    v_step = np.percentile(np.abs(np.diff(tiled[:, :, :3], axis=0)), 99.0)
    assert v_jump <= v_step * 2.5


def test_staging_root_guard(tmp_path: Path) -> None:
    live = Path.home() / ".local/share/gothic-ai/content"
    with pytest.raises(ValueError, match="live content root"):
        scr.check_staging_root(live)
    with pytest.raises(ValueError, match="live content root"):
        scr.check_staging_root(live / "materials")
    ok = scr.check_staging_root(tmp_path / "staging")
    assert ok == (tmp_path / "staging").resolve()


def test_no_numpy_procedural_standins() -> None:
    """Ensure M2 scripts contain no NumPy splatting/FBM procedural stand-in generators."""
    atlas_src = (WATER_DIR / "stflip_splash_atlas.py").read_text()
    cycles_src = (WATER_DIR / "stflip_cycles_render.py").read_text()
    for banned in ("splat_bilinear", "periodic_fbm_2d", "make_waterfall_detail_maps"):
        assert banned not in atlas_src, f"Found banned procedural helper {banned} in stflip_splash_atlas.py"
        assert banned not in cycles_src, f"Found banned procedural helper {banned} in stflip_cycles_render.py"
    assert "SplashFoamVol" not in cycles_src, "SplashFoamVol cotton cloud volume must be removed"


def test_pack_dds_unlinks_stale_cascade_and_requires_four_dds(tmp_path: Path) -> None:
    """Verify cmd_pack_dds works without wfall_cascade_fb.png and unlinks stale wfall_cascade_fb.dds."""
    import argparse
    from PIL import Image

    in_dir = tmp_path / "cycles_in"
    in_dir.mkdir()
    out_root = tmp_path / "staging"
    mat_dir = out_root / "materials" / "xardas-waterfall"
    mat_dir.mkdir(parents=True)
    stale = mat_dir / "wfall_cascade_fb.dds"
    stale.write_bytes(b"STALE")

    rgba_u8 = np.full((64, 64, 4), 200, dtype=np.uint8)
    Image.fromarray(rgba_u8, mode="RGBA").save(in_dir / "wfall_albedo.png")
    Image.fromarray(rgba_u8, mode="RGBA").save(in_dir / "wfall_mist_fb.png")
    Image.fromarray(rgba_u8, mode="RGBA").save(in_dir / "wfall_splash_fb.png")
    nrm = np.zeros((64, 64, 3), dtype=np.float32)
    nrm[:, :, 2] = 1.0
    np.save(in_dir / "wfall_normal.npy", nrm)

    rc = scr.cmd_pack_dds(argparse.Namespace(input=str(in_dir), out=str(out_root)))
    assert rc == 0
    assert not stale.exists(), "Stale wfall_cascade_fb.dds must be unlinked by pack-dds"
    for name in REQUIRED_DDS:
        assert (mat_dir / name).is_file()


def test_make_contacts_synthesizes_panel4_from_npy_and_rejects_black(tmp_path: Path) -> None:
    """Verify cmd_make_contacts never silently produces a black Panel 4."""
    import argparse
    from PIL import Image

    in_dir = tmp_path / "cycles_in"
    out_dir = tmp_path / "contacts"
    in_dir.mkdir()
    Image.fromarray(np.full((64, 64, 4), 180, dtype=np.uint8), mode="RGBA").save(in_dir / "wfall_albedo.png")

    yy, xx = np.mgrid[:64, :64].astype(np.float32)
    nx = 0.45 * np.sin(xx / 64.0 * 2.0 * np.pi)
    ny = 0.45 * np.cos(yy / 64.0 * 2.0 * np.pi)
    nz = np.sqrt(np.maximum(0.0, 1.0 - nx * nx - ny * ny))
    np.save(in_dir / "wfall_normal.npy", np.stack((nx, ny, nz), axis=2).astype(np.float32))

    rc = scr.cmd_make_contacts(argparse.Namespace(input=str(in_dir), out=str(out_dir)))
    assert rc == 0
    contact = np.asarray(Image.open(out_dir / "wfall_sheet_contact.png"), dtype=np.float32) / 255.0
    panel4 = contact[560:560 + 512, 536:536 + 512, :]
    assert float(np.mean(panel4)) > 0.25
    assert float(np.std(panel4[:, :, 0])) > 0.05

    # Reject flat/black normal visualization
    Image.fromarray(np.zeros((64, 64, 3), dtype=np.uint8), mode="RGB").save(in_dir / "wfall_normal_vis.png")
    with pytest.raises(RuntimeError, match="blank/flat"):
        scr.cmd_make_contacts(argparse.Namespace(input=str(in_dir), out=str(out_dir)))


# ---------------------------------------------------------------------------
# Staging DDS Integration Tests (run when M2 staging DDS outputs exist)
# ---------------------------------------------------------------------------

_HAS_STAGING_DDS = all((STAGING_MAT_DIR / name).is_file() for name in REQUIRED_DDS)


@pytest.mark.skipif(not _HAS_STAGING_DDS, reason="M2 staging DDS files not yet packed locally")
def test_staging_dds_formats_mipmaps_and_quality() -> None:
    expected_bytes = 128 + sum(max(1, (1024 >> m) // 4) ** 2 * 16 for m in range(11))
    assert not (STAGING_MAT_DIR / "wfall_cascade_fb.dds").exists(), (
        "Stale wfall_cascade_fb.dds must not remain in staging"
    )

    # 1. wfall_albedo.dds: 1024x1024 DXT5 RGBA, comet parcels (bright heads + dark troughs), seamless
    alb_path = STAGING_MAT_DIR / "wfall_albedo.dds"
    assert alb_path.stat().st_size == expected_bytes
    w, h, mips, fourcc, alb = _decode_dxt5_level0(alb_path)
    assert (w, h, mips, fourcc) == (1024, 1024, 11, b"DXT5")
    luma = 0.2126 * alb[:, :, 0] + 0.7152 * alb[:, :, 1] + 0.0722 * alb[:, :, 2]
    assert 0.40 < float(np.median(luma)) < 0.75, f"wfall_albedo median luma out of contrast range: {np.median(luma):.3f}"
    assert float(np.percentile(luma, 5.0)) < 0.45, "wfall_albedo troughs too bright (pastel/silk washout)"
    assert float(np.percentile(luma, 95.0)) > 0.85, "wfall_albedo bright comet heads below 0.85"
    assert float(np.percentile(alb[:, :, 3], 90.0)) >= 0.80, "wfall_albedo core alpha too low"
    assert float(np.mean(np.abs(alb[0, :, :3] - alb[-1, :, :3]))) < 0.05, "wfall_albedo vertical seam mismatch"
    assert float(np.mean(np.abs(alb[:, 0, :3] - alb[:, -1, :3]))) < 0.05, "wfall_albedo horizontal seam mismatch"

    # 2. wfall_normal.dds: 1024x1024 DXT5nm (A=nx, G=ny, R=255, B=0), non-flat relief, seamless
    nrm_path = STAGING_MAT_DIR / "wfall_normal.dds"
    assert nrm_path.stat().st_size == expected_bytes
    w, h, mips, fourcc, nrm = _decode_dxt5_level0(nrm_path)
    assert (w, h, mips, fourcc) == (1024, 1024, 11, b"DXT5")
    assert float(np.min(nrm[:, :, 0])) > 0.96, "DXT5nm R channel must be ~255"
    assert float(np.max(nrm[:, :, 2])) < 0.04, "DXT5nm B channel must be ~0"
    nx = nrm[:, :, 3] * 2.0 - 1.0
    ny = nrm[:, :, 1] * 2.0 - 1.0
    assert float(np.std(nx)) > 0.05 and float(np.std(ny)) > 0.05, (
        f"wfall_normal relief too low: std(nx)={np.std(nx):.4f}, std(ny)={np.std(ny):.4f}"
    )
    assert float(np.mean(np.abs(nrm[0, :, 1] - nrm[-1, :, 1]))) < 0.05, "wfall_normal vertical seam mismatch"
    assert float(np.mean(np.abs(nrm[:, 0, 3] - nrm[:, -1, 3]))) < 0.05, "wfall_normal horizontal seam mismatch"

    # 3-4. 8x8 Flipbooks (128x128 per cell, alpha==0 on 2px margins, non-blank interior)
    for fname, min_rgb in (
        ("wfall_mist_fb.dds", 0.78),
        ("wfall_splash_fb.dds", 0.55),
    ):
        fpath = STAGING_MAT_DIR / fname
        assert fpath.stat().st_size == expected_bytes
        w, h, mips, fourcc, fb = _decode_dxt5_level0(fpath)
        assert (w, h, mips, fourcc) == (1024, 1024, 11, b"DXT5")
        non_empty_cells = 0
        cell_coverages = []
        for r in range(8):
            for c in range(8):
                cell = fb[r * 128:(r + 1) * 128, c * 128:(c + 1) * 128, :]
                a = cell[:, :, 3]
                assert float(np.max(a[:2, :])) < 0.02, f"{fname} cell ({r},{c}) top border non-zero"
                assert float(np.max(a[-2:, :])) < 0.02, f"{fname} cell ({r},{c}) bottom border non-zero"
                assert float(np.max(a[:, :2])) < 0.02, f"{fname} cell ({r},{c}) left border non-zero"
                assert float(np.max(a[:, -2:])) < 0.02, f"{fname} cell ({r},{c}) right border non-zero"
                cell_coverages.append(float(np.mean(a > 0.15)))
                if float(np.max(a)) > 0.25:
                    non_empty_cells += 1
                    vis = a > 0.25
                    assert float(np.mean(cell[:, :, :3][vis])) > min_rgb, f"{fname} cell ({r},{c}) too dark"
        assert non_empty_cells >= 48, f"{fname}: too few non-empty cells ({non_empty_cells}/64)"

        if fname == "wfall_mist_fb.dds":
            a_all = fb[:, :, 3]
            nz_a = a_all[a_all > 0.05]
            assert len(nz_a) > 0 and float(np.mean(nz_a)) < 0.55, (
                f"wfall_mist_fb too opaque/dense (mean nz alpha={np.mean(nz_a):.3f})"
            )
            assert float(np.percentile(a_all, 99.0)) < 0.85, (
                f"wfall_mist_fb peak density too high (p99 alpha={np.percentile(a_all, 99.0):.3f})"
            )
        elif fname == "wfall_splash_fb.dds":
            assert float(np.median(cell_coverages)) < 0.50, (
                f"wfall_splash_fb cells look overly foggy/wide (median coverage={np.median(cell_coverages):.3f})"
            )
