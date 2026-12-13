# Study: Hot spots `npc_full_tick` (`MoveAlgo`, `waterRay`, `tickAnimationTags`, `enableCharacterItems`, `updateNpcCell`)

Date: 2026-12-01<br>
Branch: `perf/full-tick-hotspots`<br>
Comparison base: `main` (`ce8c5f21d`, after PR #1942)

## 1. Profile and microsecond breakdown `npc_full_tick`

After PR #1939 and #1942 in 24h `npc-day-parity` on `dev-ubuntu` total CPU `npc_full_tick` (`46.86 с`, `3.199 мкс/тик`) is larger than `npc_simplified_tick` (`45.58 с`, `0.966 мкс/тик`),? `city` `npc_full_tick` borrower `~599 мкс` (`37%` everything `world_logic`).

Microsecond profile of `Full` tier on `day30` (`200 000` ticks `745 мс`) and detailed breakdown of `MoveAlgo::implTick` (`700 000` calls) + `Npc::tickAnimationTags` (`200 000` calls):

| Zone | Share/time on `day30` | Reason |
|---|---:|---|
| `MoveAlgo::implTick` `smallDp` (`< 2 см`) | `546 984 / 600 000` (**91.2%**), `try 445 мс` + `post 101 мс` + `pre 236 мс` | Standing NPC with fine `< 2 см` root-sway misses `dp == 0` 's fast track and twice per tick the `tryMove` → `MC_Skip` → `setViewPosition` (`wakeSociety` + `noteNpcCellChange` + `setTextureOwner`), plus extra `resetVirtual()` and `sin`/`cos` in `animMoveSpeed`  `dp == 0`. |
| `DynamicWorld::implWaterRay` (`waterRay`) | `69 044` flounder, **`121 мс`** (`1.75 мкс/луч`) | At each step, a Jolt ray is called up over the `C_Water` layer, although the `90%+` area of the world has no water over the surface XZ/Y. |
| `Npc::tickAnimationTags` | **`131 мс`** (`sh 18 + ev 26 + lay 11 + fx 15 + tail 60`) | Every tick is constructed `Animation::EvCount` two-way `std::vector`,name `processLayers`/`setNpcEffect`,? `Pose::processEvents` return `hasEvents > 0` instead of the fact of the event, dragging into the `implSetFightMode`/`tickTimedEvt`. |
| `MoveAlgo::tickCharacterVirtual` → `detectItem` | `74 мс`  `14 000` calls | `BaseSpaceIndex::find` bypasses the `dynamic` list and allocates `std::vector<Item*>` even when the index of items and position is unchanged `origin`. |
| `WorldObjects::updateNpcCell` | `npc_policy_ns`: `50 мкс` (`city`), `383 мкс` (`city_scale`) | Calculates `step.length()` (`sqrt`), causes `societyPoseDebts.erase` and `npcCells.at` even without changing the 64 m chank and without posture. |

> [!NOTE]
> Initially, the fast standing path inside `CollisionWorld::VirtualCharacter::move()` was also tested, but the diagnosis showed that the requirement of accurate `result.velocity == 0` sifted out 95% standing tics (giving `<1%` hits) a the weakening of this requirement violates the by-byte parity of `day30` (`PC_HERO` on the slope under the impacts of `YGIANT_RAT` shifts to 1.9 cm due to microslips). This path was rejected and completely drained; layer `platform` it is only mathematically accurate 2D-net `WaterGrid` and `Pose::processEvents`.

## 2. How to do it (100% parity)

1. **Extended `MC_Skip` + Cache Path to `MoveAlgo::implTick()` and Preamble (`common/game/movealgo.*`, `common/world/objects/npc_motion.cpp`, Layer `rpg`)**:
   -  `MoveAlgo::implTick()` for `state == Run && !dead && !virtualEnabled && !liftOff` without trace and deferred body  `pos1 = pos0 + dp` vs. `physPos` at the exact `skipEps = 2.f` (`isNpcMoveSkipped`),  `pos1` hits both `cache`/`cacheW` caches on dry ground (`!std::isfinite(cacheW.wdepth)`), no drop/slip and `|ground - physPos.y| < skipEps`. Coincidence: One `npc.setViewPosition(finalPos)` call instead of two `tryMove` + `dropRay` + `waterRay` + `testSlide`.
   -  `MoveAlgo::virtualBodyOwned` flag: Call `npc.physic.resetVirtual()` only when `VirtualCharacter` is actually created.
   -  `MoveAlgo::animMoveSpeed(dt)` early output at `dp == {0,0,0}` (without `std::sin`/`std::cos` in Q `applyRotation`).
   -  `Npc::setViewPosition()` only calls `wakeSociety()` if at least one sleep/retention flag is displayed.
2. **Precise 2D XZnet `WaterGrid` for `DynamicWorld::implWaterRay()` (`common/physics/dynamicworld.cpp`layer `platform`)**:
   -  `DynamicWorld::WorldBodies` once when the world is loaded, a 2D grid is built cell `8 м × 8 м` (`maxY` triangle-wise `statics->water` stocky `+5 см` by X/Z/Y).
   - V `implWaterRay()` at vertical beam (`from.x == to.x && from.z == to.z`) and an empty cell / `maxY < min(sFrom.y, to.y)` - Instant return `{-inf, false}` for ~3 sn instead Jolt `rayCast`.
3. **Quick `Npc::tickAnimationTags()` Guardians and Accurate Return `Pose::processEvents()` (`common/graphics/mesh/animation.h`, `pose.*`, `common/graphics/mdlvisual.h`, `common/world/objects/npc.cpp`)**:
   - `Animation::EvCount::any()`, `Pose::hasAnimEvents()`, `Pose::hasAnimTransitions()`, `MdlVisual::npcEffectUnchanged()`.
   - `Pose::processEvents()` returns `ev.any()` instead of `hasEvents > 0`.
   - `Npc::tickAnimationTags()` it does not create `EvCount` and does not call `MdlVisual::processEvents` in `hasEvents == 0`, o omits `processLayers` at `hasTransitions == 0` and `setNpcEffect` at constant `effect`/`GHOST`.
4. **Activation cache of static objects in `MoveAlgo::tickCharacterVirtual()` (`spaceindex.*`, `worldobjects.*`, `world.*`, `movealgo.*`, layer `rpg`)**:
   - `BaseSpaceIndex::version()`  `BaseSpaceIndex::findStatic()` (without circumventing `dynamic`), `{itemEnableVersion, itemEnableSkipPlaced, itemEnableOrigin}` cache on `MoveAlgo`, reusable `WorldObjects::characterItemsScratch` buffer without heap allocations.
5. **`WorldObjects::updateNpcCell()` (`common/world/worldobjects_walk.cpp`, layer `rpg`)**:
   - `step.quadLength() < 300.f*300.f` instead `step.length() < 300.f`;  `societyPoseDebts.erase` and `npcCells.at` skip while maintaining 64 m chank and no delayed posture.

## 3. Acceptance procedure

- The `platform` (`common/physics/dynamicworld.cpp`, `common/graphics/mesh/{animation.h,pose.*}`): `gothic-physics-contract`, `gothic-ragdoll-contract --water` and **`scripts/island.sh`** on Ryzen.
- Guardians: `scripts/engine_layers.py` = 2, `scripts/debt.py check --base origin/main` - clean.
- Mac `day30`: 100% byte-in-byte (`cmp`) vs `main`.
- `dev-ubuntu` 24 `npc-day-parity`: 100% byte-byte (`304 317` rows, `12 264` events, 0 differences) + acceleration in `npc-day-cost.csv`.
- `# @headless` `society-walk-handoff` and `far-fight` on `dev-ubuntu`: `Worst events: none`.
- Decrease by Mac pair-piece A/B `FrameProfile` (`city`, `tower`, `city_scale`) with the exact match of all non-temporal meters.

## 4. Measurement results

### 4.1. `dev-ubuntu` 24 `npc-day-parity` (100% byte-byte `cmp` 0 Differences, `304 317` Strings, `12 264` Events)

| Metric | `main` (`ce8c5f21d`) | Branch (`perf/full-tick-hotspots`) | Change of change |
|---|---:|---:|---:|
| **`wall_s`** | `277.73 с` | **`255.71 с`** | **`−22.02 с` (−7.93%)** |
| **`full_tick_ms` sum** (`14 646 881` tics) | `46.86 с` (`3.199 мкс/тик`) | **`42.53 с` (`2.904 мкс/тик`)** | **`−4.33 с` (−9.24%)** |
| **`simplified_tick_ms` sum** (`47 196 790` tics) | `45.58 с` (`0.966 мкс/тик`) | **`40.31 с` (`0.854 мкс/тик`)** | **`−5.27 с` (−11.58%)** |
| **Other wall time (`other_wall`)** | `185.29 с` | **`172.87 с`** | **`−12.42 с` (−6.70%)** |

*(Together with PR #1939 and #1942: 24h `npc-day-parity` speed up `557.53 с` up to `255.71 с`, **×2.18**.)*

### 4.2. Mac paired alternating A/B `FrameProfile` (2 pass × 120 steady frames, all timeless counters matched 100%)

| Scenario | Metric | `main` (med / p10) | Branch (med / p10) | Delta (med / p10) |
|---|---|---:|---:|---:|
| `city` | `npc_full_tick_ns` | `598.9 / 516.6 мкс` | **`577.1 / 485.4 мкс`** | **`−3.6% / −6.0%`** |
| `city` | `npc_simplified_tick_ns` | `782.9 / 665.4 мкс` | **`772.7 / 646.3 мкс`** | **`−1.3% / −2.9%`** |
| `city` | `world_logic_ns` | `1620.9 / 1398.9 мкс` | **`1573.8 / 1352.3 мкс`** | **`−2.9% / −3.3%`** |
| `city` | `npc_policy_ns` | `49.9 / 42.8 мкс` | **`37.8 / 30.9 мкс`** | **`−24.2% / −27.8%`** |
| `tower` | `npc_policy_ns` | `40.9 / 32.4 мкс` | **`37.2 / 28.0 мкс`** | **`−9.2% / −13.4%`** |
| `city_scale` | `npc_full_tick_ns` | `1479.7 / 1221.6 мкс` | **`1364.7 / 1191.6 мкс`** | **`−7.8% / −2.5%`** |
| `city_scale` | `npc_simplified_tick_ns` | `5630.1 / 4784.0 мкс` | **`5326.0 / 4808.1 мкс`** | **`−5.4% / +0.5%`** |
| `city_scale` | `world_logic_ns` | `7971.2 / 6595.6 мкс` | **`7464.2 / 6604.8 мкс`** | **`−6.4% / +0.1%`** |
| `city_scale` | `npc_policy_ns` | `382.5 / 316.7 мкс` | **`327.0 / 274.2 мкс`** | **`−14.5% / −13.4%`** |

### 4.3. Contracts, island and test benchs

- `gothic-physics-contract`: **passed**
- `gothic-ragdoll-contract --water`: **passed**
- Ryzen `scripts/island.sh`: **passed** (`program_exit=0`, `assertions=835`, `failures=[]`, `forbidden_paths=[]`)
- `scripts/engine_layers.py`: `2` (no new violations,) `scripts/debt.py check --base origin/main`: pure
- Mac `day30`: **100% byte-byte** (`full_tot −3.92%`, `simp_tot −1.66%`)
- `dev-ubuntu` `society-walk-handoff` (`6 с`) and `far-fight` (`7 с`): **`Worst events: none`**
