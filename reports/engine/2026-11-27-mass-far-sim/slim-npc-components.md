# Architectural step 1A: unloading `Npc`, `MdlVisual`, `MoveAlgo` and `ItemView` (lazy components)

Date: 2026-12-02<br>
Basic committ: `57b66e8c5` (after PR #1982).

## 1. Basic picture (standard with numbers)

Measurement of structure sizes by DWARF (`lldb`) `gothic-body-runner` (`57b66e8c5`, arm64):

| Structure | Current `sizeof` | On 1 053 NPC (`NEWWORLD`) | On 10 000 NPC |
|---|---:|---:|---:|
| **`Npc`** | **`23 192 B` (22.6 quib)** | **23.3 MiB** | **221.2 MiB** |
| └ `MdlVisual` | `16 584 B` (71.5% `Npc`) | 16.7 MiB | 158.2 MiB |
| └ `MoveAlgo` | `1 960 B` (8.5% `Npc`) | 2.0 MiB | 18.7 MiB |
| └ field `Npc` | `4 648 B` (20.0% `Npc`) | 4.7 MiB | 44.3 MiB |
| **`ItemView`** (in each `Item` and × 5 in `MdlVisual`) | **`1 040 B`** | ~5.0 MiB (~5 000 `Item`) | — |

 **70% `sizeof(Npc)`** is the 6 cold inline subsystem that is empty of 95–99.9% NPC and the world’s objects:
1. **`ItemView::effect` (`Effect`, `792 B`)**: built into every `ItemView` (5  `sword`/`bow`/`shield`/`ammunition`/`stateItm`  `MdlVisual` = `3 960 B` on NPC + in every `Item` -inclining)world although the visual effect is less than that of 0.1% objects.
2. **`MdlVisual::pfx` + `MdlVisual::hnpcVisual` (`2 × 816 B = 1 632 B`)**: two-in-line `PfxSlot`/`Effect` each NPCAlthough only used by magicians in caste and NPC special-effect `hnpc->effect`.
3. **`MdlVisual` face (`~7 300 B`)**:
   - `FaceState` (`FaceRig` `5 376 B`, `Eyes` `296 B`, `SpeechFace` `224 B`, `SpeechBrows` ×2 `336 B`, `SpeechCues` `136 B`, `cueStarts` `112 B`, `heardRule` `120 B`, `ListenFace` `32 B`,  `~120 B` ≈ **`6 750 B`**) speech/mood fields – only NPC with its glTF head (`FaceProfile`) or in active voiced dialogue is needed.
   - `TalkState` (`TalkGestures` `272 B`, `LipSync` `168 B`, `EyeBlink` `80 B`, sign fields/blinks ≈ **`560 B`**) – only those close to you (`AiNormal`) or NPC speakers need it, never monsters and faraways `AiFar2`.
4. **`MdlVisual` quiver (`Quiver` `1 208 B` + `QuiverGround` + telemetry ≈ `1 300 B`)**: it is built into every monster, sheep, townsman and swordsman, although only quivers with bows have quivers.
5. **`MoveAlgo::bumpSignal` (`BumpSignal::State` = `1 568 B`, 80% `MoveAlgo`)**: ring buffer on the 64 step, used only in NPC on `CharacterVirtual` (near-range ~1–5% NPC).
6. **`Npc::walkInterval` (`std::optional<NpcWalkCursor>` = `216 B`) + `Npc` archer/handsight (`Archer` `112 B` + `ArcherAi` `152 B` + handsight field ≈ `380 B`)**.

## 2. How it's solved and the traps

- **Approach:** allocate each of the 6 cold subsystems into a separate lazy component (`std::unique_ptr<...>`), which is allocated exactly at the time of first actual use and released during cleaning (for example, `clearQuiver()`, `stopEffect()`).
- **Why `FaceState` and `TalkState` are separated:** `Npc::tick`  `updateMouth`/`updateGestures`/`updateBlink` is used for all of the `AiNormal` NPC. Separate `TalkState` (`~560 B`) allows not to allocate a heavy `FaceState` (`~6 750 B` with `FaceRig`) in ordinary `AiNormal` NPC without its glTF head and without active speech.
- **Traps and invariants:**
  - `MdlVisual` must remain move-only (`MdlVisual(MdlVisual&&) = default` requires complete types for `std::unique_ptr` destructor/move-operators  `.cpp` – defines a move constructor move-appropriation and `~MdlVisual()` in `mdlvisual.cpp`eh `~MoveAlgo()` / `~Npc()` already `.cpp`).
  - `MdlVisual::quiver()`  `const Quiver&` returns: `quiverState == nullptr` returns `static const Quiver empty;` – full API compatibility without allocation.
  - `Npc::resetNavigationEpisode()`  `mvAlgo` recreates via `std::destroy_at` / `std::construct_at` — `std::unique_ptr<BumpSignal::State>` is properly freed and reset.
  - `ItemView::moveFrom` transfers `std::unique_ptr<Effect>` and updates `effect->setMesh(&mesh)` when `effect != nullptr`.
  - Save format, engine layers (`scripts/engine_layers.py`), behavior `FaceRig`/`Eyes`/`EyeBlink`/`TalkGestures`/`Quiver`/`ItemView`/`BumpSignal`/`Archer` and 24the determinism does not change by byte.
  - Check `scripts/debt.py` – Removing structures into separate headers/internal types should not increase the size of hot files (`npc.h`, `mdlvisual.h`, `mdlvisual.cpp`, `movealgo.cpp`).

## 3. Implementation plan

1. **`ItemView::effect` → `std::unique_ptr<Effect>`** (`itemview.h`, `itemview.cpp`).
2. **`MdlVisual::pfx` / `hnpcVisual` → `std::unique_ptr<Effect>`** (`mdlvisual.h`, `mdlvisual.cpp`).
3. **`MdlVisual::QuiverState` → `std::unique_ptr<QuiverState>`** (`mdlvisual.h`, `mdlvisual_internal.h`, `mdlvisual.cpp`, `mdlvisual_pose.cpp`, `mdlvisual_quiver.cpp`).
4. **`MdlVisual::FaceState` and `MdlVisual::TalkState` → `std::unique_ptr<...>`** (`mdlvisual.h`, `mdlvisual_internal.h`, `mdlvisual.cpp`, `mdlvisual_listen.cpp`, `mdlvisual_pose.cpp`).
5. **`MoveAlgo::bumpSignal` → `std::unique_ptr<BumpSignal::State>`** (`movealgo.h`, `movealgo.cpp`, `movealgo_bump.cpp`).
6. **`Npc::walkInterval` → `std::unique_ptr<NpcWalkCursor>` and `Npc::RangedState` → `std::unique_ptr<RangedState>`** (`npc.h`, `npc.cpp`, `npc_attack.cpp`, `npc_ranged.cpp`, `npc_societywalk.cpp`, `worldobjects_societywalk.cpp`, `worldobjects_walk.cpp`).

## 4. Acceptance criteria

- **Structure sizes (`lldb`):**
  - `sizeof(Npc)`: `23 192 B` → `≤ 7 500 B` (fall `≥ 3×`);
  - `sizeof(MdlVisual)`: `16 584 B` → `≤ 2 800 B`;
  - `sizeof(MoveAlgo)`: `1 960 B` → `≤ 450 B`;
  - `sizeof(ItemView)`: `1 040 B` → `≤ 300 B`.
- **100% parity:**
  - `day30` (Mac A/B): byte-identical `npc-day.csv` and `npc-day-events.csv`, `0` non-timed differences `FrameProfile` in `day30`, `city`, `tower`, `city_scale`.
  - 24h `npc-day-parity` (`dev-ubuntu`): bytes identical to `npc-day.csv` (`b33fe7f9dc15f308`), `npc-day-events.csv` (`be8cefbe4093e9b7`), `0` non-timed differences of `npc-day.json`, without degradation `wall_s`.
- **Contracts and layers:**
  - `gothic-physics-contract`, `gothic-archery-contract`, `gothic-render-rig-test`, `gothic-mesh-gltf-test`, `engine-platform-link`, `engine-rpg-link`;
  - `scripts/engine_layers.py check --base origin/main` (`+0`), `scripts/debt.py check --base origin/main`, `scripts/check.py run`.

## 5. Measurement results

### 5.1 Structure sizes (`lldb`, `gothic-body-runner`, arm64)

| Structure | Do (`57b66e8c5`) | After (`arch/slim-npc-components`) | Change of change |
|---|---:|---:|---:|
| **`Npc`** | `23 192 B` | **`6 960 B`** | **`-70.0%` (`3.33×` less)** |
| **`MdlVisual`** | `16 584 B` | **`2 464 B`** | **`-85.1%` (`6.73×` less)** |
| **`MoveAlgo`** | `1 960 B` | **`400 B`** | **`-79.6%` (`4.90×` less)** |
| **`ItemView`** | `1 040 B` | **`240 B`** | **`-76.9%` (`4.33×` less)** |
| `ObjVisual` (side effect: keeps `MdlVisual` in `union`) | `~16 768 B` | **`2 648 B`** | **`-84.2%` (`6.33×` less)** |
| `StaticObj` / `Interactive` | `~17 072 B` / `~17 736 B` | **`2 952 B` / `3 616 B`** | **`-82.7%` / `-79.6%`** |

Dedicated lazy components (allocated only when used in real life): `MdlVisual::FaceState` (`6 720 B`), `MdlVisual::TalkState` (`552 B`), `MdlVisual::QuiverState` (`1 296 B`), `Npc::RangedState` (`360 B`), `ItemView::effect` / `MdlVisual::pfx` / `hnpcVisual` (`Effect`), `MoveAlgo::bumpSignal` (`BumpSignal::State`), `Npc::walkInterval` (`NpcWalkCursor`).

> Side fix of hidden UB: in `WorldObjects::finishWalkInterval`, the old code did `npc.walkInterval.reset()` to `npc.implSetPosition(...)` and `npc.physic.setWalkCursor(nullptr)` - with the old one `std::optional` memory remained inside `Npc`, and with `std::unique_ptr` the block was released before the pointer was removed. Fixed via `auto cursor = std::move(npc.walkInterval);` (cursor lives until function returns, after `setWalkCursor(nullptr)`) and cursor zeroing in `Npc::~Npc()`.

### 5.2 Memory and CPU: Mac A/B (vs `57b66e8c5`, 2 intermittent pass)

Because `ObjVisual` includes `MdlVisual` in its `union`,  `MdlVisual` offloading to `-14 120 B` automatically reduced the memory of all ~45 000+ static vob's, fields and interactants `NEWWORLD.ZEN`:

| Scenario | `peak_footprint` (MiB) | `max_rss` (MiB) | `world_logic` med (net p1 /mean) | `npc_simplified_tick` med (p1 / mean) | Parity |
|---|---:|---:|---:|---:|---|
| `day30` (3726 staff) | `1 452.4 → 858.3` (**`-594.1 MiB`, `-40.9%`**) | `1 347.3 → 799.0` (`-548.2 MiB`) | `-3.1%` / **`-4.3%`** (`471.5 → 451.2 мкс`) | `-6.1%` / **`-7.6%`** (`210.7 → 194.8 мкс`) | `npc-day.csv` `2ffbfc2987d0ec49`, `events` `05b2ec40e6a58e1d` (100% byte-byte) |
| `city` (241 frame) | `1 543.3 → 819.9` (**`-723.5 MiB`, `-46.9%`**) | `1 298.7 → 783.4` (`-515.3 MiB`) | **`-6.8%`** (`1 254.0 → 1 168.2 мкс`) | **`-13.9%`** (`611.2 → 526.2 мкс`) | `0` non-timed discrepancies |
| `tower` (241 frame) | `1 472.7 → 849.4` (**`-623.3 MiB`, `-42.3%`**) | `1 161.1 → 824.4` (`-336.7 MiB`) | **`-19.0%`** (`973.2 → 788.5 мкс`) | **`-19.3%`** (`527.4 → 425.4 мкс`) | `0` non-timed discrepancies |
| `city_scale` (241 frame, 2553 NPC) | `1 828.2 → 1 062.6` (**`-765.6 MiB`, `-41.9%`**) | `1 592.8 → 827.1` (`-765.7 MiB`) | **`-2.2%`** (`5 982.6 → 5 851.3 мкс`) | **`-2.9%`** (`4 315.4 → 4 191.2 мкс`) | `0` non-timed discrepancies |

### 5.3 24-clock-time `npc-day-parity`  `dev-ubuntu` (headless lockstep)

- **Bypass parity:** `npc-day.csv` `b33fe7f9dc15f308` == `b33fe7f9dc15f308`, `npc-day-events.csv` `be8cefbe4093e9b7` == `be8cefbe4093e9b7`, `0` non-timed discrepancies in `npc-day.json` (`.bench/npc-day-parity-20261202-133140` against `.bench/npc-day-parity-20261202-121323`).
- **Time (24 of game hours):**
  - `wall_s`: **`195.32 с` → `192.19 с`** (`-3.13 с`, **`-1.60%`**);
  - `npc_full_tick_ms`: **`37.43 с` → `36.65 с`** (**`-2.07%`**);
  - `npc_simplified_tick_ms`: **`29.19 с` → `28.94 с`** (**`-0.85%`**);
  - `other` (`wall_s - full - simp`): **`128.70 с` → `126.59 с`** (**`-1.64%`**).

### 5.4 Contracts and audits

- `gothic-physics-contract`: pass;
- `gothic-archery-contract`: pass;
- `gothic-render-rig-test`: 35 233 assertions passed;
- `engine-platform-link`, `engine-rpg-link`: pass (26 mixed runtime objects checked);
- `scripts/engine_layers.py check --base origin/main`: `+0` (0  `platform` files have been modified);
- `scripts/debt.py check --base origin/main`: pass (hot files didn't grow);
- `scripts/check.py run`: `27 passed in 3.60s`.

> The idea for the next step: in `ObjVisual::Mdl` (`objvisual.h`), the `MdlVisual view` field still lies inside `union` (`2 464 B` for every static stone/earl); takeaway `ObjVisual::Mdl::view` in `std::unique_ptr<MdlVisual>` clean up `~2.3 КиБ × 45 000 ≈ 100 MiB` non-skeletal vobov.
