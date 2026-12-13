# Study: excess activity of kinematic `C_LivingBody` and water rays in `CollisionWorld::tick`

Date: 2026-12-01
Branch: `perf/physics-pre-destr`
Comparison base: `main` (`dabb58968`, after PR #1932)

## 1. Profile `CollisionWorld::tick` (standard with numbers)

Microsecond measurement of `CollisionWorld::tick()` steps on Mac (`city`, `tower`, `city_scale`, steady-window 100 personnel `dt = 33 мс`, 2 step-frame):

| Scenario | `rigid` | `ragdolls` | `activeJolt` (`kin` / `dyn`) | `subJolt` | `subBuoy` | `subWake` | `subRag` | `clothF` | `itemSync` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `city` | 390 | 13 | `288` (`288` / `0`) | 404.4 µs | 63.2 µs | 26.1 µs | 30.3 µs | 332.1 µs | 11.2 µs |
| `tower` | 388 | 4 | `168` (`168` / `0`) | 303.6 µs | 53.6 µs | 13.0 µs | 21.4 µs | 1.0 µs | 9.1 µs |
| `city_scale` | 390 | 15 | `336` (`288` / `48`) | 2183.6 µs | 165.5 µs | 80.5 µs | 65.2 µs | 373.5 µs | 24.0 µs |

Measurement immediately refuted the hypothesis about `keepSleepingItem` (`items=3`, `keep=1.0–3.3 мкс`), but revealed three real reasons for the idle work of physics:

1. ** `C_LivingBody` kinematic bones are not deactivated after stopping (`Ragdoll::finishKinematicStep`, `ragdoll.cpp:1595`)**
   - When creating (`ragdoll.cpp:1176`), kinematic rig is added with `DontActivate`.
   - On the substep 1 (`i=0`) `prepareKinematicStep()` causes `MoveKinematic()` for the changed bones (Jolt activates them if the speed is non-zero).
   - After `system.Update()` `finishKinematicStep()` zeros the speed (`SetLinearAndAngularVelocity(id, 0, 0)`) **cause `DeactivateBodies()`**.
   - In Jolt, kinematic zero-speed bodies remain active all `mTimeBeforeSleep = 2.0 с` (120 steppings). Therefore, even at **zero dynamical** (`dyn = 0` in `city` and `tower`):
     - on the sub-step 2 (`i=1`, when `dirty` is already empty and all speeds = 0) and on the  Jolt postures with no change of position hang 168–288 "active" kinematic bodies;
     - Jolt does not enter its built-in fast path at zero active bodies (`PhysicsSystem.cpp:191`: `num_active_rigid_bodies == 0`) and each substep runs a full cycle of pool threads, broadphase search and solute.

2. **`prepareBuoyancy()` makes full beams of water and Jolt blockages for all 168–288 kinematic bones (`collisionworld_water.cpp:154-176`)**
   -  `target.initialized` remains forever `false` in kinematic bones (as the 176 string returns at `!body.IsDynamic()` to `target.initialized = true` on the string 185).
   - At each substep (×2 per frame) for each of the 168–288 bones are performed `BodyLockRead` → `GetWorldSpaceBounds` → **ray `waterSurface(center, bottom, surface)`** → `BodyLockWrite` →  176 `if(!body.IsDynamic()) return;` is the only one that throws everything away.

3. ** `wakeItems()` idle passages and checks in `itemSync` (`collisionworld.cpp:1210, 1765`)**
   - `wakeItems()`  `active` of 168–288 kinematic bodies (0 dynamic) allocates `JPH::BodyIDVector`, hoists all bodies and passes them through the `!IsDynamic()`. With the stopped kinematic bones deactivated and the early output at `GetNumActiveBodies == 0`, the entire passage collapses into O(1) (especially since `wakeItems()` is triggered **up to** `prepareKinematicStep()`).
   -  `collisionworld.cpp:1765` `body->keepSleepingItem()` ( `virtualCharacters` linear scan) is called before cheap `!(Settings::physicsFlags().placedItems && host->isPlacedItem(*item))` check - change the order.

## 2. Traps and invariants

- **Active dynamic vs bodies deactivated kinematic bones**: in Jolt, the deactivated kinematic body remains in broadphase (`IsInBroadPhase() == true`), participates in all rays/castes, and collides with any active dynamic body in the same way as an active kinematic body with zero speed.
- **Awakening sleeping furniture/objects by impact/step NPC**: it occurs at the subarray of 1 during `system.Update()`, when `MoveKinematic` has already activated the moving bone at real speed; at the step of 2, the awakened object is already active (dynamic), and the bone that has stopped is deactivated at zero speed.
- **`meleeSubsteps > 0` (`targetFraction < 1.f`)**: deactivate the bone in `finishKinematicStep()` only with `!impl->activeParts[i] && !impl->dirty[i]`, so that during multi-step interpolation of the blade, the bone does not reactivate once again.
- **Reactions to impacts (`reactionBones`) and `meleeSubsteps`**: `Ragdoll::isKinematic()` return `impl->kinematic && impl->reactionBones.empty()`.  `prepareBuoyancy()` skips `target.rig->isKinematic()` (with `meleeSubsteps == 0`) and additionally  `if(!body.IsDynamic()) return;` is checked immediately inside the first `BodyLockRead`, before `GetWorldSpaceBounds` and `waterSurface`.

## 3. Acceptance procedure

1. **All contracts of physics and layers**:
   - `gothic-physics-contract`, `gothic-ragdoll-contract`, `gothic-placed-items-contract`, `gothic-furniture-parts-contract` (or available in the assembly) - 100% passage.
   - `engine-platform-link`, `engine-rpg-link`, `scripts/engine_layers.py`, `scripts/debt.py`.
   - **`scripts/island.sh` on Ryzen** (layered `platform`).
2. **Bypass parity**:
   - Mac `day30` — 0 differentiation `main`.
   - `dev-ubuntu` 24 `npc-day-parity` — 0 differences (`cmp`) from the standard `main`.
   - Ryzen `society-walk-handoff`, `far-fight` — `Worst events: none`.
3. **Performance measurement (`FrameProfile` A/B on Mac in quiet mode)**:
   -  `physics` (`water` + `subJolt` + `subWake`) `city`, `tower`, `city_scale`.

## 4. Measurement results

### Contracts, layers and island
- `gothic-physics-contract`: **passed**.
- `gothic-ragdoll-contract --water`: **passed** (`Water living exclusion active_frames=120 maximum_pose_delta_cm=0 splashes=0`).
- `engine-platform-link`, `engine-rpg-link`: **passed** (25 / 26 mixed objects checked).
- `scripts/engine_layers.py`: **2 breach** (0 new).
- `scripts/debt.py check --base origin/main`: **purely**.
- `scripts/island.sh`  Ryzen (mandatory `platform`): **passed** (`835` checks `0` Prohibited Ways from `1 488`, `0` Errors).

### Bypass parity and benchy
- Mac `day30`: **100% byte-byte** (`cmp` 0 differentiation `main`).
- `dev-ubuntu` 24 `npc-day-parity` (`.bench/npc-day-parity-20261201-075452` vs standard `main`): **100% byte-byte** (`304 317` rows, `12 264` events, 0 differences).
- Ryzen `society-walk-handoff` (10 s) and `far-fight` (10 s): `Worst events: none`.

### Mac `FrameProfile` (pair A/B `before` = PR #1932 vs `after`, median on steady-window `frames 100..end`, MS / frame)

| Scenario | Metric | `before` (ms) | `after` (ms) | Delta |
|---|---|---:|---:|---:|
| `city` (load-load: `cloth 0.344 vs 0.341`, `destr 0.069 vs 0.069`) | `water` (`prepareBuoyancy`/`finishBuoyancy`) | 0.0616 | **0.0119** | **−80.7%** (p25 **−79.7%**) |
| `city` | `jolt + other` (`physics - cloth - water - destr`) | 0.522 | **0.412** | **−21.1%** |
| `city` | `physics` everything | 1.008 | **0.835** | **−17.1%** (p25 **−21.5%**) |
| `tower` | `water` | 0.0373 | **0.0103** | **−72.3%** (p25 **−72.7%**) |
| `tower` | `jolt + other` | 0.335 | **0.311** | **−7.2%** |
| `tower` | `physics` everything | 0.416 | **0.390** | **−6.4%** (p25 **−6.8%**) |
| `city_scale` (`after` I was hit by a surge in the load of the `+42.9%` host `world_logic`) | `physics / world_logic` | 0.299 | **0.256** | **−14.4%** (norm.) |
