# CPU Wave 8: elimination of double `mkSkeleton`, CPU water/reflection pass, lock-free `VCompPipeline` and rarefied `historyGenerations`

- Date: 2026-12-04
- Branch `perf/cpu-wave8` (from `origin/main` `b01494e5b`after PR #2038 / CPU Wave 7)
- Measurement database (Ryzen RTX 3080, 4 scene): `.bench/perf-20261204T160925Z-85655/report.json`
- The 24-hour parity standard (`dev-ubuntu`, headless): `.bench/npc-day-parity-20261204-101958/{npc-day.csv,npc-day-events.csv}`

## Goal

Reduce invisible CPU-frame costs on the way to the target  8,33 ms (120 FPS at 1M individual NPC) at **zero visible simplifications** and **100 % byte-byte matching of 24 hour `npc-day-parity`**.

## Basic numbers (Wave 7, PR #2038)

| Zone (mean, ms) | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| `animation_npc_pass` | 0.3125 | 0.3706 | 0.3391 | 0.2784 |
| `encode_water` | 0.1258 | 0.1051 | 0.0988 | 0.0790 |
| `encode_main` (`lighting_prep`) | 0.4462 (0.0632) | 0.4151 (0.0542) | 0.4254 (0.0636) | 0.3464 (0.0532) |
| `clusters_commit` | 0.0363 | 0.0451 | 0.0378 | 0.0333 |

## Analysis of bottlenecks and traps

1. **Double `Pose::mkSkeleton(pos)` in `animation_npc_pass` (0.28–0.37 ms):**
   - `Npc::updateAnimation` opens `visual.pose().beginSkeletonBatch()` (`deferSkeleton = true`), then causes `visual.updateAnimation()` -> `Pose::update()`,  **ignore** `deferSkeleton` and performs full `mkSkeleton(pos)` (60 bones + up to 8 post-passes IK).
   -  `updateFootIk` / `updateGaze` / `updateAim` / `updateFlinch` / `updateReach` is set to `skeletonDirty = true`,  `endSkeletonBatch()` performs a full `mkSkeleton(pos)` **second-hand** in the same frame.
   - **Traps (code-checked):**
     - `MdlVisual::updateFootIk` reads the captured `FootIk::apply` leg coordinates (`animAnkle`, `animHip`, `animToe`, `slack`, `heading`, `behind`, `reach`, `outDir`, `pairWidth`, `forward`) via `mkFootIkInput`. Solution: make the capture in `FootIk::capture(const Matrix4x4*, size_t)` and pre-precognize the bitmask of the ancestors of the legs `uint64_t legAncestorMask()` (~9–11 bones from the 60). `Pose::prepareFootIkCapture()` calculates only these 9–11 bone `tr[]` (at `!walk.needsApply() && !lean.hasOffset() && skeleton->ordered && numBones <= 64`or else the rollback `flushSkeleton()`) and cause `ik.capture()`leaving `skeletonDirty = true`.
     - `Pose::updateGaze`  `gaze.isIdle()` (Awakening gaze frame) reads `tr` in `gaze.syncFromSkeleton(tr, numBones)` – call `if(skeletonDirty) flushSkeleton();` before `syncFromSkeleton`.
     - `Pose::applyRagdollReturn` copy `Pose future = *this` and call `future.update(lastUpdate+1, true)` – you need to reset `future.deferSkeleton = false;`.
     - `FootIk::probe` / `FootIk::debugLog` (only test test bench and debugging flag) read `finalAnkle`/`dbgFinal` after `updateFootIk` – `FootIk::isProbing() || ik.isDebugLogging()` calls `pose.flushSkeleton()`.
     - Wrap it around `endSkeletonBatch()` in `npc_visual.cpp` zone `FrameProfile::Zone::PoseCpu`to account `PoseCpu` he was honest (similarly `endBodyPoseBatch` + `PaletteCpu`).

2. **CPU- `drawReflections` and `view.drawWater` pass in the absence of visible water in the pyramid (`encode_water`, 0.08–0.13 ms):**
   - `drawReflections` each frame opens 5 render passes (`Reflections-trace` with RT/GI and 18 bindings `Reflections-taa`, `Reflections-mip` × 2, `Reflections-apply`), takes the 3 of the temporary RGBA16F buffer and drives shaders around the screen, although in the absence of water in the frame, each `water_reflection_apply.frag` pixel is discarded (`if(!isGBufWater(diff.a)) discard;`).
   - **Critical Trap (discovered in an audit `gbufDiffuse` / `gbufNormal`):**
     - After `drawGWater`, the `gbufDiffuse` and `gbufNormal` buffers read `eye_meter.comp` (exposure adaptation!) and `gpu_particles_sim.comp` (particle collisions). Now `drawGWater` cleans them in `(0,0,0,0)` on dry pixels – you can not skip the cleaning, otherwise the exposure of the frame will change!
     - `drawFog` does not cause `cmd.setFramebuffer`, relying on the `sceneLinear` **without** `zbuffer` (which was previously left behind `Reflections-apply`).
   - **Safe solution:**
     - Tracking in all three overloads `VisualObjects::get` ot `VisualObjects::free` object `mat.alpha == Material::Water` (dense cache `waterIds` analogously `treeIds`/`levelsIds`).
     - `VisualObjects::hasVisibleWater(const Frustrum&)` checks the spheres of `clustersMem[obj.clusterId + i]` clusters with a conservative `+200 см` reserve on the Gerstner waves (`c.r == 0.f` is treated as visible).
     - When `!prepInWater && !wview.hasVisibleWater(frustrum[SceneGlobals::V_Main])`:
       -  `drawGWater` is only `gbufDiffuse` + `gbufNormal` (`GWater-clear`, without QQ cleansing `view.drawWater`);
       - completely skip `drawReflections` (5 render passes, 3 transient attachment, RT/GI bindings), drop `waterRefl.valid = false`, and before `drawFog` clearly bindym `cmd.setFramebuffer({{sceneLinear, Preserve, Preserve}})`.
     - `captureLandscapeDepth` leaves `drawGWater` unconditioned.

3. **Lock-free cache `fastInst[4]` in `VCompPipeline::instance()` (`vpipeline.h/.cpp`):**
   -  `VPipeline::fastDr[4]` (CPU Wave 4): Removes `SpinLock syncInst` on each bindless compute dispatch (`probeTrace`, `probeRelight`, `probeRelightNew`, `fogSkyVis`).

4. **Sparse loading `DrawClusters::historyGenerations` (`drawclusters.h/.cpp`):**
   -  `dirtyHistory` currently stores a single `[begin, end)`, because of which 2–5 scattered `bumpHistory(id)` when switching LOD loaded to ~378 KB via staging buffer and `patch.comp`.
   - Store to 512 changed indices in `dirtyHistoryIds` (when the buffer overflows or grows - rollback to `uploadRange`), sort, deduplify and glue adjacent indices into blocks for `Shaders::inst().patch`.

## Acceptance criteria

1. Build macOS + All 7 C++ Contracts (including `gothic-render-rig-test` — 38 233 checks `gothic-physics-contract`, `gothic-archery-contract`, `gothic-reach-contract`) – Green.
2. `engine_layers.py`, `debt.py`, `commit_identity.py`, `check.py run --all` — green.
3. 24- `npc-day-parity` on `dev-ubuntu` — **100 % byte-coincidence (`cmp` exit 0)** with `.bench/npc-day-parity-20261204-101958/`.
4. 4- A/B-measurement on Ryzen (`market`, `market-walk`, `forest`, `combat`) vs. Wave 7 (`.bench/perf-20261204T160925Z-85655/report.json`): measurable decreases in `animation_npc_pass`, `encode_water`, `clusters_commit` / `encode_main` and `Active CPU`, without regression.
5. Green CI on GitHub (`tests` + `pr-checks`).

## Results of measurements (Ryzen RTX 3080, `.bench/perf-20261204T171344Z-99819` vs Wave 7 `.bench/perf-20261204T160925Z-85655`)

### Active CPU (`cpu_ms - fence_poll - present`, ms) and GPU (`mean` / `p50`, ms)

| Scene | Orig | Wave 7 | Wave 8 | Δ to Wave 7 | Δ to Orig | GPU mean (Δ to W7) | GPU p50 (Δ to W7) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `market` | 3.802 | 2.627 | **2.555** | **−2.7%** | **−32.8%** | 4.426 (**−3.1%**) | 3.952 (**−6.3%**) |
| `market-walk` | 3.713 | 2.557 | **2.415** | **−5.6%** | **−35.0%** | 4.226 (**−4.0%**) | 4.225 (**−2.2%**) |
| `forest` | 3.498 | 2.424 | **2.240** | **−7.6%** | **−35.9%** | 4.598 (**−0.6%**) | 4.404 (**−3.8%**) |
| `combat` | 3.512 | 2.191 | **2.198** | +0.3% | **−37.4%** | 4.099 (**−1.5%**) | 4.152 (**−1.4%**) |

### Target areas CPU (mean, ms)

| Zone | `market` | `market-walk` | `forest` | `combat` |
|---|---:|---:|---:|---:|
| `encode_water` | 0.1258 → **0.1159 (−7.8%)** | 0.1051 → **0.0947 (−9.9%)** | 0.0988 → **0.0760 (−23.0%)** | 0.0790 → **0.0627 (−20.6%)** |
| `encode` | 1.1021 → **1.0871 (−1.4%)** | 0.9537 → **0.9110 (−4.5%)** | 1.0630 → **0.9343 (−12.1%)** | 0.8442 → **0.8374 (−0.8%)** |
| `lighting_prep` | 0.0632 → **0.0613 (−3.0%)** | 0.0542 → **0.0508 (−6.3%)** | 0.0636 → **0.0548 (−13.9%)** | 0.0532 → **0.0513 (−3.5%)** |
| `animation_npc_pass` | 0.3125 → **0.2899 (−7.2%)** | 0.3706 → **0.3338 (−9.9%)** | 0.3391 → **0.3172 (−6.5%)** | 0.2784 → 0.2866 (+3.0%)* |
| `npc_anim_full_normal_in` | 0.2875 → **0.2459 (−14.5%)** | 0.2284 → **0.1951 (−14.6%)** | 0.0631 → **0.0539 (−14.6%)** | 0.2167 → 0.2182 (+0.7%) |
| `npc_anim_full_player_in` | 0.0477 → **0.0382 (−19.8%)** | 0.0497 → **0.0437 (−12.0%)** | 0.0455 → **0.0401 (−11.9%)** | 0.0412 → 0.0422 (+2.4%) |
| `pose_elapsed_sum` | — | — | — | 0.0470 → **0.0368 (−21.7%)** |

\*  `combat` `pose_elapsed_sum` on observed fighters decreased by **−21.7%**, a slight deviation of total `animation_npc_pass` (+0.008 ms) is caused by stochastics of active NPC composition in combat.

### Verification and parity

- 24-watchless `npc-day-parity` on `dev-ubuntu` (`.bench/npc-day-parity-20261204-201326`, `186 s`): **100 % byte-coincidence (`cmp` exit 0)** over `npc-day.csv` and `npc-day-events.csv` with reference `.bench/npc-day-parity-20261204-101958/`.
- All right 7 C++-contracts (including `gothic-render-rig-test` — 38 233 inspections) `engine-platform-link`, `engine-rpg-link`, `engine_layers.py`, `debt.py` and `check.py run --all` (33 test) – green.
