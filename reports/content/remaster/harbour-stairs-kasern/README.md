# Stairway from port to barracks

Step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan), Stairway "to the barracks (`HARBOUR_STAIRS_01`piece 0_0)", 2026-10-30. Design Sheet – [intent.md](intent.md), execution — [concept.md](concept.md). Approach — [port-stairs](../../2026-10-harbour-stairs/README.md). Not included: waiting for the reception and gate of the user on the block.

![Original | is ours: from the courtyard, the lower march, the upper march from the site](vs-original.jpg)

## Why is this ladder

`HARBOUR_STAIRS_03` there is no port: it stands only at the portal of the temple in the lands of the trolls, outside the quarter.  2026-10-30 session: name in plan - error; do the `HARBOUR_STAIRS_01` ramp on `NW_CITY_HABOUR_KASERN_07` in the same way and with the same height and depth of the steps as `stairs-3`.

Other ramps `HARBOUR_STAIRS_01` without steps in the port (not made): piece `0_0` at `NW_CITY_HABOUR_KASERN_19` (13 m²) piece `1_0` at `NW_CITY_HABOUR_KASERN_20` (13 m²)  `0_-1` piece in the `S:SCHMIED` (3 m²).

## Work completed

[`harbour_stairs_kasern.py`](../../../../scripts/content/world/harbour_stairs_kasern.py): two marches on 8 of real steps instead of ramps, chamfer 4 cm, lower march - trapezoid, like the original.  28,1 cm - closest to the first staircase (26,7) when climbing the 2,25 m march; lapse 36–45 cm (first 33,3): removal of the march - original. The 6 steps on the march are drawn, so each step takes one painted period: the stepping is its light strip, the stepping is a stone strip with seams. Steps tilted back to 25°, new faces illuminated by normal ramp.

 `harbour-volume-3`: Parts of `working-8` and `stairskasern-1`.

## Walking

[`harbour-stairs-kasern-walk.bench`](../../../../scripts/content/harbour-stairs-kasern-walk.bench), Ryzen, step on the `KASERN_06 → 07 → 08` points and back:

| Point | Original (Randus) | Our (steps) |
|---|---|---|
| courtyard | 1871 300 4609 | 1871 300 4609 |
| playground | 1709 525 5426 | 1616 525 5590 |
| top | 2218 750 5798 | 2371 750 5858 |
| back-pad | 1515 525 5303 | 1612 525 5375 |
| backyard | 2006 300 4348 | 1968 300 4326 |

The heights are the same: steps on 28,1 cm with tilted steps the hero goes up and down. The geometry of the third revision is the same (tilt 25°, 8 steps), only the sweep and normals changed, so walking was not repeated.

## Cost

| Piece | Do | After | Δ triangles |
|---|---:|---:|---:|
| `NEWWORLD/0_0` | 11 301 | 11 393 | +92 |

Frame time: C1 port for three-motion M2 together (`working-8 → harbour-volume-4`) — Δ p95 −0,05 %, in noise, +16 thousand triangles per frame (+1,3 %) ([report](../../../performance/2026-10-30-content-cost/working-8-vs-harbour-volume-4/report.md)).

## Acceptance

Blind pairs `lightfix-1 | наше`, orders `order-1` and `order-2` (outside git):
- `~/.local/share/gothic-ai/remaster/harbour-stairs-kasern/reviews/r4-stairs-yard/`
- `~/.local/share/gothic-ai/remaster/harbour-stairs-kasern/reviews/r4-stairs-close/`
- `~/.local/share/gothic-ai/remaster/harbour-stairs-kasern/reviews/r4-stairs-landing/`

Second reception (`r3l-*`, 25° slope, light band on the stepping): REJECT in all three angles, in both orders.

Footage: `~/.local/share/gothic-ai/remaster/harbour-stairs-kasern/captures/{original,harbour-volume-3}/`, walking — `…/walk/`.

## Refinement after the first admission (2026-10-30)

The stairs are rejected from the courtyard: the lower march is 23 % darker than the original, the steps are almost black and cold. Vertical step in the shadow of the wall sees half the size of the sky as the sloped ramp. Now the steps are tilted back to 25° (top on 11 cm deeper), visible lapse of 21–29 cm. Light of the peaks (`COLOR_0`) the steps are now put by the instrument M1 from the adjacent tops of the base; before the correction of the export, the whole piece, except for the first material, came out with a white light, and the tone of all three edits was judged by the wrong light. Pairs removed against `lightfix-1` (`working-8` with corrected light).

Tone from the yard (median brightness L and b/r, frame `stairs-yard`):

| Variant | Lower march | Upper march |
|---|---|---|
| original (ramp) | 53,1; 0,69 | 50,8; 0,74 |
| `lightfix-1` (ramp, `working-8`) | 51,1; 0,68 | 47,2; 0,74 |
| vertical steps first (acceptance) | 40,8; 0,74 | 51,8; 0,73 |
|  15° substeps, 8 cm (chamfer sample) | 43,8; 0,71 | 55,8; 0,70 |
| ** 25° substeps, 4 cm (chamfer issued)** | **46,4; 0,74** | **58,1; 0,69** |

The lower march stands in the shadow of the wall, the upper one in the sun: the slope lifts both, the lower one remains 12,6 % darker than the original, the upper one comes out 14 % lighter. The real steps don't get up here; tone question.

## Refinement after second reception (2026-10-30)

The lower march came out cold and dark, the upper one is lighter, on the steps of the streams "- wet marble". The step took a light strip of the period: its horizontal strokes without seams in the shadow of the wall and were read with marble. Now each step takes its painted period: the step is a light strip, the step is a stone with seams and a dark line at the bottom ([concept.md](concept.md#whats-made)).

The vertical steps requested by the host session have been checked and not toned: the sun stands behind the stairs, the steps of the lower march lie in the shadow of the step above them, and they are not brightened by either normal or a strip of texture. Samples in [concept.md](concept.md#whats-made). Issued: slope 25°, normal ramp, stone strip on the stepping stone.

Tone (median brightness L and R−B):

| Frame | March | `lightfix-1` | Ours | Δ L |
|---|---|---|---|---:|
| `stairs-yard` | lower | 51,1; 18 | 47,0; 16 | −8 % |
| `stairs-yard` | upper | 47,2; 13 | 47,7; 14 | +1 % |
| `stairs-close` | lower | 50,6; 21 | 50,6; 20 | 0 % |
| `stairs-close` | upper | 53,6; 20 | 51,2; 19 | −4 % |

## User decision (2026-10-30)

Third acceptance (`r4-*`): `stairs-landing` PASS, `stairs-close` is controversial `stairs-yard` REJECT in both orders: from the yard our staircase is darker than the one in the sky 13–16 %. The user accepted as is: "Accept as is (recommended)". The shadow on the steps is an honest consequence of the volume; ±10 % tone threshold for these steps in place of the drawn steps does not apply ([decisions.md](decisions.md)).

## What's controversial

- The steps are tilted back on 25°, although the lead session requested vertical: verticals do not pass in tone (see above).
- New faces are illuminated according to the normal ramp: under the sun, the step and the step of one march are illuminated equally, and the volume is given by the silhouette, the shadows of the steps and the painted period.
