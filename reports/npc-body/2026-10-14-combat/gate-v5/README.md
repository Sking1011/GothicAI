# Gate v5: latency failure in known reaction

Known audit — **FAIL**. The only one issue:
`block-reaction-223-0-gru: model_step_ms missing/exceeds budget`.
 3 shadow, 24 of the usual realtime and 6 reaction episodes completed.
Load  fresh screening did not start; there is no overall combat PASS.

GRU he performed a true block9 on both sides: HP300, neural control 1,
without runtime/native fallback.  side0 's first control step took 1,243341 ms,
backend inference — 0,781786 ms; collector → send — 6,157565 ms.
Successful timely protection does not cancel a separate latency gate.

| Periodic image | Mode | Receive → process begin, ms | Process wall, ms | Backend inference, ms |
| --- | --- | ---: | ---: | ---: |
| 5, game 16361 | Solution block9, dt0 | 4,743063 | 1,243341 | 0,781786 |
| 7, game 16427 | Locked, memory-only | 0,166033 | **18,962995** | **18,459441** |
| 9, game 16461 | Locked, memory-only | 0,134932 | 0,792226 | 0,385123 |
| 11, game 16527 | Locked, memory-only | 0,272421 | 1,248120 | 0,775954 |

Process wall recalculated by process BEGIN/END collector runtime.
The `model_step_ms` field in the original latency journal is equal here backend inference;
in summary, these values are kept separately. The second step's surge is greater than
the constant **5 ms** threshold remains in the audited sequence and
it is not excluded as a non-managing step.

Before the series two GRU warmup forward occupied 0,949641 and 0,206949 ms.
They use synthetic zero input, reset returned hidden and do not get
battle-off.  CPU/thread measurements for four real steps
no: OS stall as cause of spike **proven**.

[Compact JSON](known-failure.json) they keep all four steps and clocks,
warmup, real command/execution block events, both audited GRU
reaction  issues and 24 source SHA bindings plus suite SHA.
Selected weights and normalizer previous — [defence-v2](../defence-v2/selection.json).

Next gate-v6 is planned with private CPU backend opt-in: one thread,
formerly default 2. Weights, normalizer and quality thresholds are retained;
the result of the new run has not yet been measured. [Native14](../motor-v14/README.md)
 [queue15](../motor-v15-queue/README.md) remains a successful individual proof.

Originals are unchanged:
`/home/kaifat/gothic-ai/body/data/stage8-final-gate-v5/` on dev-ubuntu.
Brief received read-only; while maintaining models, tests and simulations
 raw journals, weights and binarys were not copied in their entirety.
