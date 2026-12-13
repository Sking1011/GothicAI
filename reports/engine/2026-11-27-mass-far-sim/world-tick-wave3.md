# `tick` and `world_logic` wave 3: Jolt `kinematicLayer`, abolition of excess `Update(0)`, asynchronous `Cloth`, lock-free `tickNpcs` and `prepareRagdolls`

**Goal:** reduce CPU time outside `world_logic` within `tick` (`physics` `0.195–0.245 мс`, `cloth` `0.057–0.082 мс`, `prepare` `0.047–0.062 мс`, `triggers_tick` `0.025–0.028 мс`) and remove excess Jolt synchronization in `world_logic` (`0.712–0.782 мс`) under 200 FPS without any simplifications to the player.

---

## 1. Baseline (after PR #2023,committee `3c7ca6653`)

Freeze on Ryzen 3950X (`quiet`, Vulkan `1728×1117`, `.bench/perf-20261203T212513Z-26502/report.json`):

| Scene | `active_cpu` | `tick` | `world_logic` | `physics` | `cloth` | `prepare` | `triggers_tick` | `finish_step` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `market` | 3.286 ms | **1.134 ms** | 0.782 ms | **0.235 ms** | **0.057 ms** | **0.057 ms** | 0.027 ms | 0.407 ms |
| `market-walk` | 3.007 ms | **1.119 ms** | 0.751 ms | **0.245 ms** | **0.082 ms** | **0.062 ms** | 0.025 ms | 0.501 ms |
| `forest` | 3.966 ms | **1.046 ms** | 0.719 ms | **0.229 ms** | **0.078 ms** | **0.053 ms** | 0.028 ms | 0.449 ms |
| `combat` | 2.581 ms | **0.995 ms** | 0.712 ms | **0.195 ms** | 0.005 ms | **0.047 ms** | 0.026 ms | 0.419 ms |

---

## 2. Found bottlenecks (by code and CPU profile `sample`)

1. **`CollisionWorld::tick` → `JPH::BroadPhaseQuadTree::UpdatePrepare` / `QuadTree::BuildTree` (`48` sample, lion's share `physics` `0.195–0.245 мс`)**
   - V `CollisionWorldInternal::LayerInterface` body `C_Object` (including ~5–30 kinematic `MoveTrigger` - mills, boats, gates lifts) lie in the same broad phase `staticLayer(0)` layer as the ~15 000 static landscape bodies and vob's.
   - In each frame (200 Hz), `MoveTrigger::tick` calls `setObjMatrix`, Jolt marks `staticLayer` with the `mIsDirty = true`,  `CollisionWorld::tick` calls `system.Update(...)` on a **each** frame (including 2 from 3 personnel `!advanced` with `dt = 0`!). In the end Jolt **reconfigures all 15-thousandths of static QuadTree from zero 200 once per second**.
   - Besides, at the end `CollisionWorld::tick` cycle `rigidItems` each frame copies all sleeping objects placed in the `itemSyncIds` and takes it all `JPH::BodyLockRead`even when `GetNumActiveBodies(RigidBody) == 0` and no object needs synchronization.
2. **`Cloth::finishFrame` (`180` samples on macOS, `0.057–0.082 мс` on Ryzen)**
   - `SoftBodyMotionProperties::CustomUpdate` + `finishBody` (`158 / 180` samples) are executed synchronously on the main stream inside `CollisionWorld::tick` (with `pending.size() == 1` – even without a pool of threads!). And yet `C_Cloth` not added to the broad phase Jolt and it does not come into contact with any layer (`ShouldCollide == false`) and its tops are only for rendering (`encode_main`) after `finish_step` (`0.40–0.50 мс`).
   -  `Cloth::prepareFrame` Frustrate `impl->visibility` is called before radius check `distance <= instRadius`.
   - V `ClothVisual::State::update` each 200 staff/s is constantly being recalculated rest-pose `crossProduct` + `dotProduct` for the normal sign of each triangle  `weight >= 1.f` makes an extra projection of `referenceTransform` and double normalization, and `Settings::getF/getI` twitches into `reference()` each frame.
3. ** Jolt `WorldObjects::tickNpcs` queries take `std::shared_mutex` and `BodyLockRead` on the same thread**
   - During `WorldObjects::tickNpcs`, the Jolt background step is not performed - all requests and rare mutations go strictly sequentially on the main stream (and inside `prefetchNpcMovement` already stands `ReadOnlyQueryScope`).
   - By making `CollisionWorld::setReadOnlyQueries(bool)` a nesting counter (`readOnlyQueryDepth`) and wrapping `WorldObjects::tickNpcs` into `ReadOnlyQueryScope` (with `rayCount`), we remove `mQueryLocks` and body locks on every `landRay` / `hasCollision` / `hasFloorBelowCached` / `CharacterVirtual` inside `world_logic`.
4. **`WorldObjects::prepareRagdolls` (`0.047–0.062 мс`, `37` sample)**
   - ~400 `Simplified`-NPC in `nativeNpcMask` every frame goes into `prepareRagdollAndLiving()`twice-call `usesSimplifiedMovement()`to immediately go out for inspections in `prepareRagdollImpl()` and `prepareLivingBodyImpl()`.
   -  `updateRagdollQuestAnchor` 250-ms interval (`now - ragdollQuestSampleTick < 250`) is after 10 flag inspections and `Settings::physicsFlags()` (which `prepareRagdollImpl` readable 6 once NPC).
   - V `prepareLivingBodyImpl` with `currentInteract == nullptr && !livingWasInteracting` scanning layers of pose with three passes (`isStanding`, `BS_MOBINTERACT`, `BS_CLIMB`) although it is sufficient to verify `BS_MOBINTERACT`.
5. **`MoveTrigger::calcTransform` (`13/15` sample `triggers_tick`)**
   -  `slerp` is calculated even at `autoRotate == true` when `fr.rotation` is not used.

---

## 3. Architecture and Correctness Invariants

1. **Fifth layer of broad phase Jolt `kinematicLayer(4)` (`kKinematicObjectLayer = 15`)**
   -  `CollisionWorld::addBody`: If `body.categoryId == DynamicWorld::C_Object && type == JPH::EMotionType::Kinematic`, the body is assigned an internal Jolt layer `kKinematicObjectLayer = 15` → `kinematicLayer(4)`. `CollisionBody::category()` remains `DynamicWorld::C_Object`.
   - Helper `logicalCategory(JPH::ObjectLayer)` brings `C_Object` back to `kKinematicObjectLayer` while keeping bitwise identical filtering in all filters (`LayerPairFilter`, `BroadPhaseFilter`, `QueryLayerFilter`, `QueryBroadPhaseFilter`), contacts, requests and `bodyDigest`.
2. **Smart `broadphaseNeedsMaintenance` for `!advanced` frames in `CollisionWorld::tick`**
   - Flag `broadphaseNeedsMaintenance` this is due to structural changes in the broad phase (`addBody`, `removeBody`, `SetShape`, `registerRagdoll`, `unregisterRagdoll`) and reset after `system.Update(...)`.
   -  2 from 3 frames with 200 FPS (`!advanced`) `system.Update(0.f, 1, ...)` called only when `broadphaseNeedsMaintenance == true`. On each 60-Hz frame (`advanced == true`) `system.Update(1/60, ...)` continues to balance the dynamic and kinematic layers regularly.
3. **Skipping the `rigidItems` sleeper scan in `CollisionWorld::tick`**
   - Flag `rigidItemsSyncDirty` then, after the passage, everything is gone `rigidItems` they were sleeping, they were synchronized (`itemSyncedSleeping`), placed (`placedItems && isPlacedItem`) and without `itemRecovered`; cocked when `C_Item` is added/deleted/mutated or when `GetNumActiveBodies(RigidBody) > 0` is turned off `placedItems`.
4. **Asynchronous step `Cloth` + fast tracks `ClothVisual`**
   -  `CollisionWorld::tick(dt, deferCloth)`: `deferCloth == true` (exposes `World::tick`) `Cloth::beginAsyncStep()` after `system.Update(...)`, the 30-Hz task is triggered `prepareBody + finishBody` in `JPH::JobSystem` (even for 1 fabric!) and returns control without blocking `tick`.
   - `World::updateAnimation(dt)` causes `wdynamic->finishCloth()` at the end of `finish_step` (after ~0.45 ms of `Destruction`, `WorldSound`, `WorldObjects::updateAnimation`) when the fabric workman has already completed the calculation; `finishCloth()` waits for the barrier (~0 ms) and applies `body.update(...)` on the main stream.
   - All `Cloth` mutators/images/destructor (and `CollisionWorld::tick` with `deferCloth == false` default for `gothic-cloth-contract`) trigger `waitAsyncStep()`, ensuring no racing.
   -  `ClothVisual`: precalculated `geometry->triangleSign` (0 rest `crossProduct`/`dotProduct` in frame) wind cache  `weight >= 1.f` (1 normalization instead of 2) and missing repeats `setVisible`/`setObjMatrix`.
5. **Equipped `ReadOnlyQueryScope` in `WorldObjects::tickNpcs` + Optimization `prepareRagdolls` / `MoveTrigger`**
   -  `readOnlyQueryDepth` counter in `CollisionWorld::setReadOnlyQueries`; we store `rayCount` increment at `readOnlyQueryDepth == 1` (single-threaded main stream) and pass only in parallel phases (`parallelReadOnly`).
   - Single fast output for `Simplified` in `Npc::prepareRagdollAndLiving`, transferring 250 ms check to the beginning of `updateRagdollQuestAnchor`, local cache `Settings::physicsFlags()` and 1 `BS_MOBINTERACT` pass in `prepareLivingBodyImpl`,  `slerp` pass at `autoRotate` in `MoveTrigger::calcTransform`.

---

## 4. Acceptance procedure

1. Build on macOS for all purposes (`Gothic2Notr`, `gothic-body-runner`, `gothic-physics-contract`, `gothic-cloth-contract`, `gothic-ragdoll-contract`, `gothic-archery-contract`, `gothic-render-rig-test`, `gothic-workers-test`, `gothic-anim-tail-test`, `engine-platform-link`, `engine-rpg-link`).
2. All right C++ contracts are green (including the green ones `gothic-cloth-contract` and `gothic-physics-contract`).
3. `scripts/island.sh` ( `platform` /Physics layer) affected + guards `engine_layers.py` (`+0`), `debt.py` (PASS), `check.py run --all`.
4. `scripts/bench.sh npc-day-parity` on `dev-ubuntu` - strict 24-hourly parity NPC regressionless.
5. `BENCH_HOST=ryzen scripts/perf.sh market market-walk forest combat` — steady decline in `physics`, `cloth`, `prepare`, `world_logic`, `tick` and `active_cpu` against PR #2023 (`.bench/perf-20261203T212513Z-26502`).

---

## 5. Measurement results

### 5.1. Clarification of the first run to Ryzen (`perf-20261204T072013Z-57397`)

First run confirmed sharp fall in `physics` (−43…−68%) and `cloth` (−27…−48%), but it showed that the transfer of `Cloth::finishFrame()` to `World::updateAnimation` carried `0.034–0.052 мс` (to `0.128 мс` to `forest/view-2`) calculation of normals and packaging of tissue deformation buffer in `finish_step` on each frame 200 FPS (including on frames without 30 Hz step Jolt).

Refinement: added `Cloth::Instance::setAsyncPrepareCallback` and `ClothVisual::State::prepareDeformation` (before 4 workshop `JPH::JobSystem` inside `Cloth::beginAsyncStep`) - for active visible tissues with `weight >= 1.0` vertex interpolation, barycentric interpolation `coarsePhysics`, the normals for the precalculated `triangleFlip` and the `Vec4 deformation` packaging are performed in parallel with the `Destruction`/`WorldSound`/`WorldObjects::updateAnimation`, a the main stream in `finishCloth()` only transmits the finished buffer to the `clothView.setDeformation`.  `ClothVisual::~ClothVisual()` adds `clearCallbacks()` with `waitAsyncStep()`, ensuring that `State` always breaks down on the main stream.

### 5.2. Final measurement Ryzen 3950X (`BENCH_HOST=ryzen scripts/perf.sh market market-walk forest combat`)

Comparison: The initial base to the optimization series (`.bench/perf-20261203T083255Z-95104`) → PR #2023 (`.bench/perf-20261203T212513Z-26502`) wave 3 (`.bench/perf-20261204T074539Z-2262`), all numbers in ms/frame:

| Scene | `physics` (#2023 → w3) | `cloth` (#2023 → w3) | `prepare` (#2023 → w3) | `tick` (#2023 → w3) | `tick+finish` (#2023 → w3) | `top4_cpu` (orig → #2023 → w3) |
|---|---:|---:|---:|---:|---:|---:|
| `market` | 0.235 → **0.104** (−55.6%) | 0.057 → **0.026** (−55.3%) | 0.057 → **0.051** (−11.2%) | 1.134 → **0.985** (−13.1%) | 1.541 → **1.417** (−8.0%) | 3.692 → 2.838 → **2.692** (−5.1% / −27.1%) |
| `market-walk` | 0.245 → **0.098** (−60.1%) | 0.082 → **0.032** (−60.7%) | 0.062 → **0.059** (−4.9%) | 1.119 → **1.010** (−9.7%) | 1.620 → **1.557** (−3.9%) | 3.601 → 2.857 → **2.827** (−1.1% / −21.5%) |
| `forest` | 0.229 → **0.077** (−66.3%) | 0.078 → **0.050** (−35.7%) | 0.053 → **0.049** (−9.1%) | 1.046 → **0.914** (−12.6%) | 1.495 → **1.414** (−5.4%) | 3.395 → 2.680 → **2.603** (−2.9% / −23.3%) |
| `combat` | 0.195 → **0.119** (−38.8%) | 0.005 → **0.004** (−30.7%) | 0.047 → **0.043** (−8.3%) | 0.995 → **0.948** (−4.7%) | 1.414 → **1.359** (−3.9%) | 3.417 → 2.453 → **2.419** (−1.4% / −29.2%) |

`top4_cpu` = `tick + finish_step + encode_main + encode_record`. Summarized by series PR #2012.#2023 + wave 3 net CPU performance in `market` and `combat` decreased by **−1.00 ms** (−27.1% / −29.2%).  `market-walk` `p99` shots decreased with `5.877 → 5.585 мс` (−5.0% to PR #2023, −14.0% to base).

### 5.3. Correctness checks

- **C++ contract (macOS):** `gothic-workers-test` (9/9), `gothic-anim-tail-test`, `gothic-render-rig-test` (38 233 asserts), `gothic-archery-contract`, `gothic-cloth-contract` (`collision_steps_pose_delta_cm=0`, `cadence_pose_delta_cm=0`, `anchor_drift_cm=0`), `gothic-physics-contract`, `gothic-ragdoll-contract --water`, `engine-platform-link`, `engine-rpg-link` — green-eyed.
- **24-clock-parity `npc-day-parity` (`dev-ubuntu`, `.bench/npc-day-parity-20261204-101958` vs `.bench/npc-day-parity-20261204-002400`):** 1052 NPC, 304 028 measurements - **100.00%** `same ZS`, **100.00%** `same TA`, **100.00%** `HP`/`inventory`,  `0.00 / 0.00 / 0.0 м`, `0` position error from `1052` discrepancies, wall `192 → 189 с`.
- **garda:** `engine_layers.py` (`+0`), `debt.py` (PASS), `check.py run --all` (45/45).
