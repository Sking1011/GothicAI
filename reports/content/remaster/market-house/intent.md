# Original Plan: House by the Market

Asset `market-house`. The first version of the sheet is written in hindsight when the user has already accepted the set `house-2` (2026-10-21). Its task was to serve as a benchmark for the reviewer’s calibration. 2026-10-22 asset went down the pipeline again on the basis of the original. The sheet is supplemented by a measurement of all seven textures of the asset in its native size: before it had no lower floor, `WALL_04` and the size of the sheet `WALL_05`.

Sources:
- frames `~/.local/share/gothic-ai/market-house/captures/original/` (front, side, facade);
- geometry UV `~/.local/share/gothic-ai/texture-intent/market-house-measurement.json`;
- original textures in native size and ×4 (`original_view.py`, eye only, outside git);
- [concept](../../2026-10-market-house-concept/README.md).

Original pixels are not supplied to the generator.

## Setting

- The merchant's house in the market square of the lower city. Downstairs stone shop, above it a residential floor in an oak frame. The house is old, but it's being looked after.
- When the player enters the market, he sees:
  - light-fill;
  - frame-cloth;
  - rock-bottom.

  The house is squat and strong, commercial, but not rich.
- The same half-timbered tree stands all over the lower town and at the edge of the port:
  - `WALL_03` — 3159 m²;
  - lower floor `FACHWERKBASEMENT_EMPTY_01` — 2034 m²;
  - `WINDOW_03` — 519 m².

  This house sets the image of the whole lower city.

## Main feature

- Rhythm of the upper floor - five fields in order: window, wall, window, wall, window.
  - The field width is about 2,0 / 2,4 / 1,9 / 2,5 / 1,75 m floor height 2,1 m (measurement).
-  `WINDOW_03` window – a small closed opening in the upper middle of the field, in its frame. Square texture 188 × 213 cm.
  - **Shutter.** Two doors of vertical boards with forged loops. The width of U 0,26–0,72 is about half the field. Up high V 0,24–0,62.
  - **Jambs.** Separate racks on the sides of the shutter, U 0,16–0,26 and 0,72–0,81.
  - **The jumper.** The whole width of the field, V 0,11–0,19. Above it is a strip of plaster and an upper bandage (0–0,07).
  - **window-sill-rigel.** Full width, V 0,63–0,71.
  - **Under the rigel** two slashes from the lower corners to the rigel, between them plaster.

## Silhouette and proportions

- Stone bottom height 2,65 m retreats to 40 cm under the takeaway. Belt beam 52 cm.
- Upper floor: height 2,1 m, width 10,55 m.
- Fronton 13,7 × 4 m is again brought forward. In the game, it is one facet along which `WALL_03` repeats ≈ 5,4 times in width and 1,7 in height. Rigels and pediment slashes are obtained from the repetition of the wall field.
- Volume racks 45 cm. Painted struts and slashes are thinner: 14–21 cm.

## Texture layout (native size)

| Texture | Square, cm | What's drawn |
|---|---|---|
| `WALL_03` | 241 × 215 | Field of wall. Half the rack at each edge (U 0–0,04 and 0,95–1), at the junction comes out one rack ≈ 21 cm.  V 0–0,08 (17 cm), lower 0,93–1 (15 cm). Two scaffolds from the lower corners to the racks at ≈ 35% height. The average color of the sRGB 154 154 128 plaster, wood 39 32 18. Tree - 26% square. |
| `WALL_04` | — | Field with one stand just to the left of the middle (U 0,43–0,49), tying top and bottom, without crotching. Narrow walls. |
| `WALL_05` | 512 × 256 px | Top of the gable: middle strut (U 0,47–0,54) and two triangular slashes to the bottom strap (V 0,87–1). |
| `WINDOW_03` | 188 × 213 | See "Main detail". Wood - 60% square, shutter darker than the frame. |
| `FACHWERKBASEMENT_EMPTY_01` | 300 × 300 | Top-down: row of flat stone V 0–0,03; dark bar of the 0,03–0,10 (≈ 21 cm), the solution crumbles under it; booth 0,10–0,86; a series of hewn blocks 0,86–1,0 (≈ 40 cm, two rows ≈ 17 cm). **Booth** — flat layered stones, lie with a bed: width 15–45 cm, height 4–10 cm, about 15 rows per meter. The seams are deep and dark, darker and greener down below. **Blocks** — dark red-brown, 30–40 × 17 cm, seams with moss. Average sRGB: 100 91 68,  72 64 40 blocks, timber 36 30 32. |
| `FACHWERKBASEMENT_WINDOW_01` | 290 × 261 | Same thing with a small square window with a grille framed by a light hewn stone, to the left of the middle in the upper half. |
| `FACHWERKBASEMENT_CHAIN_01` | 295 × 262 | Same, narrow vertical loophole in a light frame, a ring in a bar and two hanging chains. |

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| light-fill | design | keep the contrast |
| stained-up | plunder | dirt in shape (mold under the rigs, streams, chips to the ground), the spread of brightness as the original; A clean whitewash is a sign of the upper (quarter user, 2026-10-23) |
| flat-board | restriction | paint clearly |
| flat-layered butt under a dark bar, at the bottom of the red-brown blocks | design | keeping the size, shape of the stone and rows |
| the tree is thinner than the tree | design | preserve |
| the volume of the frame is drawn with light directly in the texture | restriction | volume gives the model: relief and shading without direction ([default 9b](../../../../docs/remaster-defaults.md)) |

## Ambiguities resolved by our own design

- How the shutter is arranged near: boards, hinges.
- How the plaster departs by the tree.
- Nagels in the nodes of the frame.

## Contrasts to preserve

- Trade, but not rich: well-groomed but tattered with dampness.
- The bottom is rough and damp, the top is whitewashed: the house is repaired from above, and the stone is not touched.

## District rules

- **NN1** (downtown; maxet). Fakhwerk: dark oak frame on warm dirty white plaster, stone base. Rhythm "window, wall, window". Windows - small closed shutters in the upper middle of the field. The dampness rule of port P1 here none.
- **G1-G3** (building-up). The palette is dark and warm. Everything old and fixed. Medium tone: The purpose of the original.
- **G4** (`WALL_03`). The warm plaster of the lower city is different from the cold `RICH_WALL_*` of the upper quarter.
- **Oh1** (`WALL_03`, `WINDOW_03`, `FACHWERKBASEMENT_EMPTY_01` — port-and-barracks). They are made according to the original plan for all places at once, moss is no more and no less than the original.

## Preservation checklist

1. The upper floor of the front wall on 1 and 2 is divided into fields in one order: window, wall, window, wall, window?
2. Each window on 1 and 2 is a small closed opening with a shutter in the upper middle of its field, and plaster is visible on the sides and bottom of it the window (does not occupy the field entirely)?
   2a. The portion of the field width that the window occupies coincides with 1 and 2 within the limits of the ±25%? Name both meanings.
3. Painted struts and crotches on 1 and 2 are noticeably thinner than the volume corner racks and the belt beam?
4. On 1 and 2, the frame is darker than the filling as clearly: a dark tree on a light field?
5. Fronton on 1 and 2 is broken by the same frame: struts, rigs, tarps?
6. Below on 1 and 2 - a butt of flat layered stones lying in rows, with dark seams? If the stone is larger or more flat, which one is.
7. Above the boot on 1 and 2 is a dark bar, and near the ground - a number of large hewn blocks darker than the boot?
8. The bottom on 1 and 2 is equally darker down and with greenery near the ground?

## Properties of our frame

P1. The filling reads like an old matte limestone plaster, dirty like the original: whitewash with spots, mold under the rigs, streams - not as a clean white wall and not as a speckled or cracked pattern?
P2. The frame and shutters read like a tree with a volume: fiber, edges, a gap at the plaster, and not like flat paint?
P3. Booth reads like stones with thickness and deep seams, not as a flat picture of stone?

## Deviations

No. The user took 2026-10-21 and canceled 2026-10-23: "We have a wall not as dirty as the original. White walls near the houses in the upper quarter, it kind of distinguishes part of the city".
