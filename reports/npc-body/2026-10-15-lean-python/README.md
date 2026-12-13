#  9 Stage: Lightweight Python complete

15 october 2026, Ryzen 9 3950X. After the world freeze, more than half of CPU ’s collection was spent on the Internet Python.
Now the line is packed once, by a fast packer with the same features broken, and runtime
I don't count the hashes of provenance. **Episodes and training data have not changed. Faster pick on 27–40%:**
420  16 workspaces (was 309), 431 on 24.

## Previous state

cProfile one workman, 16 duels: 24,1 s

- Packaging features - 9,8 s Each periodic row was packed twice: inside runtime and
  again a collector for training data. One pack cost 0,94 ms. Reference packer
  builds a set of features three times per call (in checking the line, when counting names and for themselves
  features) and rechecks each value of the normalizer: 6,6 million checks of finite numbers.
- Hashes of provenance in runtime - about 1 s Four `json.dumps` on the line and two more in arbitration.
-  GRU — 0,23 ms a step further.

## Design

- **Once.** Runtime retains the features of the last processed string (`last_features`), and
  the collector takes them, not repacks the string.
- **Fast packer** [`scripts/body_fast_features.py`](../../../scripts/body_fast_features.py).
  Same rules of verification and same order of features, but the set is built once, and vectors
  the normalizer is checked once on the object of the normalizer. Each value passes the same way
  floating point operations, so the result coincides with the bitwise. Reference packer
  `body_trajectory_dataset.pack_features`,  gate-bound, unchanged.
- **Light runtime** (`PolicyRuntime(lean=True)`). Line prints - tuples (number, source,
  flag). In arbitration, a line is compared to a directly processed line. Hashey and size check
  request is not considered. Decisions, memory and rejections are the same. By default, `lean=False` is the former
  behavior.
- **The collector** includes both. `--reference-runtime` returns the reference packer
  full runtime.

## Verification

| What | Result |
|---|---:|
| Bitmatch on recorded lines (both sides of duels, realtime and lockstep, short tasks) | **168 706  0 of the discrepancies** |
| Unit tests: 10 variants of strings × 3 values of dt, 9 types of invalid strings, normalizer checks | they match and reject the same |
| Easy and complete runtime on one sequence decisions, (arbitration, latent state) | identical |
| duell T=0 against realtime-standard with insulated generator | **64/64** tick |
| Training data T=1 against `--reference-runtime`:all arrays npz | **64/64 identically** |

## Speed

[`body_collect_scale_probe.py`](../../../scripts/body_collect_scale_probe.py), frozen-world,
sampling duels (T=1, BC), 16 work-hop.

| Workshops | Decisions/s (was) | Episodes/min | CPU Python / runner, with |
|---:|---:|---:|---:|
| 1 | **47** (33) | 93 | 4,8 / 4,3 |
| 8 | **274** (200) | 521 | 34 / 43 |
| 16 | **420** (309) | 865 | 86 / 107 (was 168 / 130) |
| 24 | **431** (339) | 868 | 158 / 300 |
| 32 | 358 (303) | 705 | 265 / 717 |

With a million solutions, about 40 minutes. Profile of the Worker: 14,0 with instead 24,1. Packaging
 1,35 s (0,26 ms per line), expectation runner — 7,9 s My memory has not changed: around 0,3 GB
 Python process (copy of torch) and 0,26 GB runner.

## What is limiting now is the reset

The reset has become more than the fight itself. Fight in a frozen world lasts 0,3–0,5 s, and reset takes 47%
episode time on one worker, 53% on 16 and 61% on 24. Temporary measurements inside runner
showed: from ~135 ms reset 132 ms - the first tick of the test bench scenario. It's `set time 12 0`, `goto`, and
`turn`, and setting the time of day to recalculate the schedule of all NPC Khorinis. It's repeated in
each fork, although the configuration of the episode does not depend on the.

Next steps:

1. Perform the beginning of the script (time, hero movement, waiting, clearing the site) once in a while
   do the fork right before the `bodyarena`.  runner is expected to be reset in millisecond units.
   Equivalence to check with the same instrument.
2. One process-driver for several runner with packet inferencing – fewer copies torch.

## Limitations

-  `gothic_body/runtime.py` changes and new packer change hashes of modules. Next gate
  we need new anchorages. Frozen runs keep their copies.
- Quick packer tested on duels and short tasks with native opponent.
   `near_wall` strings and prepared reaction were not included in the sample.

Data on Ryzen: `~/gothic-ai/body/rl/{lean-t0,lean-t1,ref-t1}`, `scale/p*`, `profile/pyprof2`.
