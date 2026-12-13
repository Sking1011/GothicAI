# Firestorm and pyrokinesis

The next step of fire magic after a big ball with a charge ([fireball.md](fireball.md)). User's word
after the big ball (2026-11-18): "OK, continue.".

## Original

Disassembly of `VISUALFX.DAT` and `PARTICLEFX.DAT` (`scripts/content/fire/magic_fire_census.py`, instance fields):

- **Two spells, one fire.** Small Storm (`SPELLFX_FIRESTORM`, rune `ItRu_Firestorm`) and Large
  (`SPELLFX_PYROKINESIS`,  `ItRu_Pyrokinesis`) runes show the same effects in the hand, when charged and in flight.
  The difference is only the fly-off when hit: `MFX_FIRESTORM_SPREAD_SMALL` for small, `MFX_FIRESTORM_SPREAD` for large, and
  they have almost one number (speed 2,7 and 2,9 m / s). Light in flight 100 and 150 cm.
- **In my hand** (`MFX_FIRESTORM_INIT`) —  150 ball of `HUMANBURN` flashes per second in the 10 sphere cm, each growing from 6 to 36 cm
   0,5 s Four levels of charge put flashes on `MFX_FIRESTORM_INVESTBLAST1`…`4` (600 flash-per-second 0,7 s,
  the source is inflated by a 3–6 -fold) and the light is grown from 100 to 250 cm.
- **Flight** (`MFX_FIRESTORM_CAST`) — the same ball is twice as thick, flashes grow to 60 cm, 14 m / s script
  (engine flies 10 m)/ s, homing on target.
- **Hitting** — the wall and the creature are the same: explosion `MFX_FIREBALL_COLLIDE3` (third level of the large ball) and
  flight: 40 bands `MFX_FIRERAIN_RAIN` 20 × 100 cm with white trail the width of 8 cm flies directly in all directions at 2,7 m and
  fade out in a second. There are no burning lumps, arcs and smoke. The fire is on (`VOB_MAGICBURN`, our body fire is already on fire).

The engine does not calculate damage by area by the particles of the flight, but by the sphere of the effect source (`CollisionZone`: its size —
`shpDim` recording, 10 cm plus size of the creature). So our flight record leaves the source and its key as in-game:
it changes the look, not who is hurt.

## Real-world appearance

The storm's flight is an incendiary rupture: burning pieces are thrown out in all directions at a speed of several meters in the air
they fly down the arcs, they burn on the fly, and they pull a trail of fire and smoke, they drop sparks. A second or two, and they
quench fall. The nearest samples are rupture of an incendiary projectile, spray of burning tar, fireworks "peony" on the ground.

## How other projects handle this

The flight of explosion debris in games - particles with tails (tapes along the path of the particle) and secondary sparks; tail-gradient
from white at the head to dark red, torn by noise. Traps: the same tails in the form of smooth sticks; tail
different colors are read by two objects; lots of large transparent cards are expensive on the filler.

## Engine capabilities

- particle trail (`trlTexture_S`, `trlWidth`, `trlFadeSpeed`): tape along the path of each particle, u across, v along
  age, head top; brightness fades with age. Your texture can be substituted by name;
- air resistance and heaviness (`drag`, `flyGravity_S`) – arcs;
- there is no collision of particles with the world (`flyCollDet` engine reads, but does not execute): a lump that has gone into the ground disappears
  behind. The fire at the crash site, so there is no fire;
-  `with` layer is a separate source with its own random directions: it cannot follow each lump. All that
  then the swelling and the trailing sleeves.

## Circle 1 (2026-11-18)

 `scripts/content/fire/magic_fire_set.py` set, functions `firestorm()`, `flight()`, `spread()`:

| State | Name of the game | What's worth |
|---|---|---|
| In my hand | `MFX_FIRESTORM_INIT` | A large ball with a charge in 1,1 of its size: core, lump of looped fire, tongues, coals, heat |
| Charge levels | `MFX_FIRESTORM_INVESTBLAST1`…`4` | flare, tongues and sparks, grow in level in 1; 1,2; 1,45; 1,7 once |
| Flight | `MFX_FIRESTORM_CAST` | fireball flight in 1,3 of its size |
| Hitting | `MFX_FIREBALL_COLLIDE3` | explosion from the atlas ×1,6 (already standing at a large ball) |
| Small storm's surge | `MFX_FIRESTORM_SPREAD_SMALL` | 28 burning lumps from the atlas of the ball on 36 cm, 5 m / s up and sideways in arcs, melt behind 1 s; each has its own fire trail with a width of 13 cm on 0,45 cm |
| It's a big flight | `MFX_FIRESTORM_SPREAD` | same in 1,3 times: 36 lumps, larger, faster |

Texture of the trace is drawn with code (`explosion_atlas.py trail`, 64 × 256): white thread at the head in a torn redhead
it's blushing and tearing to the tail.

 `scripts/bench/magic-firestorm.bench` scenario: Storm in hand and shot, same shot in tavern wall from the side,
then a shot of pyrokinesis.

What the takes showed:
- **Both storms fly at the press, without charge** ( `T_FIBSHOOT_2_STAND` animation in the same second). Outbreaks
  the levels of charge in doubles are not visible: the game does not seem to put them. Replacement records are left, they're worth nothing.
- **His footprint was invisible.** The engine took the texture of the track (and tags) only from the base: its name gave black, and
  black-folded. Now `ParticleFx::loadTexture` is looking for it in its materials like a sprit of particles
  (`docs/asset-migration.md`); the textures of the base are as before.
- In the first take, the lumps on 28 cm with the end in 0,3 size were read by sparks of fireworks: the head at the trail is almost invisible.
  In the second, 36 cm with an end in 0,6 and a trail of 13 cm.
- The middle of the explosion in the light tavern is whitewashed like a large ball.

## Acceptance

User on the clips "original | ours": charge in the hands, hitting a storm, hitting a pyrokinesis. Numbers: lifetime
lumps (standard 1–2 s) and range (original 2,7 m).

User's word on clips of storm in hands, storm hit and pyrokinesis (2026-11-18): "I accept, further". Circle 1
received, then - fire rain.
