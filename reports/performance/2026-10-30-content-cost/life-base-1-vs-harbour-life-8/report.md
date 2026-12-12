# District content cost

A: `life-base-1`; B: `harbour-life-8`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `4355cff61988d78b05d044f6ad1f97b326c1937a`; dirty files: 4. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.560 | 9.559 | -0.02% | 0.041 / 0.075 | 10.405 | 10.375 | -0.29% | 0.037 / 0.140 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1566709 | 1587514 | 83.1 | 83.1 |

harbour: +21 thousand triangles (+1.3%) and -0.0 call rendering per frame; frame time - in noise (Δ p95 -0.29%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N or streaming-flythrough/PASS segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261030T201727Z-65262`.

SHA-256 kit: `{"harbour-life-8": "ca9e2022276d9ae12590480309aa6a7484b751e31c5dc162894582d72e17e6e0", "life-base-1": "142449da8a590206279d4282e385e9ad6925018456edb9be126cb255f6085133"}`.
