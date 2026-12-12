# City-4,  1 step: idea and score

20 october 2026. [Table](../../../data/content/city-materials.csv): **78 line**, previous **71/71** fields are retained.  **7 NW_MISC** and **9 column** account/parts/sizes added. Prepared **58  = 51 new targets remaining material city-3 + 7 NW_MISC**;  **7** lines are transferred from [iteration 2](../../../data/content/quality-pilot-2.jsonl) without recalculation.  **11 exclude + 2 gun** 's new fields are empty.

Total **65** cards: **40** non-empty count_u, **42** count_v, **82** in centimeters;  **15** strings have no repeatable details on both axes. It is soil, solid panels, single beams and radial mosaic, not a zero-size detail. Parts filled with y **48/48** module/panel/strip. The pilot **1×1**, the **1** board length and the **2,5** average plate are retained as exceptions to the whole score.  **0** generation, challenges image_gen **0**.

Presenter's sheet: `~/.local/share/gothic-ai/city-materials-review/2026-10-20/index.html` — **65** enlarged original previews with preservation of proportions, count, direction, parts and centimeters. Original pixels in PR **0**.

## Seven new records

The prefix of the first two names is `NW_MISC_`, the rest — `NW_MISC_STRONG_`; suffix — `.TGA`. Shares - accepted by layout by area; physical dimensions - meters per UV unit, separately U/V.

| Name | Decision/class | Layout, share | UV, m U × V | Account U × V |
|---|---|---|---|---|
| OLDSTONEPATH_01 | include / cobble | tiled, 77,659% | 5,00008 × 5,00000 | 8 × 10 |
| OLDSTONEPATH_WAY_01 | module / pavement_border_tile | panel, 78,366% | 4,51288 × 5,00408 | 8 × 10 |
| STONEWALL_01 | panel / masonry_panel | panel, 61,532% | 6,59736 × 5,38306 | 8 × 12 |
| STONEWALL_SIDE_01 | panel / masonry_panel | panel, 91,626% | 10,71273 × 8,90139 | 8 × 12 |
| STONEWALL_ENTRANCE_01 | panel / masonry_panel | panel, 100% | 4,45743 × 4,86780 | — × — |
| STONEWALL_BLOCKBORDER_01 | strip / stone_strip | strip, 67,577% | 5,64806 × 2,83362 | 4 × 7 |
| STONEWALL_ROUNDBORDER_01 | strip / stone_strip | strip, 70,603% | 5,17856 × 3,63212 | 4 × — |

Geometry: **78** textures, **300 747** triangles, **149 984** site. Area and total UV median taken from previous census; brightness, OKLab and periods of new **7/7**  `texture-luminance.cpp --measurements`. All seven opaque, cover **1**. Partial UV fragments of seven continuous drawings are attributed to their panel/strip/tiled, they do not have a separate atlas.

Separate U/V – medians weighted by the area of all sections of the accepted layout. The previous lines have already adopted the transfer of partial atlas candidates from the `layout_share`; old shares haven't changed. Seven pilot sizes and centimeters taken directly from the registry. Therefore, the new dimensions of the remaining rows may differ from the old 30 scores for the largest sections.

## Where the score is uncertain

**31** the rough line is listed below. "±" is the approximate ambiguity of the manual count, not the statistical interval. The partially closed material has a visible step, which is led to an entire UV unit; the boundaries and boundaries are described separately in parts. Names are off `.TGA`; if the prefix is not specified, this `NW_CITY_`.

| Lines | Account U × V | Ambiguity |
|---|---|---|
| BODENDIELEN_DRECK_01 | — × 5 | V ±1, dirt stitch |
| BROKENSTONE_01 | 4 × 6 | ±1, solution hides the boundaries |
| DIRTYGROUND_WEG_TRANS_02 | 6 × 9 | ±2, partial paving grounded |
| DUNGEONFLOOR_02, DUNGEONFLOOR_03 | 5 × 4 | ±1, polygonal |
| DUNGEONWALL_05 | 7 × 9 | ±2, rows diverge and join |
| FACHWERKBASEMENT_CHAIN_01, EMPTY_01, WINDOW_01 | 10 × 20 | U ±2, V ±4, laying-up; A gap, chain or window hides a part of the field |
| HAFENKAI_BODEN_TRANS_01 | 5 × 6 | ±1, seams disappear under the ground |
| HAFENKAI_MAUER_01 | 6 × 14 | U ±2, V ±3, lantern |
| HAFEN_GIEBEL_01 | 2 × 8 | V ±1, wavy-edge |
| HAFEN_HOLZWAND_02 | 10 × — | U ±2, window closes the joints of the boards |
| INSIDEWALL_11 | 10 × 22 | U ±2, V ±4, petty laying-up |
| IVY_BORDER_01, IVY_FULL_01 | 24 × 24 | ±6, overlapping;  BORDER step measured in the completed part |
| PFLASTERSTEIN_BORDER_01, ROOF_04 | 16 × 18 | ±2, ragtag edges |
| ROPE_01 | — × 9 | V ±2, fertilize |
| STONEWALL_02 | 6 × 16 | U ±1, V ±3, branch-line |
| WOOD_01, WOOD_ORNAMENT_01 | — × 3; — × 4 | V ±1, wide seams/irregular carved loops |
| NW_HARBOUR_STAIRS_03 | 3 × 6 | U ±1, slab-shaped |
| NW_HARBOUR_WOODCRATE_01, WOODCRATE_02 | — × 4; — × 5 | V ±1, strap-stitch and dark fibres |
| NW_HARBOUR_WOOD_IRON_01 | 4 × 3 | V ±1; U considers iron bandages, V - boards |
| NW_MISC_OLDSTONEPATH_01, OLDSTONEPATH_WAY_01 | 8 × 10 | ±1, rock-stone side-bars |
| NW_MISC_STRONG_STONEWALL_01, STONEWALL_SIDE_01 | 8 × 12 | ±2, corn-stitch |
| NW_MISC_STRONG_STONEWALL_BLOCKBORDER_01 | 4 × 7 | U: four-block; V ±2, laying-up upperbelt |

U INSIDEWALL_12 score U=3 it means three boardwalks of different widths, not three equal spans.  NW_MISC_STRONG_STONEWALL_ROUNDBORDER_01 has four deaf upper belt arches; the masonry below described in parts.

## The discrepancy with the spectrum is greater than 1,5 times

Comparable **46/82** of filled axes: the rest of **36** have a spectral period 0. Split up **18 axes / 17 lines**. Coefficient — `max(count × period_uv, 1 / (count × period_uv))`;  1,5 is not included here. Spectrum does not replace visual score.

| Line | Axis: score / 1÷period_uv | Difference |
|---|---|---:|
| NW_CITY_BODENDIELEN_02 | V: 5 / 3 | 1,67× |
| NW_CITY_BROKENSTONE_01 | V: 6 / 3 | 2,00× |
| NW_CITY_FACHWERKBASEMENT_CHAIN_01 | U: 10 / 2 | 5,00× |
| NW_CITY_HAFENKAI_MAUER_01 | V: 14 / 3 | 4,67× |
| NW_CITY_HAFENRANDSTEIN_01 | U: 8 / 2 | 4,00× |
| NW_CITY_HAFEN_HOLZWAND_02 | U: 10 / 4 | 2,50× |
| NW_CITY_INSIDEFLOOR_11 | V: 9 / 4 | 2,25× |
| NW_CITY_INSIDEWALL_12 | V: 9 / 4 | 2,25× |
| NW_CITY_INSIDEWALL_13 | U: 2 / 5 | 2,50× |
| NW_CITY_IVY_BORDER_01 | V: 24 / 11 | 2,18× |
| NW_CITY_IVY_FULL_01 | U: 24 / 5 | 4,80× |
| NW_CITY_RICH_WALL_HALF_01 | U: 2 / 4 | 2,00× |
| NW_CITY_ROOF_01 (pilotage) | U: 14 / 3 | 4,67× |
| NW_CITY_ROPE_01 | V: 9 / 17 | 1,89× |
| NW_CITY_STONEWALL_02 | V: 16 / 6 | 2,67× |
| NW_HARBOUR_WOODCRATE_02 | V: 5 / 14 | 2,80× |
| NW_HARBOUR_WOOD_IRON_01 | U: 4 / 7; V: 3 / 15 | 1,75×; 5,00× |

## Conclusions and decisions

To complete the 1 step of new solutions **0**. Before generation, the lead should confirm first **2 ivy** (±25% on leaves), then three basement masonry and INSIDEWALL_11 (small stone). The physical size of STONEWALL_02 remains limited by the unusual UV scan; the record doesn't promise the same centimeters in all places.

ENTRANCE_01 described as **baseboard**, including wooden door: sections of the gate can only take its contours and vault. Parts it doesn't add a door to geometry. Removing it from the textual conceive or changing UV with this step was not decided.

The next step is the initial rhythm at **scale 1**, the dimensions in centimeters, the correction of the middle color, Marigold only by the detector flag and half-heartedly in the linear RGB. Previous scale and city-1/2/3 composition retained; staging, the work content and engine have not changed.

Checks: `pytest scripts/content/` — **622 passed / 26,20 with**, exit **0**; `map_textures.py check` — **78 line**, exit **0**; offline C++ self-test — **24/24**, exit **0**. Local List – **65/65** images; pilot-number transfer — **7/7**.

 F2 review: BLOCKBORDER_01 has its upper belt fixed – **4** block instead of **8**, size U **141,201558883 cm** instead **70,6007794414 cm**. The remaining numbers and parts of the lines have not changed; local card updated. Checks after correction: **130 passed / 1,18 with**, **78 line** table, local **65/65** sheet, all exit **0**.
