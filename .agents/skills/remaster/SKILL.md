---
name: remaster
description: Remaster GothicAI buildings, districts, prop sets and materials from measurement through review and user approval.
---

# GothicAI remaster

## 1. Scope and method

Preserve the silhouette, proportions, main feature, palette and mood. Get approval before changing proportions or removing or replacing a defining feature. Base lighting, wear and effects on real materials. Check the [district rules](../../../docs/khorinis-art-bible.md#rules-of-the-quarters) and [past rejections](../../../docs/remaster-defaults.md).

- For roofs, boards, masonry or carving, [model the parts](../../../docs/remaster-pipeline.md#material-from-the-model) at measured scale. Bake wear from geometry. Leave directional light to the engine.
- For plaster or other surfaces whose layout should stay intact, follow [original texture editing](../../../docs/remaster-pipeline.md#editing-the-original-texture). Keep originals outside Git. Never send game frames to the generator.
- For props, use [object-design](../object-design/SKILL.md) for the design card and [blender-3d](../blender-3d/SKILL.md) for modeling.

## 2. Measure and document

`R` means [remaster.py](../../../scripts/content/remaster.py) and `B` means [building_set.py](../../../scripts/content/building_set.py). From the repo root use `uv run --no-project --with numpy --with pillow --with scipy python scripts/content/<script>.py`.

Read `asset.json` and `decisions.md` under `reports/content/remaster/<asset>/`. Use `R queue` for decisions, `R status ASSET` for progress. Create new assets with `R new ASSET --title TITLE --kind KIND`. Assign each shared texture to one asset and check every building type using it.

Measure geometry, UVs and placement. Compare [game views](../../../docs/remaster-pipeline.md#shooting) with native textures and nearby meshes to distinguish painted details from separate objects. Zoom in for shape. Measure colour at native resolution.

In `intent.md`, quantify the main feature. Write at least three numbered, symmetric yes/no questions under `Preservation checklist`. List `P1.`, `P2.` requirements under `Properties of our frame` and only approved changes under `Deviations`. Describe construction, materials and aging in `concept.md`.

## 3. Stages and user decisions

Follow the [stages and gates](../../../docs/remaster-pipeline.md#stages-and-gates). Run `R check ASSET --stage STAGE` before advancing. Quote the user verbatim with `R decide ASSET --gate GATE --verdict VERDICT --quote "…"`. Copy the printed status to the [queue](../../../docs/remaster-pipeline.md#rework-queue) and verify with `R queue --check docs/remaster-pipeline.md`. Add rejected choices to the defaults.

- **V1 · preserve.** For the first building of a type or district, get approval of the checklist.
- **RR1 → V2 · concept.** Generate 2–3 [concepts](templates/brief-concept.txt) in a fresh context. Review the best against the original. Show the user the comparison, findings and deviations. After approval, select the source with `R select ASSET --key concept --file FILE --reason REASON`. For shared materials use `--texture NAME` on import and `--key concept:NAME` per texture.
- **RR2 · textures.** [Edit the approved concept](templates/brief-edit.txt) in the same context. If details drift, return to that concept. Review the measured layout, select each source by texture name and build in staging (section 5) before RR3.
- **Texture Only.** When every layout is already correct, use `texture_only.py` and compare each texture in RR3. The checker still expects the omitted RR1 and RR2. Report the mismatch without fabricating approvals.

Import each PNG with `R import ASSET PNG --role ROLE --prompt-file FILE --start UTC --end UTC --thread ID`. For textures add `--texture NAME` and `--parent SOURCE`. Stop for a user decision if image models change. Import baked maps with `--tool SCRIPT --map normal=PNG --map roughness=PNG`. For original edits use exactly `--tool scripts/content/edit_texture.py` so the registry records the derivative.

## 4. Independent review

Use `R pair ASSET --id ID --stage STAGE --a REFERENCE --b CANDIDATE --subject SUBJECT` with `--mode reference` for RR1 and RR2. Pass `--private-a` when A contains original texture pixels. For RR3, capture both versions via `gq` with the same camera, lighting and FOV at gameplay distance and close up. Use `--mode blind` per view.

Give an independent [reviewer](../../../.claude/agents/remaster-reviewer.md) only the packet path. Run each blind order in a separate clean context. Recalibrate on the [known cases](../../../data/content/remaster/reviewer-calibration.json) when the reviewer model, prompt or image model changes. Run `R merge ASSET --id ID`. Flag disputed or unseen details. Use a new packet for repeats. After two rejections, explain the cause before retrying.

**V3 · ingame.** Show the user the pairs and verdicts. Record the decision for the version shown. Installation requires separate approval.

## 5. Build and delivery

Base `build.json` on a [working example](../../../reports/content/remaster/city-roofs/build.json). For source maps use `"maps": "source"`, `"axes": ""` and no crop. Run `B prepare ASSET`, inspect measurements, then `B build ASSET` and verify the registry. Compose shared materials into the staging set. After V3, run `R backup ASSET`, verify zero mismatches and run `R check ASSET --stage done`. Report missing checks even for enabled sets.

After explicit approval, use `B compose SET PART...` with a new name. Include all components to keep. Check `.convex-parts` for movable tables and cupboards, `.fracture` for destructibles, and any existing `.clod` against its GLB. Follow [asset-manifest](../asset-manifest/SKILL.md) before and after installation. Run `B enable SET` on the Mac only when `pgrep -x Gothic2Notr` confirms the game is stopped. Record the `enable` decision with `--set SET`. Leave Ryzen's default content untouched.
