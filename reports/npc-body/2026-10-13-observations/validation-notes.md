# Verification of the implementation of the phase 3

13 october 2026. [Final report](body-observe.md), [numerical](../../../docs/npc-body-observations.md), [premeasurement](../../../evals/npc-body/body-observe-v1.json).

## Implementation and verification

Common CPU builder is completed after completion world/player/animation/camera update before the teams benchmark. In the observed NPC remain native AIPhysics, Damage and Animation. The server has a normal `Gothic2Notr` and `gothic-body-runner`; new bridge messages have a version of the protocol 16.

Targeted circuit, transport and parser checks performed before full server series launch:

```sh
server/.venv/bin/pytest scripts/tests/test_body_observe_report.py \
  server/tests/test_body_observations.py server/tests/test_protocol.py
```

**64 passed.** Checked strict types, finite numbers, dimensions, epochs/sequence, hidden target features, break speed, bounded cache/queue, /reconnect load and first pack race. Bash syntax, Python compilation and `git diff --check` passed. Pytest simulations were not performed simultaneously; no model or series game on Mac was launched.

Before being included in main, an additional check found the incompatibility of conventional bridge: Python limited `session_epoch` to 1,  shared native encoder transmits opaque ID process. The circuit accepts positive strict integer, checks the session of each row; cache rejects someone else's session to new connection/hello. A small fixture from two real `stage3-v1` strings is added, without response envelope runner. 53  Python bridge/protocol target tests passed, including acceptance of this package, rejection of mixed sessions and change of process. This Python edit does not change the tested simulation and measurements headless.

## Server series

The full series uses one process and consecutive fresh-world resets: three alternating pairs of observer off/on over 90 game seconds real overflow, four privacy cases,  seeded mortal melee duels off/on and 600  realtime seconds for four native fighters. Tall HP this particular load scenario saves real damage without any invulnerability or healing. Runtime guard checks active AI LOD, native ownership, distance to observer and no death;  validator requires every NPC to be combated in every minute interval and a real loss HP.

**Final `stage3-v1` passed:** suite exit 0, validator `complete`, failed gates 0. The entire series took 15 min 13 s; ASR/TTS  active/running remained with the previous PID.  ten-minute phase gives 52 812  600 067 ms between the two first and last sample, without row/event drops and missed period buckets. Four NPC they attacked at all ten minute intervals; confirmed loss HP: 7 788 / 5 446 / 5 702 / 9 362 points.

Realtime p95  66 game / 67,76 wall ms, maximum wall 91,30 ms.  p95 — 0,273 ms on combined four-actor steps; long phase p95 0,271 ms, max 3,321 ms. The whole series max 63,325 ms p95 budget is not hard maximum. Bulk IPC packets (up to 189 lines per request) in long phase have p95 2,328 ms; these costs are included in the simulation step, and not issued for the cost of one actor forward.

Median throughput off/on — 69,41 / 70,19 substeps/s; slight positive difference relates to measurement variation, acceleration from subscription is not claimed. RSS  long phase 634,33 → 634,58 MiB, FD 7–8 and threads 17; process HWM 737,70 MiB includes previous phases of the same process. CPU long phase user+sys about 564,17 s with 600,61 wall s.  graphics/audio devices are not available; renderer/GPU process not used. Unit status is not a measure of delays ASR/TTS.

The load is folded by native hooks, /visibility, 16 Landscape/Object rays, string encoding, engine journal, watch list and processing/sending IPC of one simulation step. Timing journal — measuring-point; its own record is excluded from cost timer but is included in the paired throughput. P95 counts as four NPCwithout dilution setup ticks and privacy fixture two-actor. Periodic game/wall cadence checked separately from additional event lines.

Raw engine journal and actually delivered packets are saved on the `dev-ubuntu`. The repository remains a compact report, provenance, scripts/config and small privacy oracle; the big magazines and assets are not mirrored here.

 evidence — `/home/kaifat/gothic-ai/body-headless/runs/stage3-v1/`, Compact Local Copy — ignored `data/npc-body/observe/stage3-v1/`. Re-launch uses a new name to keep provenance from the previous series.

## Corrections discovered by the inspection

Read-only the audit found that `hasAnim(AttackBlock)` was spending C RNG. Availability probe checks for specific block clips and saves native RNG.  native off/on final comparison tests passivity on ordered combat trace.

NPC can remain `npcRemoved` after being removed from the active world. Observation is taken at remove, not delayed to destructor. Every subscription /reset changes observation epoch; each process has a separate session ID.

 privacy fixture teleports clearly disabled the speed derivative. After the reappearance of the target, the first velocity is also not considered reliable; hidden movements do not update last-known state.

The first short run detected a oracle error: the coordinates of the setup command were compared to the next tick shot, in which the real root motion had already moved the target. Separate privileged `body_observe_probe_sample` it is now in the same phase and substepwhat actor input; tolerances not increased. Repeated short run confirmed all four cases, correct data and accurate accounting overflow.

Availability mask informational. Lease, final masks, executor results and body management are all phases 4; GRU no training.
