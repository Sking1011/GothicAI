# Stage 2: Bodies in Death and Stunning

**Phase 2 closed**, 14 october 2026. Ragdoll default (`[GAME] ragdoll=1`); shutdown - `[GAME] ragdoll=0` or Marvin `toggle ragdoll`.

Death and stunning create a physical body from skeleton capsules. The body falls and falls asleep; the squirrel returns to animation through `AnimBlend`. Checked man, wolf, scavenger, mole rat and orc. Sleep preserves collisions and awakening. Additional save recordings retain pose and speed without changing the old format; old saves keep loading.

The game included a slope and a cliff, sleep and awakening, a smooth climb, search of a displaced corpse, removal, old saves and switching mode. Full loading in two fresh processes keeps the native state exactly; error of the world bones - maximum 0,000061 cm. Checked the queue of rise and transmission of live speed. The off mode has **11/11 byte-coincidence**; no re-regression is required. General with stage 1 E2E-refusal `pushed` and `story_state_sight` separately.

**play-by-play criterion:** compared to the same scene in the same scene M1 Pro. 20 NPC they die simultaneously, then 30 real seconds of fall and natural sleep. Three pairs of OFF/ON, median results; average FPS is allowed to decrease no more than 5%, p95 is compared to OFF.

| Measured | OFF | ON |
|---|---:|---:|
| Medium FPS | 66,59 | 71,67 |
| p95 frame, ms | 23,29 | 20,16 |

**PASS:** ON is faster than OFF in both indicators; result accepted by the user. All ON runs ended with 20 corpses, 480 parts and all body natural sleep. Forced waking bodies refer only to reference stress measurements. New FPS series is not required to include default.

Optimizations reduce copying of the same palette and temporary physical posture;  Workers is waiting for a stop signal instead of a permanent `yield()`. The frame counter and profiler are turned off in a normal assembly.

Checks of the new default: build, `check-physics` and `check-ragdoll` — PASS. Ragdoll- PASS, 3640 frames in 13 segments; six recovery files are accurate, mode switching doesn't change the picture. E2E `wrath` — 7/7: the hero created a body of 24 parts, when lifting the body was freed and the transformation into a skeleton passed. No need to edit the physics of the hero.  E2E `m5b` — 14/14: Two dead wolves created bodies on 34 parts. In the current `m5` scenario, the damage is simulated; the real battle is checked through `m5b`. Both E2E employed new default non-redefinition `[GAME]`.

 3–7 stages not started; buoyancy refers to the stage 6. [Stage 1](../2026-10-14-jolt-stage1/validation-notes.md) user-accepted. Interim reports and raw data are not included in the PR.
