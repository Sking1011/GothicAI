# Volume of Khorinis's shingle roofs

Failures and edge of the `NW_CITY_ROOF_01` shingle on all roofs of the city. Pilots: Cabin failures B037 ([`harbour-roof-holes`](../harbour-roof-holes/intent.md), included in `working-8`) and the edge on the huts B031, B035–B037 ([`harbour-roof-edge`](../harbour-roof-edge/README.md)M2, not included). Design Sheet – [intent.md](intent.md), execution — [concept.md](concept.md). Accepted by the user in the game 2026-11-02 ("Accept"), included in the working content `working-10` ("Enable").

## Why

User, 2026-11-01: In test runs, roofs remain flat. There are two reasons:
- e2e  Ryzen is not available without our (content the default directory is empty and so intended);
- the real geometry was only on the pilot's huts, and on the rest of the shingle roofs five dips per square were drawn.

No elevation map in the engine, parallax - delayed step D4.  `roofs-8` normal map gives relief only with light. When asked whether to transfer the dips and edge to all the roofs of the gunn, the user replied: "Yes, we transfer.".

## Work completed

World edits [`city_roof_holes.py`](../../../../scripts/content/world/city_roof_holes.py) and [`city_roof_edge.py`](../../../../scripts/content/world/city_roof_edge.py), set `cityroofs-1`. They call pilot scripts with the city frame. New vs. pilot:
- dips are cut on each square of texture that lies on the ramp: large roofs carry several squares;
- failure without internal skin underneath (a house not included) gets a closed bottom of `OWN_ROOF_HOLE_DARK` at 30 cm. His color is the blackness of painted dips `roofs-8`;
- the gap from which after trimming the edge of the panel remains less than 60 %, or which extends beyond its triangles at the edge of the piece, remains drawn;
- rack and rafters lie only under the cut out part of the failure and do not go beyond their panel. First render showed bar over adjacent brothel stingray;
- the boundary of the piece is not the edge: the roof goes further in the next piece.

Pilot B037 and pieces of M2 the same scripts are reassembled into the same triangles UV materials (`world_edit.py compare`).

## Pieces

| Piece | Constructions | Triangles up to | after | Failures | closed-bottomed |
|---|---|---:|---:|---:|---:|
| `0_-2` | hut `HAFEN09` (south half) | 2 106 | 4 905 | 10 | 2 |
| `0_-1` | port huts, brothel, port tavern, Matteo shop | 17 784 | 37 673 | 105 | 5 |
| `0_0` | huts `HAFEN01`, `HAFEN02`, `FELLAN`, warehouse, `KARTEN` | 19 229 | 29 468 | 63 | 11 |
| `1_-1` | bosper and Gritta's house, Matteo's shop | 8 656 | 13 313 | 20 | 15 |
| `1_0` | house at B052 Market, City Tavern | 9 702 | 16 320 | 28 | 25 |
| everything | | 57 477 | 101 679 | 226 | 58 |

" Do - piece `harbour-volume-4`M2 in `0_-1` and `0_0`,  `stairs-3` ladder in `1_-1`, the rest are the base. A piece of `0_0` carries a ladder to the barracks, `1_-1` - the port ladder: in the set of their edits are in the same list as the roofs.

What's left is what it was:
- 34 the flops are drawn: cut by the edge of the panel more than 40 %, go beyond their triangles at the boundary of the piece or lie on the skate and fracture of the skate;
- 18 facets of `ROOF_01` face downwards - the lower side of overhangs at the warehouse (16) and in `0_-1` (2). They have no flops or edges;
- at the lighthouse (`-1_2`) the shingle lies only on the underside of the overhang, the roof on top of another material: the piece is not touched;
- 5 the slats and rafters are missed: on a bent ramp they would go over the shingle or through the bottom. The failures remain, however.

Crom: 107 cornices, 75 pediments, 668 end gontins. In a piece `0_0` margin2 and then the bottom of the sleeves was the following 10 cornice 8 inside-out. There's no one in the city set.

## First round of acceptance and correction

Blind pairs of `harbour-volume-4 | cityroofs-test-3`, filmed on Mac with one binary (Ryzen was occupied): huts - PASS in both orders, brothel, warehouse and port tavern — REJECT. Causes and what has been corrected (`cityroofs-test-4`):
- **Gonth is darker on 7–42 %.** The light of the vertices (`COLOR_0`) gave the new vertices `world_bpy.bake_light`: the average of the four nearest vertices of the base. On long triangles of large roofs, these are the tops of the walls and inner lining, and the shingle light came out 3,7 times darker than the base at the same point. Now the city’s edits themselves shine their peaks with the light of the original surface at this point (`world_bpy.SurfaceLight`, `keep_own_light`): the sheathing – its sheathing, walls, timber and edge – the shingle.  250–265 Roofing Corners by Piece: Our Light to Base Light at Same Point – Median 1,000, p5–p95 0,99–1,01.
- **The sky through the failure, rafted with fragments.** The failure at the skate and on the ray fracture cut through both triangles, although they lie at an angle. Now the neighbor of the panel is considered only a triangle in almost the same plane up to the same (level 4°). The bar is placed only if its top is under the shingle and the bottom is above the bottom of the failure.
- ** 1 and 6 were arguing with the conceived edge.** The bright stripe along the edge of the ramp at the original - a painted skateboard. The croc closes it deliberately: it was read with a new bar (M2default 9a). The wording is specified in [plan-sheet](intent.md#preservation-checklist).

Pilot B037chunks of M2 and the port staircase with the new scripts are reassembled into the same pieces, down to the colors and normals (`world_edit.py compare --full`).

## Second round (2026-11-02)

Couples `harbour-volume-4 | cityroofs-test-4`. After disclosure: huts - PASS (main detail and material better); warehouse - both reviewers blindly PASS, after revealing REJECT on P3 (a skate without ends: we do not touch it according to plan) and on the flat edges of a big failure; brothel — REJECT; port-tavour — REJECT.
- **Tone of gont (brothel, item 5).** The reason is normal: the original triangles they are smoothed (from the normal edge on average to 7°, 10 % of angles more than 33°), and the new triangles after the cut carried the normal edge. By the skate, the difference grew to 20–27 %. Now the cut skin and the top of the gontine take the smoothed normal of the original surface at their point (`SurfaceLight.normal_at`): the median divergence from the base of 0°, 90 % of angles are smaller 0,01°. On the `cityroofs-test-6` frames, the ratio of the shingle brightness "our / as now" - the median 1,000 at all angles (was 0,93–1,03).
- **Wind beam (port tavern, 6, one order of two).** The pediment has a voluminous wind beam, like a hut. The steps of the rows rise above the ramp at 2–3 cm and end at its inner edge, as is customary in M2. The camera stands at the pediment itself and looks almost along the slope: at this angle, the ends close the top of the beams. Second order saw the beam in place.
- **Redwood in dips (9 default, brothel and huts).** Reika and rafters - from the beam of the city `WOODBEAM_02`, the walls - the same beam, darkened to 30 %. Above the residential house, the gut glows through the veil 18 % warm light of the hearth. The original rake in the sink is painted with a gray old tree, and the failure is black. So does the accepted pilot B037.

![How is | ours now](vs-before.jpg)

![Next: How is | ours now](holes-close.jpg)

## Decision on the gut of failure

User, 2026-11-02: "It can't be dark like the original, because it's dark in texture. If there is light inside and we look from the outside inward, it will not be dark. We do it in a way that is logically correct". The gut remains as the accepted pilot: above the residential house you can see the illuminated gut, reika and rafters - the tree of the beams. Original blackness – light drawn in texture ([pipeline](../../../../docs/remaster-pipeline.md), "spirit of the original, contemporary performance"). Reviewers’ comment on 9 default does not apply to the gut of failure: [default 9](../../../../docs/remaster-defaults.md) is clarified.

## Acceptance

The user looked at the pairs "as | is now ours" and close to ([higher](#second-round-2026-11-02)) and replied: "I accept" (gate `ingame`, 2026-11-02). The cut on the huts B031, B035–B037 in pieces of `0_-1` and `0_0` urban set - the same what [`harbour-roof-edge`](../harbour-roof-edge/README.md) (M2): the city edits it with the same script instead of M records2.

As in the previous edits of the world (`harbour-roof-holes`, `harbour-stairs-kasern`), backup of the source is not: the source is scripts and the `world-edits.jsonl` registry in git, the pieces are reassembled from the database.

## Enabling

User, 2026-11-02: "Include". `working-10` = `working-9` without `stairs-3` and `roofholes-2` (their pieces `1_-1` and `0_-1` city set builds anew with roofs) plus `roofhole-materials-2` and `cityroofs-1`; staircase to the barracks from a piece of `0_0` ([`docs/remaster-pipeline.md`](../../../../docs/remaster-pipeline.md), magazine).

## Cost

C.C1 on Ryzen, `harbour-volume-4 → cityroofs-test-3`Port and market, A B B A ([report](../../../performance/2026-11-02-content-cost/harbour-volume-4-vs-cityroofs-test-3/report.md)):

| Place | Δ p50 | Δ p95 | Triangles/frames | The challenges of drawing |
|---|---:|---:|---:|---:|
| port | −0,19 % | −1,99 % | 1 021  1 082 thousand. (+6,0 %) | 73,1 → 73,1 |
| market | −0,20 % | −0,22 % | 957  1 002 thousand. (+4,7 %) | 71,3 → 71,3 |

The verdict is "in the noise" in both places.  `cityroofs-test-3` has more triangles on 8 than the final set, with the same materials, so the final set is no more expensive. It was frozen after the correction [kaifaty/GothicAI#752](https://github.com/kaifaty/GothicAI/pull/752): before him C1 I wasn't going to anyone's `perf_content.py` squandered `ryzen-build.sh`.
