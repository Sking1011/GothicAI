#  9: lockstep takes decisions as realtime

15 october 2026, Ryzen 9 3950X. Continuation [realtime-checks 9.2](../2026-10-15-stage9-realtime/README.md):
 lockstep and realtime of the same model diverged from the first team.

**Outcome.** There are two reasons, both in the protocol, not the mechanics of the game. After correcting the RL collector in
lockstep plays the same episodes as the gate driver in realtime, team to team and tick to tick: 64 from
64  BC and 63 duels from 64 round 2. The only difference is that the team is late
realtime. Reassessment with correct schedule on 448 postponed duels confirms realtime:
**BC strongest** (444 winnings,)round 1 level, round 2 significantly worse (426, p = 0,0005).

## Two reasons

1. **Start.** `EpisodeEnv.start()`  `arena_start` promoted lockstep to 2 tick and the first
    realtime driver survey sees exactly 1 tick: this is how 64 realtime duels are performed. First decision in
   lockstep I had to tick later, and then the episodes diverged. Now `start(substeps)`
   ticulate. By default, it is still 2, so frozen runs and previous ones
   data sets are unchanged. In the gate driver, it is the `runtime.lockstep_start_substeps` key, in
   collector – `--start-substeps 1` (default).
2. **TTL team.** Collector slapped `ttl_ms` 1000, realtime-runtime stage 8 — 100. Not started
   in time, the command in realtime expires (`expired_before_start`), in the collector it was later removed
   shifting. This was the case in 90020 duel: the observations are the same, and the reason for the cancellation is different. Now
   `--command-ttl-ms 100` (default).

It's not the delay. In realtime and lockstep, the team is accepted into the same game
millisecond, that's her observation, and it starts on the next tick. Cadence of observations one.
The hypothesis of the previous report about the skipping of event lines was not confirmed.

## Equivalence test

[`scripts/body_schedule_equivalence.py`](../../../scripts/body_schedule_equivalence.py) compare
it's just what the engine says. Comparison of the events of the main NPC (commands accepted, started,
completed, cancelled – with action, observation, tick and cause,) **everything** line of observations
both participants and the final shot of the arena. Identifiers, wall time and mode excluded.
From the events of the teams, even through process counters are excluded (fork begins them anew), the name
owner TTL. For each pair, the first discrepancy and realtime failures before it are displayed: survey,
who saw more than one tick and the team received the tick of their observation later.

 64 realtime duels with gate driver from previous report (seed 90000–90063).

| Lockstep-run-through | Coincided completely | Same outcome | Team events | Observation line |
|---|---:|---:|---:|---:|
| Collector, BC (1 tick, TTL 100) | **64/64** | 64/64 | 4 866 | 41 002 |
| Collector, round 2 (1 tick, TTL 100) | **63/64** | 64/64 | 5 591 | 47 371 |
| Driver gate, BC (`lockstep_start_substeps` 1) | **64/64** | 64/64 | 4 866 | 41 002 |
|  gate Driver, round 2 (`lockstep_start_substeps` 1) | **63/64** | 64/64 | 5 588 | 47 318 |
|  gate, BC, old start (2 tick) | 0/64 | 62/64 | | |

The only difference between the two lockstep paths is the 2 round, a duel 90061.  realtime surveillance team 17 461 ms
was taken on a tick later, on 17 494 ms: the collector was late. Lockstep I got her on time.
Such realtime failures are rare: 1 late team on 3 533 solution and 3 poll via tick on
128 duel. Polls through the tick did not touch any decisions.

The collector works with the 9.1 and `--fork-reset` learning flags and still matches the driver
gate without. Speed of the same: 64 duels on 8 workers for 30 s 448 on 12 workers for 2,5 min
(180 episodes per minute and 85 decisions per second).

## Reassessment on 448 postponed duels

Same 448 duels as [report 9.2](../2026-10-15-self-imitation/README.md), greedily, collector
 realtime-schedule.

| Model | Victories | Defeat | HP from 300 | Duration of victories | Dueling decisions | `attack_front` | `wait_200` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **BC** | **444** | **4** | **219,1** | 15,0 s | 27,4 | 29,1% | 10,8% |
| Round 1 | 442 | 6 | 215,9 | 15,5 s | 28,0 | 29,4% | 9,7% |
| Round 2 | 426 | 22 | 199,2 | 16,5 s | 30,4 | 27,5% | 15,8% |
| BC, old-time | 431 | 17 | 216,3 | 16,7 s | 31,8 | 23,0% | 13,2% |
| Round 2, old schedule | 442 | 6 | 228,2 | 14,6 s | 26,3 | 31,2% | 8,9% |

Pairs (only A won/only B, McNemar; Δ — B minus A, 95% interval):

| A → B | Only A/only B | p | ΔHP | Δ accounts |
|---|---:|---:|---:|---:|
| BC → round-trip 1 | 5 / 3 | 0,73 | −3,1 ± 6,9 | −0,015 ± 0,033 |
| BC → round-trip 2 | 22 / 4 | **0,0005** | −19,8 ± 9,6 | −0,123 ± 0,058 |
| Round 1 round 2 | 22 / 6 | 0,004 | −16,7 ± 9,1 | −0,108 ± 0,059 |
| BC: old realtime schedule | 4 / 17 | 0,007 | +2,8 ± 10,1 | +0,069 ± 0,053 |
|  2 round: old → realtime schedule | 22 / 6 | 0,004 | −28,9 ± 9,7 | −0,131 ± 0,060 |

BC he wins more in his schedule than he thought he did in the old one lockstep. Self-imitation
I was trained on episodes of someone else's schedule: each round adjusted the policy to shift to tick and tick
long-term TTL. In realtime, this has been a loss.  9.2 "Conclusion: 2 round stronger than BC".

## Next steps

- Lockstep-the fee is now equivalent to realtime and RL can be collected in it. Repeat
  self-imitation (9.2) with a new schedule - check whether the method gives something more BC.
- For 9.3, you can add rare realtime failures at pickup (team late to tick) to
  politics carried them. Their frequency is measured higher.
- The `lockstep_start_substeps` key in the gate configuration has not changed. Lockstep-screening next
  gate it is worth translating to 1 to predict realtime.

## Limitations

- Equivalence tested in duels with native AI in an open arena. Distance challenges,
  attacks, blocks and `near_wall` are not compared.
-  realtime benchmark – one run in a 64 duel. Realtime we are going to play native- and
  MLP-the two independent runs coincided to a millisecond.

Data on Ryzen: `~/gothic-ai/body/rl/eq-collect-{bc2,r2}` (magazines and `equivalence.json`),
`~/gothic-ai/body/rl/rt-duels-v1/{bc,round2}-lockstep1`, `~/gothic-ai/body/rl/eval-rt-{bc,si1,si2}`.
A brief summary — [summary.json](summary.json).
