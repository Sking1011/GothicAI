# Study: Hotspots of the Step of the World Outside `Npc::tick` (`Destruction`, `CollisionWorld::tick`, `prepareRagdolls`, `syncRagdolls`, `WorldSound::tick`)

Date: 2026-12-01<br>
Branch: `perf/world-step-other-wall`<br>
Comparison base: `main` (`6451541c7`, after PR #1947)

## 1.  `FrameProfile` profile on 4 scenarios (`day30`, `city`, `tower`, `city_scale`)

After PR #1939, #1942 and #1947 in 24h `npc-day-parity` on `dev-ubuntu` `npc_full_tick` (`42.53 с`) and `npc_simplified_tick` (`40.31 с`) together occupy `32.4%`, a the remaining **`172.87 с` (`67.6%`)** fall on the step of physics, preparation / synchronization of ragdolls, sound and passage of animation.

 `FrameProfile` measurements by `main` (`6451541c7`):

| Zone | `day30` (sum 3726 staff) | `city` (med, 120 staff) | `tower` (med, 120 staff) | `city_scale` (med, 120 staff) | Reason |
|---|---:|---:|---:|---:|---|
| `physics_ns` (everything) | **`1 416.9 мс`** | **`875.9 мкс`** | **`442.5 мкс`** | **`2 277.2 мкс`** | `CollisionWorld::tick` + `Destruction` + `Cloth` + `NpcBodyList::tickAabbs` |
| ↳ `destruction_ns` | **`301.7 мс`** | **`102.4 мкс`** | **`98.1 мкс`** | **`109.0 мкс`** | Each frame cycle for all ~3–4 thousand. `movableVobs->bodies` with `BodyLockRead` (`isSleeping()`) in `syncMovableVob` |
| ↳ `CollisionWorld::tick` (`rigid`-roundabouts) | part `physics_ns` | part `physics_ns` | part `physics_ns` | part `physics_ns` | `recoverItems` (×2 `BodyLockRead` + `matrix()` for each sleeper `C_Item`), `prepareItemSweeps` (×2/frame over all `rigid`), `recoverTunneledItems`, splinter cycle (`×2/кадр` everywhere `rigid`), `waterSteps` (`std::any_of` everywhere `rigid`) |
| `prepare_ns` (`prepareRagdolls`) | **`285.4 мс`** | **`165.9 мкс`** | **`106.5 мкс`** | **`984.9 мкс`** |  `prepareRagdoll` + `prepareLivingBody` calls for everyone ~1800 `usesSimplifiedMovement()` NPC |
| `sync_ns` (`syncRagdolls`) | **`103.8 мс`** | `~30 мкс` | `29.6 мкс` | **`164.1 мкс`** | Cycle all over `npcArr` with `FrameProfile::Scope` (`steady_clock::now` × 2) even though `ragdoll == nullptr` |
| `sound_ns` (`WorldSound::tick`) | **`174.9 мс`** | **`32.8 мкс`** | **`54.7 мкс`** | `~40 мкс` | Each frame is a complete pass through all `worldEff` and `Settings::getI("SOUND","worldSounds")` |

## 2. How to do it (100% parity)

1. **`O(active + broken)`  `Destruction` pass to `DynamicWorld::tick()` (`common/physics/{collisionworld.h,collisionworld.cpp,dynamicworld.cpp,dynamicworld_internal.h,dynamicworld_movables.cpp,dynamicworld_fragments.cpp}`, layer `platform`)**:
   - Add `CollisionWorld::activeRigidBodyCount()` and `CollisionWorld::visitActiveBodies(...)` through zero-alloc `JPH::PhysicsSystem::GetActiveBodiesUnsafe(RigidBody)`.
   -  `DynamicWorld::MovableVobs` maintains a compact list of `tracked` (bodies with `pendingBreak || pose->broken || !wasSleeping || !fragments.empty()`, with `movableOrderIndex` for precise ordering `movableVobs->bodies`).
   - V `DynamicWorld::tick()`if `activeRigidBodyCount() > 0`add active `P_MovableVob` in `tracked`; if `tracked.empty()`, the instant output; otherwise process only `tracked` in the original order and remove back asleep whole bodies without fragments.
   - Caching `zWindCycleTime`/`zWindCycleTimeVar`/`zWindEnabled` over `Settings::onSettingsChanged` (removes 3 INI search per frame).
2. **Typed `rigidItems`/`rigidFragments` sublists and dormant object cache in `CollisionWorld::tick()` (`common/physics/{collisionworld.h,collisionworld.cpp}`, layer `platform`)**:
   - Support `rigidItems` ( `C_Item` only) and `rigidFragments` (Splinters only) in `addDynamicBody`/`removeBody`.
   - `recoverItems()` bypasses only `rigidItems`, exposes `itemRestTransform` once during sleep transition (`itemRestValid`), and skips the entire cycle when `activeRigidBodyCount() == 0` and no object has changed (`itemsRecoveryDirty == false`).
   - `prepareItemSweeps()` it only bypasses `rigidItems` and skips the cycle when it is `itemTraceTarget == nullptr && activeRigidBodyCount() == 0 && ragdolls.empty() && !hasShadowBlades`.
   - The angular velocity restriction of fragments (`CollisionWorld::tick`) bypasses only `rigidFragments` (0 iterations without fracture instead of ~8000/frames).
3. **Inline cutoffs in `WorldObjects::syncRagdolls()` and `WorldObjects::prepareRagdolls()` (`common/world/worldobjects.cpp`, layer `rpg`)**:
   - `syncRagdolls()` o o omits all NPC from `!npc->hasRagdoll()` before calling `syncRagdoll()` and `FrameProfile::Scope`.
   - `prepareRagdolls()` o o omits `usesSimplifiedMovement()` NPC with `npc->livingBody() == nullptr` (repeating the early outputs exactly `prepareRagdoll`/`prepareLivingBody`).
4. **Spatial cache of near emitters in `WorldSound::tick()` (`common/world/worldsound.*`, layer `rpg`)**:
   - Caching `worldSounds` on `Settings::onSettingsChanged`.
   - Store `nearbyWorldEff` ( `worldEff` indices within `sndRadius + 2000 + 500 см` radius from `cachedEffPos` plus all emitters with non-empty `current`, in exact original order) reassembling only when the listener shifts `> 5 м` or adds/reboots emitters.

## 3. Acceptance procedure

- Because affected layer `platform` (`common/physics/*`): `gothic-physics-contract`, `gothic-ragdoll-contract --water` and **`scripts/island.sh`** on Ryzen.
- Guardians: `scripts/engine_layers.py` = 2, `scripts/debt.py check --base origin/main` - clean.
- Mac `day30`: 100% byte-in-byte (`cmp`) vs. `main` + `FrameProfile` measurement by zone.
- `dev-ubuntu` 24 `npc-day-parity`: 100% byte-byte (`304 317` strings `12 264` events, 0 differences) + decrease in `wall_s` and `other_wall`.
- `dev-ubuntu` `# @headless` `society-walk-handoff` and `far-fight`: `Worst events: none`.
- Mac  A/B `FrameProfile` (`city`, `tower`, `city_scale`): decrease in `physics_ns`, `destruction_ns`, `prepare_ns`, `sync_ns`, `sound_ns` with 100% matching non-temporal counters.

## 4. Measurement results

### 4.1. Contracts, Guardians and the Autonomous Island

- `gothic-physics-contract`: **passed** (`exit 0`, including movable vobs, item wake/recovery, fracture bonds/remnants, rotating fragments, body impact damage).
- `gothic-ragdoll-contract --water`: **passed** (`exit 0`).
- `scripts/engine_layers.py`: **2 breach** (`+0`), `engine-platform-link`  `engine-rpg-link` passed the mixed object inspection.
- `scripts/debt.py check --base origin/main`: purely.
- Ryzen `scripts/island.sh`: `island_program` (`835` assertions, `passed: true`) + autonomous run under `strace` (`passed: true`, `failures: []`, `forbidden_paths: []`, `900` frames, `crossings: 4`, `loads: 14`, `unloads: 5`, `jumps: 1`, `landings: 1`).

### 4.2. Mac `day30` and paired alternating A/B `FrameProfile` (2 pass, `231` fixed frame/passage)

- Mac `day30` (`3726` personnel) `npc-day.csv` and `npc-day-events.csv` **100% byte-byte** (`cmp` 0 differences against `main`), all non-tyming fields `npc-day.json` and `npc-scale-end.json` are identical; `destruction_ns`: `301.66 -> 0.80 мс` (**`-99.73%`**).
- Coupled A/B `FrameProfile` (`main` `6451541c7` vs branch median and p10, all non-timed 100% counters matched):

| Scene | Zone | `main` med (µs) | branch med (max) | Δ med | `main` p10 (µs) | branch p10 (max) | Δ p10 |
|---|---|---:|---:|---:|---:|---:|---:|
| `city` | `frame_total` | `4685.3` | `4088.6` | **`-12.73%`** | `3609.2` | `3080.4` | **`-14.65%`** |
| `city` | `physics` | `960.7` | `775.1` | **`-19.32%`** | `583.7` | `443.2` | **`-24.08%`** |
| `city` | ↳ `destruction` | `132.0` | `0.1` | **`-99.91%`** | `96.7` | `0.0` | **`-99.96%`** |
| `city` | `prepare` | `210.6` | `173.4` | **`-17.67%`** | `145.7` | `123.1` | **`-15.50%`** |
| `city` | `sync` | `33.5` | `6.7` | **`-80.11%`** | `24.7` | `5.0` | **`-79.93%`** |
| `city` | `sound` | `34.6` | `26.1` | **`-24.66%`** | `28.5` | `22.0` | **`-22.81%`** |
| `tower` | `frame_total` | `2714.9` | `2684.6` | `-1.12%` | `2037.5` | `1928.2` | **`-5.36%`** |
| `tower` | `physics` | `428.6` | `330.8` | **`-22.83%`** | `382.1` | `295.3` | **`-22.72%`** |
| `tower` | ↳ `destruction` | `91.2` | `0.1` | **`-99.86%`** | `71.9` | `0.0` | **`-99.94%`** |
| `tower` | `prepare` | `124.4` | `113.6` | **`-8.67%`** | `78.2` | `69.2` | **`-11.50%`** |
| `tower` | `sync` | `27.6` | `6.0` | **`-78.08%`** | `24.0` | `5.1` | **`-78.78%`** |
| `tower` | `sound` | `46.5` | `41.3` | **`-11.12%`** | `34.3` | `30.5` | **`-11.18%`** |
| `city_scale` | `frame_total` | `13993.6` | `13216.4` | **`-5.55%`** | `12520.5` | `11659.2` | **`-6.88%`** |
| `city_scale` | `physics` | `1811.1` | `1586.2` | **`-12.42%`** | `732.6` | `585.5` | **`-20.08%`** |
| `city_scale` | ↳ `destruction` | `98.3` | `0.4` | **`-99.58%`** | `88.8` | `0.1` | **`-99.86%`** |
| `city_scale` | `prepare` | `938.7` | `812.8` | **`-13.41%`** | `787.8` | `666.5` | **`-15.41%`** |
| `city_scale` | `sync` | `134.6` | `61.5` | **`-54.27%`** | `80.6` | `18.7` | **`-76.84%`** |
| `city_scale` | `sound` | `37.1` | `29.8` | **`-19.61%`** | `32.0` | `25.1` | **`-21.72%`** |

### 4.3. `dev-ubuntu` 24h `npc-day-parity` and screenless test benchs

- `npc-day-parity` (`NEWWORLD.ZEN`, 24  headless lockstep, empty host `.bench/npc-day-parity-20261201-182757` against the base `main` `.bench/npc-day-parity-20261201-164107`):
  - **Bypass parity:** `npc-day.csv` (`304 317` ) `npc-day-events.csv` (`12 264` events) **100% byte-byte** (`cmp` 0 differences) `world_ticks = 178 759`, `npc_full_ticks = 14 646 881`, `npc_simplified_ticks = 47 196 790`, `activity_events` identically.
  - **`wall_s`:** `255.71 -> 245.02 с` (**`-10.69 с`**, **`-4.18%`**; accumulation PR #1939: `557.53 -> 245.02 с`, **×2.28**).
  - **`other_wall`:** `172.87 -> 163.70 с` (**`-9.17 с`**, **`-5.31%`**).
  - **`full_tot`:** `42.53 -> 42.08 с` (`-1.06%`), **`simp_tot`:** `40.31 -> 39.24 с` (`-2.64%`).
- `society-walk-handoff` (`dev-ubuntu`, `# @headless`): `8 с`, `Worst events: none`.
- `far-fight` (`dev-ubuntu`, `# @headless`): `7 с`, `Worst events: none`.
