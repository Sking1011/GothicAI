# District content cost

A: `harbour-life-8`; B: `harbour-motion-2`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `d98dae1b198983a9ababfce9c0ef11e3c04b7a66`; dirty files: 13. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.982 | 9.979 | -0.04% | 0.118 / 0.063 | 11.274 | 11.009 | -2.35% | 0.613 / 0.084 | doorstep |
| harbour-night | 9.719 | 9.821 | +1.06% | 0.098 / 0.118 | 10.684 | 10.786 | +0.96% | 0.118 / 0.024 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1297237 | 1293365 | 73.1 | 73.8 |
| harbour-night | 465260 | 466666 | 50.0 | 51.0 |

harbour: -4 thousand triangles (-0.3%) and +0.7 call rendering per frame; frame time - at the threshold (Δ p95 -2.35%).

harbour-night: +1 thousand triangles (+0.3%) and +1.0 call rendering per frame; frame time - in noise (Δ p95 +0.96%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N or streaming-flythrough/PASS segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261031T071709Z-78004`.

SHA-256 kit: `{"harbour-life-8": "ca9e2022276d9ae12590480309aa6a7484b751e31c5dc162894582d72e17e6e0", "harbour-motion-2": "d17abd86b9edae880abc5bada9876a9321351e728ee356e32af3543da4b977a2"}`.
