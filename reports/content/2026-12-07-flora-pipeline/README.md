# Pipeline Flora and Calibration of 3 Layer Critic (2026-12-07)

Branch: `feat/flora-pipeline`<br>
Document of the system: [`docs/flora-pipeline.md`](../../../docs/flora-pipeline.md)

## Task

To assemble a single reproducible pipeline of creating 3D flora by analogy with [head-line NPC](../../../docs/npc-pipeline.md) (`build_ict_head.py` + `ict_verify_geom.py` + `verify_likeness.py` + `gothic-likeness`):
- support **both formats**: 10-species `GrassField` GFLM-pack and individual Gothic vobob plants (`content/meshes/<slug>/model.glb` + `content/materials/<slug>/*.dds` + fusion `meshes.json`/`materials.json`);
- implementation of **3-layer-critic** (local CPU 3D/LOD/PBR validator → `DINOv2-small` in already running `gothic-likeness` without additional support. VRAM → optional VLM Critic on 6 Panel `flora_audit_sheet.jpg`).

## Implemented features

1. **`likeness-service/` (`POST /compare-dino`):** added universal endpoint comparison of non-facial objects (`extract_subject_mask`, `frame_subject_square`, `compute_object_dino_metrics`) on top of the already loaded `facebook/dinov2-small` (`0 МБ` additional VRAM). Deployed on `dev-ubuntu:47836`, 4/4 unit test green.
2. **`scripts/content/flora/`:**
   - `flora_verify_geom.py` — Layer-1 CPU geometry critic (`floating_air_island_frac`, `thickness_3d_ratio`, `normal_3d_spread`, `root_gap_frac`, `floor_slab_frac`, `lod1_{height,width}_retention`) and PBR textures (`bake_black_miss_frac`, `neutral_grey_bg_frac`, `albedo_srgb_mean`, `neon_green_frac`, `albedo_micro_contrast`, `normal_relief_rms`, `orm_ao_mean`, `flower_harmony_leak`) + automatic diagnoses (`SWITCH_TO_LACY_ROUTE`, `RECUTOUT_REF_SHADOW`, `USE_TWO_STAGE_QEM`, `CALIBRATE_UNLIT_ALBEDO`, `UPGRADE_TO_PHOTO_SCANS`, ...).
   - `flora_render_sheet.py` — renderer 5 of canonical species (`front`, `side 90°`, `top 82°`, `2x macro`, `forest shade`) in headless Blender 5.3 (~5 per plant, only `bpy` + `numpy`).
   - `verify_flora.py` — a single 3-layer CLI-critic (composition of 6-panel `flora_audit_sheet.jpg`,  `POST /compare-dino` call, optional `--vlm`, reports `flora_report.{json,md}`).
   - `flora_recipe.py`, `cutout_ref.py`, `simplify_qem.py`, `export_vob.py`, `flora_install.py`, `build_flora.py` — orchestrator with step skip and installation lock at `FAIL`.
   - `test_flora_pipeline.py` — 6 offline unit tests (all defects in geometry /PBR, shadow cut, round-trip GLB and safe fusion `meshes.json`/`materials.json`).

## Calibration on real `v2..v5` data and through run VOB

| Sample | Expected verdict | Actual verdict | Key metrics and autodiagnosis |
|---|---|---|---|
| `v2_panicle_bad` (TRELLIS.2 fragments) | **FAIL** | **FAIL** (`7 PASS / 1 FAIL`) | `floating_air_island_frac = 0.2646` → `SWITCH_TO_LACY_ROUTE` |
| `v3_fern_bad` (plastic) | **FAIL** | **FAIL** (`14 PASS / 1 FAIL`) | `albedo_micro_contrast = 0.0046` → `UPGRADE_TO_PHOTO_SCANS` |
| `v4_fern_dark` (dark-photo) | **WARN** | **WARN** (`14 PASS / 1 WARN`) | `albedo_srgb_mean_low = 0.2409` → `CALIBRATE_UNLIT_ALBEDO` |
| `v5_poppy` + live `dev-ubuntu` DINOv2 | **PASS** | **PASS** (`26 PASS / 0 WARN / 0 FAIL`) | `dinov2_global_cls = 0.7155`, `patch_fg = 0.5083`, `iou = 0.3476`, `ΔE = 25.45` |
| `v5_panicle` + live `dev-ubuntu` DINOv2 | **PASS** | **PASS** (`25 PASS / 0 WARN / 0 FAIL`) | `dinov2_global_cls = 0.6601`, `patch_fg = 0.4637`, `iou = 0.3186`, `ΔE = 19.23` |
| `v5_fern` (separate VOB `NW_NATURE_FERN_01`) | **PASS** | **PASS** (`15 PASS / 0 WARN / 0 FAIL`) | `model.glb` (288  `5 401` tris) + DXT1/DXT5nm DDS + 6 panel for `5.3 с` + `flora_install.py` |
| `v5_fern` single-way (`fern_scan.jpg`) | **FAIL** (silhouette) | **FAIL** | `dinov2_global_cls = 0.3883`, `aspect_dev = 1.735` — confirms Layer 2 's sensitivity to concept inconsistency |

## Comments on calibration

- **Spatial weld radius (`2.0%` diagonally):** in `3.2%`, the torn `v2_panicle_bad` scales were glued together by a chain to the stem; in `2.0%`, the physically fitting `v5_fern` feathers and `v5_panicle` scales give `0.000` hanging fragments, and `v2_panicle_bad` is consistently caught on the ground `0.2646` (`FAIL`).
- **Separation Layer 1 and Layer 2:** `v2_fern_bad` (A sticky bowl of 5 "banana" leaves passes) through the geometric 3D volume Layer 1, but differs from the `silhouette_fill_diff` and `DINOv2` concept in Layer 2 and is immediately visible on the 6 panel Layer 3.

## A/B-pilot stage `Direct3D-V3` (`TRELLIS.2 → Direct3D-V3 1024`)

 `dev-ubuntu` is an isolated environment of `~/gothic-ai/mesh3d/.venv-direct3d-v3` (PyTorch `2.6.0+cu124`, `flash-attn 2.7.4.post1`, `transformers 4.57.6`, `cudavoxelize`, `fillhole_cpp`) and `~/gothic-ai/mesh3d/models/Direct3D-V3/` (`DINOv3-vith16plus` + `shape_transformers_{512,1024}`, 100% MIT — `VecShape` and `Qwen` are not used).  [`refine_direct3d_v3.py`](../../../scripts/content/flora/refine_direct3d_v3.py) streaming encoder and `512`/`1024`  GPU is strictly sequential (peak VRAM `5,6–6,1 ГБ`), then returns the mesh to the coordinates of `TRELLIS.2` and transfers it to the native PBR (`color`, `roughness`) 3-NN IDW.

| Type (5.4k LOD0 + 1K PBR) | Variant | Time/Peak VRAM | Tops / UV cov | `floating` | `normal_relief_rms` | `DINOv2 cls` / `fg` | `Silhouette IoU` | `CIELAB ΔE` |
|---|---|---|---|---|---|---|---|---|
| `plantain` | A: `TRELLIS.2` | — | `10 328` / `24.3%` | `0.000` | `0.6139` | `0.671` / `0.499` | `0.602` | `8.25` |
| `plantain` | B: `TRELLIS.2 → Direct3D-V3` | `68.8 с` / `5.59 ГБ` | **`5 899` / `39.0%`** | `0.000` | **`0.6955`** | `0.631` / `0.485` | **`0.607`** | **`5.63`** |
| `poppy` | A: `TRELLIS.2` | — | `10 847` / `18.9%` | `0.0026` | `0.6481` | `0.716` / `0.508` | `0.348` | `25.45` |
| `poppy` | B: `TRELLIS.2 → Direct3D-V3` | `81.2 с` / `6.08 ГБ` | **`6 775` / `29.3%`** | **`0.000`** | **`0.6973`** | **`0.730` / `0.523`** | **`0.444`** | `27.38` |

**Pilot's score:**
-  SDF fears on **not confirmed** paper-thin petals: even on `poppy` all 3 flower the thin stems and carved leaves remained intact, without thickening and with zero hanging fragments (`0.000`), and `Silhouette IoU` grew by a large amount of stains `+27.6%` (`0.348 → 0.444`).
- On `plantain`, the torn edges of `TRELLIS.2` leaves disappeared, clear sculptural longitudinal streaks and solid spikelets appeared.
- The purely diverse topology of `Direct3D-V3` reduced the number of suture vertices by almost half and raised the density of texels in the UV atlas on **`+55–60%`** with the same budget of `5 400` triangles.
- Built in `flora.json` and `build_flora.py` optional `"refiner": "direct3d_v3"` (with the cleaning of degenerate triangles in the `simplify_qem.py`).

## Installed batches of VOB flora (2026-12-07 — 2026-12-08)

### 1. Collected herbs (`pickable-herbs`, 19 visuals `ITPL_*`)

- Regenerated 5 previously noted herbs (`ITPL_DEX_HERB_01`, `ITPL_FORESTBERRY`, `ITPL_MUSHROOM_01`, `ITPL_PLANEBERRY`, `ITPL_SWAMPHERB`) with `cutout_ref.py` gradient cutout, hanging shard cleaning (`clean_floating_shards`) and pinpointing of the pivot `min_y_m` (PR #2127).
- All 19 herbs baked through an autonomous GPU bakery `bake_vob_pbr.py` (1024×1024 PBR with real `roughness` channel) and installed in the `~/.local/share/gothic-ai/content/`.
- Checked live run `NEWWORLD.ZEN` (`itpl_fix5_ingame`): 0 errors in `game.log`, accepted by the user 2026-12-08 (`accepted`).

### 2. Architectural, Hanging and Mushroom Vegetation (`flora-vines-and-mushrooms`, 10 visuals, 1 168 instances)

- **Wall weeds and grass (`OWN_FLORA_SIDEPLANT.TGA`, 1024 PBR, `foliage.anchor = auto`):** `NW_NATURE_SIDEPLANT_01` (3 700 tris), `NW_NATURE_SIDEPLANT_BIG_01` (6 600 tris), `NW_NATURE_SIDEPLANT_CORNER_01` (8 692 tris) — volumetric V-grass and sockets of wide leaves on the original base lines and 90°-coal.
- **Hanging ivy (`OWN_FLORA_HANG_IVY.TGA`, 1024 PBR, `foliage.anchor = auto`):** `NW_NATURE_HANGPLANTS_01` (8 876 tris), `NW_NATURE_HANGPLANTS_02` (10 910 tris) — 3D-splices from the original GLB with wooden shoots and bulky 5 lobe leaves.
- **Lianas and cave roots (`OWN_FLORA_LIANA_BARK.TGA`, 1024 PBR):** `NW_NATURE_LIANA_01_87P` (3 312 tris), `NW_NATURE_LIANA_01_400P` (3 664 tris), `NW_NATURE_SMALL_ROOTS_30P` (2 044 tris) — two-core woven vineyards 1:1 along the paths of the original and three-level knotted cave roots.
- **Decorative mushroom clusters (`OWN_FLORA_OW_MUSHROOM_V1.TGA`, `OWN_FLORA_OW_MUSHROOM_V2.TGA`, 1024 PBR):** `OW_MUSHROOM_V1` (16 forest mushrooms 21 664 tris / 26 064 verts — within the 16-bit limit MRM 65 535 vertices) and `OW_MUSHROOM_V2` (14 conical Cave Mushrooms `TRELLIS.2 1024_cascade → Direct3D-V3 1024³ → bake_vob_pbr.py`, 14 826 tris / 14 098 verts) from the exact 3D positions heights and inclinations of the original.
- Installed in `~/.local/share/gothic-ai/content/` (25 files 10 GLB + 15 DDS) and verified live runs of `NEWWORLD.ZEN` (`vines_mush_ingame_v2`, `vines_mush_ingame_v3`, 0 errors in `game.log`). Accepted by the user 2026-12-08 (`accepted`).

### 3.  3–5 batches (ferns, aquatic flora, bushes - 32 visual) - rejected and removed from installation (2026-12-08)

- Sample reassemble 32 of large plants (1–2,5 m) through solid opaque voxel -SDF mixes (`TRELLIS.2 1024_cascade → Direct3D-V3 1024³ → CuMesh`) **rejected by the user** close-up in `NEWWORLD.ZEN`: on thin 1–2 mm leaves feathers of fern and grass voxel shell and QEM-compression to the limit of MRM (`65 535` vertices) collapse the walls of the leaf into each other (square / triangular holes, chopped ends, "soap cake" duckweed).
- All 92 batch file 3–5 (32 GLB + 60 DDS) removed from `~/.local/share/gothic-ai/content/`, three components removed from `data/content/manifest.json` (`1 305` source / `43` substitution).
- **Next step:** transition to a standard route for large flora with `alphaMode: MASK` (`DXT5 RGBA`), smooth 3D geometry (branch skeleton / curved wai and profiles) and `foliage.translucency`, starting with a pilot on 3 types (`NW_NATURE_FARN_102P`, `NW_NATURE_GRASSGROUP_01`, `NW_NATURE_BUSH_120P`).
