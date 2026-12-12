# Concept: Stairway from the port to the barracks

Asset `harbour-stairs-kasern`. Relying on [plan-sheet](intent.md). The first step of the port ladder ([`harbour_stairs.py`](../../../../scripts/content/world/harbour_stairs.py)); editing - [`harbour_stairs_kasern.py`](../../../../scripts/content/world/harbour_stairs_kasern.py), tool M1 [`world_edit.py`](../../../../scripts/content/world/world_edit.py). No new texture: steps take `NW_HARBOUR_STAIRS_01` (in the `working-8` — `quay-4`).

## How built

| Part part | Construction | Size, cm | Volume or painted |
|---|---|---|---|
| stage | 8 on the march, the inner corners on the former ramp line | substep 28,1 (y `stairs-3` 26,7);  43,8 (upper march), 36,5–44,6 (lower), visible protrusion 21–29 (y `stairs-3` 33,3) | volume |
| step-stair | tilted back to 25°: top on 11 cm deeper than bottom; period-strip | 28,1 | volume |
| step-line | pellet | 4 | volume |
| parties | on the former ribs of the march: at the trapezoid of the lower march, the steps narrow down | — | volume |

The difference from `harbour_stairs.py`: there the march is parallelograms, here the lower march is a trapezoid, so each stage is put on a share of the path along each of the two sides, and U is on the sides. The square of the texture along the slope draws the 6 of the steps, and their 8: each step takes one painted period as a whole.

## What's made

Painted stage period (curled profile of six periods, top down the ramp): light step to the 0,42 period, stone step with seams to 0,75, dark line at its bottom to 0,89, further back edge of the next step. Each step takes its own period:

| Fringe | Period band | Median brightness of texel |
|---|---|---:|
| lapse | −0,14 … 0,36 | 57 |
| veil | 0,36 … 0,42 | — |
| step-stair | 0,42 … 0,86 (stitched stone and dark line at the bottom) | 38 |
| whole square (ramp) | — | 47 |

The first version put on the step of the light strip, as `stairs-3`. In the shadow of the wall, its strokes without seams were read with dark smeared marble, the lower march came out darker and colder than the ramp.

Light. The sun stands behind the stairs, and the steps of the lower march, facing the courtyard, lie in the shadow of the step above them. The map of shadows does not depend on the normal. Tests for Ryzen, median brightness from the courtyard, lower and upper march (`lightfix-1`: 51,1 and 47,2):

| Testing | Lower | Upper |
|---|---:|---:|
| vertical steps, their normal facets | 33,9 | 34,8 |
| vertical, normal ramp | 39,3 | 47,9 |
| vertical, normal ramp, step with a light edge (0,20 … 0,75) | 42,2 | 52,3 |
|  25° slope, normal ramp, step 0,25 … 0,75 | 51,4 | 50,3 |
| ** 25° slope, ramp normal, 0,42 … 0,86 (issued)** | **47,0** | **47,7** |

Therefore, the new faces take the normal ramp (the engine illuminates them, as the ramp illuminated), and the step is tilted back to 25° (top on 11 cm deeper than the bottom), like the old staircases erased: so the sun sees it. The baked light of the tops of the new steps puts the instrument M1: average of the four nearest peaks of the base.

## Cost

| Piece | Do | After | Δ |
|---|---:|---:|---:|
| `NEWWORLD/0_0` | 11 301 | 11 393 | +92 |

## Walking

 [`harbour-stairs-kasern-walk.bench`](../../../../scripts/content/harbour-stairs-kasern-walk.bench): the hero walks from the courtyard to the courtyard, to the top, and back; `pos` he writes where he's staying. The result is in [README](README.md).

## Concept

Editing bar in Blender: [concept.jpg](concept.jpg), render Eevee, original textures, no engine light.
