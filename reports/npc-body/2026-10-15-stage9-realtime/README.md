#  9.2: Real-time round of 2  gate

15 october 2026, Ryzen 9 3950X. Round weights 2 filtered self-imitation (`fc6de05e…`)
complete procedure gate v16 and compared BC-weights gate (`e9a605…`) in the same scenarios.

**Outcome.**  gate thresholds round 2 passes: delays, neural control share, block response and
comparison with native AI - without comments. **But it wasn't more BC .** He's real-time
weaker: 64 delayed duels 59 wins against 64 BC,  28 HP is less than the average, and the
2 longer. The winnings from [report 9.2](../2026-10-15-self-imitation/README.md) are obtained in lockstep and
 realtime is not carried over. The reason is not the delay in processing. Realtime and lockstep differently
distribute decision moments, and episodes diverge from the first command.  9.2 rounds learned
only in the lockstep schedule.

## What's going on

- **Run `stage9-rt-eval-v1`.** Copy of configurations gate v16
  ([`evals/npc-body/stage9-rt-eval-v1/`](../../../evals/npc-body/stage9-rt-eval-v1/)); modified only
  GRU (2 round weight) and run name in configurations. MLP  normalizer – from BC (`d17752…`, `c6ee3a…`), thresholds are not
  changed. Phase: shadow, realtime (24 known cases), realtime-reaction (6), load
  (4 NPC in one world, 12 cohort,) screening (240 episodes in lockstep on 20 fresh seed
  251–367). These are seed fresh and round 2: he studied at 30000+ 40000+.
- **No preregistration.** It's a comparison, not an admission. Checking
  [`scripts/body_stage9_gate_compare.py`](../../../scripts/body_stage9_gate_compare.py): same
  readers and Thresholds That Have gate (`phase_evidence`, `repaired_phase`, `four_actor_evidence`,
  `quality`). On the BC run, it reproduces the verdict of gate v16: PASS, no comment.
- **Binary.** Current runner (`fc0a3d0d…`) build with 9.1 flags and `--fork-reset`; default
  they're off.  188 native and MLP episodes of all phases (realtime, reaction, screening,
  load) coincided with gate v16 in outcome, HP and duration up to a millisecond. The Wednesday is the same
  realtime we're reproducing this test bench.
- **Additional series** [`scripts/body_stage9_realtime_duels.py`](../../../scripts/body_stage9_realtime_duels.py).
   gate has only two realtime duels, which is not enough to infer power. So the first 64 duels
  delayed lockstep score 9.2 (seed 90000–90063, sides and distances the same) played
   gate driver in realtime and again in lockstep, for BC and for the round 2
  ([`scripts/body-stage9-duels.sh`](../../../scripts/body-stage9-duels.sh)). Environment and limits
  phased gate.

## Thresholds gate

| | BC (gate v16) | Round 2 | Threshold |
|---|---:|---:|---:|
| Normal realtime: neural control (min) | 1,0 | 1,0 | ≥ 0,95 |
| — model step p95, ms | 1,24 | 1,26 | ≤ 5 |
| — collector → send p95, ms | 1,77 | 1,87 | ≤ 20 |
| — observation → arbitration p95, ms | 3,04 | 3,17 | ≤ 100 |
| Protective response: collector → send / obs → arbitration p95, MS | 6,78 / 8,46 | 7,44 / 8,99 | ≤ 20 / ≤ 100 |
| Block after swing, play MS (hit window) | 66 (166) | 66 (166) | window-wise |
| The load 4 NPC: neural control (min) | 0,989 | 0,990 | ≥ 0,95 |
| — model step / collector → send / obs → arbitration p95, ms | 1,14 / 3,72 / 5,98 | 1,17 / 5,61 / 7,43 | 5 / 20 / 100 |
| Runtime fallback | 0 | 0 | 0 |
| Screening: success against native, p.p. (duel) | +55 | +50 | ≥ −15 |

Delays – maximum p95 on GRU episodes.  gate v16 was the highest in the world MLP,
so the numbers are a little higher.

## Script behaviour gate

| | BC | Round 2 |
|---|---:|---:|
| Realtime, famous duels (seed 223, both sides) | 2/2, HP 259, 12,6 s | 2/2, HP 154, 17,3 s |
| Realtime, distance/Attack/Neutral Block | 2/2 · 2/2 · 0/2 | 2/2 · 2/2 · 0/2 |
| Realtime, pre-reaction | 2/2 | 2/2 |
| Screening (lockstep), distance/attack/block | 20/20 · 20/20 · 20/20 | 20/20 · 20/20 · 20/20 |
| Screening (lockstep), duel | 20/20, HP 232, 13,6 s | **19/20**, HP 251, 12,3 s |

Distance round 2 in realtime pass 3,0 against 1,4 s BC. The neutral unit does not solve any
one model, as before. Isa 20 screening- duels 11 coincident BC step-step.

 2 's only failure in screening is 251 duel against the wall (`near_wall`). It's not death:
 5,2 with episode terminated with `target_visibility_lost`,  HP 224 at NPC and 300 at the opponent. V
 9.2 training and the postponed evaluation of the walls was not: the collector played only in the open arena, and
there seems to have been no snags there.

## 64 delayed duels: realtime and lockstep

| Model | Path | Victories | HP from 300 | Duration* | Dueling decisions |
|---|---|---:|---:|---:|---:|
| BC | RL-collector, lockstep | 62/64 | 214 | 16,9 s | 32,0 |
| BC | driver gate, lockstep | 62/64 | 213 | 16,8 s | 31,8 |
| BC | driver gate, **realtime** | **64/64** | **220** | **14,1 with** | 25,8 |
| Round 2 | RL-collector, lockstep | 63/64 | 215 | 15,0 s | 27,4 |
| Round 2 | driver gate, lockstep | 63/64 | 215 | 15,0 s | 27,4 |
| Round 2 | driver gate, **realtime** | **59/64** | **192** | **16,1 with** | 29,4 |

\* win-time.

Realtime, the same scenarios: only BC win 5 duels, only rounds 2 - 0
(McNemar p = 0,0625). ΔHP −28. All 5 defeats of the 2 round are on the side 0 (seed 90004, 90022,
90028, 90032, 90046), in every BC, he won. Fallback 0, no breaks, apparently, neural
control 1,0 both.

The composition of the action also depends on the regime:

| Proportion of decisions | BC lockstep | BC realtime | Round 2 lockstep | Round 2 realtime |
|---|---:|---:|---:|---:|
| `attack_front` | 23,2% | 31,8% | 31,7% | 27,5% |
| `approach` | 27,7% | 30,9% | 30,5% | 26,2% |
| `wait_200` | 12,8% | 9,2% | 9,2% | 17,0% |

BC  realtime is as aggressive as the 2 round lockstep.  2 Round in realtime More Commonly
waits and beats less.

## Why lockstep didn't predict realtime

- **RL-collector.** Its lockstep episodes matched the gate driver in lockstep: 63 from the 64
  duels for each model step by step (output, HP, duration, number of decisions). The only thing
  the difference between the two is a 90035 duel, the outcome is the same.  9.1 and fork-reset learning flags do not result
  changeover. In the gate driver, the 2 round vs. BC in lockstep: 63 vs 62 wins, as in collector.
- **It is regimes that diverge.** Lockstep  realtime of one model matched in 0 duels from 64  BC
  and in 5 by the round 2.
- **The delay is no different.** The team is taken in the same millisecond as its
  observation, and starts through 34 ms - both in realtime and in the lockstep. The cadence of observations, too
  one: 34/66 ms.
- **Decision schedules differ.**  90000 BC in realtime gives first command
   3 (16 327 ms, `strafe_right`),  lockstep - by observation 5 (16 361 ms, `approach`).
  The next episodes are different. The hypothesis expressed here first (skipping event lines),
  not confirmed. Reasons - kick-off lockstep on 2 tick instead 1 and TTL team 1000 instead
  100 ms; after correction, lockstep is the same as realtime
  ([report](../2026-10-15-schedule-equivalence/README.md)).
- **Conclusion.** Lockstep — this is a different schedule of decisions, not a "realtime without delay". BC
  he has been trained in demonstrations and has won in both regimes realtime even more often (64 against 62).
  Self-imitation it was a lockstep-schedule, and in realtime it turned out to be a good thing
  loss.

## What does it change in plan

- For 9.3 lockstep collector must reproduce the realtime decision schedule, otherwise RL
  optimize the wrong environment. First, you need to check equivalence as for fork-reset: one
  and the same model, one seedconvergence of decisions in lockstep ot realtime. If it's accurate
  matching is not achieved, you need to randomize the schedule when collecting.
- Weights selection only by realtime-evaluation driver gate. Lockstep- 9.2 numbers not confirmed.
- Add to the score of the duel against the wall (`near_wall`): the only failure of the 2 round in the screening
  — cliff-head.
-  2 round weights not advancing. The working model is still BC gate v16.

## Limitations

- 64 realtime-duels p = 0,06":round 2 worse" on the verge of significance. "Round 2 better
  BC  realtime": No duel has won where he lost BC, and no duel has he won HP
  below 28.
- Seed and the sides of the additional series coincide with the delayed lockstep score of 9.2, so
  pair-up. But it's one distance on seed and only an open arena.
- Disparity mechanism found and corrected later
  ([schedule-equivalence](../2026-10-15-schedule-equivalence/README.md)).
- No video of the fights was seen.

Data on Ryzen: `~/gothic-ai/body/data/stage9-rt-eval-v1` (phase gate),
`~/gothic-ai/body/rl/gate-compare-v1/compare.json`, `~/gothic-ai/body/rl/rt-duels-v1`
(series `compare.json`). A brief summary — [summary.json](summary.json).
