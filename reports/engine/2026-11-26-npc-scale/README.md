# The Life of a Million NPC: The Residual Price of Peace When Hero One

Date: 2026-11-26. Status: study and measurement plan. Code `main` `8fe6f6039`.

The goal of the user "is to see how well we handle a situation where the world simulates the life of a million people NPCThere is no one next to the hero". This is a measurement of the margin of scale, not an optimization of the urban goal of 8 ms: CPU cities / market eat near active Full-tier NPC ([D4](../2026-11-26-society-profile/README.md)), a million distant - another question. It is explicitly stated in the [ 24 in November](../2026-11-24-npc-cpu-research.md#what-does-the-work-goal-look-like)"target architecture: With the growth of the total world population with comparable activity, we separately measure the residual price of background events and the personnel price of the near zone.".

## What is already known (standard with numbers)

- Daily parity: 1052 NPC, 1440 play-minute 875 s wall (headless lockstep,  33 ms → 2,62 million frames → ~0,33 ms / frame on average across all zones). Upper estimate of price NPC ≤0,32 μs/frame per NPC.
- D4: long-range idle-tic in the city ~5 μs (0,008 ms / 1,66 skip), but this is the price with native peg in full frame; in a screenless day, the average is cheaper. The range of 0,2–5 μs estimates - the ladder will give an exact number.
- Cadence it does not facilitate screenless bench: in 33 ms ≥ 33 ms period, each NPC ticks each frame (`common/world/npcsimtick.h`). In a live game with 8-MS frame cadence smears far-off personnel - the personnel price of the far there is below the benchmark.
- Resources Ryzen 3950X, 30 GB RAM (gq profile gives applications up to 20 GB); dev-ubuntu —  12 GiB RAM and 6 vCPU screenless ceiling for all applications.
- Memory on NPC: 10–20 KB score ( `Npc` + VM instance `INpc` + pose/animation + inventory + controller). Million ≈ 10–20 GB: will hit the ceiling dev-ubuntu, Ryzen will get close to the junction. The exact slope will give the ladder `memory_peak` gq.
- Spavn: creating NPC from a database record – tens of mx ([D3b](../2026-11-14-npc-data/README.md#summary-d3b)); search for `findPoint` — `lower_bound` by sorted index (`waymatrix.cpp:202`), O(log n), spawn not quadratic.

## How Others Solve It and the Traps

- Kingdom Come: Deliverance 2 —  2400 NPC and levels of AI detail (GDC, [report](https://gdcvault.com/play/1035718/Supporting-Thousands-of-NPCs-in)); Assassin's Creed Unity — extras with cheap movement with spatial partitioning and a pool of full NPC near the player (GDC 2015); S.T.A.L.K.E.R. — two simulation modes with the ~150 m boundary. Everyone scales the **vigorous** zone pool, and the background is cheaper; our question is the price of the background with an increase in the number of.
- Content Trap: The World Is Designed for ~1000 NPC (2417 Calls, Placement, and Points Under Them). Million on the same content – pathological queues for routine points (hundreds of NPC per bed / bench). This is part of the answer "how do we cope" and not a bench defect: the degeneration of life is recorded by the histogram, not silenced.
- Measurement Trap: `npcday` magazine polls every NPC each tick (`npcdayjournal.cpp`, `tick`) and writes a line in NPC – a million it would be the main price of the frame and distort the measurement. So we measure a million without him.

## What our engine and tools can do (by code)

- `NpcSimTiers::Stats` (`common/world/npcsimtier.h`): cumulative MS tics Full/Simplified, tic numbers, transitions, FP resolutions, graphs fallback — `probeFields()`. Always stored, no assembly flag is needed.
- `wait <мс>` —  **playful** time window (`testbench_control.cpp:91`) – the world continues to tick.
- `memory_peak`, `swap_peak`, `oom_kill` —  cgroup in gq, memory without engine code.
- Spawn: `World::addNpc(symbol, pos)` and ray Earth-based binding – team pattern `arc` (`testbench_archery.cpp:458`); `forEachWayPoint` gives all the points.
- Space: No mass spawn team distributed across a map (arc puts around the hero), and no single-pass histogram of life. And add them.

## Approach

New bench command `npcscale` (layer tools, `common/testbench_npc_scale.cpp`):

- `npcscale <count> [spread cm 2000] [symbols=CSV]` — puts `count` NPC over waypoint cards (cyclically, without water, etc. outside the radius of 150 m from the)hero, jitter within `spread`, ray to the ground. Symbols by default - peaceful inhabitants with native routines: `BAU_904_BAUER,BAU_951_HILDA,BAU_950_LOBART,VLK_451_BUERGER,VLK_452_BUERGER`. Prints wall-MS spawn and the number of delivered.
- `npcscale stats <label>` — one pass on all NPC: `probeFields()` scores, histogram of current ZS states, distribution of order indices, dead/down, game time → `npc-scale-<label>.json` in the output folder.

 `scripts/bench/npc-scale.bench` (`# @headless`): seed, `cheat god`, `world-check NEWWORLD.ZEN`, hero One in the `NW_XARDAS_TOWER_VALLEY_091` Valley (as in parity), `npcscale stats start`, `npcscale N`, `wait <окно>` (play time), `npcscale stats end`. Base file - step 10k/10 minute; for 100k and 1M the runner makes a script replacement count and windows (bench.sh takes the path to the file,)the options are outside git.

Staircase: **10k** (10 game minutes window) → **100k** (5 minutes) → **1M** (2 minutes). host — dev-ubuntu; if a million does not fit into the 12 GiB, the spare Ryzen (20 GB) or fix the wall and extrapolate by tilting the stairs. Announcement of the screenless bench memory received a `BENCH_MEM` hook (6 GB default does not change, `scripts/ryzen.sh`, test `test_ryzen.py`); application time - staffing `RYZEN_MAX`.

## Acceptance (which is considered a response)

At each stage: wall spawn, `memory_peak`, average MS/frame (wall /game time), cumulative MS tics across dashes and residual price for NPC, histogram of life at the start and finish (go/sleep/stand, distribution ZS; degeneracy of queues for points - a fact in the report).

Million verdict: does the price of the frame where the price sits fit from (memory shacks, sorting, perception, physics). If it does not fit, the maximum step and extrapolation. No changes to the game paths: bench-only team, daily parity is not required;  `check.py` for modified files and CI.

## Budget for runs

- 1 sanity- Mac (100 NPC, ~1 min) – team working, world not falling.
- 3 run-up dev-ubuntu: 10k ~2–3 min 100k ~5–10 min 1M ~20–60 spacious; the first run includes a single engine assembly on the host (~15–25 min, 6 threads, without ccache). Total ≤2 hour queue. Repeat step - only if the numbers are ambiguous (OOM vs. wall), with a separate entry in the journal.
- Memory of the application: screenless bench announces 6 GB; for the 1M — `BENCH_MEM=12G` (dev-ubuntu profile ceiling) stage, and `RYZEN_MAX=90m`. If 1M does not fit into 12 GB - spare Ryzen (`BENCH_HOST=ryzen`, profile 20 GB) or fix the wall.

## Limitations

- Million on ~1000 NPC content: Life degenerates in queues for points; bench measures the engine, "not the million lives right".
- Screenless lockstep: `wait` counts nominal 33-MS frames, but world watches under load get wall-derived dt; the personnel price of long-distance in a live game (8 ms, cadence, graph movement on waynet) is below the benchmark.
- dev-ubuntu: 6 vCPU applications – parallel passage of poses is limited; the numbers are from this test bench.
- The simultaneous start of N of the layman in 08:00 sends everyone to the points of order at once - peak load "all go at the same time"; in the living life, the phases of the orders are smeared. Spavn is out waynet (Jitter) graph fallback the physical movement of the walkers is part of the price of the bench, the share is visible by the `npc_graph_fallback_*` in stats.

## Measurement log

- 2026-11-26, set-up 1: 10kwindow 10 game minutes `RYZEN_MAX=40m` — **timeout (exit 124)**, window not finished and 45 min wall. spawn 10000/10000 for 3103 ms (0,31 ms/NPC), 4450 waypoint's. `memory_peak` 2,29 GB (with page cache), `oom_kill` 0.  game.log 3093 `npc_graph_fallback_ground` Events – Coming Ordinary Confirms Physics. Estimation of frame price at 10k ~150 ms (window 18000 staffing is not in 2700 s) - an order of magnitude higher than the extrapolation of parity (0,33 ms/frame at 1053): affects the simultaneous transition of the entire population to the points of routine and physical movement instead of the graph.
- Solution: the windows of the stairs are shortened to a fixed number of frames (10k ~1000 personnel 100k ~200, 1M ~100) - sufficient for a stable average price of ticks;  `RYZEN_MAX` ceiling raised at actual price.  1 is included in the budget as a diagnostic test.
- 2026-11-26, set-up 2: 10kwindow 33000 playful MS `RYZEN_MAX=20m` again timeout. Actual step lockstep ~14,5 ms (game_ms/tick over game.log), window ≈2300 frames;  20 min wall passed ~1167 tics → **~1,0 s/frame 10k** (stable between sets  1 's approach gives 2634 tick for 45 min). Price - simultaneous transition of the entire population to the points of physical movement (`reason=Simplified ground` in the middle of the year graph fallback).
- Solution 2: stage 10k and 30k with  1500 game ms (~100 frames, 2–6 min wall); pair-length 10k/30k;  1M step - extrapolation if the slope does not leave a chance (profile dev-ubuntu 12 GB, Ryzen 20 GB).  2 approach included in budget.
- 2026-11-26,  3: **10k finished** (exit 0, 907 s wall,  `wait 1500` = 45 frame window) **30k — timeout** on 25 min (window not finished, memory peak removed).  LTO `421a083f370b`, `fab0e9d2`, dev-ubuntu, 4 application stream.  1 (~150 ms/frame) is updated: it was an early phase; fixed price ~20 s/frame. Budget exhausted (~2,5 h queue against declared ≤2 h): further runs - only with the consent of the user.

## Result

Protocol: fresh NEWWORLD 08:00, hero one in the valley, 5 peaceful symbols with native routines  4450 waypoint spawn with jitter ±10 m, outside 150 m from the hero.

| Step | spawn | Peak Memory (gq, with cache) | The price of the frame | Status |
|---|---|---|---|---|
| 100 (Mac sanity) | 32 ms | — | ~1 ms/frame (1153 NPC) | exit 0 |
| 10 000 | 3,1 s (0,31 ms/NPC) | 2,14 GiB | early phase of ~1 s, established **~20 frame** | exit 0, window 45 staff |
| 30 000 | ~9 s | ≥5,07 (GIB rise kill) | >15 frame | timeout 25 min |
| 1 000 000 | ~5 mines (extrapolation) | **≥150 GB** (extrapolation) | ≥1800 s/frame linear, degeneration superlinear | not started: memory wall |

Breaking the window 10k (delta stats start→end, 45 of personnel, 11 053 NPC):

-  NPC tiki on the main stream Full 116,4 with + Simplified 781,3 with = **897,8 c for 45 frames → 19,95 c / frame** (Full 2,59 c Simplified 17,36 s). On NPC ≈1,8 ms/frame - vs. ≤0,32 µs/NPC at daily parity (difference ~6000×).
- `npc_graph_fallback_ticks` 129 750 (cumulatively), cause of `Simplified ground`: spawn outside waynet, graph support not confirmed, going into physical motion.
- Life came to class ZS_SMALLTALK 4056, ZS_STAND_GUARDING 2056, ZS_SIT_CHAIR 2007, ZS_COOK_STOVE 2006 (at the start - ZS_MM_RTN_ROAM 391 in native animals). No dead or shot down (3/3).
- **Price goes up inside the run:** early-phase ~1 s/frame (input 1: 2634 frame-by-frame 45 mines) well-established ~20 s/frame (input 3). Growth - as the population converges to common points of order: queues for objects / points, smalltalk pairs, repeated attempts of armor.
- Memory tilt: (5,07 − 2,14) GIB/ 20k ≈ **≥150 KB/NPC** (lower estimate 30k still allotted kill). Million ≈ ≥150 GB vs. 30 GB of physical Ryzen and 12 GB profile dev-ubuntu.
-  lockstep step under load: `wait` counts nominal 33 ms frames world clocks get wall-derived dt (in the window 10k ~483 ms/frame); the game time is on ~2,4% from wall.

## Verdict

**One million people NPC impossible 2–3 orderly both-axes.** Memory: ≥150 KB/NPC → ≥150 GB per million (ceiling of the test bench 12–20 GB physical memory Ryzen 30 GB). CPU: even linear extrapolation gives ≥1800 s/frame, and the degeneration of queues beyond the ordering points is superlinear. The practical ceiling of this protocol is ~10kboth ~20 s/frame in the established phase.

Cheap long-distance (graph movement on waynet, cadence, LOD postures) where the daily parity holds ~1000 NPC at 100×real time Not what this benchmark measures: a simultaneous start-up of the entire population outside waynet sends everyone into physical motion and in line for common points. This is the worst case of "life" and not the typical one. Possible next steps (separate tasks, according to the user’s decision): decomposition of 20 with zones frameprofile (motion / perception / armor), the option of spawn exactly by waynet (cheap graph path), parsing the 150 KB memory/NPC.

Artifacts: `/Users/kaifat/.local/share/gothic-ai-main/npc-scale-bench/` (`ladder-10k-c/` — stats start/end, bench.log, game.log, report; `ladder-30k/` — partial; `ladder-10k/`, `ladder-10k-b/` — set-up 1–2; `sanity2/`; scenarios);  gq dev-ubuntu `~/gothic-ai/queue/journal.jsonl` (memory_peak).
