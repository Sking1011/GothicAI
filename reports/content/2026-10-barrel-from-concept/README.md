# The barrel of the concept in Blender

First subject on the new path of the 2, 20 October 2026: original → idea in words and numbers → concept `image_gen` → model in Blender → game.  3D neural networks were not used.

![Concept, Blender and Game](barrel.jpg)

On top - the concept and model with materials of the 1 stage, the view of 3/4 and the front. Below is one frame of `own-mesh-barrel` booth on Ryzen: the original and our barrel.

## Implementation

1. **Idea.** Claude looked at the original in the game (`NW_HARBOUR_BARREL_01`, 60 triangles, 150 instances in NewWorld): a pellet barrel, four wide hoops, a flat board lid, a dark tree, a wet bottom. Improvements: hoops - voluminous, with a joint and rivets; cap drowned; the squirrels are on top of it with a squirm. Numbers – from the pilot’s goal: bbox 0,798 × 1,108 × 0,798 m, budget 1500 triangles.
2. **Concept.** Fresh Codex thread with `image_gen` in an empty folder, text only. First, the 3/4 view, then the orthogonal views at the front and top by editing the first image. Three PNG preserved `content-sources/mesh3d-pilot/barrel-v3-{34,front,top}.png`, on the register-- `mesh3d-pilot-barrel-v3-*` squirted; the front and top are recorded `edit_of`. Each species had one retry: the first had more 20 rivets.
3. **Model.** [`barrel.py`](../../../scripts/content/mesh3d/blender/barrel.py) customized [`barrel.json`](../../../scripts/content/mesh3d/blender/barrel.json):
   - profile taken from alpha view in front, polynomial of the 4 degree without protrusions of hoops; ends - 0,78 from the belly;
   - 20 slap, one face on the rivet; the seam of the board on the texture coincides with the edge of the face, each rivet has its own board of tiles and its shift V;
   - 4 hoop upwardly 8 mm; position and height (6,3 cm) Claude removed from front;
   - on each hoop joint: 6 cm lining and two rivets;
   - 20 individual ends of the rivets over the lid recessed on 3 cm, the top is uneven to 6 mm; cap 4 plank.

   Bottom line: **1376 triangle** from 1500, 0 open edges, bbox matching target to 0,4 mm. The assembly is deterministic: the repetition gives the same GLB. The version with bevelled hoops (below) — SHA-256 `cae24a5a…ae40f4f`.
4. **Materials.** Rivet tree and covers - 1 `mesh3d-barrel-wood-stave` and `mesh3d-barrel-wood-head` stage tiles from the registry (made `image_gen` in text for demo generators; records moved from closed PR #319). The average color of the original area was measured [`barrel-material-measures.cpp`](../../../scripts/content/mesh3d/barrel-material-measures.cpp). Hoop iron is made anew: procedural seamless [`iron_material.py`](../../../scripts/content/mesh3d/iron_material.py) tile - wrought dents and near 15% rust. The average color is equal to the measurement of the original (linear RGB 0,0282 / 0,0269 / 0,0168), fitting - by the channel coefficients, as in the stage 1. The former iron looked moss: red rust when fit to the olive medium dyed the metal green. Now the rust is brown and the bare iron is almost neutral (OKLab a = −0,006).
5. **Verification.** [`compare.py`](../../../scripts/content/mesh3d/blender/compare.py) rendering with one light and one camera, including orthogonally front and top, as a concept.  `BENCH_HOST=ryzen scripts/bench.sh own-mesh-barrel` with and without `content-staging/mesh3d-barrel-concept/` index. Census: replaced mesh and three textures, one opening each.

## What do you see

- **Form is like a concept.** The bucket, straight edges, four hoops and a crown of rivets coincide; proportions - by goal (concept slightly narrower, 1,48 vs 1,39).
- **In the game, the barrel is darker and squarer than the original.** The body in the frame - linear brightness of 0,0050 against 0,0060 in the original, on 17% it is darker and slightly colder. The original has painted light boards, dark slits and mossy hoops. Our tile tree at measured dark brightness does not show rivets at this distance.
- **The upper edges of hoops catch the sky** dashed glare: the 8 mm metal strip looks up, and the rust tears it at the strokes.
- On the concept of rivets of different tones and there is a light replaced. Tile texture does not know how to do this, and the color of the tops loader does not read.

## Your texture on the subject

According to the user's decision, the barrel received its atlas instead of tiles. The tiled version above remained for comparison.

![Atlas: Blender and the game](barrel-atlas.jpg)

- [`bake_atlas.py`](../../../scripts/content/mesh3d/blender/bake_atlas.py) with [`barrel-atlas.json`](../../../scripts/content/mesh3d/blender/barrel-atlas.json) it's doing a new sweep (smart project, wrapped with a twist) and baked in atlas 1024² stage-tiles 1 through their former UV. Add on top:
  - tone of each rivet and board of the cover, ±28%, one rivet is light;
  - the dark slits where the tiles end;
  - light erased edges (Bevel node) and burnt-out top;
  - wet bottom with algae in lower 18 cm;
  - AO.
- Then each zone gets more contrast (γ 1,6 in wood, 1,3 in iron) and returns to its measured average color. The invisible bottom is not in the middle. The brightness is the same, readability gives contrast - so is the texture of the original drawn.
-  GLB has only one UV and two materials: `OWN_BARREL_HARBOUR_WOOD` (`WOOD`) `OWN_BARREL_HARBOUR_IRON` (`METAL`). [`pack_prop.py`](../../../scripts/content/mesh3d/pack_prop.py) writes an atlas in DDS once, both `materials.json` keys reference it, scale 1. Only the key of the tree was opened in the census. The reason was the error `bake_atlas.py`, not in the shared files: indexes of facet materials were put to `mesh.materials.clear()`, and he resets them, so all faces received the material of the tree. Fixed 2026-10-20 - see Journal `docs/own-content.md`.
- Build repeatable: the same config gives the same GLB and PNG up to a byte. Baking on Mac — 26 s

**Dotted hoops.** In both versions, the upper shelf of the hoop with a width of 8 mm caught the midday sun and crumbled on the shadow map in a bright dotted line. Neither the dimming of the albedo nor the less metallicity of it were removed. Removed bevel: the top of the hoop now descends to the rivets on 2 cm (`hoop_slope`), without new triangles. The joint lining is downside.

**In game** (the same frame of the)test bench: rivets and boards of the cover are read, there is no dotted. Coding: 0,0051–0,0052 vs. 0,0059–0,0063 of the original, darker on 15%.  0,0256 vs. 0,0145: It looks straight upwards toward the sun. In neutral light Blender rust on hoops gives greenery - it's olive measurement hoops of the original they (are there mossy). In the game, hoops are read in dark stripes.

> Later, the barrel is rebaked with 16 samples per pixel and together with the box is removed in the general index - see. [box](../2026-10-crate-from-concept/README.md).

## Wear on the model and hoops

22 october. The barrel received wear that puts the model (`crevice`, `streaks`, `wet_roughness` in [`barrel-atlas.json`](../../../scripts/content/mesh3d/blender/barrel-atlas.json)): dirt in the joints of hoops and rivets, streams down from hoops and a wet, smoother bottom.  `own-mesh-barrel` on Ryzen, four runs on one build.

![The original, our barrel, with wear and tear and hoops not made of metal](barrel-wear.jpg)

- **Wear from the game distance is almost invisible.** The barrel stands in the shadows. The streams occupy 7% atlas. After wear, each zone returns to its measured average, so wear redistributes the tone rather than darkens the barrel. In the frame, the median of the body moved to 2% (0,0048 → 0,0049). Wear left on: near it is and does not spoil anything.
- **There was another difference, the hoops.** The original hoops lighter rivets and mossy: in the brightness profile across the barrels they are 1,25–1,35 times brighter than rivets. Ours was 0,75 times darker. The color is correct, olive hoops of the original. Darkened their metallicity 0,67: the metal has no scattered light, and in the shadows remains almost only he.
- **Rusty iron is not a metal.**  `metal_scale` key in `bake_atlas.py` multiplies metallicity of zones `metal`. With 0,3, the hoops were equal to the rivets (1,05) and gone, with 0 they are 1,15 times brighter than the rivets with the same olive tint as the original (G/R 1,07 vs 1,08). The frame is 0,0050 vs. 0,0052 in the original.

Remained: the original hoops are wider and spotted from moss, ours is already smoother.  `pilot-barrel` package at the root of the market set is still the same: reassembly of the set should be done together with the decision to include it.

## Next steps

- Non-metal wear and hoop barrel (`barrel-wear-metal0`) is included in Mac 22 work content on October, a `working-1` set along with the city's roofs and wood. User: Yes, "come on".
- If the direction is right, the same path is to the drawer, table, chest and bench of the pilot: `barrel.py` can only rotate bodies, they need their builders in parts, and `bake_atlas.py` and `pack_prop.py` share the same path.
- Atlas is filled with 35%: with 1024² near 4 pixel-by-centimetre. A manual sweep (body in one strip) would raise the density twice.
