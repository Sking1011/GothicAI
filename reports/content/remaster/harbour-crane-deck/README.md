# Flooring of port cranes

Step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan)Crane "flooring edges", 2026-10-30. Design Sheet – [intent.md](intent.md), execution — [concept.md](concept.md). Not included: waiting for the reception and gate of the user on the block.

![Original | is ours: C crane with promenade, corner decked near](vs-original.jpg)

## Why the taps

There are no wooden berths in the port: the embankment and the pier to the ship are stone. `HARBOUR_WOOD_IRON_01` ("iron boards") in the port on four wooden cranes; the most visible part is the boardboard crane. His edge and his pads and made. The lead session confirmed the replacement 2026-10-30; the silhouette and size of the cranes do not change, this is the main detail.

## Work completed

[`crane_deck.py`](../../../../scripts/content/world/crane_deck.py) — editing1 crane-wise:
- boards face on 3 cm behind the side of the plate, thickness 8 cm, under them shadow; corners closed by wedge;
- at the ends and cut corners - the ends of the boards: each painted board (1,1 m) there - four boards in 26–30 cm with a slit 2 cm (3 cm on the painted seams), each has its own flight (still 0–4 cm), its own thickness (7,2–8,7 cm) and its section of annual rings `NW_NATURE_BARKRINGS_02`; corner boards hold the edge line;
- four painted overlays rise by 2 cm above the boards and end with the end at the edge of the plate.

Floorings A and B lie across the boundary of the pieces: editing reads them from adjacent chunks of the base via the new `ctx.base_chunks` tool M1.

 `harbour-volume-1`: Parts of `working-8` and `cranedeck-1`.

## Cost

| Piece | floor | Do | After | Δ triangles |
|---|---|---:|---:|---:|
| `NEWWORLD/-2_-2` | A | 7 099 | 7 395 | +296 |
| `NEWWORLD/-2_-3` | edge B | 15 457 | 15 493 | +36 |
| `NEWWORLD/-2_-4` | B | 898 | 1 150 | +252 |
| `NEWWORLD/-1_-1` | C | 1 301 | 1 597 | +296 |
| `NEWWORLD/-1_0` | D | 1 556 | 1 852 | +296 |

Frame time: C1 port for three-motion M2 together (`working-8 → harbour-volume-4`) — Δ p95 −0,05 %, in noise, +16 thousand triangles per frame (+1,3 %) ([report](../../../performance/2026-10-30-content-cost/working-8-vs-harbour-volume-4/report.md)).

## Acceptance

Blind pairs `lightfix-1 | наше`, orders `order-1` and `order-2` (outside git):
- `~/.local/share/gothic-ai/remaster/harbour-crane-deck/reviews/r4-deck-mid/`
- `~/.local/share/gothic-ai/remaster/harbour-crane-deck/reviews/r4-deck-close/`

Second acceptance (`r3l-*`): `crane-far` PASS, `deck-mid` is controversial (REJECT | PASS), `deck-close` REJECT in both orders – the P1 property "the ends of the boards are visible" is not fulfilled.

Footage: `~/.local/share/gothic-ai/remaster/harbour-crane-deck/captures/{original,harbour-volume-1}/`. The `crane-a` camera (crane A at the ship) is removed, but the flooring there is in the shadow of the ship - there is no package on it.

## Refinement after the first admission (2026-10-30)

On the points of preservation, decking passed in all six verdicts, the property of P1 "the ends of the boards are visible" close - none of the three reviewers the edge of the edge carried a strip of board stretched in height into cold vertical strokes, and in 6,6 cm from the cut corner the seam was cut through. Now the edges of the edge have their own sweep (side - board to scale, end - compressed board), the ends of the boards are diluted on 2 cm and act in their own way, at the angles of the seams there are no seams. Couples are removed against `working-8`.

## Refinement after second reception (2026-10-30)

The edge was read by a separate dressing board along the perimeter with a fiber along the edge; the junction on the cut corner did not converge (the end sticks out with a bar); bending the lining through the edge gave dark hooks and a strip on the painted rack; the top of the edge was a bare brown tree. Now:
- ends - separate boards with end rings, slits and different takeaway (see above);
- the corner boards hold the edge line and converge with the wedge, the wedge has its own sweep;
- linings are not bent;
- the top of the edge takes the board in 8 cm from the edge where the moss.

In the shadow of the crane, the ends are weakly visible: with a 1–1,5 cm slit, the joints on the `deck-close` frame were lost, so the slit 2 cm and the removal to 4 cm.

## Third reception (2026-10-30)

Third acceptance (`r4-deck-close`, `r4-deck-mid`): all four verdicts contain the points of preservation — PASS; both pairs are controversial because the P1 property in our "frame" is yes in only one order. The moderator adopted flooring.

## Known residues (adopted, not repaired)

- the edge bar closes the top of the painted pillars on the side of the plate;
- the ends of the boards are read in one of two order (`r4-deck-close`, `r4-deck-mid`: the property of P1 in our frame - yes in `order-2`, no in the image `order-1`).

## What's controversial

- Drawn board with a width of 1,1 m on the ends - four boards: on top of the picture is not divided, on the end you can see four ends.

- Overlays: by the name of the textures - iron, according to the figure - brown stripes with nails. The volume of 2 cm is read both; colour.
