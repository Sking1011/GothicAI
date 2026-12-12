# The Fire: The Fire on the Original Model

The second step is to roll the flame of the torch onto the rest of the world's fire, after which [fire](../campfire/README.md).  16.11.2026"user decisions: Let’s roll flame technology on all items in the"game, about models "– Flame only,"about the next step – "Yes, braziers". The brazier model remains original, fire, sparks, smoke and light change.

**Status on 16.11.2026.** The effects and the 42 layer of the main world roasters are collected, tested, and filmed on Mac next to the original (`brazier-3`). Included in the game’s work content by the `working-25` set by the user’s word "Yes, turn on" (16.11.2026) after the clip of pairs; there were no separate comments in the form.  Ryzen not filmed.

## Inventory

Roasting – `OC_LOB_LIGHTER_HUGE3`, 43 things in the main world ( [fire-record](../campfire/README.md#census-of-fire) was 42: one stands without fire).

| Place | Stubble | What's in the original |
|---|---|---|
| City: Port, gate, market | 13 | `FIRE_MEDIUM`,  `FIRE_SMOKE` smoke, its own lamp (one lamp does not have a lamp) |
| Town, part P02 | 5 | `FIRE_MEDIUM`, smoke, no lamp |
| The courtyard of a large peasant and pasture | 12 | `FIRE_MEDIUM`, smoke, your lamp |
| Temple in the Troll Lands | 10 | `FIRE_MEDIUM`, sparks, spark-sprite `ZFLARE6`, static lamp |
| Forest | 2 | one with fire, one cold (18210: smoke and lamp only) |

## Goal

Fire in the basket on the pole: a low living flame of coals, tongues break off and go out, rare sparks, a thin thread of smoke, a warm light that flickers. Same family as the torch and the fire.

## Reference

- **Model of the original** (measurement of)the mesh: pole from 60 cm, basket width 46 cm, lower rim on 317 cm from the base, upper on 335 cm, upper ring on 340 cm. The original fire is on the axis at a height of 324–330 cm. Many braziers are tilted to 16°.
- **Height of flame.** Coal width 0,4 m give a flame of about half a meter; puffing of `1,5 / √D` - around 2,4 Hz. It's a formula score, not a meter.
- **Type.** The flame of the original - about 45 cm wide and 60 cm high, brown smoke, clubs. In the temple near the fire flat flash sprite: in the game he is drawn with colored rings.

## Approach

`scripts/content/fire/brazier_set.py`, commons `campfire_set.py`:
- **Three flames** from the torch atlas: average 44 × 68 cm, two next to 30 × 47 cm each at its own speed (44 and 52 cells per second).
- **Particle languages**  13 cm, **spark** (twice as rare as a fire), **smoke** - the same thin club of simulation, three times less than a fire; the smoke is in the original place there is no (smoke in the temple under the roof).
- **Light.** Its roasting lamp gets the color of the flame, flickering from the medium flame and swinging 1,2 cm at 1,3 Hz; stands in 30 cm above coals. A roast without its dynamic lamp lamp is added (16 pieces: 10 in a temple with a static lamp and 6 without a lamp).
- **Slope.** The coals are in the basket of the inclined model, the flames are vertical.
- **Layer.** The brazier removes `FIRE_MEDIUM`, sparks, smoke and sparkle sprites: 92 object. The sound of fire remains.

## Log

**16.11.2026, three-lap.**
1. Average flame 38 × 59 cm. The village is in the basket, but already below the original. The Blik Rings in the Temple went with the sprit.
2. Flame increased to the numbers "Way", shooting closer: four views paired with the original. The size of the fire was equal to the original.
3. In the temple under the roof went smoke, which in the original is not: smoke left only to the braziers, which had it. New set reshooted, clip of couples sent to the user.

Footage and clips - on Mac (without tracing and GI).

**16.11.2026, smoke.** First circle smoke (3 white particles per second) next to the fire was read in cotton balls – user comment. Translated to a fire smoke view: gray, alpha 38, 9 particles per second, start at the top of the flame (`brazier-4`, in working content as `working-28` with 17.11.2026).

## Acceptance

The clips of the couple "original | is ours" at night and day with 4 m: the eye of the user. Fences: the flame is no wider than the basket is larger than the palm of your hand, the light on the ground is no weaker than the original, the price in the frame is in noise.

Unchecked: price, Ryzen view, light in the temple next to the original static lamp.

## Ryzen: view (17.11.2026)

Filmed on Ryzen traced and GI, price measured with fire and other fire: [numbers and conditions](../campfire/README.md#ryzen-view-17112026).

## marev (17.11.2026)

The roaster has its own mare `OWN_BRAZIER_HAZE` (set `brazier-5`): [method](../../../render-features/2026-11-16-heat-haze/README.md). Cut on Mac; included in the working content by the `working-30` set by the user's word "Yes, turn on" (17.11.2026).

## How to reassemble

```sh
Z="uv run --no-project --with numpy python scripts/content/fire/brazier_set.py"
$Z effects
$Z layer --base ~/.cache/gothic-ai/base/<отпечаток>
$Z pack --set brazier-4
```

The kit needs a torch atlas (`torch-model-*`) and some `smoke-*` smoke from the work kit.
