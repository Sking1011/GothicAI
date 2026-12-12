# Native + model CPU diagnostic v1

Closed additional diagnostic on the old `681a1704364e07836f839c3e4382b16ae43b28ae3bf75fb46f7884e2b10a1359` binary and unchanged frozen Gate10 driver/runtime/checkpoints. Root complete ordinary realtime phase from 24 scripts; wrapper added native `--scheduling-diagnostics`. Sampler it was used around a predefined `realtime-native_duel-223-1-gru`, including reset. Actual limits: `cpu.max=200000 100000`, `memory.max=6442450944`.

| Scope | Ticks | p95 wall, ms | Max wall, ms | >33 ms |
| --- | ---: | ---: | ---: | ---: |
| Active target arena | 394 | 7.698 | 11.589 | 0 |
| Reset + active target | 410 | 7.958 | 74.033 | 3 |

 target has 263 model forwards, 25 accepted commands, 0 rejected commands and 0 runtime fallbacks; genuine outcome — `death_or_down`. It's diagnostic observations, not model quality, not re-passage gate. 680 external samples observed 17–18 threads.

All three ticks >33 ms refer to reset bootstrapbefore `arena_start`:

| Bootstrap tick | Wall, ms | Cgroup throttle increment in bracket | Main runqueue in bracket, ms | CPU PSI full increment, ms |
| --- | ---: | ---: | ---: | ---: |
| 1 | 74.033 | 0 / 0 μs | 0.011 | 0.026 |
| 9 | 73.593 | 1 / 222 372 μs | 54.871 | 53.806 |
| 15 | 69.344 | 1 / 350 976 μs | 55.761 | 58.499 |

In these brackets lack of major faults, disk `read_bytes` and IO PSI. For two bootstrap stalls matching throttling, main-thread runqueue and CPU pressure. Counter brackets wider tick and include neighbouring work; cgroup include collector/samplereh thread samples separate cadence. It is a temporary association, neither a proof of causality nor an exact one per-tick CPU. Covering brackets cannot be added as independent dimensions.

[summary.json](summary.json) retains the original SHA bindings and three slow-tick joins with thread counters. [profile.json](profile.json)  [external-metadata.json](external-metadata.json) is a compact copy of wrapper provenance and sampler metadata.  frozen imported-source hashes has been tested and wrapper raw-artifact hashes. Old ones source/library bound to the preserved manifest and immutable Gate10 archive/environment, without re-hashing the remote checkout after new build.

Active latency and fallback Gate10 are not reproduced here; the cause of Gate10 remains undetermined diagnostic. Quality, selection, model-gate  fresh-eval credit is missing. Raw journals, checkpoints and the binaries stay on dev-ubuntu; original failed Gate10 preserved.
