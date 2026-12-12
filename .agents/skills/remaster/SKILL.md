---
name: remaster
description: Remaster GothicAI buildings, districts, prop sets and materials. Follow an asset from measurement through in-game comparison and recording the user decision.
---

# Remaster pipeline

Keep the silhouette, proportions, the main detail, palette and mood of the place. Change the proportions, remove or replace the main part with the consent of the user. Before the decision, write the idea in the "Proposed Derogations" and keep the original form. [Details and traces of life](../../../docs/world-detail-plan.md) you can add it in the spirit of the quarter. For water, fire, smoke, light, reflections and wear, focus on the reality and capabilities of the engine.

## Where to start

- For a new asset, start with a measurement. For existing `asset.json` and `decisions.md` read, check [stage and decision](../../../docs/remaster-pipeline.md#stages-and-gates). When requesting an evaluation, show the result of the comparison. The user's decision about the recorded version shown at the appropriate stage. After each `decide`, update the "Status" in the queue with a printed phrase (`test_queue_table_matches_the_gates`). Including in the work game requires a separate assignment.
- Check before work and show [previously rejected decisions](../../../docs/remaster-defaults.md). In the brief, enter specific signs and dimensions by which the result will be checked. Preserve the Prompts, Artifacts and Solutions.
- For materials from parts, see [model Blender](#material-from-parts---model). For the correct surface layout — [editing](#editing-of-the-original).

 `R` stands for `uv run --no-project --with numpy --with pillow --with scipy python scripts/content/remaster.py`, `B` stands for the same command `scripts/content/building_set.py`. Use the stage readiness check `R check <ассет> --stage <этап>`.

## 0. Asset and original

1. For the new Asset `R new <ассет> --title "…"` creates `reports/content/remaster/<ассет>/` with `asset.json`, `intent.md`, `concept.md`, `decisions.md`.
2. Measurement and frames of the original:
   - geometry – `world-textures.cpp --triangles` (`scripts/content-textures.sh`), census `building_survey.py`, sample measurement `harbour_hut.py`;
   - the cameras in `cameras.json` Asset (Eye and Target in the World), `R bench <ассет>` writes `scripts/content/<ассет>.bench`. Takes `capture-quality-pilot.sh` off Ryzen with `QUALITY_PILOT_TASK=gothic-ai/remaster-<ассет>`: `--prepare` once to build engine, `--scenario` after camera edits, `--capture original <каталог>`. Noon, ordinary FOV, NPC hidden, from afar and close to the main detail.
3. Watch the original footage for yourself. Footage from the game in `image_gen` does not go. The texture of the original can be submitted (user decision 2026-10-23): as a sample or picture for editing. This resource is a derivative, in the register it has an input `original texture <имя>`; original files are not stored in git.
4. Bleed texture and patterns:
   - see the originals through `uv run --no-project --with pillow python scripts/content/original_view.py <TEXTURE>… --out <scratch> --upscale`. For the form, you need the form ×4, for measuring color and contrast - native resolution. Miniatures 256 px lose details, the apptailer finishes the texture.
   - find the models next to the census of the meddlings (`reports/content/2026-10-world-meshes/`).
   - your model is built on top of the original mix as a substrate in Blender: you compare the dimensions, silhouette and position of the parts, and you do the grid and sweep yourself, you do not copy the tops ([boundary](../../../docs/own-content.md), user decision 2026-10-22).

   What is drawn in texture on the frame, and what is worth a separate model - do not guess from the frame. The large window of the port hut turned out to be a `NW_CITY_WINDOW_WOOD_OUT_01` model, and the texture carried a small dark opening.
5. Check whose textures are [turn-up](../../../docs/remaster-pipeline.md#rework-queue). The next asset is the first line of the queue where "the" Status "is not on"; `R queue` prints the status of all assets. Texture belongs to one asset. The common material (roof, beam) is its asset: its plan sheet lists all the places where it stands (the `reports/content/2026-10-harbour-house/census.csv` block census), and removes at least one place of each type of building.

## 1. Plan sheet (`intent.md`)

Fill in the HR and measurements. I'll be sure:
- the main detail with measurement - the proportion of the wall, height, number;
- original features in "design/limitation/both classes";
- stresses that cannot be "repaired";
- rules of the quarter with an explicit scope - by numbers from [chorinis](../../../docs/khorinis-art-bible.md#rules-of-the-quarters): rules of the building quarter and the rule of general materials1. The proposals of the performer check the staff of the asset before confirmation by the user;
- **save-list** three or more separate symmetrical questions for a blind couple, without template omissions;
- "Derogations: no".

Take numbers from the measurement and frame, not by eye.

`R check <ассет> --stage intent`. **V1:** at the first building of a new type or quarter, show the user the save list. Write down his actual answer through `R decide <ассет> --gate preserve --verdict approved|changes|rejected --quote "…"`.

## 2. Concept (`concept.md`)

Design, materials and how they age, what is three-dimensional and what is drawn, layout of textures by measurement, references to the plan sheet and [city-biblioth](../../../docs/khorinis-art-bible.md). Middle colors are the original's goals, they're limiters.

## 3. Concept

1. Briefing [templates/brief-concept.txt](templates/brief-concept.txt). The task and all restrictions in the first message.  `[FORM — keep exactly]` block is taken from the design sheet, with numbers. `[AVOID]` — defaults from the list relating to this building. 2–3 single-briff.
   For general material, give one picture per texture. Keep its proportions in the center of the gray canvas and set the average sRGB by the number. On a sheet of several textures, the local form is lost.
2. Pass the finished brief to the image generation tool in fresh context. Keep the exact prompt and paths to options.
3. Every PNG is brought in: `R import <ассет> <png> --role concept --prompt-file … --start … --end … --thread …`. If `import` warns that the image models are mixed, stop and decide with the user.
4. You pick the best one, then **RR1**:
   - `R sheet` — frame-sheet;
   - `R pair <ассет> --id r1-… --stage concept --mode reference --a <лист оригинала> --b <концепт> --subject "…" [--measurements m.json]`;
   - in the general material, the standard is a preview of the original textures in the layout of the concept (assemble the sheet yourself, outside git) with `--a-label "превью оригинальных текстур" --private-a`: this is how rows and details of one square are considered, and the preview does not fall into the preview git;
   - reviewer on `order-1` (section "Reviewer" below);
   - `R merge <ассет> --id r1-…`.
5. `REJECT` — rule brief: the item that violated all options, formulate in number and make defaults. Then a new challenge.
6. `PASS` — show the user the concept with the table of the reviewer and the "field Retreats".
7. **V2:** `R decide <ассет> --gate concept --verdict approved|changes|rejected --quote "<слова пользователя>"`.
8. `R select <ассет> --key concept --file <ns>/<png> --reason "…"`.

### Material from parts - model

For slate, shingle, boards, timber, stone and carving follow [model-driven](../../../docs/remaster-pipeline.md#material-from-the-model). Concept - Blender bar by measurement, square in simple colors and view from the street to the layout 3 × 3. `image_gen` it only gives a small texture of one surface. The thickness and size of the historical samples.

Wear the masks of geometry. Check the brightness distribution and moss fraction with the original. For normals, check separately the volume of parts and fine relief, compare the median of the slope with the received material of the same kind. On dry roughness higher 0,8. In color you can bake undirected shading, dirt and moss. Directed light gives the engine. Watch the `material_preview.py` preview from the street, then check the volume in the game in the shadows and in the oblique light.

Imports — `R import … --tool scripts/content/shingle_bake.py --parent "<поверхности>" --map normal=<png> --map roughness=<png>`.  `build.json` has `"axes": ""` and `"maps": "source"` textures, and the wide texture has more `"size": 2048`.

## 4. Textures

1. `R check <ассет> --stage textures`.
2. The edits are in the same thread [templates/brief-edit.txt](templates/brief-edit.txt). Repeat the block in each edit `[KEEP FROM THE CONCEPT]`. layout (U/V in cm, positions of the main part in the fractions of a square) - from the measurement.
3. At the first drift, the next edit is made from the accepted concept, not from the last edit. Editing the concept gives the same drift: scaly noise, bark, white crotch, excess saturation. After two rejections on edits, show the analysis of the cause and start from the brief in the fresh thread.
4. Every one of us PNG — `R import … --role texture --texture NW_….TGA --parent <ns>/<концепт>.png`.
5. Take it yourself. Then assemble a model of the wall by measurement: fields of the desired width, visible part of UV, floor line. Compare with the original in pairs via `R pair --stage textures` and run the reviewer (**RR2**).
6. Choice — `R select <ассет> --key NW_….TGA --file … --reason …`.

### Editing of the original

Surfaces without layout of parts (plaster, bute, lime) can be made by editing the original texture ([path](../../../docs/remaster-pipeline.md#editing-the-original-texture)):
1. Put the original PNG in an empty scout directory and call it the input image in the brief. Brief: same layout and dirt, clearer texture.
2. Skip the result through `scripts/content/edit_texture.py EDIT ORIGINAL OUT --period W H --tilt T`. Color and shade script takes from the original, the detail from the edit. Take the slope according to the accepted materials: plaster and timber 8°, boot 11°.
3. Import: `R import … --role texture --map normal=… --map roughness=…`. Register entrance `original texture <имя>`.

Asset where all textures are correct (**Texture Only**): `scripts/content/texture_only.py prepare <текстуры> --originals <вид original_view.py> --out <пустой каталог>` writes inputs and briefs, `assemble` collects edits back, `edit_texture.py … --relief-size .025 --relief-blur .01`. The concept is the original itself, decides R3 texturally. Example — `harbour-quay`.

## 5. Processing

`build.json` jack-up:

```json
{"set": "hut-4", "base": "original", "registry": "data/content/remaster/<ассет>.jsonl",
 "textures": {"NW_….TGA": {"axes": "uv", "colour": {"mode": "target"}},
              "NW_….TGA": {"axes": "u", "colour": {"mode": "match", "to": "NW_….TGA", "exclude_uv": [u0, v0, u1, v1]}}},
 "guard": {"luminance_ratio": [0.75, 1.25], "clipped_max": 0.01}}
```

Procedure:
- `B prepare <ассет>` — look at the report;
- `B build <ассет>` — cards, `content-staging/<set>` set, registry, albedo sheet;
- `python3 scripts/content/registry.py check data/content/remaster/<ассет>.jsonl --content-root ~/.local/share/gothic-ai/content-staging/<ассет>-sources --source-root ~/.local/share/gothic-ai/content-sources`.

Leave the checkpoint in the report and do not push. If the measurement differs from the visual assessment, show the user the number and the corresponding section of the frame.

Base - `original`: in the set of the asset only its textures. To shoot, connect it to the sets of common materials that are on the building: `B compose <набор> <часть>…`, for example `B compose hut-4-city roofs-1 timber-1 hut-4`.

## 6. In game

1. Take down `original` and set with one script via `gq`: `QUALITY_PILOT_TASK=gothic-ai/remaster-<ассет> scripts/content/capture-quality-pilot.sh --capture original|<набор> <каталог>`, script — `scripts/content/<ассет>.bench`.
2. For every angle — `R pair <ассет> --id r3-<ракурс> --stage ingame --mode blind --a <оригинал> --b <наш> --subject "…"`.
3. Reviewer of `order-1` and `order-2` separately, then `R merge`.
4. `DISPUTED` and `REJECT` sort it out for yourself. Repeat the reviewer with a new package, do not argue with him.

## 7. Verdict

1. The user - pairs of the original | ours with the table of the reviewer: what has passed, what is controversial, what is not verified.
2. **V3:** `R decide <ассет> --gate ingame …`. Each user comment is a line in `docs/remaster-defaults.md`.
3. `R backup <ассет>` — rsync  dev-ubuntu and reconciliation SHA.
4. `R check <ассет> --stage done`.
5. Asset report — `reports/content/remaster/<ассет>/README.md`.
6. Including in work content – only by the word of the user (`--gate enable`). Procedure:
   - `B compose working-<n> <наборы ассетов и предметов>` — new number, old set not affected;
   - `scripts/convex-parts.sh content ~/.local/share/gothic-ai/content-staging/working-<n>` — composite collision of their desks and cabinets (`.convex-parts` near GLB, gate `furniture_parts`). Without her, `enable` is failing;
   - `scripts/fracture.sh content ~/.local/share/gothic-ai/content-staging/working-<n>` — shards of their barrels, boxes and fences from `destructible-vobs.csv` (`.fracture` near the GLB). Without them, the object does not break and `enable` fails;
   - `B enable working-<n>` — copy in `~/.local/share/gothic-ai/content`, the composition is written in `enabled.json`.

   When submitting and changing the working version, use [asset-manifest](../asset-manifest/SKILL.md). Before `enable` check `pgrep -x Gothic2Notr` (without `-x` are other people's commands with this word): the game should not go. Do not fill in the default Ryzen directory: without `OPENGOTHIC_CONTENT`, it will be taken by benches and e2e of other sessions.

## Reviewer

- Run an independent reviewer with access to images in pure context [protocol remaster-reviewer](../../../.claude/agents/remaster-reviewer.md).
- Transmit only the path to the package: no correspondence, no what frame is ours, no expectations.
-  `high`: the reviewer is better at framing and measuring.
- Blind pairs – both orders, each in a separate launch.
- After changing the reviewer’s model, picture model or reviewer’s prompt, recalibrate: `data/content/remaster/reviewer-calibration.json`, report in `reports/content/remaster/calibration/`.
