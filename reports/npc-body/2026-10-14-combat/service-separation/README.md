# Separate Service Report: Saved Gate11

 **FAIL**: four-in native NPC p95 Decider grew **10.59663%**, Gemma on **31.21631%**. Threshold remains **10%**; baseline  native comparison contains **20 actual measurements** of each service. ASR −1.24908%, TTS +8.36735%. These results describe the native load on the shared server; causal effect of GRU is not established.

| Service | Before p95, ms | Native p95, ms | Change of change | 10% budget |
|---|---:|---:|---:|---|
| ASR | 817.536568 | 807.324908 | −1.24908% | PASS |
| TTS | 437.162087 | 473.740987 | +8.36735% | PASS |
| Decider | 68.927712 | 76.231724 | +10.59663% | FAIL |
| Gemma | 109.876405 | 144.175764 | +31.21631% | FAIL |

Physical Admission to **FAIL** regardless of service budget. GRU cohort0/2/3 lost visibility and ownership at 2067/3700/7400 ms; only cohort1 passed20with.  unhealthy service windows shortened does not provide a valid comparison GRU. MLP cohort0  infrastructure `unexpected_control_loss:released` ended after the failure `target_invalid`; partial. Old frozen Gate11 data and results have not been overestimated or changed.

At the explicit request of the user, the new preregistered protocol enters the `service_gate_role=standalone_report`, version1.  p95-budget failures service only included in separate report; everything source/PID/count/cadence/healthy-window check-and-fight p95≤5/20/100ms neural control≥95%, zero invariants/softlocks and no-fallback remain mandatory. Configs without a role retain the previous coupled mode. CLI final/load readers changed; they retain additionally `body-stage8-services.json`. Combined readiness is indicated separately; service FAIL not become PASS.

One SafePeer calibration allowed attempt ended with FAIL (6 episodes approved2=0/5=2/11=0 the requirement of 2 for each). Attempt stopped: full collection, training, child279, the new gate and fresh screening are not open.

Numbers and original file SHA taken from an independently verified [preserved prior audit](../guard-reader-v1/prior-gate11.json); [report.json](report.json) this source is linked to frozen environment/declaration and the original source service receipts. The magazines and weights were not copied here.  readers change verified [175  dev-only -targeted tests](validation/README.md); they didn't run models, games or service workload.
