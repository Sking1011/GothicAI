#  9.2 Stage: Why R3u misses the punches against the wall

16 october 2026, dev-ubuntu. The duel at the wall of 90006  [checks gate](../2026-10-16-r3u-gate/README.md):
R3u  5,9 c lost 210 HP without hitting a single shot, after which the fight was broken on loss
appearance. BC in the same duel won with 160 HP.

**Reason: R3u lost track of going sideways after missing a kick.** First exchange for both models
the same tick in the tick: approach, strike from the front, the enemy hits first. Next BC makes a streak
he is on the right and away from the obstacle to the open place, where his blows pass. R3u lock-in
bounces back, straight to the obstacle. Then he attacks again from the same place and gets back
blow-up. On 64 duels against the wall, R3u after a missed kick goes into a streak in 2% cases, on the other hand, on the other hand, on the other hand
open Arena: 42%, BC at the Wall 29%.  self-imitation rounds were played only in the open
 BC demonstrations featured duels against the wall.

## How filmed and verified

- Ryzen I left the network during the discussion, so everything was played on the dev-ubuntu. The collector got it
  `--geometry near_wall`. 64 the duels against the wall (seed 90000–90063, as in the realtime series) are recorded in the
  lockstep for BC and R3u. The results coincided with the realtime series on Ryzen until the last sign:
  BC 61/64, HP 260,72, 1285 decision-making; R3u 63/64, HP 271,88, 1193 decision. duel 90006 —
  same cliff on 5,9 with 90 HP.
- `bodyreplay` loses the arena at the wall: the reset fields (`geometry`, indentations, wall) are taken from the
  drop-off. Both replays coincided with the recording of ticks to ticks: commands, observations, finals.
- Video from both sides, BC and R3u side by side dev-ubuntu: `~/gothic-ai/body-video/out/wall-90006.mp4`
  (42 s, angles `two arena 320 140 ±1`).

"The" wall in this duel is a haystack: the search for the `near_wall` site takes any static
obstacle that blocks the capsule. Stack narrow. When you bounce back, R3u is on the other side
side of the enemy, he bypasses the stack, and R3u attacks from around the corner. At the end of the stack, it closes
the enemy and the battle is apparently broken.

## Duel course

| Time | BC | R3u |
|---:|---|---|
| 0,0–0,6 s | approach, strike from the front, interrupted by an enemy strike, −70 | tick-tick, −70 |
| 1,0 s | **straight**: shifted by 2,3 m from the stack | block, then two bounces back, to the stack 1 m |
| 2,5 s | rapprochement, impact, interrupted, −70 | — |
| 3,0 s | streak, block, further from the stack | rapprochement, impact, interrupted, −70 |
| 4,0 s | — | rapprochement, impact, interrupted, −70 (90 HP) |
| 4,4–5,4 s | 4,8 s: the blow passes, the opponent 230 HP | block, turn, two attacks cancelled (mask changed) |
| 5,9 s | — | archer: the cliff behind the stack, apparently |
| 5,8–16,9 s | the "rapprochement – strike" bundle passes over and over again, victory, 160 HP | — |

## All 64 duels

Model strikes interrupted by enemy strike:

| | Open arena | The wall |
|---|---:|---:|
| BC | 6,6% from 560 | 6,7% from 553 |
| R3u | **3,6%** from 560 | **6,2%** from 566 |

First decision after missed strike:

| | Strayf | Block | Hit right away | Waiting | Convergence | Rebound |
|---|---:|---:|---:|---:|---:|---:|
| BC, open-area (108) | 32% | 46% | — | 14% | 2% | 4% |
| R3u, open-area (38) | **42%** | 47% | — | 5% | 5% | — |
| BC wall (56) | **29%** | 21% | 20% | 16% | 11% | — |
| R3u wall (43) | **2%** | 37% | 23% | 19% | 14% | 5% |

The strip mask does not close: after a blow against the wall, both stripes are available in 100% solutions. Almost
all the streaks on both models are on the right, and R3u has never chosen it at the (wall in the open arena —
16 time 38). The enemy attacks against the wall no more often than in the open arena (0,07 attacks per second
against R3u in both cases,)so it's not about him.

The result is strength: the advantage of R3u over BC almost disappears at the wall. In the open arena +49 HP, the
 +11 HP (63 wall wins 61). Average damage to R3u wall increased little: HP 272 vs. 275 on the wall
stage. BC the wall is even better than the open arena (261 vs 227).

## Why is that so

-  self-imitation rounds were only assembled in an open arena: the collector had no geometry.
  The rays of obstacles are always empty.
- Selection of the best wins supplanted the streifs: `strafe_right` 9,8% decisions in BC vs 2,0% in the world R3u.
  In the open arena, R3u still makes a streak after a missed kick, and at the entrances with loved ones
  the problem that was not in the data is no longer there.
- The only remaining maneuver of his departure is a bounce back. At the obstacle, he puts the model in
  wall or put an obstacle between the fighters.

## Next steps

- Collect self-imitation rounds on a mixture of geometries: `--geometry near_wall` from the collector now
  eat. For example, half of the duels against the wall. Estimate on both geometries.
- Check the behavior after a missed stroke as a separate metric: the proportion of streifs and repeats
  interruption.
- R3u not to advance until the mixed geometry round shows that it is not inferior to the wall BC.

Data: dev-ubuntu `~/gothic-ai/body-video/{rec-wall,film-wall,out}`; realtime-series — Ryzen
`~/gothic-ai/body/rl/rt-duels-v2/{bc-wall,r3u-wall}`.
