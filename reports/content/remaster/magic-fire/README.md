# Fire in magic

 18.11.2026"user's words: Let's now fire in magic". This is a study note before the first test: no fire like this has ever been done in the project. The code and content does not change.

His fire of world (bonfire, brazier, hearth, torch, candle) stands in place or in his hand: [flame-flame in motion and in wind](../fire-worlds/moving-flame.md). Fire magic flies, explodes, burns on body and on weapons. That's the other four moves.

## Goal

The fire of spells and burning bodies looks like our fire of world: the same flame from the simulation, the same color, light, sparks and smoke. The role of each effect in the game remains the same: what is in the hand, what flies, what explodes, how long it lasts. According to the user about the entire fire of the game ("Flame only"): the patterns and logic of spells do not change.

## Inventory

 `scripts/content/fire/magic_fire_census.py` reads `VISUALFX.DAT` and `PARTICLEFX.DAT` games. Full table — [`census.md`](census.md).

-  125 particle effects have a fire image (9 flame and explosion textures, 2 fire smoke).  20 is a fog and smoke without fire  10 has already been replaced in the world (`FIRE`, `FIRE_HOT`, `FIRE_MEDIUM`, `TORCH`, smokes).
- 43 the particle effects show the 66 effects of scripts (`VisualFx`). The rest of the fire effects put animations of creatures, menus or no one puts; their census is not done.

On receptions:

| Reception | What's in play | VisualFx | PFX |
|---|---|---|---|
| Fire in the palm of your hand and a flying projectile | fire Arrow (`FIREBOLT`), Fireball (`INSTANTFIREBALL`), Large Ball with Five Charge Levels (`CHARGEFIREBALL`), small firestorm (`FIRESTORM`), pyrokinesis (`PYROKINESIS`), death balls (`DEATHBOLT`, `DEATHBALL`) with the same ball fire | 7 root and 3 cloud plume | 16 |
| Explosion and flash | hitting the wall and the creature, the storm's surge, flashes of charge accumulation | 22 | 12 |
| Fire rain | `FIRERAIN`: fire in the hand, glow, falling jets | 3 | 3 |
| Body fire | burning creature after hitting (`VOB_BURN`, `VOB_MAGICBURN` and six daughters on the bones), smoke from the body | 16 | 4 |
| Fire on weapons and armor | fire sword (three states), fire bow and arrow, fire armor with smoke | 7 | 7 |
| ritual | two effects of the ring ritual, once per game | 2 | 2 |

Not fire and remains as it is: the wings of fear and the invisible (projectile take the fiery picture as a dark spot).

Original numbers:
- projectile flies at a speed of 10 m/s (`DynamicWorld::spellSpeed`; the script is 14 m / s, the engine does not read it);
- arrow in flight - 200 particles per second on 5 cm, live 0,5 s; ball - 80 particles by 8 cm, grow 8 times 0,3 s plus a cloud of 5 particles per second in 25 cm;
- ball explosion - 10 particles on 10 cm, grow in 10 times 1,4 s and fly at a speed of 0,8 m / s;
- body fire – 10 particles per second in 10 cm at each of the seven points of the body;
- light - preset `FIRESMALL` from scripts, range in flight 100 cm.

All of these are small circular flashes of a single picture `FIREFLARE` or `HUMANBURN`, folded together with the addition of brightness. They don't have a flame shape.

## Real-world appearance

| Reception | Reference |
|---|---|
| Flame in the palm of your hand | Like a torch without a pole: 20–30 languages cm above the source, pulse 5–7 Hz. On the move, the torch in the hand. |
| Flying burning lump | At 10 m/s, the oncoming flow is five times faster than the rising flame. The flame does not stand above the coma, but lies behind it a tail, 3–6 long of its diameters. The head is bright and dense, the tail breaks into tongues, behind it is thin smoke and sparks. |
| Fireball explosion | The flash is shorter than 0,1 s. The fireball inflates to full size beyond 0,1–0,3 c, then 0,5–1 with swirls and rises, darkening from yellow through orange to soot. The sparks fly in an arc and extinguish beyond 1–2 s. The smoke remains for a few more seconds. |
| Body fire |  20–50 cm tongues from the surface, go up along the body and merge over the shoulders and head. The smoke is dark. When the body moves, the flame lags behind. |
| Blade fire | Thin flame layer 5–15 cm along the entire edge; flaps behind the blade. |
| Fire rain | Falling burning lumps with tail up and back; on the ground - a short focus on 1–2 s |

## How other projects solve this

- **Explosion - a ready-made flipbook from a simulation.** One explosion is shot in a frame atlas (EmberGen, Houdini, Blender) and played once in a particle’s lifetime. Next to put layers: flash, sparks, smoke, light for a split second, air distortion, trace of burning.
- **The projectile is head and tail.** Bright head, ribbon or chain of cards along the way, sparks, light goes after the projectile.
- **Fire on the body - particles from the surface of the grid** and several large tongues on the bones.
- **Pitfalls:**
  - scorching the middle into a white spot;
  - card facing the camera: a projectile flying at or away from the player turns into a circle;
  - the same explosion is noticeable on the third repeat: you need a turn, a mirror and two or three options;
  - the light of the explosion, turned on and off in one frame, flashes;
  - fire rain – dozens of large transparent cards behind each other, expensive on the pour.

Ready-made kits: Unity Labs (CC0) explosions and smoke - our smoke has already been taken from this set. The flame in the palm, the tail and the fire on the body are covered by our atlases of the flame of the torch and the vernaculars.

## What the engine can do and what is missing

He can:
- the script effect puts one particle effect by name, the state keys (in hand, flight, hit) change its numbers and name (`Effect`, `ParticleFx(base,key)`); the key copy saves our fields;
- the effects of the game are seen before the effects of the game (`ParticlesDefinitions::implGetDirect`);
- our flame: permanent card with inclination from oncoming air (`lean`), tongues with a share of the source path (`inherit`), wind, smoke from the tip (`plume`), marsh;
- source of particles on the body or weapon grid (`EmitterType::Mesh`) and chain of "particles producing an effect" (`pps_create_em`).

Lack of:
1. **Replacement of the game effect by name.** `particles.d` rejects the name that matches the game effect ("effect name conflicts with base PFX"). I need a clear replacement record.
2. **Multiple layers under one name.** Our fire is flame, tongues, sparks, smoke and haze, five sources. The script effect puts one. I need to write "together with this effect put more of these".
3. **Flames along the flight.** `lean` places the card at least 70° and keeps it on the bottom edge. For the projectile, the card should lie along the flight line, and the head should remain on the projectile. View of the projectile flying to the camera is not checked.
4. **A disposable flipbook.** It is not known whether a normal particle plays its atlas once in a lifetime or in a circle. The explosion needs the first option.
5. **Flashes of light.** The light of the effect is taken from the preset scripts; the color and flicker of our flames are not tied to it, there is no smooth attenuation after the explosion.
6. **Their fields on the source-grid.** `inherit`, the wind and tongues on the netting of the body were not checked.

## Method and order

Recoil order: what the player sees more often, then before.

1. **Sample: The whole fire arrow.** The most common fire spell, and it has all three main techniques: flame in the palm of the hand, flight, small explosion.
   - engine: name and layer replacement (points 1–2);
   - in the palm: flame and torch tongues in the hand, reduced;
   - flight: head is a dense lump of reeds, tail is a card of flame along the way, sparks and a thin smoke behind it (point 3);
   - hit: explosion from satin, sparks in the arc, smoke club, flash of light (points 4–5).
2. **Balls:** fireball, large ball with charge levels, storm and pyrokinesis - the same assembly is larger, the explosion is larger. Fireball and Large Ball – [note](fireball.md), Storm and Pyrokinesis — [storm.md](storm.md). Fire rain — [rain.md](rain.md). Weapons, Armour and Ritual – [weapon.md](weapon.md): Our engine does not show the effects of objects.
3. **Body fire:** the burning creature is visible after each hit (point 6).
4. **Fire rain**, price-measured.
5. **Weapons, armor, ritual.**
6. **Census of Fire from Creature Animations** (demon, Fire Golem, Dragons and) the Decision on Them. Inventory — [creatures.md](creatures.md).

Explosion atlas: kit first Unity Labs (CC0); the Blender simulation is only possible if it doesn’t match the color and shape.

## Acceptance

Movement is taken by clips, not by stop frame. Couples "'original | ours'" on Mac, night and day:
- spell in hand, standing and on the move, 3 s;
- fly across the frame, to the camera and from the camera;
- wall-and-substance; tape from 10 frames in a row for explosion;
- burning creature standing and running.

Figures:
- tail length of the projectile at head diameters (standard 3–6);
- time of explosion to full size (0,1–0,3 s) and time to extinction of fire (0,5–1 s);
-  Ryzen price: worst frame of fire rain and five explosions at once.

View is taken by the user on the clip.

## Done: Fire arrow, circle 1

18.11.2026, as the user says, "Yes, start.". Work content is not included; and this is a set `fb-view-7` (worker `working-34` and `particles.d/zz-magic-fire.json`).

Engine ([format](../../../../docs/asset-migration.md#world-data)):
- `replaces` — the recording takes place of the game effect by name (space 1);
- `with` — the recorder puts its layers together with (it space 2);
- `flipbook.once` — atlas once in a lifetime of a particle (4 space, code tested by test, frame not disassembled);
- tail particles (`inherit` between 0 and 1) are born along the emitter's path per frame: at 10 m / s they were heaped through 17 cm;
- `lean.max_deg` to 88: Flame card lies along the flight (space 3).

Arrow (`scripts/content/fire/magic_fire_set.py`, three game names and eight layers):

| State | Name of the game | What's worth |
|---|---|---|
| In the palm of your hand | `MFX_FIREBOLT_INIT` | flame card 12 × 16 cm with tilt from hand movement, small tongues |
| Flight | `MFX_FIREBOLT_CAST` | flame card 28 × 90 cm along the path, bright 60–70 cm comet trail from the original glow, head of the tongues, tail of the tongues, sparks, thin smoke |
| Hitting | `MFX_FIREBOLT_COLLIDE` | tongues, sparks in the arc, smoke clubs with "satin once" |

What the circles showed:
- the card with a slope is half a height below the emitter: the flame lay on 20 cm below the projectile. It's lifted by a `shpOffsetVec_S` half-high;
- one flame without glow in flight reads worse than the original: a thin, dim tongue versus a bright comet. The glow of the original is left by a layer - dense, short, with 0,6 projectile speed;
- the guard in the market runs off to the spell: after two shots, the shooting breaks down. The guard with the torch in the shot is burning with our torch flame in his hand, it's not the fire of hitting.

Couples "original | ours" on Mac, night, market (`.bench/magic-fire/firebolt-pairs.mp4`, outside git): in hand, side flight, shot from the front.

Not done or tested:
- hitting the wall and the creature is large: in the frame it is closed by the guard; how many seconds the game has the effect of hitting, not measured;
- light: the original is left behind, there is no flash when hit (spaces 5);
- tail length in the crosshairs of the head is not measured by frames;
- day, flight to the camera, price Ryzen;
- user view is not viewed.

** 1 round not accepted (2026-11-18):** two tails of different nature at different heights are read by a bug. Reason analysis, research, concepts and 2 (circle one body on one axis, not included in the game) — [firebolt-design.md](firebolt-design.md).

**Body fire:**  1 (study, concepts and circle languages on the body grid, not included in the game) — [body-fire.md](body-fire.md).

## What the user decides

- The death balls (`DEATHBOLT`, `DEATHBALL`) are shown in the original by the same red fire. Leave them fiery or it's a separate dark magic work.
- Do you need a burn mark on the wall and the ground after the explosion: in the original it is not.

## Not checked

- what 66 effects the game puts in practice: death balls, fire bow, arrow and armor can be remnants;
- what dragons breathe: the effect of `DRAGON_FIREATTACK` does not show any `VisualFx`;
- fire, which put animations of creatures - census in [creatures.md](creatures.md), in the frame is not viewed.
