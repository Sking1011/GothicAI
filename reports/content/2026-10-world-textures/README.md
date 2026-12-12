# Textures of the Four Worlds Gothic II + Night of the Raven

Offline census for stage 1 [content-plan](../../../docs/own-content.md), 2026-10-18. In the repository only resource names and aggregate numbers; pixels and geometry are not preserved.

Repeat to Mac from the root of the repository:

```sh
scripts/content-textures.sh
scripts/content-textures.sh --self-test
```

`GOTHIC_DIR` it is the game that is (set by default `/Volumes/DevSSD/Dev/games/Gothic II`). The script collects a C++ tool on the ZenKit; in the absence of a library, only the purpose is `zenkit`. The game and AI models are not launched.

## Composition and method

- Archives `Meshes.vdf`, `Meshes_Addon.vdf`, `Worlds.vdf`, `Worlds_Addon.vdf`; the addon clearly covers the database regardless of the order of files and time stamps. Loose-files and mods are not connected.
- Mesh of the world: triangulated BSP leaf-polygons ZenKit, as when booting in the engine;  ghost occluder and outdoor polygons excluded ZenKit. Static visuals of the visible vob: `.3DS` → `.MRM`also `.MRM` and `.MSH`; full detail, each instance with its own object-to-world transform. Transforms of embedded vob are already world-wide. The `vob_static` flag is not a filter: all visuals of these formats are considered, including objects with such a visual.
- NPC, `.MDS`/`.MDL` and other animated/morph models, particles, decals and hidden visuals are not included. Subsidiaries vob it is done regardless of the visuals of the parent. Missing static interference or ZenKit error interrupts the run.
- Area - the sum of the area of 3D-triangles, cm² / 10 000; this is the area of all surfaces, including water, vegetation, floors and reverse sides, if they are separate triangles. It's not the area of the earth on the map, and it's not the visible area on the screen; transparent pixels are not subtracted.
- On the triangle, the scale of UV = `sqrt(area_m2 / abs(signed_uv_area))`, m per unit UV. P10/P50/P90 — quantile weighted area (first value with accumulated weight ≥ 10/50/90 %), without interpolation. The summary is recalculated in all triangles, not in the medians of the worlds. Zero area/degenerate UV not involved in quantiles; the geometrical area remains in the final. Anisotropy is not a scalar value.
- Tier: the proportion of the area of triangles with UV per `[0,1]` or the U span, or V > 1; border-limitation `1e-6`. `is_tiled=1`, if square > 0. This is a geometric sign of UV repetition, not a seamless test of the image; even a displaced atlas in a neighboring cell can get it.
- Texture names are given to the upper case and basename. `<NO_TEXTURE>` it retains the area of materials without texture name if they meet. Vob counts once on texture; in the summary, the copies of different worlds are different.

## Files and columns

[Combined CSV](all-worlds.csv), [Khorinis](newworld.csv), [Mine Valley](oldworld.csv), [jorkendar](addonworld.csv), [Dragon Island](dragonisland.csv). Strings to decrease area.

`triangles`, `area_m2` — number of triangles and texture area; `world_area_fraction` — the total number of the world's (four worlds in the summary). `uv_m_per_unit_{p10,median,p90}` —  UV scale, empty in the absence of valid UV; `uv_valid_area_fraction` — the proportion of the texture area on which it is defined. `world_mesh_area_m2`, `vob_area_m2` and the corresponding `_fraction` divides the area of **texture** by source. `vob_count` — number vob; `tiled_area_fraction` — flat-shaped; `zero_area_triangles` — number of triangles of zero area. All shares 0–1.

## Area reconciliation

The checksum is considered by triangles separately, until spaced by texture. The run ends with an error when the number of triangles or the area is more than equal to the number of triangles 0,1 %.

| Peace | Triangles | Stroke CSV | Mesh of world, m² | Vob, m² | Checksum, m² | Sum CSV, m² | Mistake, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| NEWWORLD.ZEN | 2585998 | 452 | 7016206.643 | 2533385.016 | 9549591.659 | 9549591.659 | 0.000000000 |
| OLDWORLD.ZEN | 821593 | 399 | 3473692.795 | 1781506.359 | 5255199.154 | 5255199.154 | 0.000000000 |
| ADDONWORLD.ZEN | 1255257 | 356 | 5122462.013 | 1316101.720 | 6438563.733 | 6438563.733 | 0.000000000 |
| DRAGONISLAND.ZEN | 246197 | 140 | 4684780.725 | 13138.775 | 4697919.500 | 4697919.500 | 0.000000000 |
| All worlds | 4909045 | 859 | 20297142.176 | 5644131.870 | 25941274.047 | 25941274.047 | 0.000000000 |

| Peace | Accounted for vob | Hidden static visuals | Other Excluded Non-Empty Visuals |
|---|---:|---:|---:|
| NEWWORLD.ZEN | 11546 | 18 | 2986 |
| OLDWORLD.ZEN | 4438 | 4 | 734 |
| ADDONWORLD.ZEN | 4718 | 23 | 1177 |
| DRAGONISLAND.ZEN | 499 | 7 | 363 |

 UV scale determined at 99.445 % of area; zero-area triangles: 2933.

Named textures: 858. Separate `<NO_TEXTURE>`: 1346 triangles, 45457.826 m² (0.175 %); it is part of the total area, but not a replacement texture.

## Priority of replacement by area

Sorting of named textures of summary by area; number of the number before the first threshold of **wholesomely** of the counted area (including `<NO_TEXTURE>` in denominator). Tile here - `is_tiled=1` (there is a non-zero area of repeating UV).

| Coverage | Texture | Of these, tiles | Achieved share, % |
|---|---:|---:|---:|
| 50 % | 6 | 6 | 53.062 |
| 80 % | 21 | 21 | 80.122 |
| 95 % | 86 | 83 | 95.040 |

## Top-30 worldly

| Texture | Square, m² | Share, % | UV P10 / median/ P90, m | Tile area, % | Vob |
|---|---:|---:|---:|---:|---:|
| `NW_WATER_LAKE01_A0.TGA` | 5494904.921 | 21.182 | 18.000 / 20.000 / 25.000 | 100.000 | 0 |
| `NW_NATURE_TREE_04.TGA` | 2497190.920 | 9.626 | 9.818 / 14.986 / 22.530 | 78.189 | 143 |
| `NW_DRAGONISLAND_ROCK_08.TGA` | 1738027.440 | 6.700 | 63.304 / 229.997 / 591.048 | 87.209 | 0 |
| `NW_MISC_SWAMPWATER_01.TGA` | 1712528.724 | 6.602 | 6.000 / 6.000 / 8.000 | 99.548 | 0 |
| `OW_NATURE_BIGTREE_01.TGA` | 1209716.724 | 4.663 | 9.584 / 15.546 / 18.124 | 57.566 | 164 |
| `NW_NATURE_TREE_NEEDLE_03.TGA` | 1112597.772 | 4.289 | 4.175 / 6.886 / 9.662 | 47.050 | 1070 |
| `NW_NATURE_STEIN_07.TGA` | 977367.871 | 3.768 | 32.370 / 101.308 / 122.281 | 82.239 | 0 |
| `NW_SEQ_NATURE_WHITESAND_02.TGA` | 651091.784 | 2.510 | 15.487 / 20.160 / 21.465 | 99.700 | 0 |
| `NW_DRAGONISLAND_ROCK_08_02.TGA` | 580775.828 | 2.239 | 44.534 / 200.000 / 265.551 | 95.866 | 0 |
| `NW_NATURE_GREATSEA_SAND_03.TGA` | 538653.711 | 2.076 | 30.000 / 30.083 / 30.735 | 99.876 | 0 |
| `NW_NATURE_FARN_01.TGA` | 505232.814 | 1.948 | 2.444 / 3.633 / 4.445 | 37.811 | 1946 |
| `NW_SEQ_CANYONWALL_10.TGA` | 464970.533 | 1.792 | 12.620 / 39.154 / 84.778 | 85.529 | 0 |
| `NW_NATURE_STEIN_03.TGA` | 460380.393 | 1.775 | 10.356 / 19.574 / 39.455 | 83.521 | 23 |
| `OW_SURFACE_MOUNTAIN_01.TGA` | 413480.523 | 1.594 | 11.623 / 24.408 / 51.096 | 97.340 | 0 |
| `NW_NATURE_BRANCH_01.TGA` | 411903.573 | 1.588 | 5.464 / 8.281 / 11.805 | 39.423 | 137 |
| `NW_NATURE_GRASS_DECAL_01.TGA` | 392801.077 | 1.514 | 2.700 / 7.736 / 10.135 | 45.141 | 1403 |
| `NW_SEQ_MOUNTAIN_03_XL.TGA` | 389019.321 | 1.500 | 15.112 / 25.307 / 44.704 | 80.868 | 0 |
| `NW_NATURE_LEAVE_03.TGA` | 361720.793 | 1.394 | 1.345 / 1.824 / 2.395 | 11.849 | 1789 |
| `OW_SURFACE_MOUNTAINDARK_02.TGA` | 300810.519 | 1.160 | 13.005 / 39.829 / 99.358 | 99.597 | 0 |
| `NW_DRAGONISLAND_ROCK_08_03.TGA` | 286182.637 | 1.103 | 20.649 / 52.386 / 156.099 | 92.033 | 0 |
| `NW_SEQ_MOUNTAIN_02_XL.TGA` | 285190.826 | 1.099 | 41.494 / 52.746 / 71.586 | 78.982 | 0 |
| `NW_SEQ_MAYA_NATURESTONE_04_XL.TGA` | 259536.503 | 1.000 | 16.054 / 21.805 / 32.743 | 83.771 | 0 |
| `OW_SURFACE_GRASSSTONES_06.TGA` | 218933.706 | 0.844 | 6.147 / 13.742 / 17.815 | 99.874 | 0 |
| `NW_NATURE_ROOTS_01.TGA` | 218104.764 | 0.841 | 2.865 / 3.702 / 5.622 | 57.241 | 1356 |
| `NW_NATURE_WALDBODEN_03.TGA` | 196137.263 | 0.756 | 4.035 / 5.023 / 5.699 | 98.448 | 0 |
| `NW_MISC_LIGHTDECAL_02.TGA` | 184187.872 | 0.710 | 61.773 / 99.887 / 232.939 | 0.000 | 0 |
| `MOWOROOT02.TGA` | 183202.403 | 0.706 | 5.333 / 7.231 / 7.919 | 20.816 | 128 |
| `OW_ICEDRAGON_MOUNTAIN_04.TGA` | 141489.816 | 0.545 | 15.360 / 38.415 / 64.679 | 94.965 | 0 |
| `OW_NATURE_BUSH_02.TGA` | 129557.000 | 0.499 | 6.449 / 9.503 / 13.672 | 0.000 | 59 |
| `NW_NATURE_GREATSEA_PLANT_01.TGA` | 113352.669 | 0.437 | 15.245 / 20.462 / 26.230 | 0.242 | 0 |

## Selective testing of Khorinis

Three fixed `NW_CITY_*` surfaces in `NEWWORLD.ZEN`: city wall, dungeon floor and upper quarter wall. Expected order of repetition – 1–4 m per unit UV. This is an offline scale check by geometry and UV.

| Texture | Square, m² | UV P10, m | Mediana, m | UV P90, m |
|---|---:|---:|---:|---:|
| `NW_CITY_WALL_03.TGA` | 3159.009 | 1.916 | 2.483 | 3.865 |
| `NW_CITY_DUNGEONFLOOR_02.TGA` | 1720.449 | 2.841 | 2.841 | 3.000 |
| `NW_CITY_RICH_WALL_HALF_01.TGA` | 417.758 | 1.717 | 1.904 | 2.271 |

All three medians and P10–P90 ranges are in 1–4 m: scale is plausible. When you run it again, the tool checks the range for the same three names.
