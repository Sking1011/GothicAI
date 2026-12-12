# Profiling and optimization of `MoveAlgo::implTick`, `Npc::tick` and tails `world_logic`

Date: 2026-12-02<br>
Basic committ: `191fd1b4a` (after PR #1978, `parallel_animation_ns`).

## 1. Basic picture (standard with numbers)

After `parallel_animation_ns` Optimization, the Main Consistent Bottleneck the main stream was `world_logic` (`45.5%` in `day30`, `58.6%` in `city`, `54.9%` in `city_scale`):

| Scenario (Mac, `191fd1b4a`) | `world_logic` (mean / med) | `npc_simplified_tick` | `npc_full_tick` | `npc_perception` | `parallel_animation` |
|---|---:|---:|---:|---:|---:|
| `day30` (`n=3726`) | `1005.7 / 714.4 µs` | `466.7 / 335.2 µs` | `366.3 / 270.9 µs` | `58.4 / 0.2 µs` | `468.5 / 367.8 µs` |
| `city` (`n=241`) | `6964.9 / 3604.5 µs` | `2957.7 / 1229.2 µs` | `2796.6 / 1125.6 µs` | `775.9 / 1.0 µs` | `2884.6 / 1567.8 µs` |
| `city_scale` (`n=241`) | `14947.3 / 8955.5 µs` | `9384.2 / 6270.7 µs` | `3306.8 / 1878.2 µs` | `785.3 / 1.2 µs` | `5941.5 / 3261.3 µs` |

On the 24-hour screenless run of `npc-day-parity` on the `dev-ubuntu` (`.bench/npc-day-parity-20261202-103356`):
- `wall_s = 201.42 s` (`1.127 ms/frame`), `full = 38.57 s`, `simp = 31.41 s`, `other = 131.44 s`;
- reference hashes: `npc-day.csv` = `b33fe7f9dc15f308`, `npc-day-events.csv` = `be8cefbe4093e9b7`.

###  `sample` data on `city` and `city_scale`
- **`city`** (`252` sample in `World::tick`, `230` in `WorldObjects::tickNpcs`):
  - `Npc::tick`: `171` (`MoveAlgo::implTick`: `90`, `tickAnimationTags`: `11` — among `7/11` gone `World::tickCount()` virtually `GameHost::sessionTickCount`!).
  - `WorldObjects::tryFarIdle`: `44` (`19%`  `tickNpcs`!) – visible with the `AiFar2` NPC camera in the city every time a new tick they run `trySocietyEarlyTick` / `currentRoutine` / `societyRoutineBlocker` / `monsterRoutineWindowEnd` and only at the end are they eliminated from the system `societyVisibilityBlocker` (`camera_visible`).
- **`city_scale`** (`976` samples in `World::tick`, `933` in `WorldObjects::tickNpcs`):
  - `Npc::tick`: `741` (`MoveAlgo::implTick`: `508`, among `implTryMove`: `275`, `testSideMove`: `70`, `implMoveVirtual`: `49`).
  -  out-of-line hotters `Npc` (`~150` self samples): `GameScript::isDead` (`40`), `Npc::isMeleeStunned` (`33`), `Npc::usesSimplifiedMovement` (`32`), `Npc::position` (`27`), `MdlVisual::hasGaze` (`25`), `Npc::tickMeleeStamina` (`15`).
  - `WorldObjects::tryFarIdle`: `47`; `WorldObjects::prepareSocietyWalk`: `39` (double `bodyBounds` + `position()` calculation for each stepping NPC when changing the camera).

## 2. How it's solved and the traps

1. **Virtual call `World::tickCount()`** is called `10–15` times by NPC per tick (in `tick`, `tickAnimationTags`, `tickMeleeStamina`, `tickRoutine`, `isMeleeStunned`, `MoveAlgo`). `GameSession::ticks` —  `uint64_t` field, stable throughout life `GameSession`.
   - *Trap:* you cannot break the (`scripts/engine_layers.py`) layers and include `gamesession.h` from the `world.h`. Through `GameHost::sessionTickCountPtr(GameSession&)` `World` receives `const uint64_t*` once in a constructor a `World::tickCount()` remains `override` and is reduced to one pointer name (from fallback to `sessionTickCount` at `nullptr`).
2. **`DynamicWorld::NpcItem::implTryMove` and `clipNpc`**  `implSetPosition(pos)` (meaning `cells->move(activeSlot, x, z)`) is called on every test substep, even in `testMove`, `testSideMove` (14 angles × stepping, then rollback to `start`) and in cycle `clipNpc`.
   - *Code check:* `NpcBodyList::hasCollision` reads `n.pos` directly and skips `&a == &b`, native `obj` slot in `cells` for collisions is not used. So inside `implTryMove`, `testMove`, `testSideMove` and `clipNpc`, it is enough to update `obj->setPosition(pos)`,? `cells->move` call out `tryMove` with `MC_OK` (`MC_Partial` already `setPosition(out.partial)`).
   - *`testSideMove` (`stopOnFirstHit`):* `testSideMove` it emits `CollisionTest trial` and only checks it `code == MC_OK`. After the first step (`secondPass || i > 1`) and in the `i == 2 && blockedStep` test: if `npcList->hasCollision` has already given `npcCol > skipNpc`,  `MC_Fail` can be instantly returned without Jolt `world->hasCollision` over the landscape;  `skipLnd == true`: not to cause `world->hasCollision` at all (`worldEmpty = true`) because `(!out.landCol || skipLnd)` ignores it.
   - *`clipNpc`:* at `target == initial` (cost CV NPC and cases when Jolt returned `initial`) `delta == 0`, `count == 1`, `depth == obstacle.depth`, `depth > obstacle.depth + 0.01f` is always false – instant `if(target == initial) return initial;` early output and reused `clipObstacles` buffer `NpcBodyList`.
   - *`MoveAlgo::onMoveFailed`:*  `14` table of precomputed `(sin, cos)` pairs for `±5°..±35°` angles (initiated by the same `std::sin`/`std::cos`).
3. **Cash of guild parameters in `MoveAlgo`:** `slideAngle()`, `slideAngle2()`, `maxSlope = acos(clamp(slideAngle(),0,1))`, `stepHeight()`, `waterDepthKnee()`, `waterDepthChest()`, `falldownHeight()`, `canFlyOverWater()` now they are recalculating `sin`/`acos` and walking on a virtual `rules().guildVal()` each tick. Cache by `cachedGuild` (`GuildRecord` read only).
4. **Online hot getters `Npc` and fast tracks to `Npc::tick`:**
   - *The trap with `isDead`/`isUnconscious`/`isAttack`/`isTalk`:*  `GameScript` is dependent on `aiState.funcIni` only, and `ModGameRules` — `isDead`  `ATR_HITPOINTS <= 0`! So we introduce `virtual bool GameRules::usesAiStateStatus() const { return false; }` (`true` in `GameScript`), save `useAiStateStatusCache` to `Npc` and update the 4 bit (`stateDead`, `stateUnconscious`, `stateTalk`, `stateAttack`) in `refreshAiStateFlags()` with each change `aiState.funcIni` (`startState`, `finishState`, `loadAiState`).  `ModGameRules` remains a precise challenge `owner.rules()`.
   - `isMeleeStunned()`: inline  `if(meleeStunUntil == 0) return false;` testing `npc.h`.
   - `usesSimplifiedMovement()`: inline slip-up `if(simTierValue != NpcSimTier::Simplified || simpleMovement.nativeFallback || aiPolicy == NpcProcessPolicy::Player) return false;`.
   - `position()`: inline `return walkInterval ? walkInterval->read().position : Vec3(x,y,z);`.
   - `Gaze::isEnabled()`, `Pose::headRotation()`, `MdlVisual::hasGaze()`/`headRotation()`: inline +  `implHeadBack(dt)` is only called when `visual.headRotation() != Vec2()`.
   - `tickMeleeStamina()`:  `(cachedStrength, cachedMax)` cache in `MeleeStamina::State` for quick exit with full endurance.
5. **`WorldObjects::tryFarIdle` and `AiState::HintKind`:**
   - `tryFarIdle`  `tickNpcs` is called where `farIdleActive` has already been tested; add cheap early gates (not started state /empty queues/ `externalCtrl` / `isDead` /wait timers).
   - Camera visibility cache: when you fail `societyVisibilityBlocker == "camera_visible"` memorize `(farIdleVisibleGen, farIdleVisiblePos, farIdleVisibleBounds)` on `Npc` (`boundsVersion` incremental `MdlVisual::refreshBounds()`). Until `farIdle->viewGeneration`, NPC and `boundsVersion`, `tryFarIdle` is beyond 3 comparison without causing any comparison `trySocietyEarlyTick` / `currentRoutine` / `monsterRoutineWindowEnd` / `visible()`.
   - In `AiState::setHint`, we once calculate `HintKind` (7 monster states + 4 native idle states) removing repeated line comparisons in `tryFarMonsterSleep` and `tryFarNativeIdle`.
6. **`WorldObjects::prepareSocietyWalk`:**  `changed` counts `bodyBounds(npc, lo, hi)` and `npc.position()` once instead of twice (previously `societyWalkOutsideInterest` counts them repeatedly).

## 3. Implementation plan

1. `World::tickCount()` inline pointer (`gamehost.h`, `gothic.h`, `gothichost.cpp`, `gamesession.h`, `world.h`, `world.cpp`).
2. `DynamicWorld::NpcItem` (`dynamicworld.h`, `dynamicworld_internal.h`, `dynamicworld_npc.cpp`, `dynamicworld.cpp`) + angle-table `MoveAlgo::onMoveFailed` (`movealgo.cpp`).
3. Cash guilds in `MoveAlgo` (`movealgo.h`, `movealgo.cpp`).
4. Online hot getters `Npc` / `MdlVisual` / `Pose` / `Gaze` and the fast way `tickMeleeStamina` (`gamerules.h`, `gamescript.h`, `npc.h`, `npc.cpp`, `npc_routine.cpp`, `npc_save.cpp`, `npc_melee_moves.cpp`, `npc_movement.cpp`, `meleestamina.h`, `gaze.h`, `gaze.cpp`, `pose.h`, `pose.cpp`, `mdlvisual.h`, `mdlvisual.cpp`).
5. `WorldObjects::tryFarIdle` + `AiState::HintKind` + cache `camera_visible` (`worldobjects.h`, `worldobjects_faridle.cpp`, `worldobjects_npctick.cpp`, `world.h`, `npc.h`, `npc.cpp`, `npc_routine.cpp`).
6. `WorldObjects::prepareSocietyWalk` double-minded `bodyBounds` (`worldobjects_societywalk.cpp`).

## 4. Acceptance criteria

- **100% byte-matching:**
  - `day30` (Mac A/B): bytes identical to `npc-day.csv` and `npc-day-events.csv`; `0` non-timed differences in `FrameProfile` in all 4 scenarios (`day30`, `city`, `tower`, `city_scale`).
  - `npc-day-parity` (24h, `dev-ubuntu`): byte identical to `npc-day.csv` (`b33fe7f9dc15f308`) and `npc-day-events.csv` (`be8cefbe4093e9b7`), `0` non-timed discrepancies in `npc-day.json`.
- **Contracts and layer boundaries:**
  - `gothic-physics-contract`, `gothic-archery-contract`, `gothic-render-rig-test`, `engine-platform-link`, `engine-rpg-link`;
  - `scripts/engine_layers.py check --base origin/main` (`+0`), `scripts/debt.py check --base origin/main`, `scripts/check.py run`;
  - `scripts/island.sh`  Ryzen (required because the layer is affected `platform`: `dynamicworld*`, `gamehost.h`).
- **Measurable gains by CPU:**
  - Alternating 2-pass Mac A/B (`day30`, `city`, `tower`, `city_scale`): Decline `world_logic_ns` / `npc_simplified_tick_ns` / `npc_full_tick_ns`.
  - 24 `dev-ubuntu` `npc-day-parity`: `wall_s` decreases and `full`/`simp`/`other`.

## 5. Measurement results

### Alternating 2 pass Mac A/B (`191fd1b4a` → `perf/movealgo-npc-tick`)
In all 4 scenarios, `0` non-timed discrepancies in `FrameProfile` and `npc-scale-*.json`;  `day30` bytes matched `npc-day.csv` (`2ffbfc2987d0ec49`) and `npc-day-events.csv` (`05b2ec40e6a58e1d`).

| Scenario | `world_logic_ns` (med / sum) | `npc_simplified_tick_ns` (med / sum) | `npc_full_tick_ns` (med / sum) | `npc_perception_ns` (med / sum) | `parallel_animation_ns` (med / sum) |
|---|---:|---:|---:|---:|---:|
| `day30` (`3726` fr.) | `569.4 → 523.2 µs` (**-8.1%**) / `-7.4%` | `265.6 → 232.7 µs` (**-12.4%**) / `-11.2%` | `217.6 → 210.3 µs` (**-3.4%**) / `-2.4%` | `0.1 → 0.1 µs` (**-14.1%**) / `-4.5%` | `293.2 → 286.6 µs` (**-2.3%**) / `-2.3%` |
| `city` (`241` fr.) | `1752.5 → 1414.9 µs` (**-19.3%**) / `-17.9%` | `872.0 → 693.9 µs` (**-20.4%**) / `-18.2%` | `703.5 → 572.0 µs` (**-18.7%**) / `-17.4%` | `0.9 → 0.6 µs` (**-29.2%**) / `-20.2%` | `827.8 → 740.4 µs` (**-10.6%**) / `-8.3%` |
| `tower` (`241` fr.) | `1175.8 → 1021.6 µs` (**-13.1%**) / `-11.8%` | `672.0 → 561.5 µs` (**-16.4%**) / `-14.9%` | `382.5 → 347.4 µs` (**-9.2%**) / `-11.6%` | `0.3 → 0.2 µs` (**-21.3%**) / `-6.6%` | `525.6 → 459.5 µs` (**-12.6%**) / `-17.7%` |
| `city_scale` (`241` fr.) | `7776.4 → 6555.0 µs` (**-15.7%**) / `-14.7%` | `5332.9 → 4637.4 µs` (**-13.0%**) / `-15.3%` | `1652.6 → 1337.5 µs` (**-19.1%**) / `-19.0%` | `1.0 → 0.9 µs` (**-16.0%**) / `+1.0%` | `1972.7 → 1743.3 µs` (**-11.6%**) / `-29.1%` |

### 24 `npc-day-parity` on `dev-ubuntu` (178 759 ticks)
Comparison of `.bench/npc-day-parity-20261202-103356` (`191fd1b4a`) and `.bench/npc-day-parity-20261202-121323`:
- **Byte parity 100%:** `npc-day.csv` `b33fe7f9dc15f308` == `b33fe7f9dc15f308`, `npc-day-events.csv` `be8cefbe4093e9b7` == `be8cefbe4093e9b7`, `0` non-timed discrepancies in `npc-day.json`.
- **`wall_s`:** `201.42 s → 195.32 s` (**-6.10 s / -3.0%**, `1.127 → 1.093 ms/frame`).
- **`npc_simplified_tick`:** `31.41 s → 29.19 s` (**-2.22 s / -7.1%**).
- **`npc_full_tick`:** `38.57 s → 37.43 s` (**-1.14 s / -3.0%**).
- **`other`:** `131.44 s → 128.70 s` (**-2.75 s / -2.1%**).

### Contracts, layers and platform
- `gothic-physics-contract`, `gothic-archery-contract`, `gothic-render-rig-test` (`35 233` assertions), `engine-platform-link`, `engine-rpg-link`: **OK**.
- `scripts/engine_layers.py check --base origin/main`: **+0** (`2 → 2`  `0 → 0` VM, `3 → 3` of other people's definitions).
- `scripts/debt.py check --base origin/main`: **OK** (growthless).
- `scripts/check.py run`: **51 passed**.
- `scripts/island.sh` (Ryzen): **`passed: true`**, `835` assertions, `1489` traced paths, `forbidden_paths: []`, `failures: []`.
