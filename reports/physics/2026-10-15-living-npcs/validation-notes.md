# Living physical bodies NPC – step 3, point 2

2026-10-15. Basic functional checks and performance budget passed. Landing near **corrected** body, final check given at end.

Living NPC closer to 20 m from the hero created kinematic capsules on the bones; move beyond 22 m. They get a ready-made animated pose after IK, aiming and flinch, without re-calculating the full animation on each frame. Capsules push dynamic objects and lying bodies.  NPC 's movement around the world is still set by its regular capsule; the new game rays ignore the new layer.

Mode on by default. Disconnection: `[GAME] living_bodies=0` or Marvin `toggle living_bodies`. When leaving radius, teleporting, changing skeleton/scale and transitioning to KO or death, the old living body is removed. Preservations contain the usual state NPC; kinematic bodies are restored from animation next to the hero.

Assembling, `check-physics`, `check-ragdoll` passed. Native contract checks independent movement of head, forearm and shin, no drift under gravity, casting off incorrect posture and inappropriate skeleton, pushing the subject and removing all parts. Old contracts of lying bodies and preservations pass.

[Playing booth](../../../scripts/bench/living-bodies.bench) passed **8/8** checks. In the 10 scene, the visible live people, four actually walk, six animated on-site. ON: **10 tel / 240 parts**; OFF and beyond the radius: **0 body-test**. Total Native Bodies Return from 7384 to Original 7144 after OFF.  KO leaves **9 kinematic bodies / 216 parts + 1 ragdoll / 24 parts**, 10 / 240 rises again, with no duplicates or leaks. Four NPC passed 187–201 their physical bodies moved with them. A normal beam in the head finds 10/10 live NPC, when the brain is KO — 9/9. Combat e2e `m5b`: **14/14 PASS**. Complete regression has not started.

Performance: Three pairs of OFF/ON on M1 Pro in the same scene, over 30 with real-time rendering. The average FPS is worse than OFF than on 5%, the median p95 is not greater than 2 ms; reference-maximum. Video recording and NPC debugging rounds during measurement are turned off. Time of physics includes the entire `CollisionWorld::tick` frame with its 0–2 internal fixed steps; zero dt game frames are not counted.

| Pair | FPS OFF | FPS ON | Physics ON: Average / p95 / Maximum, MS |
|---|---:|---:|---:|
| 1 | 62,83 | 80,35 | 0,160 / 0,281 / 35,668 |
| 2 | 80,42 | 77,39 | 0,148 / 0,285 / 3,196 |
| 3 | 73,61 | 74,50 | 0,169 / 0,338 / 4,527 |

Median: **OFF 73,61 FPS, ON 77,39 FPS**; no deterioration. Median p95 physics ON - **0,285 ms**, below 2 ms. Maximum recorded step - 35,668 ms, the criterion does not include. The first pair uses full OFF, which ended before restarting the application; the incomplete ON has been re-launched. No additional series and performance adjustments were needed.

[Video booth, 16 s](living-bodies.mp4). Contours on video - playful hit zones; the number of kinematic bodies and parts is taken from native physics. Raw CSV, frames and logs remain locally in `data/physics/stage3/living-bodies/` and are not included in the commit.


### Audit corrections #65

Build, `check-physics`, `check-ragdoll` — PASS. Native jump 40 + 40 cm left touching object exactly on the control trajectory: error 0 cm, 19 parts of the synthetic body. Normal push at 2 cm per step saved.

Landing a real NPC on CHAIR next to a corpse and two **FAIL after two attempts** objects, no further attempts were made. The initial planting shifts the root to 46,375 cm. One threshold 50 cm gave the peak speed of the corpse 1380,47 cm / s and subject 1039,01 cm / s. Re-creating a living body after connecting to an interactive object reduced the initial speed of the object to 360,13 cm / s, but the next transition of `T_CHAIR_S0_2_S1` with a jump of part of 27,35 cm still gave the peak of the corpse 1569,05 cm / s. Peak of the object - 576,53 cm / s, movement - 304,34 cm. The script transfer of 87,63 cm with a new threshold passes: the speed of the corpse 0,012 cm / s.  5 review remains incomplete; base and strict limits maintained. Repetition: `scripts/bench.sh living-seat`, verification `scripts/living_seat_compare.py`. Raw data - `.bench/review65-seat` and `.bench/review65-seat-final`.

Radius - **PASS, 8/8**: body is stored at 1950/2010/2190 cm, removed at 2210 cm;  2100/2010 cm is not created;  1990 cm is created, on 2010 cm is saved. Repetition: `scripts/bench.sh living-radius`, verification `scripts/living_bodies_compare.py radius`. Raw data — `.bench/review65-radius`. The full regression and FPS series were not repeated;  `m5b` is executed at the end of the chain.

Open point correction: Re-creating the body in the next frame after attach again turned stool bone jumps into contact speeds; detach  NPC released until the end of the animation. Now the living body is absent from all interaction and output, then restored. `living-seat` with normal output - **PASS on the first attempt, 224 frame**: peak of the corpse **48,644 sm**, objects **2,88·10⁻⁷ sm**, displacement of objects **0 cm**;  **24 part** returned after release, a separate **80,010 cm** transfer passed.  reader limits tightened to **50 cm/s and 5 cm**; the speed of objects is also read directly from physics. Build, `check-physics`, `check-ragdoll` — PASS, including previous pushing of objects in normal motion. Raw data: `.bench/open-items-seat-1/`.
