# The original idea: tackle port

 `harbour-rigging` Asset, Item Set, 10 [line](../../../../docs/remaster-pipeline.md#rework-queue) String, M Step3 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan).

Sources:
- original footage – 34 camera survey, `~/.local/share/gothic-ai/remaster/harbour-rigging/survey/original/`, noon;
- geometry – mixtures of the `meshes/<ВИЗУАЛ>.glb` base: dimensions, triangles, materials in parts;
- positions - `worlds/NEWWORLD/vobs.json` base;
- textures – `original_view.py` in native size.

The original frames and textures are not provided to the generator.

## What's in the kit

Port Items That Wear Line Textures 10. Substitution - by name of visual through `meshes/meshes.json`.

| Visually | Purpose | Copies in NW /in port | Dimension, m (w x d x in) | Triuge of the original |
|---|---|---:|---|---:|
| `NW_HARBOUR_CRATE_01` | box | 105 / 46 | 1,2 × 1,0 × 1,0 | 12 |
| `NW_HARBOUR_CRATEPILE_01` | pile | 132 / 95 | 3,07 × 2,10 × 2,87 | 135 |
| `NW_HARBOUR_CRATEBROKEN_01` | smashed-box | 92 / 14 | 1,2 × 1,0 × 1,0 | 152 |
| `NW_HARBOUR_ROPE_01` | rope-cove | 47 / 37 | 1,78 × 2,92 × 0,47 | 177 |
| `NW_HARBOUR_CANON_01` | gun carriage | 17 / 14 | 0,99 × 1,79 × 0,98 | 382 |
| `NW_HARBOUR_FISHINGNETBIG` | net-heap | 53 / 40 | 2,33 × 3,09 × 0,43 | 62 |
| `NW_HARBOUR_FISHINGNETSMALL` | net-heap, small | 19 / 9 | 1,50 × 1,72 × 0,38 | 62 |
| `NW_HARBOUR_FISHINGNET_01` | net-dryer | 7 / 5 | 5,76 × 8,78 × 4,53 | 1 030 |
| `NW_HARBOUR_IRONROPEHOLDER_WROPE_01` | rope-boat | 3 / 3 | 1,10 × 0,83 × 0,97 | 162 |

Dimension - along the axes of the mesh: width - X, length - horizontal axis glTF Z, height — Y.

The same textures lie in the intersection of the world. This is a paladin (ship `-2_-2`, `-2_-3`):
- rigging `ROPE_01` — 1 230 m²;
- `ROPEWALL_01` — 170 m²;
-  `CANON_01` — 65 m guns²;
- ports `CANONHOLE` — 26 m²;
- crates in hold `WOODCRATE_*` — 300 m².

More ropes of the C and D cranes and `CANONHOLE` grilles in pieces of `0_0`, `0_1` and `1_0`. The same textures are worn by other objects: `CANON_01` — 157 candles, `ROPE_01` – boats and tents. The world's mess in this step does not change, textures by name are not replaced. Why - in the section "Ambiguities".

## Setting

Port of Khorinis: embankment on retaining wall, warehouses, shipyard, paladin ship, near poor quarter. Fishermen, porters and sailors work, the ship is guarded by paladins. The cargo lies right on the rocks. Everything raw, tarred, smells like fish ([art bible, port](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)).

Items stand in groups, player walks past in 3–10 m:
- **beachside** (−5 600, 190, −5 300): the gun looks out into the sea, next to the bay of rope and piles of boxes. In the sun by day. Stone slabs gray-brown with moss in the seams: medium `#564C36`, light `#6C644A`, dark `#413523`;
- **fishing-corner** (−8 100, −200, −5 900): box, broken boxes, heap of nets, bay, rack with nets, bags, torch;
- **tap C** (−1 300, −130, −3 100): net rack, rope bucket, box piles, gun;
- **warehouses and huts**: pile of boxes, bays, small heaps of nets near the walls; bait-box (5 500, 310, −6 000);
- **ship**: on deck and in the hold - guns, piles of boxes, bays, a heap of nets. He's in the shadows, so we're shooting footage on the waterfront.

## Main feature

Every subject has its own.

- **Box** — board-box; frame and board drawn. The design of the box is accepted by the user 2026-10-21, the 2 variant: ends and rope handles ([port-box](../../2026-10-crates-redesign/README.md)).
- **Lots of boxes** — a pile of 10 boxes of three sizes (about 1,1, 0,85 and 0,6 m) in three tiers: six on the ground, two on the second, two on the top - on the places of the original boxes. Boxes are shifted and turned, the pile fills the entire spot 3,1 × 2,9 m, the top 2,1 m. Where the original has a box, there is ours.
- **Broken box** — box of the same size, without a lid, inside you can see the walls and the bottom. The end that in port looks at the player is broken by a V-shaped breach with the torn edge of the boards. The original has a U-shaped fracture, up to a third of the height; he has a long wall and a deep bottom. We have one broken wall, the one that you can see from the usual angle.
- **ropeway** — hill laid thick-roll rope 1,8–1,9 m, height 0,47 i.e. about a quarter of the diameter; slopes of the steps of turns, the top is flat about half the diameter. The bay is shifted to one end of the size, the long end goes with its tail on the ground at 0,75 m, the short one at 0,25 m in the other direction. The rope is ochre, in the frame is slightly darker than the pavement: lightness L 62–74 with a bridge 73–86 (acceptance measurement);  `#4C3D25` mean, light `#7C613A`.
- **Gun** — black-iron barrel about 1,55 m:
  - octahedral, narrows to the muzzle, at the muzzle of the tube;
  - vingrad;
  - vent doule-end.
  
  The trunk lies on a low ship carriage of boards on four solid wheels, behind the tail of the carriage. The barrel is up on 5–8°. The trunk in the frame `#323127`, the carriage `#25241A`: dark, greenish from dampness.
- **The worm of the net** (the final set is not included, remains the original: the user's decision 2026-10-30, [journal](decisions.md); the idea - for the future line of the plan) - a low dense dome of the node network 2,3 × 3,1 m at a height of 0,43 m in the middle (about 1/7 length) small - 1,5 × 1,7 × 0,38 m. Cell - by frame, not by scan. The network pattern period in the original frames is smaller than that of our heaps with the 8,6 and 5,2 (see the scan) in 1,7 time-in `net-close`in 1,5 - `fishers-mid`in 1,3 - `hut-yard`. According to the original and its texture (24 cells per tile) - 4,3 cm for a large heap and 2,6 cm for a small one; in the frame around 5 and 4 cm. The edge lies on the ground, at 0,7 radius, the network rises steeply to the plateau, in the middle - the crown. The outline is soft and uneven. The middle is a network of several layers, not a smooth shell. To the edges through the net, you can see the earth. The same visual hangs on the walls inside houses as decoration.
- **Network stand** — A d-shaped frame of thick hewn bars, on the back of the original:
  - four 4,5 m struts: two on the long shoulder, two on the short;
  - they have a pair of beams on top, they have clamps on them; second tier of beams on 3,5 m; corner-linkage along long shoulder with take-out over edge; rattle 2,1 m;
  - on the beams and rack hang three canvases of a dense fine net with sagging and folds, one almost to the ground;
  - three rolled nets 3,2–3,6 m, tied with a rope: spindle and thick column at the corner, spindle at the far end;
  - ropes hang from the beams, on the upper knots of the bandage.
  
  The beam is dark, with moss: `#25251C`, light `#443E2F`.
- **Knecht with a rope** — mushroom-stick octahedral. Around the neck of the 5–6 rope turns. Cast iron `#2A2821`, rope in the shade `#221E19`.

## Silhouette and proportions

Dimension, the beginning of coordinates and the number of parts - as the original, according to the table above; model is on the same plane. The heap of the network - the original has the middle of 0,43 m above the edge, this is what we hold. The cove of rope has its tail on the ground. The rack has the same places of stands and crossbars: NPC passes along them and neighboring objects stand.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| boxes boarded | restriction | sleeves and sleeves according to the plan |
| pile-boxes are pressed into each other | restriction | the boxes are on top of each other, in the places of the original boxes |
| box tone: dark olive-brown tree, mud and moss | design | preserve |
| bay - faceted "tortilla" with a drawn spiral | restriction | rope-curve |
| bay ochre, slightly darker pavement | design | preserve |
| octahedral gun barrel, carriage of flat plates | restriction | round-barrel board-and-bar |
| small, low, ship-based gun | design | size and fit |
| the net is drawn with alpha on a flat "pancake" | restriction | cluttered; alpha is in cells |
| rotated nets - faceted cylinders | restriction | sling-roll |
| dark tree, moss on bars | design | preserve |
| faceted | restriction | cast, rope-spinning |

## Ambiguities resolved by our own design

- The original is blurred. The number of boards, nails, cells and turns on each object decide by ourselves, within the dimensions above the.
- **Paladin ship.** Its rigging, cannons, ports and boxes in the hold are a hindrance to the world, not objects. Taken off the main detail of the ship. Ropes in volume instead of stripes - a big edit of the world, a separate step. Switching textures by name would touch more candles, boats and tents. So in M3 the ship remains the original; so decided the leading session 2026-10-30, the ship — a separate line "Paladin ship" in [plan](../../../../docs/world-detail-plan.md#streams), with the consent of the user to the design.
- **Cannonballs** (`CANONBALLS_*`) and cordless rope (`IRONROPEHOLDER_01`) are only worn by `BLACKIRON_01`, they are not in the line. A ropeless knecht is built from the same model as a rope-based knecht; don't touch the nucleus.

## Contrasts to preserve

- The cargo is torn down, not unloaded (P4): do not align the boxes, do not straighten the network.
- Poor, but in the work. Networks and ropes serve, do not rot in a heap: wear is, and there are no holes, rags and scraps.
- The gun is a Paladin weapon, but it stands in a damp port. The barrel without shine and without brass, rust only in the streams and at the wheels.

## District rules

- **P1constant dampness.** Moss and green plaque on a tree near the ground and on bars of a rack. The bottom of the drawers is wet, the ends are dark, rusty streams under the iron. Moss is no less than in the original. Area - all items of set.
- **P4, open-air warehouse.** The load is dumped unevenly, the tree is rough, without paint and inscriptions, iron is not enough. Area - all items of set.
- **Port boxes** ([art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)): coarse pine, olive from dampness, without iron corners; the entire port has one or two forged lanes.

## Preservation checklist

Atomic yes/no "questions" for blind couples. The object that is not in the frame is "not visible".

1. On 1 and 2, the kit items are in the same places, the same sizes and in the same landing (box, pile of drawers, broken box, bay, cannon, heap of nets, rack, knecht)? If not, which is different.
2. A pile of 1 and 2 boxes is a careless, step-by-step pile of boxes of at least three sizes, not stacks of one or two of the same size?
3.  1 and 2 boxes without iron corners and without paint; iron on 2 is no more than on 1?
4. The tone of the box tree and the rack on 1 and 2 of the same family: dark olive brown, no greyer or redder? If not, where is lighter or redder.
5. Moss and dampness on boxes and bars of the rack on 2 is no less than on 1?
6. Cove of rope on 1 and 2 - a hill of stacked turns of the same diameter and height (about a quarter across), the same tone (ochre, slightly darker than the pavement), with a tail on the ground?
7. Cannon on 1 and 2 - dark barrel with a socket on a low carriage with wheels, the barrel of the same length and the same direction?
8. The heap of the network on 1 and 2 is a low dense dome of the network of the same size and height, a multilayered dark middle, the earth shines only at the edges, a cell of the same size in the frame (a large heap about 5 cm, a small one about 4 cm)?
9. The rack for networks on 1 and 2 is the same frame (stands in the same places, paired upper beams, second tier), network canvases and rolled networks hang on it?
10. Knecht on 1 and 2 - cast-iron column on a plate with rope turns?
11. Everything else in the frame – promenade, buildings, water, bags, barrels – on 1 and 2 are the same?

## Properties of our frame

Must be true in our image regardless of the original. Reviewer checks each image separately.

- **P1.** The boxes and bars of the rack are read in volume: the thickness of the boards, joints and gaps are visible. Not painted on the edges of a cube.
- **P2.** The rope of the bay and the cove is read by turns of rope with torsion, not stripes on a smooth form.
- **P3.** The network is read by a network of knotted rope, with cells through. Not a solid fabric or a lattice of flat sticks.
- **P4.** There are no " Counter-Strike boxes": flat, identical frame on each face, pure gray wood, light edges.

## Deviations

No. The rope handles of the 2026-10-21 design ("some boxes have rope handles on the ends") in the set are no longer: the original does not have them, and from afar the dark loop of the handle was read by the sign "27"(acceptance of the sign 2026-10-30).

The volume of boards, turns, cells and casting instead of drawn - an additive without changing the (main part user decision 2026-10-24, [plan](../../../../docs/world-detail-plan.md#rules)). Location of the heap of boxes - by places of the original (boxes user decision 2026-10-30, [decision-making](decisions.md));  2026-10-21 Concept layout removed.
