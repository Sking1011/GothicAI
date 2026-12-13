# District content cost

A: `working-8`; B: `harbour-volume-4`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `0d0410d2901d7a66e0e99f2e81d72dac7321cfa5`; dirty files: 14. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.582 | 9.576 | -0.07% | 0.008 / 0.005 | 10.450 | 10.367 | -0.80% | 0.086 / 0.083 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1265936 | 1334253 | 83.1 | 83.1 |

harbour: +68 thousand triangles (+5.4%) and -0.0 call rendering per frame; frame time - in noise (Δ p95 -0.80%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261030T080327Z-71919`.

SHA-256 kit: `{"harbour-volume-4": "b65c819f876fa0474050dde2e042f5692e7a4b5a9dfb7efcb8e191424ac68179", "working-8": "3497b8d4062dc76cd7588dafbf793724ad8ef452d3aea47c2bed8d2c54642b80"}`.
