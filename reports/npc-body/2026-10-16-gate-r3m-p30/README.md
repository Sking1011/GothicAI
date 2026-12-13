#  9.2–9.3: R3m and P30 in full procedure gate

16 october 2026, Ryzen 9 3950X. Round weights on a mixture of geometries (R3m, `af012975…`) and first
run-through PPO (P30, `edcb77c3…`) have passed all phases gate v16 in realtime. They are compared to BC weights
gate (`e9a605…`)  R3u ([run-off](../2026-10-16-r3u-gate/README.md)) in the same scenarios.
 P30 played and 64 + 64 delayed duels in realtime (open arena and wall) with verification
lockstep.

**Outcome. Both models pass all gate thresholds, neither phase is worse BC.** P30 — best-selling
gate: screening- 20 duels from 20 s HP 280 (BC — 232, R3u — 251, R3m — 254),  HP is better than BC in 13
 20 duels and no worse in any. Delays at BC level, although the network is the same in size. For R3m
it took one reader deviation (below), for P30 - none.

## What's going on

- ** `stage9-rt-eval-v3` (R3m) runs and `stage9-rt-eval-v4` (P30).** How
  [`stage9-rt-eval-v2`](../2026-10-16-r3u-gate/README.md):  gate code and configurations are the same, modified
   GRU and the name of the run ([v3](../../../evals/npc-body/stage9-rt-eval-v3/),
  [v4](../../../evals/npc-body/stage9-rt-eval-v4/)). Hashes of frozen policy modules, MLP,
  normalizer and runner (`f41d2711…`) coincide with run R3u. Phase: setup, shadow, realtime
  (24) realtime-reaction (6), load (4 NPC in one world), screening (240
  episodes on 20 fresh seed 251–367).
- **Ryzen shared with other sessions.** Each phase is waiting for a common lock `body-simulation.lock`And bye
  it's coming, nothing else works on the machine. So that the phases are in a common queue, not
   lock blockers, `body-bc-remote.sh` now allows you to wait up to 10 hours
  (`GOTHIC_BODY_LOCK_WAIT_SECONDS`, no more than 60 s).
- **No preregistration**,  R3u: Comparison, not tolerance. Thresholds and readers of gate apply
  [`body_stage9_gate_compare.py`](../../../scripts/body_stage9_gate_compare.py).
- **Repeatability.** Native-episodes of all phases coincided with gate v16 to the millisecond: 94 from 94 in both
  run-off. MLP match 90 from 94 episodes (R3m) and 91 from 94 (P30). Only repetitions are diverted
  realtime-loads with four NPC controlled: they do not repeat even within a single run.

## Rejection of the reader for R3m

The gate reader checks each observation that came over the wire with the engine log, with a tolerance 2 ULP
circularly RapidJSON. In the R3m load of the 7416 transmitted strings, one number is out of tolerance:
`target.yaw_error_rad = -9.409990119058076e-07` in the journal, `…079e-07` on the wire, 3 ULP. Number
the same in all four GRU reps, it is a double print and parse error, not a policy error.
The comparison for R3m is calculated with the tolerance of 3 ULP (`--wire-max-ulps 3`), and this is recorded in his
`compare.json` as `reader_deviations`. P30 passed through gate.

## Thresholds gate

| | BC (gate v16) | R3u | R3m | P30 | Threshold |
|---|---:|---:|---:|---:|---:|
| Normal realtime: neural control (min) | 1,0 | 1,0 | 1,0 | 1,0 | ≥ 0,95 |
| — model step p95, ms | 1,24 | 1,30 | 1,38 | 1,19 | ≤ 5 |
| — collector → send p95, ms | 1,77 | 1,69 | 1,57 | 1,63 | ≤ 20 |
| — observation → arbitration p95, ms | 3,04 | 3,03 | 9,99 | 2,88 | ≤ 100 |
| Protective response: collector → send / obs → arbitration p95, MS | 6,78 / 8,46 | 6,51 / 8,05 | 6,64 / 8,26 | 7,07 / 8,63 | ≤ 20 / ≤ 100 |
| Block after swing, play MS (hit window) | 66 (166) | 66 (166) | 66 (166) | 66 (166) | window-wise |
| The load 4 NPC: neural control (min) | 0,989 | 0,993 | 0,994 | 0,986 | ≥ 0,95 |
| — model step / collector → send / obs → arbitration p95, ms | 1,14 / 3,72 / 5,98 | 1,13 / 3,66 / 5,49 | 1,09 / 3,55 / 5,41 | 1,11 / 3,71 / 5,68 | 5 / 20 / 100 |
| Runtime fallback | 0 | 0 | 0 | 0 | 0 |
| Screening: success against native, p.p. (duel) | +55 | +55 | +55 | +55 | ≥ −15 |

Delays – maximum p95 on GRU episodes.  R3m in ordinary realtime observation → p95 arbitrage before
10 ms vs 3 ms in the rest, it's far from the threshold in 100 ms. The phase went on in the afternoon when Ryzen
other sessions were also used.

## Script behaviour gate

| | BC | R3u | R3m | P30 |
|---|---:|---:|---:|---:|
| Realtime, famous duels (seed 223, both sides) | 2/2, HP 259, 12,6 s | 2/2, HP 300, 12,1 s | 2/2, HP 300, 10,5 s | 2/2, **HP 300, 8,7 with** |
| Realtime, distance/Attack/Neutral Block | 2/2 · 2/2 · 0/2 | 2/2 · 2/2 · 0/2 | 2/2 · 2/2 · 0/2 | 2/2 · 2/2 · 0/2 |
| Realtime, pre-reaction | 2/2 | 2/2 | 2/2 | 2/2 |
| Screening, distance/attack/block | 20/20 · 20/20 · 20/20 | 20/20 · 20/20 · 20/20 | 20/20 · 20/20 · 20/20 | 20/20 · 20/20 · 20/20 |
| Screening, duel | 20/20, HP 232, 13,6 s | 20/20, HP 251, 12,5 s | 20/20, HP 254, 13,0 s | 20/20, **HP 280, 10,4 with** |
| —  BC is better than HP and worse | | 5 / 1 | 6 / 0 | **13 / 0** |
| Screening, duels (251, 277, 311, 347): HP | 230 · 294 · 230 · 230 | same | same | **300** · 294 · **300** · 230 |

A neutral block, as before, does not solve any model. BC the limit is in 5, the rest
just kill the enemy: P30 for 4,5 s, the enemy remains with the enemy 0 HP.

In the screening problem, "the distance of" P30 hits (`attack_right`) in some cases after convergence
average 281 HP instead 300. The task is counted, and BC also beats in realtime cases
distance. But P30 learned only duels, and the task of distance, he apparently distinguishes worse than the previous ones
model. In the attack task, P30 strikes faster (0,17 vs. 0,27 c) and stronger (at the opponent 249 HP
instead 265).

## duels in realtime: P30

Same ones 64 deferred duels (seed 90000–90063), in an open arena and at the wall, by driver gate in
realtime with an isolated generator, such as R3u and R3m. BC, R3u  R3m from the previous series
([open-minded](../2026-10-15-round3-film/README.md#realtime), [wall](../2026-10-16-r3u-gate/README.md),
[R3m](../2026-10-16-mixed-geometry/README.md#realtime)).

| | BC | R3u | R3m | P30 |
|---|---:|---:|---:|---:|
| Open Arena: Winnings | 63/64 | 64/64 | 64/64 | **64/64** |
| — HP from 300 | 226,6 | 275,3 | 271,8 | **294,0** |
| — damageless | | | 32 | **55** |
| — win-win | 14,6 s | 11,7 s | 11,9 s | **10,0 with** |
| — rejected | 0 from 1678 | 0 from 1348 | 0 from 1361 | 0 from 1136 |
| By the wall: wins | 61/64 | 63/64 | 64/64 | **64/64** |
| — HP from 300 | 260,7 | 271,9 | 272,3 | **282,5** |
| — damageless | 27 | | 34 | **43** |
| — win-win | 11,4 s | 11,0 s | 11,1 s | **9,9 with** |
| — cliff-head | 2 | 1 | 0 | 0 |
| — rejected | 0 from 1285 | 1 from 1193 | 1 from 1215 | 1 from 1057 |
| Fallback | 0 | 0 | 0 | 0 |

 R3m → P30 in the open arena ΔHP +22,2, at the wall +10,2; R3u → P30 +18,6 and +10,6 (against the wall
0 / 1 win-win); BC → P30 at the wall 0 / 3, ΔHP +21,8. The difference is insignificant 64
in duels, all strong models almost always win.

The only P30 team rejected was dueling against the 90061 wall: the team came after a newer team
observation (`stale_observation`, known to fail realtime). Duel won with 294 HP, share of neural
 0,941 (16 of 17 solutions) is the same as in the 90025 duel R3m.

**Lockstep against realtime.** Collector on Ryzen repeated 128 duel lockstep with
`--keep-journals`
([`body_schedule_equivalence.py`](../../../scripts/body_schedule_equivalence.py)). Open
arena ticks in tick matched 64 from 64.  63 matched 64 and 90061 split at the wall
rejected team and missed realtime polls, with the same outcome. Lockstep-estimation of P30
[report PPO](../2026-10-16-ppo/README.md) transient realtime.

## Decision on weights

 gate can be used to promote R3m and P30: thresholds are passed, no phase is worse BC. P30
stronger than others wherever measured: phases gate, 2048 fresh duels in the lockstep
([report PPO](../2026-10-16-ppo/README.md)), 128  realtime duels, duels against their versions.
**Decision (17 in)October: The user did P30 working model of the stage 9 instead BC gate v16.** Do
integration into the game (steps 10–11) it only means what weights are taken as a basis for the next and the next steps of the game
comparison. Weights – `~/gothic-ai/body/models/p30` on Ryzen and dev-ubuntu, reference `models/working`.

The P30 weaknesses remain the tasks for the following runs: monotonous style (KL to BC 0,68, no
side- and block-leaving) and strikes in the "distance task".

## Limitations

- This is a gate comparison, not preregistered gate: it has no 8 score.
-  gate is the enemy everywhere native AI. The force against its versions is only tested in lockstep (report PPO).
- Gate screening it is in lockstep schedule gate (start 2 tick), not in the schedule of the collector.
- The load on Ryzen is considered without service traffic (`remote_host_not_measured`), as well as in the gate v16.

Data on Ryzen: `~/gothic-ai/body/data/stage9-rt-eval-v3`, `stage9-rt-eval-v4` (phase gate),
`~/gothic-ai/body/rl/gate-compare-v3/compare.json`, `gate-compare-v4/compare.json`,
`~/gothic-ai/body/rl/rt-duels-v2` (`p30`, `p30-wall`, `compare-*-p30*.json`),
`~/gothic-ai/body/rl/v3-p30-rtcheck-{open,near_wall}`. A brief summary — [summary.json](summary.json).
