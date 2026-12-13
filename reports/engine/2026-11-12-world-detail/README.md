# Detailing the World: Research and Proposed Course

Date: 2026-11-12. Status: Study completed, user answered questions the same day ([decision](#user-decisions-2026-11-12)). Course accepted and conducted in [landscape-plan](../../../docs/landscape-plan.md); this document remains the justification.

The user’s question: how to make the geometry of the world more detailed and how to make the whole map more realistic and beautiful; what of this and what order do we do.

How it was done: six branches by source (representation of the earth, the path "mesh → SDF", dense geometry, vegetation, earth materials, experience of remasters), code engine audit and census of the current Khorinis. Raw notes of branches with sources - in [`research/`](research/), census scripts - in [`census/`](census/). Key statements are verified with code and primary sources; what's not confirmed, marked.

## Summary

1. **Khorinis is a world of cliffs, not fields.** Land with land and rock around 0,77 km². The surface of the rocks 1,20 km², land 0,44 km². 62 % surfaces of rocks steeper than 60° or hanging. The map of heights, on which almost all the great open worlds stand, covers only the earth; she can't take the rocks.
2. **Earth in 100 is less than modern.** 0,082 triangle m², rib 4,5 m.  Horizon has a grid pitch of 0,5 m, it is 8 triangles per m².
3. **38 % triangles of the World - Forest "Shells"**: crowns and walls of woods, sculpted with a mesh. This is the 2002 of the year. The real forest is a separate system of specimens.
4. **I do not recommend a solid SDF landscape as a stored source.** No dense RPG with a hand-held world is worth it; at the step 0,25–0,5 m, it rounds the shape, loses the sweep and blurs the boundaries of materials, and the main difficulty is a sign on an open mix. I suggest: **source is a mesh, SDF is a tool** for local volumetric operations (shaft tunnel, crosslinking, funnels). This is consistent with the already accepted hybrid for destructibility. Choice on the rocks confirmed by pilot.
5. **The details don't make the triangles of the earth.**  Bluepoint (Shadow of the Colossus, Demon's Souls) old geometry - dummy, collision intact a picture is made by tens of thousands of copies of rocks, decals and large maps of hue. Order of return: light → vegetation → earth materials → rocks by meds → density of the earth.
6. **LOD — hierarchy** on our meslets (library meshoptimizer, MIT). The top of the hierarchy is the far ring, that is, HLOD from the 8 streaming point. Full Nanite is not required.
7. **The engine will first rest in the load, not in the frame**: the world is read and glued together, physics is one body out of a mess of drawing. It repairs before any density.
8. **Course - two tracks.** "Engine" (performers): loading pieces, separate collision, budget publication, transfer of objects and check of passability  LOD. "View" (Claude): Pilot on the 4×4 section of a full set, acceptance on the clip, then circulation on the areas.

## Purpose and framework

- The "goal: Same Gothic, better done.". The layout, landmarks, trails and lines of sight of the original remain; modern ([pipeline](../../../docs/remaster-pipeline.md)).
- Iron: RTX 3080 10 GB 1440p, 60 staff;  Mac M1 Pro preview below.
- Team: One developer and agents. Tools are free and local, all from scripts.
- Long-range goals that the course should not close: three regions in one world, panoramas without cutting, destructibility (funnels, walls), geometry ×4–×16.

## 1. The Standard and Our World in Numbers

Census – `NEWWORLD` converted database without its content, scripts in [`census/`](census/), full tables in [`research/world_census.md`](research/world_census.md). Classes of materials are given by name rules, this is an approximation.

| What | We have | Reference | Source of reference |
|---|---|---|---|
| The Triangles of the World's Misery | 473 502 in 403 piece | — | — |
| Land density on land | 0,082 triangles/m², rib p50 4,5 m | step 0,5 m ≈ 8 tr/m² | Horizon Zero Dawn, GDC 2017 (slide-retelling) |
| Rock density | 0,082 triangles/m², rib p50 2,7 m | rocks – individual mesh, hundreds of thousands of triangles per scan (Coastal Cliff 01: 866 thousand per 92 m) | Poly Haven |
| Man-made in the midst of world | 0,64 triangles/m², rib p50 1,0 m | — | — |
| Density of the texture of the earth | about 100 pix/m (512², DXT1) | up to 1000 pixel/m on camera | Far Cry 4, GDC 2015 |
| Triangles in the frame | 0,68 million (harbour, Ryzen) | 2–6 million 1440p | branch-assessment, not frozen |
| Trees | 1 643 the average 150 of triangles; plus the sheaths of the forest in the midst of world | about 40 large trunks per hectare in an old beech forest | forestry work, see para. [`research/vegetation_scatter.md`](research/vegetation_scatter.md) |
| grass | 2 479 plants, "grass, ferns across" the island | hundreds or thousands of shoots pasture-land | there |
| Light under the canopy of the forest | not-as-as-a-name | 1–3 % day-time |  2020 study, ibid |
| Sloping of the slop | — | 35–40°; hillside 41° | geomorphology, [`research/remaster_precedents_workflows.md`](research/remaster_precedents_workflows.md) |

What the census showed:

- **Square.** Dimension 1,55 × 1,71 km. It's water in plan 0,94 km², seafloor 0,62 km². Land with land and rock 0,77 km² cell-wise 1 and with the buildings 0,81 km².
- **The ground is flat, the rock is steep.** Earth: 66 % of the area is 15°, 93 % is 30°. Rock: 35 % in the 60–90° band, another 27 % tilted outward or overhanging.
- **One layer or more.** On the 1 m grid, 91,1 % of the natural land surface has one surface layer, 8,9 % has two or more with a gap of over 2 m. Of the 68,5 thousand multilayer cells, only about 10 thousand are associated with cave materials; the rest is the ledges of cliffs and rock above the forest. U `OLDWORLD` layer-by-layer 93,2 %, y `ADDONWORLD` on 83,9 %.
- **The forest is half-painted.** 177 582 triangle (38 %) carry materials of crowns, bark and branches. The biggest `NW_NATURE_TREE_04`, — 29 thousands of triangles in 34 m² on 1,32 km² surface.
- **Pieces are unequal.** Median 120 triangles per piece, p90 — 3 362, maximum — 15 762.
- **Facilities.** 23 288 vob' 12 479 with a mix: 1 643,  1 652 bushes, 2 479 plants, stones 708.

Conclusion for the selection of the view: the elevation map is good for 0,44 sq. km. of flat land and not suitable for 1,2 cliff. Everything that makes the island recognizable - cliffs, ledges, caves - lies outside it.

## 2. How other projects handle this

### 2.1. Representation of land

- **Altitude map – the standard of big worlds.** Horizon Zero Dawn: 0,5 m at countdown, about 4 MB per km². UE5 Landscape, Far Cry 5, Witcher 3 — same with different circuits LOD. Cliffs, caves and canopies everywhere make separate meds or holes in the map of heights; junction visible, hidden.
- **Voxels and SDF - for digging games.** Roblox, Teardown, Deep Rock Galactic, Enshrouded, Valheim. They are rough, sharp man-made forms they have weak. The leading engine Roblox refused SDF data with normal;  Voxel Plugin: Keeping worlds small.
- **Hybrid "static mesh, and at the point of impact - SDF" in the released games was not found.** Valheim elevation-mapping; revisiting was the main source of lags until the 2021 reworking of the year. Helldivers 2 it holds funnels, but the method is not described.
- **Mixture worlds without altitude maps** (Elden Ring, Souls, Elex) technically undocumented; there are no reliable sources.

Traps: the junction of the map of heights and mesh; voxels - memory, LOD seams, loss of sharp shapes; the cost of re-use of the application.

### 2.2. The path "our message → SDF → mix pieces"

- **Difficulty in sign, not distance.** OpenVDB for sign conversion requires a closed surface; for open mesh gives only an unsigned field. The number of windings (Jacobson 2013, Barill 2018) suffers holes, but on the open sheet of earth comes out fractional. Recipe: close the ground with a "skirt" to the bottom, and patch the gaps at the entrances to the caves with your hands.
- **Buildings remain insurmountable** and voxel games. Thin walls and surfaces with transparency in SDF do not go.
- **Back in the mix:** dual contouring it keeps the edges, surface nets rounds them. Offline assembly - on pieces with overlap in voxel, then simplification with fixed tops on the borders.
- **Permission** (branch assessment, not measured:) 1 m loses leadges;  0,5 m in general and 0,25 m in the trails and entrances. The storage facility 4 km² — 0,6 GB 0,5 m Only at the assembly stage.
- **Cost:** I'm losing my copy; materials are transferred from the nearest original triangle, the boundaries of materials become soft, the paths are blurred.
- **No SDF:** displacement splitting accurately stores the sweep and gameplay, but does not give volumetric operations.

### 2.3. Dense geometry and LOD

- **Nanite** — hierarchy of clusters by ~128 triangles, selection of level by mistake on the screen, software rasterizer for small triangles, visibility buffer, page streaming. 14,4 byte per triangle on the disk (documentation Epic). Weaknesses: foliage, displacement, fine geometry.
- **Open parts.** meshoptimizer (MIT) contains cluster partitioning, simplification with fixed boundaries and single-file `clusterlod.h` for continuous LOD. NVIDIA `vk_lod_clusters` (Apache-2.0) — render-in-the-box. In Bevy, one person did this for about a year part-time; the most difficult thing was the quality of the hierarchy, streaming there is still no.
- **Minimum option** — hierarchy of clusters on hardware shaders of mesh or on a cut-off in a computational shader with indirect rendering, without a software rasterizer and a visibility buffer.
- **Displacement.** Tessellation in the frame in UE5 is unstable with 5.4, displacement of Nanite on the landscape - with open errors in the frame 5.8. Epic he himself suggests baking the displacement into the mesh in advance. Parallax is suitable for relief smaller than about 2 cm (branch estimation).
- **Tracing.** Cluster structures of acceleration are only available NVIDIA. Remedy  Alan Wake 2 left the usual structures for statics: cluster traced at 0,5 ms slower.
- **Classic** — discrete levels per mix with smooth substitution under smoothing by frames; for the objects.

### 2.4. Materials of the earth

The main source is the Activision Earth Report Call of Duty (Etienne, SIGGRAPH Advances 2023), read in full.

- **Layers.** Instead of a mask per layer, one material per top (byte of index plus hue map), up to 256 layers; the pixel mixes four adjacent vertices on height masks. Textures of transitions are replaced by mixing two materials in a shader.
- **Roads** — spline.
- **Repeats.** Random rotation of texture to the top (up to 4 of layer samples), same texture on a large scale at a distance, hue maps. The open alternative is Mikkelsen’s hexagonal laying (JCGT 2022), which is already in the engine.
- **Cool surfaces.** Projection on two planes (Quilez) is cheaper than three-plane: 2 sample instead of 3.
- **Mix-to-ground joints.** The tops of the mesh attract to the height of the ground, the contact mesh mixes the color of the earth; normal in the world axes on both sides, otherwise seams across the world.
- **Virtual texture** (Far Cry 4, Call of Duty) decides the price of the shader and the joint, but is projected from above and works only where the surface looks up. For a world of a few km² scoot rock optionally.

### 2.5. Vegetation and crumble

- **Regular placement.** Horizon builds density maps from the world’s data and turns them into points on GPU: the result is repeatable; the slides are called 250 μs, but it is unclear what exactly. Far Cry 5 pre-positioned in Houdini, according to environmental regulations.
- **grass.** Ghost of Tsushima generates separate blades of grass on GPU, with smooth level changes. The exact numbers of the report in open sources are not confirmed.
- **Trees.** A forest of flat cards without optimizations paints out a 8–15 pixel once; cut-off on GPU, depth prepass, hashed transparency, composite LOD and octahedral imposters reduce this to 1–2 (secondary source). Nanite Foliage  UE 5.7 is experimental.
- **Wind and shadows.** Top animation resets virtual shadow map cache. They are done as follows: the wind is turned off beyond the threshold, in the passage of shadows it is simplified, the low grass does not cast shadows. For smoothing the frames of the foliage should write vectors of movement with the wind.
- **The dark forest is a closed crown**, not a thick undergrowth. The visibility of the game is maintained.

### 2.6. Remasters: layout and collision

- **Demon's Souls (Bluepoint, 2020):** the layout and arrangement were not touched, the "boundaries of the collision did not change"; Houdini he collected land and replaced models. Teams are significantly less than 100 people.
- **Shadow of the Colossus (2018):** source-coded; old geometry is "a detailed dummy". Details - specimens of rocks, decals, large maps; at one level greater than 50 000 instances.
- **Halo Anniversary (2011) — warning:** new image parted with old conflict.
- **Gothic 1 Remake (2026):**  10–15 % higher according to the producer (other sources call 20 % and 10–30 %), no download areas, Nanite. How to reassemble the relief, not published.
- **Black Mesa:** the reworking of Xen on a larger scale is one of the reasons for the many years of delay.
- **Passage check** remasters not published. From related: bots that walk routes and report getting stuck (The Division, GDC 2019), comparison of images with a reference.

### 2.7. Tools and licenses

| Tool | For what | License, restrictions |
|---|---|---|
| Blender 5.x, volume nodes (Mesh to SDF Grid, SDF Grid Boolean, Grid to Mesh) | localization | GPL, locally, scripted |
| OpenVDB / NanoVDB | field conversion | MPL-2.0 (from the memory of the branch, check) |
| meshoptimizer, `clusterlod.h` | simplification, blocklets, hierarchy of clusters | MIT |
| Manifold | boolean operations over mesh (needs a closed entrance) | Apache-2.0 |
| A.N.T. Landscape, Hydra | masked Blender |  Blender /Open Addon |
| EZ-Tree | tree-maker LOD | MIT |
| Poly Haven | rocks | CC0, you can put it in a repository |
| Megascans on Fab | rock-scan | free 2026-11-05;  Fab license is the same, raw assets can not be put in an open repository - our closed pack scheme remains |
| Gaea, World Machine, Houdini Apprentice | erosion | free versions are not suitable: non-commercial, with a limit 1024², automatous |

## 3. Our engine's capabilities

Complete audit with files and lines — [`research/engine_audit.md`](research/engine_audit.md). Checked by code selectively: download, baskets, physics, flags.

**What is already there and being reused:**
- rendering is controlled with GPU: Pyramid cut-off and depth in the computational shader, indirect calls, repetitive interferences go in instances; work-on Metal (`visibility_pass.comp`, `drawcommands.cpp`);
- the landscape is already divided into mellets on the 64 vertex, on the cluster on the mellet;
- residency of pieces with hysteresis and budget of works per frame (`chunkresidency.*`);
- textures by screen size under the video memory budget (steps 1–4 [texture](../2026-11-10-texture-mips/README.md));
- hexagonal stacking against repetitions, is included on the material;
- `world_edit.py`,  `vobs.d` layers, layout scripts, comparison of sets price `perf-content.sh`.

**The gaps, in the order in which they will begin to interfere:**

| # | Gap | Location | When it comes |
|---|---|---|---|
| 1 | The world is read and glued together; pieces - glTF, parsing at each package | `worldchunksruntime.cpp:533`, `world.cpp:141` | ×4: +2,9 from download, ×16: +13,5 with |
| 2 | Physics is a single Jolt body out of a drawing mix; another conflicting factor cannot be substituted | `dynamicworld.cpp:221` | ×16: 3 warm-assembled |
| 3 | Packaging of the near ring synchronous, publication of the far without budget | `worldview.cpp:246-290,433-446` | ×16: teleport 1,2 s, junction 26,6 ms |
| 4 | Everything stands at absolute heights: path points (beam down from the recorded position), vob's, layers, census of objects | `wayheights.cpp:304`, `harbour_life.py` | squander |
| 5 | No LOD, attenuation and cut-off range; far ring - 359 from 403 pieces | `camera.cpp:168`, `vob.cpp:327` |  GPU memory and Mac |
| 6 | No vegetation system: each plant is vob, wind on processor, limit Jolt 65 536 tel | `visualobjects.cpp:823`, `collisionworld_internal.h:144` | thickness |
| 7 | Material of the earth: one per triangle, top of 36 bytes without weights; no mixing, macro cards, plane projection, parallax | `resources.h:84`, `main.frag` | repetitions and hard boundaries |
| 8 | Basket numbers 16-bit, silently cropped; linear | `drawbuckets.cpp:22` | several levels per piece, many unique mixes |
| 9 | Trace turns off streaming landscape and merges it into two acceleration structures | `world.cpp:149`, `rtscene.cpp:245` | when `-rt 1` will become silence on PC |
| 10 | Only DXT1/3/5; format limits (numbers float up to 2^24, 65 535 positions in your own way) | `pixmapcodecdds.cpp:51`, `worldchunks.cpp:26` | material; ×64 |

Tessellation is only available in water and is turned off on Metal (`mtdevice.mm:549`). Mac he's working on his own backend Metal engine Tempestnot through MoltenVK. Shaders are included everywhere except macOS.

The audit item "the textures of the second ring are always full" is outdated: after the steps of 1–4, the level is selected by the size on the screen. The texture gap left the formats BC4/5/7.

## 4. Proposed decisions

### 4.1. Source is a mesh, SDF is a tool

The world kept is a mess of pieces. The original bag is a dummy layout, like the Bluepoint. SDF applied locally, to closed areas of the rock volume, where a volumetric operation is needed:
- tunnel of an abandoned mine and cross-linking;
- funnels and breaches (already accepted hybrid: a mesh until hit);
- if necessary, reassemble a separate rock.

The result of the operation returns to the meddling. So there is no common task of the sign, the sweep is intact wherever the surface is not touched, and the work goes in sections.

Why not a solid SDF: the case 2.1–2.2. Why Not A Heights Map: Section Numbers 1. The earth is treated as a "almost a height map" inside the mesh: subdivision and displacement in height, a funnel in the ground – a shift of the tops.

That's narrower than the "SDF landscape" of the solution 2026-10-31. If the user meant solid SDF, the pilot decides the question: on the same rock, the refined mesh and SDF reassembly 0,25 m are compared.

### 4.2. Density budget

The November 10 stress test kept the frame on RTX 3080 to ×16, that is, up to 7,6 million triangles of the world meddling; formats are whole up to the same limit. Proposed allocation for Khorinis:

| Class class | Current | Goal | Triangles |
|---|---|---|---|
| Earth, 0,44 km² | rib 4,5 m | step 0,5 m, 8 tr/m² | ~3,5 million |
| Rock, 1,20 km² | rib 2,7 m | step ~1 m, 2 tr/m²; small-form - specimens of rocks | ~2,4 million |
| Man-made in the midst of world | 143 thousand. | ×4, plan-line | ~0,6 million |
| Forest sheaths | 178 thousand. | vegetate | 0 |
| Totally disturbing the world | 0,47 million | | ~6,5 million |

This is a guide for the pilot, not the norm: the real price will show `perf-content.sh`.

### 4.3. LOD: one hierarchy, its top is a distant ring

- **Landscape.** When converting the base, a hierarchy of clusters is built on the 4×4 tiles of the piece (meshoptimizer). Level is selected in the same visibility pass by mistake on the screen. Rough levels are always resident and replace the current far ring; petty-small come with neighbor. This closes the 8 point of the streaming plan without a separate pipeline line HLOD.
- **Facilities.** Discrete levels per mesh, cut-off size on the screen, smooth substitution. Trees are imposters.
- **Shadows** they make the same choice with a more serious mistake.
- **Mac** and it's going the same way: cutting off in the computational shader and indirect rendering is the main way.
- **Backup option**, if the hierarchy on our smooth mesh comes out bad: discrete levels on the tile with fixed boundaries.

### 4.4. Collision and surface tolerance

- The collision gets a **snag** separate from the rendering: the rough level of the new geometry with an error of no more than ~5 cm on the passable.
- The new surface on the passable ground is kept in **±0,3 m** from the original; trails, sites and places of quests are fixed with masks. The limit is proposed, it is selected by the user.
- Before any surface shift - **transplanter** (track points, vob's, layers, objects) and **patency-check**: deviation of altitudes at points, length of paths between pairs of points on the old and new mesh, histogram of slopes, bot on routes of routine.

### 4.5. Materials of the earth

- At the top of the landscape - up to four materials with weights; pitch-mask.
- On steep and in caves - a projection on two planes.
- Large hue map and texture repetition at large scale at a distance; hexagonal laying only on "bundle" layers, not on pavers.
- Paths – decals on spline instead of textures of transitions.
- Rocks near the earth mix its material; world-axis.
- Parallax is only paving stones and dirt, with attenuation over distance; the larger relief is baked into geometry.

### 4.6. Vegetation

- Separate instance system: cell buffers, cut-off and LOD on GPU, imposters in the distance, wind in the top shader with motion vectors.
- Trees, bushes and a large scatter **pre-baked** according to the rules (slop, height, material, proximity of the trail) with masks of prohibition: trails, clearings, lines of sight of the original.
- Grass and small stones are generated in the frame around the camera.
- Forest shells are replaced by real crowns. Darkness of the forest is determined by the closeness of the crowns, the reference point 1–3 % of light near the earth. This changes the type of forest and requires user consent.

### 4.7. Tracing

We only have rays from samples of reflected light. They will have enough of a rough level: the structure of acceleration on the tile, from the upper levels of the hierarchy, with streaming. Without it, `-rt 1` default and streaming are incompatible.

## 5. Course

Dimensions - an estimate in the usual letters (S - days, M - up to two weeks, L - two or four, XL - more). Each step is a separate task with its own note, if you take a new one.

### The Engine "track"

Regular route performers; rendercode — Claude.

| Step | What | Size | Ready when |
|---|---|---|---|
| D1 | Census of the area in the repository: triangles, area, materials, layers, vob's by set of pieces or polygon from the (site [`census/`](census/)) | S |  1 partition numbers are reproduced by one command |
| D2 | Transplantation and passability: the transplant tool and a set of checks from 4.4 | M | on the unaltered world of zero deviations; on the `stairs-3` edited set, the report shows deviations only at the stairs |
| D3 | Binary-format pieces, reading only the near ring, a few disturbances per cell, without gluing the world together | L | reading chunks of ×16 stress set fits into the present time ×1; `load_rewind`, `check_walk` green; old preservations loaded |
| D4 | Then he will be (a snatch,)then a snag | M | the rays and objects in the test environment match; warm assembly on ×16 as on ×1 |
| D5 | Publication in the frame budget, packaging the near ring outside the main stream, 32-bit basket numbers with search for O(1) | M | ×16 no frames longer than the threshold of the flyby test bench |
| D6 | LOD: hierarchy of landscape clusters, level selection, level streaming, top as a far ring; leveling and cutting off | XL | the pair of panoramas "now \| LOD" adopted; skid-over; triangles and GPU memory below; Mac measured |
| D7 | Tracing with streaming: structures of acceleration on tiles from the rough level | M–L | `-rt 1` and streaming works together;  GI footage in clearance |

D1 j2 you need a pilot and go first. D3-D5 Stress test order parallel to the pilot. D6 I need to get to the pilot 4×4 he doesn't need a piece. D7 - before `-rt 1` silence.

### Pathway "View"

Claude, pipeline; each session begins with a short note.

| Step | What | Size | Acceptance |
|---|---|---|---|
| V1 | Pilot section of the 4×4 piece: selection, design sheet, reference photos, criteria | S | site and criteria agreed with the user |
| V2 | Geometry: the Earth by subdivision and displacement; on the rock two candidates - the refined mesh and SDF-reassembly 0,25 m; single-cut and one-crawl sample | L | clip two-person; passability2; rock-show |
| V3 | Materials of the earth according to 4.5: the format of the top of the landscape, shader, trails by decals | L | pairs "now \| has become" at the earth-path-rock crossings; price `perf-content.sh` |
| V4 | Rocks: mixes of Blender and CC0, scans - through a closed pack; ground-bound | M | close-up; replays are unreadable from the trail |
| V5 | Vegetation: specimen system, baked arrangement, grass, replacement of shells with crowns on the pilot | XL | forest clip day and night in motion; shadowing and smoothing without flickering |
| V6 | Pilot acceptance | — | the video is titled "Now \| pilot."; price; passability. Gate: circulation |

After the gates, the circulation is in the areas (forests, farms, shore, mountains, passes), like the quarters in [world-plane](../../../docs/world-detail-plan.md): each region has its own acceptance package. Then the joints of the regions and the mine tunnel by volumetric operations, erosion by a masked passage (thermal, then light water), destruction by a separate study.

The city is going its own way according to the plan of world; this course doesn't change him.

## 6. Acceptance

- **Type** the user receives the clip, not the stop frame: the passage along the trail, the turn at the cliff, the entrance to the forest, day and night.
- **Layout**: cross-check 4.4; pairs of frames of landmarks from control points panoramas.
- **Cost**: `perf-content.sh` against the previous set, the threshold C1; fly-by; probe-loading.
- **Species limiters** (not)targets: 35–40° sprinkle, canopy light 1–3 %, dark forest without thick undergrowth.

## 7. Risks and what we don't know

- **Scope.** Realistic detail makes a small world even smaller in appearance and can change the time of the journey.  Gothic 1 remake increases map by 10–15 %; we're not touching the layout. Checked on the pilot.
- **Quality of cluster hierarchy** on the smooth gothic mix unknown; backup.
- **Mac** rests on GPU, shadow 5,5 ms. The price of dense geometry and vegetation is not measured there.
- **Labor-intensiveness of circulation** the rocks and vegetation on the entire island are not appreciated; the assessment will appear after the pilot.
- **Unverified numbers**: budget of visible triangles, terms, volumes of SDF-storage, voxel sizes for released games, number of grass Ghost of Tsushima. They are only included in the course as guides.
- **Not covered**:  RDR2, Ghost of Tsushima (Earth), Frostbite; how the Earth Textured Voxel Games;  Skywind workflows and Skyblivion; leaf-tracing.

## User decisions 2026-11-12

1. **Submission:** "yeah, a local squabble sdf". The source is the mesh, SDF is applied locally; the choice for the rocks confirms the pilot.
2. **Forest:** "yes, trees need to be modernized". Forest shells are replaced by real crowns; darkness and visibility remain.
3. **Surface tolerance:** ±0,3 i on the land, the trails and the places of quests are fixed.
4. **Pilot section:** forest and road from town to Onara farm. Exact pieces choose step B1.
5. **Order of priority:** discretionary Claude. Selected: D1 j2 they're going straight, D3-D5 follow one by one; V1-B4 it starts now, B5 (Vegetation) - after the verdict on the step 2 light, because the darkness of the forest is judged by this light. The city is going through its sessions on the world plan.
6. **Scans:**  Blender and open-source CC0; Megascans don't take.

## User questions

 2026-11-12 is given, answers are higher.

1. **Submission.** Do you agree that the source is a mesh, and SDF is applied locally (tunnel, pass, funnels), and that the choice for the rocks is made by the pilot? Or you need a solid SDF landscape?
2. **Forest.** Are we replacing forest shells with real crowns while maintaining darkness and visibility?
3. **Surface tolerance.** ±0,3 i on the land under the rugged paths and places of quests, suitable for?
4. **Pilot section.** Forest and road from town to Onara farm or other place? Need a land, a trail, a cliff with a ledge and the entrance to the cave in one area.
5. **Order of priority.** D1-D5 now run the performers in parallel with the rest of the work? When the pilot is in line for GI and the city?
6. **Scans.** Megascans steel free; putting them in an open repository is still impossible. We use them to set rocks through a closed pack or bypass Blender and CC0?

## Sources

Full lists with links and years - in the notes of branches. Mainstream:

- Etienne (Activision), [Large Scale Terrain Rendering](https://advances.realtimerendering.com/s2023/), SIGGRAPH Advances 2023.
- van Muijden, [GPU-Based Procedural Placement in Horizon Zero Dawn](https://www.guerrilla-games.com/media/News/Files/GDC2017_VanMuijden_GPUBasedProceduralPlacementInHorizonZeroDawn.pdf), GDC 2017.
- Chen, [Adaptive Virtual Texture Rendering in Far Cry 4](https://gdcvault.com/play/1021761/Adaptive-Virtual-Texture-Rendering-in), GDC 2015.
- Epic, [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine), [Landscape Technical Guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine).
- [meshoptimizer](https://github.com/zeux/meshoptimizer) and [`clusterlod.h`](https://raw.githubusercontent.com/zeux/meshoptimizer/master/demo/clusterlod.h); NVIDIA [`vk_lod_clusters`](https://github.com/nvpro-samples/vk_lod_clusters).
- Bevy, virtual geometry: [0.14](https://jms55.github.io/posts/2024-06-09-virtual-geometry-bevy-0-14), [0.16](https://jms55.github.io/posts/2025-03-27-virtual-geometry-bevy-0-16).
- OpenVDB, [MeshToVolume](https://www.openvdb.org/documentation/doxygen/MeshToVolume_8h.html); Jacobson etc., [Robust Inside-Outside Segmentation](https://users.cs.utah.edu/~ladislav/jacobson13robust/jacobson13robust.pdf), 2013; Barill etc., [Fast Winding Numbers](https://www.dgp.toronto.edu/projects/fast-winding-numbers/fast-winding-numbers-for-soups-and-clouds-siggraph-2018-barill-et-al.pdf), 2018.
- Ju etc., [Dual Contouring of Hermite Data](https://www.cs.wustl.edu/~taoju/research/dualContour.pdf); [Transvoxel](https://transvoxel.org/).
- Mikkelsen, [Practical Real-Time Hex-Tiling](https://jcgt.org/published/0011/03/05/paper.pdf), JCGT 2022; Quilez, [Biplanar mapping](https://iquilezles.org/articles/biplanar).
- 80.lv: [Demon's Souls](https://80.lv/articles/demon-s-souls-how-to-make-a-great-remake), 2020; [Shadow of the Colossus](https://80.lv/articles/shadow-of-the-colossus-remaking-the-legend/), 2018.
- CG Channel, [Megascans free Fab](https://www.cgchannel.com/?p=179945), 2026-11-06.
- Our measurements: [content-test](../../performance/2026-11-10-content-stress/README.md), [streaming](../2026-11-03-streaming-optimisation/README.md), [seamless](../2026-10-seamless-world/README.md).
