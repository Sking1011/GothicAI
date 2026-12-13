# Concept: traffic and night of the port

Asset `harbour-motion`, [plan-sheet](intent.md). Additives puts a layer of items `worlds/NEWWORLD/vobs.d/harbour-motion.json`; the arrangement is [`data/content/world/harbour-motion-placements.json`](../../../../data/content/world/harbour-motion-placements.json), the layer collects it [`harbour_motion.py`](../../../../scripts/content/harbour_motion.py). No new models: all of them are made up of visuals and effects of the game.

## Fabric: What's already moving

The 6 stage fabric works on all 17 webs of the NEWWORLD: the game's magazine writes `cloth tessellation` for 7 city banners, 4 flags and 6 ship sails. The cloth is included in 40 m from the hero in a straight line to its center, with 35 m - a smooth transition (`common/physics/cloth.h`). So in the game, not everything becomes a fabric:

- banner on the towers of the wall - yes, from the street by the towers (`NW_CITY_MERCHANT_PATH_03`) both are active;
- bottom sails - yes, from the deck and from the mole: two or three sails out of six, with a standard wind 2–8 cm / s;
- **the ship's flags and two upper sails, never**: their centers at an altitude of 45–62 m, the nearest point of the way where the hero can stand, in 40,6–59,4 m. They sway the same way of the material (`wave_mode=3`, 20 cm) or stand.

This cannot be corrected by data: the radius is the constant of the engine. The engine editing is described in [README](README.md#findings-for-the-engine).

## Smoke: where the cabin is out

There are no pipes on the roofs of the port ([measurement](intent.md#what-is-and-what-is-not)). Poor hut without a pipe is drowned in black: smoke goes into the openings of the roof. In the working set of roofing huts with 2026-10-26 have real dips (`roofholes-2`). Over two burning fires, the failure is right above the fire:

- hut `HAFEN04` near the square, large hearth: failure 146 × 40 cm in 81 cm from the fire;
-  `HAFEN06` hut in poor quarter: 73 × 54 cm failure in 91 cm from fire.

There and put smoke: the emitter at the mouth of the failure, on 10 cm below its upper edge. The rest of the 11 burning fires do not smoke: there is no fire under their sinks, and the tavern is closed with a solid roof. So it turns out that not everyone drowns.

What to smoke - from the effects of the game (`ParticleFx`):

| PFX | Particle/s | Life, with | Wake up | Size, cm | Type |
|---|---:|---:|---|---|---|
| `FIRE_SMOKE` | 10 | 5,5 | 40 cm/s, column ~2 m | 20 → 40 | fire-bag |
| `LIGHTSMOKE` | 5 | 8 | 40 cm/s, ~3 m ( `flock_mode` wind engine does not apply) | 10 → 300 | soft gray haze, spreading |
| `TORCH_SMOKE` | 8 | 3 | ~1 m | 5 → 25 | torch-jet |
| `SMOKE1` | 9 | 0,8 | — | — | dark `MUL` clubs, too short |

In r3, smoke was `LIGHTSMOKE`. Ready PFX acceptance did not pass: from above and against the background of the crown, this smoke is not readable ([selection](README.md#selection-after-r3-ready-made-pfx-hit-the-limit)). S r4 smoke is a description of particles `OWN_HARBOUR_SMOKE` (D2b) on the basis of `LIGHTSMOKE`:
- smog-smoke-smoke-texture;
- light-gray 170 → 190Lighter sky and crown, darker shingle in the sun;
- the particle grows 6 times, not 30, lives 13,5 s: the plume diverges cone and melts upwards at a height of about 5 m;
- emitters tilted to 25° over the wind of the world.

Details - in README, section ["Your smoke (D2b), r4"](README.md#your-smoke-d2b-r4).

## Lights: braziers along the road to the ship

West Quay from C crane to fishermen - road to ship (`NW_CITY_WAY_TO_SHIP_02…07`) under the terrace of Paladin camp. At night, it is 65 m dark: there are no lights, only fishermen have light. Paladins already light their way with braziers: three stand on the shore at the mole, three at the stern. The fisherman's roasts are arranged the same way.

We put two more braziers at the foot of the terrace wall, in a step of about 25 m: from the lantern at the C — 26 m to the first, 23 m to the second, another 25 m to the fried fishermen. Each is assembled as the roasters of the original, with the same displacements in the axes of the pole:
- pole `OC_LOB_LIGHTER_HUGE3`;
-  `FIRE_MEDIUM` fire at 3,24 m;
-  `FIRE_SMOKE` smoke on 3,50 m;
- light `FIRE_SMALL_02`: 500 cm (194, 125, 56), at 3,83 m.

Stand in 45 cm from the wall, the passage of the embankment is free. They burn day and night like all the originals.

Why not lights on the pillars, as in the square:
-  `FIREPLACE_NW_LAMP_01` is a `oCMobFire` light, it is lit by the order of objects only at night. The layer can not do either `oCMobFire` or light at the time of day: the light and emitters of the layer burn around the clock, and the lantern, burning at noon, knocks out of the neighboring;
- the flame tongue of the lantern is the decal `FIRE_COMPLETE_A0`, and the layer puts only PFX. The smallest fire in PFX (`TORCH`, `FIRE_MEDIUM`) is a flame around 40 cm, it does not fit in the flashlight.

The fire is burning all day long and in the original.

## What the light can't do

Shadows from spot light only give ray tracing (`-rt 1`, default off with 2026-10-28) and debugging virtual shadows `-vsm 1`. In a normal game, the light of the brazier does not give shadows and passes through the walls. Therefore, the braziers are in the open, and the radius of their light is like the original, 5 m, without entering the house.

## Seagulls and splashes

Not stepping in. Ready PFX:
- `BIRDFLY` — black bird flock, one-off 20 pieces;
- `PFX_WATERSPLASH_SEA` — single-spike 100 drops.

For gulls over water, you need your PFX: a light bird, circles, repeats. For splashing - a splash on the timer at the wall of the embankment with sound. It's D2b: descriptions of particles in the content.
