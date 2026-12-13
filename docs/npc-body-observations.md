# Numerical observations for NPC body control

**Phase 3 is ready**, 13  2026: `stage3-v1` `dev-ubuntu` series completes all criteria. Passive stream of the present engine uses the total `BodyObservations` builder in headless runner and AI bridge. Subscription does not change native action source, queue, RNG, motion or combat animations. [Report](../reports/npc-body/2026-10-13-observations/body-observe.md), [JSON](../reports/npc-body/2026-10-13-observations/body-observe.json), [checks](../reports/npc-body/2026-10-13-observations/validation-notes.md); criteria are fixed in [body-observe-v1.json](../evals/npc-body/body-observe-v1.json).

## Phase, identifiers and time

 `post_simulation_post_animation` shot in total `SimulationStep::finishStep` after ticking the world player control and animation/camera update before the changes benchmark. All NPC and goals in one step have this phase. Native events occur within the step; the record carries their original `source_game_ms` and `source_sim_step`.

- `session_epoch` —  opaque ID positive process, created once without RNG calls, stored in reset and changed in the new process. Identity of scoped session and manifest run; this field is not feature or clock for deadline.
- `world_epoch`  `generation` changes with reset/load and reconfigures the subscription without body owners; they are disabled with runtime ID, history and postponement samples. With v45, a conventional bridge can change the `body_watch` list without changing an era if all NPC under lease or with `acquire_pending` remain in it and the frequency does not change. Headless runner retains the same behavior.
- In passive `control_generation=0` mode, as the subscription does not capture the body. [API stage 4](npc-body-api.md) publishes generation of the current lease and a separate authoritative mask.
- `entity_id` — ID copy generation. Two NPC numerically `script_symbol` different ID; script symbol not a key recurrent state.
- `observation_seq` — one increasing sequence of all actors in generation. Between the lines of one NPC are the values of others NPC. The growth or reduction of a conventional bridge list under lease or with `acquire_pending` does not reset the counter, identity and the history of the remaining bridges NPC. New NPC receive lines from the nearest tick, remote free NPC stop getting them.  sample is not a new update to the future GRU hidden state.
- `t_game_ms`, `dt_game_ms`  `sim_step` is related to the game. `dt_game_ms` — difference of the previous image of the same NPC; initial dt is zero.

 20 Hz uses 50 gaming MS. Fixed engine step 33/33/34 ms quantizes periodic images; events and changes add lines between them. `periodic` and `event_only` shares these reasons. `state_changed`  sample explains the change in body/pose/visibility even when the list of events is empty. The periodic frequency is considered separately, without improving the statistics events.

When the list is shortened, the bridge removes the accumulated strings of excluded NPC from its queue and takes them into account in the queue `dropped_total`; after the subscription confirmation, they are no longer sent. The remaining NPC lines are retained.

## Scheme v1

The `kind=body_observations`, `schema_version=1` packet contains the general phase of /epochs, `sample_period_ms`, `queue_capacity`, `dropped_total`, `dropped_since_drain`, `event_dropped_total` and `observations`. Each line has a `kind=body_observation` and its own epoch/seq/time/ID.

| Object | Fields | Units and accessibility |
|---|---|---|
| `self` | position, linear velocity, yaw, HP/max/fraction | World x/z horizontal, y height; sm/s, glad, script HP points. Velocity — the final difference of the same phase, not animation displacement |
| `self` | weapon state/symbol/length, skill/talent/valid, fight tactic | Native significance; length in cm, skill in script points, talent 0/1H/2H/bow/crossbow |
| `self` | raw/base/flags body state, dead/down/air/swim, attack/prehit/defence/jumpback/windows/interruptible | Native enum/boolean. `body_state_base=raw & 31`; remaining=0 it doesn't necessarily mean taken off wait gate |
| `self.gates` | fai/ani/ai/output wait remaining and boolean gates | Playing MS and accurate native boundary predicates |
| `target` | present/entity ID/visible/current_valid | Visibility and checks the NPC sight and world collision. ID it is the known native goal, not its actual position |
| `target` | position/relative position, velocity/relative velocity, yaw error, native fight distances/ranges, focus/range booleans, observed pose/HP | Current values are available in visibility. Beyond the **everything** barrier, these fields are equal `null`; precise visible HP – the first version of the fixed arena assumption |
| `target` | last-known position/velocity, last seen time, age | The last visible sample and its age. Hidden movement/damage does not update these fields;  derivative after reappearance is not considered reliable at current speed |
| `local_obstacles` | ray range, 16 rays: angle/distance/hit | Horizontal rays from collision centerevenly yaw. rad/cm; no-hit distance equal range, sentinel Bullet non-serialize |
| `goal` | kind/version/target ID/move hint | Only native combat/idle intent first version;  LLM and its version are in the API phase 4 |
| `last_result` | valid/code/source time/source step | Last of the native results; execution/command IDs  4 phase is not yet available |
| `events` | event/source entity IDs, source time/step, perspective, code | Own events and events of the visible purpose. The invisible target does not reveal current events through this channel |

`velocity_valid=false` signifier `linear_velocity_cm_s=null`. Initial sample, Zero dt and `motion_discontinuity=true` are all disabled by their own speed. The last feature is used for clearly marked fixture teleports; the jump does not turn into physical speed.

In the event dictionary: 1/2 — animation accepted/rejected, 3–6 — hit applied/out-of-range/out-of-focus/no-target, 7/8 — block/evade, 9/10 — damage/loss absent, 11/12 — dead/unconscious. Source timestamp it is used in native hook, not from time to time Python polling.

In passive mode `can_decide=false`, `control_allowed=false`, `action_mask_valid=false`. `native_decision_eligible` reflective read-only native gates. `availability_mask[12]` — the conservative availability of native primitives with `mask_kind=conservative_native_availability`; continue remains accessible. This array is not the permission of the external team. [General resolver and stage arbitrator 4](npc-body-api.md) add a separate `action_mask`, a retest at launch and up-to-date control/goal versions for the busy body.

## Headless API and limited buffers

After `reset` is turned on watch:

```json
{"cmd":"body_watch","enabled":true,"rate_hz":20,"max_actors":4,"queue_capacity":256,"ray_range_cm":300}
```

Runner selects participants of the current bench (`bodyduel` or QQ `bodyobserve`); limit NPC. Supported by 10 or 20 Hz. `body_observations`  `max=256` merges a fully configured bounded queue without advancing time lockstep:

```json
{"cmd":"body_observations","max":256}
{"cmd":"body_watch","enabled":false}
```

Line queue is limited 1–256 entries; overflow remove the old line and increase the counters. Pending events limited by 32  actor; the loss has a separate counter. Runtime registry limited. `status.body_observation` contains dimensions, emitted/dropped/invalid counts, missed period buckets and measured costs.  generation shift clears history;  sequence does not connect between generations.

`observations.jsonl` —  engine journal is the same serialized rows for testing; `observation-batches.jsonl` — actually received packages. The journal helps to verify the truth, but does not replace the wire delivery proof overflow. Long journals remain `dev-ubuntu`; in Git and there are compact reports scripts and eval configuration.

 headless driver Measuring Reads bulk Packets Once in 60 substeps (approximately two game seconds) to score throughput without busy polling.  20 Hz frequency refers to the creation of individual images, their native wall timestamps and data within the packet. This delivery mode is not a realtime delay for the future policy. The manager may request `body_observations` short-term advances or time pending realtime advance; A normal bridge sends the finished lines on the next `onTick`.  observation→action budget to be tested with executor and model in subsequent stages.

## Checking for dev-ubuntu

Running from the root of the repository only runs SSH orchestration on the Mac:

```sh
scripts/body-observe-remote.sh preflight
scripts/body-observe-remote.sh sync
scripts/body-observe-remote.sh build
scripts/body-observe-remote.sh run stage3-validation
scripts/body-observe-remote.sh collect stage3-validation
```

Launcher it uses mutable `~/gothic-ai/body-headless/source` and `build`; previous runs archives remain unchanged. Each launch receives its own source/binary hashes, copied executable and transient user unit with CPUQuota 200%, MemoryMax 12G and wall watchdog 2400 s Docker, system packages and previous services are not changed. At the same time, one works alone runner. Final evidence: `~/gothic-ai/body-headless/runs/stage3-v1`; long journals stay there, `collect` carries compact results.

The server series includes ten minutes of realtime for four native fighters three pairs of on/off performance launches real overflow check-up native melee parity four privacy cases: visible, occluded, hidden movement/HP change, reappearance. Python driver governs runner; no simulations and models on Mac.

`body_observe_report.py` independently raw evidence.  finite JSON is checked without duplicate keys epochs/seq/drops, units, HP fraction, native body flags, velocity derivative, relative coordinates, 16 rays, nullable hidden target and separate privileged oracle. Incomplete stream, unproven gate or smoke not getting stage readiness.

Oracle removes the true state in the same post-simulation phase and is connected to the observation by game time, sim step and runtime actor/target ID. The fixture command coordinates of the previous frame are not substituted as the truth of the following frame: native root motion between them is legal. The individual setup records prove real hidden position changes and HP.

The activity of four fighters is tested independently of enum `AiNormal`: in each of the ten complete fighters 60Secondary game intervals for each NPC must native choiceaccepted native animation hit attempt. Every single one of them has to really lose HP. Clear `observation_actor_mapping` tie-in ID trace and observation even uniformly script type;  event journal is read sequentially, and counts remains in the report SHA-256.

Cadence measured in gaming and wall ms. Wall measurements using the `wall_sample_us` of a single `steady_clock` process sim step; the clocks of different machines are not compared. Cost adds `sample_step` and `packet_transport` in one step, including native hooks, /visibility/rays, builder/journal serialization, watch list, assembly/serialization/sending IPC. Gate p95 ≤ 2 the MC is only considered for the four observed NPC.  timing journal itself is excluded from the cost instrumentation; paired throughput includes it.

Native on/off parity using strict comparator step 2  seeds 17/29/43. This confirms the passivity of human 1H melee, without a statement of spells, all types of NPC, network latency or trained policy. ASR/TTS  GPU snapshot is not a check for delays in these services.
