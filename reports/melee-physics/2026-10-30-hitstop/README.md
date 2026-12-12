# Stopping the frame when hit (`melee_hitstop`)

2026-10-30.  1 [carry-over NRFTW](../../Боёвка%20No%20Rest%20for%20the%20Wicked%20на%20рельсах%20Готики.md) step: the impact feels heavier. How it works, in [physics.md](../../../docs/physics.md#how-it-works-now).

## Type

 [`melee-hitstop.bench`](../../../scripts/bench/melee-hitstop.bench) test bench on Mac: hits the hero with a one-handed and two-handed gunman on a standing bandit in the Onar field, first OFF, then ON from the side, then ON with a gaming camera.

The right hand of the hero relative to the root, cm per frame (30 frames per second), around the first hit:

| | frame 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|
| 1H OFF | 47 | 29 | 22 | 18 | 18 |
| 1H ON | 47 | **1** | **1** | 29 | 21 |
| 2H ON | **1** | **1** | **1** | **1** | 24 |

The blade enters the body, both fighters hold the frame (1H — 2 frame, 2H — 4), then the blow reaches the end from the same place. It reads like a punch that went into the body. The number of hits and damages is the same as in OFF: 4 from 4, 19,0 vs 19,2 y 1H.

The camera nod at the attacking hero is 0,5°, it is 2–3 pixel in the frame: it is almost invisible from the pictures. Nod at hero-target (1,2°) and stop at block by test bench not removed.

## duell

`melee-balance-remote.sh`, native, posture On, 64 duels, seed 100000, Ryzen. Same code, `MELEE_HITSTOP=1` vs. `=0` ( `hitstop-on` / `hitstop-off` runs in `/mnt/shared/gothic-ai/melee-balance/runs/`).

| | 1H OFF | 1H ON | 2H OFF | 2H ON |
|---|---:|---:|---:|---:|
| bout, middle/median, with | 22,7 / 21,2 | 20,3 / 19,0 | 23,6 / 20,5 | 24,0 / 22,7 |
| knockdown | 0,69 | 0,47 | 0,75 | 0,64 |
| duel-stroke | 19,4 | 16,4 | 14,9 | 16,0 |
| hit-rate | 0,620 | 0,576 | 0,678 | 0,644 |
| per second | 18,0 | 17,0 | 16,6 | 15,4 |

The length of the battle has hardly changed. There are fewer knockdowns, that’s closer to the benchmark 0,2–0,8. The percentage of hits lower on the 3–4 point for both weapons: the duel bootstrap gives a z −2,4 / −1,9, so it's more like the real difference. Reason and Correction – Below, in "Analysing Mistakes".

## Discussing the blunders

Data - `/mnt/shared/gothic-ai/melee-balance/runs/hitstop-*` on storage, 64 duels native posture ON on series. Comparison of duels (bootstrap on 64 duels, not on strokes: the strokes of one duel depend on each other).

**Honest count.** All the swings in the magazine are real new animations, shifting the beginning of the layer by stopping unnecessary swings does not create. The slacks on the lying have nothing to do with it: without them the difference is the same.

**Where the hits are lost.** Not at the impacts inside the stop (their ~50 per matrix), but at the next hit. Proportion of direct attacks hit by time after hitting its target:

| | stop 1H / 2H | stop 1H / 2H |
|---|---:|---:|
| via 0,8–1,5  | 0,98 / 0,87 | 0,83 / 0,57 |

The rest of the intervals hardly change.

 1H ’s goal is closed by the block (`T_1HPARADE`; in the magazine, the blade is the flag `jumpback`, and `isJumpBack` refers to any parry).  2H blade passes in ~10 cm above and side of the target, preview of the contact magnet does not find (`no_preview` 76 from the 78).

**Whose stop.** The same code holds only one of the two:

| hit-rate | 1H | 2H |
|---|---:|---:|
| stop | 0,620 | 0,678 |
| hold both | 0,576 | 0,644 |
| only holds the attacker | 0,583 | 0,641 |
| hold goal | 0,602 | 0,697 |

**Why.** The attacker’s AI waits for the end of its attack, and stopping it lengthens. The next blow after hitting 1H came out in the median through 1433 ms instead of 1200 - longer than the stop itself: AI often got into another environment and went through the approach and turn. The tripping of the target was prolonged only by 66 ms. Shifting AI timers (`faiWaitTime`, `aniWaitTime`) to stop time didn't help: 0,582 / 0,622.

**Correction.** Stop-- loan (`Pose::endHitStop`). After it, the rest of the one-time animation is played faster, no more than 1,5 times, and ends when it would have ended without stopping. Usually ~10%; cycles just bring back speed. Stand: the frame at the contact is held as before (1H 2 frame, 2H 4), the finishing game goes on 1–2 cm per frame faster and ends in the same frame as without stopping.  4 hits from 4 in each segment.

| | stop 1H / 2H | stop (#568) | returnable |
|---|---:|---:|---:|
| hit-rate | 0,620 / 0,678 | 0,576 / 0,644 | 0,591 / 0,684 |
| punch 0,8–1,5 s | 0,98 / 0,87 | 0,83 / 0,57 | 0,95 / 0,91 |
| next 1H strike, median | 1200 ms | 1433 ms | 1200 ms |
| hit duel | 12,0 / 10,1 | 9,5 / 10,3 | 10,6 / 10,5 |
| fight | 22,7 / 23,6 | 20,3 / 24,0 | 21,7 / 23,5 |
| knockdown | 0,69 / 0,75 | 0,47 / 0,64 | 0,56 / 0,88 |

**Remaining work.**  2H doesn't make a difference.  1H −2,9 points and second set of duels (seed 300000: 0,585 → 0,556, z −1,6; first z −1,5).  10,6–10,7 vs 11,3–12,0 duel, same length of fight. It’s one bundle of AI: the impact on the left hit, through a 767 ms direct hit, which almost always goes into the block, and without stopping too (49 from the 54). She stops more often 76 against 49, 70 against 55. Why not, not cleared up.

**Accompanying finds.**
- Compared to the old strike check, the proportion of "no optimal frame" with a stop is growing (1H 14% → 48%). This is an artifact of the magazine: the blade window closes before the stopped animation reaches the optimal frame, and the old check does not have time to record. Verified: Event time correction did not change any number of deterministic simulations. No damage: damage gives the blade.
- AI in these duels series does not: the length of the combo is always 0, each stroke is a new swing.
- The right side impact almost does not fall without stopping T_1HATTACKR 4%, T_2HATTACKR 8–11% (225 / 183 swap to matrix).
- Continuation of the series during the stop put the layer as if its speed 1: at 0,04 speed, the animation bounced back to the beginning. Now the continuation comes out of the stop and goes from the end of the last impact with its own speed layer. AI series does not do, it concerns the hero.

## Mistakes found along the way

- The swing was identified by the pair (animation, the beginning of the layer), and the stop shifts the beginning. In the first run, each stop frame was considered a new swing, hit again and triggered a new stop: 18 hits per 4 hit. Now the layer has an unchanged `sOrigin`, according to which the swing is identified by the blade log, finishing and accounting of layers P30 (`bodytrajectory`, `bodycontroller`).
- `AnimBlend` for the same reason, he took the shift of the beginning for the change of animation and continued to move by inertia: the hand crawled 6–8 cm per frame. Now `AnimBlend` is getting it too `sOrigin`. This is a great way to get rid of the slack when it is fast.
- 36 ms (one frame from 30) is not visible to the eye. Durations raised to 60 / 90 / 120 ms, impact multiplier clamped in 0,8–1,3.
- The layer speed is not stored, when loading, the layer receives the speed of its animation. Save now writes the beginning of the layer at this speed, and the frame after downloading the same.

Contracts: `check-physics`, `check-ragdoll` (with save), `check-aim`, `check-aimwalk`, `check-bodypolicy` – passed.
