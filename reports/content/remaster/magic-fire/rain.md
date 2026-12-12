# Fire rain

Next step of fire magic after the storm ([storm.md](storm.md)). User's word on storm clips (2026-11-18):
"I accept". On [plan](README.md#method-and-order), it rains with a price measurement.

## Original

Discussion of `VISUALFX.DAT` and `PARTICLEFX.DAT` (examples as in the `scripts/content/fire/magic_fire_census.py`):

- **In my hand** (`SPELLFX_FIRERAIN`, `MFX_FIRERAIN_INIT` on `ZS_RIGHTHAND`): 50 of small orange trickles 2 × 5 cm in
  drip from the palm down and extinguish for 0,1 s
- **Accumulation** (`SPELLFX_FIRERAIN_INVESTGLOW` on `BIP01`): 200 flashes `HUMANBURN` per second in the 10 × 1000 × 10 cm,
  grow from 10 × 50 to 100 × 500 cm and go up;  `REDAMBIENCE` light and camera shaking `FX_EARTHQUAKE`.
- **Rain** (the throw key puts `SPELLFX_FIRERAIN_RAIN`, `MFX_FIRERAIN_RAIN` on the right hand:)a circle of radius 10 m
  10 m above the hand, 80 bands `MFX_FIRERAIN_RAIN_BIG` per second 2,5 s, then less and less 4 s - about 340 bands
  6,5 s The 10 × 60 cm band is stretched out in speed, it grows three times flying down almost vertically (−90 ± 5°) at a speed of 7 ± 3 m/s
  speeding 5 m/s², dweller 2 ± 0,3 s, followed by a white footprint wide 8 sm 0,7 s The land is not noticed: fly over
  a second and go under it. Light `CATACLYSM`.
- **Getting into a creature**:  `SPELLFX_CHARGEFIREBALL_COLLIDEDYNFX` explosion and `VOB_MAGICBURN` combustion are both ours.
- `MFX_FIRERAIN_GROUND` (fire on the ground in the same circle, 120 cm below the hand) and `MFX_FIRERAIN_TARGET` in the game are not worth it
  no scripting effect: fire on the ground developers conceived and did not put.

The engine does not count damage by strip, but by source circle (`CollisionZone`: radius - `shpDim` records,
1000 cm, plus the size of the creature, height ± 1000 cm by hand). So our rain record leaves the shape of our record `CIRCLE`,
`shpDim` 1000, the size key and ejection keys are like in the game: the view changes, not who is hurt and how much it rains.

## Real-world appearance

A burning lump thrown with 10 m falls almost freely: 1,4 c and 14 m/s near the ground. The flames are blown from him back and up
a band that stretches at such a speed for meters. The earth is broken by a squirrel of fire and sparks in all directions,
A pool of fuel burns briefly - a second or two - smoke rises above it. The nearest samples are drops of burning resin and
termite dropped from a height: from the side it is white stripes falling vertically, and flashes where they lay.

## How other projects handle this

The meteor shower spells in games are collected from four parts: accumulation, shells with a trace, a blow to the ground, a trail on the ground
land. A shock is a burst of sparks on each collision (5–10 particles at the point of impact), a flash, a dark spot that
manifests itself to impact and slowly fades out. Pitfalls:
- dozens of large transparent cards behind each other - expensive to fill;
- A projectile that went underground without impact is read by a bug;
- the same strikes in a row - you need a spread of size and time.

## Engine capabilities

- A trace of a particle with its texture (from a storm: `ParticleFx::loadTexture` looks for it in its materials);
- fall under weight, air resistance;
- **particle didn't hit the ground**: `flyCollDet` the engine reads but does not execute. New field `land` (`particles.d`):
  the particle checks its way behind the scenes with a beam on the static geometry of the (world earth, walls, roofs; people don't,)at a point
  the impact puts its effect on its `with` layers, stops itself, its sprit disappears, and the trail is drawn into the point
  punch. The emitter of the impact goes away when it ejected its particles; particle-survive. At the same time, no more 256 such
  emitters. Light from the impact effect is not put: the light of rain – stops the game.

## Circle 1 (2026-11-19)

 `scripts/content/fire/magic_fire_set.py` set, function `firerain()`:

| State | Name of the game | What's worth |
|---|---|---|
| In my hand | `MFX_FIRERAIN_INIT` | flame of arrow on the palm 14 × 19 cm with a tilt from the movement of the hand, its tongues and burning drops falling from the palm of the hand |
| Rain | `MFX_FIRERAIN_RAIN` | blobs of looped fire ball on 42 cm: thrown down at a speed of 3 m/s with 10 m, fall freely and hit the ground at 15 m/s via 1,25 s; each fire trail with a width of 24 cm on 0,35 s - about 5 m |
| Strike (`land`) | — | surge of the tongues, 45 flash cm, 14 sparks up, grass fire 1,5 s, smoke club |
| Accumulation | `MFX_FIRERAIN_INVESTGLOW` | not replaced: the game does not show it in doubles |

Damage circle, duration and rain density – as in the game: 1000, 80 comas per second 2,5 c and decline per 4 s.

 `scripts/bench/magic-firerain.bench` scenario: Meadow east of tavern in 22:00, all rain with 18 m sideways and it is also near
hero 4,5 m.

What the takes showed:
- **The spell is cast immediately, without accumulation.** There is no `INVESTGLOW` in any of the doubles; light `CATACLYSM` —
  yellow, then red spot in 3–4 m around the hero - left.
- **Original** — long thin orange stripes up to 7 m with a bright head, they go underground.
- In the first double, the coma on 30 cm with a 3 m trail with 18 m were read with white sparks of fireworks; in the second, 42 cm and track
  5 m. Heads near white: the looped fire of the ball at night is amplified into white (`hdr` ball).
- The impact works: at the place of falling the grass lights up, the trail is drawn into the point of impact. The clods that fell on the crown of the tree,
  burn on it.

## Cost (2026-11-19)

`scripts/perf-content.sh working-34 fb-view-41 firerain` on Ryzen (RTX 3080, Vulkan, 1728 × 1117): one run ABBA,
four runs of four rain throws, for each 8 roll measured as the cloms fall, pound the ground and the grass burns
(`scripts/bench/perf-firerain.bench`). A is the rain of the game, B is ours; world is the same.

| | p50, ms | p95, ms |
|---|---:|---:|
| rain | 7,505 | 8,235 |
| ours | 7,893 | 8,778 |
| difference | +0,39 (+5,2 %) | +0,54 (+6,6 %) |

From the perspectives, the average frame time increases by 0,37–0,43 ms, most of all - all the rain with 18 m at night (p95 8,38 → 9,04 ms).
There are as many triangles, more 5 rendering calls. That's the price 8 s. while it rains, and only in those seconds.
 `perf-content` threshold for permanent content — +5 % p95; rain exceeds it. Which of these are the rays of strikes on CPU, and which —
the pouring of footprints and fire on the grass, the measurement does not divide.

## Acceptance

User's word on rain clips and price (2026-11-19): "I accept, more".  1 circle accepted, then fire on weapons,
armor and ritual.
