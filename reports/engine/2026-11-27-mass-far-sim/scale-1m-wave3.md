# Scaling to 1 million NPC at 120 FPS  3 (`perf/scale-1m-wave3`)

- **Date:** 2026-12-06
- **Branch:** `perf/scale-1m-wave3` (over the `origin/main` = `282089378`, after Scale 1M Wave 2 / PR #2053 migration UTF-8 / PR #2062)
- **Productivity objective:** **1 000 000 individual NPC with respect to 120 FPS (`8,33 мс/кадр`)**, 0  100 % bit parity of `Society` (7 days) and `npc-day-parity` (24 hours).

---

## 1. Discussion of `> 4 мс` spikes from Wave 2 (`.bench/scale-1m-wave2-r2-ladder-1m/frameprofile.csv`)

Time analysis of `[begin_ns .. world_logic_first_ns]` intervals (before entering `FrameProfile::Zone::WorldLogic`, where `World::tick()` is called `residents->tick(*this)`) and all `> 4 мс` frames in Wave 2 revealed three distinct peak classes:

1. **Confirmed synchronous spike `tl.ensureSpatialIndex()` on 500 regions (`row=1` and `row=754`):**
   - `row=1` (`frame=67`, first frame of start in `NW_XARDAS_START`): **`pre_wl = 74,731 мс`**, `index_bytes: 0 → 108,75 МиБ`, `rss: 825,3 → 922,6 МиБ (+97,3 МиБ)`, while `resident_interest` in `far_idle` showed `residents = 0` (`tested_groups = 2 008`).
   - `row=753` (`frame=25134`,  `23:00:20`): `pre_wl = 15,992 мс` (`15,48 мс` wait + `0,51 мс` of the net publication);  `lastAdvancePublished = true` flag misses auto-materialization in publication frame.
   - **`row=754` (`frame=25167`, post-post `23:00:20`)**: **`pre_wl = 30,926 мс`** (full-frame `33,052 мс`), `index_bytes: 0 → 8,50 МиБ`.
   - **Root cause double (cause):**
     1. The `Timeline::cellMask` employment bit card used a rough net of `64 м` (`ChunkId::Size = 6400`), for moving NPC `noteBoundsForSlot()` extended AABB to `±1` Chunk (`±64 м`). At `NW_XARDAS_START` (`29742.6, -15948.2`) the nearest resident `farm-4e0bc4b5.json` is in **`97,4 м`** (`> 60 м` `MaterializeRadius`),  `hero ± 60 м` falsely crossed `(5, -4)` and `(5, -2)` in all 500 regions.
     2. Since the real candidates in `60 м` no one was (`cands.size() == 0 < autoMaxBodies * 8`), cycle `for(auto& r : regions)` in `ResidentDistrict::tick()` never stopped and **single-frame** synchronously called `tl.ensureSpatialIndex()` for **all 500 regions (1 000 500 NPC)**, spending `31–75 мс` and up to `108,75 МиБ` RAM on unused spatial indices.
2. **Periodic `~48–52 мс` peaks on `dev-ubuntu` are strictly every `~100 мс`:**
   -  `begin_ns` timestamps of `row=114, 134, 160, 193, 246, 301, 368, 434, 502, 579, 649, 712, 739, 757, 1095, 1143` frames come with a `~100,0 мс` period while running `PrepPool` - It's a trolling CFS `CPUQuota=600%` line `gq` on `dev-ubuntu`Not a spike engine.
3. **Delay `row=735` (`bench = 2 635,67 мс`):**
   - The `society status` diagnostic command causes `memoryStats() → waitAllPrepCopies()` that in accelerated screenless lockstep (where `21,5 с` play time scrolls behind `1,28 с` wall) awaits the launch of the latest `inPrepCopy` tasks in the game `PrepPool`. No live play calls; for comparability of the A/B ladder, the behavior of `memoryStats()` is saved.

---

## 2. Implemented optimizations (0 visible simplifications, 100 % bit parity)

1. **Precise `32 м` string-bit job-card `OccupancyCell` (`64×64` = `std::array<uint64_t, 64>`, `512 Б`/region) and exact route cells (`residentdistrict_internal.h`, `residentdistrict.cpp`):**
   - Replaced Coarse `64 м` grid `32×32` to `32 м`  `64×64` grid (one `uint64_t` per Z, `O(height)` `testCellMaskRect` verification and `markCellMaskRect` recording without an internal X loop, accurate query boundary `!full`).
   -  `WorldTemplate::build()` is precalculated as `pointOccCells` (`32 м` cell of every waypoint without `std::floor` in hot cycles).
   - In `Timeline::noteBoundsForSlot()` and `Timeline::updateLocation()`, moving slots mark accurate slots `32 м` cell-side `sim.pathRoute(from, to)` (iz L1-cache `SharedCaches::route`) instead of a rough `±64 м` AABB (or more precisely, cut off false intersections, and do not lose bypass routes).
   -  `NW_XARDAS_START` (`97,4 м`) falsely crossed cells fall from `2` to **`0`** across all 500 regions.
2. **Determined time frame budget of auto-materialization in `ResidentDistrict::tick()` (`residentdistrict.h`, `residentdistrict_internal.h`, `residentdistrict.cpp`):**
   -  `MaxSpatialBuildsPerTick = 2` and `MaxOverlapRegionsPerTick = 64` constants and `materializeScanCursor` circular cursor reset to `0` when changing `32 м` of the hero rectangle are added (`lastMatLoX..lastMatHiZ`).
   - Even in the worst boundary belt (`60..92 м`, where a `32 м` cell crosses `hero ± 60 м` in all 500 regions with 0 residents inside `60 м`): One frame builds no more than `2` spatial indices (`~0,15 мс`) or scans no more than `64` ready regions (`~0,01 мс`). In the population centers (`FARM`, `MARKET`, `FOREST`), `0..1` regions immediately give `≥ 64` candidates on the first frame.
3. **Delayed single-time `recomputeBounds()` in `PrepareLead` and fast-forward + `collectMassArrivals()` without `std::unordered_map` (`residentdistrict_internal.h`, `residentdistrict.cpp`):**
   - `Timeline(..., bool deferBounds = true)` omits unnecessary recalculation of boundaries to `22:55` and intermediate `noteBoundsForSlot()` within `advance()` during `PrepareLead` and `set time`, calculating the exact post-shift `32 м` borderline **once** in `target` (free of obsolete cells `22:55`) and defiant `trimTemporaryBuffers()` once end-of-life `runPrep`.
   - `Timeline::collectMassArrivals()` replaced `std::unordered_map<Society::Time, size_t>` with flat `std::vector<Society::Time>` + early output at `< MassClocks` + `std::sort` + linear series count (0 node allocations).

---

## 3. Final measurements (before/after)

### 3.1. The stairs 10k / 100k / 1M on `dev-ubuntu` (`society-npc-district-ladder`, teacher + 7 needs + `bodies=8` base `4a9c6e45`)

| Scale/run | `row=1` `pre_wl` | `row=754` `pre_wl` (1-post-shot publish) | `far_idle` `index_bytes` | `post_shift` `index_bytes` | `publish_ns` (without wait) | `worker_ns` (max.) | `peak_rss` | `steady_rss` | The game wall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Base `1M` (`91e0968b5`) | — | — | — | — | `4 427,19 мс` | — | `1 726,0 МиБ` | `1 726,0 МиБ` | `26 с` |
| Wave 1 `1M` (`ed3cb1a0b`) | — | — | — | — | `1 908,47 мс` | — | `1 537,2 МиБ` | `907,5 МиБ` | `15 с` |
| Wave 2 `1M` (`e3f00a119`) | `74,731 мс` | `30,926 мс` (frame `33,05 мс`) | `108,75 МиБ` | `8,50 МиБ` | `0,51 мс` | `153,79 мс` | `1 257,4 МиБ` | `898,5 МиБ` | `15 с` |
| **Wave 3 `1M`** | **`0,045 мс`** (**1 660×**) | **`0,039 мс`** (**793×**, frame **`1,75 мс`**) | **`0,00 МиБ`** | **`0,00 МиБ`** | **`0,46 мс`** | **`101,46 мс`** (`−34 %`) | **`1 173,9 МиБ`** (`−83,5 МиБ`) | **`894,5 МиБ`** (`315,9 Б/жителя`) | **`14 с`** |
| Wave 3 `100k` | — | — | `0,00 МиБ` | `0,00 МиБ` | `0,05 мс` (`wait 0,00`) | — | `651,0 МиБ` (`−7,4 МиБ` to W2) | `620,5 МиБ` (`−3,8 МиБ` to W2) | `7 с` |
| Wave 3 `10k` | — | — | `0,00 МиБ` | `0,00 МиБ` | `0,01 мс` (`wait 0,00`) | — | `596,0 МиБ` (`−2,2 МиБ` to W2) | `596,0 МиБ` | `6 с` |

Key outcomes of `1 000 500` NPC:
- **Start and post-publishing `ensureSpatialIndex()` spikes eliminated completely:** `row=1` `74,731 → 0,045 мс` (**1 660×**), `row=754` `30,926 → 0,039 мс` (**793×**, full-frame `33,05 → 1,75 мс`).
- **Memory:** `peak_rss` reduced from `1 257,4` to **`1 173,9 МиБ`** (**−83,5 MiB** to Wave 2, **−552,1 MiB** to base); in `far_idle` RSS fell `922,6` up to **`840,4 МиБ`** (`−82,2 МиБ`, `index_bytes: 108,75 → 0,00 МиБ`); `steady_rss` — **`894,5 МиБ`** (`315,9 Б/жителя` top-up `10k`).
- **Publication and background:**  `23:00:20` — **`0,46 мс`** (`460 мкс` per 1 million NPC), maximum `worker_ns` — **`101,46 мс`** (`−34 %` to Wave 2; `wait_ns = 17,96 мс` in accelerated lockstep on `dev-ubuntu` at `CPUQuota=600%`).
- **Functional parity:** `near_farm` `resident_interest` (`residents=984 771`, `tested_groups=77 057`, `nearest=94980`), `active_bodies: 0 → 8 → 0`, `native_npcs: 1053 → 1061 → 1053` — **100 % coincidence Wave 2**.

### 3.2. Window 1440p +1M on `ryzen` (`society-npc-1m-windowed`)

- At the time of the task, the `ryzen` host establishes a TCP connection, but is terminated by the exchange of a SSH banner (`Connection timed out during banner exchange`, 4 attempts with timeouts `5–15 с`). Missed window inspection `society-npc-1m-windowed` on `ryzen` separate issue #2065 tagged `долг`.

---

## 4. Parity and contract checks

- All right 7 C++-contracts on Mac (`gothic-society-core-contract`, `gothic-placeindex-contract`, `gothic-scheduler-contract`, `gothic-mechanics-contract`, `gothic-physics-contract`, `gothic-render-rig-test`, `gothic-instance-storage-contract`) + `engine-platform-link`, `engine-rpg-link`, `Gothic2Notr`: **PASS** (`0` compiler warnings).
  - Teacher's logs in `gothic-society-core-contract`: 1 Sut `817 551 Б` (`34 024` Events) 7 Suite `6 830 583 Б` (`284 567` Events) — **100 % casually**.
- `python3 scripts/check.py run`: **PASS** (`21 passed`).
- `python3 scripts/engine_layers.py` and `python3 scripts/debt.py check --base origin/main`: **PASS**.
- **24-clockwork `npc-day-parity`** on `dev-ubuntu` (`.bench/scale-1m-wave3-parity` vs `.bench/npc-day-parity-20261204-101958`):
  - `npc-day.csv` (`70 509 892 Б`): **`cmp` exit 0** (100 % casually).
  - `npc-day-events.csv` (`912 519 Б`): **`cmp` exit 0** (100 % casually).
- Local artifacts of measurement: `.bench/scale-1m-wave3-ladder-{10k,100k,1m}/`, `.bench/scale-1m-wave3-parity/`.
