# Download CPU: the city and the deserted place

Date: 2026-11-25. Status: Measurement removed, one run to place. The goal is to decompose the current frame into CPUarticles in a crowded city and in a deserted place after the infused 25 november optimizations NPC (Society- Planner rare tics of the distant, sleep and waiting without a body PR #1795, #1799) and native rentime v3 (24 november). Measurement feeds D to [forest 8 ms](../../engine/2026-11-16-modern-trees/tree-8ms.md) and continues [ CPU budget study NPC](../../engine/2026-11-24-npc-cpu-research.md).

Budget: 2 place × 1 run (`PERF_REPEAT=1`), one build profiler, one base preparation application, `ryzen.sh setup`. Window time – warming up 300 with + 2 × ~42 from the game; waiting for the queue and preparing the base took about half an hour beyond that.

## Test setup

- `scripts/perf.sh market forest`, `BENCH_HOST=ryzen`, `PERF_WINDOW=2560x1440`, `PERF_VID_RES=0` (full resolution,) `GOTHIC_AI=0` (bridge and AI server turned off), P30 not.
- Ryzen 3950X + RTX 3080, Vulkan, `RelWithDebInfo` + `FRAME_PROFILE` + `APP_CADENCE`. The rays and GI are included in the `RayTracingRule` (rule discrete RTX); ray scene constant, assemblies of TLAS in frames no (`rt_tlas_builds` 0).
-  `ebedc45b5` (origin/main 25 November), source print `4c27ad16980c…`, SHA binary `5014c7ab9be0…`.
-  `fab0e9d2b263…` — native projection v3, 8 catalog, `bc054b4cd9c6`, prepared by `content-convert resolve` from the combined `23627f7b…` base of the same installation. Previous ready-made `d58650965c02` databases are not accepted by the current engine.
- Places: `market` - Khorinis Market at Noon, `NW_CITY_MERCHANT_TRADE_04` Hero, Merchants and Passersby; `forest` — forest road outside the city, `NW_FOREST_PATH_16`, vegetation and long-distance drawing. Seed 73013, 10 from warm-up after teleport, 4 angle on 8 c, normal hours of play.
- Warming up the map: 300 s (ceiling) 52 → 83 °C, SM 1710 → 1785 MHz. Frequency by type - in `report.md` run.

## Summary

1. **Both places are down to the processor.** GPU 4,3–4,4 ms at CPU-work 7,3 ms (market) and 6,8–7,9 ms (forest, species 1–3); GPU  CPU in 0,0–0,2 % frames, `fence_poll` 0,01–0,04 ms.  GPU is available, the frame determines the main flow.
2. **The city is no longer more expensive than a deserted place on the median.**  p50 7,01 ms market, p50 7,12 ms forest (species 1–3: 6,71 / 7,65 / 7,74). 15 november market was more expensive than forest (7,86–7,93 vs 7,37–7,43 ms average). The difference went away with the price of long-range NPC: `npc_simplified_tick` 1,40 → 0,80 ms on the market, `world_logic` 3,13–3,21 → 2,64, `parallel_animation` 1,40 → 1,13.
3. **A deserted place is not zero NPC.**  758 NPC level Simplified (of which 466 native Monsters) vs. 728 (502 native) in the market; Full — 295 against 325. The forest loads with distant monsters and vegetation, the city with neighbors.
4. ** ~7 ms p50 frame fits into the target of 8 ms on home world.** The 8 ms problem lives on a test bench of dense forest of 1 024 firs (GPU 11,3–11,5 ms main stream 9,26 ms,)not in the usual forest outside the city. The D (to remove ~1,3 ms CPU) remains  `encode_main` 2,70 ms vs 1,66 here and 3,96 vs. world tick 3,46.
5. **Forest anomaly is not the work of an engine.** In `forest/view-4`, nine `present` ~1 failures with (total 8,7 s): the window system did not accept frames GPU idle (SM 1223 MHz vs. 1841 on other species). sr. [#1686](https://github.com/kaifaty/GothicAI/issues/1686). Species excluded from comparison CPU.

## Frame

Intervals between sent personnel, MS:

| Place | Staffing | FPS | Mean | p50 | p95 | p99 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| market | 4400 | 137,5 | 7,271 | 7,012 | 8,909 | 10,069 | 17,436 |
| market/view-1 | 1227 | 153,4 | 6,518 | 6,445 | 7,243 | 8,212 | 9,840 |
| market/view-2 | 1163 | 145,5 | 6,875 | 6,765 | 7,836 | 8,874 | 17,072 |
| market/view-3 | 921 | 115,2 | 8,683 | 8,532 | 9,868 | 11,133 | 17,436 |
| market/view-4 | 1089 | 136,1 | 7,346 | 7,246 | 8,175 | 9,193 | 14,025 |
| forest | 4416 | 109,5 | 9,131 | 7,118 | 8,638 | 9,930 | 1010,293 |
| forest/view-1 | 1173 | 146,7 | 6,815 | 6,710 | 7,835 | 8,594 | 9,901 |
| forest/view-2 | 1028 | 128,5 | 7,780 | 7,648 | 8,889 | 9,878 | 16,028 |
| forest/view-3 | 1017 | 127,1 | 7,865 | 7,743 | 9,045 | 10,608 | 13,738 |
| forest/view-4 | 1198 | 73,4 | 13,631 | 6,122 | 7,215 | 30,960 | 1010,293 |

GPU (command buffer)time: mean/p50/p95 4,446 / 4,162 / 6,274 ms; forest 4,295 / 4,259 / 5,156 ms. The most expensive GPU-view is the /view-3 (6,20 ms), but there CPU 8,67 ms is longer. Average CPU work attempts: 7,258 ms market, 9,117 ms (forest with dips view-4;  1–3 — 6,80 / 7,77 / 7,86 ms).

## Breakdown of CPU by zone

Average MS per frame across the site. Zones are nested `tick` = `world_logic` + `prepare` + `physics` + `sync` + Remains; `finish_step` contain `parallel_animation`; `encode` contain `encode_main`/`shadows`/`post`/`water`. Interest rates do not add up.  `npc_anim_*` Zones – The amount of time pool workers spend (parallel) wall-time; wall-time passageway, `animation_npc_pass` and `parallel_animation`.

| Zone | market | forest | Purpose |
|---|---:|---:|---|
| tick | 3,680 | 3,457 | full-time |
| — world_logic | 2,644 | 2,488 | logic of world and NPC |
| — npc_full_tick | 1,115 | 0,854 |  NPC level tics Full |
| — npc_simplified_tick | 0,798 | 0,881 |  NPC level tics Simplified |
| — interactive_tick | 0,355 | 0,370 | interactive |
| — npc_policy | 0,158 | 0,181 | policy npcNear |
| — npc_pre_tick | 0,055 | 0,061 | simulation levels, fighter tags |
| — triggers_tick | 0,035 | 0,036 | triggers |
| — npc_perception | 0,020 | 0,001 | perception |
| — npc_tick_near | 0,023 | 0,011 | near-trigger |
| — prepare | 0,433 | 0,447 | ragdolling |
| — physics | 0,496 | 0,413 | step Jolt |
| finish_step | 1,258 | 1,362 | animation and camera before drawing |
| — parallel_animation | 1,130 | 1,238 | posture, wall-time |
| — animation_npc_pass | 0,766 | 0,847 | passageway NPC bullet-proof, wall-time |
| — interactive_animation | 0,205 | 0,212 | object animation |
| — melee_shadow | 0,129 | 0,148 | close-battle-shade |
| encode | 2,034 | 2,005 | frame-play |
| — encode_main | 1,690 | 1,656 | mainland |
| storage_commit + storage_pack | 0,490 | 0,525 | buffering |
| present | 0,121 | 2,095* | frame-play |
| fence_poll | 0,010 | 0,040 | slot-waiting |

\* Forest: `present` 2,095 ms - average with nine second dips view-4; on the 1–3 and `present` 0,11–0,13 ms. Without failures CPU-work of the forest ≈ 7,1–7,9 ms.

The sums of workers of long-range poses (parallel, do not add up to wall-time): `npc_anim_simplified_far2_in` market 3,180 /forest 4,025 ms `npc_anim_full_far2_in` 1,382 / 1,649 ms. In the forest of long-range poses more: 206,6 calls `simplified_far2_in` per frame vs. 172,7 on the market.

## Composition of NPC and counters

Per frame (average by location):

| Counter | market | forest |
|---|---:|---:|
| npc_full | 325 | 295 |
| npc_simplified | 728 | 758 |
| npc_simplified_native (monsters) | 502 | 466 |
| npc_simplified_ticked | 266 | 271 |
| npc_simplified_deferred | 462 | 487 |
| npc_idle_wheel_deferred | 285 | 259 |
| npc_anim_deferred | 725 | 695 |
| npc_tail_shadow | 335 | 364 |
| npc_tail_full | 0 | 0 |

The rule of rare tics works: 728–758 Simplified ticks 266–271 per frame, the rest are postponed;  Society waiting wheel holds 259–285 NPC. The tail plan of animation in these places was not outdated (`npc_tail_full` 0). There are no level transitions in frames (`npc_tier_transitions` 0) - the hero is standing, the camera is fixed.

Frame geometry: 684 Thousand Triangles / 81,8 draw calls,  544 thousand forest / 79,5 (all aisles, counter Vulkan). GI- 37,9 thousand live on the market, 41,1 thousand in the forest;  11,9 / 6,4 traces per frame.

## Comparison with previous measurements

 15 control November (same test bench, Ryzen, 2560×1440, 2 repeat, `quiet`, magazine [performance.md](../../../docs/performance.md)):

| Article, MS/frame | 15 november, market | now, market | 15 november, woods | now, forest (species 1–3) |
|---|---:|---:|---:|---:|
| frame, mean | 7,86–7,93 | 7,27 | 7,37–7,43 | 6,8–7,9 |
| world_logic | 3,13–3,21 | 2,64 | — | 2,47–2,58 |
| npc_simplified_tick | 1,40 | 0,80 | — | 0,87–0,93 |
| npc_full_tick | 1,02 | 1,12 | — | 0,85–0,89 |
| parallel_animation | 1,40 | 1,13 | — | 1,03–1,65 |

Table "Our Original Profile" [ CPU budget research NPC](../../engine/2026-11-24-npc-cpu-research.md) (Forest/Market): Tick NPC 2,07 / 2,25 → Now 1,74 / 1,91; posture 0,87 / 0,89 → 0,85 / 0,77.

Disclaimers: between NPC infused and optimization controls, and v3 (24 November) – the contribution of each individually does not share this run. One run-in to place: repeat scatter unknown, small differences (tenths of ms) read as noise.  GPU warming up between series is different; frequency of the type of this route, in `report.md`.

## Anomaly forest/view-4

Nine frames with `present` 700–1001 midway 6,9 and 15,0 in kind (total 8,71 s); other 1189 frames of the form - `present` 0,115 ms on average. The beat of the world and the recording of commands in these frames are normal (tick 4,6–5,7 ms, encode 1,7–2,0 ms). GPU at this time, idle: the average frequency of SM type 1223 MHz vs. 1832–1854 on 1–3, 6223 vs. 9501 MHz. The repeat value of ~1001 ms is similar to the second wait timeout in the display path when the window system does not take frames (curled/inactive window under Xwayland, sr. [#1686](https://github.com/kaifaty/GothicAI/issues/1686)). The testbed detector did not work: FPS of the 73 type, threshold - below 2 FPS two intervals in a row. The reason is not exactly established;  CPU is a market with no forest and no forest view-4. There was no restart of the test bench (`stall_restarts` 0).

## Attitude to the objective of 8 ms

 8 ms target over full frame median adopted by 25 November for `perf-trees` (1 024 Eat, pilot included, TAAU 1280×720 → 2560×1440). The real measurement is the native world without a set of oils and full resolution 1440pIt is not directly compared, but it is the processor part:

- The main stream here is ~7,3 ms (market) and ~7,1–7,9 ms (forest) vs. 9,26 ms in a heated dense forest. The difference is mostly `encode_main` (1,66–1,69 against 2,70 ms - choice LOD and wind boxes at 1 024 firs) and world tacte (3,46–3,68 vs. 3,96 ms).
-  D 8 ms (to remove ~1,3 ms CPU outside the render of trees) is not closed by this measurement  CPU articles of the native world already give a frame inside 8 ms, and the ceiling of a dense forest creates spruce. The closest candidates there are `encode_main` and the world's tick; in the home world the largest articles are NPC (1,9 ms market / 1,7 ms forest), command recording (2,0 ms) and posture passage (1,1–1,2 ms wall).
- GPU home world 4,3–4,4 ms - reserve up to 8 ms is; limiter — CPU.

## Limitations

- One run per place, no repetitions: noise not estimated. Second run-up – only if the decision will depend on the difference less than the known noise; there are no such solutions yet.
- AI server and bridge turned off (`GOTHIC_AI=0`): the price of conversations, server perception and P30 is not included in the frame. In live game, the city adds server work to Mac and calls to models; this measurement is just an engine.
- Mac not measured: the frame rests on GPU (Metal), and the breakdown of CPU is different.  Mac diagnosis requires separate run.
- "A deserted place is" a forest road outside the city: there are no people nearby, but the 758 far NPC (466 monsters) in the world live. The NPC zero points in 60 m were measured separately ([pause-check](../../../docs/world-streaming-npc.md)).
- Camera fixed; the moving camera (`market-walk`) was not filmed.
- Forest configuration – home world without a tree pilot (`tree_bough_*` counters zero); numbers of dense forest live in the 8 ms.

## Data

- Run: `.bench/perf-20261125T144038Z-44659/` (outside git): `report.md`, `report.json`, in places `frameprofile.csv`, `appcadence.csv`, `game.log`, `events.jsonl`, `gpu.csv`, metadata.
- Archive with reconciliation: `/mnt/shared/gothic-ai/perf-stand/runs/perf-20261125T144038Z-44659/` on Ryzen.
- Report recounted without play: `python3 scripts/perf_report.py run .bench/perf-20261125T144038Z-44659`.
- Base: `fab0e9d2b263…` in Ryzen cache and storage `/mnt/shared/gothic-ai/base/`; combined source `23627f7b…` - in cache Mac.