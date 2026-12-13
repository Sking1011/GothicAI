# Original Plan: Roofs of the City

Asset `city-roofs`, general material. Three textures: `ROOF_01`, `ROOF_04`, `ROOF_INSIDE_01`. They are on different buildings, so they have their own asset ([turn](../../../../docs/remaster-pipeline.md#rework-queue)).

Sources:
-  `~/.local/share/gothic-ai/remaster/city-roofs/captures/original/` original frames on [camera](cameras.json), `scripts/content/city-roofs.bench` script, sheet [original.jpg](original.jpg);
- preview of original `~/.local/share/gothic-ai/texture-intent/originals/` (textures watches only Claude);
- [thought-card](../../2026-10-city-intent/README.md#nw_city_roof_01tga) space-size, [city-file](../../../../data/content/city-materials.csv), [block-census](../../2026-10-harbour-house/census.csv);
- quarter-frame `~/.local/share/gothic-ai/khorinis-survey/selected/`;
- reviewer's verdict on hut roof: [r3-hut2-front](../harbour-hut/reviews/r3-hut2-front/).

Original pixels are not supplied to the generator.

## Setting

Roof in Khorinis says who lives in the house.
- **`ROOF_01`, horn-horn** — poor and simple. Fishermen's huts and port houses (B031, B035–B037, B032, B034), lighthouse (B023), half-timbered houses of the lower city near the market (B048, B052, B053). 3 936 m².
- **`ROOF_04`, slate** — rich and powerful. Upper quarter houses, Town Hall (B062), Judge's House (B066), Barracks, Lower Town Tavern, Forge (B044). More cone roofs 15 city wall towers, by 75 slate (each `small-roof-uptown`, `small-roof-harbour`). 8 697 m².
- **`ROOF_INSIDE_01`, underside** — what you can see from inside houses and under canopies: boards of crates on the rafters. 4 977 m².

The city stands on a hillside. The player sees roofs from the street, overhangs, and from above: from the upper quarter to the port, from the city wall, from the lighthouse. On top of the port is a solid gray-green field of suede shingle with black holes (frame `harbour-overhead`). The upper quarter is a dark cold slate, smooth and whole (`uptown-overhead`). In the lower city near the market shale and shale are interspersed (`merchant-overhead`).

## Main feature

- **`ROOF_01` — floundering.** On the square of texture (13,4 × 6,8 m) there are five. In the dip, darkness and a crate is visible: a vertical bar and a transverse rail.
  - The largest is on the top left: U ≈ 0,27–0,38, V ≈ 0,17–0,51, about 1,5 × 2,3 m, cross of slats.
  - Four more narrow ones: U ≈ 0,41–0,44, V ≈ 0,63–0,93; U ≈ 0,67–0,70, V ≈ 0,63–0,78; U ≈ 0,68, V ≈ 0,13–0,20; U ≈ 0,86–0,88, V ≈ 0,64–0,72.

  The swelling and the moss make the roof poor and abandoned. The reviewer found that the roof `city-3` on the hut no failures: so loses the idea.
- **`ROOF_04` — slate-scale:** horizontal flat-tiles. The tile is wider than its height, about 41 × 37 cm, and tilted: the side seams between the neighbors are beveled about on 45° in one direction, the lower corner is rounded. The row reads like a chain of inclined diamonds, the entire site is like a small oblique hatching. 16 tiles U and 18 row V squared 6,6 × 6,6 m. Dark streams and black spots of dampness.  2026-10-21 amendment: in the first version of the sheet, rows were called "slant wave", and tiles – with a vertical edge; this is a measurement error, the generator drew high tiles with vertical seams on it.
- **`ROOF_INSIDE_01` — rafter:** three fields on U (tree through ≈4,8 m), 20 rows of narrow boards on V, binding on the edge of the square. On the inside you can see the same dips as on the outside, dark spots with slats.  2026-10-22 correction by measurement: 32 cm - step of rows, and the boards themselves are already, about 14 cm. Between them are wide dark slits, this is a rare crate.

From the game distance reads as follows: the shingle - large light rectangles in rows, green from moss, with black holes. Slate is a dark small scale without holes.

## Silhouette and proportions

The shape of the roof is geometry, it is not touched. Texture sets scale and rhythm:
- **`ROOF_01`:** 14 quintine in row and 10 rows per square. Gontine about 96 × 68 cm, seams of rows unbundling. The lower edges are uneven, the length of the gontins is different. On the left and right edge of the square there is a dark wind board (about 3% width), on the upper - a light skate board (about 2% height). The texture in 27% places is a panel on one stingray, and then these boards fall on the edge of the ramp.
- **`ROOF_04`:** tile around 41 × 37 cm, wider than its height; horizontal and overlapping down the scatter; side-stitch.
- **`ROOF_INSIDE_01`:** board about 32 cm, rafters heavier than boards.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| squirrel | design | keep the number, size and places of failures |
| moss corn-horn | design | moss is no less than in the original; port-rule |
| large, 10 rows per square | plunder | scale; we draw the fiber and edges clearly |
| windboard square-side | design | save: without them, the panel on the ray loses the edge |
| slate is dark, cold, whole | design | contrast with the poor people’s selves |
| tiles and shingles | restriction | paint clearly |
| dark streams under each row of shingles | plunder | wet-stain; don't paint shadows by light |

## Ambiguities resolved by our own design

- How the failure is arranged near: the fragments of gontins on the edge, nails, how many slats you can see.
- Moss: Spots on the front of the gontins, green border on the lower edges, dark streams.
- Slate: chipped, lichen at the seams, traces of rain.
- Inside: gaps between the boards, soot at the rafters.

## Contrasts to preserve

- The gont is poor and leaky, but keeps the rain: there are few holes, they do not turn the roof into a sieve.
- Slate is rich, but old and dark, not new and shiny.
- The port on top is green and gray, the upper quarter is dark. If the shingle becomes as flat and gray as the slate, the city will lose its social map.

## District rules

- **Rules of the Bible** ([generalization](../../../../docs/khorinis-art-bible.md#general-materials)). Oh1: the general material is made according to the original plan for all places at once, moss is not less and not more than the original; there is no more wet roof for the port (user, 2026-10-21: "leave"). G4: shingle is read wooden and poor, slate is read stone and rich.

- **For all the buildings of the port quarter** (2026-10-21)user "said: The concept of the port district is that there is constant dampness, moisture, and this should affect all buildings". `ROOF_01` port-to-city. Therefore, the moss and dampness are the same as the original, that is, already strong. The roof of the lower city does not become drier: it is one texture.
- Separate roofing for the port is a retreat: a different texture on parts of the buildings changes UV or models. Without the consent of the user, there is no.

## Preservation checklist

Items are given for one texture on a pair of frames of one place. Paragraphs 1–4 pertain `ROOF_01`, 5–6 - `ROOF_04`, 7 - `ROOF_INSIDE_01`.

1. Roof of wooden shingle on 1 and 2 - large rectangular gontins in rows overhead, seams unflinching, and rows on the slope as (many within one row)? Name both numbers.
2. On 1 and 2 in the shingle there are dips in place of the fallen gontins, with darkness and a prominent crate inside, and they are approximately evenly on the (slope within one place)? Name both numbers.
   2a. The biggest dip on 1 and 2 of the same size is within ±25%: 1–2 gontins wide and 3–4 rows high?
3. The moss and green coating on the shingle on 1 and 2 are approximately equal, and the overall tone is equally gray-green? If not, where less.
4. On the edge of the ramp on 1 and 2, a dark windboard is equally visible, and the skate has a skateboard?
5. Shale roofing on 1 and 2 - small dark gray scales horizontal rows, tiles wider than their height with side seams beveled in one direction and the same size tiles within ±25%? (Clarification of 2026-10-21 by measurement of the original: the former words "near the oblique wave" described it incorrectly.)
6. The 1 and 2 shale is equally complete, without dips, and equally dark and cold in tone? If not, where is lighter or warmer.
7. The underside of the roof on 1 and 2 are narrow horizontal boards on heavier rafters, and the rafters stand at the same pitch within the range (of the rafters ±25%)?

## Properties of our frame

P1. Ghount reads like a tree—fibre, split edges, moss at the lower edges—not like noise, bark, or tile?
P2. Slate reads like stone — chipped, traces of rain at the seams — not like plastic or metal?
P3. Failures read like holes in the roof, not painted dark spots?

## Deviations

None.
