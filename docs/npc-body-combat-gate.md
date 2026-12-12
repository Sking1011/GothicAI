# Stage 8 GRU combat acceptance test

Status: **history journal of 8 to 14 October 2026 .** Stopping on preflight is removed 15 October combat gate passed (gate v16, [report](../reports/npc-body/2026-10-15-gate-v16/README.md)), the result is in the [stage 8](npc-body-control-plan.md#8-stage-management-in-the-headless-arena-and-error-analysis). The working model of the battle is now P30 (9 stage), not the weights from here.

Status at 14 October: **STOPPED_AT_PREFLIGHT**. The only additional SafePeer
calibration did not pass the criteria of physically confirmed coverage; job
stopped by user restriction. [Outcome of the standstill](npc-body-stage8-stop-report.md).
 child `stage8-defence-bc-v2` assembled
72/72 complete blocks, complete all six BC candidates,
 GRU/MLP weights recorded and an independent numerical audit passed.
Gate-v3 known audit R2 — PASS: GRU I have completed two of these blocks with HP300,
control 1 and fallback 0. Subsequent [gate-v4](../reports/npc-body/2026-10-14-combat/gate-v4/README.md)
completed the known series, but failed to pass the control threshold in one scenario
distance: 2/3 of the decisions made, one strict stale rejection, without fallback.
Native14 and a separate queue15 sample completed. [Gate-v5](../reports/npc-body/2026-10-14-combat/gate-v5/README.md)
 known 3/24/6 collected but failed latency gate: second, memory-only step GRU
took 18,962995 ms at the threshold of 5 ms. Both of these blocks have been preserved HP300,
control 1 and fallback 0. [Gate-v6 known audit](../reports/npc-body/2026-10-14-combat/gate-v6/README.md)
it was completed with private CPU intra-op1: known 3/24/6 closed, issues empty.
Both are real GRU block HP300, control1 and fallback0.
[Load gate-v6](../reports/npc-body/2026-10-14-combat/gate-v6/load-failure.md)
 FAIL: 10/12 cohorts, MLP stop after processing delay and
partiality Gemma p95. Fresh screening never-start;
[Gate-v7](../reports/npc-body/2026-10-14-combat/gate-v7/README.md) stop
up to quality cases: shadow0, preexisting GC ownership. New Gate-v8 frozen,
preregistration PASS  50,177 s; targeted runtime76/final70 PASS.
After release simulation lock [known audit gate-v8](../reports/npc-body/2026-10-14-combat/gate-v8/README.md)
 3/24/6 closed, issues empty, both GRU blocks task_success/HP300.
[Load gate-v8](../reports/npc-body/2026-10-14-combat/gate-v8/load-failure.md)
 5/12 cohorts closed and FAIL ended: GRU1 was the next strict masked
failure to change the current focus during the strafe target. Native20/20
protected p95: TTS +10,02641%, decider +24,24811%, Gemma +51,08487% with
budget10%; ASR −0,97253% passed. GRU5/20 not valued.
[Motor16](../reports/npc-body/2026-10-14-combat/motor-v16/README.md) passed full
native parity 17/29/43 without distinction, realtime4, visibility8, compact10 and all
37 Body API blank-sheet issues. Separate
[Queue17](../reports/npc-body/2026-10-14-combat/motor-v17-queue/README.md)
 FAIL ended: three `body_control_status` responses sent before now
past-date next tick. Gate9 passed targeted runtime101/final78/
combat-reader82 tests, but did not run quality cases or model forwards.
[Motor18](../reports/npc-body/2026-10-14-combat/motor-v18/README.md) and
[Queue19](../reports/npc-body/2026-10-14-combat/motor-v19-queue/README.md)
passed: full native parity 17/29/43 without distinction, API37/realtime4/visibility8/
compact10 and four unchanged stringent queue checks.
[Gate10 known collection](../reports/npc-body/2026-10-14-combat/gate-v10/README.md)
 FAIL ended to load/reaction/fresh: shadow3 and ordinary22 completed,
next GRU native_duel gets a boost control 12/13 and age fallback with release.
The cause of long native operations is not yet proven.
[Motor20](../reports/npc-body/2026-10-14-combat/motor-v20/README.md) and
[Queue21](../reports/npc-body/2026-10-14-combat/motor-v21-queue/README.md)
 serial-native Binary a83efa native/queue proof. Gate11 frozen:
preregistration PASS  26,768 s, targeted runtime101/final94 PASS. Independent
known audit closed 3/24/6: PASS over 39,393 s, issues empty, actual serial
worker profile checked. Subsequent
[load Gate11](../reports/npc-body/2026-10-14-combat/gate-v11/README.md)
closed FAIL: after native4/GRU4 partial MLP0 finished
`unexpected_control_loss:released`. [Causal report](../reports/npc-body/2026-10-14-combat/gate-v11/load-failure.md)
 GRU handoff confirmed after completed RightStrafe/Idle  runtime fallback
 native protected Decider/Gemma +10,59663%/+31,21631% on budget10%.
Last SafePeer calibration closed six episodes without infrastructure failure
and with HP retention, but gave approved action2/5/11 = 0/2/0 at demand
2/2/2. Child279 no new weights are created, no new weights are trained; combat-addition gate
this attempt was not launched. Fresh never-start. Weights selected207,
normalizer and the thresholds combat former. Secure services are being considered
separate report with the previous budget10%; their FAIL saved.
There is no gate PASS, and no fresh screening has been launched.

Verified backend `stage8-motor-v7`:
`44eff82c4980fe1e54e1b69f5ed2ecc4d6d94c726bc94f23d45fde868620f84c`.
Native parity on 17/29/43 matched; the real realtime probe has passed four
 NPC/RNG stream, keeping the world to start, free tics and immutable
terminal. Native resolver: 11 sets/ 2498 assertions. Profile Python-set:
215 check-in `stage8-combat-v6`.

Backend `stage8-motor-v10`,
`04d45057b9e3393bb3e641c580008aec19283bff7c377eb8d6a0363f23d5c5d4`,
passed 37 [check-up Body API](../reports/npc-body/2026-10-14-combat/current-api-v1/body-api.md)
preserved native parity; focused resolver — 2534 confirmation.
It confirms the mechanics and the contract, not the quality GRU.

Motor-v12 (`d44ef8a769c49226ea4ee08a024b43dd64bcddaa942183edfb9343eb03b3caaa`)
passed 129 Python checks, complete native parity on 17/29/43, realtime with
four-four NPC all 37 Body API scenario. Physical replay (4,2 MB, not stored in repository: dev-ubuntu `~/gothic-ai/body/data/stage8-motor-v12/visibility-boundary-probe/probe.json`)
preserved prefix from 64 scripted commands to 7567 ms, real damage 70,
`T_STUMBLEB` 360 and four owners without premature release.
Next Motor-v13 completed in binary
`cd8abf1364b736a2d961f3969316e73b99a04b39881f644bbc711550506a2a8c`:
full native parity 17/29/43, API37, realtime4, visibility boundary8 and compact10
passed; focused tests — 10+49. [Motor-v13 proof](../reports/npc-body/2026-10-14-combat/motor-v13/README.md)
links the results to the original reports. Model quality of these tests
fail to appreciate.

Previous [Motor-v14 proof](../reports/npc-body/2026-10-14-combat/motor-v14/README.md),
runner `ac2dfe85bc7dd255f08e3eff5502594f854241ee04985f698569f527d2652263`,
passed full native parity 17/29/43, API37, realtime4, visibility8 and compact10.
His first queue try saved FAIL: real priority admissions — 0.
[Queue15 same-binary](../reports/npc-body/2026-10-14-combat/motor-v15-queue/README.md)
 13 confirmed priority heartbeat, one post-tick read request and two
 wait11 teams with accepted/started without failure; six-six reader tests passed.
Heartbeat admissions  13 is not a priority combat.

Working circuit – `codex/npc-body-api`, simulations and models – only `dev-ubuntu`.
The initial data, weights and results of the 7 stage remain unchanged in the
`~/gothic-ai/body/data/stage7-bc-v9/`. New experiments are being conducted separately
directories, codeshots, binary/source hashes and source event log.

## Reason for loss of visibility

 `stage8-visibility-v1/v2` Diagnostic Runs Compare Both Sides of Duel
 seed 29 with previous weights GRU/MLP. Additional diagnostic events
show the actual `canSeeNpc`, direction of BIP01, yaw of the body and both beams
appearance. These fields are audited and are not included in the 184 numerical features of the model.

In case of GRU failure, the geometric rays are free, the distance is permissible, but BIP01
squirts out of sight. Native AI during `faiWaitTime`, it continues to cause
turnaround `FaiMove`. The neural Primitive is adopted after
`consumed`  `WaitMove` was only present, so the body's yaw remained the same
lateral. The correction uses the existing wait portion
`Npc::implAttack(..., MV_NULL)` under the same condition native FAI/script wait, or
HIT. There is no choice in this area for the next primitive or spending RNG.

Checking the fix involves repeating the same probe with the same weights,
 yaw/visibility mapping before native return and full saved native
parity. The true retarget to the hero after `native_restored` is retained in the raw
journal and accounted separately; it's not a success neural policy.

## Data and model selection

Configurations: [gate](../evals/npc-body/body-stage8-v1.json) and
[demonstration](../evals/npc-body/body-combat-demonstrations-v1.json).
New train seed — 181, 191, 193, 197, 199, 211. Weight selection is used
only complete sequences of new eval seed 223/227; old-fashioned 29/113
they remain diagnostic regression. Test 229/233  OOD 239/241 is not selected
weight. Normalizer calculated only by train.

 scripted teacher does not cause a second time stateful `FightAlgo`.
Full combat demonstrations are being carried out against the enemy's native. Individual
train micro-episodes near the wall have clearly held scripted of the opponent:
the direction of the maneuver is selected according to the observed geometry, and the waiting class is selected —
distance-wise. Such episodes do not prove the quality of duels.
Only commands with a causal connection are included in the dataset →
acceptance of actual performance and passed physical proof.

Calibration of 16 states gave 15 safe arc and 16 correct expectations.
The first production uses eight yaw/distance combinations, four of them
for each direction. After normal placement was corrected, the old Right
options do not pass the observed safe path: teacher does not issue commands.
 84 `stage8-combat-v5` episodes saved, case not allowed: new tags
3/4/10/11 = 24/0/15/13 minimally 20. Separate calibration
right-hand manoeuvres performed on corrected geometry. Calibration of v2 (28 episodes)
 physical side does not mirror the wall, as search selects
sign tangent. New reset-only `wall_tangent_sign: +1 | -1` is only allowed
for `near_wall` together with `wall_clearance_cm`; he filters candidates to
starting an episode without fallback on another sign. Couple coordinates independently
confirm requested/actual sign. Behavior without parameter is maintained.

 v5 's joint calibration confirmed all eight maneuvers and eight expectations.
Left-wing options: side0, sign+1, yaw20/35 × distance350/450; right-handed: side0,
sign−1, yaw−35/−38 × distance350/450. Preflight v6 on 48 microepisodes
gave periodic alignment by 24 suitable new labels for each of the
team 3/4/10/11. Maximum confirmed pose-cone gap — 66 in-game MS;
no losses in approval and periodic projection. Linkages of the input data and
physical diversity is preserved in [report preflight](../reports/npc-body/2026-10-14-combat/preflight-v6/README.md).

Micro-episodes are also used in real-world applications
distance from the wall 120/130/140/150/160/170 cm. Full 36 combat demonstrations
maintain standard geometry. All right 84 episode corpus v6 recorded and verified:
36 full-fight and 48 micro-episodes. Calibration
 geometry preflight is stored separately and automatically in the training
fall in. The threshold for new train labels confirmed is a minimum 20 for each
from the 3/4/10/11 teams after periodic alignment.

 clearance check revealed placement error: tangent calculated
from the search beam, not from the normal wall. In a successful legacy scenario
Right(−35°, 450) side1 primary NPC had wall ray 150.831 cm at
default offset 120 cm. Therefore, the failure of explicit 120±20 cm does not in itself
proves unsafe maneuvering. The new optional parameter uses the
geometry; standard-line. Independently
 normal projection and true ray distance (both 60–180 cm,
20 query)error, normals, tangent and source collision/LOS guards. Unsuccessful
run-off raw journals preserved. Boundaries of physical inspections and permissible
transient pose-cone gap ≤100 play-ms not weakened.

Previous v6 GRU-256 and MLP trained BC three-way training seed, chunk 64 and burn-in 32.
The assessment for checkpoint selection is continuous over an entire episode, including
locked observation; artificial resetting of memory at the chunk border is prohibited.

Selection dataset v6 contains 112 train, 8 of the new eval, 7 stored by test and
8 OOD episode; normalization is only used train. After the causal
 train alignment contains 1068 tags, fresh eval — 157. Selected GRU seed 29,
epoch 26; checkpoint `44727b7c99211c6a5e79b4f9aead852c33e277f6cee5dc4bbed95bd86af15c7c`.
Fresh eval supports four of the 11 classes and does not check for protection.
The data and selection of all six candidates are checked in
[audit](../reports/npc-body/2026-10-14-combat/dataset-v6/audit.md) and
[candidate-report](../reports/npc-body/2026-10-14-combat/dataset-v6/candidates.md).

## Current outcome and protective response

 GRU v6 wins both realtime duels seed 223: HP primary 230,
HP opponent 0. In the initial neutral block scenarios, the result is GRU — 0/2:
he killed the attacker, but `blocked_hits=0`. Native passed both tests.
A duel win is not counted as a block; initial v6 failures retained.

The first observation of attack and block coincides in detail across all 184 source and
normalized features for both parties and both models. The enemy is still
flicker, goal — `native_combat`. Successful protective examples
older curriculum, on the other hand, begins with a real visible swing.
 corpus v6 combat does not add confirmed train block/jump labels: completed
animation without a preventable impact does not become an expert mark.
[Diagnostics of inputs and timing](../reports/npc-body/2026-10-14-combat/defense-diagnosis-v6/README.md)
links these findings to the source journals.

Separate diagnostic `block_reaction` announced for six known
 seed 223: Native/GRU/MLP x two sides. Everyone gets the same
physical training; primary held uncommanded and native
chooser before a fresh, visible swing in range. On the clear boundary of activation
the initial state of the model is created: hidden is reset, the first actual state is created
periodic snapshot sequence dt 0; preparation does not update hidden.
Criterion retained: true `blocked_hit`, HP300 and absence damage.

Reaction-v3 completed and independently verified. GRU first-chosen rebound (5)
on both sides: physical response of 33 game MS at present incoming
impact through 166 ms after observation. Native `jumped_back=true`, HP300,
damage and runtime fallback - zero, healthy fraction — 1,0. Strict block GRU —
0/2; Native  MLP was also not blocked, received 70 damage and finished
with HP230. All six cases have been completed `time_limit`. This is a lockstep diagnostic
known cases, without credit realtime/fresh-screening gate.
[Result reaction-v3](../reports/npc-body/2026-10-14-combat/reaction-v3/README.md)
this includes a link to an independent JSON audit. The weights in this run haven't changed.

New [reactive-block curriculum](../evals/npc-body/body-defence-demonstrations-v1.json)
verified: all 72/72 episodes yielded a true completed block (9),
36 train plough 12 eval/test/OOD. Primary it is a single block command that is actually
swing; the label requires a received, started and completed block of
physically prevented impact, HP300 and no damage. Opt-in
`reaction_hold`  `reset_stress` allows the block to terminate after the impact and
retain block benchmark. Preparations remain in raw; teaching
the sequence begins with the confirmed prepared anchor, dt0.

Child `stage8-defence-bc-v2` contains 207 episodes: 148 train, 20 eval,
19 test and 20 OOD. Distribution of known groups inherited; normalization
recalculated only by the combined train. Train contains 1104 tags,
including 36 of new blocks; eval — 169 the five classes and the five classes supported
11. This data is not a substitute for independent conduct testing.

[Profile child BC](../evals/npc-body/body-defence-bc-v1.json) fixate
six-six CUDA jobs: GRU/MLP × seed 11/29/43, before 120 eras, patience25,
chunk64 and burn-in32; the choice only uses continuous eval. CPU
verification  tiny overfit of both models; overfit accuracy — 1,0.
All six jobs completed GPU unit — 23 min 7,662 s; CPU evaluate — 1 min 15.
PyTorch allocator limited 1024 MiB. GPU monitor preserved 681 sample,
 peak measured our 472 MiB processes and the minimum free flow VRAM 4646 MiB.
All four protected services remained active/running with the same PID;
no Mac models were launched.

Selected GRU seed 11 / epoch 25,
`e9a605b4ae15e30ad7e2dd632c10c882c56f98b19f40cace3d8b2343a693b3eb`;
MLP seed 11 / epoch 14,
`d17752fd0fc765f2ab841eec107f0a8ccbf77fd5db83ceabbee866e33a1073c9`.
Weights recorded by 14 October 2026, 11:15:23.540769 UTC. GRU predicted
164/169 eval labels, macro F1/11 — 0,445295, NLL — 0,141480;
test — 74/92 (0,804348), OOD — 117/156 (0,75). Block recall:
eval 12/12, test 17/18, OOD 15/18; false positives — zero.
Warm CPU model step p95: GRU 0,132028 ms, MLP 0,117020 ms.

[Independent audit child v2](../reports/npc-body/2026-10-14-combat/defence-v2/README.md)
passed 3867 file bindings. These metrics describe the stored labels and
model step; own combat performance is checked separately. Gate use
[pre-announced protocol v2](../evals/npc-body/body-stage8-evaluation-v2.json):
20 fresh seeds, four Tasks, Three ISPs – 240 Episodes.
Libra GRU `e9a605…b3eb`, MLP `d17752…73c9`, normalizer `c6ee3a…38fe`
unchanged. The results of behavior do not return to the choice checkpoint.

##  gate Failures and Current Transportation Inspection

 gate-v1 reaction on side1 block command (9) was rejected as stale;
followed by fallback, HP230 and neural control 0. Check failed.
[Known reaction cases](../reports/npc-body/2026-10-14-combat/gate-v1/known-reaction-audit/report.json)
and the initial failures persist.

 GRU 0/1 loses visibility on the straf; punch-in 70 HP
interrupted movement and caused `T_STUMBLEB` 360 ms. Another run, GRU 2,
lost control after the team's stale. Gate services also not covered:
the old cadence method has degraded higher 10%. Between baseline and load
there were different intervals of requests. [Diagnostics load-v1](../reports/npc-body/2026-10-14-combat/load-v1-diagnosis/README.md)
the time and limitations of these measurements.

Gate-v2 gather shadow and 24 regular episodes with previous weights, then
 reaction was completed with an infrastructure error `rng_state`:
compact transport was applied to the held scene and did not transmit the desired field
purity proof. Reaction cases — 0; the load and screening of this launch are not
begin. The new audit maintains full status under the `reactionHeld`,
including the armed phase; Motor-v13 confirmed this compact probe.
[Gate-v2 preparation failure](../reports/npc-body/2026-10-14-combat/gate-v2/README.md)
maintains phase statuses and SHA of source journals.

Gate-v3 recorded before measurement and collected 3 shadow, 24 ordinary, and
6 reaction pre-weighted. The first known-audit-v1 stopped at
the false assumption of reader is that it required `shadow=true` and native comparator.
 comparator raw control journal is empty and ownership is not purchased.
 reader failure persists; separately frozen external reader corrects
only this predicate for native and associates the change with the original SHA and
first failed report. [Known audit R2](../reports/npc-body/2026-10-14-combat/gate-v3/README.md)
passed: GRU performed real block (9) on both sides, HP300, damage 0,
neural control 1 and fallback 0. Physical start through 66 gaming MS after
observations at the present 166 ms. Collector→send — 5,691093/6,285137 ms,
model p95 — 1,255344/1,459747 ms, observation→arbitration — 6,895532/7,511438 ms.
These are known confirmed cases, with no common stage8 quality credit.

Delivery now uses paced heartbeat and limited replay stale
fresh-shot. Old refusals are saved in the journal without credit
as taken action. Compact transport clearly; CPU backend 2
supportive `discard_hidden`. Masks, physical windows and trained weights
persist.

Service baseline and load use the same four series of five
 warmup before the first series and nominal cadence 20 s
with a actual 20–25 recording.  measured samples number remains 20, budget p95
degradation — 10%. This change in methodology will be tested in the new gate.
Identified before load compact/startup/dispatch hooks connected in the new
frozen driver including warmup eight CPU runtimes to reset. Load yet
checked. Gate-v4 the known failure was maintained at 2/3 control
physical success of the distance. No, not in the old magazine tick BEGIN/native READ:
sending before the next observation EMIT does not prove arrival before the start
tick. Strict queued command freshness check and failure saved.

Gate-v5 declaration — PASS, 17,487 s; tied Motor14, queue15, failed
gate-v1/v2/v4 and closed known-v3.  focused tests: 58 PASS and two
test-failure fixtures; A separate fix only fixtures passed 2/2,
producer unchanged. Known 3/24/6 completed; the audit just didn't pass
`block-reaction-223-0-gru` model-step budget. First step in the management step —
1,243341 ms, backend 0,781786 ms, collector-send 6,157565 ms; second
locked memory-only step - 18,962995 ms, backend 18,459441 ms. All four steps
 warmup 0,949641/0,206949 ms is stored in [report gate-v5](../reports/npc-body/2026-10-14-combat/gate-v5/README.md).
No CPU/thread samples step-by-step, OS stall not installed. Splash not ruled out
from gate. Frozen gate-v6  opt-in CPU intra-op1 is used for the default2;
interop12 preserved. Focused CPU profile tests — 48 PASS, final evaluation
tests — 63 PASS. Known audit — PASS  42,099 s, issues empty. Profile1/1
confirmed 2205 real forward calls: 802 shadow, 1387 ordinary,
16 reaction. Maximums of individual GRU case p95: model1,440461 ms,
observation→arbitration9,690933 ms, collector→send5,542793 ms; minimum
healthy neural control1. Both reaction blocks started via 66 gaming MS
with the 166 window and saved HP300 without damage/fallback. Weight, normalizer and thresholds
former; the new result does not prove the reason for the old spike.

Load gate-v6 — FAIL: completed native4/GRU4/MLP2 from 12 cohorts. Third
MLP cohort first receive→process gap — 169,008339 ms., maximum four
actors - 171,622080 ms.  stream returns observation_too_old to everyone
four, then Python sent out body_release. Native stopped elapsed
367 ms with unexpected_control_loss:released, with HP3000/damage0, each;
70 visibility diagnostics remained visible. GRU control closed cohorts:
0,995145631 / 1 / 1 / 0,987096774, fallback0.

 Gemma p95 Exceeds 10%: baseline108,032685 ms,
native147,864559 (+36,87%), GRU149,453219 (+38,34%) with full 20/20 requests
permissible cadence. MLP service-incomplete series, 10/20, comparison unqualified.
[GC diagnostics](../reports/npc-body/2026-10-14-combat/collector-gc/README.md)
show individual long heap rounds, but do not establish cause
old pause 169 ms. Profile1: 29,95–42,73 ms to static freeze vs
0,000241–0,003376 ms after, GC on. Profile2: natural generation2
73,338749/57,597238/49,018579 ms; the latter is included in pull54,128573 ms.
These launches do not receive quality credit and do not open fresh seeds.

Gate-v7  startup infrastructure failure completed with 5,089: shadow0,
`static GC scope requires enabled dynamic GC and no preexisting freeze ownership`.
[Ownership proof](../reports/npc-body/2026-10-14-combat/collector-gc/ownership-bootstrap.json)
 private UV Python3.12.13 frozen375 confirmed before imports and after all8 warm2,
without GC mutator calls; isolated -I -S also375, system3.14.4 —0. Opt-in
bootstrap narrowly private version/path/executable SHA021044…acec7;
unknown nonzero ownership never-deleted. Actual helper:375→0, freeze8891,
close0, GC enabled/thresholds700/10/10 preserved; pure tests28 PASS.
This is a operational proof, without the quality credit model and without explaining the old 169 ms.

At the time of gate-v8, the 8 phase was IN_PROGRESS. Gate-v8 bootstrap profile frozen,
preregistration PASS50,177 s, targeted runtime76/final70 PASS. Known3/24/6
 audit passed 62,755 s, issues was empty. GRU max case model p95 — 2,209114 ms,
observation→arbitration18,053185 ms, collector→send8,422820 ms; repaired
population control minimum1. Old neutral block diagnostic8/9 saved
separately. Both reaction blocks HP300/damage0/block1/fallback0. CPU1 confirmed
 2518 is real forward; GC bootstrap375→0, static freeze183578/183641,
close0 s GC enabled and thresholds700/10/10. Next load — FAIL: Completed
native0–3 and GRU0;  partial GRU1 action8 allowed source mask, but correct
 current mask rejected after target movement. No strike received/beginning,
owner it is still there, collector has stopped. Native protected TTS/decider/Gemma
exceeded10% p95incomplete GRU5/20 unappreciated. This load used native ac2.
[Motor16](../reports/npc-body/2026-10-14-combat/motor-v16/README.md) next
 a1695d…bc0c2 has passed full native parity 17/29/43 with zero differences,
realtime4, visibility8, compact10 and API37; full-stage4 issues empty.
[Queue17](../reports/npc-body/2026-10-14-combat/motor-v17-queue/README.md)
 FAIL saved in order native post-tick: requests `body_control_status`
8/81/153 I got answers before the next expired tick in the running,
suspended realtime. For request8 Tick17 END was
1112734195979706 snuff; deadline next tick - 1112734176246554 ns,
READ — 1112734196027605  reply — 1112734196764587 ns step17/game16327.
Only then Tick18 equally deadline beginning 1112734197511767 ns and
finished in 1112734214846055 ns with step18/game16361. All meanings are factual
Linux CLOCK_MONOTONIC; this model did not run probe.

Gate9 targeted runtime101/final78/combat-reader82 tests passed; quality
cases and model forwards — 0.  native narrow edit checked in
[Motor18](../reports/npc-body/2026-10-14-combat/motor-v18/README.md) separate
[Queue19](../reports/npc-body/2026-10-14-combat/motor-v19-queue/README.md), runner
`681a1704364e07836f839c3e4382b16ae43b28ae3bf75fb46f7884e2b10a1359`.
Motor18  full native parity 17/29/43 with zero differences, API37, realtime4,
visibility8 and compact10. Queue19 I have passed all four unaltered strict
 18 real WRITE admissions were heartbeat, 10 chains fresh query,
three-way wait11 accepted and actually initiated, refusals 0; six-six reader tests passed.
These are admissions are not 18 battle-team. Failed Queue17 preserved.
[Gate10 known collection](../reports/npc-body/2026-10-14-combat/gate-v10/README.md)
completed with FAIL to load, reaction and fresh. Completed shadow3 and ordinary22;
partial `realtime-native_duel-223-1-gru` preserved 146 model inputs:
145 real forwards and one age fallback. Process wall p95 — 2,591128 ms,
maximum - 9,772362 ms.  13 eligible opportunities adopted 12; single stale
failure gave control 0,9230769 below the threshold. Source observation335/game23527 had
receive→process 10,674 ms receive→send 12,8856 ms and model step 0,87635 ms.
Later, observations337/339/341/343 was obtained before game23727; oldest337/game23561
 age166 caused `observation_too_old`, hidden reset, and release6046. Native
restored to game23761, then arena completed with
`unexpected_control_loss:released`. Masked retry budget not exhausted.

Native RPC6041 observations  187,74668 ms, RPC6042 action — 78,658525 ms,
RPC6044 events — 81,912808 ms, RPC6045 observations — 19,113965 ms. Native
steps231/232/233/234/236 lasted 70,005/103,477/81,268/89,944/71,352 ms at
regular 9–10 ms. Snapshot packet p95 — 0,420 ms, maximum - 1,96 ms;
 GC 0,349 ms does not explain these delays. Reason not proven.
Separate native CPUv2 diagnostics it retained 606 response attestations and CPU −23,31%, but
tics slowed down; the result is only for this diagnostic run and
doesn't prove cause Gate10 FAIL.

[Motor20](../reports/npc-body/2026-10-14-combat/motor-v20/README.md) and
[Queue21](../reports/npc-body/2026-10-14-combat/motor-v21-queue/README.md)
finished serial-native runner `a83efa28236ff9917b7e7d60a4a508de6feedd31d8d9ff4bc69adeb20ab777b7`. Motor20 passed full native
parity 17/29/43 without distinction, API37, realtime4, visibility8 and compact10.
Queue21 four unaltered rigorous inspections and six reader tests.
All right 20 ready admissions — `body_heartbeat`; fresh query chains — 7,
four-four wait11 accepted factually started, rejected — 0.
Previous Queue19 counts 10/3 is not included in this sample.
Typed header `worker_execution` contain `serial=true`, `mode=caller_serial`,
`worker_pool_created=false`, `native_task_parallelism_cap=1`; manifest contain
`native_serial_workers=true`. Profile matched in all 2107 real-world response
packets Queue21. This is a native worker pool profile, not a statement of one
thread whole-out;  attestations numbers are not a number proof cases.

Gate11 frozen, preregistration PASS per 26,768 s, targeted runtime101/final94
PASS.  known audit closed 3/24/6: PASS per 39,393 s, issues empty;
reader508cf… checked out serial worker profile. Load factually
the 17:47 UTC started after the completion of the physics-disabled regression
linux-v8 release simulation lock, unit
`gothic-body-bc-stage8-final-gate-v11-load`. Actual log fixes baseline to
 engine lease/tick: first 80 s baseline 12 cohorts
(native4/GRU4/MLP4) with the same protected20 before/during and the same p95
budget10%. [Closed load Gate11](../reports/npc-body/2026-10-14-combat/gate-v11/README.md)
finished FAIL, exit2: unit wall — 3:52,841, CPU — 1:38,928, memory — 5,6G.
Native0–3 finished `time_limit`; GRU0/2/3 — `control_lost`, GRU1 —
`time_limit`. Partial MLP0 after explicit release finished infrastructure
`unexpected_control_loss:released`. [Causal audit](../reports/npc-body/2026-10-14-combat/gate-v11/load-failure.md)
 GRU0/2/3 native target_visibility_lost confirmed after completion RightStrafe4,
Idle and remaining_lock0: control19/24,32/35,75/78; healthy GRU1 —153/158.
Runtime fallback0 does not give credit after handoff. Partial MLP refused action1
target_invalid preserved lease, control_allowed=false/all masks=false;
receive→send4,848299 ms, native snapshot→send6,709377 ms RTT19,703637 ms.
Clear release7907 completes arena infrastructure. Native20/20 ASR/TTS
−1,24908%/+8,36735% PASS, Decider/Gemma +10,59663%/+31,21631% FAIL.
All right GRU service populations16/15/20/20 invalid because of three shortened windows;
actual before/after4PID matched, the real restart is not claimed.
Partial run does not get a common run gate credit. The first attempt was only a
lock refusal without launcher-load/service baseline/output/requests; it
historical launch failure, no quality failure. Fresh never-start. Libra, normalizer,
physical masks  quality thresholds is retained. Fresh screening from 240
no episodes were launched, no overall PASS combat; former load and Queue17 FAIL
preserved.
 opt-in transport header field
`next_tick_wall_monotonic_ns` retain Linux CLOCK_MONOTONIC
deadline  tick, including the previous deadline; it's there
only active/unpaused realtime. Polling  slices is not higher than 5 ms,
retains actual overshoot and all periodic/event observations and latency counts.
The field serves as a transport wait, the scheme184 model features former.
Work stopped at SafePeer preflight. Gathering 72, child279, recalculation normalizer,
new training and new gate combat were not performed. Private placement diagnostic
cancelled, no recalibration or further launches scheduled.
 native visibility loss not declared corrected; perception/100 ms and
 thresholds combat former. Motor20/Queue21  known audit PASS is stored in the
 scope, previous failures remain in raw and reports. Renewal requires
username. [Final status](npc-body-stage8-stop-report.md).
The commands and reader snapshots are described in [evals README](../evals/npc-body/README.md).
 block failures and reaction-v3 are saved.

## Admission

After fixing checkpoint, shadow, realtime, separate load are performed
four-way NPC worldly fresh screening from 20 new paired seed
for each of the four tasks.  screening data does not change the weights selected.
The threshold of primary combat tolerance is task success GRU not lower than native more than
 15 percentage points, neural control ≥95%, without invariant violations,
softlock and attribution native fallback.

 model step p95 ≤5 ms is measured  arbitration p95 ≤100 ms and
collector → sending the command p95 ≤20 ms. The protective reaction is checked by
actual start of the block/rebound in the real battle window. Additionally
 duplicate/stale/gap/reset/end and four independent tests recurrent
condition terminal barrier.

ASR/TTS/Strands/Gemma stay in. Their p95 is compared by one
fixed workload before and during healthy load of the same run;
degradation-budget — 10%. Containers, Docker and other environments do not change.

This tolerance applies to the stage 8. A separate entry into the ordinary world is required
release gate with interval score on 100 paired seed, described in
[plan](npc-body-control-plan.md).
