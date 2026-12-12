# Fireball

Second step [work-work](README.md): balls are the same build as the adopted [fire-arrow](firebolt-design.md),
bigger, and a real explosion. Here is a common fireball (`INSTANTFIREBALL`, rune `ItRu_InstantFireball`).

## Original

They are the same as ours: in the hand and in flight - a luminous lump of the same round-eyed; blast
(`MFX_FIREBALL_COLLIDE1`) — a dozen yellow balls with rays-tapes that fly and go out in a second.
There is almost no light from the explosion (preset `FIRESMALL`, point 1 m). The standard of life - in [README](README.md), line
"Fireball explosion:"flash shorter than 0,1 s, fireball inflates beyond 0,1–0,3 s, clubs and rises,
sparks along the 1–2 arc c, the smoke remains.

## Circle 1 (2026-11-18)

Name substitutions in `scripts/content/fire/magic_fire_set.py`, function `fireball()`:

- **In my hand** (`MFX_FIREBALL_INIT`): the flame is twice as large as the arrow, inside a round white core and a crown of vernaculars,
  so that the ball is read, not the candle.
- **Flight** (`MFX_IFB_PFXTRAIL`): one body on one axis, like an arrow, is twice as thick; head-nucleus and numb of tongues,
  ignition. The second plume of the game (`MFX_IFB_CAST`, clouds of fire to the target) became a rare placer
  coal: two different plumes next to the user at the arrow rejected.
- **Explosion** (`MFX_FIREBALL_COLLIDE1`), one outburst: flash, 150 languages that air stops in a meter,
  second slow club that rises, 180 sparks arc, smoke for three seconds, heat and its light at 8 m,
  fade-off ( `light`).

Scenarios: `scripts/bench/magic-fireball.bench` (hand and flight, night, market), `magic-fireball-hit.bench` (wall
taverns). Shot on Mac. The user hasn't looked at the circle yet.

## Circle 2: Atlas of the explosion (2026-11-18)

Users asked about Unity Labs: "Yes, download". Atlases of explosions and fireballs from
[page-page](https://unity.com/blog/engine-platform/free-vfx-image-sequences-flipbooks); license:
"Here are some image sequences we want to share with you under CC0 license". The archives are outside git, in
`~/.local/share/gothic-ai/content-sources/unity-labs-vfx/`; not copied to the vault.

| Archives | SHA-256 |
|---|---|
| `Explosion02HD-flipbooks.zip` | `e50413b9b7adaf2b85ee81c25fcf8e6ee9365e9912f2fa6b35875e25d5ddf3e6` |
| `FireBall01-flipbooks.zip` | `f60de3f2ce56f941d6f089ea4ea93e3ae51c63fac84c1aa0d6615022f8647010` |

Downloaded too `Explosion00`, `Explosion01`, `FireBall02`–`04`; we're out of business.

- **Explosion** — `Explosion02HD`, 25 one explosion: a white ball bursts into a fire and ends in a dark club.
  `scripts/content/fire/explosion_atlas.py` divide it into two atlases 8 × 4 over 256 px: fire (folded with the stage,
  `OWN_EXPLOSION_FIRE.TGA`) and (smoke mixed and illuminated, `OWN_EXPLOSION_SMOKE.TGA`). They're played by two particles
  at one point, once for 1,5 s  60 instead of 150, second club of reeds removed.
- **Ball in flight** — looped `FireBall01` (64 frame, `OWN_FIREBALL.TGA`) coma around the core.
- Atlases are part of the set: `magic_fire_set.py pack --atlases <папка>` puts them in the `materials/`.

What is seen in the takes: the explosion is read by one club of fire, not by scattering candles. Smoke thin and brown, in a light tavern
barely visible. The first two frames of the explosion are white discs: this is a simulation, plus a flash. The user watched the clips of the explosion and flight and said: I "accept, furthermore." (2026-11-18).

## Big ball with charge (2026-11-18)

`CHARGEFIREBALL`, rune `ItRu_ChargeFireball`. In the original - a chain of yellow round in flight and a small flash.
The game shows the same effect in the hands while the charge is rising, and in flight (`MFX_CHARGEFB_CAST` and `_L2`…`_L5`),
so the big ball doesn't have a standing flame card: the core, the lump of looped fire, the tongues that remain
the fire (is in the fire, the fire is in the fire, and the fire)is in the fire. Size by level: 0,8 · 1 · 1,25 · 1,5 · 1,8
ball-ball. Explosions - same explosion from satin, bigger: `MFX_CHARGEFB_COLLIDE` ×1, `MFX_FIREBALL_COLLIDE2`
×1,3, `…3` ×1,6, `…4` ×2. Level set – short flash with sparks (`MFX_CHARGEFB_INVESTBLAST`). In the set
these are functions of `charge_ball()`, `blast()`, and `charged_fireball()`; the explosion of a normal ball is going to be the same `blast()`.

 `scripts/bench/magic-chargeball.bench` scenario: 4,5 charge with hand, then same shot from the side of the wall.
What you can see: the ball grows in the hands and reads the ball; in the light tavern, its middle is whitewashed. Full-charge explosion
in the double is not larger than usual: which of the explosions the game puts on what level, not disassembled, and the engine at each
the original (and the original) is also a "invalid particle system: MFX_FIREBALL_COLLIDE".

User's word on the video of the charge, shot and original (2026-11-18): "normal, continue". Circle 1 accepted, then the storm.

## Not done

- There's no burn mark on the wall.
- Storm, pyrokinesis and death balls are untouched: the death balls in the game put the same `MFX_FIREBALL_INIT` and `MFX_IFB_PFXTRAIL` and now also shown by the new fire.
- Human hit, day in flight, night explosion in the open air and price not removed.
