#  9.2: R3u in full procedure gate

15–16 october 2026, Ryzen 9 3950X. Third round weights self-imitation (R3u, `23758d61…`)
completed all phases of gate v16 in realtime and compared with BC-weights gate (`e9a605…`) in the same scenarios.
 64 wall duels in realtime for both models.

**Outcome. R3u passes all gate thresholds without any comments and in no phase is worse BC.** Delays,
the share of neural control, the block reaction and the load 4 NPC - at the level BC. Screening-duel
20/20, including four. The 2 round last time broke off on one of them. In 64 duels
 R3u won the 63 (BC 61), HP 272 against 261. One duel against the wall looks like a weak spot
(below).

## What's going on

- **Run `stage9-rt-eval-v2`.** The gate code and configuration are the same as in
  [`stage9-rt-eval-v1`](../2026-10-15-stage9-realtime/README.md) (and there, like in gate v16).
  Only GRU and run name changed
  ([`evals/npc-body/stage9-rt-eval-v2/`](../../../evals/npc-body/stage9-rt-eval-v2/)). hash
  frozen policy modules match bindings gate. MLP and normalizer from BC. Phase:
  setup, shadow, realtime (24 known cases,) realtime-reaction (6), load (4 NPC in one case
  ) screening (240 episodes in lockstep schedule gate on 20 fresh seed 251–367; rounds
  self-imitation played seed 30000–52015). All phases took 33 minutes.
- **No preregistration.** As with the 2 round, this is a comparison, not an admission. Readers and thresholds gate
  apply [`scripts/body_stage9_gate_compare.py`](../../../scripts/body_stage9_gate_compare.py).
- **Runner** — current `f41d2711…` build (9 step flags are turned off by default). Native-episodes
  all phases coincided with gate v16 to milliseconds (94 from 94), MLP — 92 from 94. Two MLP episodes
  the loads diverged: the phase goes into realtime with four NPC controlled, and the repetitions vary
  even within a single run (BC gate v16 has one out of four GRU repeats diverged).
- **Duels by the wall.** There are four in gate, that's not enough.  64 duels with seed, parties and other
  distances that are [delayed realtime series](../2026-10-15-round3-film/README.md#realtime), but
  geometry `near_wall` (`body_stage9_realtime_duels.py config --geometry near_wall`).
   gate Driver in realtime, Insulated Generator, Phase Limits gate.

## Thresholds gate

| | BC (gate v16) | R3u | Threshold |
|---|---:|---:|---:|
| Normal realtime: neural control (min) | 1,0 | 1,0 | ≥ 0,95 |
| — model step p95, ms | 1,24 | 1,30 | ≤ 5 |
| — collector → send p95, ms | 1,77 | 1,69 | ≤ 20 |
| — observation → arbitration p95, ms | 3,04 | 3,03 | ≤ 100 |
| Protective response: collector → send / obs → arbitration p95, MS | 6,78 / 8,46 | 6,51 / 8,05 | ≤ 20 / ≤ 100 |
| Block after swing, play MS (hit window) | 66 (166) | 66 (166) | window-wise |
| The load 4 NPC: neural control (min) | 0,989 | 0,993 | ≥ 0,95 |
| — model step / collector → send / obs → arbitration p95, ms | 1,14 / 3,72 / 5,98 | 1,13 / 3,66 / 5,49 | 5 / 20 / 100 |
| Runtime fallback | 0 | 0 | 0 |
| Screening: success against native, p.p. (duel) | +55 | +55 | ≥ −15 |

Delays – maximum p95 on GRU episodes.

## Script behaviour gate

| | BC | R3u |
|---|---:|---:|
| Realtime, famous duels (seed 223, both sides) | 2/2, HP 259, 12,6 s | 2/2, **HP 300**, 12,1 s |
| Realtime, distance/Attack/Neutral Block | 2/2 · 2/2 · 0/2 | 2/2 · 2/2 · 0/2 |
| Realtime, pre-reaction | 2/2 | 2/2 |
| Screening, distance/attack/block | 20/20 · 20/20 · 20/20 | 20/20 · 20/20 · 20/20 |
| Screening, duel | 20/20, HP 232, 13,6 s | 20/20, **HP 251**, 12,5 s |
| Screening, duels (251, 277, 311, 347) | 4/4 | 4/4 |

The neutral block still does not solve any model. BC the limit is 5 the (opponent
 8 HP), R3u just kills the opponent for 3,9. Isa 20 screening- duels 11 played
both models equally. Of the other nine R3u better HP at five (307: 294 against 142,
313: 212 against 130)worse in one (349: 148 against 154). Three HP same 251 and 311 R3u
faster, in 367 longer.

##  realtime duels: open arena and wall

| | BC open-minded | R3u open-minded | BC wall | R3u wall |
|---|---:|---:|---:|---:|
| Victories | 63/64 | **64/64** | 61/64 | **63/64** |
| HP from 300 | 226,6 | **275,3** | 260,7 | **271,9** |
| Duration of victories | 14,6 s | 11,6 s | 11,4 s | 11,0 s |
| The cliffs appear to be | 0 | 0 | 2 | 1 |
| Rejected teams | 0 from 1678 | 0 from 1348 | 0 from 1285 | 1 from 1193 |

The open arena - from [third-round report](../2026-10-15-round3-film/README.md).

A duel against a wall where at least one model didn't win:

| duel | BC | R3u |
|---|---|---|
| 90006, 400 cm | winning, 160 HP, 16,9 s | **cliff apparently via 5,9 s, 90 HP vs 300** |
| 90016, 250 cm | **defeat** (14 HP), 21,2 s | winning, 300 HP, 7,2 s |
| 90018, 300 cm | cliff apparently via 4,5 s, 300 vs 300 | winning, 300 HP, 12,4 s |
| 90026, 300 cm | cliff apparently via 15,6 s, 294 vs 288 | winning, 300 HP, 12,4 s |

 3 pair to 1 in favor R3u (McNemar p = 0,63). ΔHP +11.

**Weakness — 90006.** For 5,9 from the wall, R3u lost 210 HP and did not strike a single blow
battle apparently broke off. Without walls in training, this is expected: a bundle of "step - strike from the front"
the walls seem to put the model under attack. One duel from 64 is a case, not a regularity, but
for training at the wall, it should be filmed.

**The proportion of 0,947 neural control in a single duel against a wall** (90058, victory, 294 HP). Isa 19
one engine was rejected as `stale_observation`: the team came after a newer one
observation. This is a known realtime failure (about one in 3,5 thousand solutions), not a failure
politics: One team on 1193 in the series R3u. In a short duel, one deviation weighs 5%.
In gate phases, the 0,95 threshold is kept in reserve (minimum 0,993).

## Decision on weights

 gate R3u can be promoted: thresholds passed, no phase is worse than BC, in duels
he is stronger in the open arena and against the wall. The progression changes the working model of the 9 stage with BC gate
v16 on R3u. Before integration into the game (10–11 steps), this only means what weights are taken for the game
basis further and by comparison.

## Limitations

- This is a gate comparison, not preregistered gate: it has no 8 score.
- The enemy is everywhere one – native AI.
- Gate screening it is in lockstep schedule gate (start 2 tick), not in the corrected schedule
  collector. That doesn’t change the thresholds, but screening duels aren’t the schedule you’ve been studying on R3u.
- The load on Ryzen is considered without service traffic (`remote_host_not_measured`), as well as in the gate v16.

Data on Ryzen: `~/gothic-ai/body/data/stage9-rt-eval-v2` (phase gate),
`~/gothic-ai/body/rl/gate-compare-v2/compare.json`, `~/gothic-ai/body/rl/rt-duels-v2`
(`bc-wall`, `r3u-wall`, `compare-wall-bc-r3u.json`). A brief summary — [summary.json](summary.json).
