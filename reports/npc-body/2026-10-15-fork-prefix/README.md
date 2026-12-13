#  9 Stage: Starting the script once in a template

15 october 2026, Ryzen 9 3950X. The episode reset took half the collection time, and 132 ms from ~135
they went to the beginning of the script test bench. Now the pattern plays it once and every episode
it starts with fork right before `bodyarena`. **Tick-to-tick episodes are the same. Reset to runner — 2–3 ms
instead of 136.** Installation – 688 solutions/s on 16 workers (577 without it
changes) and 786 on 24.

## Previous state

Temporary measurements of the reset stages (not included in the repository) gave 132 ms on the first tick of preparation
from ~135 ms reset inside runner. These are the first lines
[`body-arena.bench`](../../../scripts/bench/body-arena.bench): `set time 12 0`, `goto` and `turn`.
Time of day recalculates the schedule of all NPC Khorinis. The rest of the 15 warm-up ticks
 0,07 ms, journals and observation turned on - about zero. The beginning of the script doesn't depend
from the episode settings, but repeated in each fork.

## Design

- **Template** (`gothic-body-runner --fork-reset --fork-prefix`). After downloading the world, he once
  adjusts the test bench according to the first reset scenario and makes a zero step. Then he walks, until
  the script will not stop at the line `bodyarena` (`TestBench::holdBefore`). Stopping
  it is on the same passage of the test bench at the end of the tick where this line would have been executed. Output buffers
  the test bench is reset and the pattern then makes fork for each episode.
- **Episode one fork.** The step counters remain from the pattern as if the script had started in this way
  process. The new generation of observations, the step number is the same. The episode sets up the arena and directs
  catalogue (`TestBench::retarget`). The retained string is executed immediately, without
  new-tick (`TestBench::resumeHeld`). Resets with another scenario rejected.
- **The collector** includes `--fork-prefix` by default; `--no-fork-prefix` returns
  path. The inference catalogue now leads to the absolute path (see below).
- [`body_sim_bench.py`](../../../scripts/body_sim_bench.py) received `frozen-fork` variants and
  `frozen-prefix`.

The script begins in the template in the living world: the freeze is turned on with the arena. So did I
realtime-standard. This does not affect the coincidence: the participants of the arena pull randomness from their flows.

## Equivalence

| Run | Against what | Coincided |
|---|---|---:|
| duell T=0, `--fork-prefix` | realtime-standard in the living world, an isolated generator | **64/64** |
| Distance, attack, block (T=1), `--fork-prefix` | same run without him | **96/96** |

Comparison of commands, all observation lines with step numbers and the final shot of the arena.

## Speed

Stand without model, one runner, frozen world:

| | Reset (Python) | Reset in runner | Tick |
|---|---:|---:|---:|
| Fork patternless | 0,17 s | 136 ms | 0,26 ms |
| `--fork-prefix` | **0,03 with** | **2–3 ms** | 0,33 ms |

Tick's a little expensive. It is likely that copying pages after fork now takes steps
episodes, not preparations; it's not tested. The result is still plus.

Manifestation with model (BC, T=1duels). Short runs on 16 episodes on the workman, as in
previous reports include a one-time download of the world in a template (about 4 with a workman):

| Workshops | Decisions/s (was) |
|---:|---:|
| 1 | 55 (47) |
| 8 | 298 (274) |
| 16 | 467 (420) |
| 24 | 476 (431) |
| 32 | 416 (358) |

Set mode, 64 episodes on the workman:

| Workshops | Decisions/c | Episodes/min | Re-dumping | Fight | CPU Python / runner, with |
|---:|---:|---:|---:|---:|---:|
| 16, without `--fork-prefix` | 577 | 1174 | 0,225 s | 0,44 s | 259 / 233 |
| 16 | **688** | **1401** | **0,048 with** | 0,49 s | 262 / 159 |
| 24 | **786** | **1588** | 0,053 s | 0,59 s | 492 / 417 |

Million solutions – about 21 minutes on 24 workers. Reset is now less than a 10% episode. Python
more than half of CPU: 62% on 16 Worker.

## A filled disk Ryzen

During the measurements, the Ryzen disk filled with 100% (444 from 468 GB), and the run on 24 workers fell.
The sample passed the collector relative output catalog.  runner has its own working directory, so it is a good idea
episode logs went into the nested `worker-NN/run/scale/...` that the collector did not delete.
Since the beginning of the day, 36 GB. They are deleted, the disk is occupied on 92% (free 36 GB). The collector and
the sample now leads the output catalog to the absolute path. The biggest data I have left is
reporting journals, primarily `~/gothic-ai/body/rl/rt-duels-v1` (11 GB).

## Next steps

- Python now about half CPU and more than half of memory: copy of torch in every workman.
  The next step is one process-driver for several runner with packet inferencing.
- The beginning of the script in the template is checked on the arena script. Template rejects resets with another
  script.

Data on Ryzen: `~/gothic-ai/body/rl/{px-duel,px-tasks}`, `scale/{x*,y16,y24,n16}`,
`profile/bench6` (test bench).
