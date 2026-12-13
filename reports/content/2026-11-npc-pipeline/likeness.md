# Similarity after transfer to 3D: folds and eyes

Note to [pipeline NPC](../../../docs/npc-pipeline.md), Continuation [transference](shape.md). Checked on the second person (`face2`).

## What the user saw

2026-11-13, the " | concept is our"head: after transferring to 3D, the similarity is noticeably lost. Facial features and facial expressions disappear: nasolabial folds, pupil size, eye shape, squint.

Measurements of the contour did not catch this: the outline of the bald head lies on the concept within 0,6 mm, and the face inside the contour is another.

## What's measured

| Damn it | Concept | Dense model | Our head to the end |
|---|---|---|---|
| Opening the iris eyelids | 6,6  6,9 mm | eyes are half-closed, not the source | 5,3 mm on the grid, sharp-angled slot |
| Iris diameter | 10,4 mm | — | 12,4 mm |
| Nasolabial fold | visible | deeper than the head surface, 2–3 mm | smoothed |
| Dense model above the surface of the head, module average | — | — | 0,50 mm; 95 % points to 1,5 mm |
| Same thing with the nasolabial fold | — | — | 0,59 mm; 95 % —  2,1 mm |
| Eyebrows, eyebrow folds, folds at corners of the mouth | visible | geometry | smoothed |

Dimensions - in the scale of the frame of the concept (61,5 mm between the pupils). The opening and iris of the concept reads [`eye_lines.py`](../../../scripts/content/npc/eye_lines.py), relief — [`head_relief.py`](../../../scripts/content/npc/head_relief.py).

![Tight model, head to edit, head after relief transfer](likeness-face2-clay.jpg)

*On the left is a dense bald model of the generator, in the middle of the head after a stretch, on the right it is after transferring the relief to the tops. One light, no color.*

## Causes

**1. The stretch looks only from head to model.** `reg_solve.py` asks each top of the head to lie down at the nearest point of the model. Above the fold is already the edge of the model's nearest point - its shore, so the head covers the fold with a bridge. Measurement of "tops on the model, median 0,16 mm" is honest: the tops really lie on the model. The reverse measurement, from the model points to the faces of the head, shows a loss: 0,50 mm on average, folds - 2–3 mm.

**2. The Normal Map didn't know about the model.** `skin_material.py` made folds of dark skin lines, up to 0,15 mm deep. Under the beard, the skin color is painted with an even tone (`beard.py`), so there were no nasolabial folds there in either color or normal. The sheet of reconciliation was drawn without skin relief at all.

**3. The face detector reads almost the same eye, no matter what is drawn.**

| Picture | Disclosure is actually | Reading the detector |
|---|---|---|
| Concept | 7,0 mm in picture | 6,7  6,0 mm |
| A clay rendering of the template | 7,6 mm net | 9,0 mm |
| Rendering our head | 5,3 mm net | 6,2 mm |

`auto_targets.py` the eyelids moved by the difference of two readings, a concept and a pattern: 7,6 − (9,0 − 6,7) = 5,3 mm. The concept squint turned into a narrow gap.  `face_mm` measurement in `measures.json` didn't see the same error: it compared two readings of the same detector.

**4. The iris of the same size pattern for everyone.** The MPFB eye map was repainted in the concept color, and the size did not change: 12,4 mm vs. 10,4 mm on the concept. Due to the narrow slit and large iris, the squirrel remained two bright triangles on the sides.

## How other projects solve this

- **Transfer of parts after stretching** — A common step in R3DS Wrap and ZWrap: the grid is subdivided, projected onto a scan, and the difference is baked into a offset or normal map. The trap is the same as ours: the projection at the nearest point smooths out narrow folds, so projected from the scan or normal.
- **Eyes** in such pipelines put hands or on markings, and not on the face detector: its contour of the century - assessment by face model. The size of the iris is taken from the photo.

## Approach

1. **Relief of the model to the tops** — step `relief` of the assembler after `solve`, [`head_relief.py`](../../../scripts/content/npc/head_relief.py). Each point of the bald model finds its place on the edges of the head and the height above it according to the normal boundary. The peaks move in normal order so that the edges on average take these heights. The fold between the two rows of tops becomes a real fold. The pass replaced the first half of `head_outline.py` (faces on the model): he looked from head to model.
2. **Contour of the concept after the relief.** `head_outline.py` gets the head of the `relief` (`--reg`) and moves it smoothly, along with the folds.
3. **Remain of relief in the map of normal.** What is smaller than the edges, `head_relief.py` writes in `samples.npz`: places on the edges and the height of the model above them. `skin_material.py --relief` puts these heights in the sweep and adds to the height of the map normals. Takes relief wider than half a millimeter (smaller - the grain of the generator) and without what changes in centimeters. Same height goes bump in render of reconciliation sheet (`groom_render.py --height`).
4. **Centuries in the picture** — [`eye_lines.py`](../../../scripts/content/npc/eye_lines.py). The upper eyelid reads above the protein on either side of the iris: the top of what is paler and colder than the skin around the eye. You can’t read it over the iris (dark iris merges with the eyelashes), there is a line – a curve over both sides. The lower eyelid is the detector circuit, shifted to where the picture lights up under the iris. `auto_targets.py` it takes the height of the midcentury from these lines, not the difference between the two readings of the detector; at the end of the chain of tops remains the same rule.
5. **Iris by concept size.** `concept_colours.py` pulls the eye card to the pupil: the diameter of the iris on the concept is divided by 12,45 mm - the diameter that the same measurement gives on the rendering of the template. The pupil retains its share of the iris.

Do not move the relief: eyelids and skin at the eyes (the model eyes are half-closed), eyebrows are weaker than the rest (on the model it is hair), ears and skin in 12 mm from them, mouth points, skin at the gate.

## Acceptance

The user's eye on the reconciliation sheet "concept | model | our head" and close-ups of the eyes and middle of the face. Numbers are fences, not acceptance:

- opening of the eyelids on the grid against the concept - within 0,5 mm;
- iris diameter on the render against the concept - within 0,5 mm;
- dense model above the faces of the head at the nasolabial fold - 95 % of points within 1 mm;
- the contour of the bald head against the concept is no worse than the previous one (0,62 mm in face, 0,47 mm in profile).

Numbers write the `measures` step in `measures.json`: `relief` partitions and `eyes`.

## Work completed (2026-11-13)

- [`head_relief.py`](../../../scripts/content/npc/head_relief.py) — the `relief` step of the assembler between `solve` and `outline`. Three passes over 1,85 million points model, 7 seconds.
- [`head_outline.py`](../../../scripts/content/npc/head_outline.py) head-step `relief` (`--reg`). His passage of the "face to the model" now moves almost nothing (median 0,01 mm): this work was made by the relief.
- [`skin_material.py`](../../../scripts/content/npc/skin_material.py) `--relief` — relief of the model in the map of normals and `skin_height.png` for the reconciliation sheet.
- [`eye_lines.py`](../../../scripts/content/npc/eye_lines.py) — line of eyelids, circle and color of the iris from the picture; checklist `reg/eyes.jpg`.
- [`auto_targets.py`](../../../scripts/content/npc/auto_targets.py) — mid-century height along the lines of the concept.
- [`concept_colours.py`](../../../scripts/content/npc/concept_colours.py) — iris in the eye map by the size of the concept.
- [`groom_render.py`](../../../scripts/content/npc/hair/groom_render.py) `--height`, `--light portrait` — skin relief of a bump and light of a concept in a reconciliation sheet.
- [`head_measures.py`](../../../scripts/content/npc/head_measures.py) —  `relief` and `eyes` sections in `measures.json`. The opening of our head is taken from the grid, not from the render.
- Gatherer: 21 step.

![The lines of the century, read from the bald concept](likeness-face2-lids.jpg)

*Green: eyelid lines in the picture, red: detector circuit, blue: iris circle. The eyelids of the head are placed on the green lines.*

### Two solutions in appearance

- **Relief in the map of normals - half the height of the model.** The same wrinkles are already in the skin color with dark lines: this is the light of the concept, baked in the color of the model. At full height, both records read together like cracks.
- **The reference sheet is removed in the light of the concept** (`--light portrait`). Keylight lifted from 30° to 45° above the horizon and became wider, the sky fainter, glare of the eye - as in the game (F0 0,02). In the former light, the eyebrows did not obscure the eyes, the squirrels glowed, and on the dark iris lay a gray veil of the sky: brown eyes came out gray. Hair renders outside the collector come with the same light.

## What happened

![Concept, head to edit, head after: fac, eyes, middle of face](likeness-face2.jpg)

*On the left, the concept, in the middle head to edit, on the right after. The middle is removed in the former light of the sheet, the right - in the light of the concept.*

| Merca | It was | Stallo | Concept |
|---|---|---|---|
| Opening the eyelids on the grid, right and left eye | 5,3  5,1 mm | 6,5  6,5 mm | 7,1 and 6,4 mm in full view; 6,6 and 6,9 on bald |
| Iris diameter on render | 12,4 mm | 10,4  10,2 mm | 10,5  10,3 mm |
| Iris color on render, sRGB | (98, 74, 65) | (55, 41, 31) | (55, 39, 27) |
| Model above the faces of the head, all face: Module average / 95 % points | 0,50 / 1,51 mm | 0,28 / 0,83 mm | — |
| Same thing with the nasolabial fold | 0,59 / 2,09 mm | 0,33 / 0,97 mm | — |
| Same thing on the eyebrow | 0,59 / 1,99 mm | 0,43 / 1,37 mm | — |
| Bald head contour vs concept, fac/profile | 0,62 / 0,47 mm | 0,63 / 0,46 mm | — |
| Skin tilt in the game map: 95 % / 99 % head texels | 3,1° / 5,6° | 6,1° / 14,1° | — |
| Roughness of open skin in the game map, median | 0,52 | 0,57 | — |
| Face detector points, median | 1,6 mm | 1,6 mm | — |
| Skin triangles twisted / bent more 60° | 50 / 144 | 62 / 184 | — |

The color of the iris converged because of the light of the leaf, not because of the map: the color in the eye map is the same.

The tops moved by 0,19 mm on the median, 95 % - to 1,2 mm, the furthest - to 3,1 mm at the wing of the nose. The twisted triangles became more on 12, three of them at the corner of the mouth, where the model gives a deep hole.

![The Reconciliation Leaf: Concept, Dense Model, Our Head](likeness-face2-sheet.jpg)

## In game (2026-11-13)

Scenario test bench [`npc-head-look.bench`](../../../scripts/bench/npc-head-look.bench): face of the hero in face, three-quarters and profile and large eyes, with a torch in the tower of Xardas and in the midday sun at the market, 1920×1080 on the Ryzen. The head is on the body of the original. To separate the new from the old, the same script is shot with a copy of the content, where the map of normal skin is collected without the relief of the model.

![In the game: without relief in the map of normals, with relief, with relief and roughness on it](likeness-face2-ingame.jpg)

*Up in the torch, down in the sun. On the left, the map of normals without the relief of the model, in the middle with the relief, on the right with the relief and roughness on it - so the collector collects. The geometry in all three is one, new.*

![Head collected in the game: three quarters, profile and eyes in the torch and in the sun](likeness-face2-ingame-views.jpg)

*Head collected: three-quarters, profile, eyes. In profile, a section of the head over the neck of the body is visible; in the sun, the scalp is pink and purple, the neck is orange. Yellow line in profile - debugging beam of the test bench's gaze.*

Both sheets are shot with a stretch of the brightness of the test bench: the script before 2026-11-13 did not turn off overlays, and frames are lighter than the game frame. The differences between the columns and what is seen on the face do not depend on it; the brightness and the places cut out depend on. The game's frames as is - in [recounting skin notes](../2026-11-npc-hair/skin-sun.md#recalculation-at-this-exhibition).

| What do you see | Wherefore | Work completed |
|---|---|---|
| Burd eyebrows, nasolabial folds, eyebrows, brown eyes of the right size: with a torch, the face is read like a person from the concept | relief in the tops, eyelids and iris on the concept | — |
| Sharp white glare on the crests of the forehead and cheeks | relief in the map of normals: the crest of wrinkles with smooth skin shines with a strip | Corrected: Wrinkled skin rougher. In roughness is the spread of normals of the full relief of the model within 2 mm; median on open skin 0,52 → 0,57, in folds up to +0,22 |
| In the sun, the scalp is pink-purple and shiny, the neck of the body is orange and matte | it was without relief: the shade of the map is not reduced to the body, the light of the concept is baked in the map, the glare is in full force | Corrected by the following step: [sun-skin](../2026-11-npc-hair/skin-sun.md) |
| White spot of glare on the cheek of the ear | and there was no light, and there was no light, and there was no light | Corrected there |
| The lower head is visible with flat faces on top of the neck of the body | second-person neck thicker than body neck; [step 6 of form transfer](shape.md#approach) done | no touch |
| Beard is rare, like on a checklist | "beard-rule" | no touch |

## Blender the game: Why the head looks different (2026-11-14)

User on the similarity sheet and head shots 3a: "It's a big difference... It's something with the engine that it doesn't reproduce the model the way it is modeled.?"

The engine draws the same head. The sheet and frames of the game differed in five things at once: lens, light, skin map, scale and body. To separate them, the head of 3a is filmed in the game as it puts the sheet - face and profile with 120 cm, [`npc-head-sheet.bench`](../../../scripts/bench/npc-head-sheet.bench) script, 3840×2160 window - and the sheet tile is drawn in Cycles once again, with the game map of the skin.

![Head 3a: tiles of the similarity sheet, the same tiles with the game's skin map, playing with 120 cm in the sun and torch, playing with 38 and 70 cm](likeness-3a-blender-vs-game.jpg)

*One scale: between the pupils of 110 pixels. Game footage as is.*

The detector’s face points on each image are superimposed on the sheet tiles points by shift, rotation and scale; brightness - to brightness of cheeks, in linear light ([`blender_vs_game.py`](tools/blender_vs_game.py)).

| Picture | Face points, median | Jaw | Face width to height | Eye socket to cheeks | Beard on the chin to the cheeks |
|---|---|---|---|---|---|
| Blender, sheet-tile | — | — | 0,94 | 0,31 | 0,30 |
| Blender, play-card | 0,3 mm | 0,5 mm | 0,94 | 0,29 | 0,22 |
| Game, 120 cm, sun in the face | 0,8 mm | 2,4 mm | 0,91 | 0,08 | 0,22 |
| Game, 120 cm, torch | 1,4 mm | 2,8 mm | 0,90 | 0,26 | 0,31 |
| Game, 70 cm, sun in the face | 1,3 mm | 3,7 mm | 0,88 | 0,06 | 0,32 |
| Game, 38 cm, sun in the face | 2,6 mm | 8,3 mm | 0,80 | 0,04 | 0,69 |

Causes of decline:

1. **Objective.** The camera sheet is orthographic, like the concept. The screening footage was shot with a 38 cm wide lens of the game (by default 67,5° vertically): from this distance, the jaw and ears go back, the forehead and nose bulge out. Face on the frame at 15 % already, eyebrows shift to 6 mm, jaw to 8 mm. With 120 cm, the face points lie on the tiles of a sheet with a median 0,8 mm.
2. **Light.** On the leaf are three soft springs and a gray sky: shadows filled. In the game, there is one hard sun on top and a blue sky, reflected from the earth, there is no light. The eyebrow casts a shadow on the eye socket, and under the midday sun the socket is 4–7 times darker than on the leaf; the torch is almost like a leaf.
3. **Skin map.** The sheet draws the original map - pinker, with the light of the concept. Game gets card after [step](../2026-11-npc-hair/skin-sun.md): lights removed, tone tuned to Gothic body. With a game card, the sheet tiles are lighter and yellower, an eye closer to the game frame; the number of this does not show by the shade of cheeks - the light of the game colores the skin more than the cards differed ([table](#leaf-draws-games-skin-map)). It's a flaw in the sheet, not the engine.
4. **Scale for a beard.** The same ones. On the scale of the sheet, the beard in the game reads as tightly as in Cycles: the chin is darker than the cheek in the same 3–4,5 times. On a close-up with 38 cm between strands, skin is visible: the chin is twice or three times lighter. There's not much to close up.
5. **Body.** On the neck of the MPFB pattern, in the game - Gothic body: a different color and cut face under the ear.

You can see it in the back of your head, and it's two different things:

- **Small frequent grid of points at torch in profile.** There is no skin in the map, Cycles does not draw it with the same map, and it is not in the same place in the sun. This draws a filter of the soft shadow of the lamp: the shadow on the back of the head is cast by strands, and the search for the screen reads four samples in 5–12 cm from the point and, without finding them there, considers it illuminated; samples are rotated by the noise of the pixel, so "lit" and "in the shadow" alternate with a grid ([analysis](../../render-features/2026-11-14-lamp-stipple/README.md)). Corrected the same day: the first search step reads and texels the point itself ([editing](../../render-features/2026-11-14-lamp-stipple/README.md#editing-in-game)).
- **Several separate dark dots near the hairline.** They stand in the game map of the skin, in the original they are not: the step of the skin darkens the skin under the hair around the roots of the strands, and at the edge of the hairstyle, the roots stand alone - a point of shadow on each root comes out. Seen in the game in the sun and on the sheet with the game card. Not corrected.

What's wrong with that and whose:

- **Shooting.** Footage with 38 cm is suitable to judge the skin, but not the similarity: to compare with the concept should be frames with 120 cm.
- **A similarity sheet** you must draw a map of the skin that the game gets. Corrected the same day, [below](#leaf-draws-games-skin-map).
- **Light engine** shadowless — [schedule](../../../docs/graphics-plan.md).
- **Density of beard** for close-up and **neckline**, we have already written below.

Except for the sheet, none of this has been fixed here.

### Leaf draws game's skin map

 2026-11-14 user "solution: Yes, correct".

Step `sheet` drew our head with a map to the pitch of skin. The reason was in the neck: the game card edge of the head goes to the color of the body of Gothic, and the body Blender under the cut remained in the original color, and on the neck came a step. Now the skin step writes another map, `skin_sheet.png`, and the sheet draws it:

- **Head** — same texels as in `skin_game.png`.
- **Neck and shoulders of the body Blender**, which are not in the game, are reduced to the color of the game: one multiplier through the channels, taken from the skin of the neck and shoulders in 12 cm under the cut.
- **In 4 cm under the cut** color converges with the color of the body as above the cut: the cut is not visible with a step.

Game files from editing do not change: after reassembly, the content of both goals coincided with the previous byte.

![Tiles of the sheet before and after editing: head 3a next to the footage of the game with 120 cm, second person](likeness-sheet-game-skin.jpg)

*Head 3a: sheet tile before editing, after editing, playing with 120 cm in the sun and at the torch; scale. The bottom row is the second person before and after.*

![ 3a head-like sheet with game skin map](likeness-3a-sheet-game-skin.jpg)

* 3a head leaf after editing. Columns: concept, model generator, our head in the Cycles.*

What the sheet now shows before the game:

- light of the concept removed from the map: in the map 3a pellet 1,14 time-and-time 1,5;
- head is lighter and yellower, neck of the same tone;
- shadow under the hair at the hairline, on the temples and back of the head;
- individual points of shadow on the back of the head, see above.

Numbers on head 3a, full face ([`blender_vs_game.py`](tools/blender_vs_game.py)):

| Picture | Cheeks: green to red | Cheeks: blue to red | Beard on the chin to the cheeks |
|---|---|---|---|
| Leaf to edit | 0,43 | 0,26 | 0,30 |
| Post-edited sheet | 0,47 | 0,23 | 0,24 |
| Game, 120 cm, sun in the face | 0,40 | 0,20 | 0,22 |
| Game, 120 cm, torch | 0,46 | 0,26 | 0,31 |

The shade of the cheeks of the sheet did not become closer to the frames of the game: the sun and the torch color the skin more than the cards differed. The edit gives another: the sheet and the game draw the same texels, and the difference between them now give only light, lens, glare and body.

Facial points on the tile from the editing did not move: 0,3 mm on the median against the former tile - detector noise. Measurement of "facial point from the concept": 3a 2,3 → 2,2 mm, the second person 1,6 → 1,6 mm; in the second person, the group of the jaw 3,3 → 4,4 mm – the detector otherwise puts the contour of the jaw on the brightened neck.

What the list still does not take from the game:

- **glare** —  Blender Skin roughness is one, 0,6, not a roughness map of the game;
- **light** — three soft springs and a camera with no perspective;
- **body** —  MPFB template instead of Gothic body, without cut.

The first measurement of the multiplier for the body took the skin in 3 cm under the cut. On the second face, there were some dark shades of the model, and the body came out overlit four times; it was unnoticed on 3a. Measurement is transferred to the entire neck and shoulders.

## Remaining work

- **Skin of the head in the sun** rectified in a single step — [analysis and staffing](../2026-11-npc-hair/skin-sun.md). Remained from the light of the engine: under the sun from above and behind the face in blue shadow. Dark spots on face in shadows painted by [mistake SSAO](../../engine/2026-11-13-ssao-behind-camera/README.md), corrected 2026-11-13.
- **Head slice at the neck** the neck is the step 6 [transference](shape.md#approach).
- **Beard and mustache less than the concept, lips visible.** This rule is "beard or bristles" and the density of strands, see. [steps 4 and 5](shape.md#4-and-5-steps-hair-and-beard-layer-between-head-and-full-model-2026-11-13). For similarities, this is now the most noticeable difference.
- ** 3a hero's head reassembled** step-by-step 2026-11-14: [frames and measures](../2026-11-npc-hair/skin-sun.md#head-of-3a-hero-with-accepted-skin).
- **White dots in the lip slit** on the checklist - teeth are visible between the lips. It was before the edit.
- **Squirrel in play.** Shadow of the eyelids on the eyeball - a task [eyeshader](../2026-11-hero-head/eye-shader.md); the checklist got it light.
- **Upper eyelid over iris - assessment.** The edge of the century is not visible there, the line goes along a curve through the squirrel on the sides; half-millimeter. Checked on one face: brown eyes, light skin. When the iris is not darker than the eyelid or the protein cannot be distinguished from the skin, the detector circuit remains.
- **Eye angles.** The concept has the outer corner covered by the fold of the century, we see the squirrel to the very corner. The ends of the chains of the eyelids are put according to the previous rule.
- **Skin color blurred against concept**, the scar on the cheek came only in relief. Color is taken from the tops of the full model, under the beard painted.
- **Relief under the hair and on the eyebrows** it doesn't go to the map: there's hair on the model.

## Log

- 2026-11-13 —  `npc-head-look` script turns off the overlay of the test bench: before that, the frames of the check were stretched in brightness. Face reshot by frame of the game, numbers - in [skin-note](../2026-11-npc-hair/skin-sun.md#recalculation-at-this-exhibition).
- 2026-11-13 — user notices loss of similarity: folds, eyes. Analysis of the reasons, step `relief`, eyelids and iris on the concept, relief in the map of normals, light of the concept in the reconciliation sheet. The second person reassembled; play-out.
- 2026-11-13 — [sun-skin](../2026-11-npc-hair/skin-sun.md) by the user's decision: the shade of the head is reduced to the body, the light of the concept is removed from the color map, the glare is weaker; the script also takes the sun to the face.
- 2026-11-13 — check in the game by the user's decision: `npc-head-look` script, shots at the torch and in the sun, control without relief in the map of normals. The relief gave sharp glare on the wrinkles - roughness now grows with the relief. Skin tone in the sun, glare of the cheeks and a cut at the neck were without relief.
- 2026-11-14 — user question why the head in the game does not look like a sheet: the engine draws the same head (with 120 cm face points in 0,8 mm from the sheet tile); the difference is given by a close-up lens, hard light without filling, the original map of the skin on the sheet, the scale for the beard and the body. Scenario `npc-head-sheet.bench`.
- 2026-11-14 — the similarity sheet draws a game skin map (user decision): `skin_sheet.png` step skin, neck and shoulders Blender in the game's body color. Both heads reassembled, game files matched bytely. Grid of points at torch - from the engine, in the map only individual points at the hairline.
- 2026-11-14 — grid of points at the torch is disassembled (user: "Yes, let's take it apart"): it draws the search for a barrier in the soft shadow of the lamp, [analysis](../../render-features/2026-11-14-lamp-stipple/README.md). No edits to the game made.
- 2026-11-14 — grid of points at torch corrected (user: "Can we fix?"): search for a shield in the lamp shadow reads the point itself, [editing](../../render-features/2026-11-14-lamp-stipple/README.md#editing-in-game). The back of the head in the tower matches the standard.
