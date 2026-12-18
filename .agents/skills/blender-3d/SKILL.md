---
name: blender-3d
description: Build or verify GothicAI props and furniture in Blender from a selected concept, through GLB export and in-game comparison.
---

# GothicAI props in Blender

For a new prop, start with the design card and selected views from [object-design](../object-design/SKILL.md). Never reuse TRELLIS or Tripo pilot meshes. Use the original only as a translucent, unselectable reference excluded from renders. Build geometry and UVs independently, without tracing or editing its vertices. Remove the reference before saving or exporting.

## Model and bake

- Match the concept's silhouette and construction. The measured bounds, origin and triangle budget take precedence. Check the prop config's `goal` or [pilot targets](../../../data/content/mesh3d-pilot.json). Export in metres, +Y up. The loader converts to centimetres and reflects X.
- Follow the [prop examples](../../../scripts/content/mesh3d/blender/README.md#concept-model). Check the Blender version on the host. Keep heavy batches on Ryzen via `scripts/gq`.
- Build separate parts with [parts.py](../../../scripts/content/mesh3d/blender/parts.py). Assign each part the material key and group of its target zone. Use `finish` for a single node or `finish_nodes` for multiple MOB attachments. Preserve node names and bind pose. Before `bake_atlas.py`, check the intermediate GLB for `_PART` (`export_attributes=True`). Without part IDs, the baker can split one board into several tone regions.
- Map wood grain along each board in metre-scale UVs. Keep each board within one tile column and blend seams only along the grain (`axes: v`). Use `equalize` to match column tones. For [fabric](../../../reports/content/remaster/city-furniture/mattress-fabric.md), simulate draped folds and model the bulk of stuffing.
- Package the atlas with `scripts/content/mesh3d/pack_prop.py`. The [loader](../../../docs/own-content-meshes.md#loading-meshes-mob-attachments-and-physics) resolves material names through `materials.json`, adding `.TGA` when absent. It reads `COLOR_0` and ignores embedded images. Preserve `extras.group` for physics and sound (`mat["group"]`, `export_extras=True`).

## Verify

- Check `metrics.json` against the target bounds and budget. Require `inside_out_parts == 0` and only intentional open edges. Validate the final GLB with glTF Validator and check closed parts with `volume_check.py`. Inspect open surfaces separately for reversed faces.
- Compare a matching view with the concept using `compare.py`. Check supports, seams and wear. For moving parts, inspect the pivot and clearance at the start, midpoint and end of travel.
- Compare with the original in-game at normal viewing distance using the relevant `own-mesh-*.bench`. If an edit is invisible, check atlas hashes and baked colours before investigating lighting.
