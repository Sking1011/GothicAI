# Original idea: Volume of Khorinis's shingle roofs

Asset `city-roof-volume`: Accepted dips ([`harbour-roof-holes`](../harbour-roof-holes/intent.md), hut B037) and the edge of the shingle ([`harbour-roof-edge`](../harbour-roof-edge/intent.md), cabin B031, B035–B037) on all roofs `NW_CITY_ROOF_01` township. Sources:
- geometry and UV are chunks of the world `NEWWORLD/0_-2`, `0_-1`, `0_0`, `1_-1`, `1_0`, `-1_2` (lighthouse), block census [`census.csv`](../../2026-10-harbour-house/census.csv);
- lapses - `data/content/world/roof01-holes.json`, the layout of the gontins - `data/content/world/roof01-shingles.json` (both removed from our `roofs-8`);
- scenarios - `scripts/content/city-roof-volume.bench` scenario [camera](cameras.json).

The original frames are not provided to the generator; the piece of the world is governed as a (derivative the user's decision 2026-10-24).

## Setting

- Gonte `ROOF_01` lies on the poor and old buildings of the lower city: port huts, brothel, port tavern, Matteo's shop, Bosper and Gritta's house, house near B052 market, city tavern, port warehouse ([plan-sheet](../city-roofs/intent.md), [art-bible](../../../../docs/khorinis-art-bible.md)). The `ROOF_04` slate of the upper quarter, town hall and sheds of shops is not included in this asset.
- The texture is one for all these houses, so its five dips per square are drawn on each: in the original, all the roofs of the shingle have the same "brass" poverty.

## Main feature

Failures at the site of the fallen gontine and the thickness of the shingle on the edge. Census of the pieces (`clusters.py`, 2026-11-02):

| Construction | Piece | Gaunt, m² | Interior skin under the shingle |
|---|---|---:|---|
| port-hut (`FISCH`, `HAFEN01`…`11`) | `0_-1`, `0_0`, `0_-2` | ≈ 1 200 | eat each |
| brothel (`PUFF`, B032) | `0_-1` | 407 | eat |
| port-tavour (`HAFENKNEIPE`, B034) | `0_-1` | 246 | eat |
| matteo shop | `0_-1`, `1_-1` | 243 | eat |
| warehouse `KARTEN` (B035) | `0_0` | 650 | part of it: two stingrays don't have it |
| house of Bosper and Gritta (B048) | `1_-1` | 355 | eat |
| market-house B052 | `1_0` | 355 | no, no, no, no |
| town-tavern (`STADTKNEIPE`, B053) | `1_0` | 295 | eat |
| lighthouse (B023) | `-1_2` | 16 | the sleeve is only on the underside of the overhang: do not touch |

Ground in these pieces 3 752 m². The gaps are five squared, the largest is about 1,5 × 1,6 m on the hut. On large roofs, one stingray carries several squares, and dips stand on each.

Outside the city `ROOF_01` it is located on two forest huts (`GRPWALDHUETTE01/02`chunks `8_-2`, `10_-4`, 168 m²): it's different district, they're not in.

## Silhouette and proportions

Do not change: stingrays, skates, cornice and pediments remain the same peaks. The failure is cut inside the triangles of the roof. Cromka - the ends of the gontins on 3–6,5 cm behind the edge of the ramp, at the pediment - the steps of the rows ([edge-sheet](../harbour-roof-edge/intent.md#silhouette-and-proportions)).

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| failure painted plane-plane | restriction | we cut the real, drawn contour, as on B037 |
| black-hole | limitation: Light drawn in texture | in the dip you can see what is below it, illuminated as it is illuminated (user decision 2026-11-02): above the residential - the inside of the house through the veil 18 %, as on B037, the rake and the rafter - the tree of the beam in the light of day; where there is no skin and the house does not enter - closed bottom on 30 see: a deep attic, where light only gets through the failure itself |
| slack and rafter in failure | design | real, 10 × 4 and 16 × 20 cm |
| places and failures | design | same: the outline is taken from the texture, on each square of the ramp |
| edgeless | restriction | squirts and starter rows, like huts |
| equal poverty in all the roofs of the hornet | design | we don’t "fix" the richer house: the dips are where the original draws them |

## Ambiguities resolved by our own design

- The gut of a failure over a residential building. User, 2026-11-02: "It can't be dark like the original, because it's dark in texture. If there is light inside and we look from the outside inward, it will not be dark. We do it in a way that is logically correct". Warm tree and home light in failure is not a 9 default, but what is seen in a real hole.
- The bottom of the failure where there is no inner skin under the shingle. In the original, failure is a black spot. A through hole would show the sky through the house, so the bottom is closed at a depth of 30 cm (the thickness of the roof of the huts is 15–55 cm). Bottom Color – median blackness of painted `roofs-8` dips: linear brightness 0,0019, warm.
- The failure that extends beyond its triangles at the boundary of a piece of the world remains painted.
- The bright smooth strip along the edge of the ray at the original is not a building board, but a skateboard painted on the edge of the square of texture: on the cornice and pediment it can be seen on 5–9 cm. Crom M2 she closes it with the ends of the gontine on purpose - it was read with a new bar ([default 9a](../../../../docs/remaster-defaults.md), [hut-side](../harbour-roof-edge/README.md)). The gable wind beam is a separate volumetric beam `WOODBEAM_02`, it remains open.

## Contrasts to preserve

- Poor but residential roof: there are failures, but the roof holds. A hole is no bigger than painted.

## District rules

- P1P2 [art-bible](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) - for port huts, like in a pilot.
- Oh1 The texture of the shingle is general and does not change; the ends and walls of the sinks take a dark beam `OWN_ROOF_HOLE_WALL`.

## Preservation checklist

1. The silhouette of the roof along the sky line - skates, skates, cornice line and pediments - on 1 and 2 are the same? Do not count the thickness and ends of the gontins at the very edge: about them the properties of P3 and P4. If not, where is different.
2. The failures in the shingle on 1 and 2 are in the same places and the same size within the limits (of the scoring ±20 %)? If not, which ones are different.
3. The number of dips on the visible slope on 1 and 2 is the same? Name both numbers.
4. The failure on 1 and 2 is noticeably darker than the shingle around? If not, where is it lighter than the shingle.
5. The ghound around the dips - rows, moss, color - on 1 and 2 are the same: the roof is neither lighter nor cleaner?
6. Wind beam gable - a volumetric beam along the edge of the ramp - on 1 and 2 at the same place and the same width? Do not consider the light stripe on the very edge of the ramp: about her property P4.

## Properties of our frame

P1. The failure reads like a real hole: you can see the thickness of the roof and the depth, the rake and the rafters - three-dimensional beams, not a painted spot.
P2. The failure does not shine brighter than the shingle and through it you can not see the sky outside the house.
P3. At the edge of the roof is visible thickness: the ends of the gontins with cracks on the cornice, the steps of the rows on the pediment, and not one smooth bar.
P4. The edge is not lighter than the shingle next to: there is no bright new bar along the edge.

## Deviations

No. The gaps and edge are the volume where the original drew it on the plane ([world-plan](../../../../docs/world-detail-plan.md#rules)); the closed bottom is the same blackness as the one painted.
