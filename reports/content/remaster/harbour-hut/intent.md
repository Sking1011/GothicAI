# Original Plan: The Hut of the Poor Port Quarter

Asset `harbour-hut`, block B037 (`NW_CITY_HABOUR_POOR_AREA_HUT_05`). The same design is in blocks B031, B036 and in part B035.

Sources:
- original `~/.local/share/gothic-ai/harbour-hut/captures/original/` (front, gable, three-quarter, window, planks, gable-close), sheet [hut-original.jpg](../../2026-10-harbour-house/hut-original.jpg);
- window frame that the user sent 2026-10-21;
- measurement of `~/.local/share/gothic-ai/texture-intent/harbour-hut-measurement.json` and [fact-sheet](../../2026-10-harbour-house/README.md#facts-for-the-concept).

Original pixels are not supplied to the generator.

## Setting

- Fisherman's cabin in the poor quarter of the harbor. Built cheaply, long ago, many times repaired. It's not painted.
- A player in the port sees low dark board huts under sifted roofs of shingles. All raw and suede, greenish. But in the wall, a large, unexpectedly beautiful window with lead binding shines.

## Main feature

On the long side are two different windows. The first version of the sheet considered them to be the same large windows in texture - this was a mistake. It was caught by a reviewer, and the preview of the original texture and the census of models confirmed.

- **Large window – a separate 3D model** `NW_CITY_WINDOW_WOOD_OUT_01` (1,8 × 1,7 m, in the town of 43 things), stands in front of the left window field.
  - Two flaps, medium, small rhombic glass in lead bindings, wide boardboard. From knee level to almost the tying.
  - This is what the user called bigger, "more interesting, more beautiful.". The model is still original; it will be done as a model (2 step), not texture. Our `window-out` model is already in the market set.
- **Small window - painted in texture** `HAFEN_HOLZWAND_02`. On the right field you can see it yourself, on the left it is closed by the model.
  - Square dark opening without glass and without shutters in a simple narrow boardwalk frame. The frame is about 85 × 85 cm, the opening is about 70 × 70 cm.
  - In the square of texture: U ≈ 0,34–0,62, V ≈ 0,28–0,57, that is, just to the left of the center in the upper half.
  - Inside the darkness with vertical boards of the inner shutter.

From the game distance, the wall reads like this: boardwalk, with one elegant window and one poor dark opening.
## Silhouette and proportions

- Plan 9 × 7,2 m, one floor. Walls 2,2 m above the floor, wall field 2,72 m, of which 0,5 m go into the ground. Horse on 4,9 m.
- Roof gable, stingrays 26,5–31,6°. The cornice is not horizontal, the horse has sunk: there are deformations in geometry itself.
- Corner and door racks - oak 40 × 40 cm, top strapping 40 × 44 cm. It's a volumetric geometry.
- Between the fields of the long side of the three-dimensional pillars there are no: the window boards go into the wall boards.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| roof-and-wall | design (geometry) | don't touch geometry; boards, frames and shutters in textures are also uneven |
| moss greenish | intent (user words) | moss is no less than in the original |
| lead-window poor-walled | design | keeping the size, binding and frame |
| blurred-board | restriction | we draw clearly: fibers, crevices, nails |
| dark | plunder | middle color for the original purpose, remove only compression noise |

## Ambiguities resolved by our own design

- How to make a lead binding near.
- What nails and how nailed boards.
- What patches on the wall.

## Contrasts to preserve

- Poor, but with a beautiful window.
- Curved, but strong.
- Raw and green, but not abandoned: here live.

## District rules

- **For all the buildings of the port quarter:** humidity. Moss and green plaque in the crevices, on the edges and in the shade of the covers, greenish shade of wood, dark ends, rusty streams.  2026-10-21"user comments: The concept of a port district is that it is constantly damp, moisture, and this should affect all buildings".

## Preservation checklist

1. On the long side on 1 and 2 are the same: one large window with lead binding, one small dark window in the boards and a blank board wall between them?
2. Small window in the boards on 1 and 2 - a small square dark opening in a simple narrow frame, without glass and without shutters?
   2a. The width of its frame relative to the field width coincides with 1 and 2 within the limits of the ±25%? Name both meanings.
   2b. It stands on 1 and 2 at the same height: in the upper half of the wall?
3. Walls on 1 and 2 - of vertical coarse boards of the same width, about 10 boards on 3 m, with dark slits?
4. The cabin on 1 and 2 is equally curved and homemade: a sown skate, uneven cornice, uneven boards and frames? If not, which is more smooth.
5. Moss and green plaque on boards, in crevices and overheads on 1 and 2 are approximately equal, and the overall hue is equally greenish? If not, where less.
6. Fronton on 1 and 2 - from horizontal wide boards inflated with an uneven wavy edge, and rows on it as many (within one)?
7. Corner racks and strapping on 1 and 2 - heavy dark oak, darker board?

## Properties of our frame

P1. Boards read like wood—fibre, crevices, nails, moss at the edges—not as noise or repetitive pattern?
P2. The gable boards read like smooth weathered boards with a wavy edge, not as bark or chips?

## Deviations

None.
