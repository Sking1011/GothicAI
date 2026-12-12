# Head assembly by one team

2026-11-12. Stage 5 [pipeline NPC](../../../docs/npc-pipeline.md#5-assembling-by-one-team). The user asked when the head with the body will be automatically obtained from the photo, and chose to start with the assembly of the head with one team.

## Goal

Entrance – folder of the concept: a sheet with views from the front and side, the same sheet "bald" and short `npc.json`. Output:
- head in content catalog;
- line `characters.json`;
- strand;
- convert sheet with concept on one camera;
- marriage-standard `measures.json`.

It's one team doing it. Failure of the step stops the assembly and calls the step with the cause. Re-start misses the finished steps if their inputs have not changed.

Acceptance in three circles:
- **And. Repeat 3a.** Team collects 3a head from her folder. Manual circle files are still allowed (`params-3a.json`, `picks-3a.json`). The measurements should coincide with the adopted head: contour, folds, distance to the model, color on the sheet.
- **B. 3a fileless.** Frame parameters, profile points and ears are set themselves. Measurements are no worse than circle A within noise: the contours match no lower on 0,01, the profile contour no further on 0,5 mm. The checklist is seen by the user.
- **V. Second person.** New concept via `image_gen`, generation of dense model on `dev-ubuntu` (one window of the video card, it is allowed by the user), head in the game. The user judges by the sheet and the clip. Marriage list by steps decides what to do next.

## Chain now

The 0 steps and hairs were run one at a time, about thirty commands ([stage 0](README.md#commands), notes [strand](../2026-11-npc-hair/groom.md#commands), [beard](../2026-11-npc-hair/beard.md#commands), [skin](../2026-11-npc-hair/skin.md#commands), [eyebrow](../2026-11-npc-hair/brows.md#commands)).

| Step | Scripts | What is given by hand or only for 3a |
|---|---|---|
| Concept frames | `cutout.py`, `skull_check.py` | squares of trimming - numbers in the team |
| Dense models | `run-mesh3d.sh` (Pixal3D) | video card window – permission mark for each launch |
| The workpiece MPFB | `fit_head.py` | `params-3a.json`: gender, age, 27 of shapes, eyes in concept pixels, pruning centers |
| Stretching | `reg_export`, `concept_frame`, `place_ref`, `face_points`, `lm_pick`, `eye_lines`, `auto_targets`, `reg_solve`, `head_relief`, `head_outline`, `reg_apply`, `subsurf`, `blink_build` | `picks-3a.json`: ears and middle line of profile with hands |
| The full model | `place_ref`, `place_face`, `tone_ref` | — |
| Skin | `dump_uv`, `beard_layer`, `bake_ref`, `skin_material`, `brow_paint` | scalp-colored 3a |
| Hair | `hair_layer`, `groom`, `beard` | hairstyle one, combed in the tail; growth line and beard edge - by color of the skin map |
| Unloading | `export_test_head.py`, `groom_export.py` | hero only: Writes `hero/head.glb` and rubs it down `characters.json` |
| Bridging | `render_skin`, `likeness` | — |

## What to do, besides the squashing

- **Parameters of the frame without hands.** Eyes and interpupil distance - at the detector points in the front view; eye in profile - in silhouette and eye height in front; centers of pruning - on the frame of the head on the sheet. Gender and age `npc.json`. No need for the shape: the shape is a stretch.
- **Handless profile points.** The tip of the nose, the base of the nose, the nosebrow and the eyebrow lie on the silhouette of the profile, they can be found by its curves. Ear detector's not coming. First compare the stretch without ear points with the previous one, then decide.
- **Hair and beard – according to the difference between bald and full models, not by color.** This is the finding of the 0 stage: 3a thresholds will not fit black, blonde and gray hair.
- **Unloading of any NPC:** copy name, folder, add to the `characters.json`.
- **Hairstyle.** `groom.py` he can do one hairstyle, the tail. For the other person, it's gonna be the main marriage before the hairstyle library; the concept with a tail or short hair will show where the limit is.

## How it's going to work

`scripts/content/npc/build_head.py <папка концепта> --content <каталог> [--work <папка>]`. Steps – List with clear inputs and outputs. Each writes a label in his/her working directory with a fingerprint of inputs, arguments and script text; coinciding - step is missed. Generation of a dense model is taken from the cache on the imprint of species; if there is no cache, the team stops and asks for a window tag (`--gpu-authorization`).

 [`build_head.py`](../../../scripts/content/npc/build_head.py) — 21 step, `--list` prints them, `--from <шаг>` and `--only <шаг>` restart. Handless frame - [`auto_params.py`](../../../scripts/content/npc/auto_params.py), measurements — [`head_measures.py`](../../../scripts/content/npc/head_measures.py). Without `picks`, the goals of stretching are eyelids and mouth (`auto_targets.py --no-hand`) and the edge of the ears (`ear_points.py`). Without `mesh`, dense models are taken from the `work/build/_mesh` cache by the species fingerprint or generated: `--gpu-authorization <метка>` runs `run-mesh3d.sh` twice (full and bald) and takes `raw.npz` from the view `dev-ubuntu`. A sheet of any width is supplemented with a background of up to two squares.

Handless concept frame:
- eyes and scale - the pupils of the detector in front view, the average of full and bald leaves;
- eye in profile - at the height of the eyes in front; depth – so that the pattern’s face line from 5 mm under the eye to 10 mm above it lies on the line of the bald concept. The detector on the profile of the eyes does not find: a miss about 25 px. You can not combine the entire silhouette: the back of the template on 2 cm is longer;
- center of the dense model - the middle of the frame of the species that the generator saw. She's more specific `place_ref.py`.

## Circles A and B: head 3a

![Concept; hand-file circle; circle B without them; A and B are superimposed](build-3a-ab.jpg)

Mac, M1 Pro. Assembly from scratch - 14 minutes: skin - 4–7 minutes, strands - 2–3, sheet in Cycles — 1,5. Re-start without edits - seconds.

| Merca | Head accepted | Ah, hand files | B, without them |
|---|---|---|---|
| Skin from bald model, median / 95 %, mm | 0,163 / 1,11 | 0,16 / 1,12 | 0,16 / 0,96 |
| Skin's twisted triangles | 66 | 78 | 48 |
| Face points from concept on sheet, median, mm | — | 2,4 | 1,5 |
| eyes/eye | — | 0,5–0,8 / 0,6–0,9 | 0,3–0,7 / 0,5–1,7 |
| lips/nose/jaw | — | 3,2–4,3 / 2,9 / 6,5 | 2,6–2,9 / 1,4 / 8,6 |

What do you see:
- **And repeats the accepted head.** Render with strands from the former can not be distinguished by eye. The neck section in the game is shifted by 0,8 mm.  18 reference points instead of 14: the middle profile line from a hand file, it was not in the received circle.
- **B's not worse than A'.** The detector gave the interpupil distance 2 % less than the manual, so the head is 2 % larger. The eye in the profile became 5,8 mm closer to the face, because the pattern without matched shapes below the eyebrow. I chose that stretch.
- Jaw B further from the concept (8,6 mm): without hand dots of ears and selected shapes of the lower face wider. It's not much on the sheet.
- The eyebrows on our render are darker and denser than the concept in both circles - so it was for the accepted head.

## Circle B: Second person (2026-11-12)

User allowed the video card window. Face, without support on the picture: port worker of fifty years. Dark hair with gray hair gathered in a short tail, full short beard with gray hair on the chin, nose broken. Tail left intentionally: another hairstyle `groom.py` does not know. New for the collector here hair color, beard, age and shape of the face.

Concept – two runs of `image_gen`, the prompts and sheets lie outside git, in the `~/.local/share/gothic-ai/remaster/npc-face2/`:
- the first leaf came out tight: the hair and tip of the tail touched the edges. In the second, the field around the head was added to the prompt;
- bald sheet - editing the second. The stock under the hair 15,6 / 12,5 / 36 mm (y 3a 21 / 11 / 34). Face retained.

Assembling - one team with `--gpu-authorization`. Generation of two dense models took 8 minutes: two windows of the graphics card, `dev-ubuntu` services returned themselves. All assembly - 28 minutes, first attempt at baking skin - 25 minutes (Mac was busy), second — 8.

![Second person: concept, full generator model, our head](build-face2.jpg)

| Merca | 3a, circle | Second person |
|---|---|---|
| Skin from bald model, median / 95 %, mm | 0,16 / 0,96 | 0,17 / 1,16 |
| Skin's twisted triangles | 48 | 89 |
| Face points from concept, median, mm | 1,5 | 2,3 |
| eyebrows/lips/jaw, mm | 0,5–1,7 / 2,6–2,9 / 8,6 | 1,9–2,7 / 2,6–4,4 / 11,5 |

What's on the steps. Face shape, nose and beard are recognized; colour.

| Step | Marriage | Reason | What heals |
|---|---|---|---|
| The assembler | Falling on unloading: the second person had his own age and weight | Unloading puts the head on the body of the MPFB sampler and checks it below the neck | Corrected: body always probe, `npc.json` with other body deflects immediately. Body options - stage 1 |
| The assembler | The generator saw the appearance of 887 px, the scale of the model was sewn under the 3a | — | Corrected: scale - by species size |
| Hair | Red instead of dark with gray; beard is gray | The color scale of strands is sewn under 3a in `groom_export.py` and `groom_render.py` | Corrected: the color of each strand and scale - from the concept (section below) |
| Eyes | Blue instead of brown | One Eye Card for All, `eye_dark.png` | Corrected: iris repainted in concept color |
| Skin | Dark spots on the forehead, eyes and nose | The full model stood at 15 mm above the head: [picker-up](shape.md#the-assembler-error-a-shifted-model) | Fixed: `reg` and `full` steps don't take a model from a past launch |
| Skin | Dark streak from temple to cheek | The color of the hair was model |  3 stage: hair from the skin - according to the difference between bald and full models |
| Stretching | In the face, the head below the eyes is already a concept on 15–22 mm: small ears, narrow jaw | Weights of stretches are matched to 3a, ears without hand dots nothing holds | Corrected: [all bald head - data, ears on automatic points](shape.md#step-2-stretching-all-over-bald-head-made-2026-11-12) |
| Tail | Three "sausages, one"and a half times longer than the concept | The tail frame with 3a numbers took half the tail and the shirt behind it | Corrected: [the tail is shaped and cut on the cord](shape.md#4-and-5-steps-hair-and-beard-layer-between-head-and-full-model-2026-11-13) |
| Hair | Hairstyle thinner than the concept at 3–10 mm, flat | The full model stood by her head; strands grew from any edge of the mask | Corrected: [layer between the head and the full model, strands fill it](shape.md#4-and-5-steps-hair-and-beard-layer-between-head-and-full-model-2026-11-13) |
| beard | Rare, cheek bristles | The beard’s retreats were overstated by the shift of the model, the "beard or bristles" was solved by one thickness | Corrected: [layer above the skin and the density of the coating](shape.md#4-and-5-steps-hair-and-beard-layer-between-head-and-full-model-2026-11-13); the front of the lips loses the volume of the generator itself |
| Jaw | Wide concept (11,5 mm at detector points) | Without ear points and shapes, the lower face is held only by the surface | Corrected by 2 and 3 steps: 3,5 mm |
| Form | Head in profile at 2 mm smaller than the bald concept, lower chin higher at 4 mm, lower lip at 2–5 mm behind | The scene cut off the subject and back of the head; the face of a large mesh of the skull is cut under the model; generator smoothed out chin and lip | Corrected: [staging by whole species and passing along the contour of the concept](shape.md#step-3-head-on-the-contour-of-the-concept-2026-11-13) |
| Face | Smoothed nasolabial and interbrow folds, eyebrows; the eyes are open to 5,3 mm instead of 6,6; iris 12,4 mm instead 10,4 | The stretch covers the folds already on the edges; the eyelids were placed on the difference of two readings of the detector; squirrel | Corrected: [relief of the model in the tops and map of normals, eyelids and iris on the concept](likeness.md) |

### Hair, beard and eye color from the concept

New `colour` (`concept_colours.py`) build step stands after beard. It takes the color off the concept sheet and spreads it out in strands, rather than setting a single scale on all of them.

- **Where the hair is.** On the face – where the full sheet is different from the bald and the pixel is similar to hair. Bald profile is another generation and does not fall on the full, so on the profile the hair is recognized only by appearance. "Similar" - the voice of the 15 of the nearest pixels of the fac in brightness, chromaticity and texture. The edge of the mask is cut off on 4 px: the color is blurred on 2,5 px, and the skin is sitting in the last pixels of the hair.
- **The color of the strand.** Three points of strands are projected onto the fac and profile. Faz sees what he's looking at, profile - side and back of head. The dot next to the hair, but on the skin, takes the nearest pixel of the hair within 4 mm: the edge of the hairstyle lies a few millimeters inside the edge of the concept. Color smoothed in neighbourhoods in 6 mm. Short hairs at the edge and bristles lie on the skin according to the plan, so they do not have their sample: they take the color of the nearest hair or beard. So does a strand whose color is similar to the skin of this concept: such a test touched the ear or neck.
- **Scale.** The rows are ranked by brightness. The strand rank is her place on the scale, plus a little bit of the same strand scattering. The scale is the colors of these ranks. Hair and beard share the same scale, so the gray temples and chin remain in their places.
- **Brightness.** The look of the concept is the hair color multiplied by the light and shadow of the hair above it, and the render and game illuminate the strands once again. Strengthening 1,2 chosen so that the renderer Cycles the second person coincided with the concept of the brightness of the hair of the head 1,0 renderer 0,91 the brightness of the concept, with 1,6 — 1,16. The adopted head 3a 1,5 times lighter than its concept: its scale was selected by eye.
- **Pigment for Cycles.**  Cycles hair is lighter than its pigment: light is scattered inside. Brightness is translated by fitting on two manual scales 3a. The shade does not touch: fitting through the channels carried 3a gold to gray, and the edges of the beard came out golden.
- **Iris.** The center and ring of the iris are taken at the points of the 468–477 detector on the full and bald face. Color - median of the middle ring under the upper eyelid, without glare. The iris of the eye card is repainted in this color, the pattern pattern remains bright.  3a has gray (70, 69, 66), the second person has brown (56, 40, 28).

![Concept, former color, color from the concept](build-face2-colour.jpg)

What is tested - second-person render vs. concept on one camera (`sheet/likeness.jpg`) and summary `colour/colour.jpg`: concept, strands in new colors, scale, iris. After assembly, the brightness of the head hair on the render is 0,96 from the concept (it was 1,07, but red). Reassembly from the step of color took 12 minutes: skin and head are missed by prints, strands for the game - 8 minutes.

## Outstanding work

- **Bald leaf** doing `image_gen` before assembly, outside the team.
- **Baking skin is long** on the shoulder model: the model is not cut to the head before searching for the nearest points.
- **Unloading is just `PC_HERO`.** `export_test_head.py` writes `hero/head.glb` and materials `OWN_HERO_HEAD_*`.
- **Hairstyle one, tail.** The other person's gonna have her as the main marriage until the hairstyle library.
- **Hair growth line and beard edge - by color of the skin map.** The volume of hair and beard is already taken between the head and the full model ([steps 4 and 5](shape.md#4-and-5-steps-hair-and-beard-layer-between-head-and-full-model-2026-11-13)), and where at the edge of the thin hair grows, decide the thresholds of color 3a in `groom.py` and relative color in `beard.py`.
- **Slice at the neck is visible, beard less than the concept** — [second-person check-up](likeness.md#in-game-2026-11-13). Skin of the head in the sun corrected: [analysis](../2026-11-npc-hair/skin-sun.md).
- **Neck** — step 6 [note-book](shape.md#approach). The outline of the bald head already lies on the concept ([step 3](shape.md#step-3-head-on-the-contour-of-the-concept-2026-11-13)).
- **Hairstyle shape – with a model, not with a concept.** The generator has hair wider on the sides and a square on the back than on the concept; hair contour - in 2,1–2,4 mm from the concept.
- **Model hair in skin color** — dark band from temple to cheek: stage 3.
- ** 3a head reassembled 2026-11-14** the current collector and [shown](../2026-11-npc-hair/skin-sun.md#head-of-3a-hero-with-accepted-skin): hair is darker and grayer than the concept, eyes gray-blue instead of blue, beard lighter and less common. Waiting for user evaluations; previous assembly retained by a copy.
- **Second launch of the assembler on 3a** calculated the steps `material`, `export` and `strands` at constant inputs; the final files matched byte. Third launch finds all 21 step relevant in second. The cause of the extra passage is not cleared.
- Large file fingerprint (more than 4 MB) – size and time, not content. Restarting the step therefore restarts everything after it, even if the file came out the same way.

## Log

- 2026-11-12 — plan; A and B circles on the head 3a passed.
- 2026-11-12 — circle B: Second person assembled by one team, with model generation, in 28 minutes. The shape is recognized, the color of hair, eyes and skin is not: the hair scale and eye map are sewn under the skin 3a. The assembler now generates the models (`--gpu-authorization`), takes a sheet of any width and holds the sampler's body.
- 2026-11-12 — color from the concept: step `colour` (`concept_colours.py`). The color of each strand is removed from the face and profile, the scale is built on these colors, the iris is repainted in the color of the concept. The second person has dark hair with gray hair, gray hair on the chin, brown eyes. `groom_export.py` and `groom_render.py` accept the scale (`--ramp`).

- 2026-11-12 — [shift](shape.md): in the second face, the shape is measured. Found an error of the assembler: the re-start of the step put on the concept model of the previous launch, and the hair, beard and skin color fell on 15 mm above the head. Fixed, model trimming box extended back, second face reassembled; form-measuring `shape_report.py`.
- 2026-11-12 — step 2 transfer shape: stretch pulls to the bald model the entire scalp, the tissue is separated by color, the ears are placed at the points of the edge that finds `ear_points.py`; haircut fallow. Width of the second face in face - in 0–2,4 mm to the side of the model at all altitudes.
- 2026-11-13 —  4 and 5 shape transfer steps: the full model is placed on the head over the face and the outline of the hair (`place_face.py`), the hair and beard - the layer between the head and the full model (`hair_layer.py`, `beard_layer.py`), the tail is in shape, the strands fill the layer. Second-person contour with hair – average 2,2–2,3 mm from concept instead of 4,6–6,9. The collector received the step `shape` - sheet and shape measurements.
- 2026-11-13 —  3 step of form transfer: both models are put on the concept along the contours of whole species (`place_ref.py`, `place_face.py`), the new step `outline` (`head_outline.py`) puts the facets on the model and the contour of the head on the contour of the concept. Steps 20. The outline of the bald head is 0,45–0,6 mm from the concept instead of the 1,3–1,7; second-person reassembly from `outline` — 44 minute step on loaded Mac, of which 24 is skin baking.
- 2026-11-13 — [creases and eyes](likeness.md):  `relief` (`head_relief.py`) moves the bald model to the tops, the rest goes to the map of normals; eyelids are placed on lines read from the concept (`eye_lines.py`), iris - according to its size; the reference sheet is removed in the light of the concept. Steps 21.
- 2026-11-13 — [second-person](likeness.md#in-game-2026-11-13): stand-up `npc-head-look`; relief in the map of normal gave glare on wrinkles, the roughness of the skin now grows with relief (`skin_material.py`).
- 2026-11-14 — the reconciliation sheet draws [play-card](likeness.md#leaf-draws-games-skin-map): step `material` writes `skin_sheet.png`, step `sheet` takes it. The content of both heads after the reassembly coincided bytely.

## Commands

```
PY=~/.local/share/gothic-ai/mpfb/venv/bin/python
$PY scripts/content/npc/build_head.py <папка концепта с npc.json> [--content <каталог контента>]
$PY scripts/content/npc/build_head.py <папка> --list          # stepping-step
$PY scripts/content/npc/build_head.py <папка> --from skin     # step by step, the rest by print
$PY scripts/content/npc/shape_report.py <рабочая папка сборки>  # step-by-step: shape/shape.jpg, shape.json; the last step of the assembly does it itself
```

Folders of circles outside git: `~/.local/share/gothic-ai/content-sources/npc/hero-3a{,-auto}/npc.json`, work — `~/.local/share/gothic-ai/mpfb/work/build/`.
- 2026-11-14 —  3a head reassembled completely: all steps to the reporting – in 24 minutes on a busy Mac.  `measures` and `shape` steps fell on the head with a manual `params`: read `params.json` from the work folder, where it only puts it `auto_params.py`. Now the collector is giving them the file clearly (`--params`).
