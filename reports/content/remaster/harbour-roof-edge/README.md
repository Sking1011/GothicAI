# The edge of the harbour hut roof

Step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan), 2026-10-30. Design Sheet – [intent.md](intent.md), execution — [concept.md](concept.md). Not included: waiting for the reception and gate of the user on the block.

![Original | is ours: B037 hut front, cornice close, pediment](vs-original.jpg)

## Work completed

[`roof_edge.py`](../../../../scripts/content/world/roof_edge.py) — editing1 hut-piece B031, B035–B037:
- **cornice:** each gontina of the lower row - its bar with its uneven end, at the seams and the lines of the ends of `roofs-8` (the layout is the same bake, [`roof01-shingles.json`](../../../../data/content/world/roof01-shingles.json)); thickness 2,2–3,2 cm on a bake, fly out behind the frontal board 3–6 cm, under them the starting row 1,8 cm with seams indiscriminately;
- **fronton:** saw-fin wind-beam; they don't go in the beam, it stays open;
- the ends are a darkened beam of the walls of the sinks, the top is the shingle itself.

In the first shot, the edge was read with a bright new bar. The reason is not the ends: the `roofs-8` square on V ends with a skateboard, and on the eaves (V 1,013–1,021) its strip is visible on 5–9 cm. Now the end gontins lie on top of it, and the ends lie on top of it with a dark end fibre. Packages collected from the second shoot.

 `harbour-volume-2`: `working-8` parts where `roofholes-2` is replaced by `roofedge-1` and dips materials `roofhole-materials-1`. A piece of `0_-1` in it - dips and edges together, on the registry.

## Cost

| Piece | Do | After | Δ triangles |
|---|---:|---:|---:|
| `NEWWORLD/0_-1` | 13 360 (flop-twisted) | 17 784 | +4 424 |
| `NEWWORLD/0_0` | 11 301 | 19 137 | +7 836 |

Frame time: C1 port for three-motion M2 together (`working-8 → harbour-volume-4`) — Δ p95 −0,05 %, in noise, +16 thousand triangles per frame (+1,3 %) ([report](../../../performance/2026-10-30-content-cost/working-8-vs-harbour-volume-4/report.md)).

## Acceptance

Blind pairs `lightfix-1 | наше`, orders `order-1` and `order-2` (outside git):
- `~/.local/share/gothic-ai/remaster/harbour-roof-edge/reviews/r4-front/`
- `~/.local/share/gothic-ai/remaster/harbour-roof-edge/reviews/r4-huts-east/`

Second Acceptance (`r3l-*`): Roofing accepted by the lead session - 6 PASS, both REJECT framed `lightfix-1`. The details below are fixed, `eave-close` and `verge-close` are not reshooted into packets (frames in `captures/` new).

Footage: `~/.local/share/gothic-ai/remaster/harbour-roof-edge/captures/{original,harbour-volume-2}/`.

## Refinement after the first admission (2026-10-30)

Couples are now filmed against `working-8`, not the pure original: `roofs-8` and `roofholes-2` failures have already been accepted, the reviewer sees only the edge. Three finds:
- the gable steps went to the wind beam and narrowed it twice on the frame: now they end at its inner edge;
- light line on the eaves: the top of the end gontins took the bottom of the square, where a skate board is drawn to V 0,994; now - gontins higher (V 0,93–0,97). A light stripe along the eaves is also in `working-8` (the same board on the panel), we have it covered by a shingle;
- the slit with an orange lumen at the front is also in `working-8` - It's a failure `roofholes-2`, editing M2 she's not touched.

## Refinement after second reception (2026-10-30)

- **Black seam at the wind beam.** This is the side of the wedge of a row in the shadow: the wedge descended to the next row to 0,8 cm, and the sides of the rows merged into one line, in 93–95 % of columns on the `huts-east`. Now the wedge descends to zero, side in the tone of the shingle, the teme is only the end of the row. On `huts-east` along the seam of dark (< 20) columns 80 % instead of 95 %, longest 56 px instead 97;  `lightfix-1` — 13 % and 17 px.
- **Light thread over the ends.** The painted skateboard (up to V 0,994) was visible on those eaves where the edge of the square does not reach the V = 1: the cover was considered only for the first time V = 1. Now it's coming from V 0,994. The top of the cornice comes out of the slope, and does not lie above it at 3 mm.
- **Sparks at the joints.** In the gap between the gontins was visible a gap over the starting row: he had no top. Top added.
- **The ladder by the beam of the right hut.** The pediment wedge began over the ramp at 3 mm and flickered with it in the distance with dotted. Now he's coming out of the stingray on 4 mm underneath.

## Third reception (2026-10-30)

The third method (`r4-front`, `r4-huts-east`) and the second in the other angles lead session accepted roofing - `r4-huts-east` PASS, `r4-front` controversial (REJECT in `order-2` framed `lightfix-1`).

## Known residues (adopted, not repaired)

- light-cut horn-and-shoot right-hand-beam (`front`);
- the face of the ends on the cornice carries the texture of the shingle's face, not the end fiber;
- dark seam under rows on the pediment - shadow at the end of each row, with tears, but darker than that of `lightfix-1`.

## What's controversial

- The skates are untouched: there is a skateboard drawn.
- The seam of the wind beam was darker than that of `lightfix-1`: now it is a shadow at the end of each row, with tears.
