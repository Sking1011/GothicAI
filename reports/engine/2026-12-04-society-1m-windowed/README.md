#  120 FPS windows at 1 million NPC: disassembly of `farm-approach` and elimination of synchronous tick 500 regions

- **Date:** 2026-12-04
- **Branch:** `perf/society-1m-windowed` (from `origin/main` = `c9e7078e9`, after PR #2038 and #2039)
- **Goal:** lay down 4 window-segment 1440p (`quiet`, `market-shift`, `farm-approach`, `after-leave`) on **1 000 500 individually NPC** in **120 FPS (`p99 ≤ 8,33 мс`)** budget on Ryzen 3950X + RTX 3080 without apparent simplification and with 100 % bit parity.

## 1. Couple baseline measurement on fresh `main` (1440p Ryzen, Vulkan + RT/GI, `gq quiet --threads 4`)

Comparison of `w1m-base-control` (58 s) vs `w1m-base-1m` (69 s 500 Regions / 1 000 500 Residents, Teacher + 7 Needs + `bodies=8`):

| Segment | Mode | FPS | Mean | p50 | p95 | **p99** | Max | `>8,33 мс` | GPU mean | `tsub` (`ResidentDistrict`) mean / p99 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `quiet` (`PrepareLead`) | control | 181,7 | 5,50 | 5,47 | 5,95 | 7,87 | 13,59 | 10 | 5,45 | 0,031 / 0,066 |
| `quiet` (`PrepareLead`) | **+1M** | 180,2 | 5,55 | 5,53 | 6,12 | **6,45** | 11,67 | **1** | 5,52 | 0,072 / 0,302 |
| `market-shift` (`23:00:20`) | control | 190,5 | 5,25 | 5,21 | 5,80 | 6,28 | 17,29 | 6 | 5,20 | 0,046 / 0,074 |
| `market-shift` (`23:00:20`) | **+1M** | 189,1 | 5,29 | 5,26 | 5,94 | **6,35** | 10,36 | **1** | 5,26 | 0,084 / 0,297 |
| **`farm-approach`** | control | 196,3 | 5,10 | 5,01 | 5,67 | **7,46** | 33,76 | 7 | 4,89 | 0,048 / 0,073 |
| **`farm-approach`** | **+1M** | 189,8 | 5,27 | 5,02 | **9,66** | **10,69** | 43,29 | **124** | 5,01 | **0,414 / 4,962** |
| `after-leave` | control | 178,3 | 5,61 | 5,60 | 6,01 | 6,20 | 6,79 | 0 | 5,58 | 0,033 / 0,071 |
| `after-leave` | **+1M** | 174,7 | 5,72 | 5,70 | 6,30 | **6,67** | 7,07 | **0** | 5,69 | 0,077 / 0,319 |

Memory and change `+1M`:
-  RSS: `3 023,8 МиБ` ( `+1 225,6 МиБ` gain to `1 798,2 МиБ`, already `−338,8 МиБ` relatively `3 362,6 МиБ` up to #2039).
- `index_bytes`: `0,00 МиБ`  `quiet`/`market-shift`, `0,05 МиБ` on the farm (`−99,8%` relative to the `25,3 МиБ`).
- Shift `23:00:20` (`1 001 636` pops): `publish_ns = 422,7 мкс`, `wait = 0`, `missed_deadlines = 0`, `ready = True`.

## 2. Root cause of the tail `farm-approach` (`p99 = 10,69 мс`, 124 frame > 8,33 ms)

Based on the `w1m-base-1m/frameprofile.csv` frame profile of 124 `> 8,33 мс` frames in `farm-approach` **117 staff** – Strictly periodic bursts of `tsub = 4,2–5,9 мс` every year **13,09 frame** (`69 мс = 1 игровая секунда`):
1. In `regions-1m.json`, all 500 regions are superimposed by bbox on Onar’s farm, so when the hero approached `regionNearHero(*r)` became `true` immediately for the first time **all 500 regions**.
2.  `!regionNearHero(*r)` in `advance()` prohibits `bgWave` for all 500 regions and  `500 × r->front->advance(now)` **synchronously** runs every second of play, plus `500 × 8 = 4 000` calls `regionHasBody()` (`currentLocate` + `upper_bound`).
3. For every `bgWave` (even in `quiet`/`market-shift`/`after-leave`, where `tsub p99 = 0,30 мс` vs `0,07 мс`) `advance()` doing double `syncRegionHeaps` + `syncRegionEventHeap`, `erase`/`push` of `regionEventHeap` descriptors and allocation of 8 slice vectors `std::vector<Region*>`.
4. On the first frames of the approach (`row=5717..5743`) `MaxMaterializePerTick = 2` plus string  `owner.findPoint`/`findSymbolIndex`/`findFunction` searches in `materializeResidentCore()` have been spiking `6–10,9 мс`.

## 3. Solution

1. **Remove `bgWave` blocking and asynchronous copying by `regionNearHero`:**  `bgWave` and off-thread `Sim` copy leave all regions without active bodies (`!r->hasActiveBody`) and without borders (`!hasBorderDue`);  `tick()` auto-materialization (`bodies.size() < autoMaxBodies`) occupied regions (`r->isBusy()`) are skipped without  `waitRegionFront` lock (until the next frame when `pollBgWave()` will remove the flag for 0 ms).
2. **`O(1)`  `Region::hasActiveBody` + zero-alloc `bgWave` + eliminate unnecessary operations with heaps:**
   - Laying `hasActiveBody` for `O(bodies.size())` once beginning `advance()` instead `500 × 8` `currentLocate`.
   - Constant buffer `bgBatchScratch`, transferring slices of `(bgWave->active.data() + c, len)` pointers without allocaation 8 `std::vector<Region*>`.
   - Removing duplicate `syncRegionHeaps` for `queuedBg` and updating `regionEventHeap` via `update(handle, MAX)` without `erase`/`push` at input/output `bgWave`.
3. **Smooth materialization (`MaxMaterializePerTick = 1`) and `O(1)` caches in `WorldTemplate`:**
   -  `wayPoints`, `clockInstanceSymbols` and `stateFns` caches `WorldTemplate::build`; passing auto-materialization to the same frame where the mass was held `publish`.

## 4. Measured results after editing (`w1m-opt-1m`, 1440p Ryzen, `gq quiet --threads 4`)

Comparison on one test bench Ryzen 3950X / RTX 3080 (`2560×1440`, Vulkan + RT/GI): `w1m-base-control` (0 district) vs `w1m-base-1m` (`origin/main`) vs **`w1m-opt-1m`** (branch 1 000 500 residents + 8 living bodies):

| Segment (1440p) | Controlling (`FPS` / `p99`) | `+1M` up to (`FPS` / `p95` / `p99` / `>8,33`) | **`+1M` after (`FPS` / `p95` / `p99` / `>8,33`)** | `tsub` (`ResidentDistrict`) p99 before |
|---|---:|---:|---:|---:|
| **`quiet` (`PrepareLead`)** | `181,7` / `7,87 мс` | `180,2` / `6,12` / `6,45 мс` (`1`) | **`181,9` / `6,07` / `7,05 мс` (`6`)** | `0,302 → 0,188 мс` (**−37,7%**) |
| **`market-shift` (`23:00:20`)** | `190,5` / `6,28 мс` | `189,1` / `5,94` / `6,35 мс` (`1`) | **`191,3` / `5,79` / `6,38 мс` (`5`)** | `0,297 → 0,217 мс` (**−26,9%**) |
| **`farm-approach` (+8 body, 180°)** | `196,3` / `7,46 мс` (`7`) | `189,8` / `9,66` / **`10,69 мс`** (`124`) | **`194,8` / `5,91` / `7,64 мс` (`10`)** | `4,962 → 0,236 мс` (**−95,2% / 21×**) |
| **`after-leave`** | `178,3` / `6,20 мс` | `174,7` / `6,30` / `6,67 мс` (`0`) | **`177,8` / `6,07` / `6,46 мс` (`2`)** | `0,319 → 0,190 мс` (**−40,4%**) |

Key outcomes:
- **All 4 segments 1440p on 1 000 500 individually NPC budgeted 120 FPS (`177,8–194,8 FPS`, `p99 = 6,38–7,64 мс ≤ 8,33 мс`)**, the difference in p99 control is the total `+0,10..+0,26 мс`.
- In `farm-approach`: `p95` `9,66 → 5,91 мс` (**−38,8%**), `p99` `10,69 → 7,64 мс` (**−28,5%**),  `> 8,33 мс` frames fell from `124` to `10` (**−91,9%**, level `7` in control) `tsub p99` fell `4,962` up to `0,236 мс` (**−95,2%**).
- `max_advance_ns`: `6,04 → 2,75 мс` (**−54,5%**).
-  `23:00:20` (`1 001 636` pops over 500 regions): `publish_ns = 365,8 мкс` (`422,7 → 365,8 мкс`), `wait_ns = 0`, `missed_deadlines = 0`, `ready_at_due = True`.
- Memory 1440p:  RSS `1 783,7 → 1 683,6 МиБ` (`−100,1 МиБ`, `index_bytes = 0,00 МиБ`), peak RSS `3 023,8 → 2 948,3 МиБ` (`−75,5 МиБ`, summarily `−414 МиБ` to `3 362,6 МиБ` from `million-at-120.md`; net gain of `+1 150,1 МиБ` per 1 000 500 NPC).
- Poole tel: `0 → 8 → 0` (`native_npcs: 1 053 → 1 061 → 1 053`).
- C++-contracts for Ryzen: `Gothic2Notr`, `gothic-body-runner`, `engine-rpg-link`, `gothic-workers-test`, `gothic-placeindex-contract`, `gothic-scheduler-contract`, `gothic-mechanics-contract`, `gothic-society-core-contract` (7 days + teacher) PASS.
- 24 h `npc-day-parity` on `dev-ubuntu`: 100 % bit match (`304 318` + `12 265` rows, 0 differences).
