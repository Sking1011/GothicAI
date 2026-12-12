#  5: headless Arena and runner Episodes

**Ready, 13 October 2026 of the year.** The full `stage5-v2` series is executed on `dev-ubuntu` in one CPU runner. In the current worktree, reset is implemented from the save control, launching and promoting the episode in lockstep, scripted provider, combat micro-episodes, native AI pair comparison and speed measurement. [Plan](../../../docs/npc-body-control-plan.md) updated; [interface](../../../docs/npc-body-arena.md) described separately.

Verification based on actual IPC, arena/control/mechanics journals and numerical observations. An independent audit confirmed the SHA-256 of all 650 source logs, the 3113 engine files in the archive and the report's link to the executable binary. Machine report (3,9 MB, not stored in the repository dev-ubuntu `~/gothic-ai/body-arena/reports/stage5-v2-final/body-arena.json`), [short-metrics](validation-summary.json), [manifest](manifest.json) and [report-back](body-arena.md) are kept close by.

## Reset scripts

The series contains 130 arena records: 100 state change cycles and reset, one final reset control, five microepisodes, 12 paired duels and 12 episodes throughput. Everyone used one runner PID `3236185`.

Before each stress reset, a real strike reduced the opponent's HP by 70, jump back changed his position, and NPC remained scripted active-management wait. All 101 initial states matched in HP control, gear, positions, directions, goals, queues, waits, posture and control state. Runtime IDs/epochs changed; the adapter was clearing the cache of observations command IDs, leases and recurrent token. Stress episodes were deliberately interrupted by reset and are `infrastructure/reset_requested`; this is a check of interruption, they are not considered normal combat outcomes.

Reproducibility refers to the initial semantic state with the same seed/setup. The beat identity of the whole world and the complete further duel is not declared. Before `arena_start`, participants are in a prepared state; after the start of the event are obtained from the real simulation without reconfiguring the fighters.

| Verification | Actual result |
|---|---|
| Distance | 207,334 cm, condition ≤220 cm held 200 gaming MS |
| Attack | Native melee damage 70; HP counter-fighter 300 → 230 |
| Protection | One real blocked kick; HP both 300 |
| Native terminal | Opponent of down with HP 0; primary HP 230 |
| Time limit | `time_limit`  33 game MS, no winner |
| Legacy baseline | Seeds 17/29/43: 0 differences 1077 ordered mechanics events and 3198 physics steps; drift position/yaw 0 |

Baseline compared to the native-off archive of the 3 stage, separate from the new arena. This reference doesn't exercise `def_par_window`; the coincidence of his trace does not extend the coverage of such mechanics.

The pairs of duels match seed and the state of the acquire; the parties physically switch places. On seeds 17/29/43 and two sides native primary won a 4 duel and lost 2. Scripted primary: 0  2 defeat, 1 time limit, 3 `control_lost` due to loss of target from view. These results test the environment and show a limitation of the current scripted provider; they don't value the future GRU.

`control_lost` the ownership event is recorded as long as both fighters are alive simulation step. Three such fragments are excluded from future actor updates; continuation native AI off-count candidate. Final observation is taken before cleanup/reset. Death, Successful Task, time limit, Loss of Control and infrastructure failure differ.

## Throughput

 12 scripted duels with initial distance 150 cm and 10 limit of game seconds are measured. It's all over `time_limit`; `control_lost` there was no such thing as a. From 178 received 176 commands, native segment: 138 ended and 38 was cancelled outcome. Two accepted but not started teams are excluded. Locked ticks, `continue`, heartbeat  status is not considered policy decisions.

| Metric | Measurement |
|---|---:|
| Real transitions, Diagnostic/Suitable for actor update | 176 / 176 |
| Excluded benchmark episodes / transitions | 0 / 0 |
| Wall time with reset, IPC and local provider | 71,228 s |
| Transitions/s with reset | **2,471** |
| Transitions/s only rollout | 3,038 |
| Episodes/s with reset | 0,168 |
| Substeps/s with reset | 50,542 |
| Reset p50 / p95  throughput series | 1,094 / 1,163 s |
| Reset p50 / p95 in 100 stress cycles | 1,107 / **1,168 with** |

Initial budget environment – 32768 solutions no longer than 6 hours, minimum 1,517 transitions/s. For end-to-end throughput, this criterion is met.

| Number of decisions | Forecast of collection time at measured speed |
|---:|---:|
| 32768 | 3  41 min |
| 100000 | 11  14 min |
| 1000000 | 4  16 hour 25 min |

This is a linear forecast for a given scripted workload on one runner. It includes reset and IPC, excludes future GRU inference, optimizer and stage date recording 6. Scripted the trajectories themselves are not on-policy PPO datasets. Neural network and training at this stage did not start. For future series, the speed of transitions is considered to take into account the total benchmark wall time, including the time for `control_lost` fragments excluded.

## Load and check

The full server series took 449,68 s; CPU user/system — 737,07 / 34,17 s, peak process RSS — 736,20 MiB, swap — 0. V 266 `/proc` photo runner had 17 streams 8–10 file-descriptors; GPU, display  audio descriptors was not available. Systemd showed peak cgroup memory 2,9G; this value includes the memory of the group and is not equal to the RSS of the process.

Runner launched by a separate transient unit user with CPUQuota 200%, MemoryMax 12G, Nice 10 general simulation lock. ASR/TTS remained `active/running` same MainPID before and after; the Docker and the containers have not changed. This is a check of the status of services, measuring their p95 latency under joint load refers to the future integration of the model.

Targeted checks have been carried out 2419 native resolver assertions, 11 Python adapter tests and 53 reporter tests. Python and the simulation was performed consistently. The independent audit also checked all 260 actor damage/block summaries with raw HP/events and checked six physical mirrors setup. The full GUI e2e tests were not launched at this stage.

## Sources and re-checking

Archive of the full series: `~/gothic-ai/body-arena/runs/stage5-v2/` on `dev-ubuntu`. It stores source archive, its own binary, configuration, manifest and source logs. Base Git HEAD — `979d343354ea7bf711a53fce1331c83b31080a27`; changes to the current worktree are included in the archive, this HEAD does not indicate a separate commit implementation.

| Artifact | SHA-256 |
|---|---|
| Runner binary | `d2895c9bbb3b994b2c21b27b24af8a0e620c5b3b56fb60f317fffa79c8b18ce1` |
| Engine source digest | `9d75c6d4658ffe5d71d57c87750ae9106ea388816baab656f7f465de6468fc64` |
| Source archive | `d605a42f13ce4d6e5661ce319ee187c8726720d30d571ac3f62f00ca575219ba` |
| Config | `e331a23ad53cdf7ae525486a43f4a5e0a88f11b738c5d5008f3ae3bce5bc8e97` |
| Final reporter | `3bf81cad01d42b29611a52f665b9f8ef1c91296c4e52891804d0cfebac0504a7` |

After the reporter series, it is clarified: diagnostic transitions and transitions from suitable for actor update episodes are shown separately, while feasibility and prognosis use the second episodes. Due to the lack of `control_lost` in the throughput series, the numerical results have not changed. Original archive, journals and original reporter (`957254e2c206b2433ab1e640f22347bfe0558de4e37ddc34ed41662ca7198a05`) saved. The final report was created separately in `~/gothic-ai/body-arena/reports/stage5-v2-final/`; its code, helpers and configs are fixed in the subfolder `code/`.

Re-checking on the server reads existing logs and does not run a simulation:

```sh
python3 ~/gothic-ai/body-arena/reports/stage5-v2-final/code/scripts/body_arena_report.py \
  ~/gothic-ai/body-arena/runs/stage5-v2 \
  --native-reference ~/gothic-ai/body-headless/runs/stage3-v1/native-off \
  --output-dir ~/gothic-ai/body-arena/reports/stage5-v2-recheck
```

Next phase of the plan is recorder, validated trajectories and server dataset. The budget for the large fee should be recalculated after adding recorder and inference.
