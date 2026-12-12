# Second pilot of the city: city-2

22 unique replacements: all 16 `include` and six additional composite home textures off the market. The `ROOF_01` roof and the `HAFEN_HOLZWAND_01` rear paneling are already included in these 16. The set remains `draft` in `~/.local/share/gothic-ai/content-staging/city-2/`; selection and inclusion – for the user.

FLUX.1-schnell + own filter: **41 image by 42 attempts**, including one interrupted by correcting the rounding of the beam proportions.  12 materials have one attempt, 10 has three; no more than three. The registry has all the options, causes and previous recipes. The top seven options left with remarks.

![Albedo, normal and slanting light; modules in their proportions](materials.jpg)

## Brightness and effort

Original decoded as in `texdump.cpp`: ZenKit `as_rgba8(0)`, average linear brightness with alpha weight. Only this number is transferred from the original to the pipeline. Here city-2 is the brightness of the packaged DDS, mip 0. Maximum PNG error before packaging — **0,0000422**, DDS — **0,001326**.  10 textures have a level below the class reference; it is saved by the user's decision.

↓ — below-class; † — best-selling. Last column: number of attempts → selected.

| Texture | Solution | The brightness of the original | Brightness city-2 | Attempts |
|---|---|---:|---:|---:|
| `NW_CITY_BODENDIELEN_01.TGA` | include | 0.058112 ↓ | 0.058396 | 1 → 1 |
| `NW_CITY_BODENDIELEN_02.TGA` | include | 0.044092 ↓ | 0.044295 | 1 → 1 |
| `NW_CITY_BODENDIELEN_DRECK_01.TGA` | include | 0.073641 | 0.073924 | 1 → 1 |
| `NW_CITY_BROKENSTONE_01.TGA` | include | 0.098916 | 0.099712 | 1 → 1 |
| `NW_CITY_DIRTYGROUND_02.TGA` | include | 0.079081 | 0.079400 | 3 → 2 † |
| `NW_CITY_DUNGEONFLOOR_02.TGA` | include | 0.053327 ↓ | 0.053422 | 3 → 3 † |
| `NW_CITY_DUNGEONFLOOR_03.TGA` | include | 0.049370 ↓ | 0.049586 | 3 → 3 † |
| `NW_CITY_DUNGEONWALL_05.TGA` | include | 0.036494 ↓ | 0.036885 | 1 → 1 |
| `NW_CITY_FACHWERKBASEMENT_CHAIN_01.TGA` | module | 0.116755 | 0.117642 | 3 → 3 † |
| `NW_CITY_FACHWERKBASEMENT_EMPTY_01.TGA` | module | 0.127084 | 0.128189 | 3 → 1 † |
| `NW_CITY_FACHWERKBASEMENT_WINDOW_01.TGA` | module | 0.125475 | 0.126680 | 3 → 2 |
| `NW_CITY_HAFENKAI_BODEN_01.TGA` | include | 0.077225 ↓ | 0.077612 | 3 → 2 † |
| `NW_CITY_HAFEN_GIEBEL_01.TGA` | include | 0.078404 | 0.078762 | 1 → 1 |
| `NW_CITY_HAFEN_HOLZWAND_01.TGA` | include | 0.065688 | 0.066053 | 1 → 1 |
| `NW_CITY_INSIDEFLOOR_11.TGA` | include | 0.038294 ↓ | 0.038437 | 1 → 1 |
| `NW_CITY_PFLASTERSTEIN_01.TGA` | include | 0.151206 | 0.151874 | 1 → 1 |
| `NW_CITY_ROOF_01.TGA` | include | 0.073367 | 0.073707 | 1 → 1 |
| `NW_CITY_ROOF_04.TGA` | include | 0.053814 ↓ | 0.054004 | 1 → 1 |
| `NW_CITY_STONEWALL_02.TGA` | include | 0.128242 | 0.129568 | 1 → 1 |
| `NW_CITY_WALL_03.TGA` | module | 0.253587 | 0.253855 | 3 → 3 |
| `NW_CITY_WINDOW_03.TGA` | module | 0.127497 ↓ | 0.128358 | 3 → 3 † |
| `NW_CITY_WOODBEAM_02.TGA` | module | 0.020601 ↓ | 0.020628 | 3 → 3 |

## House by piece

| Part part | What is planned... what has happened |
|---|---|
| Fachwerk `WALL_03` | Stands, upper and lower bandage, light filling → after three attempts, a single frame module was selected.  UV rhythm saved; the middle looks much cleaner than the original. |
| Windows `WINDOW_03` | Wooden frame, opening, window sill and bottom filling → frame is back, but the best option draws two openings and too narrow lower filling. † |
| Base and window | Upper beam, masonry, small opening, heavy base → the second option is chosen: the opening is inside the masonry, the base is read separately. |
| Side caps `CHAIN` / `EMPTY` | Beam, masonry and base;  CHAIN still has a chain → the chain is visible, but the heavy bottom of CHAIN is weak.  EMPTY has the first option: better composition, but there is a narrow strip of floor and baked shadow. † |
| Volume beams `WOODBEAM_02` | Longitudinal fibers and cross-iron bindings → the third option fills the map with wood and iron without a white background. Generation of 352×3104, then squared 1024×1024 under UV; repeat only along the beam. |
| Roof and rear panelling | Wooden shingle and vertical boards → both materials retained the direction; anti-repeat — offset. The roof has become smoother in tone. |

The remaining observations relate to homogeneous surfaces: the dirt has large stamped traces, the three plate floors after all attempts retain a rectangular grid. These four materials are also labeled †. Numerical limitations of brightness and saturation pass all 22 material.

## It was

Left empty set, right city-2.  Ryzen uses a separate task catalog, city/harbour source cameras and deterministic facade cameras.

![Market, 12:00](market.jpg)
![Market, 23:00](market_night.jpg)
![facade, 12:00](facade_close.jpg)
![facade, 23:00](facade_close_night.jpg)
![Corner and cap, 12:00](facade_corner.jpg)
![Corner and cap, 23:00](facade_corner_night.jpg)
![harbor, 12:00](harbour.jpg)
![Town, 12:00](city.jpg)

## Run and FPS

Ryzen via `gq` (`0b9265255a67`): final pass is **44 / 44 with**, both exit 0 games, using 10 technical images. In the first pass (55 / 56 s, exit 0) the canopy covered the cap; after the cameras were refined, the facade is removed from 8 m, the angle with the base is from 5 m on the other side of the house. Census: no **0 substitution / 22 of the target original** set, with set **22 substitution / 0 of target originals**. The report has eight pairs; technical city_a and city_night are not published.

Mac freed. The starting point of city, 960×540, your maps with the modes from the index 7 rotate, 9 offset, 6 off; cell 1. Both exit 0, overflow 0, 19,967 window from game time.

| Mac / city | FPS | Staff presented | The real window, with |
|---|---:|---:|---:|
| No set | 59,168 | 311 | 5,256190 |
| city-2 | 57,676 | 305 | 5,288158 |

Change of change — **−2,52%**. It's one pair measurement;  GPU background loading before games differed: 22,0% and 2,14%.

Windows only `gothic-gemma` (UTC): **14:43:44–14:45:43 — 119 s; 14:46:32–14:49:19 — 167 s; 14:51:38–14:55:10 — 212 with**. The first window is stopped to correct the preparation; after each port launch and response are checked. Total for the 498 pilot with, together with previous 1996 / 3600 runs with. Decider never stop; all four services are active. Generation and filter of completed attempts - 371,147.

Test: 281 Python test; C++ — 7 brightness checks; registry – 108 records, 22 files of new materials checked separately; table - 71 row. Packaged with 66 DDS, negative Z normals — 0. The previous fields of all 71 strings CSV and 86 old registry entries are saved. Engine, shaders, server and working directory of content did not change.
