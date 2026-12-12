# Original Plan: Real Dips in the Roof of the Port Huts

Asset `harbour-roof-holes`. Sources: original `scripts/content/roof-holes.bench` (B037 cabin front, big dip from the street and up close, inside view); geometry and UV – a piece of the `NEWWORLD/0_-1` world, dips – `data/content/world/roof01-holes.json` (taken from our texture `roofs-8`, `scripts/content/world/roof_holes_layout.py`). The original frames are not provided to the generator; the piece of the world is governed as a (derivative the user's decision 2026-10-24).

## Setting

- Huts of the port's poor quarter (B037 block: three huts, sectors `HAFEN04`–`06`). Fishers and day-dreamers live; old houses, no one to repair the roof and nothing to do. The dampness of the port on everything ([art bible, port](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)).
- The player walks along the street of the port and sees shrivelled shingle roofs with dips: poverty without desolation, in houses live.

## Main feature

- Failures at the site of fallen gontins on the roof `NW_CITY_ROOF_01`: five per square texture 13,4 × 6,8 m ([plan-sheet](../city-roofs/intent.md)).  B037 — 25 dips on the 27 triangles of the roof. The largest is about 1,5 × 1,6 m, the rest are 20–50 cm wide and 45–150 cm ray (measured `roof_holes.py`).
- In the failure of darkness and visible crate: the Reika across the ramp, in the large - also rafter along the ramp.
- From the street, the dips are read by dark spots on a light shingle.

## Silhouette and proportions

- Do not change: the roof, the skate and the cornice are the former tops, editing only inside the triangles of the roof.
- Roof thickness in the game - the distance between the shingle and the inner skin `*_ROOF_INSIDE_01`: 15–55 cm (freezing `roof_holes.py`).

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| the failure is drawn on the plane, through it nothing can be seen | restriction | we cut the actual gap through both skins, along the outline drawn |
| hollowness | plunder | the veil on the bottom lets 18 % of light through from the inside (the inside in HDR is brighter than one, tonmapping compresses it, so much); skylight |
| slack and rafter in failure | design | we put the real: slat 10 × 4 cm, rafter 16 × 20 cm |
| dip-point | design | same: the outline is taken from the texture |

## Ambiguities resolved by our own design

- What you see through the failure from the street: in the original - nothing (blackness). We have a hut's lighted gut, subdued (user, 2026-10-26: "We'll have to dim it a little bit, yes, but it's not going to be dark at all... if there's light inside.").

## Contrasts to preserve

- Poor, but living: there are failures, but the roof holds; no more holes than painted.

## District rules

- For all the buildings of the port: constant dampness, (moss user, 2026-10-21; [art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)). Gaunt around the failures - the former texture `roofs-8`.

## Preservation checklist

1. On 1 and 2, roof lapses are in the same places and size within the limits of (the same size ±20 %)? If not, which ones are different.
2. The number of dips on the visible slope on 1 and 2 is the same? Name both numbers.
3. In the dips on 1 and 2, a crate is visible: the rake is across the ramp, in a large dip - also rafted along the ramp?
4. The failure on 1 and 2 is noticeably darker than the shingle around? If not, where is it lighter than the shingle.
5. Gaunt around dips - rows, moss, color - on 1 and 2 are the same?
6. The roof silhouette, skating and cornice on 1 and 2 are the same?

## Properties of our frame

P1. The failure reads like a real hole: you can see the thickness of the roof and the depth, the rake and the rafters - three-dimensional beams, not a painted spot?
P2. The failure does not glow brighter than the shingle and does not catch the eye stronger than the rest of the roof?

## Deviations

Through the dip, the hut's muted gut is visible, not the blackness: the real hole instead of the painted one (user, 2026-10-26: chose the pilot to actually dip the hut and "muffle down a little bit").
