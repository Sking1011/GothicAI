# Solutions Journal: Furniture at home: chairs, beds, cabinets, thrones, tables

Asset `city-furniture`. This log contains English translations of user decisions and reasons for rejection. See [the asset manifest](asset.json) for the original wording. Use `remaster.py decide` to append entries. Record each rejection in the [list of rejected defaults](../../../../docs/remaster-defaults.md).

**2026-11-02 — preserve: approved** (user). "Copy that"

## 2026-11-02, RR1 circle 1 (`r1-set`): REJECT

Discussion of the verdict by the hindrances of the original:
- **Copy that.** The chair became Victorian Chesterfield: a stitch and rows of carnations. The Pupiter has narrowed, although the original has a wider depth (1,25 × 0,81 m). The buffet lines came out of one depth. Arrowed Gothic carving on the crest of a rich buffet - extra.
- **Overruled.** "On the plinth, not on the balls": renders of the commode (`RICH_02`) and rich buffet (`RICH_01`) mixes show balls, the frame of the game is too small for this. "Added iron": stripes on tables and loops on cabinets are drawn in the textures of the original.

Beds and tables in the 2 circle do not go. Seats and cabinets - again with the edits of the brief.

## 2026-11-02, RR1 circle 2 (`r1b-set`): REJECT - analysis of the cause

Second refusal, third round pickup doesn't start (AGENTS.md). By the crops of the original (`reviews/r1b-set/order-1/work/`) reviewer of rights on the main. The reason is in the plan sheet and the brief, not in the generator:

- **Subjects are described by general plan frames and by names, without reading each original close to the.**
  - The chair is covered with red skin entirely, with plaques on the ends of the rollers.  2 circle on my brief made an open wooden frame.
  - Rich buffet - boardwalk doors with long iron strips-hinges, arched fillets at the bottom, beveled front corners. I described it as a phyllus.
  - The dresser has an arched fillet and a stepped base above the balls.
  - Bed posts of the nobility are short.
  - Rich table on straight legs; sorted legs are my supplement.
- **Concepts on families mix traits:** the generator moved the loop strips from a rich buffet to a simple one and leveled the proportions between the subjects of one frame.
- **No design additions:** pillows and covers on beds, a strip at the foot of a simple bed, a red pillow of a nobility stool.

Plan of the circle 3:
1. Read each original up close: rendering a mesh with its texture front, side and top. Just for myself.
2. Rewrite in the plan sheet the shape of each object according to this reading: the main detail, the proportions by numbers, where the iron, where the carvings are.
3. Concept for one subject in the frame: the view of 3/4 and front. No additions beyond the list "of improved".

## 2026-11-02, RR1 circle 3 (`r1c-set`): REJECT The signs are converging, there is no proportion

Concept on the subject according to the read forms.  2–9 save "points are yes, the tree tone is (the same median around 50 on both), the P1–P5 properties "are yes".

Denial was given:
- **generator-proportion** — shields of a simple bed twice the original, the upper tier of a rich buffet is low, the bench is thicker;
- **lightness** — rich lighter;
- **minor** — pyramidal seat of the nobility stool, large masks of lions on the chair, carving on the sides of the buffet, figure apron of the pititer.

This is the same case as the 2026-10-31 ("Build in the Mistch:"the)size and profiles of the generator does not hold the. The solution is offered to the user: concepts are a sample of material and character, sizes and profiles are taken from the original mix, tone from the measurement atlas; reception3 play.

**2026-11-02 — concept: approved** (user). "Yeah, in the back"

## 2026-11-02, models: detail raised

The first smack assembly came out almost as rough as the original: the 152 triangle stool vs. 65, the 68 bench vs. the original 64. User: We have "greatly reduced their polygonality ... we need to make them more modern. That is, to improve the quality of".

What is done without changing shapes and sizes:
- all rigid edges of wood (5 mm), iron (1,5 mm) and stone (12 mm) are rounded, the normals are weighed by the area of the faces: large planes are flat, the edges catch light;
- stool seat, bed shields, fillet and sides of cabinets are assembled from separate boards with a gap;
- countertops, cornices and caps - extended profiles (rounding, zippering, shelf);
- rivets and nails -- domes;
- the sleeve is a forged ribbon from the hinge to the two curls;
- rose-ring;
- skin and fabric twice as dense, on the seam of a balcony kant, at the canopy of the fold;
- the chair has a curl of ears - a bent board in a spiral, the top of the back sags between them.

Budgets raised in 3–5 times: stool 4 thousand, the bed of the master 20 thousand, a rich buffet 22 thousand.

## 2026-11-02, game, shooting 1 (`furniture-r1`): three build breakdowns

- **The tissue and skin didn't load.** The engine takes `UNDEF METAL STONE WOOD EARTH WATER SNOW` groups, and the tissue and skin stood `CLOTH`. Three beds, a chair and a music room remain original. The fabric is now `UNDEF` like that Gothic.
- **The bottom tier of a rich buffet through.** The body and half of the arched boards were turned. Recalculation of norms during export orients the detail along its extreme edge, and after rounding it is a chip of chamfer. Now `round_edges` orients each detail by the volume sign and fixes the bypass.
- **The tree is gray.** One color target per zone gave the simple and rich table one cold dull tone: the warmth of 0,46 vs. 0,99 at the original table, the rich table twice as dark as its own `#684631`. The goal is to create the average color of the texture of each object.

## 2026-11-02,  2 (`furniture-r2`): All models in the game, three more breakdowns

- **Pupitre is not in place.**  `BOOK_NW_CITY_CUPBOARD_01` has a root node turned on 180°. The engine rotates the root displacement along with the node (`Skeleton`: `tr.translate(root)`), and the `hearth_targets.model_parts` measurement added it as is. The model went to 1,10 m back, into the wall. Measurement corrected, targets recalculated; the pan of the focus correction of all 7 mm, its adopted goal is untouched.
- **Grid of dark strokes on the countertop and seats.** The tiles of the market boards are four boards with dark seams through 10 cm, and the sweep of our boards in meters puts these seams across each board. For furniture, wood tiles are now solid fiber (`solid_grain`): the interiors of the boards without seams, sewn smoothly.
- **The master's canopy is dark gray in stripes** cream-free. The fabric now has its own goals: canopy - on the canvas of the sail of the original, the bed of the nobility - on the canopy `OBJ_CITY_BEDEDEL_01`.

## 2026-11-02, game, shooting 3 (`furniture-r3`): the music player in place, canopy light

- **The dot on the tabletop remained**, although the tile seams are no longer seamless, Blender top is clean. This is stepwise: the through gap 6 mm between the boards at 1280×720 without smoothing breaks into points. The boards are now stand together (gap 1 mm), they are separated by a rounded edge - a V-shaped seam without through darkness.
- **Canopy in blue stripes.** The cold light of the room falls on deep folds, and they baked shading. The curtain folds are smaller 18 mm instead 35, under the radar 4 mm instead 7.

## 2026-11-02, game, shooting 4 (`furniture-r4`): display to the user, two points stopped

All 13 models in the game in their places. Two points didn't go away after two rounds of editing; no third round selection, first analysis of the cause:
- **dotted stool-seat** —  1 (tile seams) and 2 (slits together) circle did not help.  Blender with the same cards top clean. The dotted line goes in both directions and is only at flat large faces of a simple tree. Versions: shadow of point light with low resolution (acne) or touch maps of normals on long triangles after rounding. Check - shooting without a map of normals and with another shadow shift.
- **blue-barrow** —  1 (tissue color) and 2 (smaller than folds) left blue in the folds. Original white in the light, our takes the cold diffused light of the room.

It is also noticeable: the open book on the music panel is flat gray sheets without text; rich buffets under the candle are lighter and square than the original, whose dark grooves are painted.

## 2026-11-02, generator-pilot 3D

 4: "Almost everything we did was worse than the original... We need to change the way we did it". The chair "is square,"the armrests "are inadequate". He proposed a local model for generation; to the pilot's suggestion: "Yes, pilot".

Why the code lost: furniture was assembled from primitives, so there were no solid upholstered and carved shapes. Texture of tiles with automatic baking gave even noise where Gothic draws light and wear in shape.

Pilot's path: stool, chair and rich buffet.
1. The bar of our model the (size in the way of the original).
2. `image_gen` turns it into a picture of a finished thing on a white background (`pilot-pics`); original pixels are not available.
3. TRELLIS.2 512  dev-ubuntu: three windows on 2 minutes, only stopped Gemma.  24 GB memory threshold is now checked after services (stop user selection).
4. `cumesh_clean.py` (CuMesh, MIT)  GPU: raw mix generator - a torn double shell, the chair 104 thousand ribs more than two faces. Dual contouring gives a clean shell, then thinning under budget.
5. `gen_prop.py`  Blender: face-to-face with NPC, original size, color and relief baked from a dense shell to a lightweight.  `to_glb` is not used: it needs a `nvdiffrast` with a non-commercial license.

The result in the game (`gen-r1`): the shape of the generator is better than ours. The chair has a solid side from the curl through the wing to the armrest with a plaque, like the original; buffet has all the design and carving. But the color is lighter and oranger than the original, and the iron of the buffet came out pale, almost white: the color is scaled to the average of the original entirely, without zones.

## 2026-11-02, the original chair: variants A and B

The user asked if it is possible to give the generator the original chair after the apscale; experience with two options – "Yes, both options". It's a one-time experience permit. Before him, the interferences and frames of the original did not go to the generator the decision (was not made 2026-10-23). The result is a derivative: only locally, the main package does not go, and delivery is possible only in a separate package of mode (GothicMOD).

- **A.** Render of the original mix in Blender with texture increased ×4 (Real-ESRGAN, `original_view.py --upscale`) immediately in TRELLIS.2.
- **B.** Same render in `image_gen` editing ("real photo of this particular chair": same ears, rollers with lion plaques, skirts, `#61321F` skin), then TRELLIS.2.

The result of the game (`orig-a`, `orig-b`, frame `throne-1`):
- **A** repeats the original along with its faces: the same angular shape, only the grid is denser. The directional light of the render was baked in color - a light spot on the ears.
- **B** closest to the original in silhouette and color and at the same time soft: ears-turners, armrests, upholstery. Little things (kant, folds) from the game distance are not readable.
- The pilot with our dummy loses to both: he has a different idea (curl instead of ears), the color is redder.

## 2026-11-02, research: Pixal3D

User: "Let's try this one again Pixie 3D" — `TencentARC/Pixal3D`, SIGGRAPH 2026.

- **Purpose.** TRELLIS.2, in which the signs of the picture are projected into voxels from which they are visible (pixel-aligned), rather than mixed with attention. There are several modes with known cameras (`inference_mv.py`, since September 2026):  0 frame – front view from the camera (0, −d, 0), `transforms.json` format as in the case of the camera Blender/NeRF. For us, this is the main thing: the original can be shot from four sides with accurate cameras, and the generator does not invent the back side.
- **Licenses.**  MIT (`NOTICE`), DINOv3 already accepted DINOv3 License. Signature-up NAF (valeoai) — Apache-2.0, NATTEN — MIT. Upstream pulls RMBG-2.0 (CC BY-NC) and `nvdiffrast` (non-commercial NVIDIA) and for camera evaluation MoGe-2. None of this is put and not load: the entrances and so RGBA, the camera is known, the color baked `gen_prop.py`.
- **Resources.** Weights of 46 GB on disk (both modes, fp32), in memory bf16. Four streaming models on 1,3 billion parameters. Upstream gives 10–12 GB VRAM in mode low-VRAM. RAM keep the 20 GiB window limit: one DINOv3 and one NAF for all four stages instead of four copies.
- **Like us.** Separate `.venv-pixal3d` environment on torch 2.7 / CUDA 12.6 - there are ready-made wheels for it NATTEN.  TRELLIS.2 's surroundings untouched. Assembly - `setup-pixal3d.sh`, generation — `generate_pixal3d.py`; launches `run-mesh3d.sh --model pixal3d` (`--image` or `--views`) in the same stop window Gemma.
- **Traps found by code.** Package `pixal3d/__init__` pulls renderers `o_voxel/__init__` — `nvdiffrast`: ship them without `__init__`how TRELLIS.2 in `adapter.py`. NAF upstream pumps with GitHub every time it runs — we have it from a fixed commit with verification SHA-256. Render for multi-species mode is an item in the 0,85 cube, not 1: perspective increases the near side, and in the full cube the legs go out of frame. Light is white, without glare, otherwise the light is baked into (color as in variant A).
- **Acceptance.** Same as the pilot: seat in the game next to the original and A/B variants, frame `throne-1`. Decides the user's eye.

## 2026-11-02, Pixal3D on the chair: the result

Two runs, a `throne-1` frame next to the original, pilot and A/B variants ( `pixal3d-pairs.jpg` list out git):

- **4 original (multi-view).** Repeated the original almost verbatim: the same facets, plus the sherbines on the top of the back and a bright spot. Precise views on four sides give a copy of a low-poly shape, not a soft chair. Worse than the original.
- **Image B (one kind).** Soft chair with ears and rollers, silhouette of the original. Looking like level-s TRELLIS.2 in the same picture, the edges are a little cleaner. 169 c on 3090, peak VRAM 16,4 GB.
- **Conclusion.** The generator needs a picture of the finished thing, not the exact geometry of the original: the shape gives `image_gen`, the generator raises it. Pixal3D it is suitable as a replacement for TRELLIS.2 in the same place of the pipeline, but not better markedly.

What's been fixed on the road:
- `safetensors` 0.7.0: multi-species checkpoints store complex RoPE (`C64`), 0.6.2 does not read them.
- Each streaming model is released after its stage: the low-VRAM mode returned all four to RAM, and the run rested on the 20 GB window (OOM at the decoder). After editing 12,9 → 5,6 GiB.
- `run-mesh3d.sh`: the empty argument disappeared when transmitted via ssh, and the single image mode reads as multi-species. Now the word `image` is passed on or `views`.
- `cumesh_clean.py`: before the orientation of the faces, fixes the non-manifold ribs (CUDA error 700 on a multi-species chair).
-  Pixal3D — +Y up, not +Z, as in TRELLIS.2: `gen_prop.py` received a higher output `"up": "y"`. One view is built in the frame of the camera picture: the frame from above tilted the chair on −18° and turned on the camera −30°. Angle found as tightest bbox, `gen_prop.py` received `tilt_deg`. Symmetry X=0 the rotated model gave baking misses (black spots): the options Pixal3D it's off.

## 2026-11-03, whole-pack B

Users asked whether to transfer the entire set to the path "original → `image_gen` → generator:"Yes, "the whole set". The resolution is the same as the experience with the chair: derivative, only locally, delivery - only a package of fashion.

1. **Rendering the originals.** All 12 items (seat – finished `throne-b`) shot in Cycles with textures ×4 (`original_view.py --upscale`), the view of 3/4 at the front just above. Buffets, a music chair and a chair look at +Y Blender, they were shot from the other side.
2. **`image_gen`.** Three threads Codex, two options per subject, editing the render. Prompt – B chair template: "real photo of this particular object", parts and their number on the render, color – median of the native texture of hex, prohibitions on antiarchetypes (pillows, covers, sharpened legs, excess carvings). All 24 images are shaped like the original. Selected one by one.
3. **TRELLIS.2 512**, two grains per picture, one window. The first window fell on 9 generation from 24: the process held 20,4 GB from the first object and reached the 20 GiB (exit 137).  `generate_trellis.py` packet mode added `malloc_trim` after download and after each item; second window: 16 from 16, peak 19,1 GiB. `run-mesh3d.sh --batch` now accepts `--model trellis2 --images-dir`.
4. **Grain and turn - in the eye** four-squash. Triple cross stool of the nobility and three legs of a simple stool - like the original. The canopy of the master’s bed is at the same end as in the original (+X glTF).
5. **Colour.** Albedo scales to the average of the original in the area of all its textures (OBJ), and not to one texture: the master’s bed there is a light canopy.
6. **Play, shoot `orig-set` → `orig-set-2`**, same `city-furniture.bench` scenario next to `working-8` without furniture (original). The first shot showed three breakdowns:
   - **stools crumbled into pieces.** A raw bag of a simple stool - with deep cracks from the picture, its clean shell CuMesh is open (7,5 thousand open ribs, 323 piece), and thinning to 2 thousand peaks it tore. A simple stool is taken from the second grain (1 thousands of open)ribs, both stools - a net 256 instead 512 and thinning in Blender (Decimate) instead CuMesh;
   - **bed-canopy foot-master.** The −90° turn put the canopy to +X glTF, and you need to −X: the bootloader reflects X not as I thought. Turn +90°;
   - **ferro-iron.** The generator draws the iron in light gray (on a rich 2,3 buffet of wood brightness), and one scale to the middle of the original it retains. `furniture_gen.py models` now darkens the unsaturated part of the albedo to a fraction of the brightness of the tree from `gen.json` (`"iron": 0.6`, on the eye from the original: its iron is darker than wood and almost invisible); the generator picture remains in `albedo-generator.png`.
   - Re-assembly didn’t make it to the second shoot: `building_set.py compose` refuses to overwrite the set, and the chain went on. Set for shooting — `furniture-orig-set-city-2`.

The result of the second shot: all 13 subjects in the field and the same design as the original; shapes whole and voluminous, without facets. What's noticeable:
- canopy of the master's bed in the cold light of the room - gray-blue stripes, the original has a white canvas the (same trouble as the pilot from the code);
- the iron of rich buffets is darker, but in the light of the candle it still gives off blue;
- book pages on the Peupitre of the Original.

## 2026-11-03, three flaws: color by zone (`orig-set-3`)

User: "Fix three shortcomings". `furniture_gen.py pack` now paints zones after the general scale (`grade`, maps in `build/game`): the zone from `gen.json` gets its original color, contrast, relief fraction and baking misses pouring. Iron dimming of the tree's lobes removed.
- **Iron** (`iron`: unsaturated portion of albedo) - dark gray `[0.02, 0.019, 0.018]` linear. The buffet loops in the game are dark like the original. I'm taking a shot.
- **Pages of the book** (`light`: bright part) – medium color `MODIBOOKLET01`, cold light gray. Like the original.
- **Canopy** —  `NW_SHIP_SAIL_02` average sail color, 0,5 contrast, 0,4 relief, black misses inside islands flooded by neighbors. Albedo became cream, but in the game the blue spots remained. The reason is not color, but geometry: the thin fabric of the generator after cleaning and thinning - ragged sharp edges, and the faces turned away from the warm lamp, receive only cold diffuse light of the room. The original canopy has flat planes. This is the second round in this set (and the same trouble for the pilot from the code), so the third round of the rebound is not started.

Canopy options (decided by the user):
1. Hybrid: bed frame from the generator, canopy - its own fabric in Blender according to the `image_gen` picture: thin canvases with smooth folds, like the original, but larger.
2. To smooth out the normal tissue in a large form: cheap, blue will go away partially, the torn edge will remain.

## 2026-11-03, canopy master - his own fabric (`orig-set-4`)

The user chose "His fabric in the Blender". Why is blue, according to the engine code: in the house ambient is `scene.ambient` plus the sky according to normal (`shader/lighting/ambient_light.frag`, `skyIrradiance`), and a warm lamp shines only on the faces facing it. The torn facets of the generator's fabric look in all directions, and those turned away from the lamp received one cold light of the sky. The glare of the sky has nothing to do with it: with the roughness of 0,85, its weight 0 (`materialSpecularWeight`).

What's done is a hybrid:
- **From the generator** left the bed, foot and headboard. Its fabric, top of the pillars and scraps at the headboard are carved with boxes (`gen_prop.py`, `"own".cut`, in metres glTF; one box takes a triangle and on any top long fragments).
- **My own** (`blender/canopy.py`) — by the original, by numbers:
  - struts at the headboard 16 × 15 cm to 2,11 m and strapping over;
  - roof with sagging 1 cm and rounded edge;
  - front-facing, sagging to the middle (in the original 1,95 → 1,89 m);
  - the back up to 0,30 m - the original 0,63, below it hides the torn back of the headboard of the generator;
  - side curtains from the front corners to the pickup on the rack at 0,76 m - the edge passes the points of the original (-0,40; 1,62) and (-0,70; 1,20);
  - floor-tails and woven pickups.

  Foldings are small: tilt outside the assemblies to ~17°, so the curtain stands to the lamp with one canvas, like the plane of the original. Twin-layer fabric, 3 mm.
- **Baking in one atlas.** Their parts are from their copies with shaders:
  - flax color - `NW_SHIP_SAIL_02`, the floor is darker, with its AO folds;
  - relief - threads and soft pulp;
  -  `cloth` and `band` masks, which give `pack` the color of the zones.

  The rest is scaled by the same multiplier with which the bed is accepted (`"scale"`), otherwise another fraction of the fabric in the satin would shift the color of the tree.
- **Outcome:** 16,2 thousands of triangles with a budget of 20 thousand.

Game, `orig-set-4` next to original and `orig-set-3`: no blue spots under lamp or on cold side. The side facing the lamp is flat gray like the right curtain of the original.

It's left, not touched:
- on the cold side of the mattress, bright bluish spots. They're from the generator and they were in `orig-set-3`;
- rhombus on a mattress at the foot - a through hole in a thin two-layer shell of the generator. Its edges are not open, so filling holes does not take it. In Blender, it's black because you can see the insides. In the game, the insides are cut off, and in the shooting of the diamond is not visible.

 `furniture_gen.py models` launches Blender with `--python-exit-code 1`: Script error used to silently leave old build.

User by HR `orig-set-4` (original | fabric generator | own fabric): "Accepted". Master's canopy accepted.

## 2026-11-03, master's mattress - his own fabric (`orig-set-6`), pilot

User: fabric mattress "looks like an unfinished model", the original is more profitable. Research and method — `mattress-fabric.md`. Pilot on the Master's Bed ("Yes, pilot on the Master's Bed master's bed").

**Model.** `canopy.py` `mattress()`: a soft mattress between the head and the foot x −1,135…0,995, ±0,49 m  0,28 to 0,53 m.
- Top convex, edges rounded, 10 shallow dents of sniffle, uneven padding.
- The sweep with a sheet, like the original: sideways - top - side, along - length.
- Generator's tuffel cut out. The cut-off starts from x −1,10: the generator headboard is thicker than I measured (up to −1,125), and the first `orig-set-5` shot cut off its front half.

**Texture.** Editing `image_gen` in appearance ×4 `OBJ_CITY_BEDEDEL_01`; of the two variants taken the first - its edge closer to the pattern of the original.
- The same layout: the edges at the ends in the same places. Weaving a thick thread is real, there is no painted light.
- Color is the middle of the original. The multiplier came out around 1: the edit and so kept the color of the original.
- Relief and roughness - `edit_texture.py` (tilt 6°, relief smaller than 6 mm).
- The transfer of large spots of color from the original is not taken here: it would return the painted folds and spotted pattern of the original.
-  2048: DDS writer breaks chain of mips 1024 × 2048.

**Build.** The mattress has its material in glb `OWN_FURN_BED_MASTER_TICK` - in the general atlas (2,6 mm per pixel), the weaving would not fit into the general atlas.
- `gen_prop.py`: `own.materials` lays such parts before baking and bakes them only AO for their deployment.
- `furniture_gen.py pack`: `own_maps()` collects cards `<item>/tick/`.
- The result is 19,8 thousand triangles with a budget of 20 thousand.

**Game**, near the original and `orig-set-4`:
- the mattress is read with fabric with weaving, without spots of "camouflage" and redheads;
- border visible at the foot;
- the middle color under the lamp is close to the original (linear R 0,077 vs. 0,087), slightly darker on the cold side.

## 2026-11-03, mattress - a cloth simulation covering (`orig-set-7`), second circle

 `orig-set-6` pilot: Original looks better because folds are visible. Cause and method —
`mattress-fabric.md`, "Covering".

**Done.**
- `blender/coverlet_sim.py` — first tissue simulation in the project. Wool cover (1,5 cm, 13 thousand vertices)
  falls on the mattress: supports - mattress, tsargas and backs; self-collision included; 90 staff, 13 minutes per Mac.
- Light grid is the same blanket shortened to 4 200 triangles with a sweep sheet. Full simulation folds
  baked on it in normal and AO.
- `furniture_gen.py` `own_maps()`: AO folds darken the color in the hollows (0,6), irregularity of tone ±6 %, weaving falls
  flat-flagging.
- In Blender, the blanket lies like a real one: hangs from the sides with folds, crumpled from above.

**Game.** From the usual angles, the veil is almost no different from a tight mattress. The folds barely read.

**Why** — measurement of large irregularity of tone on the top of the mattress: logarithm of brightness, spots from 3 cm, without border.

| | post-office. | p95−p5 |
|---|---|---|
| original `OBJ_CITY_BEDEDEL_01` | 0,39 | 1,30 (brightness ×3,7) |
| our fabric to the folds | 0,12 | 0,35 |
| fold-cover | 0,12 | 0,40 (×1,5) |

- AO weak fold: average 0,94, 5 percentile 0,75. The thick coat fell into gentle folds.
- In the house, the light is almost all scattered, so the gentle folds of geometry give a small difference.
- The original draws the shadow of folds with a difference of ×3,7 regardless of light.

This is the second round of the mattress. Third rebound not started; variants given to the user.

## 2026-11-03, master's bed - wool cover and canopy linen (`orig-set-8`)

User on `orig-set-7`: "The folds turned out good". But the fabric covered "as if a canvas bag", and the curtains
"too perfect, monotonous, do not look like fabric". Study - `mattress-fabric.md`, "Wool of the veil and linen
canopy».

**Done.**
- `scripts/content/mesh3d/wool_cloth.py`: blanket wool. Basket weaving removed with 4,5 mm.
  On top - a pile in four directions, melange, spots of density, reels, weak sarge. Meandered borderlines retained.
  The old texture lies in `tick/canvas/`.
- `canopy.py`:
  - `ruffle()` — folds of different widths and depths instead of flat sinusoids; leaning;
  - flax in the atlas: thread base and duck, weak, bleach strips, storage halls through 31 and 37 cm, cutting 2,2 cm with
    with a line, hand marks at the pickup, dust on top, two shades of linen. Atlas of the bed 4096.
- `furniture_gen.py` `grade()`: the `hue` zone key retains the shades of the zone and reduces only the average to the goal.

**Game.** The back panel is read in linen: you can see the thread, cracks, uneven tone. The cover is softer, there is no bag netting.
The front curtain from the usual angle is almost the same: the thread is smaller than the pixel of the screen, and a smooth warm tone gives the lamp light. U
the original curtain is read by the painted glare of oblique folds.

## 2026-11-03, master's bed - curtains by a simulation of fabric (`orig-set-9`)

The user chose "Simulate the curtains"after `orig-set-8`: there the front curtain remained flat from the usual angle.

**Done.**
- `blender/curtain_sim.py`: linen cloth 1,25 × 2,10 m hangs by the bed. For the first 45 frames, the top
  is fixed by 10 folds on the crossbar (1,01 m). Oblique line of the canvas (1,36 m from the crossbar at the rack, 1,65 m y
  front edge) is pulled into the pickup. Next, the fabric lies on its own: 120 frames, about 20 minutes on the side on the side Mac.
  The locks lead shape key. Obstacles - stand, crossbar, tsarga, headboard, floor.
- `canopy.py` `hung()`: each 4 row and 3 grid column of the simulation are in play. Baking takes a full net
  (`build(own, source=True)`), the small creases are normal and AO. The slew and the sleeve are on a flat sheet,
  so the flax in the pickup doesn't stretch.  `curtain()` and `tail()` codes remain for configs without any `"curtains"`.
- Bed - 18 361 triangle from the 20 000.

**Game.** Curtains are read by fabric: folds on the crossbar, light and dark oblique folds to the pickup, a cascade under it.
No blue spots. Waiting for the user's eyes.

User, 2026-11-03: "Accept" - Master's bed in `orig-set-9` accepted: canopy with curtains simulation, linen,
wool-cover. Next on the same recipe – a simple bed and a bed of nobles.

## 2026-11-03, simple bed and bed of the nobility - a bed according to the master's recipe (`orig-set-10`)

User: "Beds next".  `mattress-fabric.md`, "A Simple Bed and Bed of Nobility".

**Done.**
- *Know.* Generator's tuffel cut out. The woolen cover of the master by simulation lay on the quilted mattress and hangs
  sideways. 4 000 triangles, a 7 999 bed from 10 000.
- *Simple.* Straw bag of `hessian_cloth.py` bag: stride step 3,6 mm, three patches in the original seats.
  Laying simulation on a clumpy core, 3 000 triangles.
- Both have the same color of the tree as the previous multiplier (`scale`).

**Game.** "The" generator's camouflage left both beds.
- The cover of the nobility reads like a master: wool, green border at the ends, overhang overboard.
- Simple bed bag - crumpled olive-brown fabric. Weave and patches from the usual angle are not visible: the thread is smaller
  pixel. The original scar is drawn three times larger, about 1 cm, and the patch is visible.

## 2026-11-03, A simple bed is a bag "larger than the original" (`orig-set-11`…`13`)

The user selected "Coarser, like original"after the `orig-set-10`.

- **`orig-set-11`.** Cube 9 mm over the base 4,5 mm, contrast patches. The game's frame hasn't changed.
- **Discussion.** Texture reached the game: DDS and mips intact, UV intact, material. In Blender, the scar and patches are visible.
  There are two reasons.
  - *Mik.* The screen pixel in the test environment - about 5,7 mm bed. Texture 1,1 mm per texel is taken from the mipa 2, and the scar
    9 mm takes up the 1,6 pixel. The original scar is about 13 mm on the texture of 4,5 mm per Texel, the mip 0 is about
    3 pixel.
  - *Contrast* (logarithm). The original: small, to 3 cm, - art. 0,58; major — 0,40. We have 0,22 and
    0,15,  2,6 times less. In a dull room, only such a change is read. Same lesson as the master's cover
    (×3,7).
- **`orig-set-12`.** Cutting-off 15 mm; the patches are moved up and down to the room. The game is almost unchanged: contrast
  former.
- **`orig-set-13`.** `hessian_cloth.py` `match_contrast()` reduces small and large contrast to the measurement of the original: ×2,48
  large, ×2,64 shallow; shade and meanness of the former. In the game, the bag finally with texture: uneven tone, dark spots,
  slack. The patches are barely visible.

It's the third lap in the bag. I'm not going any further; the result is shown to the user.

## 2026-11-03, A simple bed is a stuffed bag instead of a free cloth (`orig-set-14`)

 `orig-set-13`"user: too big, not very believable mints on the blanket". Reason is way
the straw core fell a loose cloth with a margin of width (`coverlet_sim.py`), and the excess tissue gathered into sharp
clutter. Straw bag tightly stuffed: fabric stretched on straw, there are bumps and a crushed hole, no large folds.

The bag is now the stuffed form of `canopy.mattress(lumps=0.018, crown=0.025, r=0.08)` itself, without simulation. Free
squirt `sack/sim-loose`. Same texture as in `orig-set-13`. No mints in the game: the bag is soft, clumpy,
near-original.

User, 2026-11-03: "Accept" - simple bed and bed of nobility in `orig-set-14` adopted. All three beds set
made according to one recipe: its own fabric in a separate material, contrast in the measurement of the original.

## 2026-11-04, form Hunyuan3D-Omni

The pilot of [Hunyuan3D against TRELLIS.2](../../2026-11-ai-3d-pipeline/hunyuan-pilot.md) on the same 12 images of the route B. Omni received a picture and a cloud of points of the original (mesh substrate, solution 2026-10-22). The user form: "Omni is better".

 Tencent Hunyuan 3D Omni Community license: rights do not apply in the EU United Kingdom and South Korea (5c), exit cannot be taken to train other models (5b), Tencent does not claim the right to exit (6d). When asked what to do with the license, the user says: "Accept, put it in".

What does this mean:
- the form of the object is Omni according to the points of the original, the color is the adopted color TRELLIS.2 of this object, transferred to the new form ([note](../../2026-11-ai-3d-pipeline/omni-colour.md)). Their parts (canopy, bed, curtains), zones and turn from `gen.json` remain;
- the set and so supplied only by the mod package (derivative of the original).  Omni forms packed with `License.txt` and `Notice.txt` Omni and a line about the territory;
-  Omni interferences in git do not go, as does the entire output of generators;  Omni forms are not being trained on our networks.

## 2026-11-04,  Omni form kit in the game (`omni-set-2`)

`omni-set-1` (the color from the nearest top of TRELLIS) has lost the shading of a rich buffet and table: TRELLIS builds stripes of volume above the top of the table
 Omni is a straight door, and the nearest vertices of the strip were not found. In `omni-set-2`, color is taken along the normal line
Omni ([note](../../2026-11-ai-3d-pipeline/omni-colour.md)), crooked. Couples with `orig-set-14` from the same cameras:
the tabletop of a simple table at Omni is flat, without dark torn spots TRELLIS; bed, shelf, office and rich table —
flatly; there are no rivets on the seat of a rich stool, the Omni form does not have their volume.

User, 2026-11-04: "Yes, Omni" - the Omni form set is accepted instead `orig-set-14`. Sets
`furniture-omni-set-2`  `furniture-omni-set-2-city` is in `content-staging` and not yet included in the working content.

User, 2026-11-04: "Yes, turn on".  Mac includes `working-11`, the composition of `working-10` and `furniture-omni-set-2`.
