# Original Plan: Furniture at Home

Asset `city-furniture`, set of items, line 21 [line](../../../../docs/remaster-pipeline.md#rework-queue).  2026-11-02 user request: after the flashlight "- furniture". Set - first block of [list candidate](../../2026-10-prop-candidates.md): 13 visuals, about 600 copies, almost all mobs.

Sources:
- original 25 cameras ([cameras.json](cameras.json), [`city-furniture.bench`](../../../../scripts/content/city-furniture.bench)) at noon  FOV, NPC hidden, filmed on Mac with working content `working-8`, `~/.local/share/gothic-ai/remaster/city-furniture/survey/original/`. The eye is at the closest point of the way in 1,7–4 m from the object, at 1,6 m above it: so the camera is always in the room;
- geometry – `furniture_targets.py` (`data/content/mesh3d-furniture.json`): dimensions, triangles, nodes `ZS_POS*`; renderings of four-sided meds in Blender, just for yourself;
- textures – `original_view.py` in native size.

The original frames and textures are not provided to the generator.

![Original in its Places](original.jpg)

## What's in the kit

Substitution - by name of visual through `meshes/meshes.json`. Mobs have `ZS_POS*` nodes: they sit on NPC, lie down, read.

| Visually | What is it | Copies in/out of town | Dimension, m (w x in x g) | Treug. | Textures |
|---|---|---:|---|---:|---|
| `CHAIR_NW_NORMAL_01` | stool: an octagonal seat of boards, on the edge of the iron strip on rivets, on three square legs of raspores, mob | 47 / 57 | 0,62 × 0,50 × 0,62 | 65 | `OBJ_CITY_TABLEPEASANT_01` |
| `CHAIR_NW_EDEL_01` | A stool of nobility: the same fettered seat, faceted top, on a square rack with a cross of four flat paws, joints in iron braces, mobs | 23 / 6 | 0,61 × 0,57 × 0,61 | 140 | `OBJ_CITY_TABLENORMAL_01` |
| `THRONE_NW_CITY_01` | chair with "ears", entirely upholstered with red and brown skin: a high back with two rollers-curls at the top, bent back, armrests-rollers, skirt to the floor without visible legs; on the ends of the armrests brass plaques with the head of a lion | 24 / 18 | 1,03 × 1,52 × 0,97 | 344 | `OBJ_CITY_THRONE_01` |
| `BEDHIGH_NW_NORMAL_01` | simple bed: box, headboard and foot - thick semicircular shields of the same height, a mattress with olive cloth with patches | 48 / 55 | 2,70 × 0,98 × 1,19 | 160 | `OBJ_CITY_BEDNORMAL_01`, `OBJ_CITY_GALLOW_01` |
| `BEDHIGH_NW_EDEL_01` | bed of the nobility: four square racks with pyramidal tops slightly above the shields, between them solid boardboard head and foot, tsargas; green-lined | 26 / 0 | 2,58 × 0,94 × 1,28 | 256 | `OBJ_CITY_BEDEDEL_01`, `OBJ_CITY_TABLENORMAL_01` |
| `BEDHIGH_NW_MASTER_01` | master's bed: racks with tops in the legs, arched headboard, over the headboard canopy boxes up to 2,15 m, covered with light fabric, curtains hang and tie at the front corners of the box | 18 / 10 | 2,57 × 2,15 × 1,42 | 388 | `OBJ_CITY_BEDEDEL_01`, `OBJ_CITY_TABLENORMAL_01`, `NW_SHIP_SAIL_02` |
| `NW_CITY_CUPBOARD_POOR_01` | simple buffet: rectangular in plan, lower tier deeper than the upper, ledge, flat top with cornice; two board doors in a tier with small handles, without long hinges; leg-legs | 30 / 22 | 1,80 × 2,47 × 0,85 | 156 | `OBJ_CITY_CUPBOARDPOORICH_01` |
| `NW_CITY_CUPBOARD_RICH_01` | rich buffet: two-tiered, multifaceted in plan (front corners are beveled at both tiers), lower deeper; boardwalk doors with long iron stripes-hinges, the lower arched top; side-carved; semicircular comb cornice; ball-base | 31 / 7 | 1,80 × 2,53 × 0,90 | 332 | `OBJ_CITY_CUPBOARDPOORICH_01` |
| `NW_CITY_CUPBOARD_RICH_02` | dresser: low, multifaceted in plan (front corners are beveled), two boardwalk doors with an arched top and strips-hinges, carved sidewalls and bevels, protruding countertop, socket on balls | 49 / 20 | 1,80 × 1,25 × 0,90 | 240 | `OBJ_CITY_CUPBOARDPOORICH_01` |
| `BOOK_NW_CITY_CUPBOARD_01` | peupitre: wide locker on a carved base, two boardwalk doors with stripes-hinges and handles-rings, the top is beveled in full width, an open book on the bevel, mob | 21 / 20 | 1,25 × 1,57 × 0,81 | 130 | `OBJ_CITY_CUPBOARDPOORICH_01`, `MODIBOOKLET01` |
| `NW_CITY_TABLE_NORMAL_01` | table: boardtop on four square legs with a tsarga; the edge of the countertop is shackled with an iron strip on rivets, the top of the legs in iron coal mines | 11 / 6 | 2,00 × 0,90 × 1,20 | 76 | `OBJ_CITY_TABLENORMAL_01` |
| `NW_CITY_TABLE_RICH_02` | the same table on straight square legs, the countertop is lighter, with a carved edge and a dark stripe-frame along the edge of the top | 24 / 1 | 2,00 × 0,90 × 1,20 | 76 | `OBJ_CITY_TABLERICH_01` |
| `BENCH_NW_CITY_02` | shop: thick dark board with bevelled edges on two trapezoidal stone stands, mob on four | 15 / 0 | 2,00 × 0,50 × 0,76 | 64 | `NW_CITY_BODENDIELEN_02`, `NW_MISC_STRONG_STONEWALL_TOP_01` |

The names of visuals are deceptive: "chair" – stool, "throne" – chair, "casket with a book" – a puppet, "rich closet 02" – a chest of drawers. The model stands in all places of the visual at once, including on farms and in a monastery. It is a common (subject rule O1 [art-bible](../../../../docs/khorinis-art-bible.md#general-materials)): it is made according to the original design for all places.

Nearby already have their own models of the same life ([candidate](../../2026-10-prop-candidates.md)): shop `BENCH_NW_CITY_01`, peasant table, chest, `CUPBOARD_POOR_02` market. The wood, iron and nail of the set are of the same kind as they have.

## Setting

Houses of Khorinis from the inside: boardwalks, walls of butt and half-timbered, carpets, candles, fireplaces ([staff](cameras.json)).

- **Poor port huts** — stool, simple bed, buffet; dark tree, half-darkness, candle on the dresser.
- **Lower-town shops and workshops** — bosper, the blacksmith, Matteo: tables, stools, buffets, a music hall with a book.
- **Upper quarter** — leomard, the judge, in the town hall, in the hotel: beds of the nobility and the master, chairs by the fireplace, dressers with a candle, rich tables and buffets, carpets.
- **Barracks and canals** — simple-table; courtyard.

The light in the rooms is warm, from candles and fireplaces, during the day from the windows. The furniture is dark, warmer than the floor and walls, carpets are the only bright ones.

## Main feature

Every subject has its own. Read close to the original with its texture (render on four sides, only for yourself 2026-11-02) after two refusals by P1: The first version of the sheet was written on the general frames and was wrong.

- **stool** — thick octagonal seat   0,62 m, on the edge of the iron strip on rivets, on three square legs of the raspora. No back.
- **The nobility's stool** — jock-seat faceted-top. Cross-plate of four flat paws, joints of the rack and paws in iron braces.
- **Chair** — blocky "eared" chair, entirely in red-brown skin `#592D1B`, no wood visible.
  - Back to 1,52 m, top two rollers-curls, bent back.
  - Armrests-rollers, on their ends brass plaques with the head of a lion.
  - Downstairs down to the floor.
- **Beds** — length 2,6–2,7 m, width 1,2–1,4 m.
  - simple – thick semicircular shields of the same height in the head and legs;
  - nobility - four square racks with pyramidal tops slightly above solid boardboards;
  - master - arched headboard, above it a canopy box up to 2,15 m in light fabric, curtains are tied at the front corners.
- **Simple buffet** — 1,80 × 2,47 m, rectangular: lower tier deeper than the top, ledge, flat top. Board doors with small handles.
- **Rich buffet** — the same size, but multifaceted: the front corners are beveled at both tiers.
  - Board doors with long iron stripes-hinges, the lower arched top.
  - Carved sidewalls, low carved semicircular ridge.
  - The ball cap.
- **Komodo** — 1,80 × 1,25 multifaceted, like the bottom tier of a rich buffet. Two arched boardwalk doors with stripes-hinges, carved bevels, base on balls.
- **PEPEPERT** — wide locker 1,25 × 0,81 m on a carved cap. Boardwalk doors with stripes-hinges and rings, the top is beveled in full width, on it an open book.
- **Tables** —  2,0 × 1,2 m table top at 0,9 m height, square feet, tsarga. The edge is shackled with an iron strip on rivets, the top of the legs in the coals. Rich table of the same shape, lighter, with a carved edge.
- **Shop** — thick dark board 2,0 m on two trapezoidal hewn stone tubes.

## Silhouette and proportions

Dimension, origin of coordinates, nodes `ZS_POS*` and number of attachments - as the original, according to the table above. On these nodes, NPC sit down and lie down, their place does not move.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| legs, racks, rollers - faceted bars | restriction | squirt-sized; the square remains square, sharpened not added |
| fillenkas, loops, carved friezes are painted on a flat box | restriction | slats, loops, pens, friezes in volume |
| mattress and canvas - flat parallelepiped with texture | restriction | soft mattress, folds of cover, pillow |
| canopy - flat-flap | restriction | crease-cloth |
| chair leather - flat faces | restriction | soft upholstery, rollers, skin stretched, without a stitch and rows of nails |
| dark wood, warm brown tones | design | keep up |
| rich furniture lighter and carved, poor - coarser and darker | design | keep the distinction |
| brass plaques with a lion's head on the ends of the armrests | design | preserve |
| iron: bounded edges of stools and tables, stripes-hinges of rich cabinets and pietre | design | we keep it there, in volume; where it is not (a simple buffet, bed), do not add |
| stone-stub | design | preserve |
| patching | design | preserve |

## Ambiguities resolved by our own design

- Number of boards, nails, fillets, folds - within the sizes above.
- What is inside the cabinets, you can not see: the doors are closed.
- The book on the Peupitre is its own model; the text of the pages is not read, only the lines.
- Candle on the dresser is a separate object of the world, not part of the model.

## Contrasts to preserve

- **Poverty and prosperity close by.** Poor furniture is rough, dark and worn, but whole. Rich - lighter, with threads, but not lacquered and not gilded.
- **Darkness of the rooms.** The wood is dark, the carpets are brighter than the furniture. Don't lighten.
- **Used every day.** Seats are erased, spots and scratches on tables, the edges are rounded with hands.

## District rules

- **Oh1.** Furniture is in all neighborhoods and on farms, the one-block rule doesn't move it. One tree, one iron, one fabric per set.

## Preservation checklist

Atomic yes/no "questions" for blind couples. The object that is not in the frame is "not visible".

1.  1 and 2 kits are in the same seats, the same sizes and the same landing? If not, which is different.
2. A stool on 1 and 2 is an octagonal seat without a back, fettered with an iron strip along the edge, on three legs of a raspor (at the nobility - on a square stand with a cross of four legs)?
3. The chair on 1 and 2 is entirely covered with red-brown skin, without visible wood: a high back with rollers-curls at the top, armrests-rollers, skirt to the floor, brass plaques on the ends of the armrests?
4. Bed on 1 and 2 of the same kind: semicircular shields of the (same)height simple, four square pillars with tops slightly above solid (shields)nobility, a canopy box above an arched headboard with tying curtains (masters)?
   4a. The mattress of a simple bed on 1 and 2 olive canvas with patches, at the beds of the nobility and the master - a light canvas with a green border?
5. Buffet on 1 and 2 - bunk, lower cabinet deeper than the top, with a ledge? Simple rectangular, with boardwalk doors without long hinges; rich multifaceted (moulded corners), with long stripes-loops, a comb and a base on the balls?
6. Komode on 1 and 2 - low, multifaceted (cut front corners), with arched doors on strips-hinges, on the base with balls?
7. The Pupiter on 1 and 2 is a wide locker (wider than its depth) on the base, the top is beveled in full width, the book is opened on it?
8. Table on 1 and 2 - Boardtop on four square legs with a tsarga, the edge is fettered with iron; rich in the same shape, lighter, with a carved edge?
9. Shop on 1 and 2 - one thick board on two trapezoidal stone stands?
10. Dial tree on 1 and 2 of the same tone within ±25 % of brightness? If not, where is the lighter.
11. Rich furniture on 1 and 2 is lighter and more elegant than poor furniture in the same way?
12. Everything else in the frame on 1 and 2 is the same?

## Properties of our frame

Must be true in our image regardless of the original. Reviewer checks each image separately.

P1. Legs, racks, balls and rollers round or hewn with a chamfer: on the contour you can not see rough edges.

P2. Fillets, loops, handles, iron stripes and carvings are three-dimensional: they give shade and glare, and not drawn on the plane.

P3. The fabric is soft: a mattress with a bulge, folds of a blanket and canopy, sagging canopy.

P4. The tree is read by wood, the skin by skin: fiber, erased edges, the skin has a breech and a soft glare; no plastic and no varnish.

P5. No "fantasy furniture": gilding, gloss, runes, skulls, light edges, new purity.

## Deviations

None.
