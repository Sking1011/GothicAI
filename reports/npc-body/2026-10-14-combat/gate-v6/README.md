# Gate v6: closed known audit

**Known audit — PASS**, issues empty. Completed 3 shadow, 24 conventional realtime
and 6 reaction episodes. Audit process wall — 42,099 s; internal reader wall —
42,019438 s Stage 8 remains **IN_PROGRESS**: next [load finished
FAIL](load-failure.md), fresh screening never-start. There's no general combat score.

Selected weights, normalizer, seeds and quality thresholds retained.
Private CPU profile  PyTorch intra-op **1** is used for the default 2;
interop remains **12**. Closed reader I checked the profile of each
**2205 present forward calls**: shadow 802, ordinary 1387, reaction 16.
Warmup in fact observation calls not entering. Frozen focused tests:
runtime CPU profile 48 PASS, final evaluation 63 PASS.

| Architecture | Maximum model p95, ms | Maximum observation → arbitration p95, MS | Maximum collector → send p95, MS | Minimum healthy neural control |
| --- | ---: | ---: | ---: | ---: |
| GRU | 1,440461 | 9,690933 | 5,542793 | 1,0 |
| MLP | 1,364769 | 9,381393 | 5,833228 | 1,0 |

It's **maxima case p95**, not generic pooled percentile.
Model maximum GRU pertaining distance side0 (29 samples). Arbitration/send
maximum may have sample; counts and the corresponding case is retained
in JSON. The memory steps are in the old latency budget.

Both GRU reaction blocks are actual: action9 began execution through the
66 game MS after the observed swing at the incoming window 166 ms.
On every side final HP300, received damage0, blocked hits1,
neural control1, fallback0. Reaction model p95 — 1,202355/1,320276 ms
four-step; collector-send — 5,542793/5,542474 ms.
The usual neutral block results are also saved: GRU 0/2, time_limit;
they are not rewritten as a reactive success benchmark.

[Compact JSON](known-summary.json) it contains the metrics of all 33 case,
assemblies of the actual execution profiles, HP/effect proof for two blocks,
33  raw SHA bindings and SHA of the original reader report.
All right **295** starting-point raw bindings remain in the bound original;
during active load, large journals were not hashed again.
Hash the report and two small episode metadata are calculated when extracted.

Original:
`/home/kaifat/gothic-ai/body/data/stage8-final-gate-v6/validation/known-audit-v1/report.json`,
SHA-256 `7b76bbfe1ab517874db59696dcdd00e2619e03a00f3d82764b8ddb1617a742ed`.

[Refusal gate-v5](../gate-v5/README.md), including memory-only spike 18,962995 ms,
preserved. New CPU1 score doesn't establish cause of previous spike.
[Native14](../motor-v14/README.md) and [queue15](../motor-v15-queue/README.md)
remain separate unaltered proof.

Extraction — read-only; models, tests, runner and service actions
the preservation of this report was not carried out. Active load data not read.
