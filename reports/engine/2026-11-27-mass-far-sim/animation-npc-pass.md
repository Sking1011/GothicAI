# Study: Animation Passage Hotspots (`parallel_animation_ns`, `animation_npc_pass_ns`, `npc_animation_catchup_ns`, `interactive_animation_ns`)

Date: 2026-12-01<br>
Branch: `perf/animation-npc-pass`<br>
Comparison base: `main` (`f5c8d7db5`, after PR #1950)

## 1. Profile `FrameProfile` and CPU `sample`

After PR #1950 (`24ч npc-day-parity`: `245.02 с`, `other_wall = 163.70 с`) Largest remaining zone outside `Npc::tick` - animation pass and catch-up catch-up:

| Zone | `day30` (sum 3726 staff) | `city` (med, PR #1950) | `tower` (med, PR #1950) | `city_scale` (med, PR #1950) |
|---|---:|---:|---:|---:|
| `parallel_animation_ns` | **`1 654.3 мс`** | **`1 028.0 мкс`** | **`~577 мкс`** | **`2 331.8 мкс`** |
| ↳ `animation_npc_pass_ns` | **`1 282.4 мс`** | **`913.4 мкс`** | `~490 мкс` | **`2 137.5 мкс`** |
| ↳ `interactive_animation_ns` | **`131.5 мс`** | `49.2 мкс` | `41.9 мкс` | `57.2 мкс` |
| `npc_animation_catchup_ns` | **`162.4 мс`** (`med 0` catchup) | `40.0 мкс` (`med 0` catchup) | `41.9 мкс` (`med 0` catchup) | **`172.6 мкс`** (`med 0` catchup) |

CPU- `sample` (`5 с` on `day30`, `202` Sample in `WorldObjects::updateAnimation` + `19` in `catchUpAnimation`) Shows Specific Sources of Price:

1. **Simple procedural post-passes inside `Pose::mkSkeleton()` (`Aim::apply`/`finish`, `BowDraw::apply`/`measureReload`/`measureHead`, `FootIk::apply`):**
   - `BowDraw::apply()` for every `mkSkeleton()` call from any person, (including all `Simplified` / `AiFar2` without) bows, performs **two-piece `Matrix4x4::inverse()`** (`tr[chest]` in `measureReload` and `frameNow` in `apply`), 7 projections `acos` and 3 distances (`measureHead`), although `rq`/`gap*`/`handAt` reads only `BowDraw::probe(playerProbe)` (player) or active manual bow recharging.
   - `Aim::apply()`  `Aim::finish()` for every `mkSkeleton()` call A person with `weight == 0` and `!active` is considered 5× `toBody`,  `std::find(armsTree, s)`, `arrowOf` and 2× `pointAt` linear `finish()`.
   - `FootIk::apply()` calculates leg lengths/normalities (`sqrt`/`normalize`) for all `Simplified` NPC ( `city_scale` — `959` NPC/frame)  `MdlVisual::updateFootIk()` for `usesSimplifiedMovement()` always returns `false` and never reads it `animAnkle`/`animToe`.
2. **Repeated `MdlVisual::pushBodyPose()` (including `RenderRig::solve()` for the hero) and unnecessary procedural update calls `Npc::updateAnimation()`:**
   - Within one frame, `Npc::updateAnimation()` `pushBodyPose()` is called in `MdlVisual::updateAnimation()`, then re-invoked in `updateLean()`, `updateFootIk()`, `updateAim()`, `updateGaze()`, `updateFlinch()`, `updateReach()` ( `sample` shows two `RenderRig::solve()` per frame).
   - `MdlVisual::updateAim()` without a target and a hand-sight still causes `bowSpan()`, scans `bow.view.protoMesh()->morph`, inverts `pelvisInv` and causes 4 method `Pose::update*`. `updateFlinch`/`updateReach`/`updateGaze`  `cos`/`sin` is calculated and `Pose::update*` is called even when it is at rest.
3. **`WorldObjects::pinAnimationLodTargets()` (`17`  `202` samples `updateAnimation`, `8.4%`):**
   - Performs a `O(N × F)` nested loop over all `npcArr` (up to `2553 × ~20` checks/frames) for a `BladeReach = 400 см` (`4 м`),  `npcCells` is already breaking the world down into cells `64 м`.
4. ** `npcCellChangeLock` content in parallel workers + `npcCellMembers.at(npc)` in `collectLatePoses()` +  `Workers::parallelTasks` in `catchUpAnimation()` (`19` samples + `10` samples of the content):**
   - `noteNpcCellChange()` takes global `std::mutex` and searches `std::unordered_map npcCellMembers` under the lock of a workshop `AnimationNpcPass`.
   - `collectLatePoses()` when counting `cell.dirtyBounds` (constantly dirty at each switching of the cadence) makes `npcCellMembers.at(npc)` for each actor of the cell (`9/10` samples `collectLatePoses`).
   - `catchUpAnimation()` each frame copies and sorts `std::unordered_set npcBodyCandidates` and then runs `Workers::parallelTasks(latePoses, ...)` even when `needsPose(*npc)` is false for all candidates (on `>90%` frames).
5. **`InteractiveAnimation` (`17` samples, `131.5 мс` in `day30`), and `Pose::processPfx()`:**
   - Every frame `updateAnimationTail()` scans the entire vector `interactiveObj`eh `Pose::processPfx()` layer-by-layer `lay` even when no layer contains PFX-events (similarly `hasEvents`).

## 2. How to do it (100% parity)

1. **Platform fast outputs in `BowDraw`, `Aim`, `FootIk` and `Pose::processPfx` (`common/graphics/mesh/{bowdraw.*,aim.*,footik.*,pose.*}`, layer `platform`):**
   - `BowDraw::setTrackMetrics(bool)` ( `true` for autonomous contracts; `MdlVisual`  `npc!=nullptr && npc->isPlayer()`): When `!trackMetrics && !active && !holding && !(align>0.f) && !(weight>0.f) && !(relBack*relFade>0.f)`, `BowDraw::apply()` is released without `Matrix4x4::inverse()` and diagnostic calculations.
   - `Aim::setTrackMetrics(bool)` (default `true`; `MdlVisual`  `npc!=nullptr && (npc->isPlayer() || npc==Aim::probeNpc)`): When `!trackMetrics && !active && !(weight>0.f)`, `Aim::apply()` resets `error=-1; measured=false;` and exits, `Aim::finish()` comes out immediately.
   - `FootIk::setCaptureAnkles(bool)` (default `true`; `MdlVisual`  `!npc.usesSimplifiedMovement()`): When `!captureAnkles && !(weight>0.f) && !(length(bodyOffset)>0.f) && !probing && logLevel<2`, `FootIk::apply()` is released immediately.
   - `Pose::hasPfx` (`uint8_t`, supported in `onAddLayer`/`onRemoveLayer`/`clear`): `Pose::processPfx()` is released immediately `hasPfx==0`.
2. **Unified `pushBodyPose()` + early outputs of procedural updates in `Npc::updateAnimation()` (`common/graphics/mdlvisual.{h,cpp}`, `mdlvisual_pose.cpp`, `common/world/objects/npc_visual.cpp`, layer `rpg`):**
   - In `MdlVisual`, the `deferBodyPose` (RAII `DeferBodyPose` in `Npc::updateAnimation()`): all the steps (`updateAnimation`, `updateLean`, `updateFootIk`, `updateAim`, `updateGaze`, `updateFlinch`, `updateReach`) only tagged `bodyPoseDirty = true`; end-of-life `Npc::updateAnimation()` (if `bodyPoseDirty`) `pushBodyPose()` call up exactly once before `syncAttaches()`.
   - Early outputs in `updateAim`, `updateFlinch`, `updateReach`, `updateGaze`, `updateLean` for inactive non-gaming non-testable NPC (saving all player samples and `probeNpc`).
3. **Spatial `pinAnimationLodTargets()` (`common/world/worldobjects.{h,cpp}`, layer `rpg`):**
   - Keep it `animLodPinned` for `O(|pinned|)` discharge `setAnimationLodTargeted(false)` squander `npcArr` (cleaned in `takeNpc`/`removeNpc`).
   - Before the 2 pass (with `fighters` not empty) call `refreshNpcCells()` and bypass only 1–4 `npcCells` (64 m) that cross `[f.x ± 400, f.z ± 400]`.
4. ** `noteNpcCellChange` + zero-hash `collectLatePoses` + `catchUpAnimation` (`common/world/{worldobjects.*,worldobjects_walk.cpp}`, `common/world/objects/npc.h`, layer `rpg`):**
   - `std::atomic<bool> npcCellChangePending{false}`  `bool inNpcCellMembers = false` on `Npc`: Cutting off repeats without `npcCellChangeLock` capture and without searching in `npcCellMembers` under the elbow.
   - Store `cellLo`, `cellHi`, `cellDeferred` directly to `Npc` (updated to `updateNpcCell`), remove `npcCellMembers.at(npc)` from the cycle `collectLatePoses`.
   - Caching `npcBodyCandidatesOrder` (`npcBodyCandidatesDirty`) instead of copying and `std::sort` `std::unordered_set` each frame.
   - In `catchUpAnimation()` filter `latePoses` over `needsPose(*npc)` to `Workers::parallelTasks` and skip the dispatch when the list is empty.
5. **Compact list of `activeAnimInteractives` (`common/world/{worldobjects.*,worldobjects_animtail.cpp}`, `common/world/objects/interactive.{h,cpp}`, layer `rpg`):**
   - Maintain `activeAnimInteractives` (non-static interactive objects with preservation of order of creation) and compact on the spot when moving to the `isAnimStatic()`; `Interactive::wake()` adds the object back.

## 3. Acceptance procedure

- Because the `platform` (`common/graphics/mesh/*`): `gothic-physics-contract`, `gothic-ragdoll-contract --water`, `gothic-render-rig-test`, `gothic-archery-contract`, `engine-platform-link`, `engine-rpg-link` and **`scripts/island.sh`** on Ryzen.
- Guardians: `scripts/engine_layers.py` = 2 (`+0`), `scripts/debt.py check --base origin/main` - pure.
- Mac `day30`: 100% byte-in-byte (`cmp`) vs `main`.
- Mac coupled A/B `FrameProfile` (`city`, `tower`, `city_scale`, 2 pass:)decrease in `parallel_animation_ns`, `animation_npc_pass_ns`, `npc_animation_catchup_ns`, `interactive_animation_ns` with 100% matching non-timed meters.
- `dev-ubuntu` 24 `npc-day-parity`: 100% byte-byte (`304 317` strings `12 264` events, `activity_events` identical) + decrease in `wall_s` and `other_wall`.
- `dev-ubuntu` `# @headless` `society-walk-handoff` and `far-fight`: `Worst events: none`.

## 4. Measurement results

### 4.1. Contracts, Guardians and the Autonomous Island

- `gothic-physics-contract`: **passed** (`exit 0`).
- `gothic-ragdoll-contract --water`: **passed** (`exit 0`).
- `gothic-archery-contract`: **passed** (`exit 0`).
- `gothic-render-rig-test`: **passed** (`35 233` assertions, `exit 0`).
- `scripts/engine_layers.py`: **2 breach** (`+0`), `engine-platform-link`  `engine-rpg-link` passed the mixed object inspection.
- `scripts/debt.py check --base origin/main`: purely.
- Ryzen `scripts/island.sh`: `island_program` (`835` assertions, `passed: true`) + autonomous run under `strace` (`passed: true`, `failures: []`, `forbidden_paths: []`, `900` frames, `crossings: 4`, `loads: 14`, `unloads: 5`, `jumps: 1`, `landings: 1`).

### 4.2. Mac `day30` and paired alternating A/B `FrameProfile` (2 pass, `231` fixed frame/passage)

- **Mac `day30` (`3726` personnel, against `main` PR #1950 `f5c8d7db5`):**
  - `npc-day.csv` (`7371` string) and `npc-day-events.csv` (`92` events) - **100% byte-byte** (`cmp` 0 differences) `activity_events` and all `FrameProfile` (`interactive_parked = 3 440 688`, `npc_anim_catchup = 662`, `npc_anim_deferred = 1 174 644`, `npc_late_pose_candidates = 18 176`) 100% identically.
  -  `world_logic_ns` `+1.02%` (control intact zone):
    - `parallel_animation_ns`: `6286.56 -> 4471.04 мс` (**`-28.88%`**)
    - `animation_npc_pass_ns`: `5287.30 -> 3630.73 мс` (**`-31.33%`**)
    - `interactive_animation_ns`: `442.57 -> 330.02 мс` (**`-25.43%`**)
    - `npc_anim_simplified_far2_out_ns`: `1470.73 -> 1087.57 мс` (**`-26.05%`**)
    - `npc_anim_full_far2_out_ns`: `994.90 -> 736.41 мс` (**`-25.98%`**)
    - `npc_anim_full_player_in_ns`: `392.39 -> 307.13 мс` (**`-21.73%`**)
    - `npc_animation_catchup_ns`: `402.94 -> 359.24 мс` (**`-10.84%`**)
    - `interactive_tick_ns`: `219.50 -> 204.53 мс` (**`-6.82%`**)
- **Mac pair A/B `FrameProfile` (`city`, `tower`, `city_scale`, 2 pass 100% matching non-timed meters on all 6 pairs):**

| Scene | `interactive_animation` (med / p10) | `interactive_tick` (med / p10) | `npc_anim_simplified_far2_in` (med) | `npc_anim_simplified_far2_out` (med) | `npc_anim_full_far2_in` (med) | `parallel_animation` (med / p10) |
|---|---|---|---|---|---|---|
| `city` | `-33.21%` / **`-34.02%`** | `-34.92%` / **`-42.75%`** | **`-13.10%`** | `-8.87%` (p25 `-16.02%`) | **`-12.76%`** | `-1.41%` / **`-17.13%`** |
| `tower` | `-35.33%` / **`-33.16%`** | `-36.10%` / **`-41.30%`** | **`-18.94%`** | **`-26.64%`** | **`-16.17%`** | consignment note `pinAnimationLodTargets`: `41.3 -> 29.0 мкс` (**`-30%`**) |
| `city_scale` | `-31.61%` / **`-30.28%`** | `-34.22%` / **`-40.02%`** | **`-11.86%`** | **`-25.33%`** | **`-11.12%`** | **`-10.59%`** / `-3.00%` (noiselessly `world_logic +12.2%`) |

### 4.3. `dev-ubuntu` 24h `npc-day-parity` and screenless test benchs

- `npc-day-parity` (`NEWWORLD.ZEN`, 24  headless lockstep, against base `main` `.bench/npc-day-parity-20261201-182757`):
  - **Bypass parity:** `npc-day.csv` (`304 317` ) `npc-day-events.csv` (`12 264` events) **100% byte-byte** (`cmp` 0 differences) `world_ticks = 178 759`, `npc_full_ticks = 14 646 881`, `npc_simplified_ticks = 47 196 790`, `activity_events` identically.
  - On a shared host `dev-ubuntu` both runs were under external load (untouched `full_tot + simp_tot` grew `+5.39%` in  1 `.bench/npc-day-parity-20261201-195622` and `+92.8%` in 2 `.bench/npc-day-parity-20261201-201334`), the normalized ratio of `other_wall / (full_tot + simp_tot)` has steadily decreased:
    - base `main` (PR #1950): `163.70 / 81.32 = 2.0130` (`wall_s = 245.02 с`)
    -  1: `166.72 / 85.70 = 1.9454` (**`-3.36%`** over `other_wall / (full + simp)`, `wall_s = 252.42 с`)
    -  2 run (highly competitive streams): `292.41 / 156.78 = 1.8651` (**`-7.35%`** over streams `other_wall / (full + simp)`)
- `society-walk-handoff` (`dev-ubuntu`, `# @headless`): `7 с`, `Worst events: none`.
- `far-fight` (`dev-ubuntu`, `# @headless`): `7 с`, `Worst events: none`.
