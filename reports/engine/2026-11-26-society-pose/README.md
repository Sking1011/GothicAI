# D2. Gate 6: the deposition of the visual layer of the pose at distant idle NPC

Date: 2026-11-26. Status: Research + Decisive Experiment. Continues [D1](../2026-11-26-society-idle/README.md) (parity byte, price negative, barrier — `needsLayerPoseUpdate`). Code `main` `726a50058`.

## Goal

Remove the sleep blockage of long-range idle NPC gate `needsLayerPoseUpdate()` and check: (a) by-by-bay daily parity, (b) the price by zone. If the price is positive and significant - decorate the visual layer; if not, lock the D ceiling and move to the C (lever parallel encode).

## Mechanism (code)

- `trySocietyEarlyTick` refuse `needsLayerPoseUpdate() || visual.pose().hasLayerTickWork()` (`npc_routine.cpp`). `needsLayerPoseUpdate = pendingLayerPose || blendingLayerPose` (`pose.h:68`) — visual work: reassembly of the skeleton after adding / removing the layer (`onAddLayer`/`onRemoveLayer` put `pendingLayerPose`, `Pose::update` cleans) and unfinished blend. `hasLayerTickWork = hasEvents || hasTransitions` — animation game events (sound/effects) cannot be frozen.
- Same gate in native LOD poses: `canPauseDistantPose` and society animated passage (`worldobjects.cpp:981,988`) require `!needsLayerPoseUpdate()`.
- Sleeping position NPC (`societyPoseSuspended`) is excluded from the animation passage (`refreshSocietyPoseDispatch`), catch-up to wake up: `resumePose` → `deferSocietyAnimation(to-from)` → `updateAnimation(0,true)` reassembles the skeleton for the current time and cleanses pending. Physical readings of bones wake up through `syncDeferredAnimation` → `wakeSociety` (`npc_visual.cpp:782`). `catchUpAnimation` catch up with the pose when entering the view before drawing.
- Hypothesis: in distant invisible NPC posture is already frozen LOD, `pendingLayerPose` hangs precisely because the passage passes it; sleep does not add to the freezing of visual work, and the Dogon to awaken it allows it.  6 Gate is overkill for them. Gaming gate `hasLayerTickWork` remains.

## Method (decisive experiment, budget 2–3 run)

Minimum edit: In `trySocietyEarlyTick`, remove `needsLayerPoseUpdate()` from failure, leaving `hasLayerTickWork()` (Permanent Mode Only Society; the native path does not change). Next:

1. Price: `society-npc-city` ON with editing, frame-profile, vs. existing OFF (`.bench/price-city-off` D1). 1 run-through ~1 min. If NPC tick wall is not lower than OFF 1,458 ms, the D ceiling is small, stop.
2. If the price is positive: daily parity OFF/ON with editing (`npc-day-parity`, `--require-journal-identical`), 1–2 run. Gate of safety.

Criteria: parity is identical; the price of the zones is significantly lower than OFF (the threshold of the ~0,1 ms study, not to be confused with the 0,8–1 ms). Visibility is not checked by the clip in this batch - sleep is only proven to be invisible far (visibility blocker), posture catches up to the display; with a positive result, a separate check of the type is mandatory before "the default".

## Limitations

- Editing the pilot; at a negative price or parity divergence - rollback, fixing the ceiling in the note.
- `hasLayerTickWork` (playing events) not to be touched. Native LOD poses and `canPauseDistantPose` are not changed in this game - only the gate of early tick Society.
- The ceiling of D is limited: the near Full-tier NPC (the main mass of ~1,1 ms tics) Society does not take; sleeping long-range Simplified saves only a fraction of ~0,8 ms minus overhead projection.  0,8–1 ms score from study likely overstated.

##  D2: The D ceiling is negative, the lever is not large

**Price of the same build (dev-ubuntu, frame-profile, city, average ms/frame, 3638 frames):**

| Zone | OFF → ON (gate 6 removed) |
|---|---:|
| NPC tick wall | 1,317 → 1,497 (**+0,180**) |
| full tick | 0,552 → 0,671 (+0,118) |
| simplified tick | 0,765 → 0,826 (+0,061) |
| animation pass | 0,481 → 0,522 (+0,041) |
| world_logic | 1,650 → 1,858 (**+0,207**) |

 6 **has not increased the number of sleepers** (~69, like the base pilot): cadence-NPC (the main mass of long-range) is blocked earlier by retention (`holdsRoutineAfterTick`,  D1)bug, and without retention edits, 6 gates only affect those already asleep every-frame NPC. Overhead projection (advance/sample/interest, eligibility over all NPC, retain) exceeds savings;  full-tics of near NPC (+0,118) — eligibility/interest bypasses all.

**Conclusion.** D in its current form negative on the measuring platform and after the gate is removed 6. The theoretical ceiling is small Society takes only the far AiFar2 (Simplified, already cadence 30 Hz and LOD posture), saving - part of ~0,76 ms simplified-tics minus overhead;  Full-tier (~0,55 ms) and encode are not available D.  0,8–1 ms score from study overestimated by order of magnitude. The "combination of D1 retention fix + 6"gate removal theoretically gives ~0,1–0,2 ms – below the big lever threshold and requires a full pipeline (parity/price/battle/package) for the sake of a small win. **D is not a big lever.**  6 Gate Editing Reversed, Engine = main.

**The next big lever is C (parallel command recording, encode_main ~1,6–2,0 ms on a single thread)**  B (parallel ~1,9 ms tics, but Mass redesign). C does not affect the behavior of NPC (recording commands is independent of simulation in a deterministic order) and addresses a value comparable to the D estimate that is actually present in the frame. Priority — C.

Artifacts: `.bench/price-city-off-relax`, `.bench/price-city-on-relax` (same assembly `6d69927cd429`).