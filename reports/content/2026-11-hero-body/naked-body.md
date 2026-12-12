# Naked body of hero on MPFB: pilot

2026-11-08. This is the 2 step of the [garment](../2026-11-clothing/README.md) plan: a naked body, which is then put on clothes. User approves path and start with body pilot.

This is a pilot: it checks that the MPFB body is working in a skeleton game Gothic. Body files lie outside git, in the test folder of content, working content is untouched. In the engine for the pilot made two edits render, they are described below.

## Work completed

Body - male MPFB 2 (CC0) tied to skeleton `HUMANS.MDH`. It is recorded as `HUM_BODY_NAKED0`, a naked body that Gothic shows when there is no armor. The recording is replaced by content, as in the sample Tripo.

**What happened:**
- body is on the ground, joints in the places of the skeleton Gothic, addition - a strong man without pumping;
- on step, running, impact and with the raised hand knees, hips, shoulders and elbows bend in their places, there are no breaks and failures;
- muscle relief is read in the game: press, chest, shoulder blades, spinal furrow;
- the head of Gothic sits on our neck without a slit in front, side and back;
- underwear - a separate mesh on top of the body, the skin under it is removed. This is the first test of "clothing on the body". There's a volume of groin under the underwear.

**Comparison with the original.** The original hero without armor is the same naked body, but with clothes painted on the texture. So in the original footage, he's dressed. Our Body is Naked for Real: Clothing Will Be Separate Sticks, Next Step of Plan.

## Proportions (circle 6)

User: legs too thin, back and triceps wide, trapezoids no, neck narrow; I want a more harmonious figure.

On the skeleton of Gothic are put only joints: the body should bend where the bones bend. The thickness of body parts does not define the skeleton. Measurements of girths (`measure.py`, cross-section across the bone as the tape lies) confirmed the user's words:

| | was | became | canon strongman |
|---|---|---|---|
| waistline | 70,6 | 79,3 | ~84 |
| chest/waist | 1,57 | 1,39 | ~1,25–1,3 |
| shoulder-girth | 1,72 | 1,47 | ~1,6 athlete |
| shoulder, cm | 37,2 | 36,0 | ~34–35 |
| delta width, cm | 62,1 | 60,1 | ~51–55 |
| hip, cm | 60,0 | 65,2 | ~60–63 |

Canon - classic "Greek": neck - caviar - relaxed shoulder + 2 cm, thigh - 1,5 caviar, chest - 1,25 waist. Numbers are a guide, the eye takes in.

What's changed:
- muscles of the body 0,8 instead of 1,0, the widest and V silhouette are reduced, the triceps and deltas are lighter, the muscles of the hips and lower legs are stronger;
- the girth of the neck, shoulder, hip, calf, waist and pelvis are solved by Gauss – Newton, as joints. Levers on the hands and feet – width and depth of the entire segment;
- trapez is its own form: MPFB has no purpose for it. Soft bump along the neck - shoulder, only on the upper and back sides, up to 2,5 cm.

Circle Trap: MPFB `measure-*-circ` targets inflate one ring under tape measurement. They gave balls under the groin (8–9 runs) on their hips, so they don't have them on their limbs.

![Blender: it was and was in front, behind, sideways](proportions-blender.jpg)

![Upper body: trapezoid and neck](proportions-upper.jpg)

![In the game: from above the former body, from below the new](proportions-stills.jpg)

![Relief at low sun: from above the former body, from below the new](proportions-relief.jpg)

![Neck near: top original, bottom ours](naked-neck-10.jpg)

![Raised Hand: From Above the Original, From Below Ours](naked-cheer.jpg)

## Circles

1. **thin.** Fitting proportions under the skeleton narrowed the pelvis and torso. Next to the original, the body looked squinty ([staff](naked-stills-round1.jpg)).
2. **Strong.** Muscles and mass MPFB raised, separately - shoulders, forearms, chest, back. The skin at the junction with the head was lighter.
3. **Finishing.** Smooth edge of linen, the islands of the sweep are expanded, the skin is darker and warmer, under the neck of the head.
4. **relief.** Baked map of normals with strengthened muscles, the press and dentate muscles are sculpted on a tight mesh, plus pores and AO. In Blender, the press was visible, in the game - no: the engine gave normal cards and ORM only static interferences. After the engine is edited, the relief is read.
5. **Pough.**  MPFB 's base grid has no genitals, and `genitals` 's goals are empty. The volume under the underwear gives a purpose `bulge-incr`.
6. **Proportions** — section.

![Relief before and after engine editing](relief-engine.jpg)

Previous staff: [standing](naked-stills.jpg), [run](naked-run.jpg), [step](naked-walk.jpg), [neck](naked-neck.jpg), [Blender, circles 1–3](naked-blender.jpg).

## Engine edits

1. **Maps of skeletal models.** `DrawBuckets` he only flagged his normals, ORM and his materials with static messes. Now they are obtained and skeletal, without antirepeat.
2. **Normals turn the bones.** Previously, the normal skeletal top remained the normal posture of the binding: the raised hand was illuminated as a lowered one. Now the engine finds a twist of the binding of each bone on the skin itself. The normal is stored in a frame of each of the four bones and rotates with the position. A bone that does not converge into one hard frame leaves the previous normal. Shadows and thickness of NPC take the previous normal, the surface does not shift. On the original content all the bones came together, our body — too, after fit began to take the tops, where the weight of the bone is close to its maximum: the collarbone has no vertices on only one bone.

Details - in [playbook](../../../docs/own-content.md#plan-and-log), check - `gothic-skin-normal-test` test and test benchs below.

## Design

Scripts in [`scripts/content/hero_body/`](../../../scripts/content/hero_body/), working folder — `~/.local/share/gothic-ai/mpfb/work/body/run10`.

1. [`mpfb_body.py`](../../../scripts/content/hero_body/mpfb_body.py) — Blender with MPFB on Mac.
   - Man around 33 years: 0,8 muscle, 0,7 mass, 0,8 proportions, plus muscle targets for body parts.
   - The skeleton of Gothic is not human anatomy: knee on 60,7 cm, hip on 100 cm, long arms, narrow pelvis.  MPFB Proportion Targets Move Joints to Skeleton. Fitting – Gauss – Newton with regularization, scale 1,017, growth of 178 cm.
   - Then the same solver brings the girth, then two more steps of the joints. Trapezia - a separate key form.
   - Body put on the floor: targets move feet from floor level.
2. [`mpfb_bake.py`](../../../scripts/content/hero_body/mpfb_bake.py) — relief: muscles are strengthened along the normal (`RELIEF=2`), press and dentate muscles are sculpted on a grid of 856 thousand vertices, navel on the target MPFB, pores. Cycles bakes normal and AO in 2048 × 2048.
3. [`mpfb_export.py`](../../../scripts/content/hero_body/mpfb_export.py):
   - the remainder is the TPS spline from [`fit.py`](../../../scripts/content/hero_body/fit.py), the biggest shift is at the neck: the MPFB head sits in front of the head node Gothic;
   - head is cut off along the neckline of the original body, from 162,5 cm front to 167 cm rear;
   - weight – from MPFB `game_engine` to 24 node Gothic. Fingers, except for the big ones, go into `FINGER0`big, big, in `HAND`;
   - linen - a strip of the `helper-tights` auxiliary mesh from the belt to the middle of the thigh, at 4,5 mm from the skin; skin under it.
4. [`mpfb_write.py`](../../../scripts/content/hero_body/mpfb_write.py) records `HUM_BODY_NAKED0.MDM` with two mixes. Body - 11 315 vertices and 22 376 triangles, linen - 483 and 888. Original 296 vertices and 568 triangles.
   - Skin - diffuse texture MPFB (CC0) 2048 × 2048, the middle color is reduced to the neck of the original head. Normal and AO card from baking, AO weakened to 0,6.
5. [`measure.py`](../../../scripts/content/hero_body/measure.py) — girth and proportions of the finished body.
6. Test environments:
   - [`hero-body-naked.bench`](../../../scripts/bench/hero-body-naked.bench) — shots, step, run, kick, raised hand;
   - [`hero-body-relief.bench`](../../../scripts/bench/hero-body-relief.bench) — the sun is in the low light in four corners;
   - [`hero-body-neck.bench`](../../../scripts/bench/hero-body-neck.bench) — neck.

   Sheets "Was | Became" Collect [`compare.py`](../../../scripts/content/hero_body/compare.py).

Test folder - `~/.local/share/gothic-ai/content-tests/hero-body-mpfb-10`, clips — `~/.local/share/gothic-ai/remaster/hero-body/naked-mpfb-10`.

## What is not and what is not verified

- **Stop.** The Gothic skeleton rotates the foot around a point at 5 cm above our ankle and at 9 cm behind. The foot is on the floor and on the step looks natural, but with a strong bend of the ankle slightly moves off.
- **Legs longer than human legs.** Knee Gothic on 60,7 cm, in humans, the height of 178 cm - about 50 cm. The tibia is long, it sets the skeleton; leg thickness now its own.
- **Skin.** Color is selected by the frame, not by the texture of the original body: the hero’s body is painted dressed. No dirt or tan.
- **Line on the back.** In the shadow on the former body was a thin light line from the neck to the shoulder blade. It's not a fold of grid, it's not a seam of texture, it's not in the sun. No visible on the new body; if you come back, watch SSAO at the edge of your head.
- **Head.** I'm heady Gothic. The hero’s head on MPFB is a separate job, and then the body and head will become one grid without a seam.
- **All men.**  `HUM_BODY_NAKED0` Recording General. In the test folder, all men without armor get this body and this skin. With 2026-11-11, the body with the outfit is recorded by the `HUM_BODY_HERO` model and is given to one hero ([dress](../2026-11-clothing/outfit-pilot.md#the-body-is-only-a-hero)).
- **Hands.** The brushes are open, like in MPFB, and the original is clenched into fists. The fingers of the sword are seen spread out.
- **FPS non-measured:** 22 thousands of triangles against 568 in the original.

## Next steps

 6 user did not accept: the figure is not harmonious. Causes and method in [study](anatomy.md): the knee of the Gothic skeleton is 5–8 cm higher than the human, and local edits on top of the MPFB macros break the body's consistency.

Step 3 plan — hard-wheeled six-piece clothing on this body, according to the concept 3, assembled in the `ARMOR_PRISONER`.
