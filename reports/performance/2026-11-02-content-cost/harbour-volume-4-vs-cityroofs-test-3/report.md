# District content cost

A: `harbour-volume-4`; B: `cityroofs-test-3`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `6bbce67f79359f640bb28a58286243036589ebb1`; dirty files: 12. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 11.615 | 11.594 | -0.19% | 0.156 / 0.149 | 12.977 | 12.720 | -1.99% | 0.306 / 0.274 | noiselessly |
| market | 11.856 | 11.833 | -0.20% | 0.002 / 0.019 | 13.099 | 13.069 | -0.22% | 0.149 / 0.080 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1021380 | 1082402 | 73.1 | 73.1 |
| market | 957166 | 1001870 | 71.3 | 71.3 |

harbour: +61 thousand triangles (+6.0%) and +0.0 call rendering per frame; frame time - in noise (Δ p95 -1.99%).

market: +45 thousand triangles (+4.7%) and -0.0 call rendering per frame; frame time - in noise (Δ p95 -0.22%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N or streaming-flythrough/PASS segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261102T080802Z-82039`.

SHA-256 kit: `{"cityroofs-test-3": "62510b954612091b6d7f358ccffd1bf5c9279511dbbfc1cbe8a9f1adee8059f7", "harbour-volume-4": "12c8085672b139e573e28584507fce61f725902cf3283a3e463f1ab778594e4f"}`.
