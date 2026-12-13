# The Port Staircase: Real Steps in the Misery of the World

Pilot step P2 [resource transfer](../../../docs/asset-migration.md#steps), 2026-10-24. First edit of the converted piece of the world: editing the piece as a derivative is allowed by the user 2026-10-24 ("Yes, I permit"). 2026-10-25 user accepted the editing ("it turned out to be normal, leave"): the piece is included in the working content of Mac `working-7` along with the texture of the `quay-4` embankment, the registry record is `data/content/world-edits.jsonl` ( `worldchunk` view, input `converted world mesh NEWWORLD/1_-1`).

![Original and editing: from above, from the square, from below at the first step](stairs-vs-original.jpg)

## Previous state

Staircase from the port square to the road to the upper city (`NW_HARBOUR_STAIRS_01`, at the camera of the same angle `harbour-quay.bench`) - two triangles: ramp 5,10 m wide, 3,20 m climbing 4,00 m horizontally. On the ramp are drawn 12 steps: one tile of texture along the slope holds the 6 steps, a light streak of the stepping - 42 % of the period, a dark band of the stepping stone — 58 %.

## Work completed

[`scripts/content/world/harbour_stairs.py`](../../../scripts/content/world/harbour_stairs.py)  Blender 5.2 opens a piece of the `1_-1.glb` base, removes the two ramp triangles and puts the 12 steps in the proportions of the original step 26,7 cm, step 33,3 cm, on each edge - chipped chamfer 4 cm. The inner corners of the steps lie on the previous line of the ramp, so the steps go into the side walls without gaps. Lower and upper edges – the former peaks, area and platform remain connected to the stairs.  +70 triangles in a piece, 473 572 worldwide.

The sweep is drawn: each step takes its own texture period, U across the stairs as on a ramp.

| Set | Step in | Stepway | Brightness of steps from the (square linear) |
|---|---|---|---|
| original | — | — | 0,065 |
| `stairs-1` | light-strip | dark-stripe | 0,021 |
| `stairs-2` | +  4 cm beam with a light edge | dark-stripe | 0,030 |
| `stairs-3` | light-line | light-strip | 0,057 |

Dark strip of texture - painted shadow of the stepping stone. The real substep shadows the engine itself, and the drawn one doubled it: `stairs-1` and `stairs-2` came out twice as dark as the original. It's the same as normal maps: Gothic draws volume in color ([own-content](../../../docs/own-content.md)).

## Walking

Stand [`harbour-stairs.bench`](../../../scripts/content/harbour-stairs.bench) and [`harbour-stairs-down.bench`](../../../scripts/content/harbour-stairs-down.bench), Mac:
- up step for 6,5 with the hero walks the whole ladder to the platform (y 590); at the same time, at the same time, before y 529;
- down step from the site and from the middle the hero descends the steps to the square, as well as the ramp; height along the way - step height (on x 8 628 — 483 cm, on the ramp — 482);
- in the run from the site, the hero turns around and stands - also on the original ramp, this is not a ladder.

The right seat interference is reassembled: the order of the block triangles after the Blender is another ([format](../../../docs/asset-migration.md#peace)).

## Not done

- From above the steps are read smoother and brighter than the original: the dark joints between the steps have almost gone. You can give a dark stripe at the bottom of each step -- a solution based on the user's view.
- The rest of the stairs with `NW_HARBOUR_STAIRS_01` (18 places 1 261 m²) and `_03`.
- Blind reviewer on pairs package not launched.
