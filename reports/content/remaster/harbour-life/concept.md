# Concept: traces of port life

Asset `harbour-life`, [plan-sheet](intent.md). Additives puts a layer of items `worlds/NEWWORLD/vobs.d/harbour-life.json`; the arrangement is [`data/content/world/harbour-life-placements.json`](../../../../data/content/world/harbour-life-placements.json), the layer collects it [`harbour_life.py`](../../../../scripts/content/harbour_life.py). Three new models – a basket with fish, a bucket and a rope with linen: in the game there are no such things. The rest are game visuals and accepted M models3.

## How things are put

- **On the ground, not on the grid.** Height - Spot size on the world's mesh: the largest of the center and four corners, then dipping `sink` on 1–10 cm so that the bottom goes into the mud. The floor is the first surface under the nearest point of the path, not the roof or eave above it.
- **To the wall.** Wood, crates and debris stand along the nearest wall with a gap of several centimeters and a turn of several degrees: piled, not exposed to the ruler (P4).
- **Each other.** Box on the box - with a shift and another turn.
- **Not in front of windows and doors** and not in the aisles ([plan-sheet](intent.md#main-feature)).
- **Collision is a meddling** all the additives: in the basket not to enter, the linen does not pass through the hero.

## General part of the set

One tree, one dampness on all three models: dark gray-brown tree, like the boxes of M3 (`0,054 / 0,043 / 0,019` linearly,)wet bottom with mucus (P1), without iron (P4). Fabric - homespun, gray and brown; there is no brightness except one small red flap (G1).

## Bastard of fish — `OWN_HARBOUR_FISHBASKET_01`

- **Role of the role.** decor. Says they're fishing here, they just got a catch. It is placed at racks with nets, at fishing huts and at the fish merchant's shop. View distance 3–8 m.
- **Origins.** Plela herself a fishing family from unconquered willow; they carry a basket every day from a boat, put it on wet stones.
- **Construction.** Oval 60 × 44 cm, height 32 cm, up wider. Wall - weaving rows on racks through 6 cm ( `image_gen` tile), thickness 1,2 cm. Edge - rolled roundabout 4 cm. Two loop handles on the ends. One rack is broken and sticking out. The basket is slightly oblique: one side bulges on 2 cm.
- **Catch.** 16 fish cod 23–40 cm in two layers, lie on their side in different directions. Two tails and head hang over the edge. Under the top layer - a slide of the same fish skin, so that the bottom does not shine between the fishes. Loads of kelp removed after the first reception: flat stripes protruded from the basket.
- **Colour.** The vine is darker than the pavement stone: `0,040 / 0,034 / 0,022`. The back of the fish is olive-gray `0,038 / 0,040 / 0,031`, belly dull silver-gray `0,085 / 0,086 / 0,078` - the lightest in the basket, but not white. The first admission found the fish almost white (p98 about 210 with 163 around): the belly was `0,16`.
- **Avoid it.** New flat basket, golden vine, picnic basket with lid, shiny fish, cartoon muzzles, ice and lemons.
- Concept: `harbour-life/concept-life-basket-attempt-1.png`, species - `attempt-3`, in place — `attempt-4`. Model: [`fish_basket.py`](../../../../scripts/content/mesh3d/blender/fish_basket.py), 4 970 triangles.

## Bucket — `OWN_HARBOUR_BUCKET_01`

- **Role of the role.** decor. Water for fish and for washing: at baskets, at trough, at well. Distance 3–8 m.
- **Origins.** Bondar from the lower city, but long ago: the rivets darkened, one shorter and cracked. Hoops are twisted vine, not iron: iron is expensive (4).
- **Construction.** Height 32 cm, bottom   34 cm, top   29 cm. Eleven 5–9 cm thickness 1,5 cm with slits; two rivets rise to 9 with their ears with a hole. Two hoops of three bars each. A stump pen is worn in the ears and hangs on the side. Inside, dark water to the middle.
- **Colour.** Rivets – `0,046 / 0,039 / 0,026`, like boxes in the shadow; the vine is lighter, the rope is dull-ochre, the water is almost black.
- **Avoid it.** Iron hoops and handles, varnish, red wood, flat rivets, light transparent water.
- Concept: `harbour-life/concept-life-bucket-attempt-2.png`, species - `attempt-3`, in place — `attempt-4`. Model: [`stave_bucket.py`](../../../../scripts/content/mesh3d/blender/stave_bucket.py), 2 116 triangles.

## Linen rope — `OWN_HARBOUR_LAUNDRY_01`

- **Role of the role.** Decor and landmark of the courtyard: here live. Only in a poor neighborhood, along a blank wall, not across the streets and not in front of the windows. Distance 5–15 m.
- **Origins.** Two poles with a fork, cut down in the forest behind the wall, dug into the courtyard; rope-stripping. My own laundry, homespun, many times repaired.
- **Construction.** Gerdy 9 see, height 2,3 m, distance 3,6 m, each tilted to 4–5° in his direction, fork above. The rope sags at 20 cm. On it, flipped and hangs without wind: linen shirt 90 cm with sleeves, wool 80 cm highways, small faded red flap 40 cm, a 60 cm bag apron and two gray rags; one step is uneven, two things come at each other. Each cloth has folds deepened to the bottom, the hem is uneven.
- **Colour.** Flax is dirty grey `0,085 / 0,077 / 0,058`; sack-haired, sacked, ochre, red - small spot `0,075 / 0,026 / 0,018`. The bottom two stripes of each fabric are a separate area of raw dirty hem `0,030 / 0,026 / 0,018`. Hem - soft waves, not steps. Texture of the fabric stronger: contrast 1,4–1,6, relief of tiles ×0,3. The first acceptance found the linen clean, dry, flat gray and the brightest spot in the shadow (L 62–90 at the wall 33–36), with stepped edges: the linen was `0,24`.
- **Avoid it.** Clean white sheets, colorful clothes, hairpins, smooth sawn poles, flags in the wind.
- Concept: `harbour-life/concept-life-laundry-attempt-2.png`, species - `attempt-3`, in place — `attempt-4`. Model: [`laundry_line.py`](../../../../scripts/content/mesh3d/blender/laundry_line.py), 3 140 triangles.

## Visuals of the game and M3

| What | Visually | Why is he |
|---|---|---|
| smashed-box | `NW_HARBOUR_CRATEBROKEN_01` | model3accepted; the boxes and the bay were removed after the first reception |
| wood | `OC_FIREWOOD_V2` | pile-up;  `_V3` flat logs and `_V1` faceted logs removed after first acceptance |
| garbage | shattered box M3, `OC_BARREL_V1_DESTROYED` | the debris that the game already puts in the alleys and basements;  `NW_MISC_STRAW_01` straw removed: read with new yellow boards |

## Build

Tiles - [`life-tiles.json`](../../../../scripts/content/mesh3d/blender/life-tiles.json): Vine and fish skin - `image_gen` of this asset, the rest - market set tiles. Atlas on the model baked `bake_atlas.py` on Ryzen; packaging – [`life_set.py`](../../../../scripts/content/mesh3d/life_set.py) in the `life-N` (set result — `life-4`); then `building_set.py compose harbour-life-N lightfix-2 rigging-26 life-N` and layer — `harbour_life.py layer`.
