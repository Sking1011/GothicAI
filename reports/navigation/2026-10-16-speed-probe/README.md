# Speed test: How much world per second does runner give without a window

2026-10-16, stage 0 [navigation](../../../docs/navigation.md). Question: Walking training will take hours or weeks?

## Measurement method

- **The machine:** Ryzen 9 3950X (16 cores, 32 stream, 30 GB). There's no kernel restriction, `nice 10`.  `~/gothic-ai/nav-probe` Catalogue, `body-simulation.lock` General Lockdown for Runtime, Codex Assembly Unaffected ([machine.txt](machine.txt): sha runner).
- **Engine:** `gothic-body-runner` (Linux), main `0920afac` and the test bench team `wander`.  lockstep mode: no window, no sound, no waiting hours.
- **Scene:** horinis Market (`NW_CITY_MERCHANT_PATH_01`), noon, around its city residents. `arc BAU_953_BAUER N 1500` puts N peasants in a circle in 15 m from the hero. `wander 3000` he takes control of them like a bridge takes over a body. Each one follows a network of paths to a random 68 point in 30 m, and then to the next. Everything is 30 m from the hero, that is, the AI is (complete worst case).
- **Length:** 60 from game time, 1822 beat on 33 ms. Time – `elapsed_wall_ms` from `runner-summary.json`, download (about 3,9 s) is not included in it.
- Scripts: [n0](n0.bench), [n20](n20.bench), [n50](n50.bench), [n100](n100.bench); launch — [run.sh](run.sh).

## One runner

| Going online | Time to 60 from the game | Faster than real | Clocks per second | Paths travelled |
|---|---:|---:|---:|---:|
| 0 | 11,0 s | 5,5 | 165 | — |
| 20 | 12,1 s | 5,0 | 151 | 28 |
| 50 | 13,7 s | 4,4 | 133 | 77 |
| 100 | 15,9 s | 3,8 | 114 | 149 |

The price is the world itself: the city and its inhabitants. Each NPC adds about 0,05 per minute of play. The more NPC in one world, the cheaper each one is: 100 walkers give 380 seconds of NPC walking per second, 50 — 220.

## A few runner right away 50 moving

| Runner | Faster than the real | Totally | Time |
|---:|---:|---:|---:|
| 1 | 4,4 | 4,4 | 13,7 s |
| 4 | 2,9 | 11,7 | 25,4 s |
| 8 | 1,9 | 14,9 | 37,5 s |
| 16 | 1,0 | 16,2 | 66,1 s |

Ryzen it is based on real-time 15–16 on all. Each runner and itself occupies several cores: animations are considered parallel. Memory - about 520 MB on runner. All runs: [parallel.tsv](parallel.tsv).

## Conclusion

**Hours, not weeks.** 16 worldly 50 trainee NPC with 10 decisions per second give about 8 000 decisions per second is about 29 million per hour per second Ryzen. 100 NPC world, more. Learning to walk with the player’s actions usually takes tens to hundreds of millions of steps, that is, from a few hours to a day or two.

The bottleneck is not the world, but politics (withdrawal and training GRU) and the executor of the commands of movement in the bridge (stage 3).

## What the test didn't measure

- **Native walking** (search for the Way and `MoveAlgo`), Not Politics. With politics, rays will be added to every NPC and its output. Rays are cheap, the conclusion is a separate question.
- **Body surveillance's off** (`body_observation.enabled: false`).
- **Part of the peasantry** `arc` I put it on the roof: the ray to the ground hit the roof. It doesn't affect speed.
- **Only Linux**;  Mac runner is not going to be.
