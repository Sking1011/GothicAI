# Optimize `world_logic` in a regular game (5 ms step, 200 FPS)

**Date:** 2026-12-03
**Branch:** `perf/world-logic-normal`
**Basis for comparison:** `.bench/perf-20261203T112331Z-45527` (after PR #2016, Ryzen 3950X + RTX 3080, Vulkan `1728×1117`, `quiet`)

---

## 1. Standard with numbers and profile of hot spots

### Base on Ryzen (`perf-20261203T112331Z-45527`, mean, MS)

| Scene | `active_cpu` | `world_logic` | `npc_full_tick` | `npc_simplified_tick` | `npc_pre_tick` | `npc_animation_catchup` | `npc_policy` | `triggers_tick` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `market` | 3.293 | **0.930** | 0.487 | 0.261 | 0.051 | 0.047 | 0.016 | 0.026 |
| `market-walk` | 3.418 | **0.961** | 0.466 | 0.311 | 0.053 | 0.045 | 0.040 | 0.028 |
| `forest` | 3.125 | **0.822** | 0.326 | 0.314 | 0.056 | 0.056 | 0.018 | 0.029 |
| `combat` | 3.003 | **0.817** | 0.364 | 0.299 | 0.046 | 0.040 | 0.019 | 0.027 |

### Stack profile (`sample`, 6 clean 5-ms simulation `market` in `gothic-body-runner --game-parity --step-ms 5`)

 `618` samples from `World::tick` + `41` samples from `WorldObjects::catchUpAnimation` + `26` samples `Gothic::tick` (`Settings`):

1. **`DynamicWorld::NpcItem::implMoveVirtual` → `hasFloorBelow` → `DynamicWorld::landRay`: 35 sample (~7% `WorldObjects::tick`).**
   - Every one 5-Ms. Standing `CharacterVirtual` NPC (near hero) called `hasFloorBelow({candidate.x, max(initial.y, candidate.y), candidate.z})` without any cache, running the full `JPH::NarrowPhaseQuery::CastRay` by BVH/MeshShape.
   - `CollisionWorld::VirtualCharacter::move` additionally calls `recordCharacterObstacle` twice per step (even at `!climbedStep`) and runs the cycle of steep contacts at zero horizontal displacement.
2. **`WorldObjects::tryFarIdle` → `Npc::trySocietyEarlyTick` → `societyRoutineBlocker`: 43 sample (~9% `WorldObjects::tick`).**
   - Dual calls `societyFurnitureHold()`, `settledFurniturePose()`, `bodyStateMasked()` and `currentRoutine()` on each tick for sleepless people `AiFar2` NPC (including ~86 `Full + AiFar2` NPC at 200 Hz).
3. **`WorldObjects::catchUpAnimation` → `WorldObjects::collectLatePoses`: 41 sample (`0.040–0.056 ms` on Ryzen with `0.00–0.17` real catchup/frame).**
   - `npcCells` — `std::map` (RB-tree ~250–300 nodes). In each frame, `collectLatePoses` walks around the tree to get 11–23 candidates.
4. **`WorldObjects::updateNpcPolicies`: 33 sample (`0.040 ms` in `market-walk`).**
   - For every millimeter step, `collect(*npcPolicyPosition)` and `collect(position)` double-pass the same 9 chunks in `std::map`, inserting ~155 NPC twice into `std::unordered_set<Npc*>` (with `operator new` allocations per frame) and causing `std::sort`, although the policy update cycle is order independent.
5. **Bug in `MeleeStamina::reset` (`meleestamina.cpp:16`) + uncacheable `GameScript::schemeToBodystate`: 30 samples (~6% `WorldObjects::tick`).**
   - V PR #1982 midway `MeleeStamina::State` we added `cachedStrength` and `cachedMax`,  `MeleeStamina::reset` left `State{maximum, now, now, false, true}` (5 values 7).  `initialized` was always `false`, `cachedStrength` was reset to `0`, and every NPC on every tick missed the `tickMeleeStamina()` fast path and caused a `hasState(BS_PARADE)` → `Interactive::stateMask()` → `GameScript::schemeToBodystate()` (4× `ScriptVars::State::id` + `NativeBaseCatalog::findConstant`).
6. **`Settings::refreshPhysicsFlags()` in `Gothic::tick`: 26 samples (~4.2% `World::tick`).**
   - On each frame, `Gothic::tick()` calls `settings.refreshPhysicsFlags()`, which makes 51 string `IniFile::find` search by `Gothic.ini` / `SystemPack.ini`, even if no setup has changed.
7. **`WorldObjects::prefetchNpcMovement` + `Workers::maxThreads()`: 11 sample (`0.046–0.056 ms` `npc_pre_tick`).**
   - `Workers::maxThreads()`  `std::thread::hardware_concurrency()` (`__sysctl` / `sched_getaffinity`) is used on every call.
   - `prefetchNpcMovement` every single shot of a normal game gets around everything ~800 bit `nativeNpcMask` (accidental cache blunders on the `Npc*`)to collect ~20–50 task-and-go `n < 256`.

---

## 2. Solution and traps

1. **`MeleeStamina::reset` + cache `Interactive::stateMask()` / `GameScript::schemeToBodystate()`:**
   - In `MeleeStamina::reset`, we assign fields explicitly (`current`, `lastSpend`, `lastUpdate`, `exhausted = false`, `initialized = true`), without wiping `cachedStrength`/`cachedMax`.
   - In `GameScript::schemeToBodystate`, we cache 4 of an immutable list of circuits (`MOB_SIT`, `MOB_LIE`, `MOB_CLIMB`, `MOB_NOTINTERRUPTABLE`) once, and in `Interactive::stateMask()` we cache the final `BodyState` on the object reset (to the object `load()`).
   - **Trap:**  `npc-day-parity` (24 h) and `gothic-physics-contract` are checked to ensure that the `initialized = true` fix does not violate any contract.
2. **Flag of dirtyness `Settings::physicsFlagsDirty`:**
   - We're marking `physicsFlagsDirty = true` in `load()`, `loadSystemPackOptions()`, `setupOptions()`, `setI()`, `setF()`, `setS()`.  `refreshPhysicsFlags()` - Early output at `!physicsFlagsDirty`.
3. **Cash `CollisionWorld::FloorHitCache` for `DynamicWorld::NpcItem::hasFloorBelow`:**
   - **Trap:** `MoveTrigger` (windmills, boats) calls `CollisionBody::setObjMatrix()` → `bumpGeometryEpoch()` on every frame, so the cache on global `geometryEpoch` would miss every frame.
   - **Solution:** cache the `(from, maxDy, JPH::BodyID, shape, bodyPos, bodyRot)` of the body. When `(from, maxDy)` matches, take `BodyLockRead` to `bodyId` and check it `SucceededAndIsInBroadPhase() && ((1u << layer) & mask) && shape == cachedShape && pos == cachedPos && rot == cachedRot`. While the body is in place, a vertical beam down from the same point is mathematically guaranteed to hit it (or something higher). The movement of the elevator/bridge or the destruction of the floor instantly gives a cache miss and a complete `rayCast`.
   -  `CollisionWorld::VirtualCharacter::move`: Do not call `recordCharacterObstacle` again if `!climbedStep`, and skip the cycle of steep contacts when `displacement.x == 0 && displacement.z == 0`.
4. **Dense `deferredNpcCells` list and `latePoses` cache in `WorldObjects::collectLatePoses`:**
   - Store intrusive `std::vector<NpcCell*> deferredNpcCells` (addition to `0 → 1`, swap-pop at `1 → 0` and cell deletion; `std::map` ensure the stability of the signposts `&cell`).
   -  `latePosesDirty` flag (reset after assembly, rises when any deferred cell, `societyPoseDebts`, `npcDispatchDirty` or camera change is changed). With the unchanged form and `!latePosesDirty` return ready `latePoses` for the `O(1)`.
   - Check the existing `#ifndef NDEBUG` assert in the `catchUpAnimation()`.
5. ** `npcPolicyChanges` / `npcTierChanges` and double fee pass in `updateNpcPolicies`:**
   - Replace `std::unordered_set<Npc*> npcPolicyChanges` and `npcTierChanges` with dense `std::vector<Npc*>` with intrusive `inNpcPolicyChanges` / `inNpcTierChanges` flags `Npc`.
   - V `updateNpcPolicies` matching-range `(loOld == loNew && hiOld == hiNew)` we go around the chunky once instead of two, and remove the extra one `std::sort` candidates for policy (`npcNear` sorted separately `nearChanged`).
6. ** `Workers::maxThreads()` cache and adaptive scan pass `prefetchNpcMovement`:**
   - Cashing `std::thread::hardware_concurrency()` in `static const uint8_t`.
   -  `tickNpcs` calculates the actual number of active moving/combat native NPC (`movingNativeCount`, already in the L1 cache of the cycle);  `prefetchNpcMovement` at `lastMovingNativeCount < minTasks/2` skip 7 scan from 8 frames (recheck each frame 8 frames - without the risk of drifting meters and 0 bit of influence on the simulation).
7. **Deduplication `tryFarIdle` / `trySocietyEarlyTick`:**
   - Remove `societyFurnitureHold()`, `bodyStateMasked()` and `currentRoutine()` recalls inside `trySocietyEarlyTick` → `societyRoutineBlocker`, move cheap checks forward.

---

## 3. Acceptance criteria

- Zero visual changes;  24 h `npc-day-parity` parity (or explicit parsing if `MeleeStamina::reset` bug affects day-to-day fights).
- All C++ contracts (`gothic-physics-contract`, `gothic-ragdoll-contract`, `gothic-placed-items-contract`, `gothic-archery-contract`, `gothic-render-rig-test`, `gothic-workers-test`, `engine-platform-link`, `engine-rpg-link`) and guards (`engine_layers.py`, `debt.py`, `check.py run --all`) green.
- Measurable decreases in `world_logic`, `npc_full_tick`, `npc_pre_tick`, `npc_animation_catchup`, `npc_policy` and `active_cpu` on Ryzen (`scripts/perf.sh market market-walk forest combat`) without regression GPU.

---

## 4. Measurement results

**A run after edits:** `.bench/perf-20261203T124357Z-4912` (Ryzen 3950X + RTX 3080, Vulkan `1728×1117`, `quiet`, 4 scenery).
**Base to PR (after PR #2016):** `.bench/perf-20261203T112331Z-45527`.
**Base of reference (up to PR #2012):** `.bench/perf-20261203T083255Z-95104`.

> **Important find in debugging:** lazy initialization of `std::string` inside `GameScript::schemeToBodystate()` summoned data race and `SIGSEGV` in `malloc` stage `combat`,  `Npc::bodyState()` → `Interactive::stateMask()` → `schemeToBodystate()` is called in parallel from the workmen `Workers::parallelTasks` (`animation_npc_pass`). Transferring the initialization of 4 circuit lists to the `GameScript` (100% read-only on the hot track) and the transfer of `Interactive::stateMask()` cache to `std::atomic<uint32_t>` completely eliminated the race.

### Basic metrics (`base` → `new`, mean, MS)

| Scene | `world_logic` | `tick` | `npc_full_tick` | `npc_pre_tick` | `npc_animation_catchup` | `npc_policy` | `finish_step` | `active_cpu` (from orig) | GPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `market` | 0.930→**0.871** (**−6.4%**) | 1.298→**1.229** (**−5.3%**) | 0.487→**0.437** (**−10.3%**) | 0.051→**0.018** (**−64.6%**) | 0.047→**0.043** (−9.3%) | 0.016→0.017 | 0.595→**0.556** (−6.5%) | 3.293→**3.214** (**−2.4%** / **−15.5%**) | 4.453→4.456 |
| `market-walk` | 0.961→**0.860** (**−10.5%**) | 1.354→**1.239** (**−8.5%**) | 0.466→**0.415** (**−11.0%**) | 0.053→**0.018** (**−66.0%**) | 0.045→**0.041** (−9.1%) | 0.040→**0.021** (**−47.1%**) | 0.686→**0.672** (−2.0%) | 3.418→**3.299** (**−3.5%** / **−11.1%**) | 4.275→4.271 |
| `forest` | 0.822→**0.746** (**−9.2%**) | 1.158→**1.062** (**−8.3%**) | 0.326→**0.294** (**−9.7%**) | 0.056→**0.019** (**−65.4%**) | 0.056→**0.046** (−16.9%) | 0.018→0.018 | 0.644→**0.571** (−11.2%) | 3.125→**2.945** (**−5.8%** / **−15.8%**) | 4.553→4.529 |
| `combat` | 0.817→**0.749** (**−8.4%**) | 1.118→**1.024** (**−8.4%**) | 0.364→**0.309** (**−15.0%**) | 0.046→**0.016** (**−64.9%**) | 0.040→**0.037** (−8.4%) | 0.019→**0.016** (−18.4%) | 0.742→**0.711** (−4.2%) | 3.003→**2.863** (**−4.7%** / **−18.5%**) | 4.172→4.139 |

### Checks
- Contracts for macOS: `gothic-workers-test`, `gothic-physics-contract`, `gothic-ragdoll-contract --water`, `gothic-archery-contract`, `gothic-render-rig-test` (38 233 asserts), `engine-platform-link`, `engine-rpg-link` — PASS.
- `npc-day-parity`  `dev-ubuntu` (`.bench/npc-day-parity-20261203-152821`): 24 hours without errors and events (`201 s`).
- garda: `engine_layers.py` (`+0`), `debt.py` (PASS), `check.py run --all` (51 passed).
