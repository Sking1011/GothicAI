# Automatic pipeline of 3D models: how it is built with AI

 2026-11-03 study, source reading only, no launches. User question: models are made with "a creak, almost manually". How to build automatic pipelines, and what to take from this.

The generators and their licenses were disassembled earlier in the [2026-10-3d-generators](../2026-10-3d-generators/README.md). Here is the pipeline itself: stages, gluing, inspections.

**Summary.**
- **All mature systems are a chain of stages with their own model or tool on each and with a check between them.** Example — Hunyuan3D Studio (Tencent, 2025). Its chain: concept → posture → shape → parts (P3-SAM) → completion of parts (X-Part) → low-poly mesh (PolyGen) → UV (SeamGPT) → PBR → rig. A man looks at the gate, not at every step.
- **Weak stages are all the same: grid and sweep.** Generators give a tight fused grid. For the main subjects, retologies and UV are still watched by a person. For background objects, such as our furniture at normal distances, they are made automatically.
- **Agents writing Blender code are our current path, and they have the same troubles.** BlenderWorld (2026) tests 13 models on 223 tasks:
  - models see what is wrong, but they do not turn what they see into a correction of form;
  - self-check "by eye" missed the detail at 32 % shorter than the specified.

  Helping:
  - numerical checks of sizes and touches;
  - several angle;
  - library of ready-made receptions (LL3M has a database on the API Blender).
- **The automatic judge only works with a rigid shooting protocol.** Cheap metrics like CLIP on rendering guess at the case level. The VLM judge’s agreement with people depends on how the object is shot, no less than on the model. That's what we got on the beds: the cloth visible in the close-up disappears on the 2 mipe in the game.
- **We are most profitable not a new model, but gluing and early inspections.** This is a run-through of the set recipe and preview "as in the game" before shooting. From models it is worth checking segmentation into parts instead of manual cutouts. Restrictions – in the "section What the user decides".

## Where we have handmade

Measurement on the set `city-furniture` (2026-11-02…03):
- **Model - a separate script for the subject.** V `scripts/content/mesh3d/blender/` 188 files, each object has its own `.py` and `.json`. General parts (`parts.py`) are reused little.
- **Marking of parts - with hands.** V `gen.json` route B cut-outs under their parts (`cut x/az/y`), simulation colliders (`coverlet-bed*.json`), color scale windows - numbers taken from the mix with the eyes.
- **Material - a new generator for fabric.** `wool_cloth.py`  `hessian_cloth.py` is written under one bed each. Calibration by mip and contrast was found only on the 13 set.
- **Mistakes are only visible in the game.** Before acceptance, there were 14 sets of `orig-set-*` and several circles `furniture-r*`. The 11 and 12 sets in the game were the same: the reason is the mip and contrast, not the files, and before shooting it was not visible.
- **Steps stick together with hands:**
  -  `dev-ubuntu` generation in the stop window Gemma;
  - `gen_prop`, `furniture_gen grade/pack`, `compose`;
  - shooting on Ryzen via `gq`, sheets.

  Between Steps – Copying and Manual Launch.

## How other projects handle this

### 1. Stage chain

- **Hunyuan3D Studio** ([arXiv 2509.12815](https://arxiv.org/abs/2509.12815)) — fullest open-source scheme. Only three modules have numbers:
  - X-Part — Chamfer 0,11 against 0,17  PartField;
  - SeamGPT —  13,0 distortion against 18,4 in xatlas  FAM;  Toys4K is almost level, 1,95 vs 1,98; 20 the artists gave about 4 from the 5;
  - P3-SAM — 81  PartObjaverse-Tiny with connectivity.

  The remaining modules are shown only in pictures.
- **Commercial** ([Meshy game-asset-pipeline](https://github.com/meshy-dev/game-asset-pipeline), [Atlas](https://atlas.design/guides/ai-3d-asset-pipeline), Tripo P1.0  GDC 2026) – the same chain via API: image → form → retologies under budget → UV → PBR → LOD → GLB with origin. Promises "'without rework'" independently unconfirmed.
- **Overview 2026** ([arXiv 2604.23629](https://arxiv.org/abs/2604.23629)) the main gap is called "end-to-end assetization": there are separate stages, there is no through ready-made asset. He offers an assessment on four axes: geometry, view, suitability for the engine, physical plausibility in the scene.
- **Studio experience (GDC 2026).** Dense grids require simplification and LOD with hands.  GDC survey: generative tools used by 36 % of developers. There are almost no reviews on the props in the open access: [ Meshy report with studios](https://gdcvault.com/play/1035369/AI-Generated-3D-Assets-No) is only available in the GDC Vault.

### 2. Parts

- **P3-SAM + X-Part** ([Hunyuan3D-Part](https://huggingface.co/tencent/Hunyuan3D-Part)). P3-SAM cuts any mesh into pieces with frames. X-Part completes each part as a whole: a closed surface, including where it was closed by the neighboring one. Open light version X-Part.
- **OmniPart** ([arXiv 2507.06165](https://arxiv.org/abs/2507.06165)) first it spreads the frames of parts on 2D-masks, then generates all parts at once based on the TRELLIS.
- **PartCrafter** gives several separate mixes of parts from one picture, **HoloPart** completes the incomplete parts.
- **Why would we:** the fabric, iron and wood are parts of. They are now cut out by the `cut` windows taken with their eyes.

### 3. Budgeted grid

- Autoregression models of the "grid like an artist": [MeshAnything](https://arxiv.org/abs/2406.10163), [Meshtron](https://arxiv.org/abs/2412.09548) (NVIDIA, up to 64 thousand) [FastMesh](https://arxiv.org/abs/2508.19188) (1 thousand vertices per 7 s  8 times faster than BPT), PolyGen in Hunyuan3D Studio.
- They convert the dense grid of the generator into a grid with ribs in shape. Classic spare path – Instant Meshes or Blender Decimate with baking normals. We're now Decimate and baking.

### 4. Deployment

- [ArtUV / SeamGPT](https://mlanthology.org/iclr/2026/chen2026iclr-artuv/) (ICLR 2026)  SeamCrafter (DPO) predicts how the artist cuts the stitches. The win over xatlas is big on difficult grids and almost zero on simple grids. Failure: if the share of seams outside 0,1–0,35: cut too much or little.
- For our objects, where the texture is an atlas baked from tiles, the seams are almost invisible. Here's a little win.

### 5. Texture on the finished grid

- TRELLIS.2  Hunyuan3D-Paint draws PBR by species and reduces them to UV. Meshy Retexture puts PBR on existing deployment. [LumiTex](https://arxiv.org/abs/2511.19437) stitch pendant.
- General reservation of sources: texture does not correct the shape, seams and fine places are checked with the eyes.
- Our path is already stronger for the Gothic engine: zone tiles, baking and calibration according to the original. Generative texture is not in the game, the solution [2026-10-3d-generators](../2026-10-3d-generators/README.md).

### 6. Agents who write code Blender

- **[LL3M](https://arxiv.org/abs/2508.08228)** — team of agents: plan, search, code, debugging, editing. General code context, BlenderRAG database on API documentation, code and render self-criticism.
- **[BlenderWorld](https://arxiv.org/html/2610.23986v1)** (2026) — 13 models, 223 problems, 2651 binary criterion, 8 type score Cycles.
  - Consolidated assessment: GPT-6-Astra — 79,9, Opus-5 — 73,0, GPT-5.6-Sol — 67,7. Perfectly solved 42 %, 26 % and 16 % problems respectively.
  - The number of views of the render is not related to the result: Opus-5 watched 27 times per task, Astra — 15, and Astra above.
  - Typical failures: flat cards visible from only one angle; distorted detail; touchless; self-testing that measured the wrong thing.
- **[CodeGen-3D](https://scholarworks.sjsu.edu/cgi/viewcontent.cgi?article=7835&context=faculty_rsca)** (IEEE Access, 2026): rendering. **[3D-Agent](https://devtalk.blender.org/t/3d-agent-blender-ai-assistant-built-a-multi-agent-system-on-top-of-blenders-mcp-and-python-api-and-sharing-architecture-learnings-for-the-lab-discussion/44260)**: without vision, the code goes bad for a 3–4 step.
- **[MeshCoder](https://neurips.cc/virtual/2025/poster/117054)** (NeurIPS 2025) translates the point cloud into editable Blender code in parts. **3DCodeBench** translates Infinigen factories into separate scripts with a VLM critic in several types.
- **Conclusion for us:** our way — "Claude writes a Blender script by concept and measures" — is this class of systems. His weaknesses are known and repaired not by a model, but by a dressing:
  - library of proven techniques instead of a new script for the subject;
  - numerical checks of sizes, touches and budgets;
  - several angles at each inspection.

### 7. Automatic judge

- [Intermodel Protocol VLM Judges](https://arxiv.org/pdf/2606.18451) junction:
  - two-family model judges;
  - pair-check;
  - cheap proxies, CLIP in rendering, at the case level.

  "Judging to Improve" teaches TRELLIS by such a judge.
- [3D-DefectBench](https://www.alphaxiv.org/abs/2607.10826) showed that the consent of the judge with people depends on the render, on the evidence submitted and on the setting of the task.
- We already have this in part: `remaster-reviewer`, a blind couple in two orders of magnitude. What is not – a protocol that shoots an object as the player sees it: the same pixel density, mip and light.

### Traps that call the sources

- Promises "‘ready for the engine’" without independent measurements.
- Tight generator grid. Simplifying it is a separate stage, not an option.
- Judge by one kind skips flat cards and backs.
- Agent's self-test measures the wrong object. Numbers must be matched against the target of the file, not against what the agent has named the target.
- Licenses Hunyuan3D 2.x excluded ([2026-10-3d-generators](../2026-10-3d-generators/README.md)).  Hunyuan3D-Part license must be verified separately before any launch.

## What do I suggest you take

Reduced benefits per hour of work.  1–3 points – no new models, within current rules.

1. **Recipe set and one run.** One file per set: items, form sources, parts, materials, budgets. One team takes it through all the stages -- generation or assembly, parts, baking, packaging, `compose` -- and it gives you a sheet. A stage that has nothing to do is passed through the fingerprint of the entrances. Slack's almost there: `furniture_gen.py`, `gen_prop.py`, `bake_atlas.py`, `building_set.py`. Lacking common input and cache.
   - Acceptance: `city-furniture` is reassembled by one command with the same result, byte to byte by texture.
2. **Preview "like in the game" before shooting.** Render in Blender with a pixel density of the game at a normal distance: 5,7 mm per pixel by the bed, texture on the desired mipe, light without glare, as in the engine. Nearby - the original as well. It is a numerical check on the target:
   - bbox and-point;
   - triangle-budget;
   - contrast on two scales against the original (`match_contrast` already measures the);
   - touching;
   - 4 angle.

   Shooting in the game is the last test, but not the first.
   - Acceptance: on 11 and 12 sets, the preview shows the same thing as the game showed, that is, there is no difference.
3. **Library of materials and techniques instead of scripting for the subject.**
   - Fabrics – `wool`, `linen`, `hessian` – one generator with presets calibrated by mip.
   - Draping - one `drape.py` with presets of flax, wool and bags. Colliders he takes from the mesh of the object, not from the sizes taken by hands.
   - Details - board, profile, loop, rivet - in `parts.py` with examples like BlenderRAG  LL3M.

   A new subject is assembled from them, a new script is written only under the new one.
   - Acceptance: The next bed or table is made without a new one `.py`.
4. **Pilot of automatic partitioning** (need to be decided by the user). Parts of the B route mesh are marked by the model, not by `cut` windows taken with eyes. Candidates – P3-SAM/X-Part, if licensed, or other open part segmenters. Pilot on 5 `city-furniture` items vs. hand marking on `dev-ubuntu` in window as TRELLIS.2.
5. **The model of "grids like an artist" instead of Decimate** — only if 2 indicates that the grid is visible in the game. On our range and budgets, the 4–22 thousand triangles are not a bottleneck yet.
6. **Automatic judge** — after 2, on its renders. The current `remaster-reviewer` gets "in-game" footage and numbers, the final is still behind the user’s eye.

I do not take the (ArtUV) and generative PBR texture: with our scheme "atlas baked from tiles", there is almost no gain.

## What the user decides

- ** 1–3 - within the current rules.**  3D generators are used only in the set of furniture in the city (`AGENTS.md`, solution 2026-11-02).
- ** 4 adds neural network to pipeline.** Part segmentation is not a shape generator, but a pattern of the same kind. Needed:
  - consent;
  - license;
  - acceptance-note.
- **Expanding the B route beyond the city's furniture** — singularity. Without it, new sets go the way "Claude builds in Blender," and 1–3 points accelerate it.
