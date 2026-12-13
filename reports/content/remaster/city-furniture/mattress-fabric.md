# Mattress fabric: a study before the (pilot master's bed)

2026-11-03. User: fabric on mattress "'looks like an underdeveloped"model', and original texture wins. Pilot —
the master’s bed, then a simple bed and a bed of the nobility according to the same recipe.

## What's the original

`BEDHIGH_NW_MASTER_01`, mattress - box 2,30 × 0,15 × 1,14 m (x −1,25…1,05, y 0,35…0,50) with bevelled sides. Texture
`OBJ_CITY_BEDEDEL_01` 256 × 512 he's got a sheet on it:
- cross (u) - side 0…0,13, top 0,13…0,87, second side 0,87…1;
- along (v) - the entire length. The ends are green woven border with a pattern, in 6 % of length from the edge.

That's 4,5 mm per pixel. The weaving is drawn large, with a period of about a centimeter, and at the player's distance reads as
fabric. Soft folds and stains are also drawn. The original canopy is cut from the same border (v 0,88…0,92).
Average texture color is linear [0,168, 0,116, 0,072] - grey-brown coat, darker than the canopy.

Our mattress is from the generator now. Color at the generator in the tops, parts in a few millimeters are lost, weaving and edges
no. There are blurred spots, and the common color multiplier selected for the tree paints the mattress in red.

## Like it's in life

The mash of a rich house is a bag of dense fabric (linen teak, wool), stuffed with wool or feathers. The top is convex and
prostyogan, at the seam of the cant. Coarse coating: thread 1–2 mm, weaving is visible close, with 2–3 m - only as a grain and
pile. Matte fabric, no glare. Color uneven from dyeing and socks: darker where they lie, lighter on the folds.

Numbers here - a guide by appearance, not frozen; user's eye.

## How other projects handle this

-  = albedo fabric with dyeing, wear and pattern + map of weaving normals. In PBR-engines, a separate engine is added to them
  "sheen"response for (pile model Cloth in Unreal, Charlie sheen in Filament).
- **Pitfalls:**
  - fine weaving with a period of about a pixel on the screen gives moire; the albedo is quenched, and the relief of the weaving is at the same time
    fade away too;
  - the painted folds on top of the real ones give double shadows;
  - A tiles without macro diversity are seen by repeat.

## Our engine's capabilities

Coded:
- `common/resources.cpp`:  `materials.json` material has its albedo/normal/orm in DDS with mips, `scale` scans,
  `antitile` (offset/rotate).
- `shader/lighting/ambient_light.frag`: lambert light plus the sky normal; the swelling is higher when the swelling is higher 0,8
  (`materialSpecularWeight`).

Gaps:
- no sheen response - pile is transmitted only by albedo and relief;
- no detailed second texture over the atlas: the material has one color map.

So weaving and bordering should lie in the texture of the mattress itself, not in the general atlas of the bed. Atlas - 2,6 mm per pixel
the whole thing, the little stuff doesn't fit in.

## Approach

1. **Your mattress in Blender** (`canopy.py`, canopy). Soft volume with convex top, rounded edges, cant
   and a shallow lay-down. The sweep of the sheet, like the original: side-up-side, along - the length. Generator's bolt
   cut out.
2. **Texture - editing the original.** View x4 `OBJ_CITY_BEDEDEL_01` coming `image_gen` (permitted with 2026-10-23,
   derivative, outside git): same fabric and layout, bordering in the same places, weaving clearer, without painted light and
   fold. Then `edit_texture.py`: the color of large spots - the original, small detail and relief - edits. 1024 × 2048 —
   about 1,2 mm per pixel. Relief weak: slope around 6°, fabric ×0,12 from tiles.
3. **Your material in glb.** The slat doesn't bake in satin, it has a second material with its own texture (`materials.json`).
   In `gen_prop.py`, parts of this genus are deposited before baking and joined before export.

## Acceptance

- The `city-furniture.bench` shot next to the original and `orig-set-4`.
- From the usual angle, the mattress reads like a fabric: the border at the ends is visible, there are no spots of "camouflage" and red, no moire.
- The next frame shows the weaving.
- Limiter: the average color of the mattress in the frame is close to the original (gray-brown, darker than the canopy).
- Decides the user's eye.

## Cover: Simulation of tissue (2026-11-03, second circle)

Pilot mattress (`orig-set-6`) came out cloth, but flat. User: the original won with folds - painted texture
gave more realism.

**Reason.** The texture of the original is drawn drapery, not just fabric. On her:
- the stains and hollows are darker, the folds are lighter;
- the sheet hangs on the sides, lightens at the inflection.

The light drop down the folds and tells the "eye soft tissue, lies carelessly.". Our mattress is a tight bag with dents in 1,2 cm.
Weaving at the player's distance merges into a smooth tone, there is no major irregularity of tone. Same mistake as market boxes:
smoothly, cleanly, equally.

**Like life.** Wool covering with a thickness of 3–5 mm on a mattress:
- from above almost smooth, with gentle waves from uneven padding and crumpled places where they lay or sat;
- on the sides hangs with sagging, on the corners is collected in 2–4 large cone-rim;
- folds of thick fabric wide (5–15 cm), not small ripples.

**How other projects handle this.** Cover and sheets in games:
1. Simulated with fabric in an editor (Marvelous Designer, Blender Cloth) in high density.
2. Moved to the easy grid of the game.
3. Oven small folds in the map of normals and AO, large leaves geometry.

Pitfalls:
- too flat grid gives the same folds - you need an uneven initial position and interference;
- the fabric passes through the support - you need a collision distance;
- a thin fabric without stiffness on the bending gives a crumpled foil instead of wool;
- creases on the light grid tearing lights. We have these blue stripes on the faces turned away from the lamp: large flattened lattice on the grid
  small, small, but only in normal AO.

**What does our tool do.** Blender 5.2,  Cloth (modifier checked by the list of properties):
- mass, stretching and compression, bending;
- collisions with objects and self-collision;
- step-by-step calculation without window through `frame_set`.

The simulation project did not have (`CLOTH` in scripts – only the names of materials).

**Approach.**
1. `blender/coverlet_sim.py`: support - `canopy.mattress()` mattress and side tsargas. Cover - grid ~1,5 cm with length
   mattress and width of top + overhang on sides. He is thrown with a slight skew and noise and given to lie down. Two dents, interference there,
   where. Stiffness to bend like thick wool.
2. Light grid - the same sweep through the node. From the full grid in the texture of the cover baked normal folds and AO.
3. When assembling cards:
   - normal folds are mixed with weaving;
   - AO the crease darkens the color in the (hollows light without direction allowed);
   - adds a large irregularity of tone.

**Acceptance.** Shooting next to the original:
- the folds are visible from the usual angle under the lamp;
- no blue stripes;
- the mattress is read in soft fabric, like the original or better.

Decides the user's eye.

## The coat of the veil and the linen of the canopy (2026-11-03, third approach)

User on `orig-set-7`: folds are good. But the fabric of the cover is read by canvas, bag unlikely ("under such a canvas
sleeping"), and the canopy curtains are too perfect and monotonous, do not look like fabric.

**Reason.**
- The coating has a basket weave with a thread of about 1 cm (9 pixels of texture over 1,2 mm). This is what a bag or a mat looks like,
  not a blanket. Change `image_gen` painted "a thick coat 2 M" is five times larger than what was asked for.
- Canopy linen in the satin - one color LINEN with noise ±7 % and a spot AO. Weaves, uneven thread, cuttings, hand marks and
  dustless. In the same room, the original window curtains are read by this fabric: a thread is visible, an uneven tone, a border at the edge of the wall
  hem.

**Like life.**
- *Woolen blanket.* Fabric after rolling and pile: weaving almost hidden by felt pile. You can see it close:
  - a colorful mixture of light and dark fibers ("melange");
  - stain-spot;
  - pellet;
  - sarge-diagonal.

   1–2 mm. The relief is soft, without netting.
- *Flax canopy.* Homemade flax:
  - uneven thread with thickening (nodules, "weak") length 2–8 cm along the base and duck;
  - tone uneven from bleaching and sun: stripes along the base, spots 20–50 cm;
  - storage crumbs in the chest - straight lines of folding through 30–40 cm;
  - cut edges: double inflection 2–3 cm with a line;
  - it is more difficult to walk in the ground and where (the hands are); dust from above, on the roof of the canopy.

  The sleeves are all slender and slender, each with its own width and depth.

**How other projects handle this.** The fabric in games is collected from three scales:
- thread and weaving - in normals and albedo;
- stains and wear - in albedo on masks;
- folds, geometry and AO.

Regular sinusoidal folds and a smooth tone are the main signs of "CG tissue". Small structure smaller than 2 screen pixels
mipas are extinguished, so its scale is chosen for the usual distance.

**What do we have.**
- The cover is its own texture 1024 × 2048 (1,0–1,35 mm per pixel). The weaving comes out of her large tone, pile and melange
  considered numpy, the edges remain.
- Canopy in satin. At 2048 there is about 2,4 mm per pixel, the thread does not fit. The bed atlas is switched to 4096 (nearly the
  1,2 mm). Flax pattern is built in UV meters along the fabric, dirt - in height. The canopy sheets have a second sweep: distance
  edge-to-edge, for cutting.
- `grade` reduces the color of the zone to one shade, the difference in shades disappears. The new `hue` zone key retains the shades and
  only averages the goal.

**Approach.**
1. `scripts/content/mesh3d/wool_cloth.py`: large tone and bordering are taken from the former texture, weaving is removed
   blurred. On top lie the pile, melange, reels and weak sarge; normal, soft, tilt around 4°.
2. `canopy.py`:
   - each of them has its own width and depth, the slope under the lamp is the same;
   - flax: weak, uneven tone, storage cloths, cutting with a line, grip at the pickup, dust from above.

**Acceptance.** Shooting next to the original. The cover is read with soft coat, not a bag; canopy, linen and
pitched. Decides the user's eye.

## A simple bed and a bed of nobility (2026-11-03)

Master's bed accepted ("Accept", `orig-set-9`), user: "Beds next". The recipe is the same: a mattress generator
it's cut out, it's replaced by a fabric from a simulation, it has its own material. Both beds have a mattress covered by a generator
"camouflage" (`orig-set-9`).

**Bed of the nobility** (`BEDHIGH_NW_EDEL_01`). The texture is the same as the master, `OBJ_CITY_BEDEDEL_01`, so:
- wool blanket with green border, texture shared with the master;
- quilted mattress in size of this bed: ends ± 1,15 m, sides up to 0,45 m;
- blanket hanging sideways.

**Simple bed** (`BEDHIGH_NW_NORMAL_01`).
- *Original* `OBJ_CITY_BEDNORMAL_01`: straw-bag ferro-fur scarred. Three patches: two y
  headboard, one at the feet. Light drawn.
- *Like life.* Bag of coarse hemp or bag: thread 2–3 mm, weaving is visible and with 2 m. Straw gets strayed into a coma,
  there is a hole in the middle where they sleep. Patches - pieces of other fabric with a twisted edge and a line. There's a rough cloth
  true to purpose: poor house, bag, not blanket. The master made a mistake.
- *Approach.*
  - `hessian_cloth.py`: fabric weaving in real size, step 3,6 mm. The silk and the silk of the silk, the silk, the silk.
    Patches in the places of the original, each with its own fabric, with a twisted edge and a line. The place where they sleep is darker. Colour —
    the average of the original, the painted light is not taken.
  -  2,4 mm step tested: it is 2 texel and weaving is averaged into felt.
  - Bag - `coverlet_sim.py` tissue on top of a clumpy straw core (`canopy.mattress(lumps=…)`), on the sides
    downside.

**Code.**
- `blender/bedding.py` — canopy `gen_prop.py`.
- `coverlet_sim.py --bed` — bed sizes, obstacles, fabric;  `coverlet-bed.json` files and `coverlet-bed-rich.json`.
- `gen_prop.py` does not reassemble the atlas when all its parts are in separate material.
- `pack` multiplier `scale`.

**Acceptance.** Shooting next to the original:
- bag reads with rough cloth with patches and clods of straw;
- the veil of the nobility, as the master;
- no "camouflage".

Decides the user's eye.
