# Landscape pilot, step B2geometry of the earth and rocks

Note before the first attempt, according "to the rule new - first study". Step B2 [landscape-plan](../../../docs/landscape-plan.md) plot `4_-2`…`7_1` from [pilot's notes](README.md). A large study is already underway — ["Detailing the world"](../../engine/2026-11-12-world-detail/README.md); here is only what this step needs: the goal in numbers, traps, what our tools can do and how the step is taken.

**State (2026-11-13):** two samples of land taken in play. Small relief is not visible, relief in decimeters is visible only at the edges of inflections; land relief selection stopped (sections "Test of the land 1"and "Test of the land 2"). The mode of the area of the tool is made (method, p. 1: `world_edit.py build-region`). Rock sample in two ways removed 2026-11-13 (section "Test of the rock"): rounding of the faces works, option A better B. **The user on the video and frames of the difference with the original almost did not see (2026-11-13): the selection of the form stopped**, the reason is discussed in the "section User Verdict and Reason Analysis". Reference photos collected 2026-11-13 ([pilot's note](README.md#the-standard-of-life)); the bottoms of the walls are sand and rolled blocks under the cut bottom, not a sprinkle.

## Purpose of step

The ground and rock of the site cease to read as large flat faces, and the layout remains the same. Materials, stone joints and vegetation - steps B3-B5It's just the shape. Step out:

1. land of the whole site - denser and with relief;
2. the same rock in two versions - the refined mesh and reassembly through SDF 0,25 m;
3. sample of one cutout in the rock and one funnel in the ground;
4. clip of two options of the rock and the choice of the user.

## Standard and numbers

| What | Right now, the station | Purpose of step | Wherefore |
|---|---|---|---|
| Earth, 51 253 m² | rib 4,5 m | step 0,5 m 8 triangles/m² ≈ 410 thousands of triangles | research, 4.2 |
| Rock, 62 255 m² | rib 2,7 m | step 1 m 2 triangles/m² ≈ 125 thousand. | there |
| Earth and rock together | about 16 thousand triangles | about 535 thousand (×33 on the site, interferes with the world 0,47 → 1,0 million) | plot-census |
| Passable land | — | within ±0,3 m of the original | user-generated 2026-11-12 |
| Points of path | — | within 0,05 m | pilot-point |
| Step and slip | 0,6 m 50° | no new impassable ribs | `MoveAlgo`, test2 |
| Foot walls | line | sand and rolled blocks under the trimmed bottom of the wall;  35–40° slopes are only the limit for earthy slopes | reference `02`; study, section 1 |

The earth is taken from what lies on it, not from noise for the sake of noise:

- **roadway** — gently trough and two tracks deep 5–10 cm, the curb is slightly higher;
- **grassland** — height of 5–15 cm with step 1–3 m;
- **spruce-bedding** — small bumps at the trunks and pits between them, up to 10 cm;
- **lakeside** — waterfall rib-on;
- **foothill** — the earth rises to the wall with a gentle sand slope, and does not meet it with a line; bottom of the wall cut. The rocks at the foot - step B4.

The numbers of relief — my estimates, not measurements from the standard; they'll be corrected by the clip.

Rock: Sandstone layers are horizontal, so the displacement depends primarily on the height - shelves and niches go in layers of thickness 0,5–2 m, vertical cracks cut them through 3–8 m. This is the reference hypothesis from the pilot's note; the user has not yet confirmed it.

## How Others Decide and Traps

Sources – 2.2 and 2.3 sections of the study and its [`mesh_to_sdf_pipeline.md`](../../engine/2026-11-12-world-detail/research/mesh_to_sdf_pipeline.md) notes and [`virtual_geometry_displacement.md`](../../engine/2026-11-12-world-detail/research/virtual_geometry_displacement.md).

- **Shifting into the mesh in advance.** The scaling is unstable even in the UE5; Epic advise cook. That's what we do: Blender, the result is normal chunks.
- **Displacement splitting keeps the sweep and layout**, but it does not give volume operations: a niche or a funnel in the rock they cannot cut.
- **SDF it's a volume, but it's losing its sweep.** Material is transferred from the nearest original triangle, the boundaries of materials are blurred. The open surface has no sign: the rock should be closed with a "skirt" to the bottom, the gaps patched with hands. Back to the meddling - with simplification and a fixed border.
- **The junction of dense and rare.** If the edge on the boundary is divided on one side, a T-junction and a gap will come out when the displacement. Boundary ribs are not divided, and density is gained by a transition ring.
- **Stretching texture** on the edges that the shift put steeper. Close-up checks in the game, not in the game Blender.
- **Objects on the ground.** Shifting the surface to 0,3 m will leave grass and stones hanging or drown them. Transplant tool (second half D2) not yet done.

## What our tools do

Coded `scripts/content/world/`.

| We need a step | What's there | Gap |
|---|---|---|
| Tweak the piece in Blender and return it in converter format | `world_edit.py build`: editing – script with `edit(ctx)`, registry entry, intact byte-to-byte triangles (`chunk_canon.py`), verification (`chunk_glb.check`) | work **piece** |
| Rule 16 pieces as one surface | `world_edit.py build-region` (2026-11-13): pieces of rectangle with one mesh, welding by the numbers of the vertices, faces back on their piece, reconciliation of each piece and open ribs throughout the site | — |
| Don't break the border | `border_violations`: the top, shared with the neighbor, does not move or disappear | the rule should only apply at the external border; internal joints are checked on a welded (mix no new open ribs) |
| Where does a triangle go | converter places triangle in a piece in the center of gravity | the children of the smear remain in the parent's piece, otherwise the triangles will creep into the neighbors outside the site |
| Light in the new peaks | `world_bpy.bake_light`: the new top takes baked light from the neighboring tops of the base | — |
| Surface tolerance | `world_walk_check.py`: heights under points of paths and objects, lengths of paths, slopes, shifted objects | no transfer of items: c2 the ground under the objects is kept in the tolerance, the rest of the list is disassembled by hands |
| SDF | Blender: oxel-reassembly OpenVDB | open-cliff; transfer the material and the application from the source (`Data Transfer` on the nearest edge) |
| Clashes | the same is the world, one assembly on the world (up to D4) | ×33 section density will be included in collision and navigation assembly; price |
| Baked chunks | `content-convert cook-world --content` | `world_edit.py` they are not yet published (task 7 step D3):: the game reads right-handed pieces from GLB |
| Shooting | `scripts/bench/landscape-pilot.bench`, "now" reference in the vault | — |

Format limit: vertices in GLB are floating-point numbers accurate to 16,7 million (`exactIndexLimit` in `worldchunks.cpp`). New peaks do not need a number, the limit of the site is not threatened.

## Approach

1. **Regime of the area in `world_edit.py`.** Tests near `test_world_edit.py`: a two-piece area with a common boundary; the division of the common border is; the boundary that moves the outer boundary falls; children remain in the parent's piece.
2. **Sample of land on one piece** with the road: subdivision to 0,5 m, relief on materials, mask fixing at points of paths. The frame in the game from the point of `road-1` before and after, check the passability. A sample is needed to see the stretching of the texture and the price before working on the entire site.
3. **Land of the whole site** field-making. The outer boundary of the site is not divided.
4. **The rock in two ways** — roadside wall visible from `road-4` and `cliff-road-2` (points my choice; I'll check on the staff):
   - **Ah, the pouch:** subdivision to 1 m and displacement by normal layers in height; scattering;
   - **B, SDF 0,25 m:** close the wall with a skirt, voxel reassembly, simplification to the same density as A, transfer of the sweep and material.
5. **Loop and funnel:** a niche in the same wall (in A - Boolean operation on the mesh, in B - in the field) and a funnel in the ground by shifting the tops. Both are tests for future destructibility, the pilot's set does not go.
6. **Surveying and measurement**  Ryzen, as the benchmark "now".

Both versions of the rock are separate sets of content on top of the same ground so that the clip is different only by the rock.

## Acceptance

- **Type** — user, by clip: passage along the wall, options A and B near, day. Stop frame does not replace clip: stretch and steps are visible in motion. Earth - pairs "now | V2"point-by-point `road-1`, `road-4`, `meadow-2`, `lake-2`.
- **Layout** — `world_walk_check.py NEWWORLD --content DIR`, code 0. Items of the preservation checklist that relate to the form (road, silhouettes, arch, entrances to caves), - by pairs of frames.
- **Cost** — triangles of the site, the assembly time of collisions and navigation, the flyby test bench against the current set.
- **Outcome of step** — rock-cutting. If both options are not accepted twice, the third round does not begin: analysis of the cause and further investigation.

## A sample of land 1 (2026-11-13)

 `NEWWORLD/5_0` piece with road, editing [`landscape_ground.py`](../../../scripts/content/world/landscape_ground.py) first version: step of the ground 45–90 cm, in the 18–36 cm; ±14 cm in three octaves, 6 cm tracks in depth on the sides of the edge of the track network, hump 2 cm.

| What | Result |
|---|---|
| Triangles of the earth of a piece | 313 → 46 199 (piece 3 194 → 49 080); land 10 triangles/m², road 56 tra/m² |
| Tool testing | passed: no new open edges, boundary and light of base vertices intact, 2 881 untouched triangle bytes per byte |
| Passage check | passed: track points to 2,6 cm, track edges to 3,3 cm, land to 10,4 cm; from the tolerance of 5 cm came two objects (spruce, unnamed object) |
| Footage in play |  `road`, 4 of 2560 × 1440, noon, Ryzen; sample-to-empty |
| Type | **I can't see the difference** neither on the general staff nor on the cuts of the earth in full |

**Why can't you see why.** Shift to 2–6 cm at step 0,5 m tilts the edge by several degrees. The contrast of the texture of the earth and the baked light of the vertices is many times greater than this difference of shading. Shadows and shading in the frame detail in 5 cm do not distinguish, and the silhouette it has no. In life, such relief is read by self-shadowing at low sun and parallax - they are given here by the material, not by the meddling.

**What the footage reads like low-poly:** flat edges and straight edges of the rock, a straight line of the junction of the earth and rocks, straight fractures of the road at inflections. It's all shaped in meters, not centimeters.

**Decisions (Claude):**

- The ruts and small texture of the earth go into the materials of step B3 (normal, parallax, decals). We do not make them geometry: the road to 56 triangles/m² nothing gave.
- Earth needs a step near 1 m (2–3 triangles/m², on plot 130 thousands of triangles instead of 410 and there are two) things that you can see: smoothing the fractures between the large edges and the relief in decimeters where it is not road.
- The main contribution of step B2 in view, the rock and its foot. The order of work changes: after the regime of the region, first the rock near the road in two ways, the land is the second priority.

Technical findings of the sample, all accounted for in the script:

- Tops of the piece - tops of glTF: seam of texture - two rows of vertices in the same places. Doubles must be crushed and moved the same way, and the middle of the double ribs after division can disperse into the last bit: the test welds accurately and sees a gap.
- `subdivide_edges` leaves a triangle with two divided ribs pentagon; general triangulation can cut the "ear" from the two ends and the middle of one rib - a triangle without an area, the rib on this side remains intact, and you get a T-junction. Cut by his rule.
- The new top inherits the values of the layers of the edge, so it can only be distinguished by number, and `_VERTEX` and `_FEATURE` it must put −1 itself.

## A sample of land 2 (2026-11-13)

Same piece, second version of the edit: step 55–110 cm, smoothing of fractures (12 passes in height), bumps up to ±21 cm with a wavelength 1,1–6 m, on the road - a fifth part; the edges of the track network do not move beyond 4 cm; earth cooler 15° moves less, cooler 30° does not move.

| What | Result |
|---|---|
| Triangles of the earth of a piece | 313 → 23 479 (piece 26 360); near 7,5 triangles/m² — base-ribs 5,4 m divide 68 threshold 110 before 2–3 triangles/m² fails |
| Tool testing | passed |
| Passage check | passed: track points to 4 cm, edges to 4 cm, earth from −21 to +22 cm; 25 items came out of the tolerance of 5 cm (up to 16 cm) - input of the transplant tool |
| Footage in play |  `road`, noon and 17:30, with breakdown and empty dial; repeat without sample coincides with the first run (PSNR 83–89 dB) |
| Type | there's no difference in the general frames; one thing is visible on the cutout: the far edge of the road at the inflection became soft instead of a direct break |

The first sample assembly dropped the passability test: one layer of earth in the 1 m cell was lost - the bumps with the 70 cm wave tilted the edge steeper 50°. Hence, wavelengths are no shorter than 1,1 m and the ban on steep ground.

**Two samples removed.** At a tolerance of ±0,3 m and 5 cm on the trails, the terrain gives only softened edges of inflections on the frames. The reason is not in the parameters: the earth is read with texture and light, and its shape in the original is already flat. The third round of the selection of relief does not begin.

**Decisions (Claude):**

- The density of the earth is still needed, but for another reason: the tops will bear the weights of mixing materials of step B3 (The boundary of grass and road is not straight lines). Step - about 1,4 m, 2 tr/m².
- From geometry, the earth receives smoothing of fractures: it is free at this density and removes straight edges. Bumps remain a small additive off the roads, they are not taken separately.
- The land will be made of materials (B3), junction with rock and stones (B4), grass (B5). The criteria for "Materials" and "Joints" of the pilot's notes refer to them.
- Objects on shifted ground: the transplant tool is needed before the assembly of the land of the entire site, even with a small relief.

## Rock sample (2026-11-13)

Location: faceted boulder and wall on the road south of Akila Farm, `NW_FARM2_TO_TAVERN_02` (frames `road-1`…`road-4` standard). Rock in 35 m from the point 499 triangle 4–6 m² materially `NW_NATURE_STEIN_02/03`, lying in pieces `4_0` and `5_0`. Assembly site — `NEWWORLD/4,-1,5,0` (`world_edit.py build-region`). Both options are separate sets on top of the same ground, shooting with one scenario: shots from two points, evening, walk along the wall.

| | A: refined poke | B: reassembly across the field |
|---|---|---|
| Change | [`landscape_rock.py`](../../../scripts/content/world/landscape_rock.py) | [`landscape_rock_sdf.py`](../../../scripts/content/world/landscape_rock_sdf.py) |
| What it does | ribs to 0,8 m; rounding of flat edge joints (10 of Laplace passages); shift in normal: 1,5–3,8 layers m cushions, vertical cracks, pruned foot | rounding; cliff → closed body with a skirt 1 m under neighbors → distance field 25 cm (Knots Blender `Mesh to SDF Grid`, `SDF Grid Mean`, `Grid to Mesh`) → outer side, same relief, thinning to a quarter |
| Triangles of the Rock | 499 → 29 824 | 499 → 29 187 (thin 116 774) |
| Shift |  13,5 cm, the highest 73 cm | relief: average 8,5 cm, highest 59 cm; the field itself moves the surface further |
| Step Blender | 22 s | 40 s, peak memory 511 MB |
| Land-junction | general: the places at the junction do not move, there are no new open ribs | not sewn: the surface ends under the neighbors; 8 738 open ribs declared edited |
| Deployment | original, New Vertices – Interpolation | the nearest old edge, extended along its plane |
| Passability: points of paths and edges of the network | no-no-no-no-no-no-no | no-no-no-no-no-no-no |
| Passability: land outside the tolerance of 0,3 m | 2 m² | 63 m² |
| Cells 1 m², missing / appearing | 39 / 53 | 75 / 221 |

Footage "now | A | B": [boulder](shots/rock-probe-road-4.jpg), [wall](shots/rock-probe-road-3.jpg), [squash](shots/rock-probe-eve-4.jpg); blunders B: [foot-and-top](shots/rock-probe-b-foot.jpg), [rock-top](shots/rock-probe-b-top.jpg).

### What you (see my HR score, not the user's verdict)

- **The rounding works in both versions.** Flat faces on 4–12 m and straight ribs between them go away, the boulder reads like a round stone. That's the big test win.
- **The plates are poorly read.** When shifting 20–36 cm on the formation, they are visible on a boulder at low sun and are almost not visible on a large wall: the texture of the wall carries its painted layers, and the geometry does not coincide with them. The stretching of the texture on the steep edges remained as expected.
- **Option B is worse than A in the same frames.** Three flaws, all from the way device, not numbers:
  - scattering with flaps: each triangle takes the layout of the nearest old facet, between the flaps a seam is visible, individual triangles are stretched into stripes;
  - joint is not sewn: at the foot there is a gap, a strip of grass above the wall remained hanging, two holes at the top of the boulder;
  - the field rounds everything, including what you walk on 63 m² outside admission 2 m² A.
- The price of triangles in the variants is the same after thinning B.

### What we found on the way

- **Baked light of the tops of the engine in the frame does not use:** `PackedMesh` white-colored world top. The question "how the baked light will lie on the relief" is removed; the light of new vertices is only needed for format compatibility.
- **Turned normals.** The first version of A gave about 130 triangles, illuminated as a back-up: the normal place was summed up on sheets that converge at an angle greater than a right angle. The normal angle is now taken from the faces facing towards their edge; the edge cannot be turned further than 70° from the original.
- **The database has rows of peaks in one place with different numbers** (slugs folded). Welding the area does not affect them, so editing decides everything on the spot: the twins divide and move the same way.
- **Checking the patency on the rock works on the edges.** The rounding changes the slope at the threshold of 50°, and the cells on the edge of the boulder go from passable to impassable and back. Routes intact. The solution is needed: keep such edges in the editing or introduce a separate rule for the rock outside the track network in the inspection.

### Conclusion and what's next

- **Of the two ways, the worker is:** it retains the joints, the sweep and almost all the passability. As a step of the type of sample not accepted - see the verdict below.
- **The distance field is left for what changes the topology:** scattering and scattering (method, p. 5), later-breakability. The chain of nodes works without a window and quickly. To make the reassembled part look acceptable, it needs a material with a projection over the world (B3) and cross-linked joint; without them.
- **The layers on the wall are the matter of material (B3):** geometry gives shape and rounded edges, thin layers and their match with the pattern - texture.
- Strengthen the layers by selection did not: after choosing the method, the amplitude will be corrected by the clip.

### User Verdict and Reason Analysis (2026-11-13)

The user watched the clip and the footage "now | A | B": "I don’t see a special difference" – and asked if the path is right. This is the third consecutive sample of the shape without visible result (two samples of earth and rock). By the rule of the second unaccepted circle, the selection of the form is stopped; lower-case.

**What measured:**

- Texture of `NW_NATURE_STEIN_02/03` — 512×512 rock, without normal map; original materials glow by Lambert ([schedule](../../../docs/graphics-plan.md), line "Materials").
- One repetition of the texture covers the 9–12 m of rock (median area in pieces of `4_0` and cliffs `5_0`; 10- 90 percentiles 5–7 and 13–20 m). This is 43–58 pixels per meter, a texel about 2 cm. The current normal camera – 500–1000 pixels per meter.
- The sample shifted the surface on average by 13,5 cm with a wall height 20–40 m; the silhouette on the condition of the step did not change.
- The film was shot without reflected light (`-rt 0`).

**Conclusion (my):**

1. **The surface is read by material and light, and the sample did not change either.** The small detail, highlights and shadows in the crevices is a map of normals and roughness; they're not at the rock. The layers and shadows drawn in the texture have the same scale of 0,5–2 m as the added relief, and do not coincide with it: the eye follows the picture.
2. **Amplitude less than a percent of the height of the wall.** Larger can not: passability and layout.
3. **The study predicted it** (section "Short", n. 5): order of return - light → vegetation → earth materials → rocks by meds → density of the earth;  Bluepoint old geometry remains a dummy, the picture is made by instances of rocks, decals and materials. The plan put the form first as the basis for the next steps. Error in order of verification: the lever with the least return is first checked.

**What's left in the work:** rounding of the faces of variant A as a cheap passage under the new material (22 with per site), area mode, distance field chain for cutouts and funnels.

**Offer waiting (for the user's decision):** next sample - in the same place and the same frames, in order of return, each layer with a separate frame:

1. light: The same frames with reflected light (`-rt 1`);
2. material of rock and earth: its PBR-set (color, normal, roughness) with a density of 700–900 pixels per meter - a sweep of ×4 rock in the editing of the site, without new seams;
3. a few stones in the foot of the wall;
4. vegetation after the specimen system (B5).

The shape remains auxiliary: rounding under the material, relief from the same height map as the material, so that the pattern and shape coincide.

## What we don't know

- How many items will go out of admission after the relief and will there be enough manual analysis.
- Will the original sweep withstand the displacement on the steep edges of the rock, or variant A will also require a different projection this (is already B3).
- The price of dense land in the assembly of navigation.
