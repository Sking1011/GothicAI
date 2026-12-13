# Queue17: genuine post-tick ordering — FAIL

On the same runner `a1695d…bc0c2` as in [Motor16](../motor-v16/README.md),
 `body_control_status` query has returned to its previous state of ** due physical
tick**. Probe completed with exit2
`queued numeric/status query replied before its due physical tick`.
Original status=collected it means a retained collection, not audit PASS.
 failed raw remains unchanged; retry credit no.

[Compact JSON](failed-summary.json) maintains precise three chains, 21 SHA
binding source/raw/service/resource files and separately three closed Gate9
test XML bindings. Clock integers rounded. READ/reply/BEGIN/END
measured Linux CLOCK_MONOTONIC domain; inference future EMIT
for this conclusion is not used.

| Request | Due ns | READ ns | Reply ns | Next Next post BEGIN ns | END ns |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 | 1112734176246554 | 1112734196027605 | 1112734196764587 | 1112734197511767 | 1112734214846055 |
| 81 | 1112734410246554 | 1112734411508480 | 1112734412115468 | 1112734412197221 | 1112734430155248 |
| 153 | 1112734810246554 | 1112734820777391 | 1112734821922026 | 1112734822991171 | 1112734846548334 |

All three query read in started/unpaused realtime. At request8, the previous
Tick17 END —1112734195979706 ns.  deadline is already overdue at 19,781051 ms
 READ is present, but reply contains step17/game16327. Only then, the same deadline
executed by Tick18: BEGIN/END given step18/game16361. For request81 and153 reply
it's also one of the two behind physical tick: step24→25 and36→37. It's real
execution order, not lack of coverage of test scenario.

The journal contains 61 BEGIN,61 END and 301 READ, everything423 diagnostic records with
continuous seq. Locked30 priority `body_heartbeat` admissions,
more than deadline; it's heartbeat, not30 body_action.
Arena ended up being the usual time_limit1500 both HP300 and scripted owner
preserved. These facts are not overruled query ordering FAIL. Six pure reader tests
passed, but also does not replace the physical test.

Gate9 targeted tests: runtime101, final78, combat-reader82 — PASS.
Quality cases and real model forwards — **0**, quality phase directories is missing;
load/fresh screening never-started. There is no overall gate PASS combat.
Native fix and subsequent Motor18/Queue19/Gate10 expected;
 normalizer, masks and quality thresholds.

Resources/log and four service before/after bindings are stored in compact.
 active/running services with the same PID within probe/test intervals; new
protected latency measurement not declared. Extractor never run the model,
tests, simulations or services. Full journals remain in the
`/home/kaifat/gothic-ai/body/data/stage8-motor-v17/pending-input-probe/`.
