---
name: blender-3d
description: Create and verify GothicAI prop models in Blender from a concept. Cover geometry, UVs, materials, GLB export and in-game comparison.
---

# 3D-modelling Blender

For the new model, you need a design card and a selected concept for the [object-design](../object-design/SKILL.md). Exceptions for 3D generators are listed in the [AGENTS.md](../../../AGENTS.md). Old TRELLIS and Tripo results don't use as a basis.

## Wherever there is

- Plan and decisions - `docs/own-content.md`, stage 2.
- Objects - `data/content/mesh3d-pilot.json`: bbox in glTF meters, anchor point, triangle budget, zones `{key, group, role}`. The original numbers measure `scripts/content/mesh3d/measure_targets.py`.
- [ Blender scripts and examples](../../../scripts/content/mesh3d/blender/README.md) lie down `scripts/content/mesh3d/blender/`. Reuse `parts.py` parts, `bake_atlas.py` and `pack_prop.py` baking and packaging, comparison with concept `compare.py`.
- Blender — version everywhere, **5.2 LTS**.  Mac (`/Applications/Blender.app/Contents/MacOS/Blender`) – short scripts and fast renders. Heavy packets – only on Ryzen (`~/gothic-ai/mesh3d/blender`, 5.2.2, puts `scripts/content/mesh3d/blender/install.sh`) via `run-ryzen.sh` and `gq batch`. We put the new version on both machines at once.

## The path of the subject

1. **Measurement.** Compare the number of parts and proportions with the original. In Blender, its mesh is only allowed as [substrate](../../../docs/own-content.md) to check the dimensions, silhouette and location of parts. Make it translucent, exclude from selection and render. Grid and UV build independently, without copying, trimming and editing the original vertices. Remove the substrate until `.blend` is saved and exported.
2. **Concept.** If he's not there yet, follow [step 7 in object-design](../object-design/SKILL.md#design-and-verification). For modeling, use the agreed views of one object.
3. **Drawing.** The parts and their number read from the concept itself. Silhouette remove numbers from alpha species: profile of the barrel, the outline of the box. Scale - by bbox target. If the concept and the goal are in conflict, the goal wins.
4. **Partial model.** Rivet, hoop, board, leg, nail - separate parts, each has its own slot of material by the key zone. You need handmade, not slicked shape: a small spread of width and inclination of the boards, chamfer on the edges, gaps between parts. Triangle budget - as a goal.
5. **Textures.** First, the tiles of the 1 stage are zoned: UV in meters, fiber along the long side of the part, each board has its own tile board and its own shift.  `bake_atlas.py` then bakes them into its atlas of the subject: detail tone, dark slits, erased edges, AO, wet bottom. Color zone - by design card, measurement of the original - limiter (`object-design`, "Numbers"): readability gives contrast, not brightness. Tiles set output from its common wood, iron and dirt, not take the pilot by default. Tiles of boards for the model on boards: boards for the entire width of the tiles with even columns, crosslinking only along the fiber (`axes: v`), the tone of the columns is aligned (`equalize`), otherwise the model boards catch the strips. The bootloader only reads `POSITION`, `NORMAL` and `TEXCOORD_0`, so the color of the tops and the built-in pictures do not work; atlas - a separate key to `materials.json`.
6. **Verification:** render from the same perspective as the concept, next to the concept;  `own-mesh-*.bench` booth on Ryzen next to the original, at normal distance: whether the subject is in the scene (`object-design`, step 8).

## Rules Blender

- **Build data, not operators.** Use `bmesh`, `bpy.data`, numpy through `foreach_get`/`foreach_set`.  `bpy.ops` operators are context-dependent and break down in `-b` mode. If there is no operator — `with bpy.context.temp_override(...)`. After `bmesh` — `to_mesh`, `mesh.validate()`, `mesh.update()`.
- **The real scale from the start.** Apply transformations to size-dependent modifiers (Bevel, Solidify, Weld) and before export. The beginning of coordinates - as in the goal.
- **Look at the results after each significant step.**  512–768 px: 3/4, front, top, plus frame (copy with modifier Wireframe). Workbench — fast GPU. Open PNG and compare it to the concept and purpose.
- **Pre-export checks:**
  - triangles in budget, bbox equals the goal;
  - 0 open and non-manifold ribs where they should not be;
  - normal outwards: `inside_out_parts` in `metrics.json` equals 0. The engine cuts off the inverse edges, and the inverted part disappears; the fireplace cap in the game became a flat plate. Ready GLB checks out `volume_check.py`. Part with a degenerate face (zero-length edge, zero-deep row) is bypassed manually (`new_part(wound=True)`), each face - from the center of the part: the calculation of normals on it is wrong;
  - UV- 10 cm chess is flat, and the fiber goes along the long side of the detail.
- **Construction.** Before shooting, check the supports, mounts and operation of moving parts. On the frames side and in three quarters should read depth, gaps and access to the pen. Check the wear and tear. Rain streams (`streaks`, `wet_*`, `algae`) are appropriate on the outside, soot above the furnace and soot at the bottom of the boilers (`soot_under`) are appropriate on the inside. For moving parts, compare the beginning, intermediate position and end of the stroke, check the axis of rotation and intersection.
- **Flat detail on the plane** (curl, lining, strip on the wall) - `P.board` with its axes: axis of length, axis in plane, normal plane. `bar()` from `hearth_parts` holds the width horizontally and puts on the edge any segment lying across - cast curls of the plate came out with wire hooks.
- **Normal.** `mesh.shade_smooth()` and `mesh.set_sharp_from_angle(angle=math.radians(30))`; `use_auto_smooth` not anymore (4.1). glTF he splits his own sharp ribs.
- **Output — glTF:**
  - meters, +Y up; the loader itself translates into centimeters of Gothic and reflects X;
  -  = key `materials.json`;
  - sound and Physics Group – `mat["group"]` (`WOOD`, `METAL`, ...) `export_extras=True`.
- **Exports:** `bpy.ops.export_scene.gltf(export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_extras=True)`, later glTF Validator.
- **Storage.** Scripts - in git. Results out git: `~/.local/share/gothic-ai/content-staging/…`. In the registry - SHA-256 and parameters.

## Fabric

Bed experience `city-furniture`, 2026-11-03 ([research](../../../reports/content/remaster/city-furniture/mattress-fabric.md)):
- **Folds -- from simulation.** Cover and curtains are laid with a Blender fabric without a window: `blender/coverlet_sim.py`,
  `blender/curtain_sim.py`; lock shape key. Small folds of the full mesh are baked in normal and AO lung
  netting. The code folds (sinuses, even uneven) the user did not "accept: too perfect".
- **Stuffed - shape, not canvas.** Straw bag - clumpy form (`canopy.mattress(lumps=…)`). Free
  the silk on it gave "unbelievable mints".
- **What you see in the game.** At normal distance, the screen pixel is about 5,7 mm of the subject, and the texture is 1 mm per texel
  snatch off the mip 2. The thread and scar is smaller than about 14 mm not visible. Put your little stuff in the big or normal.
- **Contrast - by measurement of the original.**  Gothic fabrics carry in 2,6–3,7 times more brightness difference than ours
  " real-life. In dull houses, only such a difference is visible: reduce the small and large contrast to the numbers of the original
  (`hessian_cloth.py`, `match_contrast`).

## If the edit is not visible in the game

First, compare the frames, recording time and hashes of each material’s atlases. If the file is updated, compare the baked color to the target. If you match, check the engine lighting. After two unsuccessful attempts on one problem, show the frame, numbers and analysis of the cause until a new edit. Keep the acceptance criteria.
