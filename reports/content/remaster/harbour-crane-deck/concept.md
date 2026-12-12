# Concept: Flooring of port cranes

Asset `harbour-crane-deck`. Relying on [plan-sheet](intent.md). There is no new texture: the top and sides of the boards are taken by `NW_HARBOUR_WOOD_IRON_01` (in `working-8` - editing the original `quay-4`, the layout is the same), the ends of the boards - `NW_NATURE_BARKRINGS_02`, the winded annual rings of the original (they write stump slices in the port). Geometry correction – [`crane_deck.py`](../../../../scripts/content/world/crane_deck.py), instrument M1 [`world_edit.py`](../../../../scripts/content/world/world_edit.py).

## How built

The flooring of the crane is a platform of thick boards on the lagoons, the boards are knocked down by transverse linings on nails. The board protrudes behind the bed, the edge of the board casts a shadow on the side of the platform.

| Part part | Construction | Size, cm | Volume or painted |
|---|---|---|---|
| board-length | along the entire edge of the flooring, from above continues the flooring; corners closed by wedge | departure 3, thickness 8 | volume |
| plank-end | at the ends and cut corners each drawn board (1,1 m) - four boards in 26–30 cm with a slit 1 cm, boards - with a slit 2 cm on the painted seams; each has its own flight (0–1,6), its own thickness (7,2–8,7) and its own section of rings; corner boards hold the edge line so that the corners converge; closer to 20 cm to the angle of the joint is not cut | slot 1 and 2 | volume |
| liner | the stripes above the boards where they are drawn (U 0,078 / 0,342 / 0,659 / 0,918,  0,05 U), ends with the end at the edge of the plate | 2 board-board | volume |
| boards and nails in the field | original | — | painted, unchanged |

Floor A lies across the boundary of the pieces `-2_-2` / `-2_-3`, B — `-2_-3` / `-2_-4`. The editing of each piece reads decking from adjacent pieces of the base (`ctx.base_chunks`added to M1 with this)step, the edge builds where its triangle, the linings - in a piece with most of the flooring.

## Materials and weathering

- **Texture.** The top of the edge on the ends is the same texture point as below it; along the fiber - a board in 8 cm from the edge, where (the moss at the very edge is painted a dark brown curb: a bare strip without moss at the last reception). The side of the board is a board at this scale, the fiber along. End - annual rings `NW_NATURE_BARKRINGS_02`, 60 cm for repetition, each board has its own site: its tone and its own pattern of rings. The first versions compressed the strip of the board into the end: reviewers saw a separate dressing board with a fiber along the edge, and bending the linings through the edge with dark hooks. Shading of new faces gives the engine, there is no painted shadow.

## Cost

Triangles in a piece (sparkling `world_edit.py`):

| Piece | floor | Do | After | Δ |
|---|---|---:|---:|---:|
| `NEWWORLD/-2_-2` | A | 7 099 | 7 395 | +296 |
| `NEWWORLD/-2_-3` | edge B | 15 457 | 15 493 | +36 |
| `NEWWORLD/-2_-4` | B | 898 | 1 150 | +252 |
| `NEWWORLD/-1_-1` | C | 1 301 | 1 597 | +296 |
| `NEWWORLD/-1_0` | D | 1 556 | 1 852 | +296 |

Total +1 176 triangles (was +2 040: no flexes of linings and stripes across the edge).

## Concept

The dummy edits in Blender: [concept.jpg](concept.jpg), render Eevee flooring Ctextures of the original, without light engine.
