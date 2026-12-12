# District content cost

A: `lightfix-1`; B: `harbour-rigging-5`. Ryzen, Vulkan, drawable 1728×1117.

Commit: `5dda102e8cf1084179d514618fe2b505d5068dfc`; dirty files: 33. Order of each seat: A B B A, one assembly and one application `gq quiet`.

 p95 verdict: "in noise" at Δ ≤ 2%; "at the threshold" at Δ ≤ +5% outside the noise; "beyond the" threshold.

| Place | p50 Ah, miss | p50 B, ms | Δ p50 | Scatter p50 A/ B, ms | p95 Ah, miss | p95 B, ms | Δ p95 | Scatter p95 A/ B, ms | Verdict p95 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| harbour | 9.633 | 9.644 | +0.12% | 0.116 / 0.137 | 10.531 | 10.820 | +2.75% | 0.240 / 0.776 | doorstep |

| Place | Triangles/frame A | Triangles/frames B | Draw calls/frame | Draw calls/frame B |
|---|---:|---:|---:|---:|
| harbour | 1265534 | 1593395 | 83.1 | 83.1 |

harbour: +328 thousand triangles (+25.9%) and +0.0 call rendering per frame; frame time - at the threshold (Δ p95 +2.75%).

Frame intervals are differences between consecutive submitted attempt begin_ns timestamps in the same contiguous perf-PLACE/view-N segment. Intervening FenceBusy attempts count toward elapsed time and zone costs, never as rendered frames. Partial time before the first and after the last submitted attempt of each segment is omitted. FPS is interval count / measured wall time; percentiles use linear interpolation. appcadence.csv is retained as a clock diagnostic, not used for these statistics.

Absolute p95 delta <= calibrated noise band in percent. Repeat max-min spread is descriptive only. Percentiles pool frame intervals from both repeats.

Triangles: Vulkan clipping-stage input primitives, all triangular passages (including indirect/mesh, shadows, depth, UI, and post). Draw calls:  API graphics rendering commands, including indirect with zero work. The average counters use only frames with `geometry_done=1`; fraction of completion - JSON. Requests are read after a full-time fence without additional waiting.

CSV magazines: `/mnt/shared/gothic-ai/perf-content-worktrees/runs/perf-content-20261030T102901Z-32597`.

SHA-256 kit: `{"harbour-rigging-5": "645bbd710ccadc1539990e29c866bee9afeaff08cc66ba18991dfaf1b866edc3", "lightfix-1": "c457ebf4cfbb7b924db18b201698f1ad6c45898d3eb86aad80f67cb9e1f1cbbb"}`.
