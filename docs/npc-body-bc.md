# GRU, MLP baseline and behavioral cloning

 7 [plan](npc-body-control-plan.md) phase uses a separate package [body-service](../body-service/pyproject.toml). All model forward, numerical tests, training and game episodes are performed on the `dev-ubuntu`. Mac develop and develop SSH orchestration. The status of checkpoint is recorded on the basis of the actual results of the independent reporter.

## Presentation of data

The first [stage 6](npc-body-trajectories.md) hull remains unchanged. Additional demonstrations recorded by [collector](../scripts/body_demonstration_suite.py) with independent [scripted teacher](../scripts/body_demonstration_teacher.py). His code/config SHA, exact periodic observationPast completed commands and selection certificate are retained until body action. After the engine is closed, validator checks the acceptance, the present start/end and the physical result. Only then will a separate entity be created `records-approved.jsonl`;  canonical and raw journals are retained. Old scripted API microtests remains non-expert.

The addition contains a turn, approach, three hit options, block, rebound and waiting 300 ms, including episodes near the real wall. Side steps and waiting for 200 ms come from suitable native labels. Each new strike allows for real corrective approaches/turns after discarding; their performance is checked separately.  coverage gate is applicable to all 11 classes of the combined periodic train view.

 native trace `hit_attempt="applied"` means transferring the attempt to the damage handler. Real impact confirmed by separate `damage` with decrease HP. For rebound, each such attempt is linked one-to-one with a later `defence_result.jumped_back=true` of the same game tick and a pair of participants; there should be no actual damage. Further check the current movement, distance increase and the initial observed threat.

GRU and MLP gets **only real periodic observations**: `periodic=true`, `post_simulation_post_animation`. Native exact captures remain evidence of markup. Theirs labels they are attached to the last causal preceding periodic snapshot same identity, only at age below 67 ms, physical eligibility and permissible action mask. Multiple solutions on a single periodic row are eliminated together; the causes and losses of coverage are visible in model alignment report.

 `pack_features` and `policy_action_mask` are in common [dataset module](../scripts/body_trajectory_dataset.py).  teacher queue, IDs, certificates and future outcomes are not included in the evidence. Native/combat goal aliases have the same numerical representation. `sequence_dt_game_ms` the first interval is between the actor's periodic rows: the first interval is from the initial native game time episode;  control generation shifts hidden state, keeping clock between neighboring ones periodic rows. New World/Episode Resets Both.

Raw engine mask separately. Categorical head  `continue` is excluded when a new primitive is physically possible.  locked rows remains in place continuation; if raw mask is empty derived head allows token `continue` memory only. Such a row cannot give a expert loss or body command. Public API never gets a new command `continue`.

Splits inherit wholes `(setup_family, seed)` stage 6: both participants, mirrored sides and related demonstrations stay together. Eval weight-selecting; test/OOD assessed after selection. Normalizer  class weights is only calculated on the train of the new periodic view. Coverage  20 usable labels minimum of each included class is tested after alignment, on actual inputs learning.

## Models and learning

Both architectures use one whitelist signs action vocabulary, normalizer and dataset. GRU: encoder MLP-256 → GRU-256 → MLP-128 → 12 masked categorical logits. MLP baseline: the same eight observations are made by MLP-256/256/128  head. Float32, dropout 0.

BC it uses train-only class-weighted cross entropy in real life expert decision opportunities. Chunks — 32 observation, prefix/burn-in — 8; each chunk starts memory from scratch and warms up prefix. Locked rows memory updates, padding and prefix are not included in the loss. Reset boundaries cross-over. Optimizer AdamW, gradient clipping; parameters and seeds are fixed in [body-bc-v1.json](../evals/npc-body/body-bc-v1.json).

For each architecture, three are launched training seeds. Epoch  seed is selected only from eval macro F1 of all 11 classes unweighted NLL. Stories of all candidates and selected SHA persist `selection.json`. Checkpoint contains train normalizer, feature/action/sampling schemas, dataset/validator SHA, architecture and selected epoch. Tiny train-only overfit — separate-check pipeline;  checkpoint is prohibited for management NPC.

CLI packet: `build-dataset`, `verify`, `overfit`, `train`, `evaluate`, `serve`. `verify` check-in step/sequence, resetindependence NPC,impossibility invalid action and warm step latency. `evaluate` retains per-action precision/recall, confusion matrix and audit predictions with raw/derived masks and log probabilities.

## Runtime and loop

JSONL `serve` fixate checkpoint. Memory is divided by session/world/entity/control generation; duplicate  cached response returns without repeating forward. Actor-local stream sequence real periodic buckets detects gaps;  observer sequence is not used as a single pass counter NPC. Unknown epoch, stale/conflicting row or gap cause obvious reset/fallback.

One NPC is allowed one request in work and one last request in work pending observation.  mailbox is written as gap. `reset`  epoch and initial game time; `end_episode` takes only current epoch, cleanses hidden/cache/clock and disables episode context. Old terminal query doesn't close new world. The next observations requires a new one reset.

[Policy arena suite](../scripts/body_policy_suite.py) it uses the same periodic inputs and shared packing. Team tied to last exact periodic row; event-only snapshots they do not update memory or create teams. Locked observations, including temporary loss of visibility, stored for memory without commands; native arbiter completes handoff at the secure border. The journal contains every actually processed input, logits, masks, command and native execution.

Native/GRU/MLP compare uniformly eval setup/seed/side.  microtasks native primary and models receive one scripted opponent; `native_with_scripted_opponent` preserve native AI primary. In duels, the enemy — native. Task success, primary victory, timeout, control loss  infrastructure failure is accounted for separately;  native fallback does not count the model. Terminal snapshot it is taken to reset, then runtime is cleared through the explicit barrier.

## Launch and artifacts

```sh
scripts/body-bc-remote.sh preflight
scripts/body-bc-remote.sh sync
scripts/body-bc-remote.sh env
scripts/body-bc-remote.sh build
scripts/body-bc-remote.sh prepare stage7-validation
scripts/body-bc-remote.sh setup stage7-validation
scripts/body-bc-remote.sh tests stage7-validation
scripts/body-bc-remote.sh smoke stage7-validation
scripts/body-bc-remote.sh demos stage7-validation
scripts/body-bc-remote.sh dataset stage7-validation
scripts/body-bc-remote.sh verify stage7-validation
scripts/body-bc-remote.sh overfit stage7-validation
scripts/body-bc-remote.sh train stage7-validation
scripts/body-bc-remote.sh evaluate stage7-validation
scripts/body-bc-remote.sh arena-smoke stage7-validation
scripts/body-bc-remote.sh arena stage7-validation
scripts/body-bc-remote.sh report stage7-validation
scripts/body-bc-remote.sh collect stage7-validation
```

`prepare` the new immutable source/config/binary snapshot is being developed `~/gothic-ai/body/data/<run>/`. The `uv` environment is located in the `~/gothic-ai/body/.venv`; frozen package/helper code cross-step `PYTHONPATH` run. Pipeline the default uses CPU servers, two threads and `CUDA_VISIBLE_DEVICES=''`; CPU selected after the actual latency/RSS measurement.  CUDA wheels does not mean that cache is used in the GPU. ASR/TTS/Decider/Gemma identities removed before and after each phase; Docker  service environments is unchanged.

- [`body_native_model_profile.py`](../scripts/body_native_model_profile.py) records external CPU/thread/cgroup samples around the `realtime-native_duel-223-1-gru` full ordinary realtime CPU run: `python3 scripts/body_native_model_profile.py --diagnostics-script "$CODE/scripts/body_policy_diagnostics.py" --sampler-source "$CODE/scripts/body_native_causal_probe.py" --profile-output /absolute/profile -- "${DRIVER_ARGS[@]}"`. `CODE` —  `DRIVER_ARGS` is its full source argv with `--phase realtime --device cpu --policy-code-root "$CODE"`, without `--case`; prepare the base for its `--assets` through `scripts/base-ensure.sh`. Profile does not allow quality or model selection.

When `gq` launcher submits a separate application for the phase: pytest — `quick`, lockstep Gathering and Training – `batch`, realtime and Delay/Speed Measurements – `quiet` with the former `CPUQuota=200%`. Resources and `--max` announced in script;  headless phases are not closed, video memory is reserved only by CUDA phases. `train` long-lasting `*-train` they can't continue the unfinished seed: instead of the former 11000/14400 with them `--max 2h` warning. Without `gq`, the former `body-simulation.lock`, `body-training.lock` and QQ remain transient user units. `smoke` — infrastructure check, without hull admission/checkpoint. On Mac they are only going to be compact JSON/Markdown/resource reports; raw trajectories and the weights remain on the server.

 PPO cycle provides a separate `batch` for each collect, update and collect score;  9 stage diagnostic duels use `quiet`, including lockstep `screening`/`probe`, as they keep measurements latency. When copying `body-rl-ppo-{loop,eval}.sh` or `body-stage9-duels.sh` to Ryzen, copy next to each other [gq-job.sh](../scripts/gq-job.sh) (for PPO he's also looking in `$PPO_CODE/scripts`for duels, in `$DUELS_CODE/scripts`). The assistant uses `submit` → `wait`cancels its application for INT/TERM/HUP and chooses the owner from `GQ_OWNER` or the name of the task folder under `~/gothic-ai/`. The path to the queue is redefined through `GQ_BIN`.

If collection is complete and all episodes are physically approved, but subsequent dataset assembly is interrupted, `recover <new-run> <capture-run>` checks the source logs and creates a new manifest with references to the unaltered episodes.  source/config/binary SHA, Cases Declared and splits, runner Closing, Physical Certificates and Coverage periodic view. Interrupted run remains with original status;  exit/RSS is not replaced by the result recovery. The dataset is validated and designed in one episode to avoid keeping the entire raw case in memory.

[Independent reporter](../scripts/body_bc_report.py) separately evaluates `implementation_ready` and `checkpoint_ready`. The first requires correct data/numerical invariants/runtime/evidence/resources. The second one requires effective coverage and GRU task success not less than paired native more than 15 percentage points for each major task. MLP remains a stand-alone comparison. It's a diagnostic clearance; release, realtime  PPO improvement and delays are checked by the following steps.

Reporter  model input is strictly linked to the actual delivery `body_observations` IPC row. The native JSON journal is tested separately types, IDs, flags and masks are exactly the same; for finite float, a maximum of two binary64 ULP measured at parse/re-encode RapidJSON. This limit does not apply to altered physical data or different inputs policy.

To fix read-only reporter, the already completed frozen run is provided `prepare-audit`, `audit-tests`, `audit-report`. They save the new code in `validation/audit-code` with SHA manifestCheck the immutability of the original source/config/helper/failed-report and they create the result in `validation/audit-v1`. Previous frozen source, reports, trajectories, weight selection and checkpoints are saved.

Actual results of the first launch: [validation notes](../reports/npc-body/2026-10-14-bc/validation-notes.md).
