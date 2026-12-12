# The original plan: traces of the life of the port

Asset `harbour-life`, step M4 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan). These are additives, not substitutions: new things put a layer of D items1 `worlds/NEWWORLD/vobs.d/harbour-life.json`. Buildings, pavement and original items remain in place; magnificence3 (`harbour-rigging`) already in the working set.

Sources:
- frames – overview and top views of the `life-base-1` (`lightfix-2` + `rigging-26`), `~/.local/share/gothic-ai/remaster/harbour-life/captures/`, noon, NPC hidden;
- position – `worlds/NEWWORLD/vobs.json` and the `ea8c…` base path network, maps of zones from pieces of the world;
- height of the ground and walls - pieces of the mishmash of the base world and the working set ([`harbour_life.py`](../../../../scripts/content/harbour_life.py)).

No frames are given to the generator.

## Setting

The Port of Khorinis and the poor quarter behind it ([art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)). Fishermen in the west corner of the promenade dry nets on the counter and repair them at the hut. At the C crane and at the shipyard load and fold. In a poor quarter they live in curved board huts between the embankment and the city wall: they sink stoves, wash them, boil them in a common boiler, throw the junk into the alley near the wall.

What the player sees in the original as he walks past:
- fishermen - a rack with nets, a heap of nets, broken boxes, bags, boards, torches; no catch;
- at the crane and at the shipyard - heaps of boxes, bays, barrels, the skeleton of a ship in the shed;
- in a poor quarter - a boiler, a trough and a deck at huts, on a lazy sheet at several walls, plants at the walls; no ropes with laundry, there's not much junk in the alley by the wall.

The quarter lives, but life in it is not visible: the cargo is, and traces of work and life - catch, water, linen, firewood at each wall, garbage - almost no.

## Main feature

The additions do not affect the main details of the quarter:
- large hut windows (`NW_CITY_WINDOW_WOOD_OUT_01`P3) and doors - nothing is placed in front of them;
- net racks, cranes, guns, piles of boxes M3 In their places, they are not covered;
- passageways: streets of the poor quarter, the alley against the wall and the waterfront remain passable; supplements stand at the walls, in corners and at the edges of the courtyards;
- rule for all seats (first reception, 2026-10-30): no additive enters the frame on windows, doors, openings, boat frames and network racks.

## What's added

| Location | What | Than |
|---|---|---|
| seafront | fish baskets, buckets at the counter and at the hut | model `OWN_HARBOUR_FISHBASKET_01`, `OWN_HARBOUR_BUCKET_01` |
| crane-yard C | baskets and bucket at the netting rack | model |
| shipyard | bucket and box on the free land of the courtyard | shattered box M3bucket |
| poor-town | wood by the walls, a bucket by the trough | pile of chopped firewood of `OC_FIREWOOD_V2` game, bucket |
| street-side | laundry on a rope along a blank wall, garbage in the corners, firewood | model `OWN_HARBOUR_LAUNDRY_01`; slashed-boxes M3,a broken barrel `OC_BARREL_V1_DESTROYED`wood `OC_FIREWOOD_V2` |
| east-yard forge | wood, bucket by horn | `OC_FIREWOOD_V2`, bucket |

The boxes, flat boxes (`OC_FIREWOOD_V3`), faceted logs (`OC_FIREWOOD_V1`) and straw (`NW_MISC_STRAW_01`) are not placed: the first reception was found the stacks cover the windows, doors, frames of the boat and the passage, stand in straight rows of copies, and the straw is read with new yellow boards.

New models are just a basket, a bucket and a rope with linen: there are no such things in the game. The worm of the M network3 they are not accepted and remain the original.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| load piled in heaps, without rows | design | additions are also piled: different turns, boxes on each other with a shift |
| dark-wet tree, moss | design | new models in the same tone, wet bottom |
| the yards are empty, there is no catch and laundry | restriction | add household items |
| poverty: Nothing new and colored | design | gray and brown fabric, one small red flap |

## Ambiguities resolved by our own design

- Where exactly are the new things, the original doesn't say. We put where they are used: catch - at the counter and boats, buckets - at the water and at the trough, firewood - at the walls of huts with ovens, linen - in the yard in the sun, garbage - at the city wall.
- How many things. Limitation - Staff Budget C1 (Δ p95 ≤ +5 %) and atmosphere: the neighborhood is poor, but not a landfill.

## Contrasts to preserve

- Poor but alive: things are old, in work, not abandoned; corn-only.
- It is not broken, but it is not broken: the passages are free.
- Raw: No thing looks dry or clean.

## District rules

- **P1constant dampness.** The bottom of the baskets and buckets are wet, with mucus; darkwood. The field is all new models.
- **P4, open-air warehouse.** Boxes and garbage dumped unevenly, the tree is rough, without paint and inscriptions, there is no iron. Area - all additives.
- **G1.** Bright - only a small spot of fabric: a red flap on the rope. The area is underwear.
- **G2.** It's all old, it's fixed. Area - all additives.

## Preservation checklist

Atomic yes/no "questions" for blind couples. The whole frame is compared: is the block read by the same place. A thing that is only in one image is no reason to say no "unless"the paragraph asks about it.

1. The buildings, pavement, wall, cranes, water and objects that are in both images stand in the same places and in the same tone?
2. The main details of the buildings - large windows of huts, doors, racks with networks, cranes - on 1 and 2 are visible equally, nothing obscures them? If not, where is the shielded.
3. Passages – street, alley, waterfront edge – on 1 and 2 are equally free? If not, where is the fenced-in.
4. Things on the ground on 1 and 2 are equally piled: uneven, with different twists, without rows and symmetry? If not, where is the place more flat.
5. Things on 1 and 2 are equally old and raw: dark wood, wet bottom, dirt; no new, clean or dry? If not, where is newer or cleaner.
6. The bright color on 1 and 2 is equally small - only small patches of tissue? If not, where is brighter.
7. On 1 and 2, things are the same on the ground or rest on something: there are no hanging in the air and drowning in the ground or wall? If not, where.
8. Quarter on 1 and 2 reads the same poor, damp work port, not landfill and untidy area? If not, which image went and where.

## Properties of our frame

P1. Every thing on earth can be named in a second: a box, a basket of fish, a bucket, firewood, linen on a rope, garbage.
P2. No two things are the same in the same position as copied.
P3. The material of things is read: weaving, riveting, bark, fabric, wood - without flat filling, noise and seams.

## Deviations

None.
