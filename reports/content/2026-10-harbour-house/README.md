# Khorinis Census and measurement of selected port hut B037

2026-10-21. User selects **B037**, reference `NW_CITY_HABOUR_POOR_AREA_HUT_05_BED_02`. Below is the measurement, four drawings and **6/6 new original frames with normal FOV**, **exit 0**. The original [census](census.csv) contains **69 connecting blocks ≥30 m²**;  12 of the candidates' profiles are kept below. There is no automatic separation of blocks into separate buildings.

![B037: six new shots with the usual FOV](hut-original.jpg)

New sheet - **1920×800**, 3 column × 2 row, **640×360** panels without cropping, **356 727 byte**, JPEG quality 90. Full PNG 1280×720, game log and resource census — `~/.local/share/gothic-ai/harbour-hut/captures/original/`.

##  B037 measurement and hand frame HUT_05

[`harbour_hut.py`](../../../scripts/content/harbour_hut.py) retains `~/.local/share/gothic-ai/texture-intent/harbour-hut-measurement.json`: **all 1481 triangles of the block** with UV, `origin`, `outward`, `tangent`, `candidate_house_triangles`, local coordinates and connection with the original census. JSON stay out git.  B037 connects **three-hut**, not one building: the centers of pairs of attic farms are about XZ **[36,23; −34,40]**, **[32,04; −25,07]**, **[44,44; −38,30] m**. The chosen hut is the first one nearest to the specified bed: waypoint **[3872,602; −66,221; −3529,469] cm**.

For drawings and facts, the selected hut is highlighted by **hand-frame**, stored in the `primary_hut`. Longitudinal axis A = **[0,96814764; 0; −0,25038000]**, transverse B = **[0,25038000; 0; 0,96814764]**. Limits of scalar projections of world points: **A 3800…5000 see B −2950…−1920 cm**; all three vertices remain inside, the triangles do not cut. Only static farms are kept `source 9906/9907`. Horizontal directions of normal walls and vertical faces of the bandage deviate from the axes no more than **6,8°**, roof normals - from the perpendicular A no more than **6,9°**: this removes fragments of the neighboring, turned hut. Received **456 triangle** for drawings. The full geometry of the block is preserved in the upper array JSON.

Wall groups are built on all triangles of the block: **25 coplain collaneous fields ≥5 m²**, the difference in normals ≤1°, the distance from the plane and the connection gap ≤1 cm, `abs(normal.y) ≤0,2`. All vertices are checked, not just the centers of the faces. `outward` from the nearest of the three huts; the original normal is maintained separately. Each group has `origin`, `outward`, `tangent`, width/height in cm, texture area and data of each triangular facet UV min/max/span, cm per unit U/V, world vectors U/V and angle U relative to the horizontal wall. For groups marked area and proportion inside the hand frame.

 UV is the number of occupied coordinate periods, including fractional and cropped parts. It is not equal to the number of painted windows: pixels of the original textures were not studied. Scale of the see/UV calculated from the complete affine mapping of the triangle, taking into account the distortion U/V.

## Drawings of the chosen hut

Orthogonal projections, color denotes the name of the texture. `WOODBEAM_01` — dark graphite, `WOODBEAM_02` - dark brown; hidden attic farms are shown by dotted. In the facades left the closest shell in the band 150 cm, so that the rear wall does not close the doorway. The roof and its upper wooden elements are preserved entirely. Blue boundaries distinguish `HOLZWAND_02` fields and entire UV lines. The heights are measured from the level of the chosen bed, **Y = −66,221 cm**; deformation of the original mesh retained.

![Long side with windows](hut-front-geometry.png)

![End with pediment; dotted-farm](hut-gable-geometry.png)

![Backside](hut-rear-geometry.png)

![Plan: roof contour, edges at skate bar and nominal wall contour](hut-plan-geometry.png)

## Facts for the concept

| What | Measurement/observation |
|---|---|
| Floor heights | One residential floor, above the attic space with two voluminous farms; no second window belt |
| Plan for nominal wall planes | **900,00 × 719,99 cm**; roof frame and deformed outer bandage on the plan approximately **1179 × 917 cm** |
| Below/top of nominal wall | Y **−116,221 / 155,377 cm**; the full height of the **271,60 cm** field, of which **50 below-floor**, **221,60 floor-to-floor** |
| cornice | Nominal top of **221,60 cm** wall over floor; pendant **265,43 cm**. Minimum deformed roof at the overhang **208,01 cm**; the cornice is not perfectly horizontal |
| Horse | Maximum surface of the roof **488,74 cm** above the floor (Y **422,520**); skating-top **514,30 cm** (Y **448,081**) |
| Roof slope |  **26,48…31,55°** edges, medium with weight by area **29,83°**; roof-top flogging |
| Between the two front window fields | `HOLZWAND_01`, width **337,50 cm** in nominal plane |
| Over the windows | Volume-to-volume topband `WOODBEAM_02`, Y **155,377…199,21 cm**, height **43,83 cm**; then overhang |
| Under the windows | The same continuous plane `HOLZWAND_02` to Y **−116,221 cm**. There are no separate geometric window sills and base under the image of the window; window and shutter are given by material |

Nominal rectangular fields with windows (two triangles each) rather than rounded equivalents of the area UV:

| facade | Number of fields `HOLZWAND_02` | Dimensions, see | Spanning UV U×V | Cm per unit U×V |
|---|---:|---|---|---|
| Front, W04 | **2** | **233,57×271,60**; **248,94×271,60** | **0,8942×0,9775**; **0,8391×0,9208** | **261,86×293,75**; **296,77×295,82** |
| Back, W08 | **1** | **248,93×271,60** | **0,8117×0,9625** | **307,07×293,64** |
| Entrance end with `GIEBEL_01` | **0** | Doorway, boards and pediment | — | — |
| opposite end | **0** | Board-field | — | — |

The outer fields are slightly deformed and have additional triangles. The number above refers to nominal bound rectangles W04/W08; this is **2 + 1 window-hole**, not the number of any fragments with this name of the material in the three huts of the block. Their UV area is equivalent to the **1,5967 / 0,7505** of the entire module, respectively. U the front fields go in the opposite direction horizontally, the inclination **0,18° / 3,81°**; back — **2,54°**. All the exact directions relative to your own `tangent` border-lined JSON.

| Materials | See UV unit of the selected hut |
|---|---|
| `HOLZWAND_01` | Average area **U 288,59 / V 293,89**; ranges **U 180,21…300,78 / V 250,10…325,73**. Nominal end boards ≈**300×300**; frontfield W04 ≈**267,17×293,75…295,82**. Different and deformed faces do not give a single universal scale |
| `GIEBEL_01` | Average **U 300,56 / V 301,13**; ranges **U 300,00…301,75 / V 300,00…303,79**. U almost horizontal, deviation to **0,08°** from its own horizontal edge |

| Volume detail | Material and cross-section, see |
|---|---|
| Four corner racks | `WOODBEAM_02`, **40×40** |
| Stacks of entrance opening | `WOODBEAM_02`, deformed, approximately **36×43** |
| Top wall strapping | `WOODBEAM_02`, roughly **40×44**; height **43,83** |
| Outer sloped truss/end slats | `WOODBEAM_02`, variable-section **29…38 × 24…33**; narrowing and distortion |
| Puffs of two attic farms | `WOODBEAM_01`, **29,91×24,47**, Y **170,98…195,44** |
| Central farm racks | `WOODBEAM_01`, **24,13×30,00**, Y **187,66…388,01** |
| Diagonal slashings of farms | `WOODBEAM_01`,  **19,37** thickness, variable width approximately **19…29** |

`WOODBEAM_01` this is the case with two static `NW_CITY_BEAMS_01.3DS`ok **136 triangles / 13,04449 m²**and not to the outer corner racks or cornice strapping. The cross-sections of farms are measured by their own axes, the slanted parts across the length, not the world frame XYZ.

## Repeated designs

Strict signature – the same set of material names and the deviation of the **each** area is no more 1%. **There are no other complete blocks corresponding to B037.** The center of B037 itself, weighted by area: **[37,495; 1,524; −32,432] m**.  B031 and B036 repeat the three-part construction, but the material of the window/fronton fields is distributed differently:

| Block | Centre XYZ, m | HOLZWAND_01 | ROOF_01 | WOODBEAM_02 | HOLZWAND_02 | WOODBEAM_01 | GIEBEL_01 |
|---|---|---:|---:|---:|---:|---:|---:|
| B037 | **37,495; 1,524; −32,432** | 272,034 | 249,402 | 238,484 | 157,497 | 78,267 | 17,094 |
| B031 | **13,873; 0,827; −52,995** | 271,973 | 249,402 | 238,671 | 141,878 | 78,267 | 32,060 |
| B036 | **35,931; 0,831; 11,863** | 272,099 | 249,402 | 238,723 | 152,842 | 78,267 | 21,125 |

Areas in m². U B031 `HOLZWAND_02` differ **−9,92%**, `GIEBEL_01` on **+87,55%**; at B036 — **−2,96% / +23,58%**. The other four materials are less different **0,11%**. When you add up `HOLZWAND_02 + GIEBEL_01`, the discrepancy becomes smaller **0,374%**. Therefore, it is a repetition of the design with field substitutions, but not a coincidence of the specified signature of individual textures.

 **B035** has a partial repetition of the **900×720 cm** framework, the center of the nominal wall volume **[18,600; −0,558; 3,188] m**. It contains the same pair of farms (`source 9956/9957`) and two front fields of area **13,104677 m²** against **13,104702 m²** at HUT_05. There are two fields in the back, one of the chosen huts. The entire B035 includes neighbouring development, the center of the block **[21,138; 1,993; 20,420] m**; there is no strict overlap of the entire shell area.

## New game frames for the concept

[`harbour-hut.bench`](../../../scripts/content/harbour-hut.bench),  `original` only, noon; NPC removed from the temporary copy of the world (`clear 1000000`, **1052 NPC**), effects and morph hidden. Own Ryzen **`gothic-ai/harbour-hut`** folder, run via `gq quick` with GPU and exclusive window. Used the previous unchanged binary from your folder `harbour-house`. The game reads the usual common setup with **`VerticalFOV=67.5`**: shooting **does not change this setting and does not create a config substitution**. The wide-angle folder of the old census is not used.

| Frame | The distance and height of the eye above the ground |
|---|---|
| `front` | **6 m 4 m**:  15–25 m approaches are closed by opposite buildings, allowed approximation and eye lifting are used |
| `gable` | **5 m 1,7 m**, front-end |
| `three-quarter` | **13 m from centre / 1,7 m**, 45° front facade and entrance end |
| `window` | **4 m 1,7 m**, front-field |
| `planks` | **3 m 1,7 m**, cross-board front-window |
| `gable-close` | **4 m 1,7 m**, pediment |

Natural obstructions are preserved: neighboring buildings, poles and linen rope. Final launch: **exit 0**, **6/6 staff**, **[bench] done**, **0 substitution**, all three port originals open. The cameras and heights of the earth are recorded in JSON; the scenario is reproduced from measured reference points.

```sh
uv run --no-project --with numpy --with scipy --with pillow python scripts/content/harbour_hut.py \
  --scenario scripts/content/harbour-hut.bench --draw reports/content/2026-10-harbour-house
QUALITY_PILOT_TASK=gothic-ai/harbour-hut scripts/content/capture-quality-pilot.sh \
  --capture original "$HOME/.local/share/gothic-ai/harbour-hut/captures"
uv run --no-project --with numpy --with scipy --with pillow python scripts/content/harbour_hut.py \
  --draw reports/content/2026-10-harbour-house --captures "$HOME/.local/share/gothic-ai/harbour-hut/captures"
```

## Review of candidates before selection

![Six blocks: front on left, three-quarter on right](candidates.jpg)

Sheet - **1280×2544**, six lines of two panels **640×360**, **662 104 byte** (JPEG quality 90). Each full 1280×720 game frame is halved without being trimmed. Signatures: id block, nearest waypoint/freepoint and three port textures across the block.

## How the census was considered

[`world-textures.cpp`](../../../scripts/content/world-textures.cpp),  `--triangles` mode, read only `Meshes.vdf`, `Meshes_Addon.vdf`, `Worlds.vdf`, `Worlds_Addon.vdf`; addon covers the base.  `NEWWORLD.ZEN` — BSP leaf Triangles; static visible vob `.3DS` → `.MRM`, `.MRM`, `.MSH` – with world transformations. NPC, decals, particles and animated visuals are not included. The records contain texture name, visual/source, area, center, oriented normal, three dots and three UV. Additionally, the geometry of the obscurations, directed upwards with the names of their materials and waypoint/freepoint. Texture pixels, previews and sheets were not opened; image_gen not used.

City rectangle: X from −180 to 230 m Z from −240 to 180 m as a city area in the `intent_cameras.py`. Entire triangles are included whose XZ frames cross the rectangle; geometry on the border is not cut off. Raw JSON and metadata remain outside git  `~/.local/share/gothic-ai/harbour-house/`.

Selected 31 string [city-materials.csv](../../../data/content/city-materials.csv); 30 textures occur inside a rectangle, `NW_CITY_STONEWALL_02.TGA` is missing. Classes have entered: `bound_timber_tile`, `framed_masonry_tile`, `masonry_dressed`, `masonry_panel`, `masonry_rubble`, `planks_wall`, `quay_wall_tile`, `roof_shingle`, `roof_tiles`, `stone_strip`, `timber_frame_tile`, `timber_strip`, `window_wall_tile`.

These are walls, window fields, beams, wooden bandages, boardboard and pediments, roofs, masonry, fortress and retaining walls with stone straps. Excluded are floors, ground, pavements, berth floor, steps, roof interior, `INSIDEWALL_*`, flags/ivy and other alpha, nets, ropes and items.  `HAFENRANDSTEIN_01` stone curb excluded separately. Static vob the building families of this unloading are preserved `NW_CITY_BEAM*`, `NW_MISC_POOR_HUT_*`; cannons, nets, shelves, signage, ship and individual boards are excluded, even if the material of the beams is used.

 **61 448** triangles of selected textures are unloaded. After the filter, the visual subject matter remains **44 610**. [`building_survey.py census`](../../../scripts/content/building_survey.py) combines common vertices with rounding to 1 cm and faces with true minimum distance ≤50 cm: top-face, edge-fin and intersections.  **244 components** obtained, of which **69 block** area ≥30 m². The common wall unites neighboring buildings into one block.

Area – the sum of 3D-shell space, not the building area and not the area of an individual house. Center weighed in square; dimensions - world frame XYZ in meters; six main textures - by decreasing area; guideline waypoint/freepoint by 3D-center distance. ID ordered in the center of X, Z, Y and stable at constant inputs.

## Reconciliation at home by the market

**Passed: B052 contains a 271/271 reference triangle of six textures, omissions 0.** Multiplicity of texture name, visual and three world tops is checked with 0,001 cm; the order of the vertices is not affected, repeated triangles are counted by the number of vertices. Additional geometry of the block is permissible. Source — `~/.local/share/gothic-ai/texture-intent/market-house-measurement.json`.

 B052 block next to `NW_CITY_MERCHANT_HUT_02_ENTRY`: **865 triangle**, **1514,855 m²**, frame **33,246 × 11,331 × 37,347 m**. It contains a house by the market and a neighboring shell. This is a geometry check, not an attempt to automatically separate a house.

## Six candidates

Filter `HAFEN_HOLZWAND_02` ≥10 m² and frameless **40 m in X and Z**. Sorting by the sum of the areas `HAFEN_HOLZWAND_01`, `HAFEN_HOLZWAND_02`, `HAFEN_GIEBEL_01`, then ID. B050 excluded from **191,127 × 177,477 m** on the ground; B035 also excluded: Z = **40,375 m**.

The areas below refer to the entire block; the measurement of the selected hut by hand frame is given above.

| Block | Shell, m² | HOLZWAND_01, m² | HOLZWAND_02, m² | GIEBEL_01, m² | Frame X×Y×Z, m | Landmark |
|---|---:|---:|---:|---:|---|---|
| B037 | 1012.778 | 272.034 | 157.497 | 17.094 | 23.62 × 6.03 × 25.02 | `NW_CITY_HABOUR_POOR_AREA_HUT_05_BED_02` |
| B036 | 1012.458 | 272.099 | 152.842 | 21.125 | 23.44 × 5.67 × 25.12 | `NW_CITY_HABOUR_HUT_05_IN` |
| B031 | 1012.251 | 271.973 | 141.878 | 32.060 | 30.85 × 5.65 × 19.57 | `NW_CITY_HABOUR_POOR_AREA_HUT_01_BED_02` |
| B032 | 1782.555 | 301.143 | 113.988 | 0.000 | 23.28 × 9.28 × 21.11 | `NW_CITY_HABOUR_PUFF_IN_06` |
| B034 | 1510.885 | 203.139 | 157.459 | 14.966 | 26.58 × 9.08 × 16.79 | `NW_CITY_HABOUR_TAVERN01_STAND_01` |
| B023 | 521.970 | 113.986 | 92.019 | 28.233 | 19.91 × 19.63 × 16.74 | `NW_LIGHTHOUSE_IN_07` |

## Cameras and footage

[`harbour-house.bench`](../../../scripts/content/harbour-house.bench) census-born. The basis of the facade is the largest connected coplanar field `HOLZWAND_02`: normal within 5°, the plane within 0,5 cm, the general vertices ≈1 cm. Then all triangles of the block shell are taken, with all three vertices lying in the **±50 cm** band from this plane. The outer side is directed from the center of the block; this is the internal B031 standard and B023.

The frame covers the facade in height from the base to the wooden skate, horizontally - with **3 m** fields on each side. The top is taken on the roofs of `ROOF_01/04` and `HAFEN_GIEBEL_01`, so B023 takes into account the **29,956 m** tip, not the top of the stone tower **43,724 m**. `front` stare planely; `three-quarter` — from the same outside **45°**. Positions can shift along the facade, preserving these angles.

The eye in all 12 positions is **at 170 cm above the reference ground**. Support is selected according to the materials of streets, pavement, soil and rocks; roofs, interior floors, trees, water and alpha are excluded. The visibility of the selected field is checked by rays on the **904 971** triangle of the world and visible static vob, including trees and objects. Natural overshadowing in dense buildings and vegetation on the frames are preserved.

In narrow alleys used vertical **FOV 125°**. `capture-quality-pilot.sh` creates in its own shooting folder links to the original installation and a separate `SystemPack.ini` with this FOV; the overall game configuration does not change. The projection uses the same angle, 1280×720 format and 4% margin from the edge. This is a wide-angle view frames for choosing a building.

Noon, Effects and morph Hidden.  `clear 1000000` staff team removed **1052 NPC** from the time world of this launch; this eliminates the remaining individual heads after hiding Animated. The preservation is taken by copy. Work content, staging, concept and textures at home have not changed.

Shooting – only `original`, through `gq quick` with GPU and exclusive window on Ryzen, own folder `QUALITY_PILOT_TASK=gothic-ai/harbour-house`. Used previously assembled in this folder unmodified engine. Final game: **exit 0, 12/12 PNG 1280×720, [bench] done, 0 substitution**; all three original port ports are open. The validator requires six `Bxxx-front` / `Bxxx-three-quarter` pairs, an empty index and no game errors. Complete PNG, game.log, exit.txt and census.json lie in the `~/.local/share/gothic-ai/harbour-house/captures/original/`.

## Reproduction

```sh
work="$HOME/.local/share/gothic-ai/harbour-house"
mkdir -p "$work"
uv run --no-project --with numpy --with scipy python - <<'PYTEXTURES'
import csv, sys
from pathlib import Path
sys.path.insert(0, "scripts/content")
from building_survey import shell_rows
rows = shell_rows(csv.DictReader(open("data/content/city-materials.csv")))
(Path.home()/".local/share/gothic-ai/harbour-house/shell-textures.txt").write_text("\n".join(rows)+"\n")
PYTEXTURES
scripts/content-textures.sh --triangles "$work/triangles.json" \
  --textures "$work/shell-textures.txt" --bounds -18000 -24000 23000 18000
remote_task="$(ssh ryzen 'printf %s "$HOME/gothic-ai/harbour-house"')"
ssh ryzen 'mkdir -p "$HOME/gothic-ai/harbour-house"'
rsync -a scripts/content/building_survey.py scripts/content/intent_cameras.py data/content/city-materials.csv \
  "$work/triangles.json" "$HOME/.local/share/gothic-ai/texture-intent/market-house-measurement.json" \
  "ryzen:$remote_task/"
GQ_OWNER=harbour-house scripts/gq --host ryzen run --class quick \
  --threads 2 --mem 5G --max 12m --wait-max 900 --name 'harbour census' -- \
  env OPENBLAS_NUM_THREADS=1 "${remote_task%/gothic-ai/harbour-house}/.local/bin/uv" run --no-project --with numpy --with scipy \
  python "$remote_task/building_survey.py" census --input "$remote_task/triangles.json" \
  --mapping "$remote_task/city-materials.csv" --output "$remote_task/census.csv" \
  --metadata "$remote_task/survey.json" --scenario "$remote_task/harbour-house.bench" \
  --market-measurement "$remote_task/market-house-measurement.json"
rsync -a "ryzen:$remote_task/census.csv" reports/content/2026-10-harbour-house/
rsync -a "ryzen:$remote_task/survey.json" "$work/survey.json"
rsync -a "ryzen:$remote_task/harbour-house.bench" scripts/content/
```

Shooting and (sheet uses the unmodified engine assembled in this folder):

```sh
QUALITY_PILOT_TASK=gothic-ai/harbour-house scripts/content/capture-quality-pilot.sh \
  --capture original "$work/captures"
uv run --no-project --with numpy --with scipy --with pillow python scripts/content/building_survey.py sheet \
  --metadata "$work/survey.json" --captures "$work/captures"
```

## Checks

- `scripts/content-textures.sh --self-test`: **27/27**, exit 0. Unloading: **61 448** of selected triangles, **36 616** of upward facing materials, **904 971** edge of obscurity; 2959 waypoint and 2289 freepoint.
- Synthetics `test_building_survey.py`: **31/31**. Common wall, threshold 50/50,01 cm, distances and intersections, class and object selection, repetition reference inclusion, 40 m boundary, facade strip/field, exterior, roof height, ground, camera displacement, 12 frames and sheet.
- Content Tests, Final Testing Mac: **876 passed, 2 deselected  73,99 with**, exit 0. Among them are **9** new coplanar field checks, UV and repeat signature, **7** six-frame mode checks. The command below excludes both variants of the `mesh3d/test_run_mesh3d.py::test_restore_records_each_service_readiness_independently` user specified: previously someone else's 20 timeout test with a fall under load; his code hasn't changed.
- First launch of the same set of Ryzen: **871 passed, 5 failed, 2 deselected  72,34 with**. Four nested shell launches failed to find `uv` in the PATH; the fifth is the existing `test_legacy_fields_are_byte_identical_on_stripes_with_alpha`, whose binary standard is explicitly removed Apple clang 21 / arm64 macOS. These modules haven't changed; final check performed on the corresponding Mac platform.
- `python3 scripts/content/map_textures.py check`: **78 line**, exit 0.
- Survey: **12/12**, exit 0, **0** Substitute; sheet **662 104 byte**. New footage of the selected hut: **6/6**, exit 0, **0** substitution; sheet **356 727 byte**. Measurement: **1481 UV-triangle, 25 wall fields**, four PNG **1800×1180**.

```sh
OPENBLAS_NUM_THREADS=1 uv run --no-project --with pytest --with numpy --with pillow --with scipy \
  python -m pytest -q scripts/content/ \
  --deselect scripts/content/mesh3d/test_run_mesh3d.py::test_restore_records_each_service_readiness_independently
python3 scripts/content/map_textures.py check
```
