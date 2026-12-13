# Native CPU diagnostic v1

Closed standalone no-model probe on the old `681a1704364e07836f839c3e4382b16ae43b28ae3bf75fb46f7884e2b10a1359`: realtime native duel, seed 223, side 1, distance 400 cm, timeout 10 000 ms.  root runs on dev-ubuntu with actual `cpu.max=200000 100000` and `memory.max=6442450944`. Lease, policy commands and models are missing; completion `time_limit`.

| Scope | Ticks | p95 wall, ms | Max wall, ms | >33 ms |
| --- | ---: | ---: | ---: | ---: |
| Active arena | 300 | 7.487 | 15.849 | 0 |
| Reset + active | 316 | 7.820 | 74.794 | 2 |

582 external samples; during the launch, the number of observed threads shift 1 up to 17.  cgroup counters has increased throughout the record at 3 throttles / 228 311 μs. One active tick counter bracket contains an increase in throttle counter, but bracket captures a nearby job reset/startup. This is not an accurate measurement of CPU or throttling of an individual tick.

Saved audit recomputed unchanged frozen helper `8137e8e9…` and fully matched the saved `audit.json`. [summary.json](summary.json) contains references to the old source/library manifest, immutable Gate10 source archive/environment, full Remote Journals and Intervals slow bootstrap ticks. [external-metadata.json](external-metadata.json) — exact copy of the limits and scope sampler.

In the active arena, Gate10 delay is not replicated. This one diagnostic doesn't prove cause Gate10 neither quality, selection, model-gate or fresh-eval credit. Current variable source/library after new build not used as proof of old binary. Raw journals, weight and binary remain on dev-ubuntu.
