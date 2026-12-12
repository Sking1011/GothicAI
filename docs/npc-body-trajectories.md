# Combat trajectories and dataset

 6 [plan GRU](npc-body-control-plan.md) uses [headless arena](npc-body-arena.md) to `dev-ubuntu`. Sequence collection, validation, split and loading work without a model. The initial trajectories are in `~/gothic-ai/body/data/`; configuration, manifests and report are returned to the repository.

** 14 tested October 2026 of the year:** [full stage6-v1 series and limitations](../reports/npc-body/2026-10-14-trajectories/validation-notes.md), [dataset index](../reports/npc-body/2026-10-14-trajectories/dataset-index.json), [coverage](../reports/npc-body/2026-10-14-trajectories/coverage.md). 23 episodes gave 681 a suitable BC label, of which 455 in train. Pipeline ready; coverage  BC is insufficient in three classes and wall conditions.

## Monitoring, decision and implementation

Recorder read a separate limited native event queue. It combines ordinary numerical shots, accurate shots before choosing a primitive, solution and execution with a single serial number. The new queue does not write files to simulation thread;  Python recorder retains JSONL through limited queue writer. Overflow, recording error and missing number signify clear collection error.

The usual 20 Hz images are saved for the recurrent memory. Native teacher further fixes the numerical state immediately before execution of the normalized primitive: shared resolver sets action and mask. This image has a separate phase and source.  native queues have a `choice_id` that can contain several primitives, so each solution is assigned its own ID;  intent/choice remains the diagnostics. Turning the attack into a turnaround is also clearly maintained.  strafe ’s internal termination and unsuitable /no-op solutions do not create BC label.

`accepted` does not mean a physical beginning. Lifecycle stores real `started`, `completed`, `rejected`, and `cancelled`, including unfinished episode boundary actions. Transition links the original image, decision, execution, next observation, duration and final outcome. Terminal condition reset. Peace actor and control generation not intersect join.

The episode files contain `trajectory-manifest.json`, `raw-trajectory.jsonl`, and canonical `records.jsonl`,  drain in `capture-packets.jsonl` and native answers `source-integrity.json`;  IPC and mechanics remain close together as independent evidence. Theirs SHA the engine is closed after the engine is closed because the following reset filler cleanup preceding episode. Ordered loader uses canonical records. The original native snapshot is stored entirely for verification, and the features of the model are selected by a fixed whitelist. `queued_primitive`, `choice_id`, command/execution IDs  native queue contains the teacher response, and terminal outcome appears after the action. Owner-dependent `can_decide` and `action_mask_valid` are also validated fields; signs include physical `native_decision_eligible`.

Loss applies only to these permissible teacher decision opportunities. Locked ticks persist `decision_valid=false`; they don't become examples of class `continue`. Scripted micro-episodes have their own source and are not issued as native expert demonstrations. The model does not process observation at this stage; the corresponding recorder sign is clearly stored.

Precise teacher snapshots is added to the periodic stream, so the sequence does not have a strictly uniform pitch 50 ms. It retains the source, phase, and original `dt_game_ms` of the engine and `sequence_dt_game_ms` between the adjacent canonical observations of the actor. Normalizer  loader uses the second interval; the original image remains unchanged. The learning phase should use this semantics explicitly and align it with runtime sampling, without replacing features with the nearest post-action frame.

## Verification and separation

Validator checks the entire journal, not just the final flag of driver: the sequence of records, eras time and phase, unambiguous observation → decision → execution → next observation, recorded mask, lifecycle and obvious unfinished activities. Signs of events cannot contain events from the future. Replay checks the magazine; it doesn't reproduce physics without a machine.

The [body-trajectories-v1.json](../evals/npc-body/body-trajectories-v1.json) configuration specifies 18 native duels, defensive and combat microepisodes, on/off recording validation and a separate OOD set with a new starting distance. Before the strict on/off comparison, a full native duel with recorder turned off is retained for warming up resource cache. The first cold reset is different in the presentation RNG; repeat OFF/ON they should even match up with the backup RNG field. Native mechanics is also compared to historical baseline. The coating reports the amount of true labels of each action, successful/failureful examples, and under-represented conditions including wall, loss of visibility, and poor distance.

Splits are assigned to entire setup family groups and seed. Both roles, mirror sides, providers and related band reruns remain together. Initial proportion: 70/15/15 for train/eval/test with inevitable rounding in a small number of groups. OOD it is assigned before collection and stored separately; test/OOD not used for selection checkpoint.

Normalizer  class weights is calculated only by train. Coverage gate first diagnostic BC is the minimum 20 of the present teacher labels of each included action; the lack of examples is clearly.  labels Duplication Does Not Correct Coverage. Successful body inspection and coverage readiness for BC are reflected separately.

Loader  ordered chunks with prefix/burn-in (initial parameters 32 observation and 8 prefix observations), loss mask and reset boundaries episode/entity/generation. Every chunk starts memory from scratch and warms it up prefix; burn-in not included supervised loss. `end_of_stream` it is separated from the real `terminated`, `truncated` and `infrastructure`, so the time limit does not turn into death. Neither chunk nor bootstrap is transmissible reset. Constant train features have scale 1 so that the new binary feature in OOD does not inflate due to the division by almost zero variance.

Python API [body_trajectory_dataset.py](../scripts/body_trajectory_dataset.py): `validate_episode(path)`, `build_dataset(paths, output)`, `OrderedSequenceLoader(dataset, split="train", chunk_length=32, burn_in=8)`. Independent [reporter](../scripts/body_trajectory_report.py) rechecks raw files, split, train population/statistics, all loader splits and parity.

## Launch on dev-ubuntu

```sh
scripts/body-trajectories-remote.sh preflight
scripts/body-trajectories-remote.sh sync
scripts/body-trajectories-remote.sh build
scripts/body-trajectories-remote.sh run stage6-validation
scripts/body-trajectories-remote.sh collect stage6-validation
```

Launcher reuses private incremental build of current worktree to `~/gothic-ai/body-api/`. Each run retains its own source archive and binary. A separate transient user unit limits CPU to 200%, memory 12G time before 2400 s;  simulation lock allows for a single server engine. Mac performs SSH orchestration and lungs parser/fake tests. Raw JSONL, assets/saves, binary and future checkpoints on Mac are not mirrored.

Preflight maintains the actual /PID ASR states and TTS. CPU the fee may work with a pre-inactive service;  reporter requires the baseline to remain unchanged and separately reports availability. Error or altered service identity fails to be verified.

`smoke` checks the interface and writer; it does not replace the entire series and dataset gate.  6 does not start GRU, optimizer or GPU learning.  gate of the 7 phase remains a separate test.
