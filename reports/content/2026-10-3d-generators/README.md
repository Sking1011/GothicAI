#  3D generators for items (stage 2)

> **Outcome, 2026-10-20:** users decided not to use neural networks generators 3D. Models build Claude in Blender on the concept of `image_gen`. [stage 2](../../../docs/own-content.md#stage-2-objects-and-construction).

 20 October 2026 study, no launches on the GPU. Licenses are verified by LICENSE files, model cards and pipeline code (links below). The generators themselves were not checked. Quality is judged by articles, [3D Arena](https://huggingface.co/spaces/3d-arena/3d-arena) rating and other people's measurements. Selection and launch of the pilot - for the user.

**Summary.**
- **Two candidates, both Microsoft, both MIT.** The chain is the same for both: text → concept `image_gen` → generator → processing in Blender without manual work → materials stage 1.
  - **TRELLIS.2-4B**: net 1536³, exit PBRAttributes, in the article bypasses competitors.  gated DINOv3: The user accepts the Meta agreement. Officially need 24 GB.
  - **TRELLIS first-hand**: above TRELLIS.2 in both 3D Arena ratings, no gated dependency, need 16 GB. The grid is coarser, only the color.
- **Who is better than the source, the source does not say** and contradict each other. I suggest that the pilot of A/B on some concepts.
- **Non-profit dependencies are both.** No need to remove the background: the concept is presented with a transparent background. nvdiffrast gaussian rasterizers are not needed: we do not bake the texture of the generator.
- **Hunyuan3D 2.x excluded under licence:** the result cannot be used or shown in the EU, UK and South Korea. TripoSG excluded: Importing diso under the CC BY-NC.
- **Where to count.** If `gothic-gemma` and `gothic-decider` are stopped, dev-ubuntu is free of 16,8 GiB  Ryzen only has about 9 GiB. For the pilot, we offer a lease: RunPod Secure, RTX A6000 48 GB $0,59 one hour, the entire pilot, up to $5.

## What you need from the generator

Textures of objects are placed with materials of the 1 stage from `materials.json`. So you need two things from a generator:
- **shape**: silhouette, flat boards, even edges, whole thin legs;
- **zone-marking**: where the tree is where the iron.

The baked texture of the generator does not go into the game. Color and PBR attributes are only needed for marking: the metallicity of TRELLIS.2 directly separates the hoops and tincture from the boards, the TRELLIS v1 remains the color of the tops.

Input: text → concept built-in `image_gen` Codex (like materials), one object on a transparent background, the view of 3/4, even light without falling shadows. Photos, mixes and textures of the original do not go to the entrance. From the original, only numbers are taken: the dimensions of bbox and the anchor point so that the object falls into place vob.

## Candidates

3D Arena — elo blind pair voting rating on 20 October 2026: "view" – by render, "grid" – by frame. In brackets, place among all models, including closed.

| Model | License of scales and code | Paid play, restrictions | Gated | Video memory | Output | 3D Arena: spectacle | Verdict |
|---|---|---|---|---|---|---|---|
| **TRELLIS.2-4B** (dec. 2025) | MIT | possible; restrictions only for dependencies, see below | no weight, DINOv3, yes | officially ≥24 GB, Linux; see "Where to count" | O-Voxel up to 1536³; dense mesh + voxels with color, metallicity, roughness, alpha; GLB  UV and 4096 cards (via nvdiffrast) without normal card | 1127 (18) / 1144 (11) | **candidate** |
| **TRELLIS** image-large 1,2B (dec. 2024) | MIT | possible; DINOv2 and FlexiCubes — Apache-2.0 | no | 16 GB, Linux |  FlexiCubes mesh on the 256 grid with the color of the vertices; GLB with a baked 1024 color, no PBR | 1304 (6) / 1330 (2) | **candidate B** |
| Step1X-3D (may 2025) | Apache-2.0 | possible | no | 27–29 GB (form + texture) | TSDF; there's symmetry control and sharp rib control; texture in SDXL, PBR not stated | no-ranking | stock, if both have TRELLIS edges; rent-only |
| Stable Fast 3D / SPAR3D | Stability AI Community | before $1 million; above license terminates; inscription "Powered by Stability AI" | yes | SF3D ~6 GB, SPAR3D 7–10,5 GB |  UV, albedo without light, normal; roughness and metallicity **single-number** | 1176 / 1061; 1113 / 1158 | it can be used on Ryzen, but the iron cannot be separated from the wood; gated |
| Direct3D-S2 (2025) | MIT | possible | no | 10 GB 512³ (worse) ~24 GB 1024³ | form | no-ranking | zone-marking |
| Pixal3D (TencentARC, may 2026) | MIT | possible; it is based on TRELLIS.2, dependencies are the same | like TRELLIS.2 | like TRELLIS.2 | PBR GLB one or more species | 1266 (13) / 1222 (8) | watch: Several species make up less of the backside |
| TripoSG (VAST, 2025) | MIT | **no without alteration:** `inference_utils.py` importingly diso (CC BY-NC 4.0);  RMBG-1.4 background is also non-commercial | no | ≥8 GB | form | — / 1221 (9) | excluded |
| Hunyuan3D-2.1 / 2.0 / 2mini (Tencent) | Tencent Hunyuan 3D Community | **no**: Territory without the EU, the UK and South Korea and outside it, you can not use and show Output (. 5c); with >1 million MAU you need a separate license | no |  10 GB form, PBR 21 GB texture, together with 29 GB | snag + PBR | 1284 (8) / **1358 (1)** at 2.0 | **excluded under licence**; 2.5 and 3.0 weights are non-weighted |
| SAM 3D Objects (Meta, nojab. 2025) | SAM License | commercial; trade restrictions, prohibition of military use | yes; in countries under comprehensive sanctions, access is not available | ≥32 GB, Linux | gaussians + a mixture with baked color | 1268 (12), gaussian | not suitable: sharpened under a photo with a mask |
| Roblox Cube 3D (text) |  LICENSE repository "CUBE3D RESEARCH-ONLY RAIL-MS", although on HF tag openrail | **no**: research | — | 16–24 GB | textureless | — | excluded |
| Cloud services (Meshy, Tripo, Rodin) | closed-loop | Meshy: on paid plans resources "Private & Customer owned", on free - CC BY 4.0 | — | — | PBR, strap | Meshy-6: 1355 (3) | stock outside its pipeline: the model is not fixed, the concept goes to a third party |

### Quality on utensils

There are no primary sources with check on flat boards and iron hoops. There's circumstantial evidence:
- **The sources contradict each other.** In the article TRELLIS.2 users have chosen it in 66,5% comparison 13,3% at Hunyuan3D-2.1 and 11,8% at Step1X-3D. On the 3D Arena, it is lower than TRELLIS v1 and Hunyuan3D-2/2.1 in appearance and on the grid (1 429 and 744 voices).
- **Known failures TRELLIS.2** (small)holes, steps less than voxel, close parallel surfaces merge into one with the averaged material. For a thin hoop on the board, it's a risk.
- ** TRELLIS v1 has a rougher grid:** the decoder is working on 256³, snare and the hoops will smooth out. The color of the tops will still mark them as a separate zone.
- **Backside** all models with one picture are made up. Therefore, the concept needs a type of 3/4, and failures are regenerated.
- **Sharp edges** only Step1X-3D ( `edge_type: sharp` and symmetry control). It's a stock if both TRELLIS will give soap edges.

### The Pitfalls of Licenses

- **TRELLIS.2  MIT itself, but the pipeline pulls three foreign components** ( `pipeline.json` and `setup.sh` repository):
  - `facebook/dinov3-vitl16-pretrain-lvd1689m` — image encoder, without it the model does not work.  gated repository, DINOv3 license: worldwide, free, commercial use not prohibited.  ITAR and military use are prohibited, trade restrictions and sanctions are required, a copy of the agreement must be attached to the distribution of scales we do (not distribute weights).  HF Agreement is accepted only by the user.
  - `briaai/RMBG-2.0` — background-extinguishment, CC BY-NC 4.0, gated. `preprocess_image` it is missing if the image has an alpha. But `from_pretrained` still loads the model at launch, so you need a local copy of the `pipeline.json` without the need for a new model `rembg_model`. It's a couple of lines.
  - nvdiffrast and nvdiffrec — NVIDIA Source Code LicenseOnly non-commercial use. They are only needed for baking texture in `o_voxel.postprocess.to_glb` and for preview rendering. We don’t need this texture: take `mesh.vertices`, `mesh.faces` and voxel attributes and sample them on the centers of the faces without a rasterizer. CuMesh and FlexGEMM — MIT.
- **TRELLIS first-hand**: `run(..., formats=['mesh'])` decodes only the mesh via FlexiCubes (Apache-2.0), with the color of the vertices. Gaussian and octotree rasterizers (Inria, non-commercial) and nvdiffrast are only needed for Gaussian, texture baking and previewing. The background shoots `rembg` with u2net, but only in the picture without alpha.
- **Hunyuan3D**: the ban also concerns the result: the game on sale in the EU would show Output outside the EU Territory.  2.0 has the same limitation as the 2.1. Under the same license and BPT, and markup parts P3-SAM / X-Part.
- **Stability AI Community**: threshold $1 millions are considered for revenue together with affiliates. If the license is terminated, it is necessary Enterprise.
- **Neural network retologies and part markup are not good for us:**
  - non-profit: MeshAnything V2 and FastMesh (S-Lab), MeshFlow (FAIR NC), PartField (NVIDIA);
  - BPT  P3-SAM – with limited territory Tencent.

  Enough Blender (Decimate, QuadriFlow) and markups by color or metallicity. If you need a separate part marker, there is a SAMPart3D under the MIT.
- **Concept `image_gen`**: the same conditions as the materials of the stage 1.

## pipeline

1. **Concept.** `image_gen` text from the style bible: one object, transparent background, 3/4 view, even light, without shadows and inscriptions. On the subject of the 2 concept. PNG — source: `image_gen` has no seed, PNG is stored outside git with SHA-256 in the registry, like materials.
2. **Generation.** Keeping raw bag and attributes (`.npz`), GLB with texture is not:
   - TRELLIS.2 — pipeline `1024_cascade`, voxel attributes;
   - TRELLIS v1 — `formats=['mesh']`, top-up.
3. **Blender windowless** (`blender -b -P`): CPU, on Ryzen through `gq`. GPU no need, Blender is not a model. Step by step:
   - scale in dimensions bbox replaceable `.MRM`, axes on OBB, anchor point as the original (number, not vertices);
   - cleaning: drain close peaks, remove small individual pieces and internal faces, close small holes;
   - simplification: Decimate (collapse) before budget, then planar with ~5° threshold for flat boards. Pilot budget: up to 1 500 triangles per small object, up to 3 000 on furniture; final - by FPS test bench on the Mac;
   - zone: each face is the metallicity and color of the nearest voxel (TRELLIS.2) or the average color of its tops (TRELLIS v1). `metallic > 0,5`,  v1 has a dark, undersaturated cluster, and it gives iron. The rest is divided k-means in OKLab on 1–3 tree-line. The tags are smoothed along the neighboring edges so that there is no crab;
   - UV in meters (1 unit UV = 1 m, further `scale` in `materials.json`):
     - rotational body (barrel) - a cylindrical projection around the axis;
     - the rest is a cubic projection along the OBB axes of the zone so that the fiber runs along the long side of the board;
   - normal: Auto Smooth ~30°, hard ribs split (glTF has no smoothing groups);
   -  `.glb` Export: glTF Material Name – `materials.json` Key, Like in Session Downloader own-meshes; group `extras.group`. Separately - the shape of collisions (convex shells), for the step of physics.
4. **Materials.**
   - **Option A (for pilot):** tile materials of the 1 stage by "zones - barrel"rivet, box"board, "wrought iron". They need to be generated by the pipeline of the 1 stage as ordinary materials, with their keys. Cheap and uniform style, but without wear in each item.
   - **Option B (later for notable items):** Blender bakes the tiles of the 1, AO geometry stage and wear on curvature into the atlas of the subject; the atlas becomes a separate record `materials.json`. It gives its wear and fine details to normals, but spends its memory on the textures of each object.
5. **Rethopology and LOD.**
   - A clean square grid is not needed: objects are static, do not deform. You just need to simplify the step 3.
   - LOD the engine is not needed now: `PackedMesh` cuts the mesh into slabs and does not choose the level of detail, the progressive LOD `.MRM` is not used.  Decimate 50% and 25% levels are added if FPS measurement shows (need to buildings).
6. **Register.** Recording:
   - `kind: mesh`, `replaces: <ИМЯ>.MRM`;
   - models with full revisions and licenses (generator, DINOv3 or DINOv2);
   - the concept, the seed, the parameters of the pipeline and Blender;
   - SHA-256 concept, raw mix and `.glb`;
   - original numbers used: bbox and reference point.

**What's left with your hands.**
- Selection: which option is better. This is what the user is looking at on the sheet.
- Failed generation is not corrected, but regenerated.
- **Chest and shop are not static mixes.** Chests - MOB with lid animation (`CHESTBIG_*.MDS`, `CHESTSMALL_*.MDS`). The benches and chairs are also MOB with a seating scheme; this must be confirmed by the census. Their shape can be generated in the pilot, but they will go into the game only with the loader of MOB models: nodes, interaction positions, a separate cover with an axis on the hinges. Cut the chest into the case and the lid can be a plane in height from bbox - this is automated, but requires eye inspection.

## Where to count

Measurement of `nvidia-smi` 20 October 2026.

| Location | Free for the generator | What fits | Price and interference |
|---|---|---|---|
| dev-ubuntu, normal window ( `gothic-gemma` and `gothic-decider` are stopped as in the `run-materials.sh`) | 5 136 + 7 376 + 4 658 = 17 170 MiB ≈ 16,8 GiB; disk 324 GB | TRELLIS v1 sideways. TRELLIS.2 — perhaps: in one other measure of peak, the average 8,65 GB with a budget of 40 thousand edges (on AMD shared memory,)port `trellis.cpp` work 1024³ map 16 GB.  3090 not checked | free-for-free; without combat lines and Strands while the window is running (downtime limit 60 min); not intersect with the texture pilot (Marigold) |
| dev-ubuntu, all four services have been suspended | ≈ 23,5 GiB | TRELLIS.2 sideways to official 24 GB | without ASR and TTS; the window rule does not allow this now, only with the user's permission |
| Ryzen, RTX 3080 via `gq` | ~9,2 GiB (desktop holds 0,86 GiB); **disk: Free 22,5 GB at `gq` 20 GB** | SF3D/SPAR3D. For both of them TRELLIS no memory, no place | free-for-free; step-by-step Blender (CPU, `batch`) |
| Rental: RunPod Secure, RTX A6000 48 GB | 48 GB | everything in the table, including Step1X-3D | $0,59/h, second by second; network $0,07 per GB per month (40 GB — $2,80); cardage |
| Rental: RunPod Community, RTX 4090 24 GB | 24 GB | both TRELLIS | $0,34/h; no network volumes, weights to pump every time |
| Rentals: Vast.ai | 4090: $0,40–0,67/h; A100 80 GB $1,00–1,47eh | everything | momentarily; storage and traffic at the price of the host |

Prices removed from 20 providers in October 2026. Only our concepts are used for rent, the original does not get there.

## Recommendation

1. **The generator is selected by the pilot of A/B: TRELLIS.2-4B vs TRELLIS v1**, on the same concepts `image_gen`. The texture of the generator is not baked, the zones are marked by metallicity and color.
   - If the user does not accept the DINOv3 agreement, TRELLIS v1 remains: no gated dependencies, in the usual window dev-ubuntu.
   - If both have bad edges, the next round is Step1X-3D.
2. **Pilot - on loan** (RunPod Secure A6000). So do not stop dev-ubuntu services and do not occupy the pilot window textures. Constant work (hundreds of items) can then be transferred to the dev-ubuntu window if the winner meets the 16,8 GiB. It's measured in the same pilot.
3. **Processing** —  Blender script on Ryzen, materials - variant A.

## Pilot: 5 items

The user launched the pilot 2026-10-20. [Goals, sizes and 10 concepts ready](../2026-10-3d-pilot/README.md): the original only transmits numbers, the generator receives the text; PNG with real alpha stored outside git and checked against a copy of dev-ubuntu.  3D and Blender are performed by separate tasks.

**Objects.** The barrel (`NW_HARBOUR_BARREL_01`, it takes the loader own-meshes), the drawer, the table - static `.MRM`, go into the game. The chest and the bench are only a check of the shape, the game is not yet going (see above).

**Steps.**
1. **Concepts:** 5 × 2 concept `image_gen`. Codex, subscription ChatGPT.
2. **Generation:** 10 concept × 2 sid × 2 model = 40 variants on RunPod A6000. Along the way, the peak of memory of each model is the answer to the question "will fit into the window dev-ubuntu".
3. **Control without neural network:** Codex writes a parametric script Blender for barrel and box (drifts, hoops, boards). This is a test whether a neural network is needed for simple utensils.
4. **Blender on Ryzen** (`gq batch`): steps from the "Pipeline", the sheet "concept → raw bag → the result with materials" for each option, the model next.
5. **Game:** the best barrel - in the game through the booter own-meshes, the picture "was → became" on the Ryzen.

**Limits.**
- Rent: Until 3 GPU-hours and $5 with; squatting off at the end.
- Sids: no more 2 per concept and model, no repeat laps. If less 3 items from 5 received at least one suitable option - stop and report, not the second circle.
- We download only the weights TRELLIS.2 and TRELLIS (MIT), DINOv2 and - after acceptance of the agreement by the user — DINOv3. RMBG-2.0 slip-on.
- Ryzen: before installing Blender free up space (now free 22,5 GB), folder `~/gothic-ai/3d-pilot/`.

**A good option** — without holes in sight, planks are flat, edges straight, legs whole, hoops and tinting are marked as iron. The user looks at the sheet and selects the model.

**What the user needs.**
1. Accept or reject DINOv3 agreement on Hugging Face (license DINOv3, Meta). Without him, the pilot only goes with him TRELLIS v1.
2. Allow rent (RunPod or other provider, before $5) or select a window dev-ubuntu.
3. Launch the pilot.

## Sources

- TRELLIS.2: [README](https://github.com/microsoft/TRELLIS.2), [LICENSE (MIT)](https://github.com/microsoft/TRELLIS.2/blob/main/LICENSE), [article](https://arxiv.org/html/2512.14692), [model-card](https://huggingface.co/microsoft/TRELLIS.2-4B), [`pipeline.json`](https://huggingface.co/microsoft/TRELLIS.2-4B/blob/main/pipeline.json), `setup.sh`, `trellis2/pipelines/trellis2_image_to_3d.py`, [`o_voxel/postprocess.py`](https://github.com/microsoft/TRELLIS.2/blob/main/o-voxel/o_voxel/postprocess.py); [CuMesh (MIT)](https://github.com/JeffreyXiang/CuMesh); memory-measurement: [blog](https://hawkymisc.github.io/blog/trellis2-vs-hunyuan3d-gfx1151.html), [trellis.cpp](https://github.com/pwilkin/trellis.cpp).
- [DINOv3 (gated)](https://huggingface.co/facebook/dinov3-vitl16-pretrain-lvd1689m), [license DINOv3](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md); [RMBG-2.0 (CC BY-NC, gated)](https://huggingface.co/briaai/RMBG-2.0).
- [nvdiffrast LICENSE](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt), [nvdiffrec LICENSE](https://github.com/NVlabs/nvdiffrec/blob/main/LICENSE.txt), [diso (CC BY-NC)](https://github.com/SarahWeiii/diso).
- TRELLIS: [repository](https://github.com/microsoft/TRELLIS), `trellis/pipelines/trellis_image_to_3d.py`, [configurator](https://huggingface.co/microsoft/TRELLIS-image-large/blob/main/ckpts/slat_dec_mesh_swin8_B_64l8m256c_fp16.json), [FlexiCubes (Apache-2.0)](https://github.com/MaxtirError/FlexiCubes).
- 3D Arena: [space](https://huggingface.co/spaces/3d-arena/3d-arena), data from `api/leaderboard` and `api/leaderboard?vote_type=topology`.
- Hunyuan3D: [2.1 LICENSE](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE), [2.1 README](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1), [2.0 LICENSE](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE), [Hunyuan3D-Part](https://github.com/Tencent-Hunyuan/Hunyuan3D-Part), [BPT](https://github.com/Tencent-Hunyuan/bpt).
- [Step1X-3D README and LICENSE](https://github.com/stepfun-ai/Step1X-3D), [Pixal3D](https://github.com/TencentARC/Pixal3D), [Roblox Cube LICENSE](https://github.com/Roblox/cube/blob/main/LICENSE).
- [Stable Fast 3D](https://github.com/Stability-AI/stable-fast-3d), [SPAR3D](https://github.com/Stability-AI/stable-point-aware-3d), [Stability AI Community License](https://stability.ai/community-license-agreement).
- [TripoSG](https://github.com/VAST-AI-Research/TripoSG), [Direct3D-S2](https://github.com/DreamTechAI/Direct3D-S2).
- SAM 3D Objects: [LICENSE](https://github.com/facebookresearch/sam-3d-objects/blob/main/LICENSE), [setup](https://github.com/facebookresearch/sam-3d-objects/blob/main/doc/setup.md).
- Rethopology and parts: [MeshAnything V2](https://github.com/buaacyw/MeshAnythingV2), [FastMesh](https://github.com/jhkim0759/FastMesh), [MeshFlow](https://github.com/facebookresearch/meshflow), [PartField](https://github.com/nv-tlabs/PartField), [SAMPart3D](https://github.com/Pointcept/SAMPart3D).
- [Meshy: prices and rights](https://www.meshy.ai/pricing).
- Rentals: [RunPod pricing](https://www.runpod.io/pricing), [RunPod network volumes](https://docs.runpod.io/storage/network-volumes), [Vast.ai billing](https://docs.vast.ai/documentation/reference/billing).
