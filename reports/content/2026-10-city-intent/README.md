# The idea of Khorinis' textures

The **71 texture** `NW_CITY_*` / `NW_HARBOUR_*` of the `NEWWORLD.ZEN` world is disassembled: where they stand, how they use UV and what part of the object is depicted. Full English fields of destination - in [table](../../../data/content/city-materials.csv). Here are short cards and daytime shots: at the beginning of the round, the time is set for the first time 12:00. There was no generation; city-1/city-2 the content directory has not changed.

**Mainstream:** it can be repeated in a whole structure.  `layout=tiled` and `module` are compatible. All modules **scale 1, anti_repeat off**: keep the combination of frame, windows, ledges and steps.  12 classes are offered in [grammar](../../../docs/content-style.md#idea-before-material). Panels are made under the site, stripes are repeated along the axis. Connecting these solutions to the generator is a separate job; he's only reading now `include`.

## How did you think

ZenKit reads the world's mesh and visible static MRM/MSH-visuals vob with their world transformations. The area coincided with the previous census for all 71 names 294 627 triangles 147 334 site, total 130 704,1 m². This is the sum of the surfaces around the world, including reuse in other settlements, not the area of the city on the map.

Complete common edges of one source are connected: coordinates are rounded to 0,01 cm, UV coincide to 0,0001, normals differ no more than 5°, neighboring planes - to 0,5 cm. Different instances of vob and UV breaks do not stick together.  UV starts don’t matter: 7…8 is one copy, not a repeat.

For each site: both sizes of UV 0,75…1,25 give `panel`; repeating more than 1,25 on one axis at the physical length-to-width ratio ≥4 — `strip`; repeating — `tiled`. Small crops initially remain atlas candidates. After viewing the original and the place, they are assigned to their purpose: a single cut material or continuous shell of the module - a continuation of tiled, a cut of a limited panel - panel, a narrow linear detail — strip. Only different areas of the drawing for different parts of the subject are left atlas. The confirmed atlas includes all its parts, including large ends close to one UV. The group of such fine-tuning shows the line of each card. One image of the box face therefore turned out to be a panel, and the sidewall and end of the barrel - an atlas.

The shares are considered by the area of the plots, the main type is the largest share. The method does not stitch T joints; curves of surfaces can break down into small areas. Type is defined by geometry and purpose, not by file name. For `module`, the coverage of the typical U×V facet, the area of UV in units of the module and the physical dimensions of one unit are additionally given UV. Coverage can be fractional: the edge is cut by geometry; it's not a number of complete details. Meters per unit UV are averaged in area, so on oblique or unevenly unfolded areas this approximation is. A staircase has a single unit of texture that can contain several steps. Mirror neighboring copies can have a total UV span of 1×1: their number reveals the sum of the UV area and viewing triangles as in the case of the mirror RICH_WINDOW_01.

Places – up to three densest clusters of sites within a radius of 10 m; centre-weighted. Coordinates - game centimeters, Y up. Transparent gaps are not subtracted: the area of triangles is considered. There is only one such cluster in six names: `DIRTYGROUND_WEG_TRANS_02`, `DOOR_01`, `DOOR_03`, `DUNGEONFLOOR_03`, `TEMPLESTARROOF_01`, `WOODENGATE_01`. Additional places for them are not invented. The cluster is smaller 0,01 m² not it is considered a typical place it's just a nearly degenerate line DOOR_02 square 0,000070421 m² farmside; the other two places are listed. `DOOR_01`  `DOOR_03` is only found in a few triangles about 42 m below port streets: the footage shows these service remains of the mesh, not the actual doorways. The visuals are indicated as ZENtop-5 by number of copies, then by area; near - number of copies.

Source textures, reduced views, geometry and raw PNG remain outside git and do not arrive at the generator. The report only reduced gameplay JPG. All 71 seats are off; **not filmed: 0**. Cards and the final scenario are on a decrease in the area. This is the final selection procedure; the original full-circuit was removed earlier. After two unsuccessful angles left the best with a mark; the re-shoot for the perfect picture did not continue. Scenario – [city-intent.bench](../../../scripts/content/city-intent.bench), camera preparation – [intent_cameras.py](../../../scripts/content/intent_cameras.py), launch – [capture-intent.sh](../../../scripts/content/capture-intent.sh), measurements — `scripts/content-textures.sh --intent <JSON вне git>`.

## Share of the layouts

The last column summarizes the real portions of the plots. Previous refers the entire area of texture to its main type; they're different sizes.

| Type | Textures are the basic | Area of the main type, m² (%) | Area of the plots themselves, m² (%) |
|---|---:|---:|---:|
| `tiled` | 39/71 (54,93%) | 80 057,8 (61,25%) | 72 661,1 (55,59%) |
| `panel` | 18/71 (25,35%) | 25 261,8 (19,33%) | 32 739,7 (25,05%) |
| `strip` | 13/71 (18,31%) | 20 729,0 (15,86%) | 20 647,9 (15,80%) |
| `atlas` | 1/71 (1,41%) | 4 655,5 (3,56%) | 4 655,5 (3,56%) |

Decisions of the table: **16 include, 27 module, 10 panel, 7 strip, 11 exclude**. One exception is the atlas, three door images have only underground samples or distorted applications on the relief, another seven have not yet supported surfaces and transparent details. The reasons are in CSV.

## Home Market: Why city-1 Lost Its Idea

This is the house on the left in [post-film market](../2026-10-city-set-1/market.jpg) `NW_CITY_MERCHANT_HUT_02_ENTRY`. Its front facade is separated by geometry from its neighbors. The interior frames of the half-timbered carved on flat areas; large corner racks, tyings and frontal rafters exist in a separate geometry. One thing doesn't replace another.

| Part of the house | Texture | How decomposed |
|---|---|---|
| Fronton, 18,97 m² | `NW_CITY_WALL_03.TGA` | flat-face;  5,42×1,70 UV coverage, by area of 4,60 unit module; scatter-cut |
| Two fillings between windows, 10,37 m² | `NW_CITY_WALL_03.TGA` | two separate, almost single panels: 0,999×0,999 UV |
| Three window sections, 11,82 m² | `NW_CITY_WINDOW_03.TGA` | three-piece; window frame and lower filling fixed relative to the edges |
| Two sections of the lower floor at the entrance, 20,17 m² | `NW_CITY_FACHWERKBASEMENT_WINDOW_01.TGA` | 1,33×1,00 and 1,38×1,02 UV; upper beam, masonry, small window and basement have their places |
| Volume racks and bandages | `NW_CITY_WOODBEAM_02.TGA` | narrow-faced three-dimensional; fibres and bandages follow their axes |
| Both stingrays, 130,42 m² | `NW_CITY_ROOF_01.TGA` | every 0,574×1,011 UV; U along the skate, V from skate to cornice; roofing trimming, not satin |

There are also floors on the side walls `FACHWERKBASEMENT_CHAIN_01` and `FACHWERKBASEMENT_EMPTY_01`; rear-sheathing uses `HAFEN_HOLZWAND_01`. `WOOD_ORNAMENT_02` this is mostly the inner strapping, and we don't think of it as the outer cornice.  `NW_NATURE_BARKRINGS_02.TGA` is found on the ends of the bulk bars, and `NW_MISC_OLDSTONEPATH_01.TGA` is found at the threshold: these two names are outside the fixed 71 strings.

The first set assigned `WALL_03` class of ordinary plaster and scale 1,24. Instead of the whole design with a dark frame and light filling came a repeatable surface with large spots. She erased the painted beams inside the sections, shifted the rhythm relative to geometry, and lost dirt near the tree. Unchanged window sections nearby retained the former frame - the discrepancy became especially noticeable. Socks, internal bindings and other composite surfaces require the same analysis in parts.

 `WALL_03` now has `module`, `timber_frame_tile`, 1 scale and off-repeat. Around the world, its sections are mixed: the main type of tiled, but single panels are also available. We need a single module for the function of parts, with given proportions and edges, and not arbitrary plastering. No version of this work was generated.

![Original half-timbered house by the market](nw_city_wall_03.jpg)

## Cards

If the star background is closed by the effect, the frame shows the portal itself; it's on his card. Blurred stone and dark ground are also labeled, with no clues about the invisible details.

Full fields object/role/depicts/colour/weathering/orientation - in CSV. Below is a brief idea, media, cluster centers, layout mix and selected location.

### NW_CITY_HAFENKAI_MAUER_01.TGA

Embankment retaining wall module: brownish-gray coarse masonry above and under a horizontal stone ledge. Wet seams are darker, the open edge of the ledge is lighter and erased; top and bottom are different.

**Location:** worldwide 17 491,5 m².

**Places:**

- (-14660, -1889, -8903), 1 133,3 m²; tiled 81,13%, strip 18,87%; boundary 482,5 m², 0,63×1,54 UV.
- (-8785, -1903, -19132), 1 109,0 m²; tiled 100,00%; boundary 374,7 m², 0,47×1,54 UV.
- (-8423, -1918, -13315), 1 023,0 m²; tiled 100,00%; boundary 388,2 m², 0,74×1,54 UV.

**Layout:** basic `tiled`; tiled 93,64%, panel 1,74%, strip 4,62%. Solution `module` / `quay_wall_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 0,94×1,61 UV; by area 1,48 unit module. One unit UV ≈14,33×19,98 m, proportion U:V ≈0,72:1; scale 1.
**Limitation of the photo:** The frame is limited to a large scale of the sweep: near the masonry is blurred, the full profile with the shelf is not visible. After two angles left the best; the module is based on the original and UV.
**Frame:** `NW_CITY_WAY_TO_SHIP_10`, surface (-6360, -474, -9360); daylight.

![NW_CITY_HAFENKAI_MAUER_01.TGA: play-place](nw_city_hafenkai_mauer_01.jpg)

### NW_CITY_ROOF_04.TGA

The slope of the city roof of small gray stone roof plates with a brown tint. Seams are darker, open edges are winded; the rows should overlap downwards along the scatter.

**Location:** worldwide 8 697,3 m².

**Places:**

- (14494, 1963, -4212), 459,6 m²; tiled 90,66%, panel 0,47%, strip 8,87%; boundary 83,0 m², 2,00×0,83 UV.
- (5143, 1468, 8830), 456,8 m²; tiled 95,45%, panel 4,55%; boundary 135,1 m², 2,62×0,94 UV.
- (75723, 4111, -11315), 415,3 m²; tiled 92,00%, strip 8,00%; boundary 191,0 m², 4,28×1,53 UV.

**Layout:** basic `tiled`; tiled 86,89%, panel 7,07%, strip 6,04%. Solution `include` / `roof_tiles`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_BARRACK02_SMALLTALK_01`, surface (3118, 1342, 8483); daylight.

![NW_CITY_ROOF_04.TGA: play-place](nw_city_roof_04.jpg)

### NW_CITY_HAFENKAI_BODEN_01.TGA

The paved surface of the port embankment of large uneven gray-brown slabs with an olive tint. The top is erased by passages, the ground and moist mud remain in the seams; no fixed-top.

**Location:** worldwide 7 139,2 m².

**Places:**

- (-1517, -178, -4139), 371,4 m²; tiled 87,76%, panel 12,24%; boundary 88,3 m², 1,76×1,72 UV.
- (-13793, -223, -8751), 347,2 m²; tiled 100,00%; boundary 130,2 m², 1,45×1,66 UV.
- (-9090, -226, -8747), 342,7 m²; tiled 100,00%; boundary 145,0 m², 1,58×1,68 UV.

**Layout:** basic `tiled`; tiled 93,27%, panel 5,70%, strip 1,03%. Solution `include` / `flagstone`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_WAY_TO_SHIP_12`, surface (-7172, -222, -14113); daylight.

![NW_CITY_HAFENKAI_BODEN_01.TGA: play-place](nw_city_hafenkai_boden_01.jpg)

### NW_CITY_WOOD_ORNAMENT_02.TGA

Narrow open wooden faces of the structure or fasteners with rough grey-brown fibers and small splits. The open tree is rubbed, the dirt remains in the cracks; fibres are directed along the detail.

**Location:** worldwide 2 582,6 m²; vob 3 984,7 m²: `NW_MISC_SIGN_01.3DS` ×54, `NW_MISC_BOARDS_01B.3DS` ×49, `DT_SHELF_V1.3DS` ×25, `NW_MISC_BOARDS_02B.3DS` ×17, `NW_MISC_POOR_HUT_01.3DS` ×8.

**Places:**

- (7777, 719, -2775), 244,4 m²; panel 27,14%, strip 72,86%; boundary 4,9 m², 1,00×1,78 UV.
- (8451, 577, 1179), 207,9 m²; panel 26,88%, strip 73,12%; boundary 6,3 m², 1,00×7,28 UV.
- (5759, 608, -594), 189,0 m²; tiled 7,19%, panel 19,76%, strip 73,05%; boundary 13,3 m², 1,63×0,81 UV.

**Layout:** basic `strip`; tiled 2,81%, panel 20,43%, strip 76,77%. Solution `strip` / `timber_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_CITY_BARRACK02_SMALLTALK_01`, surface (3196, 1125, 8651); daylight.

![NW_CITY_WOOD_ORNAMENT_02.TGA: play-place](nw_city_wood_ornament_02.jpg)

### NW_CITY_INSIDEFLOOR_11.TGA

Long boards of floors of buildings and the lower deck of the ship. Gray-brown wood rubbed on a passageway, darker along joints; boarding.

**Location:** worldwide 6 081,0 m².

**Places:**

- (-10174, 467, -18683), 893,5 m²; tiled 93,50%, panel 1,64%, strip 4,85%; boundary 47,6 m², 1,40×1,84 UV.
- (-9909, -395, -14921), 852,8 m²; tiled 93,41%, strip 6,59%; boundary 278,4 m², 1,78×2,14 UV.
- (-9794, 14, -12538), 609,2 m²; tiled 97,56%, strip 2,44%; boundary 73,7 m², 1,65×1,49 UV.

**Layout:** basic `tiled`; tiled 91,40%, panel 1,66%, strip 6,94%. Solution `include` / `planks_floor`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_UPTOWN_HUT_03_04`, surface (14796, 900, -4140); daylight.

![NW_CITY_INSIDEFLOOR_11.TGA: play-place](nw_city_insidefloor_11.jpg)

### NW_CITY_WOODBEAM_02.TGA

Wooden beam module of dark olive-brown color with transverse iron bandages. Longitudinal cracks are deep, depressions are moist and dark; the fibers go along the beam, the metal crosses them.

**Location:** worldwide 5 224,7 m²; vob 25,3 m²: `NW_SHIP_STAIRS_AND_MASTS_01.3DS` ×1, `NW_SHIP_STAIRS_NAVROOM_01.3DS` ×1.

**Places:**

- (1960, 222, -852), 356,3 m²; tiled 5,34%, panel 33,14%, strip 61,52%; boundary 8,3 m², 0,00×0,00 UV.
- (2843, 161, 2545), 292,5 m²; tiled 28,24%, panel 25,96%, strip 45,79%; boundary 28,7 m², 6,99×2,40 UV.
- (37125, 4142, -2241), 212,4 m²; panel 51,73%, strip 48,27%; boundary 4,0 m², 1,00×2,10 UV.

**Layout:** basic `strip`; tiled 8,04%, panel 31,82%, strip 60,14%. Solution `module` / `bound_timber_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 3,90×1,00 UV; by area 3,89 unit module. One unit UV ≈1,15×10,14 m, proportion U:V ≈0,11:1; scale 1.
**Frame:** `NW_CITY_HABOUR_02_B`, surface (-940, -571, -739); daylight.

![NW_CITY_WOODBEAM_02.TGA: play-place](nw_city_woodbeam_02.jpg)

### NW_CITY_ROOF_INSIDE_01.TGA

Roofside module: narrow dark grey-brown boards across heavier load-bearing bars. Dust and soot are collected at joints and at supports; the directions of boards and bars are significant.

**Location:** worldwide 4 976,8 m².

**Places:**

- (1640, 341, -3032), 404,4 m²; panel 100,00%; boundary 72,5 m², 1,00×1,00 UV.
- (72358, 3672, -9561), 360,7 m²; panel 100,00%; boundary 117,3 m², 1,00×0,98 UV.
- (37358, 4429, -2371), 310,6 m²; panel 100,00%; boundary 65,9 m², 1,03×0,99 UV.

**Layout:** basic `panel`; tiled 4,38%, panel 87,77%, strip 7,86%. Solution `module` / `roof_structure_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,00×1,01 UV; by area 1,00 unit module. One unit UV ≈14,48×6,42 m, proportion U:V ≈2,26:1; scale 1.
**Frame:** `NW_CITY_HABOUR_TAVERN01_01`, surface (1636, 534, -699); daylight.

![NW_CITY_ROOF_INSIDE_01.TGA: play-place](nw_city_roof_inside_01.jpg)

### NW_CITY_BODENDIELEN_01.TGA

The floor of the room is made of wide grayish-brown boards with narrow dark joints. Passages illuminate the surface of the tree, dirt remains in the crevices; fibers go along the boards.

**Location:** worldwide 4 905,2 m².

**Places:**

- (8111, 661, 3440), 580,0 m²; tiled 98,29%, panel 1,39%, strip 0,32%; boundary 102,6 m², 4,22×5,79 UV.
- (75539, 3823, -12162), 433,2 m²; tiled 100,00%; boundary 224,8 m², 2,21×5,72 UV.
- (75208, 3952, -9811), 408,2 m²; tiled 91,94%, panel 4,58%, strip 3,48%; boundary 208,8 m², 1,76×4,21 UV.

**Layout:** basic `tiled`; tiled 93,43%, panel 4,25%, strip 2,32%. Solution `include` / `planks_floor`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_HABOUR_TAVERN01_01`, surface (1776, -186, -794); daylight.

![NW_CITY_BODENDIELEN_01.TGA: play-place](nw_city_bodendielen_01.jpg)

### NW_CITY_BARREL_01.TGA

The barrel is assembled from dark wooden rivets with dull metal hoops; sidewall and end occupy different parts of texture. The mud is held by hoops and joints, the protruding tree is rubbed.

**Location:** vob 4 655,5 m²: `NW_HARBOUR_BARREL_01.3DS` ×150, `NW_HARBOUR_BARRELGROUP_02.3DS` ×97, `NW_HARBOUR_BARRELGROUP_01.3DS` ×55, `NW_CITY_WEAPON_BARREL_01.3DS` ×36.

**Places:**

- (29573, 4319, -16074), 229,5 m²; atlas 100,00%; boundary 0,3 m², 0,77×1,01 UV.
- (49282, 3222, -15483), 172,1 m²; atlas 100,00%; boundary 0,3 m², 0,77×1,01 UV.
- (6980, -459, 1144), 171,4 m²; atlas 100,00%; boundary 0,3 m², 0,77×1,01 UV.

**Layout:** basic `atlas`; atlas 100,00%. Solution `exclude`; anti-repetition `off`. Trimming: Different parts of the subject → atlas.
**Frame:** `NW_CITY_PATH_HABOUR_12`, surface (1093, -137, -97); daylight.

![NW_CITY_BARREL_01.TGA: play-place](nw_city_barrel_01.jpg)

### NW_HARBOUR_WOODCRATE_01.TGA

Whole facet of wooden box: coarse olive-gray brown boards reinforced with thicker bars. The bars are worn, the joints are darker; the position of strengthening is related to the boundaries of each facet.

**Location:** world 321,0 m²; vob 4 245,5 m²: `NW_HARBOUR_CRATEPILE_01.3DS` ×132, `NW_HARBOUR_CRATE_01.3DS` ×105, `NW_HARBOUR_CRATEBROKEN_01.3DS` ×92, `AW_CRATE_01.3DS` ×1.

**Places:**

- (-9859, -508, -14288), 325,7 m²; panel 100,00%; boundary 1,6 m², 1,00×1,00 UV.
- (2694, -31, 3037), 314,9 m²; panel 100,00%; boundary 1,6 m², 1,00×1,00 UV.
- (-10065, -168, -16036), 179,6 m²; panel 100,00%; boundary 1,6 m², 1,00×1,00 UV.

**Layout:** basic `panel`; panel 100,00%. Solution `panel` / `planks_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_HABOUR_KASERN_CENTRE_02`, surface (4567, 814, 7625); daylight.

![NW_HARBOUR_WOODCRATE_01.TGA: play-place](nw_harbour_woodcrate_01.jpg)

### NW_HARBOUR_WOODCRATE_02.TGA

A whole facet of a wooden box of winded gray-ochre brown boards with a reinforcing frame. The protruding frame is worn out, the joints of the boards are dirtier; the direction of amplification is given by a separate face of the box.

**Location:** world 572,4 m²; vob 3 438,8 m²: `NW_HARBOUR_CRATEPILE_01.3DS` ×132, `NW_HARBOUR_CRATE_01.3DS` ×105, `NW_HARBOUR_CRATEBROKEN_01.3DS` ×92, `NW_MISC_CAVE_BOARDING_01.3DS` ×12, `AW_CRATE_01.3DS` ×1.

**Places:**

- (58885, 7164, 23893), 232,4 m²; panel 100,00%; boundary 25,6 m², 0,89×1,19 UV.
- (-9882, -526, -14299), 157,0 m²; panel 100,00%; boundary 1,0 m², 1,00×1,00 UV.
- (2741, -49, 3045), 152,7 m²; panel 100,00%; boundary 1,0 m², 1,00×1,00 UV.

**Layout:** basic `panel`; tiled 1,52%, panel 93,50%, strip 4,98%. Solution `panel` / `planks_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_HABOUR_KASERN_CENTRE_02`, surface (4555, 814, 7538); daylight.

![NW_HARBOUR_WOODCRATE_02.TGA: play-place](nw_harbour_woodcrate_02.jpg)

### NW_CITY_ROOF_01.TGA

The slope of the city roof of overlapping wooden shingles gray-brown with an olive hue. The floors are darker, the open edges are weathered and lighter; each row overlaps the next one down the ray.

**Location:** worldwide 3 936,0 m².

**Places:**

- (1638, 372, 1143), 414,7 m²; tiled 16,16%, panel 83,84%; boundary 93,9 m², 0,95×1,01 UV.
- (1624, 485, -3190), 341,3 m²; tiled 76,36%, panel 23,64%; boundary 51,2 m², 0,76×1,02 UV.
- (7677, 1023, -3033), 304,5 m²; tiled 68,17%, panel 31,83%; boundary 64,9 m², 1,15×1,02 UV.

**Layout:** basic `tiled`; tiled 73,45%, panel 26,55%. Solution `include` / `roof_shingle`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_PATH_HABOUR_15`, surface (1366, 351, 1706); daylight.

![NW_CITY_ROOF_01.TGA: play-place](nw_city_roof_01.jpg)

### NW_CITY_HAFEN_HOLZWAND_01.TGA

The wall of the port wooden building of vertical gray-brown boards with an olive tint. Facial surfaces fade, deep seams and wet bottom darker; fibers and boards are vertical.

**Location:** worldwide 3 370,0 m².

**Places:**

- (2657, 120, 2966), 611,1 m²; tiled 92,62%, panel 0,96%, strip 6,43%; boundary 86,3 m², 3,43×3,17 UV.
- (1723, 71, 885), 274,3 m²; tiled 73,03%, panel 26,97%; boundary 20,6 m², 1,22×0,93 UV.
- (2276, -22, -3045), 271,7 m²; tiled 87,33%, panel 12,67%; boundary 24,2 m², 3,22×0,83 UV.

**Layout:** basic `tiled`; tiled 73,41%, panel 19,39%, strip 7,20%. Solution `include` / `planks_wall`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_HABOUR_TAVERN01_07`, surface (1529, -41, -300); daylight.

![NW_CITY_HAFEN_HOLZWAND_01.TGA: play-place](nw_city_hafen_holzwand_01.jpg)

### NW_CITY_WALL_03.TGA

Half-timbered wall module of the shopping quarter: warm dirty cream filling between dark racks and beams. The middle is lighter, the dirt is stronger near the tree and below; top-beam and bottom-banding fixed.

**Location:** worldwide 3 159,0 m².

**Places:**

- (1996, 296, -3084), 435,4 m²; tiled 76,42%, panel 13,92%, strip 9,66%; boundary 20,5 m², 5,01×1,75 UV.
- (36905, 4302, -2336), 435,4 m²; tiled 76,42%, panel 13,92%, strip 9,66%; boundary 20,5 m², 5,01×1,75 UV.
- (7764, 758, -2643), 301,7 m²; tiled 60,74%, panel 2,86%, strip 36,40%; boundary 26,9 m², 3,00×1,00 UV.

**Layout:** basic `tiled`; tiled 62,22%, panel 23,58%, strip 14,20%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 5,42×1,70 UV; by area 4,60 unit module. One unit UV ≈2,00×2,06 m, proportion U:V ≈0,97:1; scale 1.
**Frame:** `NW_CITY_HOTEL_UPTSAIRS_05`, surface (9137, 950, 3745); daylight.

![NW_CITY_WALL_03.TGA: play-place](nw_city_wall_03.jpg)

### NW_CITY_BODENDIELEN_02.TGA

Dark reddish-brown boardwalk of the living room. The worn surfaces of the boards are separated by dark seams, traces of walking appear on the protruding tree; fiber direction coincides with the length of the boards.

**Location:** worldwide 2 968,0 m².

**Places:**

- (75726, 3566, -12160), 434,9 m²; tiled 96,86%, strip 3,14%; boundary 145,8 m², 1,31×6,89 UV.
- (75188, 3648, -9815), 401,6 m²; tiled 100,00%; boundary 78,7 m², 1,36×2,80 UV.
- (3728, 750, 5916), 299,1 m²; tiled 100,00%; boundary 134,8 m², 1,88×4,54 UV.

**Layout:** basic `tiled`; tiled 97,23%, panel 1,93%, strip 0,84%. Solution `include` / `planks_floor`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_BARRACK01_03`, surface (5138, 750, 9061); daylight.

![NW_CITY_BODENDIELEN_02.TGA: play-place](nw_city_bodendielen_02.jpg)

### NW_CITY_PFLASTERSTEIN_01.TGA

Urban paving of small uneven treated gray-brown stones with an olive tint. The top of the stones is erased, dirt and moss remain in the seams; direction.

**Location:** worldwide 2 732,1 m².

**Places:**

- (12281, 900, -3220), 348,3 m²; tiled 91,70%, panel 8,30%; boundary 189,6 m², 0,31×0,45 UV.
- (16086, 900, -3704), 324,9 m²; tiled 83,05%, panel 16,95%; boundary 80,5 m², 1,62×1,69 UV.
- (12285, 905, 1893), 322,9 m²; tiled 84,22%, panel 15,78%; boundary 38,9 m², 2,20×1,94 UV.

**Layout:** basic `tiled`; tiled 85,22%, panel 14,78%. Solution `include` / `cobble`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_SMALLTALK_02`, surface (11950, 900, -2848); daylight.

![NW_CITY_PFLASTERSTEIN_01.TGA: play-place](nw_city_pflasterstein_01.jpg)

### NW_HARBOUR_WOOD_IRON_01.TGA

Module reinforced wooden construction: dark olive-brown boards or bars are tightened with dull iron stripes. Open wood is rubbed, metal is darker; straps cross the longitudinal fibers of the tree.

**Location:** worldwide 2 143,0 m²; vob 485,8 m²: `NW_HARBOUR_CANON_01.3DS` ×17, `NW_HARBOUR_FISHINGNET_01.3DS` ×7, `NW_HARBOUR_ANCHOR_01.3DS` ×5.

**Places:**

- (-8506, 169, -12798), 357,0 m²; tiled 1,41%, panel 23,01%, strip 75,58%; boundary 31,3 m², 1,06×1,00 UV.
- (-1057, 169, -2965), 355,8 m²; tiled 0,32%, panel 17,58%, strip 82,11%; boundary 25,9 m², 1,06×1,00 UV.
- (-8532, 195, -19153), 342,4 m²; panel 21,41%, strip 78,59%; boundary 31,3 m², 1,06×1,00 UV.

**Layout:** basic `strip`; tiled 7,88%, panel 13,19%, strip 78,93%. Solution `module` / `bound_timber_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 1,21×3,37 UV; by area 3,22 unit module. One unit UV ≈5,20×3,00 m, proportion U:V ≈1,73:1; scale 1.
**Frame:** `NW_CITY_SMITH_01_03`, surface (4990, 510, -746); daylight.

![NW_HARBOUR_WOOD_IRON_01.TGA: play-place](nw_harbour_wood_iron_01.jpg)

### NW_CITY_INSIDEWALL_12.TGA

Boardboard paneling inside the house, mainly ceiling: dark boards between wooden bandages, dirtier at joints. The axes of the boards and frame are fixed relative to each section.

**Location:** worldwide 2 265,1 m².

**Places:**

- (15109, 1689, -343), 541,6 m²; tiled 93,13%, panel 5,13%, strip 1,74%; boundary 109,6 m², 4,15×3,11 UV.
- (14377, 1509, -3907), 488,4 m²; tiled 97,25%, panel 2,75%; boundary 122,2 m², 3,10×2,16 UV.
- (12165, 1475, -4694), 357,8 m²; tiled 91,30%, panel 7,13%, strip 1,57%; boundary 75,2 m², 3,60×3,68 UV.

**Layout:** basic `tiled`; tiled 88,95%, panel 8,75%, strip 2,30%. Solution `module` / `framed_boards_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 4,15×3,11 UV; by area 8,81 unit module. One unit UV ≈3,53×3,53 m, proportion U:V ≈1,00:1; scale 1.
Despite the WALL in the name, the 95,01% area faces down: it is predominantly a ceiling covering; vertical 4,68%. Directions refer to the panel itself, not the world top.
**Frame:** `NW_CITYHALL_PRIVATE_01`, surface (15713, 1500, -140); daylight.

![NW_CITY_INSIDEWALL_12.TGA: play-place](nw_city_insidewall_12.jpg)

### NW_CITY_WOOD_01.TGA

Coarse wood of floors and wooden structures; in the frame - the floor of the gun pantry. Gray-brown fibers go along the details, ledges are rubbed, cracks are darker.

**Location:** worldwide 1 051,2 m²; vob 1 093,2 m²: `NW_NATURE_FENCE_01.3DS` ×167, `NW_MISC_WINDMILL_ROTOR_01.3DS` ×3, `NW_CITY_SHIP_01.3DS` ×2.

**Places:**

- (10779, 272, 6070), 128,0 m²; tiled 33,86%, panel 63,41%, strip 2,73%; boundary 19,2 m², 1,00×3,13 UV.
- (7962, 273, -6803), 82,6 m²; panel 96,47%, strip 3,53%; boundary 6,0 m², 1,00×1,00 UV.
- (-1694, 4518, 16340), 60,6 m²; strip 100,00%; boundary 1,4 m², 1,02×0,45 UV.

**Layout:** basic `panel`; tiled 7,72%, panel 50,63%, strip 41,64%. Solution `panel` / `planks_panel`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_CITY_MERCHANT_PATH_37`, surface (10971, 270, 5251); daylight.

![NW_CITY_WOOD_01.TGA: play-place](nw_city_wood_01.jpg)

### NW_CITY_DUNGEONWALL_05.TGA

A load-bearing wall of uneven treated stone blocks in an old solution. Dark gray-brown surfaces have worn edges and wet deep seams; the rows of masonry are arranged horizontally.

**Location:** worldwide 2 120,5 m².

**Places:**

- (48104, 3639, 21791), 434,2 m²; tiled 98,17%, strip 1,83%; boundary 4,6 m², 1,85×0,52 UV.
- (49721, 3638, 22003), 335,8 m²; tiled 97,45%, strip 2,55%; boundary 2,9 m², 1,25×0,52 UV.
- (46388, 3640, 20857), 311,5 m²; tiled 100,00%; boundary 3,7 m², 1,25×0,52 UV.

**Layout:** basic `tiled`; tiled 98,82%, strip 1,18%. Solution `include` / `masonry_dressed`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_KANAL_23`, surface (8056, -472, 3134); daylight.

![NW_CITY_DUNGEONWALL_05.TGA: play-place](nw_city_dungeonwall_05.jpg)

### NW_CITY_FACHWERKBASEMENT_EMPTY_01.TGA

Module of the lower floor of the half-timbered house: gray stonework under a wooden beam and a heavier base from below. The base is darker and greener from dampness, under the upper beam is dirtier.

**Location:** worldwide 2 034,6 m².

**Places:**

- (11590, 1081, -1296), 250,7 m²; tiled 11,63%, panel 84,12%, strip 4,25%; boundary 15,5 m², 1,38×0,88 UV.
- (8190, 401, 3177), 170,5 m²; tiled 66,30%, panel 33,70%; boundary 22,4 m², 3,00×0,83 UV.
- (7776, 393, -2805), 164,1 m²; tiled 87,71%, panel 12,29%; boundary 24,3 m², 3,00×0,83 UV.

**Layout:** basic `panel`; tiled 43,19%, panel 54,07%, strip 2,74%. Solution `module` / `framed_masonry_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,85×0,88 UV; by area 1,62 unit module. One unit UV ≈4,00×4,00 m, proportion U:V ≈1,00:1; scale 1.
**Frame:** `NW_CITY_UPTOWN_JUDGE_02_B`, surface (16806, 1167, -1710); daylight.

![NW_CITY_FACHWERKBASEMENT_EMPTY_01.TGA: play-place](nw_city_fachwerkbasement_empty_01.jpg)

### NW_CITY_RICH_WALL_01.TGA

Full-size module of the half-timbered house of the upper quarter: cold light filling between dark racks and beams. The tree is dirtier, the middle of the plaster is lighter; top-beam and bottom-banding fixed.

**Location:** worldwide 2 025,4 m².

**Places:**

- (75105, 3816, -9804), 441,9 m²; tiled 44,12%, panel 31,15%, strip 24,73%; boundary 40,5 m², 3,99×0,94 UV.
- (75365, 3817, -12914), 441,2 m²; tiled 44,82%, panel 29,82%, strip 25,36%; boundary 39,2 m², 6,01×0,97 UV.
- (76345, 3765, -10586), 167,3 m²; tiled 26,94%, panel 44,37%, strip 28,70%; boundary 48,0 m², 5,04×0,94 UV.

**Layout:** basic `panel`; tiled 32,77%, panel 53,70%, strip 13,53%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 2,02×0,81 UV; by area 0,94 unit module. One unit UV ≈3,71×3,70 m, proportion U:V ≈1,00:1; scale 1.
**Frame:** `NW_CITY_LEOMAR_READ`, surface (14116, 1600, -2995); daylight.

![NW_CITY_RICH_WALL_01.TGA: play-place](nw_city_rich_wall_01.jpg)

### NW_CITY_INSIDEWALL_13.TGA

Internal half-timbered module: warm cream lime filling between brown racks and upper and lower beams. The middle is lighter, the dirt is increased by the tree; top beam and bottom fixed.

**Location:** worldwide 1 850,3 m².

**Places:**

- (15068, 1725, -320), 415,3 m²; tiled 48,22%, panel 51,78%; boundary 38,0 m², 3,45×1,01 UV.
- (13305, 1465, -4201), 350,7 m²; tiled 86,03%, panel 13,97%; boundary 51,4 m², 3,05×0,96 UV.
- (16823, 1415, -2364), 203,0 m²; tiled 49,42%, panel 25,41%, strip 25,17%; boundary 51,1 m², 3,88×1,00 UV.

**Layout:** basic `tiled`; tiled 64,67%, panel 29,42%, strip 5,91%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 3,92×1,00 UV; by area 3,92 unit module. One unit UV ≈3,73×3,50 m, proportion U:V ≈1,07:1; scale 1.
**Frame:** `NW_CITY_REICH02_BED_01`, surface (10270, 1417, -2355); daylight.

![NW_CITY_INSIDEWALL_13.TGA: play-place](nw_city_insidewall_13.jpg)

### NW_CITY_DIRTYGROUND_02.TGA

The turbanted courtyard between the buildings: muted brown earth, rare olive grass and small debris. Passages are trampled, garbage accumulates at calm edges; no-high.

**Location:** worldwide 1 829,5 m².

**Places:**

- (4435, 40, -1557), 167,2 m²; tiled 84,82%, panel 15,18%; boundary 17,0 m², 1,34×0,99 UV.
- (-540, -185, -5786), 144,5 m²; tiled 89,12%, panel 10,88%; boundary 52,0 m², 2,11×1,73 UV.
- (5762, 257, -3221), 143,9 m²; tiled 89,63%, panel 10,37%; boundary 48,9 m², 1,47×1,74 UV.

**Layout:** basic `tiled`; tiled 73,76%, panel 25,73%, strip 0,51%. Solution `include` / `mud`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Limitation of the photo:** The frame is limited to deep shadow: the shape of the site is visible, the color and fine texture are poorly read.
**Frame:** `NW_CITY_HABOUR_KASERN_MAIN_ENTRY`, surface (4045, 750, 6948); daylight.

![NW_CITY_DIRTYGROUND_02.TGA: play-place](nw_city_dirtyground_02.jpg)

### NW_CITY_INSIDEWALL_11.TGA

Module of the inner wall: light warm masonry between dark wooden racks, upper beam and lower dressing. The dirt remains in the seams and at the tree; top and bottom.

**Location:** worldwide 1 748,8 m²; vob 66,1 m²: `NW_CITY_HIDDENDOOR_01.3DS` ×4.

**Places:**

- (14429, 1103, -3984), 318,0 m²; tiled 94,32%, panel 5,68%; boundary 51,4 m², 3,08×1,00 UV.
- (14943, 1303, -480), 311,6 m²; tiled 75,58%, panel 24,42%; boundary 50,4 m², 2,39×1,00 UV.
- (11954, 1076, -4675), 266,3 m²; tiled 21,95%, panel 78,05%; boundary 32,7 m², 2,49×0,99 UV.

**Layout:** basic `tiled`; tiled 63,70%, panel 36,30%. Solution `module` / `framed_masonry_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 2,32×0,97 UV; by area 2,26 unit module. One unit UV ≈4,11×4,11 m, proportion U:V ≈1,00:1; scale 1.
**Frame:** `NW_CITY_UPTOWN_HUT_03_02`, surface (15238, 1033, -3648); daylight.

![NW_CITY_INSIDEWALL_11.TGA: play-place](nw_city_insidewall_11.jpg)

### NW_CITY_DUNGEONFLOOR_02.TGA

Stone floor of large uneven slabs of gray-brown color with an olive tint. Surfaces are erased by walking, deep seams are darker and wetter; fixed top and bottom.

**Location:** worldwide 1 720,4 m².

**Places:**

- (6869, -639, 1952), 199,7 m²; tiled 90,32%, strip 9,68%; boundary 33,5 m², 2,00×2,00 UV.
- (2317, -639, 6140), 194,0 m²; tiled 83,32%, panel 13,52%, strip 3,15%; boundary 33,5 m², 2,11×2,11 UV.
- (5820, -639, 4339), 189,5 m²; tiled 83,73%, panel 13,04%, strip 3,23%; boundary 33,5 m², 2,11×2,11 UV.

**Layout:** basic `tiled`; tiled 73,47%, panel 21,06%, strip 5,47%. Solution `include` / `flagstone`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_KANAL_ROOM_04_03`, surface (9364, -639, 2193); daylight.

![NW_CITY_DUNGEONFLOOR_02.TGA: play-place](nw_city_dungeonfloor_02.jpg)

### NW_CITY_HAFEN_HOLZWAND_02.TGA

Wooden wall module with small opening and shutters among vertical gray-brown boards. The opening has noticeable wear, cracks and the area under the window sill is darker; window position fixed.

**Location:** worldwide 1 454,2 m².

**Places:**

- (2316, -46, 424), 185,9 m²; tiled 11,43%, panel 49,81%, strip 38,76%; boundary 18,2 m², 2,58×0,49 UV.
- (4115, 41, -3959), 117,1 m²; tiled 17,85%, panel 78,91%, strip 3,24%; boundary 7,5 m², 2,28×0,73 UV.
- (2746, 7, 2044), 111,1 m²; tiled 44,80%, panel 55,20%; boundary 13,8 m², 1,08×0,92 UV.

**Layout:** basic `panel`; tiled 37,35%, panel 56,05%, strip 6,60%. Solution `module` / `window_wall_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 2,58×0,49 UV; by area 1,23 unit module. One unit UV ≈3,64×4,09 m, proportion U:V ≈0,89:1; scale 1.
**Frame:** `NW_CITY_PATH_HABOUR_13_B`, surface (2335, -59, 1154); daylight.

![NW_CITY_HAFEN_HOLZWAND_02.TGA: play-place](nw_city_hafen_holzwand_02.jpg)

### NW_CITY_ROPE_01.TGA

The surface of a rough twisted rope in the port rigging, ochre brown in color. The outer fibers are worn out, the depressions between them are darker; torsion and fibers must follow the length of the rope.

**Location:** worldwide 1 276,9 m²; vob 101,0 m²: `NW_HARBOUR_ROPE_01.3DS` ×47, `NW_MISC_BIG_TENT_430P.3DS` ×7, `NW_HARBOUR_SMALL_BOAT_01.3DS` ×7, `NW_HARBOUR_FISHINGNET_01.3DS` ×7, `NW_HARBOUR_SMALL_BOAT_03.3DS` ×5.

**Places:**

- (-10130, 3049, -16264), 112,7 m²; strip 100,00%; boundary 11,1 m², 1,00×6,39 UV.
- (-9890, 1498, -11258), 112,5 m²; strip 100,00%; boundary 6,1 m², 1,00×6,39 UV.
- (-9977, 4686, -13549), 105,5 m²; strip 100,00%; boundary 11,6 m², 1,00×6,39 UV.

**Layout:** basic `strip`; panel 0,49%, strip 99,51%. Solution `strip` / `rope_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `SHIP_DECK_23`, surface (-10152, 2739, -16744); daylight.

![NW_CITY_ROPE_01.TGA: play-place](nw_city_rope_01.jpg)

### NW_CITY_RICH_WINDOW_01.TGA

Module of the window section of the house of the upper quarter: a doorway in a dark wooden frame, a window sill above the light filling of the wall. The frame and window sill are dirtier, the shutter is worn; window is vertical.

**Location:** worldwide 1 356,4 m².

**Places:**

- (13064, 1585, -4074), 123,1 m²; tiled 3,44%, panel 96,56%; boundary 12,7 m², 1,00×1,00 UV.
- (11153, 1567, 2801), 113,2 m²; tiled 7,45%, panel 92,55%; boundary 6,3 m², 1,00×1,00 UV.
- (11210, 1554, -1828), 105,0 m²; tiled 4,03%, panel 95,97%; boundary 7,1 m², 1,00×1,00 UV.

**Layout:** basic `panel`; tiled 2,49%, panel 97,51%. Solution `module` / `window_wall_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,00×1,00 UV; by area 2,00 unit module. One unit UV ≈2,38×3,00 m, proportion U:V ≈0,79:1; scale 1.
Here are two adjacent mirror modules, one copy of UV each: U on the wall goes 0→1→0. Size each about 2,375×3 m;  1×1 UV does not mean one copy per wall.
**Frame:** `NW_CITY_CORNELIUS`, surface (14647, 1700, 222); daylight.

![NW_CITY_RICH_WINDOW_01.TGA: play-place](nw_city_rich_window_01.jpg)

### NW_HARBOUR_STAIRS_01.TGA

Module of stone staircase embankment: gray-brown steps over darker vertical steps. The edges of the steps are lighter from walking, under the ledges are wetter and dirtier; each protrusion is above the protrusion.

**Location:** worldwide 1 260,9 m².

**Places:**

- (67680, 4558, -21816), 159,9 m²; panel 32,75%, strip 67,25%; boundary 2,1 m², 1,00×0,53 UV.
- (75835, 5824, 29416), 139,8 m²; strip 100,00%; boundary 139,8 m², 1,00×9,99 UV.
- (73262, 5824, 28227), 139,0 m²; strip 100,00%; boundary 139,0 m², 1,00×9,99 UV.

**Layout:** basic `strip`; tiled 20,34%, panel 24,29%, strip 55,37%. Solution `module` / `stair_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 1,50×2,00 UV; by area 2,99 unit module. One unit UV ≈3,40×2,56 m, proportion U:V ≈1,33:1; scale 1.
**Frame:** `NW_CITY_UPTOWN_PATH_01`, surface (8619, 483, -4749); daylight.

![NW_HARBOUR_STAIRS_01.TGA: play-place](nw_harbour_stairs_01.jpg)

### NW_CITY_WOODBEAM_03.TGA

Module of wooden beam of dark reddish-brown color with transverse iron bandages. Protruding fibers are erased, cracks and adjoining to the metal darker; fibers continue along the beam.

**Location:** worldwide 1 068,9 m²; vob 28,2 m²: `NW_SHIP_STAIRS_AND_MASTS_01.3DS` ×1, `EVT_GATEROOM_WHEEL_02.3DS` ×1.

**Places:**

- (-10033, 2601, -15226), 409,7 m²; tiled 13,36%, panel 9,86%, strip 76,79%; boundary 20,2 m², 0,95×0,82 UV.
- (-9934, 2765, -12334), 286,4 m²; tiled 19,11%, panel 14,10%, strip 66,79%; boundary 20,2 m², 0,95×0,82 UV.
- (-10126, 1899, -17053), 166,6 m²; strip 100,00%; boundary 12,3 m², 0,27×7,99 UV.

**Layout:** basic `strip`; tiled 9,98%, panel 7,36%, strip 82,66%. Solution `module` / `bound_timber_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 0,28×7,99 UV; by area 2,20 unit module. One unit UV ≈1,38×7,46 m, proportion U:V ≈0,18:1; scale 1.
**Frame:** `SHIP_DECK_16`, surface (-10074, 1880, -15199); daylight.

![NW_CITY_WOODBEAM_03.TGA: play-place](nw_city_woodbeam_03.jpg)

### NW_HARBOUR_FISHINGNET_01.TGA

Open fishing net of rough knotted ropes of gray-ochre brown. Nodes are worn out, the deepening of the fibers is darker; the net must follow a suspended or stretched shape of tackle.

**Location:** vob 1 077,2 m²: `NW_HARBOUR_FISHINGNETBIG.3DS` ×53, `NW_HARBOUR_FISHINGNETSMALL.3DS` ×19.

**Places:**

- (-10041, 114, -12716), 124,7 m²; tiled 91,28%, panel 3,99%, strip 4,73%; boundary 0,8 m², 1,34×1,62 UV.
- (37260, 4048, -2190), 96,6 m²; tiled 94,39%, panel 3,86%, strip 1,75%; boundary 0,8 m², 1,34×1,62 UV.
- (-13556, -211, -8841), 71,3 m²; tiled 91,28%, panel 3,99%, strip 4,73%; boundary 0,8 m², 1,34×1,62 UV.

**Layout:** basic `tiled`; tiled 91,90%, panel 3,95%, strip 4,15%. Solution `exclude`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `SHIP_IN_09`, surface (-10215, 579, -18671); daylight.

![NW_HARBOUR_FISHINGNET_01.TGA: play-place](nw_harbour_fishingnet_01.jpg)

### NW_CITY_HAFENRANDSTEIN_01.TGA

Stone curb on the edge of the promenade of gray-ochre blocks. Open faces chipped and rubbed, in the joints remains dirt; stones are repeated in a strip along the edge of the paving.

**Location:** worldwide 1 053,7 m².

**Places:**

- (-1487, -208, 3420), 94,9 m²; tiled 1,59%, panel 39,22%, strip 59,18%; boundary 8,6 m², 1,77×0,81 UV.
- (-1111, -207, -1876), 84,7 m²; panel 24,94%, strip 75,06%; boundary 9,4 m², 0,73×1,04 UV.
- (-7215, -195, -5024), 81,7 m²; panel 100,00%; boundary 31,4 m², 1,05×0,98 UV.

**Layout:** basic `strip`; tiled 0,29%, panel 37,07%, strip 62,64%. Solution `strip` / `stone_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_CITY_WAY_TO_SHIP_05`, surface (-6553, -204, -4599); daylight.

![NW_CITY_HAFENRANDSTEIN_01.TGA: play-place](nw_city_hafenrandstein_01.jpg)

### NW_CITY_DIRTYGROUND_WEG_03.TGA

Dark dirt path with olive vegetation on the sides. The middle is rammed, the edges preserve grass and debris; these lanes go along the direction of travel.

**Location:** world 987,5 m².

**Places:**

- (5053, -185, 357), 176,7 m²; tiled 89,48%, panel 10,52%; boundary 28,2 m², 0,68×2,08 UV.
- (3736, -187, 2814), 123,0 m²; tiled 79,77%, strip 20,23%; boundary 46,7 m², 1,03×1,42 UV.
- (2696, -188, 768), 118,8 m²; tiled 69,58%, panel 30,42%; boundary 36,6 m², 1,37×1,25 UV.

**Layout:** basic `tiled`; tiled 77,12%, panel 19,04%, strip 3,84%. Solution `module` / `path_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 1,40×1,64 UV; by area 1,07 unit module. One unit UV ≈5,93×6,66 m, proportion U:V ≈0,89:1; scale 1.
**Frame:** `NW_CITY_PATH_HABOUR_16`, surface (3706, -187, 2396); daylight.

![NW_CITY_DIRTYGROUND_WEG_03.TGA: play-place](nw_city_dirtyground_weg_03.jpg)

### NW_CITY_GITTERZAUN_01.TGA

Section of dark iron fence with thin vertical bars and open gaps. Connections are darker, open surfaces are winded; the top of the section and the vertical position of the bars are specified by the design.

**Location:** world 957,9 m².

**Places:**

- (15335, 1153, -2104), 134,1 m²; tiled 100,00%; boundary 26,0 m², 2,00×1,00 UV.
- (73138, 3365, -6159), 128,0 m²; strip 100,00%; boundary 26,5 m², 5,18×0,78 UV.
- (13413, 1152, 1950), 119,5 m²; tiled 46,01%, panel 53,99%; boundary 27,5 m², 2,00×1,00 UV.

**Layout:** basic `tiled`; tiled 51,21%, panel 6,74%, strip 42,05%. Solution `exclude`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_TRAIN_02`, surface (12739, 1203, 307); daylight.

![NW_CITY_GITTERZAUN_01.TGA: play-place](nw_city_gitterzaun_01.jpg)

### NW_CITY_BODENDIELEN_DRECK_01.TGA

Trampled wooden floor with gray-brown and muted olive tones. The small stained dirt lies on the boards and in the seams; fibers point along the boards.

**Location:** world 835,7 m².

**Places:**

- (-6861, -1863, -8668), 393,3 m²; tiled 100,00%; boundary 313,6 m², 1027,62×0,00 UV.
- (1268, -188, 966), 61,9 m²; tiled 67,03%, panel 32,97%; boundary 32,6 m², 1,31×1,03 UV.
- (3050, -139, -5463), 57,3 m²; tiled 9,78%, panel 90,22%; boundary 19,8 m², 1,00×0,91 UV.

**Layout:** basic `tiled`; tiled 66,93%, panel 33,07%. Solution `include` / `planks_floor`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_HABOUR_HUT_01_IN`, surface (1591, -190, 346); daylight.

![NW_CITY_BODENDIELEN_DRECK_01.TGA: play-place](nw_city_bodendielen_dreck_01.jpg)

### NW_CITY_PFLASTERSTEIN_BORDER_01.TGA

Urban paving boundary module: narrow edging series separates fields of small gray-brown stones. The top is erased, in the seams and at the border there are mud and moss; edging boundary.

**Location:** world 833,1 m².

**Places:**

- (5323, 750, 7438), 171,0 m²; tiled 65,81%, panel 34,19%; boundary 63,0 m², 1,00×1,75 UV.
- (5720, 695, 5306), 161,5 m²; tiled 73,99%, panel 26,01%; boundary 63,0 m², 1,00×1,97 UV.
- (15393, 900, -2433), 92,1 m²; tiled 51,41%, panel 48,59%; boundary 47,3 m², 0,94×2,55 UV.

**Layout:** basic `panel`; tiled 49,63%, panel 50,37%. Solution `module` / `pavement_border_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 1,00×1,88 UV; by area 1,38 unit module. One unit UV ≈6,00×6,00 m, proportion U:V ≈1,00:1; scale 1.
**Frame:** `NW_CITY_HABOUR_KASERN_CENTRE_04`, surface (4794, 750, 6740); daylight.

![NW_CITY_PFLASTERSTEIN_BORDER_01.TGA: play-place](nw_city_pflasterstein_border_01.jpg)

### NW_CITY_IVY_BORDER_01.TGA

Vegetation edge on the wall: muted green and olive leaves gradually form an open outline. The color of the leaves ages unevenly; the completed and free sides differ.

**Location:** world 700,8 m².

**Places:**

- (14492, 1290, 2550), 117,2 m²; panel 100,00%; boundary 24,5 m², 1,10×1,00 UV.
- (10553, 856, 343), 107,6 m²; tiled 11,48%, panel 74,33%, strip 14,19%; boundary 14,7 m², 0,67×1,05 UV.
- (9582, 1120, -4255), 94,1 m²; tiled 7,45%, panel 91,88%, strip 0,67%; boundary 5,9 m², 0,63×0,73 UV.

**Layout:** basic `panel`; tiled 10,18%, panel 86,43%, strip 3,38%. Solution `panel` / `foliage_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_CITYHALL_04_B`, surface (14068, 1084, 2942); daylight.

![NW_CITY_IVY_BORDER_01.TGA: play-place](nw_city_ivy_border_01.jpg)

### NW_HARBOUR_BLACKIRON_01.TGA

Open surface of port iron fittings of dark gray, brown and olive tones. Uneven corrosion covers metal, deep places darker; fixed top and bottom of the material does not have.

**Location:** world 496,2 m²; vob 156,9 m²: `NW_HARBOUR_IRONROPEHOLDER_01.3DS` ×20, `NW_HARBOUR_CANONBALLS_01.3DS` ×18, `NW_HARBOUR_RINGBIG_01.3DS` ×10, `NW_HARBOUR_CANONBALLS_02.3DS` ×6, `NW_HARBOUR_ANCHOR_01.3DS` ×5.

**Places:**

- (-8539, -14, -12707), 73,8 m²; tiled 47,20%, panel 50,69%, strip 2,12%; boundary 15,2 m², 1,00×1,00 UV.
- (-8520, -48, -19194), 65,7 m²; tiled 42,63%, panel 57,37%; boundary 15,2 m², 1,00×1,00 UV.
- (-1008, -6, -2883), 58,7 m²; tiled 45,55%, panel 54,45%; boundary 12,5 m², 1,00×1,00 UV.

**Layout:** basic `tiled`; tiled 64,06%, panel 25,03%, strip 10,91%. Solution `exclude`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_WAY_TO_SHIP_03`, surface (-2849, -201, -3989); daylight.

![NW_HARBOUR_BLACKIRON_01.TGA: play-place](nw_harbour_blackiron_01.jpg)

### NW_CITY_DIRTYGROUND_WEG_02.TGA

A plot of dirt path with a smooth trampled middle and grassy edges. Earth is gray-brown; edges with sulphur go along the path, and across the changing nature of wear.

**Location:** world 629,0 m².

**Places:**

- (3147, -142, -4404), 116,2 m²; tiled 56,29%, panel 43,71%; boundary 24,5 m², 0,83×1,46 UV.
- (2506, -163, -1758), 114,3 m²; tiled 82,20%, panel 17,80%; boundary 34,6 m², 1,00×1,52 UV.
- (963, -186, -4515), 89,5 m²; tiled 63,70%, panel 36,30%; boundary 29,5 m², 0,83×1,48 UV.

**Layout:** basic `tiled`; tiled 61,69%, panel 34,76%, strip 3,54%. Solution `module` / `path_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 1,00×1,52 UV; by area 1,30 unit module. One unit UV ≈5,34×5,00 m, proportion U:V ≈1,07:1; scale 1.
**Frame:** `NW_CITY_PATH_HABOUR_03`, surface (1758, -188, -1650); daylight.

![NW_CITY_DIRTYGROUND_WEG_02.TGA: play-place](nw_city_dirtyground_weg_02.jpg)

### NW_CITY_RICH_BLACKWOOD_01.TGA

Open dark wooden beam of the house of the upper quarter, from charcoal gray to brown. The protruding fibers are erased and lighter, the cracks are darker; fibers should go along the beam.

**Location:** world 413,6 m²; vob 150,9 m²: `NW_MISC_BOARDS_01C.3DS` ×7, `NW_MISC_BOARDS_01A.3DS` ×5, `NW_MISC_BOARDS_02C.3DS` ×3, `NW_MISC_BOARDS_02A.3DS` ×2.

**Places:**

- (51197, 4297, 19367), 59,1 m²; strip 100,00%; boundary 0,9 m², 0,60×1,00 UV.
- (13581, 1647, -3329), 39,7 m²; panel 61,52%, strip 38,48%; boundary 3,2 m², 1,00×3,33 UV.
- (14383, 1886, -1050), 38,7 m²; panel 69,07%, strip 30,93%; boundary 2,7 m², 1,00×3,33 UV.

**Layout:** basic `strip`; tiled 0,42%, panel 40,47%, strip 59,10%. Solution `strip` / `timber_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_CITY_CITYHALL_IN_03`, surface (15936, 1510, -764); daylight.

![NW_CITY_RICH_BLACKWOOD_01.TGA: play-place](nw_city_rich_blackwood_01.jpg)

### NW_CITY_WINDOW_03.TGA

Module of the shopping quarter window: a doorway in a dark wooden frame and dirty cream filling under the window sill. The mud remains at the shutter, window sill and frame; the window is always above the bottom floor.

**Location:** world 519,0 m².

**Places:**

- (3052, 1932, 6645), 110,9 m²; tiled 27,05%, panel 72,95%; boundary 30,0 m², 2,00×1,00 UV.
- (3422, 2011, 5792), 49,1 m²; panel 100,00%; boundary 15,0 m², 1,00×0,97 UV.
- (5072, 535, -589), 32,8 m²; tiled 71,96%, panel 28,04%; boundary 12,5 m², 2,04×0,97 UV.

**Layout:** basic `panel`; tiled 15,91%, panel 84,09%. Solution `module` / `window_wall_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 2,00×1,00 UV; by area 2,00 unit module. One unit UV ≈4,00×3,75 m, proportion U:V ≈1,07:1; scale 1.
**Frame:** `NW_CITY_ANDRE_01`, surface (2986, 2000, 6924); daylight.

![NW_CITY_WINDOW_03.TGA: play-place](nw_city_window_03.jpg)

### NW_CITY_RICH_WALL_HALF_01.TGA

Low module of the wall of the upper quarter: cold light filling in a dark wooden frame. The adjoining tree is darker, the middle is poorly worn; squirts and squirts give orientation.

**Location:** world 417,8 m².

**Places:**

- (10788, 1320, 2044), 67,2 m²; tiled 40,95%, panel 40,42%, strip 18,64%; boundary 12,5 m², 2,91×1,00 UV.
- (10922, 1319, -1739), 64,7 m²; tiled 33,30%, panel 22,30%, strip 44,40%; boundary 12,7 m², 2,91×1,00 UV.
- (16798, 1319, -2253), 50,7 m²; tiled 49,78%, panel 25,50%, strip 24,72%; boundary 12,5 m², 2,91×1,00 UV.

**Layout:** basic `tiled`; tiled 43,72%, panel 35,93%, strip 20,35%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 2,91×1,00 UV; by area 2,43 unit module. One unit UV ≈3,71×1,39 m, proportion U:V ≈2,66:1; scale 1.
**Frame:** `NW_CITY_SHOP_SALANDRIL_01`, surface (12590, 1296, 3781); daylight.

![NW_CITY_RICH_WALL_HALF_01.TGA: play-place](nw_city_rich_wall_half_01.jpg)

### NW_CITY_WOODBEAM_01.TGA

Construction beam module: dark gray-brown tree with transverse dull iron straps. Fibres are rubbed, cracks and places near the metal are dirtier; and the fibers go along the beam, the bandages go across.

**Location:** vob 401,8 m²: `NW_CITY_BEAMS_01.3DS` ×28, `NW_CITY_BEAM_01.3DS` ×7.

**Places:**

- (3866, 209, -3441), 65,2 m²; tiled 11,41%, panel 16,63%, strip 71,96%; boundary 2,1 m², 1,00×2,63 UV.
- (1144, 138, -5322), 64,3 m²; tiled 10,98%, panel 16,87%, strip 72,15%; boundary 2,1 m², 1,00×2,63 UV.
- (3401, 141, 1335), 64,3 m²; tiled 10,98%, panel 16,88%, strip 72,15%; boundary 2,1 m², 1,00×2,63 UV.

**Layout:** basic `strip`; tiled 10,37%, panel 15,11%, strip 74,51%. Solution `module` / `bound_timber_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 1,00×2,63 UV; by area 2,62 unit module. One unit UV ≈0,30×2,65 m, proportion U:V ≈0,11:1; scale 1.
**Frame:** `NW_CITY_HABOUR_HUT_07_IN`, surface (4421, 94, 506); daylight.

![NW_CITY_WOODBEAM_01.TGA: play-place](nw_city_woodbeam_01.jpg)

### NW_HARBOUR_FISHINGNET_04.TGA

Dense thin fishing net of dark gray-brown color with small open cells. Pollution is weak and uneven on the surface; interlacing follows two intersecting directions of threads.

**Location:** vob 401,6 m²: `NW_HARBOUR_FISHINGNET_01.3DS` ×7.

**Places:**

- (-2399, -258, -21810), 57,4 m²; tiled 75,95%, panel 24,05%; boundary 4,6 m², 0,94×0,98 UV.
- (-1379, 78, -3201), 57,4 m²; tiled 75,95%, panel 24,05%; boundary 4,6 m², 0,94×0,98 UV.
- (-8761, 15, -6346), 57,4 m²; tiled 75,95%, panel 24,05%; boundary 4,6 m², 0,94×0,98 UV.

**Layout:** basic `tiled`; tiled 75,95%, panel 24,05%. Solution `exclude`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_PIRATESCAMP_03`, surface (-2522, -194, 12252); daylight.

![NW_HARBOUR_FISHINGNET_04.TGA: play-place](nw_harbour_fishingnet_04.jpg)

### NW_HARBOUR_ROPEWALL_01.TGA

A tightly laid rope surface of parallel ochre-brown turns. External coarse fibers are erased and lighter, the grooves between turns are darker; rope-lines run along one axis.

**Location:** world 197,7 m²; vob 190,8 m²: `NW_HARBOUR_ROPE_01.3DS` ×47, `NW_HARBOUR_FISHINGNET_01.3DS` ×7, `NW_HARBOUR_IRONROPEHOLDER_WROPE_01.3DS` ×3.

**Places:**

- (-9964, 430, -12532), 62,8 m²; strip 100,00%; boundary 1,8 m², 1,55×0,27 UV.
- (-10031, 756, -17186), 25,8 m²; strip 100,00%; boundary 1,8 m², 1,55×0,27 UV.
- (-8916, 44, -15278), 20,3 m²; strip 100,00%; boundary 0,5 m², 1,55×0,27 UV.

**Layout:** basic `strip`; strip 100,00%. Solution `strip` / `rope_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `SHIP_IN_14`, surface (-10178, 1254, -19660); daylight.

![NW_HARBOUR_ROPEWALL_01.TGA: play-place](nw_harbour_ropewall_01.jpg)

### NW_CITY_BROKENSTONE_01.TGA

Rough stonework of earthen brown and gray-ochre tones, sometimes preserving the old solution. Surfaces are uneven, solution is lost, deep seams are darker; rows set horizontal direction.

**Location:** world 368,4 m²; vob 11,4 m²: `ADDON_DUNGEON_BROKENSTONE_03.3DS` ×29, `ADDON_DUNGEON_SHELF_03.3DS` ×1, `ADDON_DUNGEON_SHELF_01.3DS` ×1.

**Places:**

- (4816, 1625, 7270), 250,5 m²; tiled 100,00%; boundary 250,5 m², 0,00×0,00 UV.
- (5453, 340, 1139), 34,6 m²; tiled 46,40%, panel 11,19%, strip 42,41%; boundary 6,9 m², 2,57×0,60 UV.
- (4106, 290, -2109), 32,8 m²; tiled 50,25%, panel 49,75%; boundary 7,4 m², 0,74×2,38 UV.

**Layout:** basic `tiled`; tiled 90,26%, panel 5,88%, strip 3,86%. Solution `include` / `masonry_rubble`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_PATH_HABOUR_07`, surface (4000, 269, -1268); daylight.

![NW_CITY_BROKENSTONE_01.TGA: play-place](nw_city_brokenstone_01.jpg)

### NW_CITY_FACHWERKBASEMENT_WINDOW_01.TGA

Lower floor module: a small deep window in a warm gray masonry, a wooden beam on top and a basement below. The damp darkens the base, the dirt remains around the opening and beam.

**Location:** world 244,4 m².

**Places:**

- (7679, 332, 2211), 42,1 m²; tiled 100,00%; boundary 11,3 m², 1,40×1,00 UV.
- (8319, 401, -3269), 39,6 m²; tiled 80,11%, panel 19,89%; boundary 11,6 m², 1,53×1,02 UV.
- (8796, 399, 3803), 31,9 m²; tiled 100,00%; boundary 11,7 m², 1,68×1,04 UV.

**Layout:** basic `tiled`; tiled 79,76%, panel 20,24%. Solution `module` / `framed_masonry_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,00×0,88 UV; by area 0,87 unit module. One unit UV ≈4,00×4,00 m, proportion U:V ≈1,00:1; scale 1.
**Frame:** `NW_CITY_SALANDRIL`, surface (12898, 1083, 2987); daylight.

![NW_CITY_FACHWERKBASEMENT_WINDOW_01.TGA: play-place](nw_city_fachwerkbasement_window_01.jpg)

### NW_CITY_IVY_FULL_01.TGA

The solid cover of the climbing plant on the building: dense overlapping leaves of muted green and olive tones. Leaf ageing is uneven across the surface; no architectural top and bottom.

**Location:** world 235,4 m².

**Places:**

- (9679, 1111, -3915), 45,3 m²; panel 100,00%; boundary 7,3 m², 1,09×1,05 UV.
- (74677, 3444, -13752), 30,1 m²; tiled 28,55%, panel 71,45%; boundary 8,6 m², 1,03×1,27 UV.
- (74416, 3447, -10652), 29,5 m²; panel 100,00%; boundary 5,8 m², 1,03×1,25 UV.

**Layout:** basic `panel`; tiled 5,08%, panel 94,92%. Solution `panel` / `foliage_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_UPTOWN_PATH_03_C`, surface (9776, 1302, -4055); daylight.

![NW_CITY_IVY_FULL_01.TGA: play-place](nw_city_ivy_full_01.jpg)

### NW_CITY_HAFENKAI_BODEN_TRANS_01.TGA

Module of the border of port paving and land: open gray-brown stones gradually go into the ground. The earth is stitched in the seams from the ground side; the transition parties cannot be moved in places.

**Location:** world 228,5 m².

**Places:**

- (813, -189, -1466), 82,3 m²; tiled 66,64%, panel 33,36%; boundary 22,7 m², 0,95×1,41 UV.
- (977, -185, 2007), 68,5 m²; tiled 77,10%, strip 22,90%; boundary 42,3 m², 0,87×1,53 UV.
- (64620, 6232, 45021), 47,7 m²; tiled 80,71%, strip 19,29%; boundary 38,5 m², 0,82×2,17 UV.

**Layout:** basic `tiled`; tiled 77,11%, panel 12,01%, strip 10,88%. Solution `module` / `paving_transition_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 0,87×1,53 UV; by area 0,65 unit module. One unit UV ≈7,97×8,18 m, proportion U:V ≈0,97:1; scale 1.
**Frame:** `NW_CITY_HABOUR_KASERN_01`, surface (1006, -185, 2464); daylight.

![NW_CITY_HAFENKAI_BODEN_TRANS_01.TGA: play-place](nw_city_hafenkai_boden_trans_01.jpg)

### NW_HARBOUR_FISHINGNET_03.TGA

Thin dark grey-brown fishing net with thicker supporting ropes. In a small net, dust and dirt accumulate, the support rope is rubbed; it's a single axis in its direction.

**Location:** vob 201,9 m²: `NW_HARBOUR_FISHINGNET_01.3DS` ×7.

**Places:**

- (-2259, -310, -21805), 28,8 m²; tiled 100,00%; boundary 0,2 m², 0,16×0,43 UV.
- (-1506, 23, -3258), 28,8 m²; tiled 100,00%; boundary 0,2 m², 0,16×0,43 UV.
- (-8895, -40, -6309), 28,8 m²; tiled 100,00%; boundary 0,2 m², 0,16×0,43 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `exclude`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_PALCAMP_02`, surface (-1468, 160, -3477); daylight.

![NW_HARBOUR_FISHINGNET_03.TGA: play-place](nw_harbour_fishingnet_03.jpg)

### NW_CITY_HAFEN_GIEBEL_01.TGA

Sheathing of the pediment of the port building from coarse horizontal boards of gray-brown color with an olive tint. Open edges are brightened, the crevices under the covers are darker; boards overlap the bottom rows.

**Location:** world 201,3 m².

**Places:**

- (3074, 202, 76), 36,0 m²; tiled 100,00%; boundary 7,5 m², 2,28×0,73 UV.
- (-608, 2813, 16638), 23,7 m²; tiled 69,24%, strip 30,76%; boundary 7,3 m², 2,63×0,54 UV.
- (65037, 4246, -25707), 23,7 m²; tiled 69,24%, strip 30,76%; boundary 7,3 m², 2,63×0,54 UV.

**Layout:** basic `tiled`; tiled 88,66%, strip 11,34%. Solution `include` / `planks_wall`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_HABOUR_KASERN_02`, surface (1271, 165, 2836); daylight.

![NW_CITY_HAFEN_GIEBEL_01.TGA: play-place](nw_city_hafen_giebel_01.jpg)

### NW_HARBOUR_CANON_01.TGA

A single metal trunk wrapper with transverse reinforcing belts; it's also used by lights. Dark metal corrodes, belts are dirtier. Continuous sweep, not an atlas of different details.

**Location:** world 96,3 m²; vob 94,8 m²: `NW_CITY_CANDLE_01.3DS` ×157, `NW_HARBOUR_CANON_01.3DS` ×17, `NW_MISC_DUMPTRUCK_01.3DS` ×2, `EVT_GATEROOM_WHEEL_02.3DS` ×1.

**Places:**

- (-1639, 4433, 16327), 31,0 m²; tiled 100,00%; boundary 0,8 m², 0,35×0,20 UV.
- (-10861, -355, -15087), 30,6 m²; tiled 100,00%; boundary 0,1 m², 0,20×0,37 UV.
- (-8935, -98, -14215), 23,6 m²; tiled 100,00%; boundary 0,1 m², 0,20×0,37 UV.

**Layout:** basic `tiled`; tiled 96,19%, strip 3,81%. Solution `module` / `banded_metal_tile`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Module on a typical edge:** coverage 0,20×0,37 UV; by area 0,07 unit module. One unit UV ≈0,72×1,26 m, proportion U:V ≈0,57:1; scale 1.
In the whole barrel of the gun U circumvents the circle twice, V passes along the barrel: coverage is about 2,00×0,96 UV. The rings and sections of the trunk belong to one continuous shell; the small edges of a curved surface do not make it an atlas.
**Frame:** `NW_CITY_PALCAMP_11`, surface (-5634, 237, -5324); daylight.

![NW_HARBOUR_CANON_01.TGA: play-place](nw_harbour_canon_01.jpg)

### NW_CITY_DUNGEONFLOOR_03.TGA

Stone surface of the screw passage inside the tower of Xardas: uneven brown-gray slabs, dark joints and erased ledges. The rise is geometry; the material itself has no top or bottom.

**Location:** world 185,9 m².

**Places:**

- (31009, 5075, -14448), 185,9 m²; tiled 100,00%; boundary 2,6 m², 0,91×0,67 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `include` / `flagstone`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Frame:** `NW_XARDAS_TOWER_IN1_11_C`, surface (30730, 5124, -14675); daylight.

![NW_CITY_DUNGEONFLOOR_03.TGA: play-place](nw_city_dungeonfloor_03.jpg)

### NW_HARBOUR_WOODENGATE_01.TGA

Horizontal lattice of deck hatch: dark bars with riveted fasteners and open spaces. Rubbed protruding ribs, joints darker; no architectural top and bottom.

**Location:** world 159,4 m².

**Places:**

- (-9988, -113, -14059), 159,4 m²; tiled 100,00%; boundary 39,9 m², 1,50×3,00 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `exclude`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `SHIP_DECK_09`, surface (-10274, -113, -13897); daylight.

![NW_HARBOUR_WOODENGATE_01.TGA: play-place](nw_harbour_woodengate_01.jpg)

### NW_CITY_SHRINEFLOOR_01.TGA

Limited stone floor panel of the sanctuary with decorative insert in muted cream, brown and coal tones. The center is worn out by walking, joints and the outer edges are dirtier; center and boundaries are essential.

**Location:** world 150,3 m².

**Places:**

- (66058, 7459, 46365), 39,7 m²; panel 100,00%; boundary 32,1 m², 0,99×0,98 UV.
- (38465, 4362, 9791), 36,8 m²; panel 100,00%; boundary 36,8 m², 0,95×0,95 UV.
- (9948, 270, -716), 36,8 m²; panel 100,00%; boundary 36,8 m², 0,95×0,95 UV.

**Layout:** basic `panel`; panel 100,00%. Solution `panel` / `stone_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_MERCHANT_TEMPLE_IN`, surface (9997, 270, -496); daylight.

![NW_CITY_SHRINEFLOOR_01.TGA: play-place](nw_city_shrinefloor_01.jpg)

### NW_CITY_FACHWERKBASEMENT_CHAIN_01.TGA

Lower floor module: masonry under a wooden beam, heavy basement, narrow opening and hanging chains. The damp darkens the bottom, the dirt gathers under the beam and at the fasteners.

**Location:** world 119,6 m².

**Places:**

- (8314, 399, 2824), 32,3 m²; tiled 100,00%; boundary 11,6 m², 1,53×1,02 UV.
- (8354, 399, -2817), 27,4 m²; tiled 77,57%, panel 22,43%; boundary 11,5 m², 1,50×1,01 UV.
- (8609, 264, 450), 12,0 m²; tiled 100,00%; boundary 12,0 m², 1,41×1,04 UV.

**Layout:** basic `tiled`; tiled 79,59%, panel 20,41%. Solution `module` / `framed_masonry_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,53×1,02 UV; by area 1,50 unit module. One unit UV ≈2,95×2,61 m, proportion U:V ≈1,13:1; scale 1.
**Frame:** `NW_CITY_MERCHANT_SHOP03_IN_02`, surface (8356, 359, 2770); daylight.

![NW_CITY_FACHWERKBASEMENT_CHAIN_01.TGA: play-place](nw_city_fachwerkbasement_chain_01.jpg)

### NW_CITY_FLAG_01.TGA

Hanging city banner of light fabric with a dark sign and a muted yellow finish. Pollution gently follows folds and open edges; top and bottom fixed.

**Location:** world 115,4 m².

**Places:**

- (7289, 2220, -6202), 16,7 m²; panel 100,00%; boundary 8,1 m², 1,00×1,00 UV.
- (9671, 2555, -5355), 16,6 m²; panel 100,00%; boundary 8,1 m², 1,00×1,00 UV.
- (8767, 2219, -6397), 16,6 m²; panel 100,00%; boundary 8,1 m², 1,00×1,00 UV.

**Layout:** basic `panel`; panel 100,00%. Solution `panel` / `cloth_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_MAINSTREET_TOWER_01`, surface (8734, 2278, -6389); daylight.

![NW_CITY_FLAG_01.TGA: play-place](nw_city_flag_01.jpg)

### NW_CITY_WOOD_ORNAMENT_01.TGA

Narrow carved wooden finishing of the structure in gray-brown tones. The protruding parts of the carving are erased, the depressions are darker and dirtier; finishing pattern should continue along the axis of the strip.

**Location:** world 79,2 m².

**Places:**

- (15220, 2148, -16284), 73,0 m²; panel 28,47%, strip 71,53%; boundary 8,6 m², 1,00×5,00 UV.
- (14678, 2037, -17031), 5,5 m²; panel 85,06%, strip 14,94%; boundary 2,0 m², 1,00×1,00 UV.
- (59201, 2542, -1206), 0,4 m²; strip 100,00%; boundary 0,2 m², 1,00×0,18 UV.

**Layout:** basic `strip`; panel 32,09%, strip 67,91%. Solution `strip` / `timber_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_FARM1_INSTABLE_02`, surface (15599, 2182, -16569); daylight.

![NW_CITY_WOOD_ORNAMENT_01.TGA: play-place](nw_city_wood_ornament_01.jpg)

### NW_CITY_WALL_05.TGA

Low half-timbered wall module of the shopping quarter: warm cream filling in a brown frame. The middle of the plaster is lighter, the adjoining tree is darker; bottom-beam and slant set the bottom.

**Location:** world 53,0 m².

**Places:**

- (6720, 525, -492), 36,8 m²; tiled 12,24%, panel 23,48%, strip 64,28%; boundary 13,9 m², 4,06×1,01 UV.
- (7375, 524, -47), 16,2 m²; strip 100,00%; boundary 16,2 m², 4,06×1,03 UV.

**Layout:** basic `strip`; tiled 8,49%, panel 16,29%, strip 75,21%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 4,06×1,03 UV; by area 4,17 unit module. One unit UV ≈3,03×1,29 m, proportion U:V ≈2,35:1; scale 1.
**Frame:** `NW_CITY_MERCHANT_PATH_14_B`, surface (7490, 546, -216); daylight.

![NW_CITY_WALL_05.TGA: play-place](nw_city_wall_05.jpg)

### NW_HARBOUR_CANONHOLE.TGA

The end of the cannon barrel with a dark round channel in the center and worn gray-brown metal around. Soot increases to the channel, the outer metal corrodes; hole tied centerward.

**Location:** world 47,2 m²; vob 4,7 m²: `NW_HARBOUR_CANON_01.3DS` ×17, `NW_MISC_DUMPTRUCK_01.3DS` ×2.

**Places:**

- (-8771, -225, -13574), 6,3 m²; panel 100,00%; boundary 1,0 m², 0,49×0,38 UV.
- (-11109, -402, -15570), 6,3 m²; panel 100,00%; boundary 1,0 m², 0,49×0,38 UV.
- (-8869, -342, -15690), 5,3 m²; panel 100,00%; boundary 1,0 m², 0,49×0,38 UV.

**Layout:** basic `panel`; tiled 4,98%, panel 95,02%. Solution `panel` / `iron_panel`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_PALCAMP_11`, surface (-5663, 225, -5247); daylight.

![NW_HARBOUR_CANONHOLE.TGA: play-place](nw_harbour_canonhole.jpg)

### NW_HARBOUR_STAIRS_03.TGA

Module of stone staircase in dark gray-brown and olive tones. The noses of the steps are worn and lighter, the depressions are moist and dark; the swelling is fixed above the slings, the direction of the sling is fixed.

**Location:** world 51,8 m².

**Places:**

- (79879, 3750, 20195), 10,4 m²; tiled 100,00%; boundary 5,2 m², 2,00×1,00 UV.
- (87129, 3755, 21154), 10,4 m²; tiled 100,00%; boundary 5,7 m², 2,00×1,20 UV.
- (77850, 3950, 22984), 10,4 m²; tiled 100,00%; boundary 5,7 m², 2,00×1,20 UV.

**Layout:** basic `tiled`; tiled 98,99%, strip 1,01%. Solution `module` / `stair_tile`; anti-repetition `off`. Trimming: linear detail → strip.
**Module on a typical edge:** coverage 2,00×1,20 UV; by area 2,19 unit module. One unit UV ≈1,31×1,98 m, proportion U:V ≈0,66:1; scale 1.
**Frame:** `NW_TROLLAREA_PORTALTEMPEL_04`, surface (77806, 4004, 23075); daylight.

![NW_HARBOUR_STAIRS_03.TGA: play-place](nw_harbour_stairs_03.jpg)

### NW_CITY_DIRTYGROUND_WEG_END_01.TGA

The final section of the dirt path where smooth trampled earth dissolves into a rougher surface. Brown olive tones and scattered litter are amplified to the untrodden side; direction.

**Location:** world 50,3 m².

**Places:**

- (4764, -1, -4946), 29,3 m²; tiled 43,83%, panel 56,17%; boundary 16,5 m², 0,80×1,04 UV.
- (1210, -190, -1736), 20,9 m²; panel 100,00%; boundary 20,9 m², 0,98×0,99 UV.

**Layout:** basic `panel`; tiled 25,58%, panel 74,42%. Solution `panel` / `ground_panel`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_PATH_HABOUR_02`, surface (1268, -189, -1823); daylight.

![NW_CITY_DIRTYGROUND_WEG_END_01.TGA: play-place](nw_city_dirtyground_weg_end_01.jpg)

### NW_CITY_WALL_04.TGA

Module of narrow half-timbered area: warm cream filling between brown racks, upper and lower beams. The tree is dirtier, weak traces of dampness point downwards; pillar connect top and bottom.

**Location:** world 25,7 m².

**Places:**

- (7224, 722, -1172), 19,4 m²; tiled 100,00%; boundary 19,4 m², 1,92×1,00 UV.
- (5285, 695, -1197), 6,3 m²; panel 100,00%; boundary 5,4 m², 1,04×1,00 UV.

**Layout:** basic `tiled`; tiled 75,36%, panel 24,64%. Solution `module` / `timber_frame_tile`; anti-repetition `off`. Trimming: limited panel → panel.
**Module on a typical edge:** coverage 1,92×1,00 UV; by area 1,92 unit module. One unit UV ≈3,83×2,64 m, proportion U:V ≈1,45:1; scale 1.
**Frame:** `NW_CITY_MERCHANT_PATH_06`, surface (7122, 755, -1240); daylight.

![NW_CITY_WALL_04.TGA: play-place](nw_city_wall_04.jpg)

### NW_CITY_DIRTYGROUND_WEG_TRANS_02.TGA

The section of transition from dirt path to stone paving in gray-brown and olive tones. The earth and grass come in the seams; the ground and paved sides must be maintained.

**Location:** world 25,4 m².

**Places:**

- (5232, 223, -1828), 25,4 m²; panel 100,00%; boundary 13,9 m², 1,00×1,00 UV.

**Layout:** basic `panel`; panel 100,00%. Solution `panel` / `ground_panel`; anti-repetition `off`. Pruning: continuous surface → tiled.
**Frame:** `NW_CITY_MAINSTREET_08`, surface (5329, 239, -1784); daylight.

![NW_CITY_DIRTYGROUND_WEG_TRANS_02.TGA: play-place](nw_city_dirtyground_weg_trans_02.jpg)

### NW_CITY_TEMPLESTARROOF_01.TGA

Vertical star background of the portal to the addon: rare bright spots on a dark void, without material wear. In the game, in front of him are moving parts and the glow of the portal.

**Location:** world 20,4 m².

**Places:**

- (82643, 3899, 30198), 20,4 m²; tiled 100,00%; boundary 20,4 m², 1,72×1,69 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `exclude`; anti-repetition `off`. Trimming: limited panel → panel.
**Limitation of the photo:** Footage shows the portal's location. The starry back itself is covered with movable front parts and glow; from the available angles left a general view. Vertical disc confirmed by geometry, star background – reduced original.
**Frame:** `NW_TROLLAREA_PORTAL_10`, surface (82643, 3899, 30198); daylight.

![NW_CITY_TEMPLESTARROOF_01.TGA: play-place](nw_city_templestarroof_01.jpg)

### NW_CITY_DOOR_02.TGA

A reddish-brown boardwalk with iron fittings and erased paint is depicted. The main carrier found is a volumetric relief fragment with almost degenerate UV-scanning; another one is deep under the city. Placement on the current door is not confirmed.

**Location:** world 10,9 m².

**Places:**

- (46381, 2903, -2650), 9,8 m²; panel 100,00%; boundary 2,5 m², 0,52×0,49 UV.
- (1350, -4385, 820), 1,1 m²; tiled 100,00%; boundary 1,1 m², 2,22×0,99 UV.

**Layout:** basic `panel`; tiled 10,03%, panel 89,97%. Solution `exclude`; anti-repetition `off`. Trimming: limited panel → panel.
The large cluster is connected by common ribs with forest soil and a rocky transition. Two faces have a zero area of UV, the rest are heavily distorted; the reasons for this use of the door image are unknown. The replacement was postponed without a valid door.
**Frame:** `NW_CITY_KANAL_15`, surface (1350, -4385, 820); daylight.

![NW_CITY_DOOR_02.TGA: play-place](nw_city_door_02.jpg)

### NW_HARBOUR_ROPEWALL_02.TGA

The rope strapping of a pole bundle at the top of the tent. Parallel dark ochre turns hold the supports together; outer fibers are wiped, furrows are darker. It's a narrow belt, not a tent fabric.

**Location:** vob 6,4 m²: `OW_MISC_TENT_01.3DS` ×4.

**Places:**

- (45033, 3425, 2119), 3,2 m²; strip 100,00%; boundary 0,2 m², 0,17×0,26 UV.
- (79233, 5356, 26390), 1,6 m²; strip 100,00%; boundary 0,2 m², 0,17×0,26 UV.
- (82525, 4714, -18070), 1,6 m²; strip 100,00%; boundary 0,2 m², 0,17×0,26 UV.

**Layout:** basic `strip`; strip 100,00%. Solution `strip` / `rope_strip`; anti-repetition `off`. Trimming: linear detail → strip.
**Frame:** `NW_TAVERNE_TROLLAREA_MONSTER_02_01`, surface (45348, 3481, 2404); daylight.

![NW_HARBOUR_ROPEWALL_02.TGA: play-place](nw_harbour_ropewall_02.jpg)

### NW_CITY_STONEWALL_02.TGA

Rough stone wall of a small building of uneven cold gray blocks. The edges of the stones are worn out, the deepened solution seams are darker; the walls are horizontally placed on the wall.

**Location:** world 4,7 m².

**Places:**

- (59634, 4363, -22884), 3,6 m²; tiled 100,00%; boundary 3,6 m², 0,11×0,28 UV.
- (63777, 4880, -25450), 0,8 m²; tiled 100,00%; boundary 0,8 m², 1,26×0,19 UV.
- (59965, 5421, -21952), 0,3 m²; tiled 100,00%; boundary 0,3 m², 0,00×0,00 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `include` / `masonry_rubble`; anti-repetition `on`. Pruning: continuous surface → tiled.
**Limitation of the photo:** The frame is limited to degenerate UV: the main visible part is stretched into stripes. After two angles left the best; material assignment verified by reduced original and geometry. Two large areas of UV have zero area; correct scan is only available on the 0,77 m section².
**Frame:** `NW_CASTLEMINE_04`, surface (59634, 4363, -22884); daylight.

![NW_CITY_STONEWALL_02.TGA: play-place](nw_city_stonewall_02.jpg)

### NW_CITY_DOOR_01.TGA

A dark wooden leaf with vertical boards, loops and constipation is depicted; dirtier. Found the carrier — several triangles of world geometry approximately at 42 m below the streets. Placement on the current door is not confirmed.

**Location:** world 2,4 m².

**Places:**

- (1364, -4361, 522), 2,4 m²; tiled 100,00%; boundary 1,3 m², 2,25×1,16 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `exclude`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_HABOUR_HUT_01_IN`, surface (1364, -4313, 522); daylight.

![NW_CITY_DOOR_01.TGA: play-place](nw_city_door_01.jpg)

### NW_CITY_DOOR_03.TGA

A dark reddish-brown leaf of horizontal boards with iron fittings and scuffs at constipation is depicted. Found the carrier — several triangles of world geometry approximately at 42 m below the streets. Placement on the current door is not confirmed.

**Location:** world 1,1 m².

**Places:**

- (1350, -4417, 746), 1,1 m²; tiled 100,00%; boundary 1,1 m², 2,22×0,99 UV.

**Layout:** basic `tiled`; tiled 100,00%. Solution `exclude`; anti-repetition `off`. Trimming: limited panel → panel.
**Frame:** `NW_CITY_KANAL_15`, surface (1350, -4417, 746); daylight.

![NW_CITY_DOOR_03.TGA: play-place](nw_city_door_03.jpg)

## Checks

- `uv run --no-project --with pytest --with numpy --with pillow --with scipy python -m pytest -q scripts/content/` — **242/242**, 12,79 s
- `python3 scripts/content/map_textures.py check` — **71 line**,  16/27/10/7/11 solutions, code 0.
- `scripts/content-textures.sh --self-test` — **24 checks**, code 0.
- Shooting via `gq quick` on Ryzen: the main bypass of **71/71** over 93 with  **2/2** for 9 c and **16/16** for 24 c. All three games — exit 0; completed and ordered `goto`/`shot`, PNG and blank substitution index. From 89 frames selected 71.
- Trial 8 frames discarded: after asynchronous `shot` there was no waiting, the frames moved to the next place. Added 300 ms; the following three inspections. Two shooting falls for one reason, with proper preparation, were not.
- All 71 textures removed. The restrictions of the four selected frames are directly marked in the cards. There was no generation.
- Checking the report files – 71 card, 71 JPG by 768×432, 27 descriptions of the size of the module, 78 valid references; total 4 703 952 byte JPG.
