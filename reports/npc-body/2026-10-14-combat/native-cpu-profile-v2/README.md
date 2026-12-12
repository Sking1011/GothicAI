# Serial workers: CPU diagnostic v2

Closed no-model probe on the `a83efa28236ff9917b7e7d60a4a508de6feedd31d8d9ff4bc69adeb20ab777b7` binary, with startup `--serial-workers`. Frozen saved audit independently recalculated and fully matched with the saved audit. All right 606 native replies confirm `serial=true`, `mode=caller_serial`, `worker_pool_created=false`, `native_task_parallelism_cap=1`.

Both profiles use realtime native duel seed 223 / side 1 / 400 cm/ timeout 10 000 ms the same save/settings/scenarios, polling 20 ms and sampler 20/50 ms. Actual limits of both launches: `cpu.max=200000 100000`, `memory.max=6442450944`. Lease, policy actions and models are missing; outcome — genuine `time_limit`.

| Measurement | Default v1 | Serial v2 |
| --- | ---: | ---: |
| Active ticks | 300 | 300 |
| Active tick median, ms | 5.489 | 18.259 |
| Active tick p95, ms | 7.487 | 24.127 |
| Active tick max, ms | 15.849 | 31.107 |
| Active ticks >33 ms | 0 | 0 |
| CPU wholesomely systemd service, s | 16.383 | 12.564 |
| Wall wholesomely service, s | 16.208 | 16.501 |
| Cgroup CPU in sampled window, μs | 12 675 860 | 8 795 425 |
| Throttles / throttled μs in sampled window | 3 / 228 311 | 0 / 0 |

In this one-off comparison serial reduced CPU wholesomely service on 23.31%eh wall grew 1.81%. The tick was performed more slowly. Service costs include setup, data collection and storage; sampled window other dimension. This observation of CPU and parallelism flow rate is not evidence of improvement tick latency.

601 external samples observed 1–2 threads; no streams with the name `Workers [n]`.  loading thread is a process that? native task cap=1 describes dispatch Workers, not a global limit to all threads processes.

[comparison.json](comparison.json) it stores the actual argv, worker mode, SHA raw journals, source/library manifest and frozen Gate11 archive/environment, together with comparison [v1](../native-cpu-profile-v1/README.md). [external-metadata.json](external-metadata.json), launcher logs, resource report  JUnit – Compact Precise Copies. Mutable remote source/library not used as evidence of closed previous launches. Raw journals, binary and weights are not copied to the repository.

Gate10 in-fight failure it's not reproduced here. This diagnostic does not prove its cause or correction, does not contain NN verification, and does not give quality, selection, model-gate, or QQ fresh-eval credit. Native mechanical parity separately assessed in root-owned Motor20.
