# District content cost

A: `none`; B: `working-8`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `bc10b0e8b77dbcb9cdfc117e4a382f9baaa5f460`; dirty files: 12. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.634 | 9.685 | +0.53% | 0.074 / 0.067 | 10.572 | 10.459 | -1.07% | 0.301 / 0.093 | noiselessly |
| market | 10.012 | 9.988 | -0.25% | 0.068 / 0.032 | 10.877 | 10.857 | -0.18% | 0.066 / 0.182 | noiselessly |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1123291 | 1265446 | 82.1 | 83.1 |
| market | 1057692 | 1163902 | 80.3 | 81.3 |

harbour: +142 thousand triangles (+12.7%) and +1.0 call rendering per frame; frame time - in noise (Δ p95 -1.07%).

market: +106 thousand triangles (+10.0%) and +1.0 call rendering per frame; frame time - in noise (Δ p95 -0.18%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-claude-c1-content-perf/runs/perf-content-20261030T005706Z-58719`.

SHA-256 kit: `{"working-8": "3497b8d4062dc76cd7588dafbf793724ad8ef452d3aea47c2bed8d2c54642b80"}`.
