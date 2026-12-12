# Modern Trees: A Study

Date: 2026-11-16. Status: Study completed; first user decisions – in the 8 section, engine improvements started.

This is a study to step B5 [landscape-plan](../../../docs/landscape-plan.md) ("Forest shells are replaced by real trees"). It continues [world-study](../2026-11-12-world-detail/README.md), [leafy](../2026-11-14-living-foliage/README.md) and [grass-system](../2026-11-14-grass-system/README.md) and closes the gaps in trees.

What we build in the engine and in what order — [engine-work](engine-plan.md).

Detailed reports (in English, with links to sources and lines of code):

- [`research/original_trees.md`](research/original_trees.md) — dictionary; leaflet [`silhouettes.png`](research/original/silhouettes.png), [`pilot_map.png`](research/original/pilot_map.png), [`island_map.png`](research/original/island_map.png);
- [`research/engine_audit.md`](research/engine_audit.md) — what the engine can do, code;
- [`research/tree_tech.md`](research/tree_tech.md) — how Trees Are Built in Modern Games;
- [`research/assets_tools_reference.md`](research/assets_tools_reference.md) — ready-made CC0 materials, free tools, breeds with numbers.

## Summary

1. **"The original" woods are the trees.** In the world's mesh sewn the same two models that stand for objects: 306 large leafy and 546 oils. Just on the island 2 344 trees, of which 852 in the mire of the world. The task "of replacing" the shells is to "replace the 2 344 of the eight species".
2. **We build the tree ourselves Blender:** trunk and two orders of branches geometry, crown of tightly cut cards of branches from its atlas. Ready CC0-tree of the right breed and no game weight; bark and leaves in CC0 are.
3. **The engine is missing five things:** levels of detail with an imposter, wind for wood, bilateral materials, data at the top (branch weight, crown shading) and separate trunk collision.
4. **The darkness of the forest is now held on the crowns of the original.** They give the sun’s shadow, far shadow, contribution to GI and fog. The new crowns must give the same, otherwise the forest will turn bright.
5. **Price unmeasured.** Triangle budget and level change thresholds below are sentences, not numbers from sources. The first step is to test the price on one breed.

## 1. Goal

The trees of the island look like real: readable rock, volumetric crown, branches, bark, movement in the wind, light through the foliage. This is what the user has decided to do with 2026-11-12 and 2026-11-13:

- spirit, design and gamma of the original; small details are not repeated;
- darkness of the forest and visibility for play;
- trails, sites and quests on site.

## 2. Reference

### Original trees

| Type | How much (objects + the world's messes) | Size |
|---|---|---|
| el | 598 + 546 | height 12 m, width 11 m, barrel 0,7 m |
| Tall spruce, 4 mesh | 215 | 14 / 20 / 29 m, crown - upper third, width 5–11 m |
| Group of firs (9 trunks in the mix) | 67 | 20 m |
| Large leafy | 111 + 306 | height 31 m, width 27 m, barrel 1,9 m |
| Small leafy | 175 | height 12 m, width 5 m |
| Old half-naked leafy | 9 | 20 m |
| Dead tree | 31 | 20 m |
| naked seedling | 286 | 5 m |

Other than these: 139 stumps, 117 logs, 1 652 bush 11 mesh.

- **Conifers 61 %.** The deciduous predominate only in the dark forest in the northeast, near Sekoba Farm and in the ritual forest.
- **All the foliage - cards with an alpha mask.** A tree is worth 75–350 triangles; crown of large leafy - exactly 96 triangles.
- **Embroidered trees scaled,** items - no: crown width of sewn hardwood 15 / 25 / 31 m (10-th 50 and 90 percentiles).
- **Crohns cover a little ground:** 26 % island land, 36 % on pilot. The bottom card under the crown hangs at 8,6 m, the top at 18,4 m (medians).
- **Gamma yellow-olive, blue almost no.** Needles (33, 40, 8), hue 73°; foliage (51, 54, 1), hue 61–63°; bark ate cold gray-brown (93, 81, 75), bark of deciduous warm (74, 64, 45).
- **Game:** bark, collision, no leaves; bushes and seedlings. No trees, the only special object is the gallows tree. 456  2 959 track points lie under the sewn crowns, 37 - closer to 2 m to the trunk.

Pilot (forest and road to Onara farm): 299 trees, of which 255 conifers; 153 smother; 140 bushes; 46 trees per hectare of land and 128 per hectare under crowns; to the nearest neighbour 3,2 / 6,6 / 12,2 m.

Not measured: view on the screen, which sewn trees cover the rocks and edge of the world, other worlds.

### A real forest

- **The large leafy original reads like a single oak tree,** not like a forest tree: the width of the crown is almost equal to the height. The forest beech has a crown about half the height, below 12–17 m of pure trunk; a single tree has a crown diameter - 19–21 trunk diameter.
- **Old beech forest:** 196–479 trunks per hectare, height 34–41 m, 9–23 wood per hectare thicker 80 cm.
- **Under the closed canopy near the ground 1–3 % of light** (prior study). The original canopy will not close: 26–36 % of the land under the crowns. Its darkness is the thick shadows of large crowns and fog, not the closed sky.

The size of the tree, the size of the tree, and the [report](research/assets_tools_reference.md). Part of the lines (oak, birch, hawthorn) is based on Wikipedia, no growth charts were found.

## 3. How other projects handle this

- **Design.** The trunk and two orders of branches - geometry. Crohns are cards of whole branches from one atlas, cut in outline in 6–8 vertices: pruning reduces the painted area from 69 to 52 % of the rectangle. One bark material and one atlas per rock, two drawing challenges. Separately modeled leaves - the Nanite (300–500 thousand triangles per tree in Fortnite), it is closed to us.
- **Weight.**  Fortnite trees to Nanite — 10–20 thousand peaks;  SpeedTree library for real time – 1–12 thousand triangles.
- **Levels of detail.** Each level has fewer cards, but they're bigger so the crown doesn't thin out 40 / 15 / 6 % cards  80 / 70 / 60 % of area. Next is the semi-octahedral imposter: a grid of 8×8–12×12 species by 128–256 pixels, color with alpha and normal with depth, mixing three species. Each level change is a dissolution by noise, not a leap.
- **Crown view.** Normals are transferred from the shell of the crown so that it is illuminated as a volume. Light against the sun with a thickness map. Shadowing of the depth of the crown is baked into the top. The shade changes from copy to copy. Mip levels retain alpha coverage.
- **Wind.** Three levels: tilt of the trunk with preservation of length, swing of branches, shaking of the leaf. Data is stored in vertices in four proven ways, from a single vertex color (Crysis, Horizon) to baked texture of the simulation (Fortnite).
- **Shadows.** Separate simplified still mixes of shadows, one level per cascade so the shadow doesn't jump.
- **Tracing.** Alpha checks on leaves are avoided. Opacity microcards reduce tracing in Indiana Jones from 7,90 to 3,58 ms (RTX 5080).
- **Number of options.**  Megascans: 10 forest, 4 field, 8 young, 5 seedlings. Witcher 3 — around 20 rocks in the world.

The traps that teams write about:

- the imposter is illuminated differently than the impediment;
- crown thins away due to loss of coverage in mipas or, conversely, sticks together in solid cards;
- leaves are lubricated by smoothing if the vectors of motion are not aware of the wind;
- shadow jumps when level changes;
-  Apple GPU pixel rejection road: it is kept in the depth prepass.

Not confirmed by primary sources: Horizon Zero Dawn numbers, the author's imposter parameters, the rejection price for the method Apple GPU. For the trees Witcher 3, Kingdom Come, RDR2 and remake of Gothic primary data was not found.

## 4. Engine capabilities

| Possibility | State | What a tree needs |
|---|---|---|
| Examples of one mesh, indirect drawing, mellets | eat | — |
| Cut-off to GPU (pyramid, HiZ) | partially: the mixing of the object - one cluster, the tree is drawn whole or in no way | branch-clusters |
| Drawing range, cut-off by size | no, all to 1 km | screen-size |
| Levels of detail, dissolution | no; the only precedent is hair | 3–4 level and dissolution |
| Imposters and their baking | no | baking script and shader |
| Alpha test, hashed transparency under TAA | eat | — |
| Depth passage | partly: only shields HiZ | pre-pass alpha |
| Bilateral submissions | no: The cards are duplicated in the content | double-deal; the crown is twice as heavy in all passages |
| Preserving coating mips | tool-wise | — |
| Your normals from GLB | eat | — |
| Color of the top, tangent, second UV | no in the loader; at the top of GPU 4 free bytes | wind weight and crown shading |
| Light through the leaf | partially: only the sun, one shade | thickness map - based on the test result |
| Wind at the tops | partially: the rule is built under bundles, without branches supports | tree-line; the shadows and vectors of movement will receive itself |
| Shadows of moving foliage | is (VSM, cascades, far radial shadow) | canopy |
| Tracing and GI foliage | eat: leaves alone, alpha cycle on the candidate | measurement; if necessary, an opaque deputy |
| Conflict | partially: the whole pictured mesh or nothing; no rocking objects | stem-body |
| Cutting sewn trees | partially: there is a site editing tool, there is no script | script |
| Baked placement | no; layers cannot be scaled | scale-list |
| Measurement of price | eat (`perf-content.sh`, `perf.sh forest`) | forest |

Important from the code:

- Materials sewn crowns do not give collision, so their removal does not change either permeability or vision NPC. Sculpted trunks (56 thousand triangles of the cortex) - collision.
-  GI rays, once in the foliage with an alpha mask, let the second ray through it: the canopy is partially transparent to the light of the sky.
- Replacing 16 with tree mixes via `meshes.json` is the shortest path to the first frame, but swinging objects will keep the old shift of the entire object and remain collision-free.
- The grass system is not a system of instances of mixes. It is suitable for the accounting of cells and rings and the summation of the earth of a piece.

## 5. Materials and tools

| What | Than | Observation |
|---|---|---|
| Cora | ambientCG `Bark001–016`, section of the Poly Haven (24 set cortex) | CC0 |
| Leaves and needles | their twigs in Blender of leaves and needles ambientCG and Poly Haven, their atlas | there is no ready-made CC0-atlas of beech, oak or horn branches; it's the biggest job of its kind |
| Card trimming | Atlas2Mesh (GPL-3) or script | — |
| The skeleton of the tree | Sapling Tree Gen 1.0.0 (GPL-3, Blender 5.2+), spare-fork MTree 5.6.0 | levels of detail are not made; launch without windows not checked |
| imposter | baking-script | there is no supported open source tool |
| Kicks, roots, dead trunks |  Poly Haven (41–340 thousand triangles) with simplification | CC0 |

Not good:

- **Megascans** —  2026 free again since November, but asset distribution is still banned; the condition is verified by the Fab short page, not the full license text.
- **The Grove** — paid, prohibits the distribution of grown models.
- **SpeedTree** — subscription.
- **Whole trees Poly Haven** — movie weight (0,3–17 million triangles), the required breeds are not available.
- **ShareTextures and Textures.com** — banishment handout kitty.

GPL the instrument does not apply to the model; this is worth checking for Sapling before the first Asset commit.

## 6. Approach

### Tree

- **Breeds of the first set - by types of original:** spruce, tall spruce, large leafy (A)small, leafy, dead tree, a seedling.  3–4 version of the view; trees near the road and in the fields - a separate version with a low crown.
- **Near-level: 15–30 thousand triangles** (offer, checked by a breakdown of the price,)then three levels and imposter.
- **Gamma is the original:** yellow-olive foliage, cold bark spruce, warm bark of deciduous.
- **Method of working on the breed** —  `object-design` and `blender-3d`: plan sheet, concept, skeleton, branch atlas, levels, imposter baking.

### Order of steps

1. **Sample price and view of spruce** (her 1 144 from her 2 344). One breed, only near level, replacing the meddling of objects through `meshes.json` at the pilot's site. Measurements: `perf.sh forest` frame, redrawing, canopy in VSM, trace. The result is a triangle budget and the answer to whether bilateral materials and depth prepass are needed immediately.
2. **Engine, without which there is no view:** bilateral mode of the material, the color of the top in the loader, the wind mode of the tree.
3. **Engine, without which there is no forest:** dissolution detail levels, size cut-off, imposter.
4. **Empty trees:** the script cuts them out of the pilot pieces and places them in the same places with the same scale; stem gets a separate body. The placement is one to one with the original; the scaling up of a separate decision after.
5. **Other breeds and bushes** on the pilot, then the island.

 2–4 steps – render code and tools of the view, they make Claude.

### Risks

- **Darkness.** Real crown is less likely than 96 solid triangles and will let more light through. What to answer - the density of cards, baked shading or fog - will show the sample.
- **Cost.** 255 coniferous pilots in 20 thousand triangles without levels - about 5 million only in the main passage;  `forest` draws 0,62 million on all passes.
- **Mac.** The pixel rejection on M1 Pro is not measured.
- **Size of large leafy.** Crohn 27 m at a height of 31 m - proportion of a single oak; in the forest, these trees are in 6,6 m from each other. Whether to keep it literally is a matter of design.

## 7. Acceptance

View takes the user eye on clips, not stop frames.

- **Clip of the pilot's forest pass** day and night, from the same cameras, a pair of frames "the original | ours".
- **Clip of approach to the tree**  200 m to 2 m: Level changes and imposters not seen as a leap.
- **Clip of the wind**  5 m and 30 m: trunk, branches and sheet move differently, shadows follow them, no smoothing tails.
- **Darkness:** the brightness of the ground under the crowns on the pilot's cameras is not higher than in the original, more than by a specified fraction; we assign a share after the test.
- **Cost:** `perf.sh forest`  RTX 3080 within the budget that will give the sample; line-by-line Mac.
- **Game:** `world_walk_check.py` pathless; field-barrel; NPC they see through the leaves as before.

## 8. Decisions and questions

User, 2026-11-16:

- **The first breed is spruce.**
- **The large leafy remains a spreading oak** 31 × 27 m, as in the original.
- **Start with the engine:** leaf-swinging — [engine-work](engine-plan.md).

Open:

1. **Breeds.** Take the original as it is, until decided otherwise.
2. **Placement.** First one to one with the original, thickening - a separate solution then.
