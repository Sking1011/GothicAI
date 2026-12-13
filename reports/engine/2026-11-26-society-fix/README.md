# D3.  D Barriers: cadence Hold + Event retain + Gate 6

Date: 2026-11-26. Status: implementation and measurement. Continues [D1](../2026-11-26-society-idle/README.md) and [D2](../2026-11-26-society-pose/README.md). Code `main` `2b96021b5`. At the request of the user, overcome the barriers of D, not fix them.

## Hypothesis

D1  D2 removed barriers one by one and both were negative/useless because the barriers are linked:
- cadence-NPC (far-flung idle) do not reach the early tick `holdsRoutineAfterTick` drop off on frames without assessment (D1);
- even when they get there, they refuse to go to the gate 6 `needsLayerPoseUpdate` (D2);
- the D1 retention edit added overhead: `retainDeferredSocietyRoutine` overestimated eligibility (`societyHoldsRoutine`) **frame** for each held cadence-NPC.

Event simulations should not overestimate each frame: the retention lives on until the event of awakening or the next native assessment. Removing all three barriers together.

## Editing (minimum, permanent only Society)

1. **Retention lives until evaluation** (`societyprojection`): per-actor `groupEvaluated` put in `holdRoutine`;  `sample()` release cycle for permanent mode resets `heldPoints` only if the actor is evaluated in this frame and not confirmed. Cadence-NPC on the frames without a tick retains retention.
2. **Eventary retain** (`world.cpp retainDeferredSocietyRoutine`): in constant mode does not cause `societyHoldsRoutine` every frame - only counts the postponed. Retention is disabled by awakening events (`runDeadlines`, `updateInterest`, native `wakeSociety`) and the following native assessment.
3. **gate 6** (`npc_routine.cpp trySocietyEarlyTick`): `needsLayerPoseUpdate` (the visual layer of the) skeleton does not block sleep in a constant mode;  `hasLayerTickWork` game gate (events/transitions) saved. Sleeper posture catches up to wake up (`resumePose`→`updateAnimation`), physical readings wake up (`syncDeferredAnimation`).

**Safety of outdated retention:** `trySocietyEarlyTick`  `societyHoldsRoutine` (complete check of blockers and visibility). The old `heldPoints` only allows for an attempt; sleep only happens when gates are passed. Native path and non-permanent pilot unchanged.

## Method and budget

1. Price of the same build: `society-npc-city` OFF/ON, frame-profile (2 run).  NPC tick wall ON significantly below OFF.
2. If positive – daily parity OFF/ON (`--require-journal-identical`, 2 run) and price forest (2 run). Gate of safety.
3. With green parity and a significant price - design of the switch and checking the view / combat with a separate batch.

Criteria: parity is identical; the price of the zones is significantly lower than OFF ( ~0,1 ms). If the ligament is still negative, the D ceiling is confirmed by measuring all combinations, fixing and transitioning to a new level of the ceiling C.

## Limitations

- Changes only in a permanent mode Society (`persistentSocietyEnabled`); native LOD pose, `canPauseDistantPose`, non-permanent pilot untouched.
- Game Animation Events (`hasLayerTickWork`) are not frozen.
- Visibility is not checked by the clip in this batch: sleep is only proven to be invisible far (visibility blocker), posture catches up to the show; checking the form is mandatory "before default".

##  D3: All Barrier Combinations Removed and Measured – D Negative

The bundle of three edits is implemented and measured by the same assembly (dev-ubuntu, frame-profile, average ms/frame):

| Scenario | NPC tick wall OFF → ON | world_logic OFF → ON | sleeping |
|---|---:|---:|---:|
| City (hero in the crowd) | 1,310 → 1,369 (**+0,059**) | 1,639 → 1,713 (+0,074) | 69 |
| The (Woods Hero on the Road) | 1,388 → 1,419 (**+0,030**) | 1,715 → 1,740 (+0,025) | 57 |

Removing barriers reduced regression (city: D2 +0,180 → D3 +0,059), but **it did not make D positive**. Sleeping rates did not rise against base pilot (~69): the pool proved idle long-range AiFar2 in these scenarios is small, and cadence-NPC after the retention is removed still do not give savings.

**Matrix of all attempts (city, NPC tick wall to OFF):**
- baseman (D1): +0,048;
-  cadence (D1): +0,069 (overhead retain each frame);
- gateway 6 (D2): +0,180;
- holding + Event retain + Gate 6 (D3): **+0,059**.

The only slightly positive case is the daily parity of D1 (hero is stationary away from all NPC, valley): −8,5% ticks, wall −1%. In game scenarios with a moving hero (city/forest/market), D is negative.

**Root (architectural).** `SocietyProjection` — parallel shadow simulation `advance`/`sample`/`updateInterest`/dispatch each shot is performed regardless of the number of sleepers. Its fixed overhead exceeds the marginal sleep savings of idle NPC,  **already cheap** (cadence 30 Hz + LOD posture + scheduling retention).  overhead higher in town due to hero movement (`updateInterest` recounts cells). Savings increase with the number of sleepers × their price, but the price of long-range idle is small and the pool is limited.  0,8–1 ms score unattainable in this architecture.

**Solution.** Barriers D overcome (containment cadencegate 6, overhead retain) and measured in all combinations – D remains negative in target scenarios. Further requires not the removal of barriers, but the replacement of shadow simulation light event planner (a large redesign with non-obvious returns with a small ceiling of savings).  D3 edits rolled back ( = main engine), note captures the full result. **Priority: C (parallel encode, ~1,6–2,0 ms)**: does not touch the behavior of NPC, addresses the value actually present in the frame, does not depend on the pool idle.

Artifacts: `.bench/price-{city,forest}-{off,on}-combined` (assembly `632a0c4cf52a`).