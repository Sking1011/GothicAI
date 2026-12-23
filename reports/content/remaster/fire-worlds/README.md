# His fire in all worlds

Continuation of rolling of its fire ([fire](../campfire/README.md), [frill](../brazier/README.md), [torch](../wall-torch-model/README.md), [main-world fire](../fire-rest/README.md)) on worlds other than the main.  17.11.2026"user's words: OK, let's take the mine valley.".

**2026-12-22, component candidate.** The [FIRETREE_MEDIUM definition](content/vobtrees.d/FIRETREE_MEDIUM.json) includes the original looping `FIRE_MEDIUM` sound with a 600 cm radius. Checked against `world_fire_set.medium_tree()`. This source revision requires the attachment group reader and has not been installed or published.

**Status on 17.11.2026.** All four worlds are layered together in one piece (`fire-worlds-3`), tested by the engine, filmed on Mac next to the original; couple clips sent to the user. According to him, "Yes, turn on" (17.11.2026) is included in the working content set `working-33`; play-off copy reassembled from `main`. No New Effects and Models: Layers Put Effects on Parts of the Main World.

 17.11.2026"user's second word: Let's make sure we can replace all the old a's, use places for fire.". It is made Yarkendar, dragon island and remains of the main world and the Valley.

## What happened after the second word

| Peace | What's added |
|---|---|
| jorkendar | 168 wall torches and 1 with tied objects, 22 fire (3 - in place, etc. under them sound), 19 fried, 18 candles, 7 other lights (spins, pan, bowl), 1 smoke |
| Dragon Island | 81 wall torch, 8 fires, 7 candles, 19 orc foci 10 orc lamps, 2 torch holders, 2 smoke |
| The mainstream world | 2 wall torch whose fire holds the lamp and barrels ( `effect`), 50 glares at chalices pentagram removed, 1 fire under the floor removed |
| Mine Valley | 2 wall torch with tied objects, fire of a blacksmith horn |

The only thing left in the worlds is that there is no flame 13 effects of coal smoldering `COALGLOW`, 3 smoke `LIGHTSMOKE` Old Camp and 2 smoke `TORCH_SMOKE` port. Census by layers of repository: no other items with original fire in the four worlds.

## Torch in hand

 17.11.2026"user's word: Yes, torch in hand". Gathered and removed (`fire-worlds-5`); flame-tilted (`fire-worlds-7`) is included in the work content by the `working-34` 18.11.2026 set by the user's word "Yes, turn it on" - along with wind and smoke from the flames.

- **How the original is made.**  `ItLsTorchburning` shows a set of `ITLSTORCHBURNING.ZEN`: torch mesh, `TORCH.PFX` and a lamp with a range of 1000 cm at the head, in 40 cm from the beginning. The set is tied to the bone of the left hand and rotates with it; torch hold on leaningly. The original particles live in world, so on the run the flames are pulled by a plume.
- **Our tree** `vobtrees.d/ITLSTORCHBURNING.json` (`world_fire_set.py`, written together with the main world:)the same mesh, flame, two lateral tongues, tongues, sparks and haze of a wall torch, a lamp with a range of 1000 cm with color and flickering of flames.
- **Engine edits.** The record of a tree with `up_cm` stands above its place in the slot along the vertical of the world: without this, the flame would be tilted along with the hand. The constant flame tongue now follows its emitter: in the first sample, three tongues remained hanging where they were born, while the hero took out the torch.
- **Type** (pairs on Mac, night, market:)standing flame stands on the head, it is half the original; the light follows the hero, the flames are followed by a chain of small tongues instead of the clubs of the original. The ground under our torch is darker and redder than under the original: the color of the lamp is the common color of our flame, the range has already been raised to the original.
- **Not checked:**  NPC torch, day, first-person, throw and lying torch (same set), swimming.
- **View not accepted.**  17.11.2026"user's words: Fire in motion now looks bad. It is also not tied to the torch itself". Analysis of causes, standard and method — [flame-flame in motion and in wind](moving-flame.md).  1–3 steps are taken (`fire-worlds-7`): flame tilts against movement, tail short; user view is not yet viewed.

**Not in worlds and not done:**
- fire of spells, dragons and burning creatures: these are the effects of scripts (`VisualFx`), the layer of objects does not touch them. Census and method — [magic](../magic-fire/README.md).

## Census of the Valley's Burning Fire

| What | How many | Original | Now |
|---|---|---|---|
| Wall torch `OW_MISC_WALL_TORCH_01` | 19 from 21 | `FIRE_MEDIUM`, sparkle | model and torch fire (`wall_torch_set.py`); two fires hold other objects, and they remain original |
| Fire `NW_MISC_FIREPLACE_01` | 7 (cold-cold) | `FIRE_HOT` smoke | fire (`campfire_set.py`) |
| Torch in `OC_LOB_TORCHHOLDER_FILLED` holder, Old Camp | 57 | `TORCH.PFX` on `zCPFXController` | torch fire, light added |
| Candles, pentagram chandelier and cups of demon tower | 14 | `TORCH.PFX`, part-way lamp | fire |
| Fires on the ground `FIREPLACE_GROUND`, bowls, squirt | 18 | `FIRE_MEDIUM` and smoke under the lamp | fire roasting, lamp taking color and flickering flame |
| Orodic lamp `ORC_STANDING_LAMP_LARGE` | 13 | `FIRE.PFX` | fire-fire |
| Other `FIRE.PFX` and `FIRE_MEDIUM` on controllers (camp centers, skewers) | 4 | — | fire-fire |
| Fire on the pole, MOB `FIREPLACE_HIGH`, `FIREPLACE_HIGH2` | 21 |  `FIRETREE_MEDIUM` tree: lamp, `FIRE_MEDIUM`, smoke | your `vobtrees.d/FIRETREE_MEDIUM.json` tree with fire-frying |
| The horn | 1 | `FIRE_MEDIUM` controller | fire on the spot (second step) |

Rule of Selection: The size of the fire sets the effect of the original. `TORCH.PFX` receives torch fire, `FIRE.PFX` and `FIRE_MEDIUM.PFX` fire brazier, `FIRE_HOT` fire.

What happened on the way:
- **`FIRETREE_LARGE.ZEN` no game archives.** It is referred to by 70 Fire MOB Valleys (holders, large bowls, braziers). They only burn what the level put next to them; braziers and large bowls without such an effect do not burn at all. I didn't light them.
- **The pole fire starts extinguished.** MOB it only puts the tree in the state of "lighted" (`FirePlace::onStateChanged`); the fires are not burning in the original or in our. Your tree passes the engine check, but in the game is not filmed.
- **The layer could not remove the 73 fire.** 62 hanging on the `zCPFXController` trigger, a lamp hangs under 11: both have a preserved state. The engine received editing of the `effect` layer - another effect in place, under the same ID ([format](../../../../docs/asset-migration.md#world-data)). Such a fire burns with the tongues of the set in place of the original, the rest of the flame is added next to the.

## Approach

`scripts/content/fire/world_fire_set.py build --world <МИР>` write `content/worlds/<МИР>/vobs.d/` layer (`wall-torch-<мир>.json`, `wall-torch-<мир>-held.json`, `campfire.json`, `brazier.json`, `candle.json`, `fire-rest.json`; main world: `wall-torch-newworld-held.json` and `fire-left.json`) only and wood `content/vobtrees.d/FIRETREE_MEDIUM.json`; `pack --set` piece. The fire and fire are then set in `rest_set.py` (`torch_fire`, `brazier_fire`); the layer of the main world after that did not change, only the record of numbers changed in the lantern tree.

Light: the parent lamp or lamp under effect, if it is not static and not further than 100 cm, takes the color and flicker of the flame. Otherwise, its own light is added: the torch 400 cm (250, if the level lamp is nearby), the brazier 700. Total added 90 lamp layer and 13 wall torches.

## Log

**17.11.2026, circle 1.** Footage of couples: the flame in the orc lamp drowned in the bowl, on the chandelier of the tower sat in the bowls and under them. The height of the fuel now depends on the effect of the original: `TORCH.PFX` at the beginning of the fuel chandeliers on 10 cm above, `FIRE.PFX` on 6 cm above the beginning, `FIRE_MEDIUM` on 8 cm below (as in the main world).

**17.11.2026, circle 2** (`fire-oldworld-3`). The flame stands on the holder, in the bowl of the lamp, over the bowls of the chandelier and on the candle. Our torch flame is about half the `TORCH.PFX` of the original.

**17.11.2026, worlds** (`fire-worlds-3`). Couples on Mac: a torch with tied barrels in the main world, a wall torch, a fire with a spitter and a candle of Yarkendar, a wall torch and an oracle of the island - the flames stand still, there is no breakage of the frame. The chandelier of the Xardas Tower without glare from the former almost does not differ. In the frame of the firehouse of Yarkendar and the hill of the Valley, the fire did (not get the camera stood behind the wall and at the neighboring holder).

## Checked and untested

Proven: `gothic-vob-layer-test` (3893 verification, `baseEffects`); 17 four worlds, wood and 30 effects are passed `content-convert`;  Mac game applied layers in all four worlds; layers of wall torches of the main world after editing the lamp rule reassembled without changes.

Not checked:
- pole-fire;
-  Ryzen price (17.11.2026 user: "No need to measure separately"): in the Old 57 camp of new lamps, in the 168 Yarkendar of torches with their own light;
- in the frame not removed: the roasters of Yarkendar, the horns and hearths of the Old Camp, orc lamps and holders of the island;
- day view, except for the torch in the Valley holder;
- pre-layer retention: ID and item classes do not change, but old saving downloads have not been tried.
