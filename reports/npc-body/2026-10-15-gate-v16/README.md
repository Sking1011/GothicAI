# Gate v16: phase-admission 8 — PASS

15 october 2026 years Ryzen 9 3950X (without virtualization, Ubuntu 26.04). Independent
known-  load audits and final report passed without comment:
`implementation_ready`, `checkpoint_ready`, `combat_gate_ready` — true. Compressed
hash-summary: [summary.json](summary.json). Full data
remain in Ryzen in `~/gothic-ai/body/data/stage8-final-gate-v16`.

Weights of GRU/MLP (`e9a605…93b3eb` / `d17752…073c9`), normalizer, 20 fresh
seed, (task success is not worse than native on 15 p., neural control ≥ 0,95,
model p95 ≤ 5 ms, collector → send ≤ 20 ms observation → arbitration ≤ 100 ms),
strict masks/freshness and 100-ms age guard.

## Fresh screening: 20 New seed, lockstep

| Task | Native | GRU | MLP |
|---|---:|---:|---:|
| distance | 20/20 | 20/20 | 20/20 |
| attack | 20/20 | 20/20 | 20/20 |
| block | 0/20 | 20/20 | 20/20 |
| native_duel | 9/20 | 20/20 | 20/20 |

## Realtime

| Run | Neural control (min) | Model p95, ms | Collector → send p95, ms | Observation → arbitration p95, ms |
|---|---:|---:|---:|---:|
| Common scenarios (16 of neural episodes) | 1,0 | 1,24 | 2,01 | 3,38 |
| Defensive response (4) | 1,0 | 1,30 | 7,27 | 8,83 |
| Load: 4 NPC in one world, 8 neural cohorts | 0,989 | 1,14 | 3,72 | 5,98 |

The block starts through 66 gaming MS after swinging at the 166 ms; runtime fallback — 0.

## What has changed compared to the stoppage Codex

See also. [continuation-report](../2026-10-15-stage8-resume/README.md): FAI-clerk
when the target exits the cone of view, the missed solution instead of release, the order of steps
collector, spaced heartbeat. Proof new runner on the Ryzen: `stage8-motor-v26`
(complete native parity with reference API, realtime, visibility, compact, faults), and
`stage8-motor-v27` (turn). Previous v1–v14 Failures Are Tied to Registration; v13 and v15
frozen, but not registered.

## Limitations

- **Services were not measured.** The role of `remote_host_not_measured`: No Ryzen  ASR, TTS,
  Decider  Gemma is not the same as CPU. `service_gate_ready=false`. Service
  report remains separate on dev-ubuntu (the latter Gate11 native: Decider and Gemma above
  10%).  `stage8_readiness_scope` tag in v16 is wrongly said
  `combat_runtime_and_candidate_services`, rightly — `combat_runtime`. Corrected for
  next launches.
- Screening  lockstep: Policy decides without delay. Delays checked
  separately realtime.
- It's a stage admission 8.  gate on 100 paired seed with confidence intervals
  (plan, 9–10) stages are still ahead; `release_ready=false`.
