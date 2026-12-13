#  3: Frequent numerical observations NPC

Status: **confirmed**.

[Scheme/runtime](../../../docs/npc-body-observations.md), [plan](../../../docs/npc-body-control-plan.md), [configuration](../../../evals/npc-body/body-observe-v1.json), local metadata — `data/npc-body/observe/stage3-v1/` (ignored, not included in the repository).  raw evidence is stored on the server: `/home/kaifat/gothic-ai/body-headless/runs/stage3-v1`.

| Criterion | Result | Verified border |
|---|---|---|
| suite | passed | Completed full server suite; smoke/partial cannot confirm stage 3 |
| headless | passed | Explicit device/window/audio attestation |
| runtime:performance-off-0 | passed | Completed native simulation with actual /proc device checks |
| runtime:performance-on-0 | passed | Completed native simulation with actual /proc device checks |
| bounded_state:performance-on-0 | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:performance-on-0 | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:performance-on-0 | passed | Normal polling has no silent or declared row/event loss |
| actors:performance-on-0 | passed | Four distinct runtime actors |
| timing:performance-on-0 | passed | Measured total observer simulation-thread work per step |
| runtime:performance-on-1 | passed | Completed native simulation with actual /proc device checks |
| bounded_state:performance-on-1 | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:performance-on-1 | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:performance-on-1 | passed | Normal polling has no silent or declared row/event loss |
| actors:performance-on-1 | passed | Four distinct runtime actors |
| timing:performance-on-1 | passed | Measured total observer simulation-thread work per step |
| runtime:performance-off-1 | passed | Completed native simulation with actual /proc device checks |
| runtime:performance-off-2 | passed | Completed native simulation with actual /proc device checks |
| runtime:performance-on-2 | passed | Completed native simulation with actual /proc device checks |
| bounded_state:performance-on-2 | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:performance-on-2 | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:performance-on-2 | passed | Normal polling has no silent or declared row/event loss |
| actors:performance-on-2 | passed | Four distinct runtime actors |
| timing:performance-on-2 | passed | Measured total observer simulation-thread work per step |
| runtime:bounded-queue | passed | Completed native simulation with actual /proc device checks |
| bounded_state:bounded-queue | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:bounded-queue | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| timing:bounded-queue | passed | Measured total observer simulation-thread work per step |
| runtime:privacy-edges | passed | Completed native simulation with actual /proc device checks |
| bounded_state:privacy-edges | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:privacy-edges | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:privacy-edges | passed | Normal polling has no silent or declared row/event loss |
| privacy_oracle:privacy-edges | passed | Visible/occluded/hidden movement/reappearance compared with separate native truth |
| timing:privacy-edges | passed | Measured total observer simulation-thread work per step |
| runtime:native-off | passed | Completed native simulation with actual /proc device checks |
| runtime:native-on | passed | Completed native simulation with actual /proc device checks |
| bounded_state:native-on | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:native-on | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:native-on | passed | Normal polling has no silent or declared row/event loss |
| timing:native-on | passed | Measured total observer simulation-thread work per step |
| runtime:passive-realtime | passed | Completed native simulation with actual /proc device checks |
| bounded_state:passive-realtime | passed | Actual native statistics: no invalid rows, bounded queue and runtime identity registry |
| numeric:passive-realtime | passed | Raw schema, identity, units/privacy, availability and bounded delivery |
| lossless:passive-realtime | passed | Normal polling has no silent or declared row/event loss |
| native_activity:passive-realtime | passed | Every actor has native choices, accepted attempts and hit attempts in each of ten 60 s buckets, plus actual HP loss |
| actors:passive-realtime | passed | Four distinct runtime actors |
| timing:passive-realtime | passed | Measured total observer simulation-thread work per step |
| wall_clock:passive-realtime | passed | Same-process steady_clock joins every periodic actor row to its actual emission step |
| passive_10min | passed | At least 600000 game ms in realtime with raw endpoint evidence |
| realtime_cadence | passed | Periodic interval p95 <= 100 game ms at configured 20 Hz |
| realtime_wall_cadence | passed | Actual emission periodic interval p95 <= 100 wall ms in realtime |
| native_events | passed | Actual source event IDs reach samples by the next simulation step |
| privacy_coverage | passed | Actual visible-to-hidden target with aged last-known position and no current privileged state |
| bounded_queue | passed | Withheld drain provokes real bounded overflow with exact drop/sequence accounting |
| observer_cost | passed | Total observer simulation-thread p95 <= 2000 wall us for four actors |
| throughput | passed | Same-scenario >=3 paired repeats: median processing throughput drop <= 5% |
| native_parity | passed | Ordered native choice/consume/animation/physics/hit/damage parity with watch disabled/enabled |
| provenance | passed | Source/build/config/save/assets hashes; no model and passive ownership |

## Frequency, events and load

Passive realtime: 600633 game MS, 52812 shots; periodic 48008, event 4804, omissions 0. Game  wall intervals are measured separately.

 50 ms period at fixed 30 Hz quantized by 33/33/34 ms. p95 periodic intervals 66 ms; maximum 66 ms. Event supplementary images are not used for artificial enhancement periodic cadence.

Actual wall interval of periodic images: p95 **67.760 ms**, maximum **91.302 ms**. This is the emission timestamps of one engine process, not the time the client receives the Python packet.

In the stream delivered 8244 events; maximum delay native source — 0 sim step. This is the measurement of delivery to numerical flow; latency GRU and the combat teams haven't been measured yet.

Added observational work in simulation thread: p95 273.00 wall µs. The maximum of all **63325.00 µs** series is marked in `performance-on-0`. Cost folder sample and transport one-off sim step four-way NPC: native hooks, /16 ray features/visibility, journal serialization, watch list and encoding/sending JSONL.  timing journal is excluded from the instrumentation; paired throughput takes into account.

In ten minutes realtime p95 **271.00 µs**maximum **3321.00 µs** on sim step.  transport packet separately: 302 sending, p95 **2328.00 µs**,  **3075.00 µs** maximum for bulk packet samples. The cost of a whole package is not equal to the cost of one actor sample; transport included in the overall step statistics.

| Pair run | Off, substeps/s | On, substeps/s | Fall |
|---|---:|---:|---:|
| 0 | 70.80 | 69.53 | 1.79% |
| 1 | 68.43 | 70.19 | -2.57% |
| 2 | 69.41 | 71.39 | -2.86% |

median off/on: 69.41 / 70.19 substeps/s; fall -1.13%. The two-part series use the same scenarios and sim steps; processing wall includes advance request and observation. Negative drop reflects noise from pair measurements and does not prove acceleration from subscription.

## Resources and realtime pacing

Resources measured through `/proc` between the first and last sample of each phase after the reset/watch. VmHWM — maximum total engine process, including previous phases; it cannot be interpreted as a separate peak of the current episode.

| Run | RSS min–max, MiB | VmHWM max, MiB | CPU user+sys, with | Average employment CPU cores | Threads / FD min–max |
|---|---:|---:|---:|---:|---|
| performance-off-0 | 551.64–562.20 | 562.20 | 76.80 | 2.00 | 1–17 / 7–8 |
| performance-on-0 | 614.23–619.24 | 707.90 | 77.95 | 1.98 | 17–17 / 7–8 |
| performance-on-1 | 630.16–630.17 | 719.47 | 77.25 | 1.98 | 17–17 / 7–8 |
| performance-off-1 | 633.83–633.88 | 723.17 | 79.46 | 2.00 | 17–17 / 7–8 |
| performance-off-2 | 633.89–633.93 | 733.94 | 78.20 | 1.99 | 17–17 / 7–8 |
| performance-on-2 | 633.93–633.96 | 734.02 | 75.81 | 1.98 | 17–17 / 7–8 |
| bounded-queue | 633.91–633.92 | 734.19 | 6.08 | 2.00 | 17–17 / 7–8 |
| privacy-edges | 634.05–634.05 | 734.19 | 4.55 | 2.01 | 17–17 / 7–8 |
| native-off | 634.18–634.63 | 737.30 | 47.87 | 2.00 | 17–17 / 7–9 |
| native-on | 634.19–634.20 | 737.70 | 46.91 | 1.99 | 17–17 / 7–9 |
| passive-realtime | 634.33–634.58 | 737.70 | 564.17 | 0.94 | 17–17 / 7–8 |

Ten-minute realtime: RSS **634.33 → 634.58 MiB**, delta **0.25 MiB**. Sim 600633 / wall 600612 post reset, ratio 1.00003; lag-back pacing **41 ms**. Intentional realtime expectation is not included in processing throughput paired lockstep series.

## Correctness and boundaries

The images have a common phase `post_simulation_post_animation`, runtime ID instance, generation and a single sequence periodic/event rows. Switching watch does not take over the body. `can_decide=false`, `control_allowed=false`, `action_mask_valid=false`: 12  `availability_mask` values: conservative availability of native primitives; total resolver and valid action masks are in the step 4.

There are no current signs of an invisible target. The last known position and speed are marked by their age; separate debug trace the truth is to be tested without being included in policy observations.  hidden_move checks the present position of /HP behind the barrier and checks the frozen last-known state.

Native mechanics are compared when the subscription is turned off and on: ordered choice/consume, animation, root motion/collisions, hits / damage and outcomes seeds 17/29/43. This parity confirms the passivity of the observations, not the quality of the trained controller.

ASR/TTS  GPU was only tested for units, shared GPU snapshot and process devices. Their latency wasn't measured. Neural network, learning, RPC body capture and external performer are not yet implemented by this stage.

| Provenance | Value |
|---|---|
| source_sha256 | `9317071045396cd86d1920b4ac1a3f83ef62db7687bcfb0893f7c45a08cfbf59` |
| binary_sha256 | `f6e8a1e22125390f3064cf9121575aac0762a80ab2b5215506f63c5218a8ab44` |
| engine_library_sha256 | `4d23e507992073ae2f5999ea0b703c7b21124acbfbf491104e471f3cd86ade99` |
| save_sha256 | `c2852f4c009f23225e1c9c70f564ca36b4c12e8220736d1c72a1dbfce8d3372f` |
| scenario_sha256 | `4219e1301612e8c290b995a1086d92aca8027a295c02b71355ef0c3f169c9187` |
| config_sha256 | `2c22ee9de056314316a570b252d2767eae69d3fa4e3701b662972ce9c0984bed` |
| settings_sha256 | `c6e42f176f65e7e2302351a4e87ee478b0e846e453968604902922cf6f752867` |
| host | `dev-ubuntu` |
| sim_fps | `30` |
| time_multiplier | `1` |
| recorded_at_utc | `2026-10-13T15:34:39.358577+00:00` |
| completed_at_utc | `2026-10-13T15:49:38.872025+00:00` |
| remote_run_dir | `/home/kaifat/gothic-ai/body-headless/runs/stage3-v1` |
