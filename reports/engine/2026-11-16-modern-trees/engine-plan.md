# Trees: engine improvements

Date: 2026-11-16.  1 and 2 tasks are built by 2026-11-17, the rest are project. User 2026-11-16 decided to start with the "engine: need improvements in the engine to accurately draw trees, so that the leaves and branches sway.".

The basis is [research](README.md) and [engine-inspection](research/engine_audit.md). Here we build, in what order and how we accept.

## Challenges

| № | What | Rationale | State |
|---|---|---|---|
| 1 | Data at the top of its GLB and the wind of the tree: trunk, branches, leaf | the tree swings like a tree, not like a bunch of grass | constructed 2026-11-17, [came out](tree-wind.md#2-what-was-built); clips - a separate task |
| 2 | Bilateral submissions | the card is drawn, casts a shadow and is visible to the rays on both sides without a copy; crown half as light | built 2026-11-17, [came out](two-sided.md): `"two_sided"` field recording material, spruce A - 26 759 triangles instead of 47 096 |
| 3 | Shadowing of the depth of the crown from the top, the lumen from the lamps and the sky | crown volume-readable | built 2026-11-17, [came out](crown-light.md#4-whats-built-and-whats-come-out): with 5 m and 2 m, the crown is readable in volume, the skylight and lamps are weak |
| 4 | A conflict over the material of his own meddling | trunk is body, foliage is not; tree in the wind does not lose collision | after 1 |
| 5 | Levels of detail, cut-off by size, dissolution when changing | forest for thousands of trees | price sample taken 2026-11-18, [price of forest and offer of levels](tree-cost.md#what-this-implies-for-levels); levels built by 2026-11-18, [came out](tree-lod.md): `"levels"` recording field, choice of height on the screen, hard change;  1 024 forest is cheaper on 4,1–6,0 ms frame. Cut-off in size, dissolution and your shadow level - further |
| 6 | Away imposter and script his baking | farwood | after 5 |

 1–3, 5 and 6 tasks – render and shader code, they are done Claude.  4 's task is the logic of the engine.

## Task 1. Data at the top and the tree wind

Built 2026-11-17: [what happened, the number of the rule and how different the project](tree-wind.md#2-what-was-built). `COLOR_0` it is not the downloader that reads it, but the file next to it.

### Data

 GLB carries `COLOR_0` (RGBA, 8 bits per channel, without gamma conversion). The downloader puts it in four free bytes of the GPU (`Resources::Vertex::color`) vertex, which are now filled with units in static mesh. The size of the top doesn't change. Mesh without `COLOR_0` gets the old units.

| Canal | Meaning | At the barrel | The branch | The leaf |
|---|---|---|---|---|
| R | branch weight: 0 at the trunk, 1 at the end of the branch | 0 | ground-growing | the weight of the point of branch where the card sits |
| G | branch phase, its own at each branch | 0 | branch-on | branch-phase |
| B | weight of leaf tremors: 0 at the stalk, 1 at the free edge | 0 | 0 | swells |
| A | openness of the crown: 1 outside, 0 in depth | 1 | placewise | placewise |

This is the layout of Crysis and Horizon: no branches and no textures. Channel A in 1 only reaches the shader; reads 3.

### Rule of the road

Material declares the mode field `"foliage": {"anchor": "tree"}`; the field is placed both bark and foliage of the tree. Previous `line` mode for beams is unchanged.

1. **Gun.** The wind is sliding downwards and the wind is sliding downwards. Height is taken over the entire mesh of the tree, not the material: bark and foliage at one point move equally, there are no gaps. On top is a slow, own swing, each tree has its own frequency and phase from the place.
2. **Branch.** Swings up and down and winds with R weight and phase G; the barrel (R = 0) is.
3. **List.** Trembling with B weight, phase from branch and card location.
4. **SUCK.** The running front comes at the place of a tree, like grass and bundles.

The same function works in the main aisle, in shadows and for the past frame, so shadows and motion vectors go behind the tree. The stock of the cut-off box is growing on the course of the new regime.

Item that has a `tree` interference does not get the old shift of the entire object from the wind.

### Standard of movement

The number of swinging trunk, branches and sheet for the tree 12 m and 30 m the performer finds in the sources and writes down the task to the code: frequency, amplitude, than the gust differs from the lull.

### Testing

Script without Blender collects a coarse spruce 12 m: a conical trunk, three tiers of branches, needles cards with their generated texture, the colors of the tops on the table. Several of these firs are put a layer of objects on the pilot's meadow. It's a test of movement, not a tree.

### Acceptance

- **Tests** rules on the processor: the root is; barrel length; the bark and foliage move equally at one point;  R = 0  B = 0 top only comes with a barrel; the box's stock covers the top in any wind; equal tics give equal response;  `line` mode responds as before.
- **Loader test:** `COLOR_0` it reaches the top, the medley without it gets units.
- **Shaders**  `glslangValidator` is used in all variants.
- **Sample frame** on Ryzen with foliage on and off: spruce is tilted at the peak of the gust, the shadow is tilted with it.
- **Clips** — a separate task after receiving the code: 5 m and 30 m, gust and lull, day; the user's eye view.

## Task 2. Bilateral submissions

Built 2026-11-17: [what happened and how different the project is](two-sided.md).

The material declares two sides of the `materials.json`: `"two_sided": "same"` or `"flip"`. The project was designed to read `doubleSided` from the glTF; this was refused so as not to change the print of the base and not to touch the ready GLBThe ones that are already carrying this flag. Such material of the mesh of the object is drawn without cutting off the faces in the main passage, depth and all shadows, with and without meslets. With `"flip"`, the normal side against the bypass turns to the eye in a pixel shader, with `"same"` it remains as at the top - so the card double was illuminated, and so writes spruce. In the rays, the alpha-check cycle does not miss the inverse edges of such material.

Acceptance – `own-glb-probe` test with one card instead of a pair and a pair of frames ate "couples of | cards two-way material": `same` coincided with a pair, `flip` – with a pair with its normals, shadow is in both rounds; shots of spruce coincided to the noise of the run, triangles in the crown half as much.

## Task 3. The light of the crown

Built 2026-11-17: [plan, method and what happened](crown-light.md). Shading on A takes all the light of the crown pixel, not just scattered, as was the plan: the first run showed that the scattered light at noon is a tenth of the light.

## Challenges 4–6

Designed after the test price for spruce and acceptance of 1–2 tasks: the number of levels, thresholds and budget depend on the measurement. Price sample taken by 2026-11-18: [forest](tree-cost.md) and number suggestion for the task 5.

The 5 task, the first part - the levels of detail - is built 2026-11-18: [project, numbers and clips](tree-lod.md). Your mesh announces up to three rougher levels. The engine once per frame selects the level by height of the object on the main view screen with hysteresis 10 % and draws it in all aisles; the rays take the roughest level. Cut-off in size, dissolution in change and their shadow level remain.
