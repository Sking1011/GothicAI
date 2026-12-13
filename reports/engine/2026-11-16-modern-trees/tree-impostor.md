# Imposer of his own pox

## Discussion

### What is used in other engines

- Fortnite with switched off Nanite it uses the upper hemisphere 12 × 12 species 2048² (~171 cell-text). Epic indicates eight triangles per card, mixing three closest species (one on the mobile path) and capturing from two cell resolutions. Burn the base color, normal, mask coating, depth and, if necessary, additional channels of material. The depth serves both for shift sampling and for matching the surface depth with the rest of the scene. There is a single shift and iterative sampling of depth. [Epic Impostor Baker](https://dev.epicgames.com/documentation/unreal-engine/impostor-baker-plugin-in-unreal-engine)
- Ryan Brooks' plugin has been published for UE4. The issue itself left a public repository, but the article page now gives only the title. The number of Fortnite species and parallax variants in this note are taken from documentation Epic. The Amplify documentation confirms triple mixing on the octahedron, the advantage of baking with the previous LOD and the need for fields around the cells (in the example of 32 texel). The upper hemisphere is losing its lower angles. Separate adjustment of shadow view and displacement is necessary due to the difference in depth from the camera and from the light. [Brooks Repository](https://github.com/ictusbrucks/ImpostorBaker), [Amplify Impostors](https://wiki.amplify.pt/index.php?title=Unity_Products:Amplify_Impostors/Manual)
- Guerrilla describes separate disturbances for two cascades Horizon Zero Dawn.  S1 takes visible LOD3 with alpha test and animation. For S2, the interference is reduced and the alpha test and animation are turned off. The wind of trees consists of the inclination of the trunk, the course of the branches and the movement of the leaves. Global field is locally around the camera, the field calculation is indicated as ~150 µs. The exact thresholds of switching to imposter on these materials are unknown. [Gilbert Sanders, GDC 2018](https://media.gdcvault.com/gdc2018/presentations/gilbert_sanders_between_tech_and.pdf)
- After averaging, the alpha test can throw out an entire sheet on a rough mipe.  Yuksel distribution of alpha in the construction of mips retains the share of tested texels. [Study and examples](https://www.cemyuksel.com/research/alphadistribution/). The remaining options and numbers are collected in [farwood](research/opt_far.md). In particular, the proposal to leave the stem wind and draw a card in VSM there was a hypothesis. For the threshold of this task, the stationary imposter and the separate 3D caster are checked below.

### Engine data

- `main.frag` writes albedo RGB and bits of material in RGBA8, normal code in R32U, ORM in RGBA8 with cards on, the remaining movement for TAA and the depth of rasterization. Lighting by the sun, lamps, sky and samples and fog are applied after. The base color comes from DDS after a regular sample. `normal` DDS — DXT5nm, its XY lie in the alpha and green channel, normal is translated from the tangential basis of the surface.
- `COLOR_0.a` scals the unit normal of the vertex to a length `0,5 + 0,5 · A`. After interpolation, `crownOpenness` restores openness with a margin of the upper tenth. The coating is checked by alpha texture before working with the color of the top. For two-way entries, `same` keeps the normal sign on the back, `flip` unfolds. The crown and foliage bits in albedo A transmit to light the encoded crown shadow from ORM A and the lumen fraction from the lumen from the ORM B.
- CPU measures the height of the box and applies `MeshLevels::pick` with a return at 110 % threshold. `StaticMesh::levelMeshlets` it gives a cut of one 3D level per material. Ray scene  BLAS is the last 3D level. Leave the cut of the last GLB for shadows after switching, and in the G buffer send one card to the object. For this purpose, the main pipeline of the rough cut command can be turned off separately from the shadow. Cards are drawn by instantiation in the same G buffer, without mesh shaders, bindless and edits `visibility_pass.comp` or `drawclusters.*`.  Metal already has the usual pixel depth and pixel in other passes.
- We leave shadows behind L4. This preserves geometry, alpha test and VSM sampling and cascades, including light from the bottom of the lamps. Shadows win remains behind 1 plan step.

### Burning and level selection

Capture options in the engine - read maps of a real G buffer with an orthographic camera or convert the material to a separate capture passage. The common material would give the greatest sample accuracy, but would require a new render mode, a GPU readback series and a separate baking assembly. Blender it is suitable for geometry, but its tangential basis, filtration and foliage material would have to be adjusted separately. Selected deterministic CPU capture from the latest GLB and the same DDS set. It repeats the rules of the alpha test, the side tangent to normality and the openness of the current material. Check against the game frame is necessary, because rasterization, filter and TAA remain different. The light does not enter any layer.

The sphere is needed entirely because of the ledges of the island and future buildings. The initial format is 12 × 12 direction of the full octahedron, the cell 128² with fields, three cards 1536² mipa. Channels contain color and coating, octahedral normal and depth, ORM and openness. In three adjacent directions, we search for a surface with one correction shift in depth, mix with the weight of the coating and write the restored depth in a G buffer. Cell fields and a limited chain of mips hold the sample within its species.

Source of spruce A - the existing step 1/32, 1 408 triangles. Baking with 1/8 would carry the 5 639 triangle silhouette into a card and give a jump after L4. Entry threshold: 49 px: just below the L4 boundary 50 px. Return to the 53,9 px. For spruce height 18,07 m at vertical angle 67,5° input roughly 298 plough 1080p and 398 plough 1440p.  100 px is suitable for a diagnostic pair. It leaves up to 0,78 px of the top stroke in a rush by the law of attenuation and bypasses L4.

With 53,9 px, even at the near exit boundary, the top has a designed maximum stroke 1,62 px before fading, paws 1,40 px, needles 0,06 px. Thresholds of total shutdown, respectively 2,5, 3 and 0,5 px. The residual stroke of all three is zero for the usual view of spruce A. When comparing 100 px, wind is considered as a known source difference. [Wind attenuation](tree-wind.md#4-distance-attenuation)

Starting transition uses existing rigid shift with hysteresis. To evaluate, you need a clip of 30–400 m, 3D frames and cards from the same cameras in 100 and 50 px, silhouette area, IoU and brightness difference where side masks are available. If the pair silhouette and tone converge, and the clip is noticeable the transition, the next candidate will be a complementary noise threshold. Stand budget – two Ryzen launches, about 12 window minutes, and one run Metal. In the third form of the test bench, with 300 m, the triangles of the frame are fixed.

## Implementation

Baking uses a box of the main mesh and will wipe the last GLB. Every cell 128² contain species 96² plough 16 field-text. When building mips, the coating is averaged, and color, normal, depth and ORM are weighed by the coating. Transparent Texels are copied by the attributes of the nearest coated Texel of the same kind. On TAA, the coverage threshold shifts by frame, without TAA, the threshold applies 0,5.

| DDS, DXT5 | Channels |
|---|---|
| `albedo` | RGB — base color, A - coating |
| `surface` | RG — octahedral normal in the space of the mesh, B - openness, A - depth along the axis of the species |
| `orm` | RGB — AO, roughness, metal or lumen of foliage, A - class of material |

All three cards are sized 1536², 144 five verses and five verses (each one 3 142 784 byte). Eel A uses the accepted GLB and the original DDS. Two baking with separate catalogs gave bytes the same cards:

| Map | SHA-256 |
|---|---|
| `albedo` | `5c95a2fbd6766b2f4986367c49ef68a7b0ab1cd926ccb3315e43cffcf5903ee9` |
| `surface` | `9626de1d245c863c02f09b6ea86a59bf4a3be5ee6f2d0f0fb893db6ab12c73e1` |
| `orm` | `ea581f622defdb6bf1f14dc5342fd53bdc944aa0402995781e8e6e444ddac5c3` |

After building a `fir_set.py probe --levels` or `fir_set.py forest --levels`, run a baking command for a new set before connecting it. The collector requires a new name of the set and writes steps in it GLB. When replacing the GLB last step in the finished set, repeat the baking for the same set.

The baker atomically updates the last step of the selected mix in the `meshes/meshes.json`. The paths of the cards in the steps are relative to `meshes/`. Parallel launches for one set are waiting for each other. After the index is published, the baker deletes the previous baking cards if there are no more links to them.

```sh
uv --offline run --no-project --with numpy --with scipy --with pillow python \
  scripts/content/impostor_bake.py ~/.local/share/gothic-ai/remaster/trees-fir/tree-impostor OWN_TREE_FIR_A_4 --px 49
```

The test bench set is in `~/.local/share/gothic-ai/remaster/trees-fir/tree-impostor/`. The basis is taken 1 007 positions of the forest `tree-lod-1024` and a separate spruce on the eastern hill. All these positions refer to the adopted `OWN_TREE_FIR_A_4` mesh with four levels of `lod4/fir-probe-4`. Dimension of recorded GLB by height 18,47 m. With standard projection 1080p threshold 49 px roughly 305 scale 1.

The path works for static visuals with opaque materials and alpha test, with UV and DDS cards set. Materials with UV animation, projection, glow and special lighting model remain behind the 3D. On a device without BC3 or if the card loading error occurs, the engine leaves the 3D chain. Cards are cut off by a pyramid on CPU and the depth check in the G buffer. GPU-the sight counters of the medlets may include sections of the shadow command, since the visibility lists are still common. `mesh_impostors` counts the cards sent and `triangles` counts the triangles of Vulkan passes, including shadows.

## Test setup

- Python- `test_fir_set.py`, 7 tests passed. Repeat the real baking checked three files bytes. SHA-256 full GLB spruce A matched the original and bench sets (`4e2ff42209be7ebc3359d2d841bb717a42fa132337112b0b788e47cf6b9e8eac`).
- Two target engine tests on Ryzen passed `gothic-material-texture-test` (2 546 586 statements) and `gothic-mesh-gltf-test` (11 699). The GLTF test checks the recording with and without an imposter, recording and satin errors, switches and step selection near the threshold.
- Island on Ryzen passed 900 frames, four transitions and 835 program approvals.  1 481 track, prohibited tracks 0.
- One launch to the ground Apple M1 Pro I uploaded the atlas and saved the frame Metal force-step 1920 × 1080. The Absolute Way — `~/.local/share/gothic-ai/bench-runs/tree-impostor/metal/lone-100px.png`. The test bench ended on the 360 limit with waiting for the wind before the second frame, CSV did not survive. On the general area around the Vulkan (1 813 pixels spruce), the correlation of brightness of Metal and Vulkan was 0,979. The three shader variants also went through local compilation via SPIRV-Cross and Metal.
- The first launch on Ryzen saved the 99,6 and 49,8 px frames and proved the choice of the stage by the G buffer IDs 5. Diagnostics included for the entire launch, wrote full buffers and during the flight.  300 limit with triggered after 665 recording frames without measurement with 300 m. At its next launch, `impostor probe on/off` limits diagnosis to four paired frames. `impostor off`  `impostor auto` gives two counters from one point. The flight passes the same range of distances per 9 s.

### Triangles with 300 m

One view of the `perf-trees.bench` camera 1920 × 1080.  Vulkan `triangles` counts all passes, including shadows. Median by line `geometry_done=1`:

| Mode | Staffing | Triangles in the frame | Cards in a G buffer | Items on L4 |
|---|---:|---:|---:|---:|
| Imposer off | 120 | 5 517 306 | 0 | 1 008 |
| Imposer on | 123 | 4 130 014 | 983 | 25 |

Difference: 1 387 292 triangle (−25,1 % in total frame).  983 switched instances have a budget of G buffer geometry changes from 1 408 to 2 triangle per instance (704 times). Calculation of the selected steps before cutoff for 1 008 firs gives 1 419 264 → 37 166 triangles geometry of G buffer (38,2 times). The shadow passages continue to be used L4. CSV and two frames -- catalogue `/Volumes/shared/gothic-ai/tree-impostor/acceptance/`.

### Flight and couples

 Ryzen 's second launch ended with 173. Clip `/Volumes/shared/gothic-ai/tree-impostor/acceptance/forest-fly.mp4` contains 270 frames at 30 frames / s, size 1920 × 1080. The camera moves from the edge of the forest from about 30 to 400 m. First and second pair columns – a common choice of 3D level and forced imposter with one camera. Change of tone calculated by the brightness of Rec.709 in each mask G buffer. IoU — mask crossing area divided by the unification area.

| Height ate in the shot | Selected GLB | Mask pixels, GLB - imposter | IoU | Average brightness, GLB → imposter | Average absolute brightness difference at the intersection |
|---:|---|---:|---:|---:|---:|
| 99,6 px | L3 | 2 110 → 1 830 (−13,3 %) | 0,685 | 50,61 → 51,71 | 8,02 |
| 49,8 px | L4 | 459 → 459 | 0,762 | 67,52 → 68,73 | 5,37 |

The frames and masks lie in `/Volumes/shared/gothic-ai/tree-impostor/acceptance/`. The pairs 3840 × 1080 lie on Mac in `~/gothic-ai/tree-impostor/pairs/`: `lone-100px.png`, `lone-50px.png` and `forest-300.png`. Play-in-the-play threshold 49 px. In the background check 99,6 px card-in-charge L4 compare L3. The video changes check the lead and user.
