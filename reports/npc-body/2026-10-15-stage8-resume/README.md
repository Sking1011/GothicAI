#  8 Stage: Continuation after stopping Codex

15 october 2026.  GRU/MLP, dataset, normalizer, fresh seed and all thresholds
(`neural control ≥ 0,95`, model p95 ≤ 5 ms, collector → send ≤ 20 ms,
observation → arbitration ≤ 100 ms, age guard 100 gaming MS, strict masks/freshness)
unchanged.  gate Service – a separate report, as the user decides.

## What is GRU and what is corrected

| Defect | How it manifested | Correction |
|---|---|---|
| Loss of target from cone of vision after strafe | `targetValid`  `canSeeNpc` is required, so all activities, including `TurnToTarget`, were masked, and the body left the nearest border native AI. Gate11 load: GRU0/2/3 `control_lost`. Native FightAlgo visibility does not check and between primitives do not trust the goal | Contractor before 400 ms. does the same FAI- Turning (`implTurnToFai` + `FaiMove`), the decisions are disguised. If the target is not visible after that, release as before. Trace `controller_recovery_turn` |
| Two outdated failures in a row | The collector was making an obvious release, the arena considered it an infrastructure failure and broke the whole thing suite | Such a refusal is now considered a missed decision: remains in the denominator of the share of management, ownership is retained |
| Manifold delay | V load four-four runtime they took turns walking until any team was sent, the team was late for the next tick | The first steps are NPC, which can decide, and their team leaves immediately after their step. Receipt → send p50 4,3 → 1,6 ms |
|  heartbeat surge at launch | After `arena_start` four-four heartbeat in a row, each was worth a tick of catch-up, the first lines were outdated (gate v12) | `body_acquire` is considered an extension. One lease is extended for a call, the rest only when half has passed watchdog |

 load `stage8-dev-sched-v5` test (same weights): 12/12 cohort `time_limit`, fallback 0,
neural control GRU 0,980/0,982/0,982/0,968, MLP 0,980/0,959/0,984/0,974.

## Formal runs

- Proof new runner (`0214e3cf…adce`): `stage8-motor-v22` — setup (native parity, API),
  realtime, visibility, compact, faults — PASS; `stage8-motor-v23` (turn) — PASS.
- Gate v12: preregistration PASS, known 3/24/6 independent known audit **PASS**;
  load **FAIL** — first GRU cohort, `observation_too_old` at launch (splash heartbeat).
- Gate v13: frozen with the old registration code, not registered or launched.
- Gate v14: preregistration PASS (v12 tied as a failure,) shadow and reaction collected;
  realtime **FAIL** —  `native_duel-223-0-gru` duels tic runner 30–75 ms,
  the line reached the model via 134 gaming MS, age guard → release.
  Load  fresh screening v14 did not start.

## The remaining blocker is the environment, not politics

`dev-ubuntu` — total KVM  12 vCPU. Runner monothreaded (`native_serial_workers`),
it works with `Nice=10` under `CPUQuota=200%`. Tick 2–4 NPC costs 18–26 ms from 33. When
the machine is working on someone else's work (Forgejo CI ChromVoid collects Rust on all cores with the engine
`nice 0`, containers of other projects), tics are periodically stretched to 50–75 ms.
PSI the unit shows expectation of CPU (`cpu some` about 128 ms in the window), without pressure on the
memory and I/O, without trottling quotas and without steal. This surge exceeds 100-MS age guard
and fails to run regardless of quality GRU.

Continuation options (user decision needed):

1. Realtime- `Nice=0` phases run: fair share vs. CI, 200% quota retained.
2. Run gate when CI and other server tasks are stopped.
3. Speed up runner tick (limited pool of 2 streams instead of serial or cheaper
   diagnostics). We need new proof runs.
