# House by the Market: The Concept of the Building

Concept accepted by 21 user in October 2026. ** `house-2` textures were adopted on the same day** after watching the game: "Now looks good, we can keep", house-2 is better house-1. The "building before texture" method goes further on other buildings of the city.  3 quality pilot made materials in the same texture with numbers (and lost home user "verdict: no single concept, textures stacked on wall"). Here, the building is first described, and the textures are derived from it. The original is to understand how the house is built; the pixel generator does not receive the.

![The facade of the game's geometry](elevation-geometry.png)

Dimensions taken from the geometry of the facade (`texture-intent/market-house-measurement.json`, centimeters of the game). Dark - volumetric beams (`WOODBEAM_02`), cream - `WALL_03`, blue - `WINDOW_03`, gray - stone bottom.

## Building history

The merchant's house is at the market, he's eighty years old. Downstairs stone shop and warehouse: stone is not afraid of dampness and fire. Upstairs residential floor in oak frame, under the roof of the attic for goods. The owner of the house saves and every few years updates the whitewash. But the port dampness and smoke from the pipes take their own way every time: the house is clean, although not new.

## Construction

| Part part | Construction | Size, cm |
|---|---|---|
| Downstairs | squirting stone on a lime mortar, at the bottom two rows of large hewn stone; middleway; window stone-framed | height 265, indentation 40 under takeaway |
| Lower floor racks, corner racks | oak, volumetric geometry | 45 |
| Belt beam | one massive oak bar, on it the upper floor protrudes forward on 40 | 52 |
| Upper floor | oak frame, five fields from left to right: window ≈200, wall ≈240, window ≈190, wall ≈250, window ≈175 | height 210, width 1055 |
| Intermediate racks, lower and upper rigels of fields | textured; at each edge of the texture half a rack, at the junction of two fields is one rack | 8 at the edge of the texture, 16 at the junction |
| Stripping | in each wall field there are two short slashes at the lower corners: from the stand on the ~40% height down to the lower rigel ~25% width from the edge | 14 |
| Window | a small opening in its frame: a lintel, two joints, a window sill; jumper plaster-strip; wall-side; board-board slug-cloth | ≈90 × 80, frame 10–12 |
| fronton | takeaway 70; the same frame language drawn in `WALL_03` with ~5,4 repetition times: stands through ~250, middle rigel, pairs of scuffs; rafters -- volumetric geometry | 1368 × 400 |
| Roof | horn-horn | — |

The main rule: volumetric wood heavy (45–52 cm), painted light (16 struts, 14 tarmac, window frame 10–12). The drawing does not repeat the three-dimensional: where geometry already has a beam, the texture does not draw it. Since `WALL_03` is both the floor field and the entire gable frame, the edges of the texture carry exactly half the rack.

## Materials and weathering

- **Tree.** Oak, dark gray-brown. The edges on which the rain pours, fade to silvery gray. Along the fibers are deep cracks of drying, the ends are darker; gel-block. A painted tree of the same tone and fiber as the three-dimensional beams.
- **Completion.** A rod woven smeared with clay with straw, on top of lime plaster and whitewash. The surface is smoothed by hand: matte, slightly wavy, without "crackelur" and pattern. Ageing:
  - soft cloudy gray-green patches of dampness go from the top of each field, where water flows from the beam;
  - green-coloured;
  - a thin dark slit where the plaster has dried up and moved away from the tree;
  - rare small places where whitewash flew around and a gray-ochre grease is visible;
  - bottom-field.

  Spots large and soft, not crotch.
- **Stone.** Gray-brown butter stone in uneven rows, the seams of the solution are drowned and darker, the ground is damp and green.
- **Shutters and window frames.** Same tree, vertical boards, iron dull, rusty streams under loops.

The lightest plaster on the house, but not white: medium-light gray-cream, medium color `WALL_03` ≈ `#8c8b77`. The tree is very dark, the stone is medium dark.

## The facade concept

![Facade concept, attempt 2](facade-concept.jpg)

Two `image_gen` calls in text above in pure thread; the second attempt corrected the plaster: there was a small "lichen" crotch, it became smooth with soft spots. [Attempt 1](facade-concept-attempt-1.jpg). The original PNG and exact prompts lie in `content-sources/market-house-concept/`, a copy of the dev-ubuntu.

What the concept sets for textures: one tree on three-dimensional beams and on painted racks, thin racks and tarmacs next to heavy belts and corners small windows in its frame with a wall around, smooth whitewash with soft dampness on top of the fields, a butt with a large stone at the bottom.

That game can't show you that:
- **fronton.** In the game, this is one facet along which `WALL_03` repeats ≈5,4 times in width and 1,7 in height (field ≈250 × 235 cm). He cannot have his drawing with a rigel and V-slashes: the gable in the game is rows of the same wall fields cut by stingrays. The drawing of the field should be chosen so that the repetition on the pediment looks like a frame.
- **Door, brackets under the belt, shingle on stingrays.** It is a separate geometry or other textures; the concept shows them only for the integrity of the house.

## How do you get textures from here

1. Facade concept: one image of `image_gen` only in the text of this concept, in a pure thread. The user rules or accepts.
2. The textures of the house are derived from the accepted concept in the same thread as the edits of its image: `WALL_03`, `WINDOW_03`, `FACHWERKBASEMENT_*`, `WOODBEAM_02`. Everyone has one plaster, one tree, one dirt.
3. The average color and limits of the detail are only limiting. Fitting the detail no longer enhances the image to the target.
4. Acceptance in the game with the eyes of the concept: whether the wall is read as whitewashed plaster, the window as a window, and the tree as one frame.

## Textures at home

The `house-1` set is assembled from six edits of the accepted facade concept in its thread; no new generator calls were made during processing. Choice: WALL — 1, WINDOW — 2, FACHWERKBASEMENT_WINDOW — 2, EMPTY — 1, CHAIN — 1, WOODBEAM — 2. All nine attempts, including unselected ones, are saved with exact prompts, time, duration, model, and the following `image_gen.imagegen` and SHA-256 in [register](../../../data/content/market-house.jsonl).  `dev-ubuntu:~/gothic-ai/content-backup/sources/market-house/` backup verified by reading SHA: **18/18 files matched (9 PNG + 9 JSON), 0 discrepancies**. Original textures, previews and sheets were not opened during this work.

![Six final home albedoes](house-albedos.jpg)

Processing: one Lanczos source-in 1024², later `seam_fix.seamless` narrow-over 1/64 by U/V; WINDOW_03 — only U. After joints applied **one set of three linear RGB amplifications for the entire house**: `0.614557529, 0.712756295, 0.648858141`. The selection takes into account the usual pruning abroad RGB [0;1] and quantization PNG; fitting part, Marigold and soft shoulder no. Normal/ORM obtained by the previous CPU filter from the final albedo. Light detector only recorded.

The `target_oklab` goals are translated into linear RGB and weighted by the sum of the triangle areas of the corresponding texture in `market-house-measurement.json` (total **463.618 m²** for these six). A weighted goal RGB — `0.149279, 0.137872, 0.092270`; our average — `0.149299, 0.137844, 0.092250`. Maximum error of the **0.00002779** channel at the tolerance **0,005**. One multiplier retains the color ratio of the same materials between six pictures.

In the RGB table, the average **linear RGB**, the ratio of brightness - Rec.709 of our average to the individual goal. The 0,75–1,25 limit serves as a limiter: four outputs are recorded, without individual color correction.

| Texture (NW_CITY_) | Square, m² | Goal RGB | Ours RGB | Brightness/target | ±25% | Lights: flag |
|---|---:|---|---|---:|---|---|
| WALL_03 | 143.265 | 0.260614, 0.258526, 0.183960 | 0.272658, 0.263336, 0.180675 | 1.0227 | yes | yes |
| WINDOW_03 | 22.599 | 0.135861, 0.128987, 0.088101 | 0.170996, 0.156510, 0.101693 | 1.2207 | yes | yes |
| FACHWERKBASEMENT_WINDOW_01 | 35.974 | 0.147342, 0.123924, 0.076442 | 0.089305, 0.075515, 0.044826 | 0.6075 | **outside** | yes |
| FACHWERKBASEMENT_EMPTY_01 | 109.587 | 0.149277, 0.125459, 0.077823 | 0.091239, 0.075081, 0.044385 | 0.6004 | **outside** | yes |
| FACHWERKBASEMENT_CHAIN_01 | 28.397 | 0.137547, 0.115148, 0.071439 | 0.087843, 0.074006, 0.043497 | 0.6402 | **outside** | yes |
| WOODBEAM_02 | 123.795 | 0.026139, 0.020117, 0.009086 | 0.085506, 0.077524, 0.055530 | 3.7685 | **outside** | yes |

Three stone modules are darker than their targets (0,6004–0,6402), the volumetric beam is lighter (3,7685). This is the restriction of selected source materials with a single color; some reinforcements on the material were not applied.

`~/.local/share/gothic-ai/content-staging/house-1/`  **58 record**, **12 target-substitution**: six homes and six pilots.  `pilot-3b` is different from exactly six records at home; **52 other records 156 DDS** bypass-tested.  content and previous staging sets have not changed. The maps are in `content-staging/market-house-sources/`, prepared by PNG  `market-house/prepared/`. List above - 1200×864, less than 1 MB.

Reproduction of processing:

```sh
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/market_house.py prepare
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/market_house.py build
```

`build` requires a free `house-1` path and does not overwrite an existing set.

### The whole house is in play

One build of an unchanged engine on Ryzen via `gq`, a separate folder `gothic-ai/market-house`. SHA-256 binary: `83aec616504fbcc8094d4b48cbe120e3a7a616d058c7a0e44b401c971da58f27`. All three launches use a single save (SHA-256 `c2852f4c009f23225e1c9c70f564ca36b4c12e8220736d1c72a1dbfce8d3372f`), noon and identical cameras; NPC effects hidden. Scenario — [market-house.bench](../../../scripts/content/market-house.bench).  1280×720 images without cropping reduced to panels 768×432;  JPEG — original | iteration 3b | house-1, 2304×476 with header.

| Set | Exit | Footage | Purpose of verification | Applied | Targeted originals open |
|---|---:|---:|---:|---:|---:|
| original | 0 | 3 | 12 | 0 | 12 |
| pilot-3b | 0 | 3 | 8 former | 8 | 0 |
| house-1 | 0 | 3 | 12 | 12 | 0 |

**Front facade from the ground.** The whole house from base to skate; camera output by `origin/outward` measurement. The wood and the bars remain part of the scene.

![The whole front facade: original, iteration 3b, house-1](front.jpg)

**Side wall.**  EMPTY/CHAIN stone bottom, upper fields and heavy volumetric wood surrounded by the market. Camera from the side `+tangent`.

![Side with rock bottom: original, iteration 3b, house-1](side.jpg)

**The old one facade.** Same camera from `quality-pilot.bench`, large top floor and gable.  house-1 whitewash is smooth, with soft spots, the painted frame is thinner than bulk beams. The light volume beam and the dark stone remain the single multiplier limitations reflected in the table above; visual acceptance of the set remains with the user.

![The old cell facade: original, iteration 3b, house-1](facade.jpg)

Reproduction of the shooting:

```sh
QUALITY_PILOT_TASK=gothic-ai/market-house scripts/content/capture-quality-pilot.sh --prepare
QUALITY_PILOT_TASK=gothic-ai/market-house scripts/content/capture-quality-pilot.sh --capture original ~/.local/share/gothic-ai/market-house/captures
QUALITY_PILOT_TASK=gothic-ai/market-house scripts/content/capture-quality-pilot.sh --capture pilot-3b ~/.local/share/gothic-ai/market-house/captures
QUALITY_PILOT_TASK=gothic-ai/market-house scripts/content/capture-quality-pilot.sh --capture house-1 ~/.local/share/gothic-ai/market-house/captures
scripts/content/capture-quality-pilot.sh --compose-house ~/.local/share/gothic-ai/market-house/captures reports/content/2026-10-market-house-concept
```

Checks:

- `uv run --no-project --with pytest --with numpy --with pillow --with scipy python -m pytest -q scripts/content/` — **814 passed**, 80,67 s; after simplification of CLI, the two test files affected — **29 passed**. Common color within 0,005, identical inputs receive the same outputs for different individual purposes, clipping is taken into account, joints go only on the permitted axes after a single reduction to the 1024².
- `python3 scripts/content/map_textures.py check` — **78 line**, passed.
- `python3 scripts/content/registry.py check data/content/market-house.jsonl --content-root ~/.local/share/gothic-ai/content-staging/market-house-sources --source-root ~/.local/share/gothic-ai/content-sources` — **6 recipes / 9 of the original PNG**, all cards and SHA checked. The final albedo matched SHA with the **6/6** cases.
- Build staging — **58  6 records changed to pilot-3b, 52 records / 156 DDS**;  `check --market-house` — **3/3**, **9/9 staff**, and Q house-1 **12/12 substitute 0 target-original**.
- Four JPEGleaf **369 363 byte**, front **230 668**, side **266 790**, facade **197 286**.

### Color by material: house-2

House-1 left the beam 3,7685 times lighter than the target, and the stone bottom — 0,6004–0,6402; the contrast between the frame and the plaster weakened. In `house-2`, the color is corrected by materials: a separate oak beam, a common group of three stone modules and general reinforcements of painted oak/plaster in WALL_03 and WINDOW_03. Sources, their choices, one Lanczos in 1024², narrow joints CPU-filter normal/ORM former. Part fit, Marigold and shoulder no.

**Oak mask.**  OKLab b condition removed by user decision. For both panels: `ln(max(Y, 1e-8)) → Gaussian σ=6 px → общий порог Оцу объединённых значений → sigmoid((threshold − blurred_lnY)/0.3)`. Gaussian  U/V is wrapped in WALL_03 and only U in WINDOW_03 (V is reflected). General threshold - **-1.800131667** in ln Y. The mask is involved only in a soft mix of color enhancements; bright streaks do not break the bar into plaster.

![New mask: left source after joints, right mask; white-oak](house-2-masks.jpg)

The sheet is checked by the eyes: bars, scaffolds, window frame and shutter form whole light areas; the plaster fields are dark, the transitions are soft. The top spots are checked on hand marked plaster fields: WALL — **2144 / 640500 = 0,3347%**, WINDOW — **6632 / 344464 = 1,9253%** from the area of the marked plaster. The numerator includes pixels of the top spots with a mask >0,5; the field boundaries are stored in the recipe (`upper_plaster_spill.manual_plaster_polygons_uv`) and do not affect processing. This is a manual markup score, both below the indicative values 2%.

**Tone of oak.** The final average RGB of the beam after its correction — `T_oak = (0.026125, 0.020111, 0.009088)`. The average of the painted tree is measured at the end of the PNG pixel-mask >0,5with the area weight of two panels. Two common sets of amplifications are solved together: the total average WALL/WINDOW falls into their area-weighted target, and the average end tree falls into their area-weighted target `T_oak`. The mixing itself remains soft, with no binary boundaries. After 8-bit quantization of the maximum channel error **0.000001727** for panels and **0.000001225** oak-wood; cropped pixels — 0.

| Group | General linear reinforcements R, G, B |
|---|---|
| Dusk WOODBEAM_02 | 0.187853, 0.184917, 0.106169 |
| Stone, three FACHWERKBASEMENT | 1.000274, 1.173125, 1.119435 |
| Painted oak WALL/WINDOW | 0.162160, 0.173965, 0.112019 |
| Plaster WALL/WINDOW | 0.631872, 0.747209, 0.703017 |

In the table, the average **linear RGB**. The stone group oak mask is not used; the beam sets the whole standard. All right **6/6 texture** pass ±25% self-image. The oak of both panels passes ±25% `T_oak` on all three channels: maximum deviation — 6,82%.

| Texture (NW_CITY_) | Goal RGB | Ours RGB | Brightness/target | RGB tree-line | The brightness of the tree / T_oak | Mask >0,5 |
|---|---|---|---:|---|---:|---:|
| WALL_03 | 0.260614, 0.258526, 0.183960 | 0.259863, 0.257721, 0.183592 | 0.99699 | 0.026613, 0.020621, 0.009258 | 1.02337 | 24.743% |
| WINDOW_03 | 0.135861, 0.128987, 0.088101 | 0.140616, 0.134106, 0.090439 | 1.03797 | 0.024814, 0.018740, 0.008630 | 0.93726 | 58.243% |
| FACHWERKBASEMENT_WINDOW_01 | 0.147342, 0.123924, 0.076442 | 0.145327, 0.124329, 0.077345 | 0.99941 | — | — | — |
| FACHWERKBASEMENT_EMPTY_01 | 0.149277, 0.125459, 0.077823 | 0.148475, 0.123618, 0.076590 | 0.98759 | — | — | — |
| FACHWERKBASEMENT_CHAIN_01 | 0.137547, 0.115148, 0.071439 | 0.142948, 0.121844, 0.075058 | 1.05309 | — | — | — |
| WOODBEAM_02 | 0.026139, 0.020117, 0.009086 | 0.026125, 0.020111, 0.009088 | 0.99966 | 0.026125, 0.020111, 0.009088 | 1.00000 | — |

![Six final albedoes house-2](house-2-albedos.jpg)

**Recruitment and verification in-game.** `content-staging/house-2/`: **58 records 12 target-substitution**.  `pilot-3b` changed exactly six records at home; others **52 record 156 DDS** match up. In the general register now **12  9 /Quest for Unique Original Recipes PNG**; former 86093 byte house-1 preserved unchanged, his six albedoes matched SHA. The former four JPEG also preserved by bait.

On Ryzen, the same `gothic-ai/market-house` folder reused the SHA `83aec616504fbcc8094d4b48cbe120e3a7a616d058c7a0e44b401c971da58f27` binary and the same save SHA `c2852f4c009f23225e1c9c70f564ca36b4c12e8220736d1c72a1dbfce8d3372f`.  house-2 is now running again through the gq: **exit 0, 3/3  58 materials, 12/12 substitutions and 0 open source**. Original and house-1 reused. On the frame, the frame is again dark and contrasting; plaster retains smooth fields and soft spots.

![The whole facade: original, house-1, house-2](front-house-2.jpg)

![Side wall: original, house-1, house-2](side-house-2.jpg)

![The old one facade: original, house-1, house-2](facade-house-2.jpg)

Reproduction:

```sh
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/market_house.py prepare --set house-2
uv run --no-project --with numpy --with pillow --with scipy python scripts/content/market_house.py build --set house-2
QUALITY_PILOT_TASK=gothic-ai/market-house scripts/content/capture-quality-pilot.sh --capture house-2 ~/.local/share/gothic-ai/market-house/captures
scripts/content/capture-quality-pilot.sh --compose-house-2 ~/.local/share/gothic-ai/market-house/captures reports/content/2026-10-market-house-concept
```

`build` requires a free house-2 path and adds recipes to the general ledger. Motion checks: `uv run --no-project --with pytest --with numpy --with pillow --with scipy python -m pytest -q scripts/content/` — **823 passed** (78,14 s); separately **38 passed** in the two affected test modules (3,86 s), including the common threshold, the order of ln→Gaussian, wrap/reflect on the permitted axes, light streaks and soft spots, the joint color of the oak/plaster and the preservation of old JPEG. Table - **78 line**, registry - **12 recipe / 9 PNG**, all cards and SHA checked. New files: **220476 byte** mask, sheet **365689**, front **229374**, side **263977**, facade **181880**. All comparison panels — 768×432, JPEG 2304×476.
