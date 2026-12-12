# Stage 2: the present headless runner

Status: **confirmed**.

[Protocol/runtime](../../../docs/npc-body-headless-runner.md), [plan](../../../docs/npc-body-control-plan.md), [contract](../../../docs/npc-body-combat-contract.md). Local path of the source data — `data/npc-body/headless/stage2-v3/` (`suite.json`, `manifest.json`); this ignored packet is not included in the repository.

| Criterion | Result | Verified border |
|---|---|---|
| Full series | passed | suite=passed, full_stage2_evidence=True, required_gate_failures=[], manifest=passed |
| No graphics/audio device | passed |  flags is clearly device/window/playback non-existent and renderer=none |
| rendered vs lockstep | passed | status=matched, profile=full, comparison=rendered_vs_headless |
| rendered vs lockstep-delayed | passed | status=matched, profile=full, comparison=rendered_vs_headless |
| rendered vs realtime | passed | status=matched, profile=full, comparison=rendered_vs_headless |
| lockstep vs lockstep-delayed | passed | status=matched, profile=full, comparison=headless_schedule_invariance |
| lockstep vs realtime | passed | status=matched, profile=full, comparison=headless_schedule_invariance |
| historical vs branch replay | passed | status=matched, profile=archived_reference, comparison=rendered_vs_headless |
| Completeness of archives replay | passed | Complete trace: seeds 17/29/43, actor setup  terminal events |
| Replay: 17 branch-off | passed | entries=17, accepted_blocks=17, consumed=17 |
| Vision/obstacles/sound | passed | Both case:real world rays, native sight and finishing the sound metadata duration |
| 100 successive resets | passed | count=100, status=passed, issues=[] |
| JSONL IPC | passed | Freeze, stop on native decision, partial line in realtime, pipeline and clean close |
| lockstep: runtime evidence | passed | Completed, device attestation, /proc samples  complete melee trace of all three seeds |
| lockstep: native perceptions | passed | native callback dispatches=30 |
| lockstep-delayed: runtime evidence | passed | Completed, device attestation, /proc samples  complete melee trace of all three seeds |
| lockstep-delayed: native perceptions | passed | native callback dispatches=30 |
| realtime: runtime evidence | passed | Completed, device attestation, /proc samples  complete melee trace of all three seeds |
| realtime: native perceptions | passed | native callback dispatches=30 |
| Historical diagnosis: lockstep | passed | Recorded diverged; legacy shared RNG is not isolated RNG |
| Historical diagnosis: lockstep-delayed | passed | Recorded diverged; legacy shared RNG is not isolated RNG |
| Historical diagnosis: realtime | passed | Recorded diverged; legacy shared RNG is not isolated RNG |
| IPC tested build | passed | IPC it also captures the same runner/save/scenario/settings and SHA-256 used engine library |
| Provenance | passed | /save/config/assets source/binary hashes and fixture bond with unchanged archive trace |

## Mechanics and RNG

The main comparison uses one version of the engine: rendered probe under CPU lavapipe/Xvfb and runner without graphics/audio device. On both paths, `isolated` RNG variants of block animation are selected. The comparison covers native of the /consume, animation tags, damage /HP, root motion, collision flags and the outcome of duels in the tolerances of the fixed configuration.

Historical reference stage 1 common `std::rand`; the RNG sound consumption was dependent on wall clock. Its usual comparison to isolated run is saved as a diagnostic. A separate archived replay reproduces only recorded versions of block clips: 17 branches, each exactly once. Native AI chooses actions independently; HP, damage, movement and outcomes are not substituted from the record.

| Seed | Isolated: ms/exodus / HP actor–target | Archive branch replay: ms/exodus / HP actor–target |
|---|---|---|
| 17 | 14133 / actor_down / 0–300 | 14133 / actor_down / 0–300 |
| 29 | 15600 / target_down / 224–0 | 17234 / target_down / 300–0 |
| 43 | 23567 / actor_down / 0–288 | 9800 / target_down / 300–0 |

`actor` — Bandit, `target` — Paladin. These three seeds check out mechanics; the statistical quality of the future controller is not evaluated by them.

| Historical diagnosis | Status | Number of ordered discrepancies in seeds |
|---|---|---|
| lockstep | diverged | 17: 2150, 29: 6955, 43: 6959 |
| lockstep-delayed | diverged | 17: 2150, 29: 6955, 43: 6959 |
| realtime | diverged | 17: 2150, 29: 6955, 43: 6959 |

## Speed and resources

Wall  sim/wall ratio below starts after cold reset;  IPC delay is considered in the elapsed wall. Processing throughput lockstep exclude sleep. Realtime paced wait-out processing throughput. CPU/RSS measured by `/proc` during the process, including the loading; RSS peak — maximum VmHWM.

| Mode | Sim / wall after reset, with | Sim/wall | Substeps / processing with | Native choices / processing with | Peak RSS, MiB | CPU user+sys, with | Threads / FD max |
|---|---:|---:|---:|---:|---:|---:|---|
| lockstep | 53.83 / 25.20 | 2.14 | 64.61 | 6.40 | 562.60 | 51.73 | 17 / 7 |
| lockstep-delayed | 53.83 / 29.32 | 1.84 | 68.08 | 6.75 | 562.60 | 51.48 | 17 / 7 |
| realtime | 53.83 / 53.81 | 1.00 | no data | no data | 562.56 | 55.11 | 17 / 7 |

Realtime: maximum backlog of 46 ms; native choices 2.97/wall with. Native choice —  AI native event for fighters, not policy observation/action or RL transition. The GRU speed was not measured.

Rendered diagnostic run: wall with 634.81 download, peak RSS 2010.12 MiB; renderer GPU VRAM 0 MiB (CPU lavapipe).

## Reset and IPC

 100 resets: latency p95 910.14 ms. Warmed RSS 629.05 → 629.48 MiB, delta 0.43 MiB; span FD 0, threads 0. The same generation and the same initial actor/animation state. It is not the equality of all memory or the future policy hidden state.

IPC checks lockstep stop without a command, `advance(until_decision)`, realtime continuation with an incomplete JSONL string, two commands in one write and net closure. It's transport scheduling; external API remains the next phase.

## Shared server

| Service | Do | After |
|---|---|---|
| gothic-voxtral | active/running | active/running |
| gothic-voxcpm | active/running | active/running |

Shared GPU snapshot up to: `16105 MiB, 8019 MiB, 96 %`; after: `16249 MiB, 7875 MiB, 95 %`. These indicators apply to the entire host. ASR/TTS/Strands latency nonmeasured: `service_latency_measurement=null`;  units status does not prove no effect on delays.

## Provenance border

Host `dev-ubuntu`, Gothic II Night of the Raven (explicit -g2), fixed 30 Hz. hashed 3106 source files and 308 asset files; private assets/save report is not copied.

Server-side evidence: `/home/kaifat/gothic-ai/body-headless/runs/stage2-v3`; starting-point archive: `/home/kaifat/gothic-ai/body-baseline/runs/melee-reference-stage1-v4`. Manifest/raw the journals retain the full configuration; compact JSON stores identifying hashes.

| Object | SHA-256 |
|---|---|
| source_sha256 | `92c16db854ff2148a8f53ae8bba89a29152fcf028407d247139a87c464b8bded` |
| binary_sha256 | `25fd4ee2ade0401316b0b247ff8db6726d7cf29b22b0b3fce66a00d473fa1beb` |
| engine_library_sha256 | `2743968223c4de9190937836f698b574528e97eff2af3ad521a055e4f056fb9d` |
| reference_trace_sha256 | `9179ca4b2e779913247453f72ead4e30549002e9c414b32190681e2a19060ae4` |
| animation_fixture_sha256 | `d7b10e2ad0e9c4739e31cfcd9865cd43a0643cfe765dfa862d281de0e0210bc7` |

Gate pertaining native human 1H melee-v1 separate sight/sound probes. PFX/spells, CPU morph rendering, archery, the entire island and navigational tasks are not confirmed by this set. GRU, action ownership/masks,  recorder, BC/PPO and several parallel arenas remain the next stages.
