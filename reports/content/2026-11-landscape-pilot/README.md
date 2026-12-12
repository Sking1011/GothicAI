# Landscape Pilot: Site, Design and Criteria

Step B1 [landscape-plan](../../../docs/landscape-plan.md). It is recorded which section is remade first, what is in it from the original plan and what is from the iron 2002 year, what must be preserved and what the pilot will be accepted.

**State (2026-11-13):** site selected by the user; the user confirmed the saving list and acceptance criteria without editing (2026-11-13) - step B gate1 passed, then step B2 ([receptionist](b2-geometry.md)). Reference photos collected by 2026-11-13 with the permission of the (user section "Life Standard"). One question is open: is the sandstone of the Elbe Mountains suitable as a standard of rocks.

## Plot

Pieces of `4_-2`…`7_1` of the `NEWWORLD` world: square 256 × 256 m around the tavern "The Dead Harpy" (x 256–512 m z −128…128 m, piece 64 m). The user chose it from two 2026-11-12 ("candidates Yes, red").

![Island and two candidates](area-candidates.png)

![Plot: heights, paths, objects](area.png)

Why is it: a quarter of a kilometer away, there's all kinds of land on the island that will go into circulation -- a rutted road, a farm with a field rock shelf and cliff, stone bridge, dark forest, meadow, lake shore with waterfalls and the bottom of the gorge at 60 m below the road. Through it goes the player in the first hours: from the city to Aquila, to the tavern and further to Onar or the monastery.

Maps draws [`area_map.py`](area_map.py) based on game base; signatures of axes stand in the centers of pieces.

### Numbers of the plot

Inventory `scripts/content/world/world_census.py NEWWORLD --rect 4,-2,7,1`:

| What | How many |
|---|---|
| The Triangles of the World's Misery | 39 835 |
| Land of land | 51 253 m² |
| The sushi rock | 62 255 m² |
| Vegetation sheaths (crown planes) | 19 990 triangle; principal materials `NW_NATURE_TREE_04` 97 939 m² `NW_NATURE_TREE_NEEDLE_03` 72 403 m² |
| Man-made bridge, (houses, fences in the mesh) | 3 430 triangle |
| Heights | −23,9…87,1 m: bottom of the gorge −23 m, lake 15–20 m, road 38–42 m |
| The slope of the earth | 62 % area of the area is 15°, 90 % 30° |
| Rock slope | 37 % area in the 60–90° band, another 27 % is tilted outward or overhanging |
| Cells of natural sushi in several layers | 8,3 % (5 358  64 220 at 1 m); three-layered — 643 |
| Trees | 161:  `TANNE` and `HOHETANNE` — 117, large deciduous `BIGTREE` — 12, the rest - stumps and small |
| bushes | 140 |
| Stones-objects | 49, these include 18 tombstones and 23 boulders `MIN_LOB_COUPLESTONES` |
| Grass, ferns, plants | 276 |
| Ribs of the track network within the site | 2 967 m |
| Density of earth's texels | 100–125 texel per metre (textures 512 × 512) |

Main materials: rock `NW_NATURE_STEIN_03` (48 708 m²) and `STEIN_02`; land `NW_NATURE_WALDBODEN_03` (24 429 m² she's a "meadow") `DARKWOOD_BODEN_01` (11 668 m² timber floor), `WBODEN_VAR_03`, `PATH_06` (3 018 m²); water `NW_MISC_SWAMPWATER_01_SEA_01` (10 776 m²), duckweed and water lilies.

## How it's taken "off now"

 [`scripts/bench/landscape-pilot.bench`](../../../scripts/bench/landscape-pilot.bench): 13 points on the 4 frame of the game's camera (the hero turns to 90°,  1 – along the trail,) 5 points at night on the 2 frame two clips running - `walk-road` (from the road south of the farm across the bridge and along the cliff to the fork at the tavern and on the road to Onar, 52 s) and `walk-forest` (from the road to the forest to the cave, 38 s the).

```sh
TEMPEST_WINDOW_SIZE=2560x1440 BENCH_HOST=ryzen scripts/bench.sh landscape-pilot
```

 2026-11-13 shot on Ryzen without window, default settings (rays off), noon and 23:00.  PNG source frames and clips lie on network storage: `/mnt/shared/gothic-ai/landscape-pilot/baseline-2026-11-13/`. Below are four-frame sheets, reduced.

Change points only with this note: all the following runs are compared with these frames.

| Point | The point of the way where the frame looks 1 | What do you see | List |
|---|---|---|---|
| `city-road` | `NW_CITY_TO_FARM2_04` → `_06` | rise from the city, sign, edge of the field, rock wall with a dome | [sheet](shots/city-road.jpg) |
| `farm` | `NW_FARM2_PATH_02` → `_06` | akila courtyard, house, field with stacks, rock terrace | [sheet](shots/farm.jpg) |
| `road` | `NW_FARM2_TO_TAVERN_02` → `_04` | road in a rocky notch, boulders, city view and port masts | [sheet](shots/road.jpg) |
| `bridge` | `NW_FARM2_TO_TAVERN_05` → `_07` | stone bridge, behind it a rock arch and a parking with a fire | [sheet](shots/bridge.jpg) |
| `under-bridge` | `NW_TAVERN_TO_FOREST_06` → `_04` | footpath, bridge below, cliff with fence | [sheet](shots/under-bridge.jpg) |
| `cliff-road` | `NW_FARM2_TO_TAVERN_08` → `_10` | road between the rock and the tree, fire | [sheet](shots/cliff-road.jpg) |
| `tavern` | `NW_TAVERNE_CROSS` → `TAVERNE` | signpost fork, tavern | [sheet](shots/tavern.jpg) |
| `meadow` | `NW_TAVERNE_TROLLAREA_03` → `_05` | meadow with boulders, large deciduous tree, tavern at the back | [sheet](shots/meadow.jpg) |
| `lake` | `NW_BIGFARM_LAKE_06` → `NW_LAKE__WATER_03` | shore, water lilies, two waterfalls from the ledge | [sheet](shots/lake.jpg) |
| `forest` | `NW_FARM2_TO_TAVERNCAVE1_03` → `_05` | tree at the graves: litter, ferns, mushrooms, tombstones | [sheet](shots/forest.jpg) |
| `onar-road` | `NW_FARM3_PATH_13` → `_12` | cliff-road | [sheet](shots/onar-road.jpg) |
| `gorge` | `NW_CITYFOREST_10` → `_12` | gorge bottom: walls above frame, ferns | [sheet](shots/gorge.jpg) |
| `monastery-path` | `NW_PATH_TO_MONASTERY_03` → `_05` | cliff-path | [sheet](shots/monastery-path.jpg) |
| night | `road`, `cliff-road`, `tavern`, `forest`, `lake` | night-read | [sheet](shots/night.jpg) |

Brightness of the earth on the screen (lower half of the frame, linear, median of four frames): 0,063 meadow, 0,051 farm, 0,044 lake, 0,005 forest, trail to the monastery 0,007;  0,003–0,004 nights everywhere. The forest on the screen is darker than the meadow by about 12 times. This number is already after the tonal curve, with the illumination in life it can not be directly compared.

## Plan sheet

### Setting

Forking of three roads on a rock shelf between the city and the farms. The traveler rises from the city past the farm of Akila, walks along a road cut into a rock, crosses a stone bridge over the lower path, passes under a rock arch past a foreign fire and goes to the tavern. From there the roads diverge: to Onar by the lake, to the monastery by a narrow path, to the forest to the graves and caves. From the road you can always see where you came from: the city and the masts of the port below. It immediately becomes dark and dangerous off the road.

Mood: A habitable road through a wild place. A bright shelf with tracks and lights - and a dark forest and gorge a stone's throw away from it.

### Main feature

**The road on the shelf between the rock and the cliff** — two dark tracks with a grass strip between them. It connects everything: farm, bridge, arch, fork. From the city to the fork inside the 176 m section of the path (62 m of ascent and 114 m from the farm to the tavern), the road gradient is 38–42 m, the bottom of the gorge under it is 60 m below.

### Damn it

| № | Damn it | Purpose | Footage |
|---|---|---|---|
| 1 | The road is two tracks in the mud, between them and on the sides of the grass | design | `tavern-1`, `under-bridge-1`, `meadow-3` |
| 2 | The rock is light, layered, with horizontal layers and dark streams | design | `farm-3`, `onar-road-2`, `bridge-1` |
| 3 | Rock arch above the road, under it parking: fire, stakes, cart | design | `bridge-1` |
| 4 | Stone bridge with parapets over the lower path | design, man-made | `bridge-3`, `under-bridge-4` |
| 5 | Long-distance views from the road: the city, the masts of the port, the peaks on the horizon | design | `road-4`, `farm-2`, `onar-road-3` |
| 6 | Flat top of rock with grass at the top, cliff underneath | design | `city-road-4`, `lake-1` |
| 7 | Tree: coniferous forest, large deciduous trees single | design | `tavern-1`, `meadow-1`, census |
| 8 | There is no grass under the spruce tree: brown litter, ferns, mushrooms | design | `forest-1`, `gorge-2` |
| 9 | The meadow is open, boulders are on it and one large tree by the road | design | `meadow-2`, `meadow-4` |
| 10 | The lake is overgrown: duckweed, water lilies, reed; two-falls off the ledge | design | `lake-1`, `lake-4` |
| 11 | At night only lights are read: a fire on the road, windows of the tavern | design; it's light, not landscape | `cliff-road-night-2`, `tavern-night-1` |
| 12 | Boulders and rocks are assembled from flat faces along 4–12 m, the texture on the steep faces is stretched | restriction | `road-1`, `road-4`, `onar-road-4` |
| 13 | The junction of rock and earth is a hard line: no sludge, no dirt, no stones at the foot of the mountain | restriction | `farm-3`, `tavern-2`, `onar-road-2` |
| 14 | Earth flat; grass - a pattern on the texture and rare bundles; in the meadow, you can see the texture | restriction | `meadow-2`, `lake-2` |
| 15 | The border of grass and road is straight stretches along the ribs of the grid | restriction | `bridge-2`, `cliff-road-2` |
| 16 | Crohns are dark shell planes; the silk is a cross-shaped silk with a silk edge | restriction | `city-road-2`, `cliff-road-4`, `monastery-path-4` |
| 17 | Eat the same: four models on 117 trees | restriction | `tavern-1`, `road-2` |
| 18 | The forest is dark | darkness is a plan, and gives it a roof of shells | `forest-1…4`, clip `walk-forest` |
| 19 | Grass hangs from the edge of the cliff | and then there is the slew of a slew of sleeves | `farm-3`, `city-road-4` |
| 20 | Rock plates | both: the layers are drawn on smooth faces; in life, the layers are ledges and shelves | `onar-road-2`, `gorge-3` |

### Voltages

- **The relief of the rocks against the silhouettes and passage.** Hudges and slur change the contour of the arch, shelves, cliffs; the road goes right up against the wall, and the slack at the foot can narrow it.
- **Real crowns against the darkness of the forest.** A crown from branches lets in more light than a solid plane. The darkness will have to be kept closed and the number of crowns.
- **Volumegrass vs. readability of the earth.** In the grass should not be lost ruts, mushrooms, herbs for collection and tombstones.
- **Mixing of materials against the track.** Soft grass-road crossing should not blur the ruts into a brown spot.

### Preservation checklist

Each item is checked by a pair of frames "now | pilot" from the same point or number.

1. The road lies there: on `*-1` frames, track tracks pass through the same frame locations.
2. Two ruts, a strip of grass between them.
3. Fork at the tavern: two sleeves diverge at the sign (`tavern-1`).
4. The bridge and its parapets are unchanged (`bridge-3`).
5. The bridge is read from below, from the lower path (`under-bridge-4`).
6. The rock arch above the road stands with the same clearance; the fire is visible through it (`bridge-1`).
7. From the road you can see the city and the masts of the port (`road-4`, `farm-2`, `under-bridge-4`).
8. The outline of the peaks and rocks on the horizon is the same (`road-1`, `city-road-4`, `onar-road-3`).
9. The rock remains light and layered, the layers lie horizontally.
10. The tops of the rocks are flat and grassy, the grass hangs from the edge.
11. Under the tree, brown bedding without grass.
12. Gravestones, ferns and mushrooms in the forest are visible from the trail (`forest-1`, `forest-4`).
13. The forest remains dark: the land in the forest on the screen is darker than the land of the meadow by no less than 8 times (now in the forest 12).
14. The tree is a tree, and it is a tree of nine.
15. Meadow open: with `meadow-3`, the tavern is visible in its entirety.
16. The boulders of the meadow and a large deciduous tree by the road - in their places (`meadow-2`, `meadow-4`).
17. Lake: water lilies, duckweed, reed, both waterfalls and the ledge behind them are visible from the `lake-1`.
18. Gorge: walls go beyond the top of the frame, the bottom in the litter and ferns (`gorge-1`).
19. Akila Farm: House, field, stack and rock terrace behind the field are visible from the same points (`farm-1`, `farm-3`).
20. At night, the fire on the road and the windows of the tavern are the only lights (`cliff-road-night-2`, `tavern-night-1`).
21. All items, plants to collect, bonfires and NPC are on the ground and available: the list of shifted patency check items is empty or disassembled.

**Derogations: no.** Already agreed by the user 2026-11-12 and no derogation is considered: the shells are replaced by real trees; the surface of the traversable land can go up to ±0,3 m, trails and quests are fixed.

## The standard of life

The reference point for physics of the species is reality, not the numbers of the original.

**Hypothesis (Claude, not confirmed by the user):** the rocks of the site are sandstone with horizontal layering, as in the Elbe Sandstone (Mountains Saxon and Czech Switzerland). The set of forms coincides: layers and shelves, steep walls, overhanging cornices (27 % of the area of the rock of the site is inclined outward or overhanging), table tops with grass, a natural arch, close damp gorges with fern and a fir tree around. Farm, field and meadow - the usual middle mountains of Central Europe.

What the benchmark should give the job:

- what the foot walls look like: scum, fallen blocks, sand and roots instead of a line;
- how layers come to the edge: ledges, niches, vertical cracks, rounded edges;
- as grass and moss turn to stone on the edge and on the shelves;
- as the rut lies: depth, puddles, stones, edge of grass;
- what the Earth Looks Like and How Much Light There Is.

Numbers from [research](../../engine/2026-11-12-world-detail/README.md), limiters, not targets: 35–40° sprinkle, forest slope to 41°, light under closed canopy 1–3 % daylight.

**Photo collected 2026-11-13** (user allowed downloading) 11 images of Saxon Switzerland with Wikimedia Commons under CC BY and CC0, width 1920 pixel. Lie outside git, in `~/.local/share/gothic-ai/reference/landscape-pilot/`, next to `credits.json` with authors and licenses.

| File | Photo | Author | License | What's on it for work |
|---|---|---|---|---|
| `01.jpg` | [Nationalpark Sächsische Schweiz Gamrig lub 2024-01-21 img01](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_Gamrig_lub_2024-01-21_img01.jpg) | Lukas Beck | CC BY 4.0 | edge of the rock tower near: weathered surface, vertical cracks, moss and lichen spots |
| `02.jpg` | [Nationalpark Sächsische Schweiz Rotkehlchenstiege 2024-03-16 img01](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_Rotkehlchenstiege_2024-03-16_img01.jpg) | Lukas Beck | CC BY 4.0 | foot walls: trimmed bottom with overhang, fallen rolled blocks 0,5–1,5 m, sand, roots, foliage |
| `03.jpg` | [Rosenthal-Bielatal lub 2024-07-20 img02 Bielatal](https://commons.wikimedia.org/wiki/File:Rosenthal-Bielatal_lub_2024-07-20_img02_Bielatal.jpg) | Lukas Beck | CC BY 4.0 | the edge of the plateau was out: short walls over a solid spruce |
| `04.jpg` | [Nationalpark Sächsische Schweiz Affensteine lub 2024-09-21](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_Affensteine_lub_2024-09-21.jpg) | Lukas Beck | CC BY 4.0 | layered wall: thin horizontal layering, rounded top, trees on the edge and shelves |
| `05.jpg` | [2010 Sächsische Schweiz 213 Neuer Alter Wildenstein Bloßstock Affensteine](https://commons.wikimedia.org/wiki/File:2010_S%C3%A4chsische_Schweiz_213_Neuer_Alter_Wildenstein_Blo%C3%9Fstock_Affensteine.jpg) | Steffen 962 | CC0 | general view: table arrays above the forest |
| `08.jpg` | [Nationalpark Sächsische Schweiz Tunnelweg lub 2024-10-26 img01](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_Tunnelweg_lub_2024-10-26_img01.jpg) | Lukas Beck | CC BY 4.0 | sand trail in heather: light band 0,6–1 m, edge uneven, grass hangs |
| `09.jpg` | [Nationalpark Sächsische Schweiz Königsweg lub 2023-10-23 img05](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_K%C3%B6nigsweg_lub_2023-10-23_img05.jpg) | Lukas Beck | CC BY 4.0 | forest trail: bundles of grass, moistened boulder, roots and stones in the rut |
| `10.jpg` | [Nationalpark Sächsische Schweiz Zeughausstraße lub 2025-03-21 img04](https://commons.wikimedia.org/wiki/File:Nationalpark_S%C3%A4chsische_Schweiz_Zeughausstra%C3%9Fe_lub_2025-03-21_img04.jpg) | Lukas Beck | CC BY 4.0 | tree with the exit of a layered rock: bare trunks, coniferous litter, moss on a stone, spots of light |
| `11.jpg` | [Cottaer Busch (Landkreis Sächische Schweiz-Osterzgebirge, Sachsen) 07](https://commons.wikimedia.org/wiki/File:Cottaer_Busch_%28Landkreis_S%C3%A4chische_Schweiz-Osterzgebirge%2C_Sachsen%29_07.jpg) | Singlespeedfahrer | CC0 | forest slope: leaf litter, suede stones, boulder |
| `12.jpg` | [Cottaer Busch (Landkreis Sächische Schweiz-Osterzgebirge, Sachsen) 02](https://commons.wikimedia.org/wiki/File:Cottaer_Busch_%28Landkreis_S%C3%A4chische_Schweiz-Osterzgebirge%2C_Sachsen%29_02.jpg) | Singlespeedfahrer | CC0 | forest road with tracks: two dark wet tracks, a strip of grass in the middle, a moss side |
| `13.jpg` | [Polenztal - panoramio](https://commons.wikimedia.org/wiki/File:Polenztal_-_panoramio.jpg) | qwesy qwesy | CC BY 3.0 | narrow valley with a river: forest to water, walls behind trees |

What the pictures change in the hypothesis (estimates by eye, not measurements):

- **The foot of the walls, don't sprinkle.** Sandstone weathers into sand and rolled blocks: there is sand with foliage and several large rounded blocks at the wall, and the bottom of the wall is cut and hangs (`02`). The escarpment of the 35–40° rubble from the study does not fit here; it remains a limiter for the earth slopes.
- **Layer is thin, the forms are large.** Lines of layers go through 0,3–1 m, and readable ledges and niches - after a few meters; the top of the wall is rounded with a dome, not cut off with a rib (`01`, `04`). Thin lines are a matter of material, large ledges and rounded edges - geometry.
- **The ruts are read in color and moisture.** Two dark wet tracks, grass in the middle, moss side; eye depth 5–15 cm (`12`). This confirms the extraction of the ground samples of step B2: ruts make material.
- **The edge of the trail is uneven and overgrown:** grass and heather hang over a light strip of sand (`08`, `09`).
- **The earth of the tree** — brown litter with moss spots on stones and rare grass, light spots, trunks below naked (`10`, `11`).

What is not in the set: a tight raw gorge with a fern, a natural arch and a kind of shelf with grass on top. Get it when it gets to these places.

## Pilot acceptance criteria

View is taken by the user on clips; the numbers below only catch the dips.

| What | Than | Threshold |
|---|---|---|
| Layout | `scripts/content/world/world_walk_check.py NEWWORLD --content DIR` |  0 code: tracks within 0,05 m, traversable land within 0,3 m, no new impassable edges, list of shifted objects empty or disassembled |
| Conservation | " \| pilot" pairs from all 13 points and 5 night | each item on the retention list - "yes"; the pairs view the `remaster-reviewer` reviewer in pure context, then the user |
| The view in motion |  `walk-road` and `walk-forest` Day and Night, "Now a \| Pilot" | accept |
| Granite | staff `road-1`, `road-4`, `onar-road-2`, `gorge-3` | on the rock near the road flat faces longer than 1 m are not read; there are no straight lines on the horizon |
| Joints | foot-planes `farm-3`, `tavern-2`, `onar-road-2` | instead of a line - a strip of scum, stones or dirt; the width of the road has not decreased |
| Materials | `meadow-2`, `lake-2`, `bridge-2`, `cliff-road-2` | texture repetition is not read from the trail; the boundary between grass and road does not go straight; ruts read |
| Forest | `forest-1…4`, `walk-forest` | points 11–14 list; there is no swelling of shadows and (shadows5) |
| Cost | `scripts/perf-content.sh` against the current set, flyby test bench, loading probe | threshold1 plan; new fly-over |

## What's not in the pilot

- Houses, bridge, fences and other man-made: these are assets [pipeline](../../../docs/remaster-pipeline.md).
- Water of the lake and waterfalls as an effect.
- Light of the night and adaptation of the eye [schedule](../../../docs/graphics-plan.md).
- Caves from the inside: the entrance remains in place, the gut - after the pilot.

## User questions

1. ~~The save list is complete? What's more than what's missing?~~ Confirmed without 2026-11-13 edits, along with acceptance criteria.
2. The standard rocks - sandstone of the Elbe Mountains - is suitable as a landmark?
3. ~~Can I download about ten reference photos with Wikimedia Commons (CC0 and CC BY, outside of the box git)?~~ Yes, 2026-11-13; photo-collected.
