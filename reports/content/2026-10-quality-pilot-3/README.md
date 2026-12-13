# Materials Quality Pilot, Iteration of 3: Contrast and Fine Detail

20 october 2026. Eighth material added — **NW_CITY_WINDOW_03**. After reshooting **facade 3a/3b — 1,0472 / 1,0533** on the local part of the full frame relative to original (threshold ≥0,90); iteratively 2 — 0,7444. The windows are visible in all three sections of the facade. Two new games have given **14  exit 0, 8/8 Substitute and 0 Open Target Originals** to each set; original  pilot-2 reused in the same SHA binary. Outcome — **28 measurements and seven newly assembled JPEG**.

![The main frame - facade with windows: original / 2 / 3a / 3b](facade.jpg)

## Iteration processing 3

`quality_pilot_3.py prepare/build` assembling **3a** from selected 2 iteration sources and selected final WINDOW_03 albedo from the city-3, **3b** from six new images and previous images BODENDIELEN/HAFENKAI. Everyone **58 records, eight substitutions, 50 of unchanged records and 150 bytes matching with city-3 DDS**.  content and previous staging sets are unchanged.

1. The former seven: the original `roof_canvas` at ROOF_INSIDE → Lanczos 1024² → junction ox middle-point. WINDOW_03: one physical module 193×214 cm → cutting the U-bump on the original canvas single-handed 2D LanczosResembling periodic neighbors only U in 1024² color. V stitched.
2. Detector; only the marked entrance receives IID. In linear RGB over channels `in × clamp(G(IID) / G(in), 0.25, 4)^0.5`, Gaussian σ=32 px.a twist. Small dark edges remain in the starting band. The flag is only being recorded.
3. `material_detail.py`: `L=ln(Y+0.001)`,  box filter strips with full resolution twisted B12/B36/B108 filters. The base relative to the average gets g0, bands k3/k9/k27 — g1/g2/g3; part of `L−B4` gets `min(g1,1.5)`. According to the final PNG after color, up to eight amplification updates in both directions are performed, tolerance ±3%; g0 ∈ [0.8,1.6], g1…g3 ∈ [0.5,3].
4. After `RGB_lin × exp(L'−L)` is taken `M=max(R,G,B)`. Primary M>0.7 apply `M'=0.7+0.3*tanh((M−0.7)/0.3)` common  M'/M multiplier to all RGB channels. Then pruning [0,1], mid-color correction, measurement and detector. Normal/ORM — the previous CPU filter from the final albedo.

**The trimming is equal to 0 for all 16 finite materials**, color-correcting. Shoulder on the maximum channel - the decision taken by the leader for compression of bright places with a common multiplier RGB. `clipped_pixel_fraction` counts pixels with at least one cut channel when amplified after the shoulder or subsequent color; it's not the fraction of white pixels in a finished PNG, nor the fraction of pixels under the shoulder.

Share of pixels under the shoulder (`shoulder_pixel_fraction` in [material-metrics.csv](material-metrics.csv)) — `mean(max(R,G,B) > 0.7)` in linear RGB after amplification, **shoulder-to-shoulder and final color correction**. This is the fraction of the area of texture where the light places are compressed. The metric is computed by `fit_material_detail` for the final amplifications, and `quality_pilot_3.py build` itself writes it to CSV for each build; no separate manual measurements. In each material 1 048 576 pixels.

| Materials | Under the shoulder 3a | Under the shoulder 3b |
|---|---:|---:|
| ROOF_01 | 5,6537% | 6,7680% |
| PFLASTERSTEIN_01 | 5,6599% | 3,8225% |
| BODENDIELEN_01 | 0,0891% | 0,0891% |
| ROOF_INSIDE_01 | 0,3880% | 0,9194% |
| WALL_03 | 34,2430% | 30,6112% |
| HARBOUR_STAIRS_01 | 3,7158% | 2,6429% |
| HAFENKAI_BODEN_01 | 0,0389% | 0,0389% |
| WINDOW_03 | 29,4388% | 20,7502% |

 IID inputs are checked by SHA. When assembled on another OS, the exact bytes of the prepared PNG are stored, and retraining is checked by the coincidence of all pixels: PNG encoders can give different bytes of the same picture.

### Goals and ultimate albedo

Figures: **log_spread / detail_k3 / detail_k9 / detail_k27**. Full accuracy, color, count, detector, amplification and fraction of pruning — [material-metrics.csv](material-metrics.csv). The previous seven have all four metrics simultaneously in ±3% for **2/7 in 3a** and **4/7 in 3b**; the rest completed eight updates, some of the enhancements reached the limits. Failure to achieve textural goals is not hidden.

| Materials | Purpose of the original | 3a | 3b |
|---|---|---|---|
| ROOF_01 | 3.4375 / 0.3743 / 0.6011 / 1.0346 | 3.3382 / 0.3745 / 0.6027 / 0.9952 | 3.6128 / 0.3745 / 0.6056 / 1.0299 |
| PFLASTERSTEIN_01 | 2.2756 / 0.3658 / 0.6250 / 0.7522 | 2.4767 / 0.3658 / 0.6254 / 0.7559 | 2.4467 / 0.3660 / 0.6251 / 0.7597 |
| BODENDIELEN_01 | 1.7665 / 0.2723 / 0.3654 / 0.4382 | 1.3347 / 0.2722 / 0.3645 / 0.4373 | 1.3347 / 0.2722 / 0.3645 / 0.4373 |
| ROOF_INSIDE_01 | 2.7509 / 0.3877 / 0.6465 / 0.7941 | 2.5772 / 0.3877 / 0.6469 / 0.7889 | 2.7124 / 0.3807 / 0.6448 / 0.8176 |
| WALL_03 | 3.4475 / 0.2626 / 0.3947 / 0.5626 | 3.5430 / 0.2593 / 0.4014 / 0.5647 | 3.5335 / 0.2595 / 0.3976 / 0.5560 |
| HARBOUR_STAIRS_01 | 3.2919 / 0.4732 / 0.7151 / 0.9195 | 3.4075 / 0.4173 / 0.6585 / 0.9275 | 3.3729 / 0.4761 / 0.7236 / 0.9376 |
| HAFENKAI_BODEN_01 | 1.2761 / 0.2605 / 0.3382 / 0.3820 | 1.3029 / 0.2601 / 0.3475 / 0.3854 | 1.3029 / 0.2601 / 0.3475 / 0.3854 |

Reinforcements: **g0 / g1 / g2 / g3**. The band is smaller than the cell and is limited by 1,5 in both sets of 6/8 materials. All lines of cropping — **0%**.

| Materials | Reinforcements 3a | Borders 3a | Reinforcements 3b | Borders 3b |
|---|---|---|---|---|
| ROOF_01 | 1.600 / 2.113 / 1.824 / 3.000 | g0 max, g3 max | 1.266 / 1.891 / 1.416 / 2.654 | — |
| PFLASTERSTEIN_01 | 0.936 / 2.308 / 2.424 / 2.400 | — | 0.924 / 1.758 / 2.003 / 1.625 | — |
| BODENDIELEN_01 | 1.600 / 1.257 / 1.637 / 2.392 | g0 max | 1.600 / 1.257 / 1.637 / 2.392 | g0 max |
| ROOF_INSIDE_01 | 1.600 / 2.207 / 2.757 / 3.000 | g0 max, g3 max | 1.600 / 2.504 / 2.813 / 2.554 | g0 max |
| WALL_03 | 1.474 / 2.815 / 2.733 / 2.775 | — | 1.402 / 2.252 / 2.283 / 2.564 | — |
| HARBOUR_STAIRS_01 | 0.995 / 3.000 / 3.000 / 2.117 | g1 max, g2 max | 0.974 / 2.676 / 2.104 / 1.251 | — |
| HAFENKAI_BODEN_01 | 0.998 / 1.133 / 1.023 / 1.040 | — | 0.998 / 1.133 / 1.023 / 1.040 | — |

### Color, visible count and detector

Average linear RGB at tolerance ≤0,005 y **8/8 pair**; maximum error **0,00002784 in 3a**, **0,00011938 in 3b**. The visible count is ±20% at **8/8 pair**maxim 6,25% in 3a and 15% in 3b. The score is based on our pictures; original textures, previews and sheets were not opened and the generator was not transmitted.

| Materials | Mistake RGB 3a / 3b | Account U × V 3a / 3b | Flag before the 3a / 3b |
|---|---:|---|---|
| ROOF_01 | 0.00000956 / 0.00001460 | 14 × 10 / 14 × 10 | yes, yes, yes, yes |
| PFLASTERSTEIN_01 | 0.00000294 / 0.00000188 | 15 × 15 / 16 × 16 | no, yes, yes, yes |
| BODENDIELEN_01 | 0.00000108 / 0.00000108 | 1 × 5 / 1 × 5 | no No /Nope |
| ROOF_INSIDE_01 | 0.00000072 / 0.00000221 | 3 × 19 / 3 × 17 | yes, yes, yes, yes |
| WALL_03 | 0.00002430 / 0.00000805 | 1 × 1 / 1 × 1 | yes, yes, yes, yes |
| HARBOUR_STAIRS_01 | 0.00002784 / 0.00001004 | 2.5 × 6 / 2.5 × 6 | yes, no, yes, yes |
| HAFENKAI_BODEN_01 | 0.00000135 / 0.00000135 | 5 × 6 / 5 × 6 | no, yes/no, yes |

 3b roof selected 1 attempt: ten rows and more pronounced difference of individual shingles;  2 has nine incomplete rows. At the inner roof, the 2: 17 boards and fewer shadows at the bench / rack; after `roof_canvas`, there are three modules left. Paving – around 16×16 stones; wall - one module, two racks, two bandages, two lower scaffolds. Steps - 2 attempt, six stunts with 2–3 plates. **In both attempts of the steps, the lower step is thinner and when repeated, it joins with the upper row.** BODENDIELEN — five-piece; HAFENKAI — near 5×6 plates.

Prompts, UTC, seconds and all ten new attempts, including unselected ones, are saved in the [iteration 3](../../../data/content/quality-pilot-3.jsonl). Selection of new attempts: 1 roof, 1 paving, 2 interior roof, 1 wall, 2 steps, window 2. The prompts and initial images did not change; no generation in this thread was called.

### Façade window: NW_CITY_WINDOW_03

Eighth material replaces three window sections of the house near the market. Window - **module / layout panel, scale 1, counter-repeat**, one module **1×1**. Size by `uv_m_u/v` — **193,027×213,953 cm**. On the original canvas, only a narrow junction of U is cut, then one 2D Lanczos resemble packs the physical rectangle into a single junction 1024²; there's no twist on top and bottom. There were no new prompts or generation in this thread.

**3a** takes the selected `files.albedo` of the `city-3-nw-city-window-03` recipe from the registry (attempt 2), not the original image_gen image: the exact SHA input is saved as `generation.input_source`. **3b** takes an unchanged new **2** attempt from `quality-pilot-3-selection.json`; both attempts, prompts, UTC and seconds are saved in the registry. Next for both are color → detector → low-frequency IID flag → g0…g3 → shoulder max RGB → color.

| Measurement | Goal | 3a | 3b |
|---|---:|---:|---:|
| log_spread | 3.9020 | 3.9432 | 3.9871 |
| detail_k3 | 0.3504 | 0.2440 | 0.3538 |
| detail_k9 | 0.5489 | 0.4672 | 0.5579 |
| detail_k27 | 0.7800 | 0.7826 | 0.7939 |
| The linear average error RGB | ≤0.005 | 0.00001048 | 0.00011938 |
| Pruning pixels | ≤1% | 0% | 0% |
| Under the shoulder, up to the shoulder and the color | — | 29.4388% | 20.7502% |
| g0 / g1 / g2 / g3 | — | 1.3490 / 3.0000 / 3.0000 / 2.2418 | 1.3280 / 2.8609 / 2.9083 / 2.4105 |
| Flag before/after IID /final | — | yes yes | yes yes |

 3a g1 and g2 have reached a maximum: k3/k9 remains below the target, it is not hidden.  3b has all four goals in ±3%, the limits are not reached. The total result of texture fitting is **2/8** in 3a and **5/8** y 3b.

The manual score on our new image 3b coincides with the `parts` CSV: **side-stack; top-banding; double-cloth upper-middle; window-sill; plaster; two-short**. There is no horizontal beam over the shutters. Both branches have a module count 1×1; the spectral period does not replace this account.

### IID backup

The former seven 3a four prepared inputs by byte coincided with the iteration log 2results IID reused. The former seven 3b five new flags are processed with one run on the dev-ubuntu: `prs-eth/marigold-iid-lighting-v1-1`, revision `08c3930bb641abf786ba44ce92547507ebefbc16`, fp16, DDIM, four steps, ensemble 1, resolution 768, seed 20261020. Download 1,737 s, five PNG 5,504 s, peak allocated 3863,5 MiB / reserved 5010 MiB.  VRAM 5136 MiB → 12517 MiB after stopping only Gemma.  19:16:15 UTC stop, launch 19:16:24 UTC: **9 with**; four-service active, Gemma health ok. For the shoulder on max(R,G,B) new IID run is not required.

Backup of new sources on dev-ubuntu is verified by SHA-256: **10/10 PNG**; two new window attempts copied and verified, the previous eight saved. Checksums matched with permanent local storage:

| PNG | SHA-256 |
|---|---|
| NW_CITY_PFLASTERSTEIN_01-attempt-1.png | `823e49b6c4fc071540b92a44856b72a92913f0631e3c9ec0bddc6b48b2527866` |
| NW_CITY_ROOF_01-attempt-1.png | `c68f109e87e7ef6967ce40f910751e54c9687ed41ff32db37687461e5f9ee6fe` |
| NW_CITY_ROOF_01-attempt-2.png | `052ee5d56e123dec98c47ed3e8e9066c15748ef36e05722c30cac85ebc3e5ec9` |
| NW_CITY_ROOF_INSIDE_01-attempt-1.png | `84d142b2a1159c79cf9fb798d289b9f2291a502fb4adba0c3144d6d445859394` |
| NW_CITY_ROOF_INSIDE_01-attempt-2.png | `49a2b2a9dff5d1181de5791d5fc5809121b5aa4837377944b429e2d23172dbe1` |
| NW_CITY_WALL_03-attempt-1.png | `677ea59b93052bf4ec74d9b6c30c2ffd1e9876633c0bbfaf621e953e7a6f95f4` |
| NW_HARBOUR_STAIRS_01-attempt-1.png | `f363466a75fe4e8d70d8273d102ab8de3469bb8148febba5825e078d30a43879` |
| NW_HARBOUR_STAIRS_01-attempt-2.png | `60ead00a4b1ff6ab78971468821e8a188d381a00da871db37c86450e7bf75875` |
| NW_CITY_WINDOW_03-attempt-1.png | `8f878acf6606023c9750512b90808fc35edd8ac623db264255375e3ed0de2366` |
| NW_CITY_WINDOW_03-attempt-2.png | `62121661e6fdbe3ef3a4f7cb835436599b7d438c28b42103d6c91cb2aa1abbeb` |

Two window flags are processed together on dev-ubuntu by the same settings: download **1,727 with**, 3a **1,329 with**, 3b **1,065 with**, peak allocated/reserved **3863,5 / 5010 MiB**. VRAM to stop Gemma — **5136 MiB**, after which — **12517 MiB**. Only `gothic-gemma` stopped **20:50:35 UTC**, launched in **20:50:41**The model was listening to the port again **20:50:44**: **6 c before launch / 9 with ready**. All four services active, Gemma health `ok`.

In preparation, a second resemble was found inside the general `seamless`: for the window it was replaced by a native U-cut to the single final resemble, the other seven did not change. The pre- IID of these inputs is not used; final two windows treated with one run with check SHA.  Gemma pre-window also took 9 from pre-season; summarily — **18 with**.

### Sheet of material

Left to right: iteration 2 / iteration 3a / iteration 3b. JPEG **1200×3424**, **958 333 byte**, ≤1 MB. The sheet writes the assembly itself; for the window in the first column shows the unchanged albedo city-3, which is used in the pilot-2.

![Materials 2 / 3a / 3b](materials-2-3a-3b.jpg)

Below is the original diagnosis before the new treatment: it explains the iteration gap 2.

## Definitions and measured objectives

20 october 2026. Only numbers measured: original RGBA remain in memory ZenKit- decoder `texture-luminance.cpp`scalars come out. Pixels, grids and previews of original textures not saved or shown. One function `material_measures::measure` in [material-measures.h](../../../scripts/content/material-measures.h) it applies to the originals and to our PNG via C ABI / `measure_material`.

- Linear brightness Rec.709: `Y = 0.2126 R + 0.7152 G + 0.0722 B`, after standard sRGB → linear conversion.
- Texture grid always **256×256 by UV**. Cell - the average Y pixels with alpha ≥128, the centers of which fell into it. If the texture axis is smaller than 256, a pixel is taken covering the center of the cell along this axis. Empty cells are not included in statistics; for the filter their Y is filled with the average Y of the non-empty cells to the logarithm.
- `L = ln(Y + 0.001)`. `log_spread = p90(L) − p10(L)`, percentile.
- `detail_k3`, `detail_k9`, `detail_k27` — average `abs(L − box_k(L))` on empty cells, box k×k with a twist on both axes.
- The Attitude is our meaning/purpose of the original; at zero goal, the ratio is not defined, CSV leaves an empty field. Values below 0,9 are used herein as a diagnostic threshold.

In the original branch, the table already contains **78  71 former and seven NW_MISC market/wall**. Four goals are filled in with **78/78** (312 of finite nonnegative numbers). All **2886** values (78×37) are stored literally; previous algorithms of brightness, color, period and direction did not change. Adding goals at this stage did not change the generation, processing, scale or game content.

In each cell of the following table, the values go in the order of **log_spread / detail_k3 / detail_k9 / detail_k27**. "Up to Marigold" - the albedo prepared after color correction; " finale: The saved pilot-2 result, including the IID 50/50 mixture and the re-color correction where IID was used. Numbers are rounded to four characters, complete accuracy is in [texture-detail.csv](texture-detail.csv).

| Materials | Purpose of the original | Do Marigold | Finals pilot-2 | Before/original | Finals/Original |
|---|---|---|---|---|---|
| ROOF_01 | 3.4375 / 0.3743 / 0.6011 / 1.0346 | 1.5511 / 0.2260 / 0.3626 / 0.4811 | 0.9670 / 0.0999 / 0.1785 / 0.2693 | 0.4512 / 0.6037 / 0.6032 / 0.4649 | 0.2813 / 0.2668 / 0.2969 / 0.2603 |
| PFLASTERSTEIN_01 | 2.2756 / 0.3658 / 0.6250 / 0.7522 | 1.1168 / 0.1829 / 0.2899 / 0.3364 | 1.1168 / 0.1829 / 0.2899 / 0.3364 | 0.4908 / 0.4999 / 0.4638 / 0.4472 | 0.4908 / 0.4999 / 0.4638 / 0.4472 |
| BODENDIELEN_01 | 1.7665 / 0.2723 / 0.3654 / 0.4382 | 0.8638 / 0.2256 / 0.2773 / 0.2898 | 0.8638 / 0.2256 / 0.2773 / 0.2898 | 0.4890 / 0.8283 / 0.7590 / 0.6614 | 0.4890 / 0.8283 / 0.7590 / 0.6614 |
| ROOF_INSIDE_01 | 2.7509 / 0.3877 / 0.6465 / 0.7941 | 1.1408 / 0.2249 / 0.3130 / 0.3499 | 0.9179 / 0.1496 / 0.2292 / 0.2795 | 0.4147 / 0.5802 / 0.4842 / 0.4406 | 0.3337 / 0.3859 / 0.3545 / 0.3520 |
| WALL_03 | 3.4475 / 0.2626 / 0.3947 / 0.5626 | 2.2272 / 0.1204 / 0.1732 / 0.2419 | 2.1018 / 0.0763 / 0.1284 / 0.2105 | 0.6461 / 0.4586 / 0.4388 / 0.4299 | 0.6097 / 0.2905 / 0.3252 / 0.3741 |
| HARBOUR_STAIRS_01 | 3.2919 / 0.4732 / 0.7151 / 0.9195 | 1.9267 / 0.1814 / 0.2674 / 0.4250 | 1.5396 / 0.1322 / 0.2080 / 0.3414 | 0.5853 / 0.3834 / 0.3740 / 0.4622 | 0.4677 / 0.2794 / 0.2909 / 0.3713 |
| HAFENKAI_BODEN_01 | 1.2761 / 0.2605 / 0.3382 / 0.3820 | 1.2266 / 0.2297 / 0.3173 / 0.3580 | 1.2266 / 0.2297 / 0.3173 / 0.3580 | 0.9612 / 0.8819 / 0.9382 / 0.9371 | 0.9612 / 0.8819 / 0.9382 / 0.9371 |

In the final pilot-2 **7/7** below 0,9 by `detail_k3`, **6/7** — by `detail_k9`; exception for k9 - embankment (0,9382). Contrast `log_spread` below 0,9 y 6/7. Four materials with IID (roof, interior roof, facade, steps) already lacked detail before processing; all four have finite k3/k9 downsize. The average color and number of large elements of these differences do not describe the difference.

## City-3

 **58/58 albedo** measured by `data/content/registry.jsonl`: using the final `files.albedo` of the selected recipes rather than previous attempts at generation.  [texture-detail.csv](texture-detail.csv) is all in **72 line**: 7 `pilot-2-prepared`, 7 `pilot-2`, 58 `city-3`.

| Diagnostic threshold | Below 0,9 |
|---|---:|
| `detail_k3 / target_detail_k3` | **54/58** |
| `detail_k9 / target_detail_k9` | **57/58** |
| Both metrics at the same time | **54/58** |
| At least one of the two | **57/58** |

These values refer to a full UV tile. They do not take into account the material’s frame area, lighting, normal/ORM maps or the UV scale at a particular location.

## Game check

 `content-staging/pilot-3-captures/` re-shot **pilot-3a  pilot-3b: two games, seven frames of 1280×720, both exit 0**. Original  pilot-2 saved from previous shooting: binary has not changed. All 28 frames belong to one assembly of this worktree. SHA-256 binary before/after is the same: `35d790b917e02f2a8cfc4879a271fa7993e033ebfe0fdde87809860d9be68ac1`. I checked before the shoot `scripts/gq status`; windows allowed a queue, other people's processes did not stop.

| Variant | gq job | Footage | Records of material | Targeted substitutions | Open target originals |
|---|---|---:|---:|---:|---:|
| original, reused | 155dc937d7b4 | 7 | 0 | 0 | 8 |
| pilot-2, reused | 6232e89ea618 | 7 | 58 | 8 | 0 |
| pilot-3a | aa2d96034f40 | 7 | 58 | 8 | 0 |
| pilot-3b | def545fcf510 | 7 | 58 | 8 | 0 |

A binary from the previous build — gq `0a200e96766f`, exit 0. `check --iteration-3` re-tested the re-used original/2 for eight purposes original opened 8/8, pilot-2 substitute 8/8 and he didn't open any.  14/14 saved original/2 frames matched the previous numerical metrics CSV. For each full frame, linear Y, `L=ln(Y+0.001)`, local `mean(abs(L−box9(L)))` part with reflection at the edges, p90−p10 L and middle Y. The relationship is considered to be original of the same point; texture-grid 256² here not used. Total values – [frame-detail.csv](frame-detail.csv), **28 line** commands `detail`.

In cell: **local part / L spread / medium Y**, everything is relative original.

| Point | Iteration 2 | Iteration 3a | Iteration 3b |
|---|---|---|---|
| Roof | 0.9187 / 0.8559 / 1.0167 | 1.0995 / 0.9118 / 0.9373 | 1.0921 / 0.9165 / 0.9334 |
| Upper quarter | 0.9188 / 0.9247 / 0.9141 | 1.1264 / 0.9481 / 0.8562 | 1.1189 / 0.9445 / 0.8500 |
| Ceiling house | 1.5705 / 0.9721 / 0.9889 | 1.6091 / 0.9471 / 0.9391 | 1.6098 / 0.9471 / 0.9389 |
| Interior | 0.8545 / 0.9059 / 0.9853 | 1.1517 / 0.9863 / 0.9661 | 1.1975 / 1.0202 / 0.9777 |
| facade | 0.7444 / 0.9677 / 1.0184 | 1.0472 / 1.0025 / 1.0043 | 1.0533 / 1.0163 / 1.0177 |
| Promenade | 1.2498 / 0.9850 / 0.9500 | 1.2826 / 0.9909 / 0.9389 | 1.2826 / 0.9909 / 0.9389 |
| Steps | 0.8093 / 0.9297 / 1.0432 | 0.9480 / 0.9541 / 0.9824 | 0.9788 / 0.9518 / 0.9767 |

After adding a window, 3a raised the facade **0,9873 → 1,0472**, 3b — **0,9951 → 1,0533**. In both frames, three window sections are visible; in 3b closed shutters, a light narrow stripe under the top bandage and lower slashes are read next to the new plaster. The threshold ≥0,90 is passed by both sets without changing the gain limits. Steps remain **0,9480 / 0,9788**.

The frame metric includes the entire image and does not prove sufficient detail of each individual albedo.  3a 's texture k3/k9 is still below target;  3b has all four goals in ±3%. Enhanced pigmentation preserves detector flag. Visually, 3b plaster is greener and more spotty 3a; closed shutters are darker than the old window with glass. Acceptance of the view - for the user;  city-4 method is not carried over to it.

The main facade is shown at the beginning; six JPEG below **original | iteration 2 | iteration 3a | iteration 3b**panel 768×432bottom line 3072×476 signature.

### Roof

![Roof: original / 2 / 3a / 3b](roof.jpg)

### Upper quarter

![Upper quarter: original / 2 / 3a / 3b](upper.jpg)

### Ceiling house

![Ceiling house: original / 2 / 3a / 3b](house.jpg)

### Interior

![Interior: original / 2 / 3a / 3b](interior.jpg)

### Promenade

![Promenade: original / 2 / 3a / 3b](quay.jpg)

### Steps

![Steps: original / 2 / 3a / 3b](stairs.jpg)

## Repeat and check

The set is located in `~/.local/share/gothic-ai/content-staging/pilot-3a` and `pilot-3b`; `pilot-2` remains the same. CPU-reassembly is done in its own folder on Ryzen via `gq quick` (**8dd3db33d4e3**, exit 0), with new `--staging-parent`, then the results are returned to these directories. `quality_pilot_3.py build` requires a fresh folder staging; `--prepared-dir`, `--derived-root`,  IID and source paths can be sent to a copy of the task Ryzen.

```bash
export QUALITY_PILOT_TASK=gothic-ai/quality-pilot-3
captures="$HOME/.local/share/gothic-ai/content-staging/pilot-3-captures"
scripts/gq status
# Binary on Ryzen has already been assembled; with SHA 35d790b9… original/2 overused.
# If SHA is different, first --prepare and shoot all four variants.
for variant in pilot-3a pilot-3b; do
  scripts/content/capture-quality-pilot.sh --capture "$variant" "$captures"
done
scripts/content/capture-quality-pilot.sh --compose-3 "$captures" reports/content/2026-10-quality-pilot-3
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/capture-quality-pilot.py detail "$captures" reports/content/2026-10-quality-pilot-3/frame-detail.csv original pilot-2 pilot-3a pilot-3b
uv run --no-project --with pytest --with numpy --with pillow --with scipy python -m pytest -q scripts/content/
python3 scripts/content/map_textures.py check
python3 scripts/content/registry.py check data/content/quality-pilot-3.jsonl --content-root "$HOME/.local/share/gothic-ai/content-staging/quality-pilot-3-sources" --source-root "$HOME/.local/share/gothic-ai/content-sources"
```

Final pytest team on Mac — **799 passed  100,82 with**. On Ryzen, the pre-launch gave the 793 passed / 5 failed: four subprocess checks found no `uv` in PATH, byte fixture requires macOS; extraneous code hasn't changed. Window checks cover selected final city-3 albedo, 2, 1×1 and physical dimensions, single resemblance, U joint without twist V; the sheet is tested for 1200 px and ≤1 MB. Synthetics of the shoulder checks the proportion to the shoulder for final reinforcements. `map_textures.py check` — **78 line**; registry – **16 recipe / 32 PNG**, all output files and SHA checked.

Both staging sets via Ryzen/gq — **exit 0**, invariants **58/8/50/150**. Seven previous albedoes coincided with SHA of the old `material-metrics.csv` in the **14/14 lineage**; previous 14 recipes differ only by automatically calculated field `detail_fit.shoulder_pixel_fraction`. Backup of the source – **10/10 SHA**, including both window attempts. After reshooting, two games are exit 0, 14/14 new frames, 8/8 swap and 0 open source;  original/2 has passed eight targets. `detail` — 28 lines, `--compose-3` - seven JPEG. After clarifying the metadata of the size of the input, the module passed separately **51 passed  4,83 with**; the pixels didn't change.

When the initial addition of numerical targets, the 728 Python tests and 16 self-test decoder tests were separately passed; previous 13 double / 104 bytes of nontrivial RGBA samples matched the original implementation. The engine, content working and previous staging sets were not changed by this iteration.
