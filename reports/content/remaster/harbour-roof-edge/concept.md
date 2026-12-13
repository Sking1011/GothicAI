# Concept: Crop of the shingle roof of the port huts

Asset `harbour-roof-edge`. It is based on [plan-sheet](intent.md) and [city-biblioth](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter). There is no new texture: the top of the end gontins is `roofs-8` shingle, the ends are the material of the walls of the dips. Geometry correction – [`roof_edge.py`](../../../../scripts/content/world/roof_edge.py), instrument M1 [`world_edit.py`](../../../../scripts/content/world/world_edit.py).

## How built

Roof of the self-constructed: a crushed spruce gontina on a crate, the cornice has a double row, the extreme gontins of the pediment lie on the wind beam. The roofer releases a shingle behind the board so that water does not flow on it.

| Part part | Construction | Size, cm | Volume or painted |
|---|---|---|---|
| cornice | each gontina of 0 series is its bar to its end; baking end uneven, down the baking line; the top starts on a 1 cm inside the strip of the skateboard and lies on a 0,3 cm above the ramp | thickness of 2,2–3,2 (from baking), departure beyond the edge of 3–6, 0,6–1,6 slits at the seams of the baking | volume |
| launcher | squirt hoodins, stitches mid-guntine; it is closed from above, in the gaps between the gontins it is visible, and not a lumen | 1,8; end on 1,5 behind | volume |
| row-end frontal | each row of wedges: the end of the thickness of the gown, to the next row comes to naught; leaves the field for 4 cm to the edge and ends on the inner edge of the wind beam; side of the wedge - a shingle of the same row, bent through the edge, dark only the end of the row | without departure: the beam remains open | volume |
| field-stitch | like `roofs-8` | — | painted, unchanged |
| skate | skateboard | — | painted, unchanged |

The ends and crevices coincide with the ones drawn: the layout is taken from the same baking (`shingle_bake.py layout --seed 1`), the check is that the lines of the ends of the 1 and 2 rows over the `roofs-8` albedo lay exactly.

## Materials and weathering

- **gonth.** Same one `roofs-8`. The top of the end gontins takes the gontins of the 0 series at 3–7 % square above V = 1 (skating board drawn to V 0,994): the square on V ends with a skateboard, and on the cornice (V 1,013–1,021) because of this, a light strip of the board with a width of 5–9 cm. It was read by a bright new bar on the edge on the first shoot; now it's being covered by gontins.
- **Up by the eaves** comes out of the ramp on 0,4 cm under it, and does not lie above it on a hair: on the hair he flickered with a ramp in the distance with a dotted. It covers the painted skateboard on all the eaves where it is visible (the edge of the square from V 0,994), and not only where the cornice is behind the ridge V = 1.
- **Ends** — ends, sides at the slits and bottoms of the gontins - material of the walls of the `OWN_ROOF_HOLE_WALL` ([`roof_hole_shade.py`](../../../../scripts/content/world/roof_hole_shade.py)) dips: the `timber-7` beam, darkened to 30 % linear color, fiber along the edge. The end fibre of the shingle in dampness is darker than his face. Shading of the ends gives the engine, there is no painted shadow on (them lesson of the port staircase: the painted shadow on the real edge doubles). The side of the row on the pediment is a long fiber, not the end: dark it went solid black contour along the wind beam (second reception), now it is in the tone of the shingle.

## Cost

Triangles in a piece (sparkling `world_edit.py`):

| Piece | Huts | Until it's edited | After | Δ |
|---|---|---:|---:|---:|
| `NEWWORLD/0_-1` | B031, B037 | 13 360 (flop-twisted `roofholes-2`) | 17 784 | +4 424 |
| `NEWWORLD/0_0` | B035, B036 | 11 301 | 19 137 | +7 836 |

Total +12 260 triangles.

## Concept

Concept - a bar editing in Blender (user decision 2026-10-21 for materials from parts): [concept.jpg](concept.jpg), render Eevee with albedo `roofs-8`, without cards and without engine light. On the left is the B037 cornice, on the right is the gable.
