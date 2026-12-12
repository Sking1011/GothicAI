# District content cost

A: `lightfix-2`; B: `harbour-volume-4`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `92f527047d8898dda7d62e89ab6db635ff92a948`; dirty files: 0. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.625 | 9.624 | -0.02% | 0.071 / 0.019 | 10.496 | 10.554 | +0.54% | 0.125 / 0.118 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1301212 | 1250499 | 83.1 | 83.1 |

harbour: -51 thousand triangles (-3.9%) and -0.0 call rendering per frame; frame time - in noise (Δ p95 +0.54%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N or streaming-flythrough/PASS segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261030T180213Z-10298`.

SHA-256 kit: `{"harbour-volume-4": "12c8085672b139e573e28584507fce61f725902cf3283a3e463f1ab778594e4f", "lightfix-2": "03a5a838edc00b14b246ba90d1bf491e046e7b85d9f1bba5ead093f36d13c14c"}`.
