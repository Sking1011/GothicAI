# Stage 7: GRU, MLP baseline and BC

Checks performed on `dev-ubuntu`, run `stage7-bc-v9`, initial demonstrations `stage7-bc-v4`. [Independent audit](body-bc.json) confirmed **implementation_ready=true, checkpoint_ready=false**. [Plan](../../../docs/npc-body-control-plan.md) keeps quality gate untraceable; next analysis - stage 8.

## Data and physical mechanics

Added 37 episodes: 25 train, 5 eval, 5 test, 2 OOD. Scripted teacher demonstrates approach, turn, front/left/right strike, block, rebound and expectation 300 ms. Three episodes use the existing wall of the world, one in each train/eval/test. Side steps and waiting for 200 ms are saved from the present native labels.

Each expert label is verified using the original periodic observation,  acceptance, started/completed, and physical result. For the rebound checked real offset, distance growth, unchanged HP and related `defence_result.jumped_back`. For wait300 – at least 300 ms of game time, immobility and safe distance. For the wall, native capsule/ground/LOS proof is the existing geometry. Success is not derived from one `accepted`.

 collector completed recording, closed engine and approved all 37 episodes; total unit then reached the time limit during the re- inline build of the dataset. Background data and status retained. Offline recovery separately checks source/config/binary SHA, the original full snapshots, compact recorder final, physical certificates and announced splits. Zero exit of the original engine - the output from the verified frozen collector control flow and closed IPC, not new measured exit. For the reference timeout process RSS/exit not; new recovery/dataset phases measured separately.

The combined dataset contains 60 episodes: train40/eval9/test7/OOD4, usable labels480/94/80/60. Normalization is calculated according to 33 210 train observations, class weights - only by train labels; assignments `(setup_family, seed)` stage-inherit 6. Both models use one of the same causal periodic viewgeneral whitelist from 184 signification action masks.

| Action | Usable train labels |
|---|---:|
| approach | 160 |
| turn_to_target | 26 |
| strafe_left | 31 |
| strafe_right | 30 |
| jump_back | 25 |
| attack_front | 41 |
| attack_left | 35 |
| attack_right | 37 |
| block | 37 |
| wait_200 | 33 |
| wait_300 | 25 |
| **Totally** | **480** |

After alignment, the minimum coverage is 25 at gate 20.  train has 16 wall observations and 696 observations of loss of visibility; independent testing found loss of visibility to terminal in live participants. Test `wait_200` this is one example, so your assessment is limited.

## Architectures and numerical checks

GRU: MLP-256 → GRU-256 → MLP-128 → 12 masked logits. MLP: the eight observations stack is the same as 256/256/128  head. Float32, CPU server, two threads; CUDA switched off.

| Model | Parameters | Warm step p95, ms |
|---|---:|---:|
| GRU | 476 556 | 0,1363 |
| MLP | 477 324 | 0,1235 |

Measurement: 100 warm-up and 500 measured calls. Both models passed through step/sequence equality, reset, actor isolation and mask invariants. Tiny overfit  18 train labels with all 11 classes reached 100%: GRU over 30 steps, MLP over 20. This is a separate pipeline test, and its weights are not candidates.  model step time measured without IPC and simulation. Target Python/model Verifications: **200 passed** on the Server. Native resolver and setup/parity tested in `stage7-bc-v3`; SHA runner coincident v9: `2b1252bd6943e59886c8a9f7f6617088143fce59dc2d180881ebd6a9fbab812e`.

## Training and comparison

Configuration fixed before measurements in `evals/npc-body/body-bc-v1.json`: BC, AdamW, train-only class-weighted CE, chunks32/prefix8, gradient clipping, up to 120 epochs three seeds architecture. Epoch  seed is selected only by eval macro F1, then NLL; test/OOD not participate in the selection. Tiny overfit has separate weights and is not allowed to control NPC.

All six training jobs finished. Eval selected GRU seed29/epoch11 and MLP seed43/epoch6. Total training phase occupied 540,907 s, CPU time763,859 s, cgroup memory peak1,6G. After the selection of weights, a separate assessment was performed test/OOD.

| Model | Eval macro F1 | Test macro F1 | OOD macro F1 | Test accuracy |
|---|---:|---:|---:|---:|
| GRU | 0,7653 | 0,7436 | 0,5478 | 0,7375 |
| MLP | 0,7331 | 0,7304 | 0,6199 | 0,7250 |

Macro F1 all 11 classes are considered; per-action precision/recall  confusion matrix is stored separately. These are decisions on fixed trajectories; quality of control after own errors is checked in 54 paired native/GRU/MLP episodes.  implementation/checkpoint Admissions are assessed separately.

## A closed arena

All 54 episodes announced are complete, as is the preliminary episode smoke. Native primary performs real AI, microtasks use the same opponent's scripted; dueling native.  native and `control_lost` are not returned learner credit.

| Task | Native success | GRU success | MLP success |
|---|---:|---:|---:|
| Distance | 4/4 | 4/4 | 4/4 |
| Attack | 4/4 | 4/4 | 4/4 |
| Protection | 4/4 | 4/4 | 0/4 |
| Duel, including wall | 6/6 | 0/6 | 1/6 |

GRU he completed all six duels with `control_lost/target_visibility_lost`; MLP — five with this outcome and one with a real victory. Diagnostic gate GRU (success delta to native not  −0,15 for each task) **passed** in duels. Checkpoint remains experimental; next work – diagnostics and demonstrations stage 8.

The first two GRU duels are seed29/side0–1: the last `strafe_right` was taken on a fresh periodic observation at a distance of about 221 cm.  NPC then shifted approximately to 282 cm sideways, with visibility disappearing during the protected segment. Runtime continue to update memory without prohibited commands; after-actual completed native guard restored. Runtime fallback events  fraction commands on available periodic opportunities are equal to 1,0. This is an occasion to extend demonstrations safe maneuvering at the learner states visited and to check the geometry of the step in the stage 8. Weight and masks did not change to improve this score.

U side1 last 27 physics rows remained grounded, collision failure was not available. Native perception uses the gaze direction of BIP01 and ray checks head/center, and observation contains body yaw;  body bearing does not explain the loss of visibility.  BIP/LOS reason is not an instrument. Before changing recovery grace or a new addition, add this diagnostic and match the native/neural execution of the full side step. No errors were detected in the two verified serialization/sampling/TTL/hidden-state episodes; it cannot be generalized to all possible states.

## Independent audit

The first reporter stopped at a strict comparison of native journal and model input: in native journal numbers are written through `%.17g`, RPC discuss and re-series them through RapidJSON. All of them 36 neural episodes 3 208 model/arbitration rows exactly matched the actual IPC inputs.  6 689 native/wire rows detected 10 478 float leaf discrepancies 10 449 in one ULP and 29 in two ULP. IDs, masks, structure and other values coincide exactly.

The new read-only reporter is locked separately in `validation/audit-code` and links model input to precision wire row; raw journal it is compared to the strict structure and finite-float limit 2 ULP.  source/config/helper/archive/binary/failed-report SHA is still mandatory. **42 auditor tests passed**. Previous [failed report](initial-body-bc.json) and frozen code retained; [audit manifest](audit-source-manifest.json) links the new code to the original experiment.  stdlib replay additional packaging of all 2 930 model inputs confirmed logged feature SHA and **zero changes in normalized float32 inputs**. Simulations, training and weight selection were not repeated after this edit.  audit rerun completed with exit0 per 167,279 s; implementation issues absent.

## Resources and reproduction

Source and launch: [workflow](../../../docs/npc-body-bc.md), [launcher](../../../scripts/body-bc-remote.sh), [body-service](../../../body-service/README.md). Raw trajectories, predictions  checkpoint weights stays in `~/gothic-ai/body/data/stage7-bc-v9/` on the server.

User units limited CPUQuota200%, MemoryMax6G, TasksMax128. Gaming phases and pytest use common simulation queue; offline phases - separate training queue. ASR/TTS/Decider/Gemma identities check before/after each phase. Docker, production containers  service environments has not changed.
