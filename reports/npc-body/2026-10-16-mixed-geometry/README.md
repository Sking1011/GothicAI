#  9.2 Stage: Round on a Mixture of Outdoor Arena and Walls

16  2026 of October, dev-ubuntu (collection, training, evaluation), Ryzen 9 3950X (realtime). Round
self-imitation  R2u, in which half of the duels are played against the wall. New weights — R3m
(`af012975…`). Comparison with BC and R3u on 2048 open and 2048 duels on the wall, then realtime.

**Outcome. R3m he returned to the side of the wall, but in force almost does not differ from the R3u.** After missing out
 R3m makes a streak in 21% cases (R3u — 2%, BC — 21%), repeated interruptions of impact
less: 15% vs 24%. It is slightly stronger than R3u (+2,7 ± 1,4 HP, 3 not winning against 5), but
the open arena is slightly weaker (−5,5 ± 1,8 HP, 6 defeat 3). Winning's both different
minor. Both models are much stronger than BC both here and there.

In realtime R3m won all 128 duels (64 in the open arena and 64 in the wall), ticking in the tick with the scoring of the game lockstep.
R3u  BC in the same series: 127 and 124.

## Protocol

Like [R3u](../2026-10-15-round3-film/README.md), collection and selection data differ:

- collection R2u with T=1, 1008 duels in the open arena (seed 50000–51007) and 1008 at the wall
  (51008–52015, `body_rl_collect.py --geometry near_wall`), sampling seed 4. R2u win 996
  and 988;  10 lesions and 10 cliffs are visible;
- selection: Best 25% wins in each half separately (new `--select-per-collect` flag) 252
  duel. The general selection would take mostly open duels: their score is higher;
-  R2u training: in half with BC-chanks 4 era, AdamW 1e-4, no class weights, 6,5 minutes
   CPU in 10 streams.

Evaluation greedily (T=0) on 2048 duels  seed 100000–102047 in both geometries. Seed not
intersect. The collection and evaluation went on dev-ubuntu until Ryzen was unavailable. Open
 BC and R3u scores matched those on Ryzen to last sign.

## 2048 duel

| | BC | R3u | R3m |
|---|---:|---:|---:|
| **Open arena**: victory | 2008 | **2045** | 2042 |
| — HP from 300 | 218,2 | **270,8** | 265,4 |
| — damageless | 78 | **1132** | 965 |
| — win-win | 15,3 s | 11,5 s | 11,5 s |
| **The wall**: victory | 1990 | 2043 | **2045** |
| — lesions/cliffs in appearance/limit | 36 / 22 / 0 | 1 / 3 / 1 | 1 / 2 / 0 |
| — HP from 300 | 253,7 | 267,7 | **270,5** |
| — damageless | 771 | 970 | **1000** |
| — most duel | 39,0 s | 60,0 s (limit) | 36,4 s |

Paired (95% intervals):

| A → B | Open arena: only A/only B, ΔHP | By the wall: only A/only B, ΔHP |
|---|---|---|
| BC → R3u | 2 / 39, +52,7 ± 3,5 | 5 / 58, +14,0 ± 2,6 |
| BC → R3m | 5 / 39, +47,2 ± 3,6 | 2 / 57, +16,8 ± 2,5 |
| R3u → R3m | 4 / 1 (p = 0,38), **−5,5 ± 1,8** | 2 / 4 (p = 0,69), **+2,7 ± 1,4** |

 R3m (336) short tasks: 112/112,  112/112 attack, neutral 0/112 block – like BC and
R3u.

On 2048 wall-fighting R3u much stronger BC: 5 win-win 58. Weakness of
[parsing](../2026-10-16-wall-duel/README.md) there is a large sample, but rare: once R3u
stuck to the limit in 60 s

## After a missed kick

[`scripts/body_rl_after_hit.py`](../../../scripts/body_rl_after_hit.py),  512 duels of each
geometry (seed 100000–100511, with journals):

| | Strikes interrupted by the enemy | Streif after impact | Block | Hit right away | Convergence | The next blow is interrupted again |
|---|---:|---:|---:|---:|---:|---:|
| BC, open-area | 6,8% | 34% | 36% | 2% | 6% | 23% |
| R3u, open-area | 3,8% | 41% | 36% | 2% | 14% | 21% |
| R3m, open-area | 3,6% | **49%** | 35% | 1% | 10% | 18% |
| BC wall | 7,1% | 21% | 25% | 18% | 16% | 18% |
| R3u wall | 7,6% | **2%** | 28% | 23% | 27% | 24% |
| R3m wall | 6,7% | **21%** | 22% | 25% | 27% | **15%** |

In the 90006 duel, which was disassembled last time, R3m plays exactly like BC: after the first blow, it leaves the game
stack Streak and wins with 160 HP over 16,9 with (R3u - cliff on 5,9 with q 90 HP). Video R3u
against R3m: dev-ubuntu `~/gothic-ai/body-video/out/wall-90006-r3u-r3m.mp4`. Repeat coincides with
tick-tick.

## Style in numbers

| Proportion of decisions | BC opening. | R3u opening. | R3m opening. | BC wall | R3u wall | R3m wall |
|---|---:|---:|---:|---:|---:|---:|
| `approach` | 29,2% | 38,7% | 40,4% | 37,5% | 42,1% | 41,9% |
| `attack_front` | 28,1% | 33,3% | 37,1% | 41,3% | 45,3% | 45,0% |
| `strafe_right` | 9,8% | 2,0% | 3,5% | 2,9% | 0,6% | 1,3% |
| `wait_200` | 11,6% | 12,7% | 6,9% | 7,3% | 5,7% | 5,8% |
| `block` | 5,6% | 2,9% | 3,5% | 2,6% | 1,8% | 1,7% |

 R3m has more strains than R3u, less expectations. The "rapprochement – a blow from the front" link remained
foundation.

## Realtime

The same 64 delayed duels (seed 90000–90063), in the open arena and against the wall, are the drivers of gate on the back of the sleeve
Ryzen, genset. BC  R3u from the previous series
([open-minded](../2026-10-15-round3-film/README.md#realtime), [wall](../2026-10-16-r3u-gate/README.md)).

| | BC | R3u | R3m |
|---|---:|---:|---:|
| Open Arena: Winnings | 63/64 | 64/64 | **64/64** |
| — HP from 300 | 226,6 | **275,3** | 271,8 |
| — win-win | 14,6 s | 11,7 s | 11,9 s |
| By the wall: wins | 61/64 | 63/64 | **64/64** |
| — HP from 300 | 260,7 | 271,9 | **272,3** |
| — cliff-head | 2 | 1 | 0 |
| Fallback | 0 | 0 | 0 |

 R3u → R3m: in the open arena ΔHP −3,6, against the wall of +0,4, on victories 0 / 0 and 0 / 1.

Lockstep-the collector on Ryzen coincided with realtime R3m ticking in 64 from 64 duels in the open arena
and 63 from 64 to the wall. The only divergent duel (90025) splits after the team that
 realtime rejected as `stale_observation`: newer observation came earlier
teams, 1 case by case 1215. Same outcome. In this duel, the proportion of neural control 0,941 (16 of the brain
17 decision-making). [`body_schedule_equivalence.py`](../../../scripts/body_schedule_equivalence.py)
now considers rejected realtime commands to be faulty realtime (`realtime_rejected_commands`),
how Late Teams and Missed Surveys. Realtime  lockstep was also found in HP 271,8 and
272,3 — the same as in lockstep on dev-ubuntu.

## Conclusions

- The collection at the wall corrected a specific gap: sideways departure after impact returned, repeated interruptions
  less frequent, there is no limit to the.
- In force, it did almost nothing: at the wall of the +2,7 HP, in the open arena −5,5 HP. At 2048 duels
  the difference with R3u in winnings is insignificant.
- R3m — candidate for promotion instead of R3u: it closes the weakness found, the wall is not inferior
   R3u and BC, in realtime 128  128.  5,5 HP in the open arena. We need to move forward
  complete gate procedure for R3m.
- Further self-imitation on native AI rests on the ceiling: lesions in R3u and R3m units per person
  2048. We need stronger opponents (stage 9.3).

Data: dev-ubuntu `~/gothic-ai/body-video/mix` (`collect-*`, `train-r3m`, `big-*`, `j-*`,
`tasks-r3m`), `rec/r3m`, `rec-wall/r3m`; Ryzen `~/gothic-ai/body/rl/v2-r3m-train`,
`rl/rt-duels-v2/{r3m,r3m-wall}`.
