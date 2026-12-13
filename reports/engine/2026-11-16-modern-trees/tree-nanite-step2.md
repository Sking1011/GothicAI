# Cluster tree rendering. Stage 2

Reference - corrected spruce A with grain 7 from `crown-fix`. Passport Asset and four directions of comparison are taken from the examination of the lumens of the middle crown. The stage ends with the viewing of two synchronous clips by the user. [Crown editing](tree-crown-fix.md#offline-acceptance-2026-11-25) · [Plan](../../../docs/trees-nanite-plan.md).

## Asset and wind

The generator checks the coincidence of coordinates, UV, color of the vertices and indices of the original spruce with the accepted GLB. The trunk and branches are taken from it. For each card, the geometry of the needles is built along the outline of the coverage of the original DDS in the atlas cell and is laid out along the bent faces of the escape. A thin opaque stem connects the mesh to the initial attachment point. Contour building step – 20 Texels for 1 032 hanging shoots of the middle crown +Y and 24 for the rest 6 143. Opaque needles retain UV and maps of material. The linear albedo coefficient of needles `1,021` compensates for the tone shift measured in the first variant.

Both models have one rig from the topology of spruce. Total 274 bones, including fixed root, four trunk bones, 34 tuft bones and 235 branch bones with shoots. Joint indexes are stored as `uint16`, weights as `UNORM8` with sum 255. The collector retains the weights of the fixed roots and common edges, transfers them when expanding the free edges of the needles and checks the coherence of the sections. The boundaries of meslets and groups include the envelope of deviations under the wind. [Wind design and DAG](tree-nanite-design.md#4-bone-wind).

TNDG v2 adds rig and weights to geometry and junction groups. Accepted GLB cards and new opaque shoots use one offline collector.  v1 format is still read by the stage test bench 1. In a separate Vulkan test bench, the posture is calculated once for each tick, and the raster and attribute recovery use it in the visibility buffer. The first route used simplified DAG geometry in the distance. Repeat uses adaptive circuits and a staff imposter in the terminal. The shadow of the test bench is built from a full 3D slice under the same sun and with the same palette of poses. The depth map and lighting in the scene is used by the pilot.  VSM integration is a step in the process 4.

The collector checked 240 transitions, 32 of them expanded the free limits. Maximum shift at the free boundary of 0,8245 cm. The general boundaries of the sections retain the position in the initial position, joint indices and bytes of weight. As a result of 126 terminal groups. The main reason for stopping simplification is to check the common boundary (98 groups, 195 165 triangles).  19 groups were caused by the topology of the contour, eight - the limit of compensation of the area. The bark and branches in all sections are represented by the original 6 422 triangles, which deform the common rig.

 RTX 3080 reads the palettes of the initial posture and seven wind phases at full pressure from opposite directions. Geometry has the maximum motion of the vertex 84,751 cm, deviation of the original posture 0,0001233 cm. Shifted tops remained inside all checked boxes of meslets and transition spheres. Card control passed the same check.

## Offline reconciliation

The scope and scale of each type are common. On four types of crowns, the lumen and distribution of windows on tiers, tone and intersection of silhouettes are compared. The `crown-fix` grid uses one sample per pixel and the expected alpha coating of the standard. For adjacent slices on five types, 3×3 beams per pixel are used, as in checking the standard levels. Tolerances are 1 pp lumen and 0,5 % linear tone.

| Azimuth/height | Max. Deflection of the lumen, p. | Change of tone | IoU silhouette | The biggest window +Y, px² |
|---|---:|---:|---:|---:|
| 0° / 950 px | 0,475 | −0,381 % | 0,98971 | 1 008 → 965 |
| 0° / 633 px | 0,356 | −0,251 % | 0,99181 | 467 → 632 |
| 180° / 950 px | 0,445 | −0,324 % | 0,99093 | 718 → 968 |
| 180° / 633 px | 0,308 | −0,229 % | 0,99299 | 444 → 420 |

The deviation in a separate tier and half of the crown reaches 3,47 p. On the sheets, you can see the more rigid edges of geometry. Step-by-step option 20 he gave the teksels on all the shoots 622 853 triangle and largest window 963 px² shaped 180° / 950 px. Locally increasing the detail gives 968 px² thereon sympathetically 480 289 triangle.

At the 11 px error threshold, all 20 pairs of adjacent slices met tolerances. The last step displays all terminal groups. Range in the table - by four azimuths and the upper view 30°. Volume – visited entries of TNDG geometry, including weights, in decimal MB.

| Slice/height | Triangles | Bones | Geometry, MB | Max. change of lumen, p. | Max. Change of tone, % |
|---|---:|---:|---:|---:|---:|
| Complete | 480 289 | 274 | 24,800 | — | — |
| 400 px | 447 288–453 663 | 274 | 23,017–23,360 | 0,076 | 0,073 |
| 200 px | 338 604–339 885 | 274 | 17,140–17,216 | 0,203 | 0,264 |
| 100 px | 265 276–266 412 | 274 | 13,589–13,640 | 0,140 | 0,108 |
| 50 px | 249 926 | 274 | 12,881 | 0,579 | 0,197 |

Total TNDG occupies 27 816 836 B, including all levels  8 768 B and 3 867 376 B weight flow. Two matrix palettes of one spruce occupy 26 304 B. The terminal cut reduces the number of triangles by 47,96 %. A comparison of the far-off with author's card levels and imposter is given in the recheck section. [Offline metrics and sheets](#artifacts-and-reproduction).

## Route

Each shoulder gives a 384 frame, 1280×720, 24 frame/s. Camera movement and light are taken from one `frames.tsv`. The route includes a gust (0–3 c), a passage near the crown (3–6 c), an upper view (6–8 c) exit through the cuts DAG (8–13 s) and passage at the height of the sun 8° (13–16 s). Cards hold reference L0 with alpha threshold 0,5. Both shoulders go with a shared rig in their own Vulkan test bench with stage lighting and a shadow map from geometry. Each shoulder window is set to 120 seconds. Both records are included in the total 5 minutes.

The measure of jumps is the average absolute difference of adjacent frames in the rectangle of the total crown at the scale 1/8. The difference is considered to be the relation to the local median. Next to the change of the cut, peaks from the 1,5 median are noted when the surrounding window is exceeded. The pairs of frames around the biggest cut-off and far-level entry changes are read from the same clips. [Methodology of the previous route](../../../scripts/content/fir_bough_pops.py).

 RTX 3080 takes 66,46 with for cards and 75,77 with for geometry. One `quiet` application took **143,68 archival**. Both records were verified by SHA-256 after copying. The geometry cut-off for the route varied from 477 874 to 249 926 triangles. The test bench allocated 139 515 456 B memory of the device  169 437 872 B for geometry. This number includes unpacked mips, buffers and test bench images.

Among 80 cut-off changes within episodes, including 71 on the waste, the maximum peak was the 1,280 median. The 1,5 threshold did not cross. On the frame 291 (count from zero, 12,125 s) the full terminal slice is selected 250 862 → 249 926 triangles, peak 1,180 median. The biggest step on the frame 252 gave 285 077 → 275 687 triangles and peak 1,068 median. The user took a gust, close pass and upper view. The far view is sent for editing. Measurement of the full game frame is provided by the stage 3.

## Re-testing of long-range view

The standard is taken from the `meshes/meshes.json` of the accepted set `crown-fix`. This is L1–L4 on 400, 200, 100 and 50 px and baked imposter on 49 px. The SHA-256 sums of four were verified GLB. Cameras, light and wind phases match the first entry on all 384 frames.  0–191 frames are used to control the accepted form. On the retreat and at low sun, the author's card ladder is compared, including joint transition lanes with an imposter.

Offline measurement uses the initial DDS mipes and the alpha threshold 0,5 of the first pilot. Tone - linear albedo of visible areas in the initial pose. In the table, the maximum deviation of the lumen is taken over the entire crown and two halves of its middle part.

| Type | Height | Reference | Previous cut, p.p./tone | Static geometrical contour, p.p./tone |
|---|---:|---|---:|---:|
|  240 frame, receding | 160,6 px | L2 | 17,713 / +1,146 % | 1,502 / −0,476 % |
|  348 frame, low sun | 262,2 px | L1 | 8,052 / +1,888 % | 1,022 / −0,067 % |
|  291 frame, receding | 66,5 px | L3 | 13,860 / −2,163 % | 9,587 / −3,777 % |
|  304 frame, entrance to the imposter band | 53,1 px | L3 65,1 %, L4 14,3 %, imposter 20,6 % | 21,209 / −4,794 % | 14,290 / −4,524 % |
|  311 frame, end of departure | 47,0 px | imposter 97,2 %, L4 2,8 % | 5,026 / −0,048 % | 0,098 / −0,025 % |

On the previous DAG, when compared with pure card steps on five types, the maximums were 5,063 pp / 0,751 % on 200 px, 3,728 p.p / 4,122 % on 100 px and 41,759 p.p. / 12,817 % on 50 px. This is a test of the material applied at the threshold 0,5. A separate reconciliation of the respective mixtures shall be used for the transition lanes.

| Height | Static circuit against card mixture, max. lumen | Max. Change of tone | Admission |
|---|---:|---:|---|
| 200 px | 2,354 p. | 0,244 % | swelling |
| 100 px | 3,094 p. | 2,066 % | pitched |
| 50 px | 4,178 p. | 1,930 % | pitched |
| 48 px | 0,916 p. | 0,320 % | 5  5 species in tolerance |

In the control experiment, the grid, view and measurement area were fixed. Only the screen print that is selected has changed mip. The initial estimate yielded up to 4,58 / 6,45 / 7,82 pp inside the card path. With a total fixed area of measurement, the lumen at L2 at 200 → 160 px changed to 4,587 pp on L3 at 100 → 75 px to 6,447 p.p  L4 at 52 → 47 px to 7,762 p. On the 304 frame in the left halves of the W18, W26 and W11 lumen decrease by 36,75, 34,58 and 25,37 p.p., respectively. This lane is still predominant L3. As the share of the total imposter increases, the difference decreases.

Diagnostic recalculation of the opaque circuit separately for each facet on its mip screen on L4 / 50 px gave a maximum 0,170 p.p  0,086 % tone on five types with 5 667–10 128 triangles. This is offline proof for selected angles. The static circuit of the selected granularity remains out of tolerance for most of the waste. Diagnostic archives Mac are `~/.local/share/gothic-ai/tree-nanite-step2/round2-initial/`, `round2-fit1-offline/` and `round2-diagnosis/`.

The 2026-11-26 user decision is to use an adaptive opaque circuit that replicates mip card loss from the screen print UV. The first three episodes are still the original geometrical DAG. A long-range strip comes to a common staff imposter. Reassembly of accepted TNDG coincided by byte. The collector again tested 240 transitions and 32 free edge expansion. Before the second entry, the remaining window on the `gq` magazine is 156,32 of a second.

The contours collector takes the edges of accepted L1–L4 and for each UVThe chart builds an area where the interpolated alpha mip reach 0,5. Discretion of mip — 1/32 in the 3–11 range, the loop pitch is 1/8 of this texel mip. Meshlets store a pair of `UNORM16` barycentric coordinates and local indices. `FCTL v1`  44 963 292 B is occupied by. From 22 718 initial faces and 67 591 chart combination with mip turned out 129 371 template throttle and 3 533 103 triangle in common cache. The orientation, boundaries of 64/64 membranes and the sum of weights are checked. [Cache generator](../../../scripts/content/mesh3d/blender/fir_nanite_contours.py).

In the pilot, the UV gradient is taken in the center of the projection of the deformed face after calculating the total palette. In the visibility buffer are written opaque microtriangles. Resolve calculates color, normal and movement from the full initial edge. On the retreat and in low sun, both shoulders use the same original 3D castor on the 45 167 triangles.  L1–L4 bands and imposters divide screen samples between views. Clean 46 px imposter gives same CPU image on five different types. On the last frame of the route, 47,0 px, its share 97,2 %.

### Adaptive circuit tolerance

With the final FCTL, four comparisons of the crown and 20 of the initial adjacent sections were made. The first 192 frames retain the same drawing commands and wind parameters as the first recording. All 192 corrected frames of the prospective CPU run were within 1 pp lumen and 0,5 % tone. Worst clearance 0,526 p.p. on the frame 295 (62,1 px), change of tone 0,125 % on the frame 293 (64,3 px). On the departure in the frame 240 obtained 0,054 p.p. / +0,007 %, in the frame 304 at the entrance to the imposter band - 0,109 p.p / +0,038 %, and in low sun on the frame 348 — 0,055 p. / −0,007 %. These are linear albedo measurements in the original posture.

| Height | Max. the lumen against the card path, p. | Max. Change of tone, % | Species in tolerance |
|---|---:|---:|---:|
| 200 px | 0,0722 | 0,0182 | 5/5 |
| 100 px | 0,0531 | 0,0454 | 5/5 |
| 50 px | 0,1660 | 0,0178 | 5/5 |
| 48 px | 0,0539 | 0,0094 | 5/5 |
| 46 px, clean-imposer | 0 | 0 | 5/5 |

In separate sections on the same five types of adaptive L1–L4 contains 371 234–383 652 triangle at 400 px, 72 858–78 587 at 200 px, 23 591–30 123 at 100 px and 4 417–7 037  50 px.  L1–L4 cards contain 15 053, 5 642, 2 257 and 1 406 triangles respectively. The terminal uses a standard quad of two triangles. Geometric levels use a common rig of 274 bones.

### Re-recording

After offline admission, `quiet` 's second RTX 3080 application took over **143,67 archival**. The cards were written entirely for 66,97 s. The stated time limit for recording both shoulders was understated. By timeout, the geometric arm retained 337 from 384 frames (14,042 from 16), including all the outflow and the first 25 low sun frames. Two applications took **287,35 with** from 300, the remainder was **12,65 with**.

2026-11-26 user has agreed one additional application to 25 with the archiving. The pilot captured only the geometrical 337–383 footage with the same cameras, light, wind phases and assets.  `2192f82f5af2` 's bid took **22,74 archival**. The entire phase used **310,08 with**, including 10,08 from above the original window. The geometric clip collected without transcoding contains 384 of the frame and lasts exactly 16 with 24 frames / s. Hashes of all decoded frames coincided with the original segments. Card shoulder coincided with the recording of the second application.

On recorded 0–311 footage checked 127 slice change inside episodes. Maximum **1,421 median** at the threshold 1,5. The imposter appears in the mix on the 301 (1,307 median) and receives the largest share on the 306 (1,320 median). At 240, the geometric cut sent 48 238 triangles, card-to-card L2 — 5 642. On the 304 frame, the geometric slice sent 12 286 triangles with the share of the imposter 20,6 %, on the frame 311 — 9 266 with the share 97,2 %. On the recorded 324 frame in the low sun, the main geometric view was given by the 164 634 triangle. The total shadow of the two shoulders was given by the 45 167 triangles separately. The test bench allocated 179 374 288 B memory of the device  259 134 224 B for geometry.

On the entire three-second low sun scene, the maximum frame-by-frame measure of change is 1,237 median, at the junction of the recording in the frame 337 — 1,038. On the 348 control frame, the main geometric view was given by 166 290 triangles. Scale-by-frame statistics are not available for 12 frames 325–336 due to the timeout of the original recording. Video frames of this interval are saved and included in the check of the change measure. The author's ladder holds L1 throughout the episode.

First 192 staffing 182 the decoded frames in each shoulder matched the recording of the first circle byte. The rest have a minimum PSNR to write the first round was 55,91 dB for cards and 57,32 dB for geometry after encoding. The long-range pair reception is carried out by the user.

## Artifacts and reproduction

 Ryzen `/mnt/shared/gothic-ai/tree-nanite-step2/` archive contains `cook-geomixjoin/` with both TNDG and stats and the following results. Copies of directories with clips, frames and metrics lie on Mac under `~/.local/share/gothic-ai/tree-nanite-step2/`.

| Result | The path inside the archive and the copy |
|---|---|
| Card spruce | `clips-stage2/cards/route.mp4` |
| Geometric spruce | `clips-stage2/opaque/route.mp4` |
| Timeline, SHA-256 and magazines GPU | `clips-stage2/frames.tsv`, `clips-stage2/clips.sha256`, `clips-stage2/{cards,opaque}/pilot.log` |
| Thresholds, including 290 and 291 | `frames-stage2/`,  `lod-*` files and `terminal_*` |
| Time-by-time measure of jumps | `frames-stage2/pops.json` |
| Comparison of crown and adjacent sections | `offline-geomixjoin/metrics.json` leaflets |
| Build adaptive circuits and anchor to the original LOD | `cook-adaptive-r2/`, including `contours.bin`, `contours-validation.json` and `assets.sha256` |
| Reconciliation of adaptive circuits, including 192 of corrected frame | `offline-adaptive-final-r2/metrics.json` leaflets |
| Full re-card route | `clips-stage2-r2-complete/cards/route.mp4` |
| Complete repeat geometric route | `clips-stage2-r2-complete/opaque/route.mp4` |
| Repeated timeline, checksums and logs | `clips-stage2-r2-complete/frames.tsv`, `clips-stage2-r2-complete/clips.sha256`, `clips-stage2-r2-complete/{cards,opaque,continuation}/pilot.log` |
| Initial geometric segments, 337 and 47 frames | `clips-stage2-r2/opaque/route.mp4` and `clips-stage2-r2-complete/continuation/route.mp4` |
| Reconciling the jumps and paired shots on the thresholds, departure and beginning of low sun | `frames-stage2-r2-partial/`, including `pops.json`, `withdrawal-240-*`, `impostor_*`, and `low-sun-324-*` |

Time-by-time verification of the full low sun scene and 336, 337, 348 and 383 lie down Mac in `~/.local/share/gothic-ai/tree-nanite-step2/frames-stage2-r2-complete/` near `completion.json`.

`scripts/check.py plan/run` selected the 21 generator test, all passed. `gothic-cluster-lod-test` checked the simplification, fastening and preservation of weights when expanding the edge. Seven SPIR-V new route has passed `spirv-val`. Nine variants of the pilot of the 1 stage and seven regular variants of objects, crowns, HiZ and branch openings coincided with the base. The island's run on Ryzen passed 835 contract checks and 60 route seconds with four crossings, 14 downloads and five unloadings. `strace`  1 487 tracks without prohibited calls. Archives of the island `/mnt/shared/gothic-ai/e2e/tree-nanite-step2/island/run-20261125T224842-32050/output/`.

```bash
uv run --no-project --with numpy --with pillow --with scipy --with contourpy --with 'shapely>=2.1' \
  python scripts/content/mesh3d/blender/fir_nanite.py "$fir_glb" "$dds/boughs-albedo.dds" "$out"
content-convert cook-tree-nanite "$fir_glb" "$materials_json" "$out/cards.tndg" "$out/cards-rig.json"
content-convert cook-tree-nanite "$out/fir-a.firg" "$materials_json" "$out/opaque.tndg" "$out/geometry-rig.json"
uv run --no-project --with numpy --with pillow --with scipy python scripts/tree_nanite_step2_offline.py \
  "$fir_glb" "$out/opaque.tndg" "$dds" "$out/offline"
```

Pilot assembly uses crew [stage 1](tree-nanite-step1.md#reproduction). For the route, `tree_nanite_raster.mesh` compiles as `tree_nanite_route.mesh.spv` with `-DTREE_WIND`, `tree_nanite_visibility.frag` – in `tree_nanite_route_visibility.frag.spv` and `tree_nanite_route_shadow.frag.spv` with `-DTREE_WIND`, for shade also with `-DTREE_SHADOW`. `tree_nanite_resolve.frag` gives `tree_nanite_route_resolve.frag.spv` with `-DTREE_WIND`. `tree_nanite_pose.comp`, `tree_nanite_route.frag`  `tree_nanite_resolve.vert` compiles with original names and suffix `.spv`. Targeted entourage of all seven shaders — `vulkan1.2`.

```bash
route=(uv run --no-project --with numpy --with pillow --with scipy python scripts/content/tree_nanite_step2_route.py)
"${route[@]}" prepare "$dds" "$out/route" --threshold 11
"${route[@]}" record "$pilot" "$spv" "$out/cards.tndg" "$out/route" cards "$out/cards"
"${route[@]}" record "$pilot" "$spv" "$out/opaque.tndg" "$out/route" opaque "$out/opaque"
"${route[@]}" report "$out/route" "$out/cards" "$out/opaque" "$out/frames" --height-cm "$fir_height_cm"
```

For the second pair, `prepare` receives `--card-set "$card_set"`. Generate the bindings of the original LOD flags `--card-level` command `fir_nanite.py`, then assemble `cards-l1.tndg` … `cards-l4.tndg` from the corresponding GLB and bindings. Place them with the original `cards-l0.tndg` in the route folder. Cash and its offline reconciliation are built by the following teams.

```bash
uv run --no-project --with numpy --with pillow --with scipy --with contourpy --with 'shapely>=2.1' \
  python scripts/content/mesh3d/blender/fir_nanite_contours.py "$fir_glb" "$dds/boughs-albedo.dds" "$out/route/contours.bin"
uv run --no-project --with numpy --with pillow --with scipy python scripts/tree_nanite_step2_offline.py \
  "$fir_glb" "$out/opaque.tndg" "$dds" "$out/offline-r2" \
  --card-set "$card_set" --far-geometry "$out/route" --route "$out/route/frames.tsv"
```

 `frames-stage2-r2-partial/pops.json` file uses the first four episodes. Take it 312 first-line `frames.tsv` both `route.jsonl`, trim copy MP4 up to 312 staff with `ffmpeg -frames:v 312 -pix_fmt yuv420p -c:v libx264 -preset ultrafast -crf 0` and call `report` module `tree_nanite_step2_route` with `SHOTS[:-1]` and `height_cm=1807.3584`.  324 in the low sun is extracted separately from each source MP4.
