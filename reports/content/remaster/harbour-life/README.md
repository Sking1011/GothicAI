# Traces of port life

Step M4 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan), 2026-10-30. Design Sheet – [intent.md](intent.md), execution — [concept.md](concept.md). Not included: waiting for the reception and gate of the user on the block.

## Work completed

20  `worlds/NEWWORLD/vobs.d/harbour-life.json` layer of items in six port locations. The buildings, pavement and original items are untouched: there is no `remove`neither `move`.

| Place | What's added |
|---|---|
| seafront | 2 fish baskets, 2 buckets |
| crane-yard C | 2 fishbasket, bucket |
| shipyard | bucket and box on the free pavement |
| courtyard poor-town | bucket by trough, 2 heaps of punctured wood by walls |
| street-side | rope with linen along a blank wall, 2 broken boxes and a broken barrel in the corners, a pile of wood by a tree, a bucket |
| east-yard forge | firewood, bucket by horn |

Three new models - there are no such things in the game. They are built in Blender using `image_gen` concepts and design cards ([concept.md](concept.md)):

| Visually | Subject matter | Triangles | atlas |
|---|---|---:|---|
| `OWN_HARBOUR_FISHBASKET_01` | fish-basket | 4 894 | 1024 |
| `OWN_HARBOUR_BUCKET_01` | bucket | 2 116 | 1024 |
| `OWN_HARBOUR_LAUNDRY_01` | linen | 3 436 | 2048 |

![Concepts: 1 basket, 2 bucket, 2 linen selected](concepts.jpg)

The rest is a broken box M3 and visuals of the game: heaps of crushed firewood `OC_FIREWOOD_V2`,a broken barrel `OC_BARREL_V1_DESTROYED`. The worm of the M network3 never set.

## Placement

The layer collects [`harbour_life.py`](../../../../scripts/content/harbour_life.py) from [`harbour-life-placements.json`](../../../../data/content/world/harbour-life-placements.json); layer-plate — [`data/content/world/NEWWORLD/vobs.d/harbour-life.json`](../../../../data/content/world/NEWWORLD/vobs.d/harbour-life.json).
- Height - Spot size on the meddling of the world of the working set: the largest of the center and corners, then immersion on 1–10 cm.
- The first surface under the nearest point of the path. The first attempts took the highest surface and put wood on roofs and cornices.
- `wall` places the thing along the nearest wall with a gap and turns it a few degrees.
- `on` puts the item on another (after the first reception is not used).

Offline verification by the game validator Ryzen: `content-convert check-vob-layer` — `valid (20 added, 0 removed, 0 moved)`. In game: `vob layer … applied added=20`.

Sets in `content-staging`:
- `life-8` — three-model and layer;
- `life-base-1` — side: `lightfix-2` + `rigging-26`;
- `harbour-life-8` — sideways B: `lightfix-2` + `rigging-26` + `life-8`.

`building_set.py compose` now it's transferring files `worlds/<МИР>/vobs.d/*.json`.

## In game

![Working set | with traces of life, six angles](vs-working.jpg)

 `life-base-1` left, right `harbour-life-8`. Noon, normal FOV, NPC hidden. Screenplay: [`harbour-life.bench`](../../../../scripts/content/harbour-life.bench) from [cameras.json](cameras.json), shooting via `gq`  Ryzen.

Four rounds of fitting by personnel until the first acceptance:
1. Bucket not loaded: `WATER` group in static visual material banned. Stala `UNDEF`. The fishermen’s camera looked into the bench, the eastern one from the hut.
2. The rope with linen in the yard stood up to the far wall, at the shipyard the boxes closed the hanging net. Linen in the yard along the hut, crates - south.
3. Linen in the alley stood end to the camera at the tower – removed from the alley. The linen in the east was by the forge mount.
4. Transferred to the far hut linen in the east closed her window (main detail) - removed; and then there's a bucket of water at the horn. The linen was left alone in the yard of a poor quarter.

## First reception and second round

Lead session, r3, 12 verdicts: fishers and poor-east accepted in both orders; werft, alley, poor-yard, crane rejected. What's been accepted and what's changed:
- **Additions covered the main details and passages.** At the shipyard, a stack of a pile of boxes and three boxes closed the window of the hut, the bottom of the hanging net, a goat with a log, a rib of the skeleton and half the entrance to the barn. At the crane, the stack closed the door of the half-timbered house and narrowed the passageway to the floor. In the yard of a poor quarter, the poles of linen hit the window frame and the crossbar of the rack with the net, the basket closed her legs. Headquarters, cove, linen and basket of the yard cleaned. At the shipyard there was a low pair - a broken box and a bucket - on the free pavement left of the goat. The rule for all seats is introduced in [plan-sheet](intent.md#main-feature).
- **Placed, not dumped.** Boxes stood in rows of copies of one model, the `OC_FIREWOOD_V3` latin – a flat box along the wall. Instead of plowwood – piles of puncture firewood `V2` with different turns, broken boxes – with a slope.
- **New dry tree.**  `NW_MISC_STRAW_01` straw was read by a stack of honey-yellow boards (L 101, S 0,44), the bay at the shipyard - a light broom. Both taken off.
- **linen** the clearest, dryest, brightest spot in the shadow: L 62–90 on the 33–36 wall, edges with steps.
  - Tissue tone reduced threefold: flax `0,24` → `0,085`.
  - The bottom is a separate area of raw dirty hem.
  - Hem - soft waves.
  - The fabric is stronger.
  - The rope is now alone, in a lane along the dead city wall, where there are no windows and doors behind it.
- **Little things.** The fish was almost white: the belly `0,16` → `0,085`. The silk of kelp sticking out flat stripes - removed.  `OC_FIREWOOD_V1` logs in east replaced by pile of crushed wood.
- **Shadows.** The layer creates a normal static layer `zCVob` (`vob_static`). The shadow casts any static mess with opaque material, the vob has no separate flag. The base `dynamic_shadows` boxes have it, too `NONE`. At noon the sun is almost overhead and the shadows of low things are short; the base bench in the same frame is also almost no shadow.

Blind couples' packages:
- first-round — `~/.local/share/gothic-ai/remaster/harbour-life/reviews/r3-*`;
- second circle – `r4-*`, the same six angles, both orders, keys `r4-*.key.json`.

fishers  poor-east reshooted: fish repainted, logs replaced. Reviewers were not launched: the acceptance is held by the leading session.

## Second reception and third round

Leading session, r4: 10 of 12 PASS. The shipyard, crane, fishermen and east passed in both orders. Poor yard passed too, but there are no more additives in his frame: the frames coincide. The lane is deflected in both orders on 4 "piled, not placed": two identical piles of `OC_FIREWOOD_V2` in the same pose, both front face to the camera. The second, at the foot of the tower, also narrowed the passage to the door with the helm. In addition, the edge of the frame on the right bottom was cut off a broken barrel: it stood two meters from the camera.

Done:
- jack-up; a pile of wood is turned on 40° to the camera, tilted 5°;
- the barrel is moved to the corner at the wall to the broken box and now completely in the frame;
- in the east, a box of wood was removed from the hut: in the shade it merged into a dark plaque (brightness near the hut 16/255).

 `life-8` kit, B `harbour-life-8`, 20 supplements.  `r5-alley` and `r5-poor-east` packets, both of order. Footage fishers, crane, werft and poor-yard differ from `harbour-life-7` no more than 13 in noise pixels so their r4 packets are still valid.

Not done - little things that did not affect the reception:
- the bucket is a little warmer: overbaking the bucket would change the already accepted frames;
- light points along the seams of the broken box M3: this is the M model3.

## Cost

C.C1 `life-base-1 → harbour-life-8`place `harbour` (point of the test bench near the trade route, the eastern courtyard and the alley in the frame): **Δ p95 −0,29 %, Δ p50 −0,02 %, "in noise"**. Triangles +20,8 thousand per frame (+1,3 %), drawing calls the same number (83,1). [Report](../../../performance/2026-10-30-content-cost/life-base-1-vs-harbour-life-8/report.md). Previous Circles: `harbour-life-4` (30 additives) – Δ p95 −0,32 %, +26,9 thousand.; `harbour-life-7` (22) — −0,09 %, +18,6 thousand.

## Packages and checks

- Blind couples r4 — `~/.local/share/gothic-ai/remaster/harbour-life/reviews/r4-{fishers,crane,werft,poor-yard,alley,poor-east}/order-{1,2}`, r5 — `r5-alley`, `r5-poor-east`; keynote `r*-*.key.json`. Footage — `captures/final-5/{life-base-1,harbour-life-7,harbour-life-8}/`.
- `content-convert check-vob-layer` on Ryzen: `valid (20 added, 0 removed, 0 moved)`; play: `vob layer … applied added=20 removed=0 moved=0`.
- `pytest`: `test_harbour_life.py`, `test_building_set.py`, `test_remaster.py`.
- Backup copy of the sources of the asset on dev-ubuntu: `remaster.py backup`.

## Enabling

Not included. To include with the workset: `building_set.py compose working-<n> lightfix-2 rigging-26 life-8` (as the B `harbour-life-8` side), then `enable` - according to the user's word.
