# Study: `implGoTo`, `FarGraph` walking and preamble `Npc::tick`

Date: 2026-12-01<br>
Branch: `perf/far-goto-hotspots`<br>
Comparison base: `main` (`7130b4184`, after PR #1939)

## 1. Profile and microsecond breakdown (`city`, `tower`, `city_scale`)

On `city_scale` (`2 553` NPC, `npcscale 1500`) `npc_simplified_tick` holds close to `~5.3 мс` (vs `~0.86 мс` in `city` and `~0.67 мс` in `tower`). Microsecond probes on the steady window (`50 000` `Simplified`-ticks) gave an accurate picture of all three scenes:

### 1.1. Classes of tics (`50 000` steady-tics `Simplified`)

| Scenario | `FarFallback` (`FB`) | `FarGraph` walk (`GW`) | `FarGraph` peace (`GS`) | `FarCombat` / monster (`CB`) |
|---|---|---|---|---|
| `city` | 0 | `486` (`1.7 мс`) | `17 615` (`pre 20.4 + mv 3.2 + ai 2.3 = 25.9 мс`) | `31 756` (`76.2 мс`) |
| `tower` | 0 | `677` (`2.1 мс`) | `22 561` (`pre 30.2 + mv 3.5 + ai 4.9 = 38.6 мс`) | `26 572` (`67.9 мс`) |
| `city_scale` | **`18 421`** (`pre 18.9 + goto 118.8 = 137.7 мс`, **66%**) | **`15 825`** (`pre 20.7 + goto 20.1 = 40.8 мс`, **20%**) | `5 837` (`pre 6.7 + mv 0.7 + ai 0.7 = 8.1 мс`) | `9 917` (`19.4 мс`) |

### 1.2. Why in the world `city_scale` 567 `FarFallback`-NPC and what it takes `MoveAlgo::implTick()`

- `npcscale 1500` (`testbench_npc_scale.cpp`) puts citizens with a random spread of `±10 м` around vapour points (`spread = 2000 см`) and lowers the beam from above - 567 NPC are on rocks / roofs / cliffs and on `tick = 167` naturally go into the sky `npc_graph_fallback_ground` (`393` — `no continuous ground support`, `174` — `different floor`). V 24h `npc-day-parity` ot `city`/`tower` slack-back **0**.
- The `npc_movement.cpp:208` contract states that the native body has the action until arrival/cancellation – this contract is not broken.
-  `MoveAlgo::implTick()` (`20 000` steady `FarFallback`): `pre = 4.5 мс`, `tryMove = 30.3–43.5 мс`, `dropRay = 12.3–25.9 мс`, `waterRay = 4.1–12.0 мс`, `slide/air/onMoveFailed` (~39% calls - `3 444` air + `3 486` slide + `811` fail - cause `npc.setPosition(pos0)` + `onMoveFailed()`), `stepup = 0.9–2.6 мс`. And yet `MoveAlgo::implTick()` twice `useCharacterVirtual()` on each tick (line 284 inside `characterVirtualReady()`)and also re-invoking `normalRay(pos)` immediately `dropRay(pos)`.

### 1.3.  `FarGraph` Walking (`implSimpleGoTo` + `advanceSimpleEdge`, `27 248` calls in `city_scale`)

- **`implSetPosition(WayHeights::advanceEdge(...), true)` — `11.6–21.9 мс` (45–55%)**:  `noteNpcCellChange` (`1.15 мс`) + `setTextureOwner` (`0.43 мс`) + `physic.setPosition` (`0.72 мс`) occupy `2.30 мс`, the rest is the construction of two `std::optional<Ragdoll::State>` on the stack `wakeSociety()`, `displacement.length()` (`sqrt`), `resetCharacterVisualHeight()`, `mvAlgo.resetCharacterVirtual()` and `noteNpcCellChange()` with `npcCellMembers` search before checking `npcCellChangePending`.
- **`implTurnTo()` / `rotateTo()` — `7.9–9.8 мс` (30–40%)**: at each step in a straight line, it re-calls `usesSimplifiedMovement()`, `nativeBodyAction()`, `setAnimRotate(0)` and `setDirection(target)` (which, even at `angle == rotation`, exposes `durtyTranform |= TR_Rot` and pulls `physic.setRotation(angle)`).
- **`setAnim(Move)` — `3.0–3.7 мс`**, **`simplifiedMoveSpeed()` — `2.2–2.6 мс`**, **`usesSimplifiedMovement() && !nativeBodyAction()` — `2.2 мс`**.
- **`stepSocietyWalk()` (`29 606` call-in `city_scale`)**: it is still definitely causing `tickMeleeParry()`, `tickMeleePosture()`, `tickPeeStream()`, `updateBlink()`, `attention.tick()`, `archAi.tick()`though `societyWalkReady()` I checked it out `AiFar2` and `NoWeapon`.

### 1.4. Preamble breakdown of `Npc::tick()` (`50 000` steady, `city` / `city_scale`)

| Zone | `city` | `city_scale` | Reason for the extra work |
|---|---:|---:|---|
| `tickAnimationTags` + `tickPeeStream` | `8.55 мс` | `10.24 мс` | `tickPeeStream` guardless |
| `tickMeleeStamina` | `5.08 мс` | `7.29 мс` | causes `hasState(BS_PARADE)` (bypassing layers of pose!) and `MeleeStamina::recover` even when fully enduranced |
| `updateMouth/Gestures/Blink` | `6.11 мс` | `7.18 мс` | `updateBlink` it is called intermodule for all `AiFar`/`AiFar2` and monsters, although the inside immediately comes out with a different `processPolicy() > AiNormal` |
| `updateQuiver` + `updateSimpleMovement` | `7.14 мс` | `7.04 мс` | `hasNativeCombatActivity()` makes 9 line comparisons on each call (4–5 times/ticks with `worldobjects_npctick.cpp`); `mvAlgo.takeRagdollControl()` ticking `physic.resetVirtual()` |
| `attention.tick` (`visual.hasGaze`) | `5.06 мс` | `6.88 мс` | every tick is called for everyone `AiFar2` (>60  >> `NearHero = 25 м`) and between 250-MS checks `nextCheckTime()` |
| `archAi.tick` | `0.99 мс` | `0.99 мс` | evoke `archAi.idle()` |
| `tail` (`tickPhysicsInvestigation`, `tickActivityDeadline`, ...) | `3.87 мс` | `3.93 мс` | intermodular calls in `physicsInvestigationUntil == 0` and `activityEvents.activity == nullptr` |

## 2. How to make (100% byte parity, only the `rpg` layer, without editing the titles)

1. **Preamble `Npc::tick()` and `stepSocietyWalk()` (`npc.cpp`, `npc_melee_moves.cpp`, `npc_societywalk.cpp`)**:
   - `Npc::tickMeleeStamina()`: fast output with full endurance (`initialized && !exhausted && current == max` → only `lastUpdate = now`, without `hasState(BS_PARADE)`!) and without unnecessary zeroing at full endurance `!hasStamina()`.
   - `Attention`: for `AiFar2` (>60 m >> `NearHero = 25 м`) pass-through `visual.hasGaze()` and `attention.tick()` (c `clear()` with `target() != nullptr`);  `AiNormal`/`AiFar` `owner.tickCount() >= attention.nextCheckTime()` test to `visual.hasGaze()`.
   - Quick guards before `visual.updateMouth`/`updateGestures`/`updateBlink` (`aiPolicy <= AiNormal || speechLeft() != 0 || visual.needsFarFaceTick(*this, owner.tickCount())`), `tickPeeStream` (`if(peeStream)`), `archAi.tick` (`if(!archAi.idle())`), `tickPhysicsInvestigation` (`if(physicsInvestigationUntil != 0)`), `tickActivityDeadline` (`if(activityEvents.activity != nullptr)`).
   - The same exact guards in `Npc::stepSocietyWalk()`.
   -  `WorldObjects::planWalkInterval()` (`worldobjects_societywalk.cpp`): Remove the artificial duration limit  `attention.nextCheckTime()` (250 ms) for `AiFar2` (>60 m >> `NearHero = 25 м`, because the entire interval is already checked on `outsideHeroRange`)so that the walking intervals do not break every 250 ms and remain active when skipping `attention.tick()`.
2. **Quick `usesSimplifiedMovement` checks and `worldobjects_npctick.cpp` (`npc_movement.cpp`, `worldobjects_npctick.cpp`, `movealgo.cpp`)**:
   - Single-byte cutoff of `aiState.hint` in `hasNativeCombatActivity()` (`state.size() >= 7`, `switch(state[3])` on `A/F/M/W` and `state[6] != 'R'` for `ZS_MM_RTN_*`).
   -  `worldobjects_npctick.cpp` profiling short circuit `usesSimplifiedMovement()` over already calculated `nativeCombat || nativeMobsi || graphFallback`.
   -  `MoveAlgo::takeRagdollControl()`: Quick exit when it is already `flags == Run && !virtualMovementActive && fallCount == 0 && fallSpeed == 0 && virtualJumpVelocity == 0 && virtualGroundVelocity == 0`.
   - V `MoveAlgo::implTick()`: Remove the duplicate call `useCharacterVirtual()` (called and in `implTick`inside `characterVirtualReady()`) and reuse `cache.n` immediately `dropRay(pos, gValid)`.
3. **Acceleration of `FarGraph` walking and `implSetPosition` (`npc_movement.cpp`, `npc_motion.cpp`, `worldobjects_walk.cpp`)**:
   - `Npc::setDirection(float rotation)`: early `if(!walkInterval && angle == rotation) return;`.
   - `Npc::advanceSimpleEdge()`: built-in simplified rotation (both calling paths have already tested `usesSimplifiedMovement() && !nativeBodyAction()`), without rechecking and without `setDirection()` when the angle matches.
   - `Npc::implSetPosition()`: `quadLength()` instead of `length()`, take `std::optional<Ragdoll::State>` inside `if(ragdoll || ragdollDormant)`, online guards before `wakeSociety()`, `resetCharacterVisualHeight()`, `mvAlgo.resetCharacterVirtual()`.
   - `WorldObjects::noteNpcCellChange()`: check out `npc.npcCellChangePending` inside `npcCellChangeLock` before-search `npcCellMembers`.

## 3. Acceptance procedure

- The `platform` layer is not affected (`scripts/engine_layers.py` = 2, `scripts/debt.py` = is clean).
- Mac `day30`: 100% byte-in-byte (`cmp`) vs `main`.
- `dev-ubuntu` 24 `npc-day-parity`: 100% byte-byte (`304 317` rows, `12 264` events, 0 differences).
- Ryzen `society-walk-handoff` and `far-fight`: `Worst events: none`.
- Decrease in `npc_simplified_tick`, `npc_full_tick` and `world_logic` on Mac paired A/B (`city`, `tower`, `city_scale`) and 24h `npc-day-cost.csv` (`dev-ubuntu`).

## 4. Measurement results

### 4.1. Parity and regression

- **Mac `day30`**: `cmp` — **0 difference**  `npc-day.csv` and `npc-day-events.csv` vs `main`.
- **`dev-ubuntu` 24h `npc-day-parity`** (`.bench/npc-day-parity-20261201-115246`  `main` `7130b4184` `.bench/npc-day-parity-20261201-103502`, `178 760` steps of the world `14 646 881` full-tics, `47 214 890` simplified-tics):
  - `npc-day.csv`: **100% byte-byte** (`304 317` data strings, 0 differences);
  - `npc-day-events.csv`: **100% byte-byte** (`12 264` events, 0 differences).
- **Ryzen `society-walk-handoff`** (9 s): `Worst events: none`.
- **Ryzen `far-fight`** (9 s): `Worst events: none`.
- **Guards**: `scripts/engine_layers.py` — `2` irregularities (without growth, the `platform` layer is not affected); `scripts/debt.py check --base origin/main` — purely;  `gothic-body-runner`, `engine-platform-link`, `engine-rpg-link` — 0 errors.

### 4.2. 24 `dev-ubuntu` (`npc-day-cost.csv`, 178 760 steps of the world)

| Metric | `main` (`7130b4184`, after PR #1939) | Branch | Δ |
|---|---:|---:|---:|
| Full time 24h (`wall_s`) | `398.21 с` | `277.73 с` | **−30.3%** |
| Amount of `simplified_tick_ms` (47.21 million tics) | `75.54 с` (`1.600 мкс/тик`) | `45.58 с` (`0.966 мкс/тик`) | **−39.7%** |
| Median 5-min bucket `simplified_tick_ms` | `216.63 мс` | `159.24 мс` | **−26.5%** |
| Amount of `full_tick_ms` (14.65 million tics) | `66.52 с` (`4.542 мкс/тик`) | `46.86 с` (`3.199 мкс/тик`) | **−29.6%** |
|  `simp / full` (normalization by host background) | `1.136` | `0.973` | **−14.3%** |

### 4.3. Mac couple-to-couple A/B `FrameProfile` (2  181 steady frame = 362 frame)

| Scenario | `npc_simplified_tick` | `npc_full_tick` | `world_logic` | Note |
|---|---:|---:|---:|---|
| `city_scale` (2 553 NPC, frame-pool 362) | `5611.4 → 5139.2 мкс` (**−8.4%** med / **−8.2%** p25) | `1518.1 → 1389.0 мкс` (**−8.5%** med / **−7.1%** p25) | `7973.8 → 7358.0 мкс` (**−7.7%** med / **−7.3%** p25) | `cloth_ns` −1.8%; `society_walk_slots_skipped`: `57 318 → 61 095` (+6.6%), `society_walk_steps`: `29 606 → 25 827` (−12.8%) |
| `city` (1 053 NPC,  1 net pass/pool p10) | `758.1 → 649.4 мкс` (**−14.3%** / pool p10 **−10.0%**) | `594.1 → 525.5 мкс` (**−11.5%** / pool p10 **−8.6%**) | `1579.6 → 1355.1 мкс` (**−14.2%** / pool p10 **−8.0%**) | `cloth_ns` −1.8% passway 1 |
| `tower` (1 053 NPC, clear-pass 1) | `591.2 → 524.5 мкс` (**−11.3%** med / **−9.2%** p25) | `338.2 → 302.0 мкс` (**−10.7%**) | `1101.3 → 987.2 мкс` (**−10.4%**) | passway 2 background-leap Mac (+51% on `cloth_ns`) |
