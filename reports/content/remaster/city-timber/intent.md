# Original idea: The city tree - beams and boards

Asset `city-timber`, general material. Five Textures: `WOODBEAM_02`, `WOODBEAM_03`, `WOOD_01`, `WOOD_ORNAMENT_01`, `WOOD_ORNAMENT_02`. They are on different buildings, so they have their own asset ([turn](../../../../docs/remaster-pipeline.md#rework-queue)).

Sources:
-  `~/.local/share/gothic-ai/remaster/city-timber/captures/original/` original frames on [camera](cameras.json), `scripts/content/city-timber.bench` script, sheet [original.jpg](original.jpg);
- preview of original `~/.local/share/gothic-ai/texture-intent/originals/` (textures watches only Claude);
- [thought-card](../../2026-10-city-intent/README.md#nw_city_woodbeam_02tga), [city-file](../../../../data/content/city-materials.csv), [block-census](../../2026-10-harbour-house/census.csv);
- reviewer's verdict on hut stands: [r3-hut2-front](../harbour-hut/reviews/r3-hut2-front/).

Original pixels are not supplied to the generator.

## Setting

The tree of the city is old, damp and dark. No wood is painted. He's being iron-fixed.
- **`WOODBEAM_02`** — scaffold. Stacks and tying of port huts, beams of half-timbered houses near the market (B048, B052, B053 — by 300–380 m² each,)constructions pier ships. 5 225 m² in 16 block. The darkest tree in town.
- **`WOODBEAM_03`** — ship-bar: masts, deck beams (B005, B006, B008, B009). 1 097 m².
- **`WOOD_ORNAMENT_02`** — plain-sweetened bar and board of light buildings. Overhangs of conical roofs of the towers of the city wall, canopies, structures of fishermen, tavern of the lower city, forge, town hall. 6 567 m² in 31 block is the most frequent tree in the city.
- **`WOOD_ORNAMENT_01`** — patterned. Almost only on the stables of Lobart's farm (B064, 78 m²): the only place tree-line.
- **`WOOD_01`** — board-board. 2 144 m², among 81% out-of-town (farm); in the city - the gates and racks of the lighthouse lamp ([grammar](../../../../docs/khorinis-art-bible.md#general-materials)).

## Main feature

- **`WOODBEAM_02`:** across the bar one iron strip with two nails, at the upper edge of the strip V ≈ 0,22–0,27. Along the bar are three long deep black cracks. The beam is dark olive-brown, wet, in pits and spots of dampness. Module 0,5 × 3,4 m: one face of the beam.
- **`WOODBEAM_03`:** one iron strip with two nails below, V ≈ 0,71–0,76. Dark reddish brown tree, wiped on fiber. Module 1,2 × 7,4 m.
- **`WOOD_ORNAMENT_01`:** a carved knot in the middle of the board - two eights above each other, between them a square in the frame, above and below the lily. Eight - one ribbon crossed at the waist, as a sign ∞; each occupies ≈ 0,2 of the length of the board (≈ 65 cm per 3,3 m). The board is light, gray-white, in the depressions of the carvings is dark.  2026-10-22 amendment: before there were "four loops" and "cross-flower" – so read the preview 64 × 256 ([default 5c](../../../../docs/remaster-defaults.md)).
- **`WOOD_ORNAMENT_02`:** there's no major detail. It's a smooth bar with longitudinal fiber and small cracks, gray-brown. Simplicity is his design.
- **`WOOD_01`:** three wide boards across V, ≈ 18 cm, dark olive-brown, with green dampness.

From the game distance, it reads like this. The bar of frames is almost black, darker than the walls, with an iron stripe. The beam of light buildings - gray-brown and simple. The carvings are only visible on the farm.

## Silhouette and proportions

Form is geometry, we don't touch it. Texture sets the rhythm:
-  `WOODBEAM_02` strip one per 3,4 m bar; on the short rack of the hut (≈2,2 m) one lane or none is visible;
- cracks go along the entire length of the beam, do not break through half a meter;
- eight threads `WOOD_ORNAMENT_01` ≈ 0,2 of the length of the board, loop ≈ 0,1; the pattern takes up about half the width of the board.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| frame-bar | design | save: Tone by original purpose, `WOODBEAM_02` darkest |
| iron-clad strip | design | keep one, thin, rusty; no iron |
| long-crack | design | length and depth |
| dampness and green spots on `WOODBEAM_02` | design | preserve; port-rule |
| simple `WOOD_ORNAMENT_02` | design | not decorated |
| thread-only `WOOD_ORNAMENT_01` | design | same-pattern pattern and size |
| fibre-washed | restriction | we draw clearly: fiber, hewn faces, cracks |

## Ambiguities resolved by our own design

- What does an iron strip look like near: forging, nail hats, rusty streams below the strip.
- Axe marks on a hewn timber.
- A fine pattern of carvings between loops.

## Contrasts to preserve

- The beam is old and wet, but keeps the house: cracks are deep, but the beam is solid, not rotten and does not crumble.
- Iron is small: one strip where the bar cracked. The city is poor, iron is expensive ([default 4](../../../../docs/remaster-defaults.md)).
- The tree is dark. A new "tree" will make the city freshly built.

## District rules

- **Rule O1 grammar** ([generalization](../../../../docs/khorinis-art-bible.md#general-materials)): the general material is made according to the original design for all places at once, moss is not less and not more than that of the original. There is no more raw bar for the port (user, 2026-10-21: "Leave the port").

- **For all the buildings of the port quarter** (2026-10-21)user "said: The concept of the port district is that there is constant dampness, moisture, and this should affect all buildings". `WOODBEAM_02` port-to-city. Its dampness is as good as the original, already strong.
- Separate beam for the port - a retreat: without the consent of the user it is not.

## Preservation checklist

Items are given for one texture on a pair of frames of one place.  1–3 refers to `WOODBEAM_02`, 4 refers to `WOODBEAM_03`, 5 - `WOOD_ORNAMENT_02`, 6 - `WOOD_ORNAMENT_01`, 7 - `WOOD_01`.

1. The heavy racks and frame beams on 1 and 2 are equally dark, darker boards and plasters next to each other? If not, where is the lighter.
2. On the frame bar on 1 and 2, one narrow iron strip with nails runs across, and the stripes on the visible length are the same?
3. On the frame bar on 1 and 2 long deep cracks along the fiber and damp spots, approximately equally? If not, where less.
4. The ship's horn on 1 and 2 is a reddish-brown, wiped tree with one iron strip?
5. Bruss and boards of light buildings on 1 and 2 - a simple gray-brown tree without patterns and iron?
6. The carved board on 1 and 2 features a pattern of the same pattern - loops over each other in the middle of the board - and a loop of the same size within the range of the same pattern ±25%?
7.  `WOOD_01` boards on 1 and 2 of the same width within ±25% and the same dark olive brown tone?

## Properties of our frame

P1. The beam reads like a hewn tree—fibre, axe marks, cracks—not like bark, stone, or noise?
P2. The iron strip reads like wrought iron on top of a tree, not like a painted strip of paint?

## Deviations

None.
