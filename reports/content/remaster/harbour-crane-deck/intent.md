# Original Plan: Flooring of Port Cranes

Asset `harbour-crane-deck`step M2 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan)Crane "flooring edges (`HARBOUR_WOOD_IRON_01`)".

Sources:
- original frames - [`harbour-crane-deck.bench`](../../../../scripts/content/harbour-crane-deck.bench) script [camera](cameras.json);
- geometry and UV: Pieces of the World `NEWWORLD/-2_-2`, `-2_-3`, `-2_-4`, `-1_-1`, `-1_0`;
-  `NW_HARBOUR_WOOD_IRON_01` texture in native size and ×4 (`original_view.py`, outside git).

The original frames are not provided to the generator; the piece of the world is governed as a (derivative the user's decision 2026-10-24).

## Setting

- **There are no wooden piers in the port.** Census of `-2_-4…0_0` pieces: promenade and pier to paladin ship - `HAFENKAI_BODEN_01` stone on retaining wall. `HARBOUR_WOOD_IRON_01` in the port lies on four wooden cranes (at the ship’s pier – A and B, at warehouses – C and D), on a bunch of logs at the embankment wall and on a board on the sand under it.
- The largest part is **flooring**, on which the crane stands: a plate with cropped corners on a cross made of beams. Through the port walk past the cranes, flooring - at the level of the knee and belt, two or three steps away.
- Port – Workplace ([art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)): rough wood, little iron, all raw.

## Main feature

- Flooring - **three broad boards along and four nailed pads across** with rows of nails. In texture (6,8 × 1,3 m per square) overlays stand on U 0,078 / 0,342 / 0,659 / 0,918, width 0,05 U; boards divide V by one-third.
- The size of the flooring (size of pieces): A and B — 31,3 m², thickness 50 cm; C and D — 25,9 m², 46 cm; length of about 8 m, width of 3,3 m. The square of texture lay on the flooring entirely: in the world the board is about 1,1 m wide, the overlay is about 38 cm.
- From the game distance read: dark greenish flooring with transverse stripes, moss.

## Silhouette and proportions

- The plate is one plane at the top and vertical sides from its edge to bottom. The sides carry a middle texture (V 0,356–0,644) along the.
- The boards have no thickness, no ends; slabs are drawn in the plane of the boards.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| three-piece | design | we keep the texture layout, we don’t touch it |
| board without thickness, the plate smoothly passes into the sides | restriction | boards face on 3 cm behind the side of the plate, thickness 8 cm, under them shadow; on the ends of the board diverge along the painted seams on 1,2 cm |
| plank-plane | restriction | the linings are on 2 cm above the boards in the same place where they are drawn, and bend down through the edge |
| dampness, moss, dark tone | design (P1) | we don’t change color: new faces take on the same texture |
| iron | design (P4) | no new iron parts; the volume is only given to painted overlays |

## Ambiguities resolved by our own design

- What is the lining: by the name of the textures - iron, according to the figure - brown stripes with nails, similar to a bar. We make the volume of 2 cm, which is read by a strip of iron and a lining; color.
- The thickness of the boards: the original does not have it. Take 8 cm - a thick board decking, like the mooring platforms.

## Contrasts to preserve

- Strong, but rough and old: the edge is not a smooth new rail, but the ends of boards with slits; color and moss - like a stove.

## District rules

- [P1](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) — humidity; [P4](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) — wood, little iron. Area: flooring of four port cranes.

## Preservation checklist

1. The faucet and its flooring on 1 and 2 are of the same shape and size: the same plate with cut corners, the same cross and racks? If not, what is different.
2. On the flooring on 1 and 2, the same boards along and the same number of cross-plates in the same places? Name both numbers of the overlays.
3. Tone and moss decking on 1 and 2 are the same: the flooring is not lighter, not newer? If not, where is the lighter.
4. New parts of iron (corners, braces, bandages) on 2 no more than on the 1?
5. Everything else in the frame – embankment, ship, boxes, barrels – on 1 and 2 are the same?

## Properties of our frame

P1. The slab is visible: the edge protrudes over the side of the plate, under it a shadow; on the end are the ends of the individual boards.
P2. The slabs are read in stripes over the boards, not drawn on them.

## Deviations

No. The volume of boards and linings is the volume where the original drew it on the plane: an additive without changing the (main part user decision 2026-10-24, [world-plan](../../../../docs/world-detail-plan.md#rules)). Crane flooring instead of "wooden berths" – the decision of the leading 2026-10-30"session: Make decking of cranes instead of berths: board ends, thickness and overlays of volume. Do not change the size of the cranes and silhouette". Silhouette and dimensions do not change: the edge comes to 3 cm, the linings - to 2 cm.
