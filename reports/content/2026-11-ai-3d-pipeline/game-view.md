# Preview "as in the game": goal and acceptance

Step 2 from [pipelineage](README.md). Users accepted to work 2026-11-03.

## Rationale

 `city-furniture` beds were only in the game.  11 and 12 are the same, although the textures are different. At a normal distance, the screen pixel is about 5,7 mm bed, and the engine takes the texture from the 2 mipa: the detail smaller than 14 mm disappears. The contrast of the original 2,6–3,7 is higher than ours, and in a dark room only this is read. Both reasons would be visible without the game if you looked at an object with the same pixel density, rather than a texture sheet or close-up. One round of shooting in the game is `compose`, `gq` Ryzen application and about 15 minutes. The preview should take minutes Mac.

## What it does

`scripts/content/mesh3d/game_view.py` shoots each angle of the asset twice - the original and the set - as the game sees:
- **Camera.** Eye and target from `cameras.json` Asset  FOV 67,5° (`Gothic::options().cameraFov` without `SystemPack.ini`),  1280 × 720 frame is like `capture-quality-pilot.sh`.
- **The object is in its place.** Position and rotation of vob – from `vobs.json` base, vob is given by the number in the camera note.
  - Original - from the base: static `meshes/<VISUAL>.glb` or mob `models/<VISUAL>.MDL` in the position of anchor, texture - DDS base.
  - Set – `meshes.json` and `materials.json` sets, the same DDS that reads the engine.
- **Filtration, like in the engine.** Trilinear with anisotropy 16 (`Sampler::anisotrophy()`), render EEVEE.
- **Materials.** Our material is albedo × AO, normal DXT5nm, roughness; no glare above the roughness of 0,8, as in the engine. The original has only albedo, matte.
- **The light is neutral and the same for both:** the sky and one sun from above and left of the camera.

  The light of the engine - the sun in the openings, the lamps, the fog - does not repeat itself. Therefore, the original and ours are compared in one light, not the game frame and preview frame.

Numbers for each angle are counted in the mask of the subject:
- average brightness, ours to the original;
- contrast log brightness on two scales, large and small, separately on 3 cm. Threshold in pixels – from the distance to the subject: the same partition as `hessian_cloth.match_contrast`, but in frame, not texture.

Subject checks:
- the dimensions in the vob axes are ours to the original;
- bottom - touch of the floor, the difference in centimeters;
- triangles versus budgets `data/content/mesh3d-furniture.json`.

The output is the sheet "original | our" in perspectives, `report.json` and `report.md`. If you give catalogs of the shooting of the game, the game frames with the preview outline are added to the sheet. They are the same numbers in the same mask.

## Acceptance

1. **Camera matches game.** On all frames of the original `city-furniture` (`original-w8`), the preview outline lies on the subject in the game frame. Check - eye on the sheet with a contour.
2. **Preview predicts bed game.**  `bed-1`, `bed-2`, `bed-rich-*` and `bed-master-*` foresights on sets 11–14. The fine contrast ratio of "our/original" in the preview should go the same way as in the game footage:
   - 11 ≈ 12, the difference is less than 10 % – in the game they are the same;
   -  13 has a higher score than 12, and the contrast has risen in the game;
   - discrepancy between preview and game - no more than 25 % per angle.
3. **Quickly.** The entire set, 30 angles, is no longer than 5 minutes per day Mac. No game, no Ryzen, and no GPU services.

If 2 does not come out, I will first understand the cause: light, AO or mask. I'm not pushing the threshold.

## Outcome of the circles 1–2 (2026-11-03)

What's working:
- **Speed.** The entire set of `city-furniture`, 25 species is per 20–120 s Mac. Six types of beds - for 20–60 s.
- **Camera.** On 14 views from 25, the preview outline falls on the subject in the game frame: match score ≥ 1,15.
  - The rest of the camera game went by itself: in front of the frame the hero falls, in `bench.log` is `M_FALL_SMALL`, for example, the game is a game of the same name `table-1`. It's a test bench error, not a preview.
- **Subject checks.** Dimensions in axles vobDown and Triangles vs Budget: All of them 13 subject.
- **The order of sets on a simple bed coincided with the game.** The small contrast ratio "of our/original":

  | setup | preview bed-1 / bed-2 | play bed-1 / bed-2 |
  |---|---|---|
  | 11 | 0,643 / 0,641 | 0,975 / 0,913 |
  | 12 | 0,645 / 0,643 | 0,972 / 0,909 |
  | 13 | 0,826 / 0,839 | 1,068 / 0,983 |
  | 14 | 0,784 / 0,788 | 1,054 / 0,913 |

  11 ≈ 12,  13 is higher, 14 is between them - like a game. Item 2and 2b Acceptances are complete.

It didn't work out:
- **Level.** The preview understates the slight contrast of ours with respect to the original 25–35 %. Item 2c. no "more, no more. 25 % in"appearance, not executed. Average error on 14 aligned species: brightness 19 %, large contrast 14 %, fine 24 %.

Analysis of the cause (sheet outside git: `~/.local/share/gothic-ai/remaster/game-view/game-view-beds.jpg`, it contains footage of the original):
- **It's nothing to do with mikes.** The DDS meter and the 0 box filter give the same contrast 0,422 vs. 0,420 on the original, 0,246 vs. 0,240 on the bag.
- **In the game, the object is illuminated by room lamps:** warm directional light on the left of the bed shield. The preview knows only the sky and transfers from the frame of the original the brightness of light, but not its color and direction. Directed light raises on our subject the relief of the map of normals and shapes, which the original does not have. Hence the understated small contrast of ours.
- **The AO of our objects is almost black.** The average red ORM channel at the table 0,1. The engine blows them out (`ambient_light.frag`). Our items are in the game on par with the original only because the albedo has been scaled up. Under a different light, they'll disperse.  `gen_prop` check and baking required AO.

The next step, not selection: put in the scene the light sources of the room from `vobs.json` (`zCVobLight`: place, color, radius) as spot lamps Blender. Transfer of light from the frame of the original leave only for the sky and windows.
