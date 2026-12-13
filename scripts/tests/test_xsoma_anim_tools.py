"""Unit tests for Stage M1 native X-SOMA animation tools:
- character_tool.anim.xsoma_export (somaskel77 .npz -> native HUM_RIG_SOMA .json / .glb)
- character_tool.anim.xsoma_pack (gothic-xsoma-animations v1 pack/validate/remove)
- scripts/xsoma_anim_coverage.py (coverage merge, categorization, diff, markdown/JSON)
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CHAR_TOOL_SRC = REPO_ROOT / "character-tool" / "src"
SCRIPTS_DIR = REPO_ROOT / "scripts"
for p in (str(CHAR_TOOL_SRC), str(SCRIPTS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from character_tool.anim import retarget_soma as rs  # noqa: E402
from character_tool.anim import xsoma_export as xe  # noqa: E402
from character_tool.anim import xsoma_pack as xp  # noqa: E402
import xsoma_anim_coverage as xcov  # noqa: E402


def _write_synthetic_soma_mdh(path: Path) -> None:
    """Write a minimal valid HUM_RIG_SOMA.MDH.json containing Root + all 65 articulated joints."""
    s77 = rs.soma77_names()
    parent_by_name = {
        "Root": -1,
        "Hips": "Root",
        "Spine1": "Hips", "Spine2": "Spine1", "Chest": "Spine2",
        "Neck1": "Chest", "Neck2": "Neck1", "Head": "Neck2", "HeadEnd": "Head", "Jaw": "Head",
        "LeftEye": "Head", "RightEye": "Head",
        "LeftLeg": "Hips", "LeftShin": "LeftLeg", "LeftFoot": "LeftShin",
        "LeftToeBase": "LeftFoot", "LeftToeEnd": "LeftToeBase",
        "RightLeg": "Hips", "RightShin": "RightLeg", "RightFoot": "RightShin",
        "RightToeBase": "RightFoot", "RightToeEnd": "RightToeBase",
    }
    offsets = {
        "Root": (0.0, 0.0, 0.0),
        "Hips": (0.0, 100.0, 0.0),
        "Spine1": (0.0, 10.0, 0.0), "Spine2": (0.0, 12.0, 0.0), "Chest": (0.0, 14.0, 0.0),
        "Neck1": (0.0, 18.0, 0.0), "Neck2": (0.0, 6.0, 0.0), "Head": (0.0, 8.0, 0.0),
        "HeadEnd": (0.0, 12.0, 0.0), "Jaw": (0.0, -4.0, 6.0),
        "LeftEye": (-3.0, 4.0, 7.0), "RightEye": (3.0, 4.0, 7.0),
        "LeftLeg": (-10.0, -6.0, 0.0), "LeftShin": (0.0, -44.0, 0.0), "LeftFoot": (0.0, -42.0, 0.0),
        "LeftToeBase": (0.0, -8.0, 14.0), "LeftToeEnd": (0.0, 0.0, 6.0),
        "RightLeg": (10.0, -6.0, 0.0), "RightShin": (0.0, -44.0, 0.0), "RightFoot": (0.0, -42.0, 0.0),
        "RightToeBase": (0.0, -8.0, 14.0), "RightToeEnd": (0.0, 0.0, 6.0),
    }
    for side, sx in (("Left", -1.0), ("Right", 1.0)):
        parent_by_name[f"{side}Shoulder"] = "Chest"
        parent_by_name[f"{side}Arm"] = f"{side}Shoulder"
        parent_by_name[f"{side}ForeArm"] = f"{side}Arm"
        parent_by_name[f"{side}Hand"] = f"{side}ForeArm"
        offsets[f"{side}Shoulder"] = (sx * 6.0, 12.0, 0.0)
        offsets[f"{side}Arm"] = (sx * 14.0, 0.0, 0.0)
        offsets[f"{side}ForeArm"] = (sx * 28.0, 0.0, 0.0)
        offsets[f"{side}Hand"] = (sx * 26.0, 0.0, 0.0)
        for fn in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
            ks = ("1", "2", "3", "End") if fn == "Thumb" else ("1", "2", "3", "4", "End")
            prev = f"{side}Hand"
            for k in ks:
                nm = f"{side}Hand{fn}{k}"
                parent_by_name[nm] = prev
                offsets[nm] = (sx * 3.0, 0.0, 0.0)
                prev = nm

    all_names = ["Root"] + s77
    idx_map = {n: i for i, n in enumerate(all_names)}
    nodes = []
    for nm in all_names:
        p = parent_by_name[nm]
        pi = -1 if p == -1 else idx_map[p]
        ox, oy, oz = offsets[nm]
        # Column-major 4x4 translation matrix
        tr = [
            1.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0,
            ox, oy, oz, 1.0,
        ]
        nodes.append({"name": nm, "parent_index": pi, "transform": tr})

    doc = {
        "format": "gothic-model",
        "version": 1,
        "kind": "hierarchy",
        "data": {
            "nodes": nodes,
            "root_translation": [0.0, 0.0, 0.0],
        },
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc), encoding="utf-8")


def _write_synthetic_soma77_npz(path: Path, frames: int = 30, fps: float = 30.0) -> None:
    """Write a synthetic somaskel77 .npz with forward walking root travel + RightArm swing."""
    s77 = rs.soma77_names()
    si = {n: i for i, n in enumerate(s77)}
    # Build T-pose joint positions in RH Y-up meters (+X = Left, -X = Right, +Z = Forward)
    base_pos = np.zeros((77, 3), dtype=np.float64)
    base_pos[si["Hips"]] = [0.0, 1.00, 0.0]
    base_pos[si["Spine1"]] = [0.0, 1.10, 0.0]
    base_pos[si["Spine2"]] = [0.0, 1.22, 0.0]
    base_pos[si["Chest"]] = [0.0, 1.36, 0.0]
    base_pos[si["Neck1"]] = [0.0, 1.54, 0.0]
    base_pos[si["Neck2"]] = [0.0, 1.60, 0.0]
    base_pos[si["Head"]] = [0.0, 1.68, 0.0]
    base_pos[si["LeftLeg"]] = [0.10, 0.94, 0.0]
    base_pos[si["LeftShin"]] = [0.10, 0.50, 0.0]
    base_pos[si["LeftFoot"]] = [0.10, 0.08, 0.0]
    base_pos[si["LeftToeBase"]] = [0.10, 0.00, 0.14]
    base_pos[si["LeftToeEnd"]] = [0.10, 0.00, 0.20]
    base_pos[si["RightLeg"]] = [-0.10, 0.94, 0.0]
    base_pos[si["RightShin"]] = [-0.10, 0.50, 0.0]
    base_pos[si["RightFoot"]] = [-0.10, 0.08, 0.0]
    base_pos[si["RightToeBase"]] = [-0.10, 0.00, 0.14]
    base_pos[si["RightToeEnd"]] = [-0.10, 0.00, 0.20]
    for side, sx in (("Left", 1.0), ("Right", -1.0)):
        base_pos[si[f"{side}Shoulder"]] = [sx * 0.06, 1.48, 0.0]
        base_pos[si[f"{side}Arm"]] = [sx * 0.20, 1.48, 0.0]
        base_pos[si[f"{side}ForeArm"]] = [sx * 0.48, 1.48, 0.0]
        base_pos[si[f"{side}Hand"]] = [sx * 0.74, 1.48, 0.0]

    pos = np.broadcast_to(base_pos[None, :, :], (frames, 77, 3)).copy()
    rot = np.broadcast_to(np.eye(3)[None, None, :, :], (frames, 77, 3, 3)).copy()
    for t in range(frames):
        u = t / max(frames - 1, 1)
        pos[t, :, 2] += 1.2 * u  # 1.2 m forward travel
        ang = 0.8 * math.sin(u * math.pi)
        c, s = math.cos(ang), math.sin(ang)
        rz = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        for jn in ("RightArm", "RightForeArm", "RightHand"):
            rot[t, si[jn]] = rz

    np.savez(path, posed_joints=pos.astype(np.float32), global_rot_mats=rot.astype(np.float32), fps=np.float32(fps))


def test_gltf_trs_inverse_roundtrip():
    """Verify exact inverse of C++ gltf_skin_internal::gltfTrsToSample."""
    pos_cm = np.array([[12.5, 98.2, -34.7], [-5.0, 0.0, 120.0]], dtype=np.float64)
    q_wxyz = np.array([[0.9238795, 0.2, -0.3, 0.1], [0.7071068, -0.5, 0.3, -0.4]], dtype=np.float64)
    q_wxyz /= np.linalg.norm(q_wxyz, axis=-1, keepdims=True)

    t_m = xe._gothic_cm_to_gltf_m(pos_cm)
    q_xyzw = xe._asset_quat_to_gltf_xyzw(q_wxyz)

    # Apply exact C++ gltfTrsToSample formula:
    # sample.position = (-t[0]*100, t[1]*100, t[2]*100)
    # sample.rotation = (qw, -qx, qy, qz)
    rt_pos = np.stack([-t_m[:, 0] * 100.0, t_m[:, 1] * 100.0, t_m[:, 2] * 100.0], axis=-1)
    rt_q = np.stack([q_xyzw[:, 3], -q_xyzw[:, 0], q_xyzw[:, 1], q_xyzw[:, 2]], axis=-1)

    assert np.allclose(rt_pos, pos_cm, atol=1e-6)
    assert np.allclose(rt_q, q_wxyz, atol=1e-6)


def test_xsoma_export_json_glb_warp_mask(tmp_path: Path):
    rig_path = tmp_path / "HUM_RIG_SOMA.MDH.json"
    npz_path = tmp_path / "sample.npz"
    _write_synthetic_soma_mdh(rig_path)
    _write_synthetic_soma77_npz(npz_path, frames=30, fps=30.0)

    # 1) Full-body 60 fps JSON with warp
    out_json = tmp_path / "T_1HATTACKL.json"
    stats = xe.export_clip(
        npz_path, rig_path, out_json, "T_1HATTACKL",
        dst_fps=60.0, warp_keys=[(0.0, 0.0), (0.5, 0.35), (0.96, 0.80)],
    )
    assert out_json.is_file()
    assert stats["fps"] == 60.0
    assert stats["frames"] == 49  # round(0.80 * 60) + 1
    assert stats["root_path_cm"] > 100.0

    doc = json.loads(out_json.read_text(encoding="utf-8"))
    assert doc["format"] == 1
    assert doc["fps"] == 60.0
    assert len(doc["clips"]) == 1
    clip = doc["clips"][0]
    assert clip["name"] == "T_1HATTACKL"
    # Verify exact frameCount formula used by AnimRetarget::loadLibrary: ceil(duration * fps) + 1 == frames
    times = clip["tracks"][0]["times"]
    assert math.ceil(times[-1] * 60.0) + 1 == stats["frames"]
    # Zero BIP01 bones anywhere
    for node in doc["skeleton"]:
        assert not node["name"].upper().startswith("BIP01")
    for tr in clip["tracks"]:
        assert not tr["bone"].upper().startswith("BIP01")

    # 2) Upper-body partial mask JSON (only Spine1 subtree, no Root/Hips/Legs)
    out_ub = tmp_path / "T_GESTURE.json"
    ub_stats = xe.export_clip(
        npz_path, rig_path, out_ub, "T_GESTURE",
        dst_fps=30.0, mask="upper_body", mask_root="Spine1", mirror_x=True,
    )
    ub_doc = json.loads(out_ub.read_text(encoding="utf-8"))
    ub_bones = {tr["bone"] for tr in ub_doc["clips"][0]["tracks"]}
    assert "Spine1" in ub_bones and "RightArm" in ub_bones and "LeftArm" in ub_bones
    assert "Root" not in ub_bones and "Hips" not in ub_bones and "LeftLeg" not in ub_bones
    assert ub_stats["bones"] < 60

    # 3) Animation-only binary GLB (glTF 2.0)
    out_glb = tmp_path / "T_1HATTACKL.glb"
    glb_stats = xe.export_clip(npz_path, rig_path, out_glb, "T_1HATTACKL", dst_fps=30.0)
    raw = out_glb.read_bytes()
    magic, ver, total_len = struct.unpack_from("<III", raw, 0)
    assert magic == 0x46546C67 and ver == 2 and total_len == len(raw)
    assert glb_stats["frames"] == 30

    # 4) somaskel30 (30-joint) .npz export with mirror
    d77 = np.load(npz_path)
    s77 = rs.soma77_names()
    idx30 = [s77.index(rs.SOMA77_FOR_30.get(n, n)) for n in rs.SOMA30]
    npz30 = tmp_path / "sample30.npz"
    np.savez(
        npz30,
        posed_joints=d77["posed_joints"][:, idx30],
        global_rot_mats=d77["global_rot_mats"][:, idx30],
        fps=d77["fps"],
    )
    out30 = tmp_path / "S_HGUARD.json"
    stats30 = xe.export_clip(npz30, rig_path, out30, "S_HGUARD", dst_fps=30.0, mirror_x=True)
    assert out30.is_file()
    assert stats30["frames"] == 30
    assert stats30["bones"] == 66  # Root + 65 articulated X-SOMA joints
    doc30 = json.loads(out30.read_text(encoding="utf-8"))
    assert len(doc30["clips"][0]["tracks"]) == 66

    # 5) Crouched start pose preserves solved absolute initial pelvis height below bind height
    pos_crouch = d77["posed_joints"].copy()
    # Bend knees forward (+Z) preserving true thigh/shin bone lengths while lowering pelvis by 0.30 m
    for j_idx, j_name in enumerate(s77):
        if not any(tok in j_name for tok in ("Shin", "Foot", "Toe")):
            pos_crouch[:, j_idx, 1] -= 0.30
    for side in ("Left", "Right"):
        sh = s77.index(f"{side}Shin")
        pos_crouch[:, sh, 1] = 0.36
        pos_crouch[:, sh, 2] += 0.33
    npz_crouch = tmp_path / "crouch.npz"
    np.savez(npz_crouch, posed_joints=pos_crouch, global_rot_mats=d77["global_rot_mats"], fps=d77["fps"])
    out_crouch = tmp_path / "S_CROUCH.json"
    xe.export_clip(npz_crouch, rig_path, out_crouch, "S_CROUCH", dst_fps=30.0)
    crouch_doc = json.loads(out_crouch.read_text(encoding="utf-8"))
    hips_track = next(tr for tr in crouch_doc["clips"][0]["tracks"] if tr["bone"] == "Hips")
    # Bind Hips height is 1.00 m (100 cm); crouched initial Hips Y must be ~0.70 m, not reset to 1.00 m.
    assert hips_track["translation"][0][1] < 0.80

    # 6) 100STYLE-layout .bvh input end-to-end export
    bvh_path = tmp_path / "walk100style.bvh"
    bvh_text = """HIERARCHY
ROOT Hips
{
  OFFSET 0.0 100.0 0.0
  CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation
  JOINT Chest
  {
    OFFSET 0.0 10.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT Chest3
    {
      OFFSET 0.0 12.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT Chest4
      {
        OFFSET 0.0 14.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT Neck
        {
          OFFSET 0.0 18.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT Head
          {
            OFFSET 0.0 14.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            End Site { OFFSET 0.0 12.0 0.0 }
          }
        }
        JOINT LeftCollar
        {
          OFFSET 6.0 12.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT LeftShoulder
          {
            OFFSET 14.0 0.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            JOINT LeftElbow
            {
              OFFSET 28.0 0.0 0.0
              CHANNELS 3 Zrotation Xrotation Yrotation
              JOINT LeftWrist
              {
                OFFSET 26.0 0.0 0.0
                CHANNELS 3 Zrotation Xrotation Yrotation
                End Site { OFFSET 10.0 0.0 0.0 }
              }
            }
          }
        }
        JOINT RightCollar
        {
          OFFSET -6.0 12.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT RightShoulder
          {
            OFFSET -14.0 0.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            JOINT RightElbow
            {
              OFFSET -28.0 0.0 0.0
              CHANNELS 3 Zrotation Xrotation Yrotation
              JOINT RightWrist
              {
                OFFSET -26.0 0.0 0.0
                CHANNELS 3 Zrotation Xrotation Yrotation
                End Site { OFFSET -10.0 0.0 0.0 }
              }
            }
          }
        }
      }
    }
  }
  JOINT LeftHip
  {
    OFFSET 10.0 -6.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT LeftKnee
    {
      OFFSET 0.0 -44.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT LeftAnkle
      {
        OFFSET 0.0 -42.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT LeftToe
        {
          OFFSET 0.0 -8.0 14.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          End Site { OFFSET 0.0 0.0 6.0 }
        }
      }
    }
  }
  JOINT RightHip
  {
    OFFSET -10.0 -6.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT RightKnee
    {
      OFFSET 0.0 -44.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT RightAnkle
      {
        OFFSET 0.0 -42.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT RightToe
        {
          OFFSET 0.0 -8.0 14.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          End Site { OFFSET 0.0 0.0 6.0 }
        }
      }
    }
  }
}
MOTION
Frames: 10
Frame Time: 0.0166667
"""
    # 22 joints total -> 6 + 21*3 = 69 channels per frame
    bvh_frames = []
    for f in range(10):
        vals = [0.0, 100.0, float(f * 5.0)] + [0.0] * 66
        bvh_frames.append(" ".join(f"{v:.4f}" for v in vals))
    bvh_path.write_text(bvh_text + "\n".join(bvh_frames) + "\n", encoding="utf-8")
    out_bvh = tmp_path / "S_BVHWALK.json"
    bvh_stats = xe.export_clip(bvh_path, rig_path, out_bvh, "S_BVHWALK", trim=(0, 8), dst_fps=30.0)
    assert out_bvh.is_file()
    assert bvh_stats["bones"] == 66
    assert bvh_stats["root_path_cm"] > 20.0

    # 7) LAFAN1-layout .bvh input end-to-end export
    lafan_path = tmp_path / "walk_lafan1.bvh"
    lafan_text = """HIERARCHY
ROOT Hips
{
  OFFSET 0.0 100.0 0.0
  CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation
  JOINT Spine
  {
    OFFSET 0.0 10.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT Spine1
    {
      OFFSET 0.0 12.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT Spine2
      {
        OFFSET 0.0 14.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT Neck
        {
          OFFSET 0.0 18.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT Head
          {
            OFFSET 0.0 14.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            End Site { OFFSET 0.0 12.0 0.0 }
          }
        }
        JOINT LeftShoulder
        {
          OFFSET 6.0 12.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT LeftArm
          {
            OFFSET 14.0 0.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            JOINT LeftForeArm
            {
              OFFSET 28.0 0.0 0.0
              CHANNELS 3 Zrotation Xrotation Yrotation
              JOINT LeftHand
              {
                OFFSET 26.0 0.0 0.0
                CHANNELS 3 Zrotation Xrotation Yrotation
                End Site { OFFSET 10.0 0.0 0.0 }
              }
            }
          }
        }
        JOINT RightShoulder
        {
          OFFSET -6.0 12.0 0.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          JOINT RightArm
          {
            OFFSET -14.0 0.0 0.0
            CHANNELS 3 Zrotation Xrotation Yrotation
            JOINT RightForeArm
            {
              OFFSET -28.0 0.0 0.0
              CHANNELS 3 Zrotation Xrotation Yrotation
              JOINT RightHand
              {
                OFFSET -26.0 0.0 0.0
                CHANNELS 3 Zrotation Xrotation Yrotation
                End Site { OFFSET -10.0 0.0 0.0 }
              }
            }
          }
        }
      }
    }
  }
  JOINT LeftUpLeg
  {
    OFFSET 10.0 -6.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT LeftLeg
    {
      OFFSET 0.0 -44.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT LeftFoot
      {
        OFFSET 0.0 -42.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT LeftToeBase
        {
          OFFSET 0.0 -8.0 14.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          End Site { OFFSET 0.0 0.0 6.0 }
        }
      }
    }
  }
  JOINT RightUpLeg
  {
    OFFSET -10.0 -6.0 0.0
    CHANNELS 3 Zrotation Xrotation Yrotation
    JOINT RightLeg
    {
      OFFSET 0.0 -44.0 0.0
      CHANNELS 3 Zrotation Xrotation Yrotation
      JOINT RightFoot
      {
        OFFSET 0.0 -42.0 0.0
        CHANNELS 3 Zrotation Xrotation Yrotation
        JOINT RightToeBase
        {
          OFFSET 0.0 -8.0 14.0
          CHANNELS 3 Zrotation Xrotation Yrotation
          End Site { OFFSET 0.0 0.0 6.0 }
        }
      }
    }
  }
}
MOTION
Frames: 10
Frame Time: 0.0333333
"""
    lafan_path.write_text(lafan_text + "\n".join(bvh_frames) + "\n", encoding="utf-8")
    out_lafan = tmp_path / "S_LAFANWALK.json"
    lafan_stats = xe.export_clip(lafan_path, rig_path, out_lafan, "S_LAFANWALK", dst_fps=30.0)
    assert out_lafan.is_file()
    assert lafan_stats["bones"] == 66
    assert lafan_stats["root_path_cm"] > 30.0

    # 8) Seamless stationary loop closure (--loop + --loop-sec) aligns with engine cyclic loopFrames()
    out_loop = tmp_path / "S_LGUARD_LOOP.json"
    loop_stats = xe.export_clip(
        npz_path, rig_path, out_loop, "S_LGUARD",
        dst_fps=30.0, loop=True, loop_sec=0.6,
    )
    assert out_loop.is_file()
    assert loop_stats["loop"] is True
    assert loop_stats["frames"] == 18  # round(0.6 * 30) cyclic keys (duplicate final key dropped for stationary loopFrames())
    assert loop_stats["duration_sec"] == 0.6
    assert loop_stats["seam_max_deg"] < 1e-3
    assert loop_stats["seam_pos_cm"] < 1e-3
    assert loop_stats["seam_vel_deg_per_frame"] < 1e-3

    # 9) C1 velocity continuity across wrap for half-sine 30*sin(pi*t) (0 deg pose seam, opposite endpoint velocities)
    T_sin = 31
    u_sin = np.linspace(0.0, 1.0, T_sin)
    ang_rad = np.radians(30.0 * np.sin(np.pi * u_sin))
    pos_sin = np.zeros((T_sin, 2, 3), dtype=np.float64)
    pos_sin[:, 0, 1] = 100.0 + 5.0 * np.sin(np.pi * u_sin)
    q_sin = np.zeros((T_sin, 2, 4), dtype=np.float64)
    q_sin[:, :, 0] = 1.0
    q_sin[:, 1, 0] = np.cos(0.5 * ang_rad)
    q_sin[:, 1, 3] = np.sin(0.5 * ang_rad)
    _, _, vel_before = xe._seam_metrics(pos_sin, q_sin)
    assert vel_before > 5.0  # ~6.27 deg/frame wrap kink before closure
    pos_closed, q_closed = xe.close_loop_seam(pos_sin, q_sin)
    assert q_closed.shape[0] == T_sin - 1  # duplicate endpoint removed for stationary cyclic playback
    _, wrap_kink = xe._cyclic_wrap_kink_deg(q_closed)
    assert wrap_kink < 1.5  # smooth cyclic deceleration across N-2 -> N-1 -> 0 -> 1
    # Verify cyclic wrap step (N-1 -> 0) matches outgoing step (0 -> 1) exactly
    w_wrap = xe._quat_log_vec(xe._quat_mul(xe._quat_conj(q_closed[-1]), q_closed[0]))
    w_next = xe._quat_log_vec(xe._quat_mul(xe._quat_conj(q_closed[0]), q_closed[1]))
    assert float(np.max(np.degrees(np.linalg.norm(w_next - w_wrap, axis=-1)))) < 1e-4
    v_wrap_pos = pos_closed[0, 0, 1] - pos_closed[-1, 0, 1]
    v_next_pos = pos_closed[1, 0, 1] - pos_closed[0, 0, 1]
    assert abs(v_next_pos - v_wrap_pos) < 1e-6

    # 10) Playback-level cyclic sampling check on full-period 30*sin(2*pi*t) (31 samples -> 30 cyclic keys, zero wrap pause!)
    ang_full = np.radians(30.0 * np.sin(2.0 * np.pi * u_sin))
    pos_full = np.zeros((T_sin, 2, 3), dtype=np.float64)
    q_full = np.zeros((T_sin, 2, 4), dtype=np.float64)
    q_full[:, :, 0] = 1.0
    q_full[:, 1, 0] = np.cos(0.5 * ang_full)
    q_full[:, 1, 3] = np.sin(0.5 * ang_full)
    _, q_cyc = xe.close_loop_seam(pos_full, q_full)
    assert q_cyc.shape[0] == 30
    # Engine AnimSample::keys cyclic sequence: frame k -> (k+1) % 30
    wrap_step_deg, cyc_kink_deg = xe._cyclic_wrap_kink_deg(q_cyc)
    # Full sine step at t=0/1 is 30 * sin(2*pi/30) = 6.237 deg/frame — must NOT pause to 0 deg/frame at wrap!
    assert abs(wrap_step_deg - 30.0 * math.sin(2.0 * math.pi / 30.0)) < 1e-4
    # Analytic discrete curvature between step 28->29 and step 29->0 of 30*sin(2*pi*k/30) is ~0.273 deg.
    expected_curv = abs(30.0 * (math.sin(2.0 * math.pi / 30.0) - (math.sin(4.0 * math.pi / 30.0) - math.sin(2.0 * math.pi / 30.0))))
    assert abs(cyc_kink_deg - expected_curv) < 1e-4


def test_xsoma_pack_validate_merge_and_remove(tmp_path: Path):
    rig_path = tmp_path / "content" / "models" / "HUM_RIG_SOMA.MDH.json"
    npz_path = tmp_path / "src" / "sample.npz"
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    _write_synthetic_soma_mdh(rig_path)
    _write_synthetic_soma77_npz(npz_path, frames=20, fps=30.0)

    clip_json = tmp_path / "src" / "T_1HATTACKL.json"
    clip_glb = tmp_path / "src" / "T_GESTURE.glb"
    xe.export_clip(npz_path, rig_path, clip_json, "T_1HATTACKL", dst_fps=60.0)
    xe.export_clip(npz_path, rig_path, clip_glb, "T_GESTURE", dst_fps=30.0, mask="upper_body")

    # Synthetic base MSB for key validation
    base_models = tmp_path / "base_models"
    base_models.mkdir()
    (base_models / "HUMANS.MSB.json").write_text(json.dumps({
        "data": {"animations": [{"name": "T_GESTURE"}], "aliases": []}
    }), encoding="utf-8")
    (base_models / "HUMANS_1HST2.MSB.json").write_text(json.dumps({
        "data": {"animations": [{"name": "T_1HATTACKL"}], "aliases": []}
    }), encoding="utf-8")

    content_dir = tmp_path / "content"
    manifest_path, summary = xp.pack_xsoma_clips(
        content_dir,
        [
            {
                "key": "humans_1hst2:t_1hattackl",
                "file": str(clip_json),
                "clip": "T_1HATTACKL",
                "layer_mask": "full_body",
                "fps": 60.0,
                "blend_in_ms": 70,
                "blend_out_ms": 100,
                "events": {"parry_frame": []},
            },
            {
                "key": "HUMANS:T_GESTURE",
                "file": str(clip_glb),
                "clip": "T_GESTURE",
                "layer_mask": "upper_body",
                "mask_root": "Spine1",
                "blend_in_ms": 0,
                "blend_out_ms": 0,
            },
        ],
        base_models_dir=base_models,
        strict_keys=True,
    )
    assert summary["packed"] == 2 and summary["total_clips"] == 2
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["format"] == "gothic-xsoma-animations"
    assert manifest["version"] == 1
    assert list(manifest["clips"].keys()) == ["HUMANS:T_GESTURE", "HUMANS_1HST2:T_1HATTACKL"]
    assert manifest["clips"]["HUMANS:T_GESTURE"]["blend_in_ms"] == 0
    assert (content_dir / "animations" / "xsoma" / "T_1HATTACKL.json").is_file()
    assert (content_dir / "animations" / "xsoma" / "T_GESTURE.glb").is_file()

    # Path traversal rejection
    with pytest.raises(ValueError, match="unsafe destination"):
        xp.pack_xsoma_clips(content_dir, [{"key": "HUMANS:T_GESTURE", "file": str(clip_json), "dest": "../escape.json"}])

    # BIP01 track rejection
    bad_bip = tmp_path / "src" / "bad_bip.json"
    bad_bip.write_text(json.dumps({
        "format": 1, "fps": 30,
        "skeleton": [{"name": "BIP01 PELVIS", "parent": -1, "translation": [0, 1, 0]}],
        "clips": [{"name": "BAD", "tracks": [{"bone": "BIP01 PELVIS", "times": [0], "rotation": [[0, 0, 0, 1]]}]}],
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="BIP01"):
        xp.pack_xsoma_clips(content_dir, [{"key": "HUMANS:T_GESTURE", "file": str(bad_bip), "clip": "BAD"}])

    # Unknown MSB key rejected under strict_keys=True
    with pytest.raises(ValueError, match="not found in base MSB"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:NONEXISTENT_CLIP", "file": str(clip_json), "clip": "T_1HATTACKL"}],
            base_models_dir=base_models,
            strict_keys=True,
        )

    # Missing or empty --base-models rejected under strict_keys=True
    with pytest.raises(ValueError, match="--strict-keys requires"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:TYPO_KEY", "file": str(clip_json), "clip": "T_1HATTACKL"}],
            base_models_dir=None,
            strict_keys=True,
        )
    with pytest.raises(ValueError, match="--strict-keys requires"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:TYPO_KEY", "file": str(clip_json), "clip": "T_1HATTACKL"}],
            base_models_dir=tmp_path / "does_not_exist",
            strict_keys=True,
        )

    # Destination collision between distinct source variants is rejected without overwriting disk file
    variant_dir = tmp_path / "novice"
    variant_dir.mkdir()
    novice_clip = variant_dir / "T_1HATTACKL.json"
    xe.export_clip(npz_path, rig_path, novice_clip, "T_1HATTACKL", dst_fps=30.0)
    orig_bytes = (content_dir / "animations" / "xsoma" / "T_1HATTACKL.json").read_bytes()
    with pytest.raises(ValueError, match="collides with existing key"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:T_GESTURE", "file": str(novice_clip), "clip": "T_1HATTACKL"}],
        )
    assert (content_dir / "animations" / "xsoma" / "T_1HATTACKL.json").read_bytes() == orig_bytes

    # Explicit distinct --dest resolves the variant collision cleanly
    xp.pack_xsoma_clips(
        content_dir,
        [{"key": "HUMANS:T_GESTURE", "file": str(novice_clip), "dest": "HUMANS__T_1HATTACKL.json", "clip": "T_1HATTACKL"}],
    )
    assert (content_dir / "animations" / "xsoma" / "HUMANS__T_1HATTACKL.json").is_file()
    assert (content_dir / "animations" / "xsoma" / "T_1HATTACKL.json").read_bytes() == orig_bytes

    # Clip destination colliding with manifest.json is rejected before touching files
    manifest_named_clip = tmp_path / "src" / "manifest.json"
    xe.export_clip(npz_path, rig_path, manifest_named_clip, "T_1HATTACKL", dst_fps=30.0)
    with pytest.raises(ValueError, match="collides with manifest"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:T_GESTURE", "file": str(manifest_named_clip), "clip": "T_1HATTACKL"}],
        )
    with pytest.raises(ValueError, match="collides with manifest"):
        xp.pack_xsoma_clips(
            content_dir,
            [{"key": "HUMANS:T_GESTURE", "file": str(clip_json), "dest": "manifest.json", "clip": "T_1HATTACKL"}],
        )

    # Rollback via remove_xsoma_keys
    rem = xp.remove_xsoma_keys(content_dir, ["HUMANS:T_GESTURE"])
    assert rem["removed"] == 1 and rem["total_clips"] == 1


def test_xsoma_anim_coverage_merge_classify_and_diff(tmp_path: Path):
    cov_a = tmp_path / "before.json"
    cov_b = tmp_path / "after.json"

    cov_a.write_text(json.dumps({
        "format": "gothic-anim-coverage",
        "version": 1,
        "totalVisibleSec": 15.0,
        "paths": {
            "motionmatch": {"visibleTimeSec": 3.0, "activeTimeSec": 3.5, "visibleFrames": 180},
            "xsoma-native": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "legacy-bip01": {"visibleTimeSec": 12.0, "activeTimeSec": 14.0, "visibleFrames": 720},
        },
        "entries": [
            {"key": "LOCOMATCH:locomatch", "path": "motionmatch", "evalCount": 200, "visibleFrames": 180, "activeTimeSec": 3.5, "visibleTimeSec": 3.0},
            {"key": "GOBBO:S_FISTRUN", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 5.0, "visibleTimeSec": 5.0},
            {"key": "HUMANS:S_CHAIR_S1", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 240, "activeTimeSec": 5.0, "visibleTimeSec": 4.0},
            {"key": "HUMANS_1HST2:T_1HATTACKL", "path": "legacy-bip01", "evalCount": 150, "visibleFrames": 120, "activeTimeSec": 2.5, "visibleTimeSec": 2.0},
            {"key": "HUMANS:T_DIALOGGESTURE_01", "path": "legacy-bip01", "evalCount": 80, "visibleFrames": 60, "activeTimeSec": 1.5, "visibleTimeSec": 1.0},
        ],
    }), encoding="utf-8")

    cov_b.write_text(json.dumps({
        "format": "gothic-anim-coverage",
        "version": 1,
        "totalVisibleSec": 15.0,
        "paths": {
            "motionmatch": {"visibleTimeSec": 3.0, "activeTimeSec": 3.5, "visibleFrames": 180},
            "xsoma-native": {"visibleTimeSec": 2.0, "activeTimeSec": 2.5, "visibleFrames": 120},
            "legacy-bip01": {"visibleTimeSec": 10.0, "activeTimeSec": 11.5, "visibleFrames": 600},
        },
        "entries": [
            {"key": "LOCOMATCH:locomatch", "path": "motionmatch", "evalCount": 200, "visibleFrames": 180, "activeTimeSec": 3.5, "visibleTimeSec": 3.0},
            {"key": "GOBBO:S_FISTRUN", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 5.0, "visibleTimeSec": 5.0},
            {"key": "HUMANS:S_CHAIR_S1", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 240, "activeTimeSec": 5.0, "visibleTimeSec": 4.0},
            {"key": "HUMANS_1HST2:T_1HATTACKL", "path": "xsoma-native", "evalCount": 150, "visibleFrames": 120, "activeTimeSec": 2.5, "visibleTimeSec": 2.0},
            {"key": "HUMANS:T_DIALOGGESTURE_01", "path": "legacy-bip01", "evalCount": 80, "visibleFrames": 60, "activeTimeSec": 1.5, "visibleTimeSec": 1.0},
        ],
    }), encoding="utf-8")

    assert xcov.classify_clip("GOBBO:S_FISTRUN") == "monster"
    assert not xcov.is_human_key("GOBBO:S_FISTRUN")
    assert xcov.classify_clip("HUMANS:S_CHAIR_S1") == "mobsi-routine"
    assert xcov.classify_clip("HUMANS_1HST2:T_1HATTACKL") == "combat-1h"
    assert xcov.classify_clip("HUMANS:T_DIALOGGESTURE_01") == "dialog-gesture"
    assert xcov.classify_clip("HUMANS_TORCH:S_TORCH") == "item-overlay"
    assert xcov.classify_clip("LOCOMATCH:locomatch") == "locomotion-2a"

    summary = xcov.summarize_coverage(xcov.load_coverage([cov_a], humans_only=True), top_n=10)
    assert summary["xsoma_total_pct"] == 30.0
    assert summary["top_legacy"][0]["key"] == "HUMANS:S_CHAIR_S1"
    assert summary["top_legacy"][-1]["cum_legacy_pct"] == 100.0
    md = xcov.format_markdown(summary)
    assert "HUMANS:S_CHAIR_S1" in md and "motionmatch" in md and "GOBBO" not in md

    diff = xcov.compare_coverage(
        xcov.load_coverage([cov_a], humans_only=True),
        xcov.load_coverage([cov_b], humans_only=True),
    )
    assert diff["delta_xsoma_pct"] == 20.0
    assert diff["newly_native_clips"] == ["HUMANS_1HST2:T_1HATTACKL"]

    # Mixed-backend snapshot compared against itself must not report already-native clips as newly native.
    cov_mixed = tmp_path / "mixed.json"
    cov_mixed.write_text(json.dumps({
        "format": "gothic-anim-coverage",
        "version": 1,
        "totalVisibleSec": 10.0,
        "paths": {
            "motionmatch": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "xsoma-native": {"visibleTimeSec": 2.0, "activeTimeSec": 2.0, "visibleFrames": 60},
            "legacy-bip01": {"visibleTimeSec": 8.0, "activeTimeSec": 8.0, "visibleFrames": 240},
        },
        "entries": [
            {"key": "HUMANS:S_HGUARD", "path": "xsoma-native", "evalCount": 60, "visibleFrames": 60, "activeTimeSec": 2.0, "visibleTimeSec": 2.0},
            {"key": "HUMANS:S_HGUARD", "path": "legacy-bip01", "evalCount": 240, "visibleFrames": 240, "activeTimeSec": 8.0, "visibleTimeSec": 8.0},
        ],
    }), encoding="utf-8")
    self_diff = xcov.compare_coverage(
        xcov.load_coverage([cov_mixed], humans_only=True),
        xcov.load_coverage([cov_mixed], humans_only=True),
    )
    assert self_diff["delta_xsoma_pct"] == 0.0
    assert self_diff["newly_native_clips"] == []

    # All-human dump with simultaneous native upper_body overlay over legacy base:
    # --humans-only filters nothing out, so actor-frame totals (10 s total, 0% base native) must stay intact.
    cov_overlay = tmp_path / "overlay_only_humans.json"
    cov_overlay.write_text(json.dumps({
        "format": "gothic-anim-coverage",
        "version": 1,
        "totalVisibleSec": 10.0,
        "paths": {
            "motionmatch": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "xsoma-native": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "legacy-bip01": {"visibleTimeSec": 10.0, "activeTimeSec": 10.0, "visibleFrames": 300},
        },
        "entries": [
            {"key": "HUMANS:S_RUN", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 10.0, "visibleTimeSec": 10.0},
            {"key": "HUMANS:T_DIALOGGESTURE_01", "path": "xsoma-native", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 10.0, "visibleTimeSec": 10.0},
        ],
    }), encoding="utf-8")
    ov_sum = xcov.summarize_coverage(xcov.load_coverage([cov_overlay], humans_only=True))
    assert ov_sum["metric_scope"] == "actor-frames"
    assert ov_sum["total_visible_sec"] == 10.0
    assert ov_sum["paths"]["xsoma-native"]["visible_pct"] == 0.0
    assert ov_sum["paths"]["legacy-bip01"]["visible_pct"] == 100.0

    # Comparing an all-human dump against the same human data + an invisible monster entry
    # must normalize both sides to the same metric scope and yield 0.0 delta.
    cov_overlay_monster = tmp_path / "overlay_plus_monster.json"
    cov_overlay_monster.write_text(json.dumps({
        "format": "gothic-anim-coverage",
        "version": 1,
        "totalVisibleSec": 10.0,
        "paths": {
            "motionmatch": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "xsoma-native": {"visibleTimeSec": 0.0, "activeTimeSec": 0.0, "visibleFrames": 0},
            "legacy-bip01": {"visibleTimeSec": 10.0, "activeTimeSec": 10.0, "visibleFrames": 300},
        },
        "entries": [
            {"key": "HUMANS:S_RUN", "path": "legacy-bip01", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 10.0, "visibleTimeSec": 10.0},
            {"key": "HUMANS:T_DIALOGGESTURE_01", "path": "xsoma-native", "evalCount": 300, "visibleFrames": 300, "activeTimeSec": 10.0, "visibleTimeSec": 10.0},
            {"key": "WOLF:S_RUN", "path": "legacy-bip01", "evalCount": 10, "visibleFrames": 0, "activeTimeSec": 0.3, "visibleTimeSec": 0.0},
        ],
    }), encoding="utf-8")
    norm_diff = xcov.compare_coverage(
        xcov.load_coverage([cov_overlay], humans_only=True),
        xcov.load_coverage([cov_overlay_monster], humans_only=True),
    )
    assert norm_diff["metric_scope"] == "human-clip-layers"
    assert norm_diff["delta_xsoma_pct"] == 0.0
    assert norm_diff["delta_path_pct"] == {"motionmatch": 0.0, "xsoma-native": 0.0, "legacy-bip01": 0.0}
    assert norm_diff["newly_native_clips"] == []
