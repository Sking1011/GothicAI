# `world_logic` + `parallel_animation` Wave 3 — deep CPU optimization of NPC tick and animation

**Date:** 2026-12-04<br>
**Branch:** `perf/world-logic-anim-wave3` (from `origin/main` = `8df59ee37`, after the merger PR #2027)<br>
**Goal:** reduce the CPU time of the two remaining main active areas (`world_logic` and `finish_step` / `parallel_animation` / `npc_animation_catchup`) in a regular **zero visible simplifications** game for the player and ** 24-hourly bit-precision equivalence** (`npc-day-parity`).

---

## 1. Baseline (PR #2027 on Ryzen 3950X, 4 scene)

Source: `.bench/perf-20261204T090620Z-49881/report.json` (RTX 3080, 16 nucleus 32 stream 1080pregular play).

| Scene | `tick` (ms) | `world_logic` (ms) | `npc_full_tick` (ms / N) | `npc_simplified_tick` (ms / N) | `finish_step` (ms) | `parallel_animation` (ms) | `animation_npc_pass` (ms) | `npc_animation_catchup` (ms / caught) | `encode + submit` (ms) | **Active CPU (ms)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `market` | 1.016 | **0.795** | 0.391 (322) | 0.261 (721) | **0.443** | 0.362 | 0.299 | **0.041** (0.0) | 0.483 | **1.942** |
| `market-walk` | 0.989 | **0.773** | 0.361 | 0.298 | **0.532** | 0.435 | 0.358 | **0.041** (0.0) | 0.615 | **2.136** |
| `forest` | 0.897 | **0.726** | — | — | **0.500** | 0.396 | — | — | 0.470 | **1.867** |
| `combat` | 0.945 | **0.739** | 0.304 (176) | 0.315 (865) | **0.417** | 0.360 | 0.284 | **0.040** (0.0) | 0.562 | **1.924** |

Inside `animation_npc_pass` (total time of the workmen per frame):
- `npc_anim_simplified_far2_in`: `1.754–2.683 ms` (`169–208` NPC, `~10–13 µs`/NPC);
- `npc_anim_full_far2_in`: `0.369–0.685 ms` (`40–68` NPC);
- `npc_anim_full_normal_in`: `0.213–0.255 ms`;
- `npc_anim_full_normal_out`: `0.229–0.300 ms`;
- `palette_bytes`: `582–638 KB/f` (`291–318`  `pushBodyPose`/frame calls).

---

## 2. Code Bottlenecks Found (with Exact Reasons)

### A. `parallel_animation` / `animation_npc_pass` (`0.360–0.435 ms` wall, `~3.0–4.3 ms` worker CPU)

1. **Recalculation of 40 bones × ~300 NPC = ~12 000 calls/frames in `Pose::updateFrame` + `AnimSample::mix` (`pose.cpp:626-678`, `animsample.cpp:130-173`):**
   - `AnimSample::mix` — out-of-line calling over the TU border on each bone.
   - Hermit polynomial weights (`t2, t3, h01, h10, h11`), `t==0.f` check and `before!=nullptr`/`after!=nullptr` branching are considered **40 once NPC**, although the same for all bones of the layer.
   - `BowDraw::isReloadAnim(s.name)` compares the rows on the root bone of each frame (instead of the `Sequence::reloadAnim` flag, calculated when loaded as `ownReload` and `standingAnim`).
2. **Excessive checks and copying of matrices in `Pose::implMkSkeleton` and `Pose::mkSkeleton` (`pose.cpp:707-734, 975-1065`):**
   - `mulSample`  `mulAffine` and `isAffineMat(parent)` (4 float comparisons) on **bone-wise** (~12 000 times/frame) collect the result into a temporary `float r[16]` and copy the 64 byte through `dst = Matrix4x4(r)`. If `mt` and `skeleton->nodes[i].tr` matrices are affine, then all derivatives of the affine matrix are built, and in a topologically ordered skeleton (`parent < i`) you can write directly into the buffer `tr[i]`.
   - `Pose::mkSkeleton`  12 out-of-line makes procedural pass calls (`walk.apply`, `lean.apply`, `ik.apply`, `bowDraw`, `aim`, `qhand`, `gaze`, `flinch`, `reach`), most of which are inactive and return immediately to the stationary and long-range NPC.
3. **`Lean::update` + `LeanAccel::step` standing NPC (`lean.cpp:103-164`, `leanaccel.cpp:36-42`, `mdlvisual_pose.cpp:85-117`):**
   - For each standing NPC (`in.grounded == true, in.active == false`), each frame is called `std::cos(a)`, `std::sin(a)`, `2× std::sqrt` and **5× `std::exp()`** (`SpeedLag`, `LeanAccel::SpeedLag`, `LeanAccel::AccelLag`, `roll`, `pitch`), even when the position has not changed and the speed/tilt has already faded.
   - Due to exponential attenuation in float `speed` and `accel` never reach accurate `0.f` (goes into denormals), so fast output does not work.
   - Precisely snap sub-threshold values (`< 1e-3` cm/s `< 1e-2` cm/s² - 20 000 once-dead  `Dead = 200 см/с²`) and `Lean::isSettledAt(pos)` in `MdlVisual::updateLean` remove all transcendental calls for established standing NPC.
4. **Excessive trigonometry, string searches and rounds in `MdlVisual::updateAnimation` / `updateReach` / `updateQuiver` (`mdlvisual.cpp:1101-1165`, `mdlvisual_pose.cpp:422-481`, `mdlvisual_quiver.cpp:304-335`):**
   - `MdlVisual::updateReach` counts `std::cos(yaw)` and `std::sin(yaw)` each frame before checking whether `wall.hands`, wall clearance, or the frame itself is active `rc.isActive()`.
   - `MdlVisual::updateAnimation` each frame constructs `VisualAnimationPfx` and counts `world.isInPfxRange(pos3)` even at `pose.hasAnimPfx() == false`, causes `world.isInSfxRange(pos3)` + `pose.processSfx()` even when it is absence of SFX/GFX events in the active layers, causing `solver.update(tickCount)` even without overlays and `pose.setHalt(...)` even when the `halt == 0 && !pose.hasHalt()`.
   - `MdlVisual::updateQuiver` on each quiver archer does up to 4 string searches of `npc.animProgress("T_MOVE_2_BOWMOVE" / ...)` across layers of posture each frame, even when there are no transitions in the pose (`!pose.hasAnimTransitions()`).

### B. `npc_animation_catchup` (`0.040–0.041 ms` each frame with `0.0` caught up positions)

5. **Re-copy `cachedLatePoses` and re-check the unchanged view into `WorldObjects::catchUpAnimation` (`worldobjects.cpp:1471-1561`, `worldobjects_walk.cpp:227-281`):**
   - `collectLatePoses` each frame is a copy of `latePoses = cachedLatePoses`, even if none of the candidates pass `needsPose`.
   - When the camera and the hero haven't changed since the last `updateAnimation`/`catchUpAnimation` pass, there are no dirty cells (`npcCellChanges.empty() && !npcCellsDirty`) and no one has woken up (`!societyPoseWakePending && !npcBodyCandidatesDirty && !npcDispatchDirty`), repeated bypassing all `npcBodyCandidatesOrder` (`bodyNeedsSimulation`) and all `cachedLatePoses` (`needsPose`) candidates gives a guaranteed blank result.

### C. `world_logic` (`npc_full_tick = 0.304–0.391 ms`, `npc_simplified_tick = 0.261–0.315 ms`)

6. **Repeated linear bypasses of `Pose::lay` (15–25× on NPC per frame) (`pose.h`, `pose.cpp`):**
   - `Pose::bodyState()`, `Pose::hasState(...)`, `Pose::isAttackAnim()`, `Pose::isStanding()`, `Pose::isIdle()`, `Pose::hasAnimSfx()` perform out-of-line cycles over `lay` multiple times in a single tick (`usesSimplifiedMovement`, `MoveAlgo::implTick`, `tickBumpSignal`, `MdlVisual::updateGaze/Lean/Aim`, `Npc::tick`).
   -  `Pose::lay` usually contains a 1–2 layer and changes rarely (about once per second). Caching of layer summation (`cachedBodyState`, `hasSfx`, bit mask of states and flags `isAttackAnim`/`isStanding`/`isIdle`) at each changing `lay` turns these queries into O(1) inline getters with 100% mathematical equivalence.
7. **Duplicate calls in `WorldObjects::tickNpcs`, `Npc::tick`, `Npc::implGoTo` and `MoveAlgo::wallStop`:**
   - `WorldObjects::tickNpcs` (`worldobjects_npctick.cpp:452-507`) re-calls `nativeCombatMovement()`, `nativeMobsiApproach()`, `graphMovementFallback()` (including delayed NPC, which has not changed state!) and re-calls `usesSimplifiedMovement()` over the already calculated flags.
   - `Npc::implGoTo(uint64_t dt)` (`npc_movement.cpp:404-460`)  NPC (`go2.empty()`) is called `usesSimplifiedMovement()` + `nativeBodyAction()` (Layer bypass + `isNpcInDialog` + idle Clip search) to return to the next line from `false`. Quick output at `go2.empty() && pendingSimpleGoTo()==nullptr` (after maintaining the exact semantics of `refreshSimpleGoTo`) completely removes this work from the system ~85% NPC.
   - `Npc::tick` (`npc.cpp:1238-1248, 1331-1338`)  `nextAiAction(aiQueueOverlay, dt)` is caused even at empty `aiQueueOverlay`, `tickRegen` at zero regeneration, and `implAttack` at zero regeneration `currentTarget==nullptr && !meleeParadeTiming && !meleeAiDodgeTiming`.
   - `MoveAlgo::wallStop` (`movealgo_bump.cpp:295`) counts `std::hypot` for every Full NPC each frame, although `wallStop` only works for the player (`npc.isPlayer()`).

---

## 3. Implementation plan (Wave 3)

1. **`Pose` slab-book + `Animation::Sequence::reloadAnim` + `hasSfx`** (`animation.h/.cpp`, `pose.h/.cpp`):
   - Calculate `reloadAnim` when downloading `Sequence`.
   - Add `updateLayerCache()` at all points of the `Pose::lay` / `Layer::bs` mutation: Caching `cachedBodyState`, `hasSfx`, `cachedStanding`, `cachedAttackAnim`, `cachedIdle`, Fast Bitmask of Frequently Tested `BodyState` (`BS_MOBINTERACT`, `BS_CLIMB`, `BS_HIT`, `BS_PARADE`).
   - Make `bodyState()`, `isAttackAnim()`, `isStanding()`, `isIdle()`, `hasAnimSfx()`, `hasAnimPfx()`, `hasHalt()` with fast inline hetters.
2. **Vector-friendly packet `AnimSample::mixBatch` and direct `Pose::implMkSkeleton`** (`animsample.h/.cpp`, `pose.cpp`):
   - Make the `h01, h10, h11` calculation and `idSize` cycle bones into a single `AnimSample::sampleFrame(...)` call (without 12 000 calls across the TU border, without recalculating polynomials and checking `before/after`).
   -  `Pose::implMkSkeleton`: Check the affinity of `mt` (and the `skeleton->nodesAffine` flag calculated once when loading the skeleton) once before the cycle; write the result directly in `tr[i]` without intermediate `float r[16]` and a copy of 64 bytes.
   - In `Pose::mkSkeleton`: Add inline activity checks before out-of-line calls to inactive IK procedural passes.
3. **Quick exit for standing NPC in `Lean` / `LeanAccel` / `MdlVisual`** (`lean.h/.cpp`, `leanaccel.cpp`, `mdlvisual.cpp`, `mdlvisual_pose.cpp`, `mdlvisual_quiver.cpp`):
   - Snap  `speed` and `accel` sub-thresholds in `LeanAccel::step` and `Lean::update` + `Lean::isSettledAt(pos)` in `MdlVisual::updateLean`.
   - Early exit in `MdlVisual::updateReach` before `cos/sin`.
   - Guards `hasAnimPfx()`, `hasAnimSfx()`, `solver.hasAnyOverlay()`, `halt>0 || pose.hasHalt()` in `MdlVisual::updateAnimation` and `hasAnimTransitions()` in `MdlVisual::updateQuiver`.
4. **Elimination of idle work `catchUpAnimation`** (`worldobjects.h/.cpp`, `worldobjects_walk.cpp`):
   - Remove copying of `latePoses = cachedLatePoses` – read `cachedLatePoses` from a constant link and add only the real passing ones to `latePoses`  `needsPose`.
   - Caching the last `(view, heroPos)` tested for `npcBodyCandidatesOrder` and for an empty `catchUpAnimation` result (with complete disability if any cell change, candidate list, Society awakening or hero change view/position).
5. **Reduced overhead costs `world_logic`** (`worldobjects_npctick.cpp`, `npc.cpp`, `npc_movement.cpp`, `movealgo_bump.cpp`):
   - Remove duplicate `nativeCombatMovement` / `nativeMobsiApproach` / `graphMovementFallback` / `usesSimplifiedMovement` calls in `WorldObjects::tickNpcs`.
   - Quick exit to `Npc::implGoTo(dt)` with `go2.empty() && pendingSimpleGoTo()==nullptr`.
   - garda `aiQueueOverlay.size()!=0`, `chg!=0` in `Npc::tick` and `!npc.isPlayer() && !wallStopping` in `MoveAlgo::wallStop`.

---

## 4. Acceptance criteria

- **Assembly and contracts macOS:** `Gothic2Notr`, `gothic-workers-test`, `gothic-anim-tail-test`, `gothic-physics-contract`, `gothic-archery-contract`, `gothic-render-rig-test`, `gothic-cloth-contract`, `gothic-instance-storage-contract`, `engine-platform-link`, `engine-rpg-link` — green-eyed.
- **24-clock-parity:** `npc-day-parity` (100% match, 0 discrepancies) on screenless runner (`dev-ubuntu` / `ryzen`).
- **The repository guards:** `engine_layers.py check --base origin/main` (+0), `debt.py check --base origin/main` (PASS), `check.py run --all` (PASS), `commit_identity.py check --base origin/main` (PASS).
- **benchmark Ryzen 3950X (4 scenery):** `BENCH_HOST=ryzen scripts/perf.sh market market-walk forest combat` — significant acceleration of `world_logic`, `parallel_animation`, `npc_animation_catchup` and total active CPU without regression in other zones and with zero image degradation.

---

## 5. Measurement results

### 5.1. Iterations and corrections according to measurement data

- **Round 1** (`.bench/perf-20261204T095744Z-43424`): `world_logic`  `tick` was immediately accelerated in all 4 scenes (`tick −3.8%..−7.5%`, `npc_simplified_tick −8.9%..−13.1%`):
  1.  `AnimSample::mixBatch` (4 template instances + re-pass over `raw[idx]`) worsened `npc_anim_simplified_far2_in` on the `+5.6%..+8.9%`;
  2.  `2e-6f` 's `normalizeQuat` allowed ragdoll to shift killed `YGIANT_RAT#3` to `0.4 см` in 24 hour `npc-day.csv`;
  3.  `!npcCellChanges.empty()` `catchUpAnimation` test triggered every frame because of `drainPassCellChange` itself `updateAnimation`.
- **Round 2 (final)** (`.bench/perf-20261204T102105Z-87997`, `npc-day-parity-20261204-132035`):
  1. returned the exact `normalizeQuat` and replaced the two-pass `mixBatch` with a single-pass inline `AnimSample::mixWeighted` with a precalculated Hermit `AnimSample::Weights`, removed cycle duplication in `Pose::implMkSkeleton` and added inline-guard `needsApply`/`needsHold`/`needsFinish` in the `Pose::mkSkeleton` (`Aim`, `BowDraw`, `Reach`, `Lean`, `QuiverHand`, `Flinch`);
  2. checking the changes in the cells in `catchUpAnimation` on `npcCellChangeSeq != lastAnimPassCellSeq` flag `bodyCheckDirty` in `updateNpcCell`.

### 5.2. 24-hourly parity of simulation (`npc-day-parity`, `dev-ubuntu`, screenless lockstep)

- Time to run: `205 с → 191 с` (**`−6.8%`**).
- `npc-day.csv` (**304 318 line**, 1053 NPC for full 24 hours of play:) **100% bit-matching** with base `origin/main` (`cmp` exit 0).
- `npc-day-events.csv`: **100% bit-matching** (`cmp` exit 0).

### 5.3. Measurements by Ryzen 3950X (4 scenery, RTX 3080, 1080p)

Base PR #2027: `.bench/perf-20261204T090620Z-49881/report.json`<br>
The original base of the series: `.bench/perf-20261203T083255Z-95104/report.json`<br>
Final run Wave 3: `.bench/perf-20261204T102105Z-87997/report.json`

| Scene | `tick` (ms) | `world_logic` (ms) | `npc_simplified_tick` (ms) | `finish_step` (ms) | `parallel_animation` (ms) | `animation_npc_pass` (ms) | `tick + finish_step` (ms) | **Active CPU vs PR #2027 (ms)** | **Active CPU vs source base (ms)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `market` | `1.016 → 0.966` (**`−4.9%`**) | `0.795 → 0.753` (**`−5.2%`**) | `0.261 → 0.238` (**`−8.8%`**) | `0.443 → 0.440` (`−0.6%`) | `0.362 → 0.355` (**`−2.0%`**) | `0.299 → 0.292` (**`−2.3%`**) | `1.459 → 1.406` (**`−3.6%`**) | `2.579 → 2.570` (`−0.4%`) | `3.734 → 2.570` (**`−31.2%`**) |
| `market-walk` | `0.989 → 0.948` (**`−4.2%`**) | `0.773 → 0.735` (**`−4.9%`**) | `0.298 → 0.262` (**`−12.0%`**) | `0.532 → 0.511` (**`−4.0%`**) | `0.435 → 0.415` (**`−4.6%`**) | `0.358 → 0.341` (**`−4.8%`**) | `1.521 → 1.459` (**`−4.1%`**) | `2.600 → 2.545` (**`−2.1%`**) | `3.632 → 2.545` (**`−29.9%`**) |
| `forest` | `0.897 → 0.801` (**`−10.6%`**) | `0.726 → 0.642` (**`−11.6%`**) | `0.306 → 0.261` (**`−14.7%`**) | `0.500 → 0.461` (**`−7.7%`**) | `0.396 → 0.360` (**`−8.9%`**) | `0.346 → 0.314` (**`−9.3%`**) | `1.397 → 1.262` (**`−9.7%`**) | `2.491 → 2.311` (**`−7.2%`**) | `3.433 → 2.311` (**`−32.7%`**) |
| `combat` | `0.945 → 0.852` (**`−9.9%`**) | `0.739 → 0.665` (**`−10.0%`**) | `0.315 → 0.258` (**`−18.2%`**) | `0.417 → 0.396` (**`−4.9%`**) | `0.360 → 0.345` (**`−4.2%`**) | `0.284 → 0.275` (**`−3.2%`**) | `1.362 → 1.248` (**`−8.4%`**) | `2.283 → 2.147` (**`−6.0%`**) | `3.445 → 2.147` (**`−37.7%`**) |

Total workout time of animation (inside `animation_npc_pass`):
- `npc_anim_simplified_far2_in`: `−1.5%` (`market`), `−3.8%` (`market-walk`), `−13.4%` (`forest`), `−5.9%` (`combat`);
- `npc_anim_full_far2_in`: `−5.0%` (`market`), `−5.5%` (`market-walk`), `−16.3%` (`forest`);
- `npc_anim_full_normal_in`: `−1.3%` (`market`), `−7.4%` (`market-walk`), `−6.9%` (`forest`);
- `npc_anim_full_far2_out`: `−9.6%` (`market`), `−8.4%` (`market-walk`), `−7.9%` (`forest`), `−16.1%` (`combat`).

Note on `npc_animation_catchup` (`0.037–0.045 ms`, `−7.2%..−8.2%` in `forest`/`combat`): in Khorinis' scenes, `animLodPinned` is often empty because of the background skirmishes of monsters in the distance, so the `npcBodyCandidatesOrder` scan still starts. In the next wave, you can check the intersection `animLodPinned` with `npcBodyCandidates` instead `!animLodPinned.empty()`.

### 5.4. Audits and contracts

-  macOS (`Gothic2Notr`, `engine-platform-link`, `engine-rpg-link`) builds green.
-  C++ (`gothic-workers-test`, `gothic-anim-tail-test`, `gothic-archery-contract`, `gothic-render-rig-test`, `gothic-cloth-contract`, `gothic-instance-storage-contract`, `gothic-physics-contract`) – all green.
- Guards: `engine_layers.py check --base origin/main` (+0), `debt.py check --base origin/main` (PASS), `check.py run --all` (21/21 PASS), `commit_identity.py check --base origin/main` (PASS).
