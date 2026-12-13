# Verification of the implementation of the phase 2

13 october 2026. [Measured result](headless-report.md), [JSON](headless-report.json), [runtime launch](../../../docs/npc-body-headless-runner.md).

## Final check

- The `Gothic2Notr` and `gothic-body-runner` are assembled by a Linux toolchain from the same version engine library.
- The full `stage2-v3` server series ended with exit 0 per 15 min 35 s  wall has been used for a separate rendered control period CPU lavapipe/Xvfb; headless the processes worked without him. One simulation was performed simultaneously.
- Three full rendered/headless comparisons, two schedule checks and a strict archived branch replay passed.  native queue/consume, animation hooks/guards, hit/block/damage, HP, movement, and full profile, per-tick root/collision telemetry. [Tolerances](../../../evals/npc-body/headless-parity-v1.json) flattened.
- Sight/occlusion, sound lifecycle, native perception callbacks, 100  resets and IPC probes series passed. Manifest  hashes assets/save/source/binaries and non-existence check graphics/audio device.
- Lungs parser/validator tests: `server/.venv/bin/pytest scripts/tests/test_body_baseline_report.py scripts/tests/test_body_headless_parity.py scripts/tests/test_body_headless_suite.py` — **41 passed**. Bash syntax, Python compilation and `git diff --check` passed. Pytest performed after the simulation was completed; no model or game on Mac was launched.
- After the game/runner series, there are no processes left; `gothic-voxtral` and `gothic-voxcpm` stayed active. Their latency wasn't measured.

## Corrections found by real runs

The first full run revealed a divergence of options for the block: the total C RNG was consumed by sounds depending on the size of the block wall clock. A2/A3 differ root motion, therefore the same script seed not enough for the same fight. Added opt-in benchmark isolated RNG strict replay only recorded clip branch; native AI, damage and displacement remain computable. [Method of verification](../../../docs/npc-body-headless-runner.md#reproducibility-of-animation-options) it clearly separates the historical comparison from full rendered/headless parity.

Rebooting revealed uninitiated `PlayerControl` axes that could move the observer and setup arena. The axes have zero initialization; reset recreates controller and cleanses it input/focus.

A run from 100 resets revealed  native NPC physics body/capsule: handle removed the object's registration, but did not release it. Owner's destructor now releases body and its capsule after unregister. Final warmed RSS: 629,05 → 629,48 MiB at constant allowable growth 64 MiB; FD/thread span 0.

Individual probes two traffic defects were identified: an incomplete line stdin stop realtimeand several lines in one write they could wait for a new readiness fd after read-ahead. Runner uses non-blocking reading and its own JSONL buffer; both tests were done in the present executable. Native no-hit ray sentinel now serialized as `null`therefore sensory trace remains valid JSON.

Failed runs intermediates are saved on the server and are not considered successful evidence. The final gate is native human 1H melee and sensory -tested cases; policy API, GRU and the training remains the next stages.
