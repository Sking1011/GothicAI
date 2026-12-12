# Optimization of hot spots `world_logic_ns` (`tryFarIdle`, `bounds`, `AiState`, `refreshNpcCells`, `tickPlacedItems`, `perception`)

Date: 2026-12-02
Base: `origin/main` (`0b25e19c9`, after PR #1964)
Branch: `perf/world-logic-hotspots`

## 1. Purpose and benchmark (with numbers)

After PR #1964 24-hourly run `npc-day-parity` on `dev-ubuntu` accelerated to **232.68 with** ( `1.30 ms`), the physical/animation tail has already been reduced by the main consumer CPU in `World::tick` became `world_logic_ns` (`WorldObjects::tick`).

Basic measurements `origin/main` (`0b25e19c9`, Mac headless lockstep, `FrameProfile`):
- `day30` (3726 staff): total med `1.65 ms`, `world_logic_ns` `3611.65 ms` (med `816.0 us`: `npc_simplified_tick_ns` `384.5 us`, `npc_full_tick_ns` `267.4 us`, `npc_perception_ns` `140.22 ms`, of which the frame 0 — `138.56 ms`).
- `city` (241 frame): total med `3.67–4.12 ms`, `world_logic_ns` med `1.74–1.99 ms`, `npc_perception_ns` `152.49 ms` (0 — `148.03 ms`, periodic peaks `461–581 us`).
- `tower` (241 frame): total med `2.47–2.77 ms`, `world_logic_ns` med `1.32–1.44 ms`, `npc_perception_ns` `159.02 ms` (frame 0 — `158.68 ms`).
- `city_scale` (241 frame, 2553 NPC): total med `12.07–12.49 ms`, `world_logic_ns` med `7.64 ms` (`npc_simplified_tick_ns` `5.12 ms`, `npc_full_tick_ns` `1.49 ms`, `npc_perception_ns` `173.09 ms`,  0 — `166.54 ms`, periodic peaks `705–829 us`).

Base 24h `npc-day-parity` on `dev-ubuntu` (`.bench/npc-day-parity-20261202-000350`):
- `wall_s = 232.68 s`, `full = 42.10 s`, `simp = 39.86 s`, `other = 150.72 s` (`other/(f+s) = 1.8387`).
-  CSV: `npc-day.csv` (304 317 strings) `npc-day-events.csv` (12 264).

## 2. Profiling of `WorldObjects::tick` (`sample` on Mac)

Po Po Po 4- second profiles `sample` (`day30`: 462 sample `WorldObjects::tick`; `city_scale`: 1029  `WorldObjects::tick`) samples are selected with 6 accurate (without changing semantics) hotspots:

1. **Recalculation of `MeshObjects::Mesh::bounds()` and `MdlVisual::bounds()`** — `day30`: ~38 samples (`tryFarIdle`, `AnimationLod::View::visible`, `updateNpcCell`), `city_scale`: ~37 samples (`tryFarIdle`, `updateNpcCell`, `societyWalkOutsideInterest`).
   - `VisualObjects::Item::bounds()` returns a static `staticMesh->bbox` / `animMesh->bbox` that does not change during life `Mesh`. However, `Mesh::bounds()` bypasses all the mixing and causes `Bounds::assign` with `std::sqrt`,? `MdlVisual::bounds()` reunite `view` and `head.view` with `std::sqrt`.
2. **Premature and double visibility checks `WorldObjects::tryFarIdle()`** — `day30`: 86/462 samples (`18.6%` from `WorldObjects::tick`,  42 in `bounds()` + `view->visible()`), `city_scale`: 38 samples.
   - `tryFarIdle`  `npc.bounds()` counts, `visCache` checks, and calls `farIdle->view->visible(npc)` before readiness checks NPC to sleep (~270 calls / frames for ~1.4 falling asleep / frame) and then `tryFarMonsterSleep` / `trySocietyEarlyTick(true)` / `tryFarNativeIdle` induces `owner.societyVisibilityBlocker(*this)`, which causes `farIdle->view->visible(npc)` again at the very (end before any mutations of the state).
3. ** `aiState.hint` (`strlen` + `std::toupper`), `Sequence::isAttackAnim()` and the order of checks in the `Npc::simplifiedBodyState()`** — `day30`: ~25 samples, `city_scale`: ~73 sample.
   - `aiState.hint` changes only in 2 places (`npc_routine.cpp:84`, `npc_save.cpp:375`), but `spellWhirling()` (`"ZS_WHIRLWIND"`, length 12 == `"ZS_SMALLTALK"`) and `spellFrozen()` (`"ZS_MAGICFREEZE"`,  14 == `"ZS_MM_RTN_ROAM"` length) races `strlen` + `std::toupper` cycle on each tick for hundreds of times NPC! Similarly, `hasNativeCombatActivity()` scans `aiState.hint` and causes `Sequence::isAttackAnim()` to run along a vector every time `data->events`.
   - `Npc::simplifiedBodyState()`  `!usesSimplifiedMovement()` is tested before `!simpleMovement.body`, though `updateSimpleMovement()` -> `implGoTo()` field `simpleMovement.body` always empty (`29` sample `city_scale`).
4. **Hash tables in `WorldObjects::refreshNpcCells()` / `updateNpcCell()`** — `day30`: 19 samples, `city_scale`: 46 samples.
   - Every shift NPC run up to 3 search `std::unordered_map`/`unordered_set` (`npcCellMembers.find`, `npcCells.at`, `societyPoseDebts.erase`) plus `AnimationLod::View::bodyBounds(npc)` (causing the `npc.bounds()`).
5. **Linear bypass of all `placedItems` in `WorldObjects::tickPlacedItems()` + superfluous `invalidateVobIndex()`** — `day30`: 24/462 sample (`5.2%` from `WorldObjects::tick`).
   - `tickPlacedItems()` each frame bypasses all ~3000 160 byte records of `PlacedItem` and demarcates `Item*` pointers, including disabled and distant static items. Besides `Item::setPhysicsDisable()` invalidate KD-wood `SpaceIndex` even when the object is no longer dynamic.
6. **The procedure for inspections and `std::function` in `Npc::updateNearestEnemy()` / `updateNearestBody()`** —  0 `npc_perception_ns` `138–166 ms` frame, periodic 1-second peaks `0.5–0.8 ms`.
   - `updateNearestEnemy()` causes `isEnemy(n)` (scripting/guild ratio) and `n.isDown()` before checking the horizontal square of the distance `dx*dx + dz*dz <= senses_range^2` (exact lower ratio the 3D distance to `n.centerPosition()`, because `centerPosition()` shifts only `y`), and before `qDistTo(n) < dist`, plus makes an indirect `std::function` call on each pair.

## 3. Implementation plan (100% exact equivalence)

1. Caching `Bounds` in `MeshObjects::Mesh` (in construction / move) and `MdlVisual` (update when changing `view` / `head.view`).
2. Remove excessive `bounds()` / `visCache` / `visible()` pre-checking in `WorldObjects::tryFarIdle()` – visibility check remains in `societyVisibilityBlocker(*this)` after pass all low-cost readiness conditions (with a clear fallback `!farIdle->view->visible(npc)` only at `persistentSocietyEnabled()`, although at `tryFarIdle` this pathway is inactive).
3. Add `AiState::setHint(const char*)` with pre-computed bits `hintCombat`, `hintFrozen`, `hintWhirling`; precalculate `Animation::Sequence::attackAnim` in `Animation::setupIndex()`; transfer `!simpleMovement.body` to the first condition in `Npc::simplifiedBodyState()`.
4. Move the `NpcCellMember` fields, the `NpcCell*` pointer and the membership flags (`inSocietyPoseDebts`, `inNpcCombat`, `inNpcBodyCandidates`) intrusively in `Npc`, deleting `npcCellMembers` – Moving inside the same chank becomes 0 hash searches.
5.  `Item::setPhysicsDisable()` to go out immediately `!isDynamic()`;  `WorldObjects::tickPlacedItems()` supports the list of active dynamic placed items `placedDynamicItems` and 2D grid chankova (2200) cm permitted `placedItems` retaining the exact original order `placedItems` for `creationBudget = 4`.
6. Add `World::npcNear()` (without `std::function`) and `Npc::updateNearestEnemy()` / `Npc::updateNearestBody()` cut off `&n==this`, `dx*dx+dz*dz > senseRangeSq` and `qDistTo(n) >= dist` earlier `isDown()`/`isDead()`/`isEnemy()`/`canSenseNpc()`.

## 4. Acceptance criteria

- **Precise parity:** 100% byte matching `npc-day.csv` and `npc-day-events.csv` (local `day30` and 24h `npc-day-parity` on `dev-ubuntu`), matching of `npc-scale-end.json` counters and all non-temporal counters `FrameProfile`.
- **Contracts and layers:** all 4 contract (`gothic-physics-contract`, `gothic-ragdoll-contract`, `gothic-archery-contract`, `gothic-render-rig-test`), `engine-platform-link`, `engine-rpg-link`, `scripts/engine_layers.py` (`+0` violations), `scripts/debt.py check --base origin/main`, `python3 scripts/check.py run`,  **run-through island Ryzen** (`scripts/island.sh`, because the layer is affected `platform`: `animation.{h,cpp}`, `meshobjects.{h,cpp}`).
- **Measurable acceleration:** decrease in `world_logic_ns` (`npc_simplified_tick_ns`, `npc_full_tick_ns`, `npc_policy_ns`, `npc_perception_ns`) on Mac (`day30`, `city`, `tower`, `city_scale`) and decrease `wall_s` on 24h `dev-ubuntu` `npc-day-parity`.

## 5. Measurement results

### 5.1. 24- `npc-day-parity` on `dev-ubuntu` (headless lockstep, 178 759 personnel)

Comparison with base PR #1964 (`.bench/npc-day-parity-20261202-000350` vs `.bench/npc-day-parity-20261202-082120`):

| Metric | PR #1964 (`0b25e19c9`) | This branch | Change of change |
|---|---:|---:|---:|
| `wall_s` (24 game-hour) | 232.68 s | **201.72 with** | **-30.96 s (-13.3%)** |
| Mid-frame (`wall_s / 178759`) | 1.302 ms | **1.128 ms** | **-0.174 ms (-13.3%)** |
| `Game wall time` (loaded) | 239 s | **208 with** | **-31 s (-13.0%)** |
| `npc_full_tick_ms_total` | 42.10 s | **37.58 with** | **-4.52 s (-10.7%)** |
| `npc_simplified_tick_ms_total` | 39.86 s | **31.07 with** | **-8.79 s (-22.1%)** |
| `other_wall` (`wall - full - simp`) | 150.72 s | **133.07 with** | **-17.65 s (-11.7%)** |
| Accumulated effect of PR #1939 (`557.53 с`) | ×2.40 | **×2.76** | — |

**Parity:**
- `npc-day.csv` (304 317 line): **100% byte-coincidence** (`sha256: b33fe7f9dc15f308…`).
- `npc-day-events.csv` (12 264 events): **100% byte-coincidence** (`sha256: be8cefbe4093e9b7…`).
- `npc-day.json` (all the timeless counters, all the tidal transitions, `activity_events`): **0 divergence**.

### 5.2. Mac A/B (2 alternating-pass, headless lockstep, `FrameProfile`)

| Scenario | Zone | Pass 1 (median) | Pass 2 (median) | Summarized (Pass 1 / Pass 2) |
|---|---|---:|---:|---:|
| `day30` (3726 staff) | `world_logic_ns` | 904.2 → 647.0 us (**-28.4%**) | 667.7 → 520.5 us (**-22.0%**) | **-24.6% / -20.8%** |
| `day30` | `npc_simplified_tick_ns` | 419.1 → 295.8 us (**-29.4%**) | 312.7 → 242.0 us (**-22.6%**) | **-21.5% / -21.2%** |
| `day30` | `npc_full_tick_ns` | 299.3 → 248.7 us (**-16.9%**) | 223.8 → 199.7 us (**-10.8%**) | **-22.6% / -11.6%** |
| `day30` | `npc_policy_ns` (`refreshNpcCells`) | 35.0 → 20.9 us (**-40.3%**) | 27.2 → 18.3 us (**-32.7%**) | **-25.7% / -34.5%** |
| `day30` | `npc_pre_tick_ns` (`updateSimTiers`) | 16.5 → 10.4 us (**-37.1%**) | 12.0 → 7.8 us (**-34.8%**) | **-30.5% / -35.9%** |
| `city_scale` (2553 NPC, 241 frame) | `world_logic_ns` | 7706.5 → 7026.8 us (**-8.8%**) | 12702.0 → 11077.8 us (**-12.8%**) | **-15.2% / -12.9%** |
| `city_scale` | `npc_simplified_tick_ns` | 5158.1 → 4813.5 us (**-6.7%**) | 8063.5 → 7156.1 us (**-11.3%**) | **-13.5% / -11.3%** |
| `city_scale` | `npc_policy_ns` | 347.1 → 215.8 us (**-37.8%**) | 419.9 → 260.9 us (**-37.9%**) | **-37.7% / -40.9%** |
| `city_scale` | `npc_pre_tick_ns` | 23.7 → 16.7 us (**-29.4%**) | 27.1 → 19.1 us (**-29.5%**) | **-38.3% / +4.9%** |
| `city` (241 frame) | `npc_policy_ns` / `npc_pre_tick_ns` | **-25.7%** / **-17.7%** | **-29.6%** / **-26.3%** | — |
| `tower` (241 frame) | `npc_policy_ns` / `npc_pre_tick_ns` | **-52.6%** / **-55.1%** | **-33.8%** / **-32.4%** | — |

On all 4 Mac A/B: `npc-day.csv` / `npc-day-events.csv` (in `day30`), `npc-scale-end.json` / `npc-scale-steady.json` and all of the `FrameProfile` non-temporary counters matched the **0 divergence**.

### 5.3. Contracts, layers and independent island

- `gothic-physics-contract`, `gothic-archery-contract`, `gothic-render-rig-test` (35 233 checks) **PASSED** (iv `Animation::Sequence::isAttackAnim()` three-state `int8_t attackAnim = -1`to make synthetic `Sequence` unit-tested `setupIndex()` checked `data->events`).
- `engine-platform-link`, `engine-rpg-link`, `scripts/engine_layers.py check --base origin/main`: **0 newer** (inclusions against `2 → 2` layers, platform files with VM `0 → 0`, other definitions `3 → 3`).
- `scripts/debt.py check --base origin/main`: **OK**, `python3 scripts/check.py run`: **51/51 passed**.
- **Ryzen `scripts/island.sh`** (due to the edits of the `platform`: `animation.{h,cpp}`, `meshobjects.{h,cpp}`): **`passed: true`**, `835` checks `island_program`, `program_exit: 0`, `crossings: 4`, `loads: 14`, `unloads: 5`, `traced_paths: 1489`, `forbidden_paths: []`, `failures: []`.
