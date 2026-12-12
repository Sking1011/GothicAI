# Fire on weapons, armor and in ritual

Next step of fire magic after fire rain ([rain.md](rain.md)). User's word on the rain (2026-11-19):
"I accept".

## Original

 `VISUALFX.DAT`, `PARTICLEFX.DAT`, `GOTHIC.DAT`, and Worlds `Worlds*.vdf` (2026-11-19):

| Fire | Subject matter | The effect | Where do you meet |
|---|---|---|---|
| The sword of fire | `ITMW_BELIARWEAPON_FIRE` (beliare's claw, two-handed) | `SPELLFX_FIRESWORD`: 150  `HUMANBURN` flashes per second on the blade grid, grow from 5 to 50 cm per 0,3 c and rise;  `FIRE_SWORD_ATTACK` and `FIRE_SWORD_HIT` strike keys are twice as thick | only in the debugging assistant `STORYHELPER_KAPITEL6ANFANG` |
| Fire armor | `ITAR_FIREARMOR_ADDON` (xardas armor) | `SPELLFX_FIREARMOR`: 180  `SHADOWBEAST_FIRE` flashes per second on the armor grid and black smoke `SMOKE_MODEL_KAIRO`, light 5 m | only in the Testing Dialogue `DIA_AYA_EXIT_INFO` |
| Fire bow | `ITRW_ADDON_FIREBOW` | `SPELLFX_FIREBOW`: 120  `HUMANBURN` flashes per second on the bow grid, without lifting | lies alone in the world of Khorinis |
| Fire arrows | `ITRW_ADDON_FIREARROW` | `SPELLFX_FIREARROW`: the same is true of the arrow grid, the light grows to 4 m | lie next to the onion, three |
| Ring ritual | — | `SPELLFX_RINGRITUAL1` — the storm is a small storm (already ours, [storm.md](storm.md)); `SPELLFX_RINGRITUAL2` — circle of fire with a radius of 10 m on the ground, 50 languages per second 3 s | once per game, in the history of addon |

**Our engine doesn't show the effects of objects at all.**  `C_ITEM.effect` is read from scripts, but neither the world nor the world
hands, and his body does not set him. In the original, it is carried by 280 objects: weak flickering of stones, runes and trifles (150),
flickering of amulets and rings (63), claws of Beliaar with black smoke (41), potions and tricks (13), staffs of magicians (5), magic
fire bows and arrows (6), fire sword and armor (2). All this is now in play without its effect, the fire bow and
arrows, too. Inventory — [effects](../../../engine/2026-11-19-item-effects/README.md).

## Conclusion

Sword fire and armor are not found in the usual game. Bow and arrow fire cannot be replaced until the engine shows
effects. This is a separate work in the engine: when the effect is standing (lies in the world, in the hand, on the belt, on the body) and on the
net. All 280 objects need it, not just fire.

## Fire bow, circle 1 (2026-11-19)

The effects of objects returned to the engine ([note](../../../engine/2026-11-19-item-effects/README.md)), and the fire of the bow
`FIRE_BOW` substituted (`magic_fire_set.py`, `fire_bow()`). It is made by the same technique as fire on the body
([body-fire.md](body-fire.md)):
- flame languages 14 × 22 cm are born on a bow grid, 120 per second, live 0,38 s;
- languages go up the world and just behind onions on the go;
- coal-fresh;
- light 2 m.

Fire game - clots of `HUMANBURN` flashes all over the bow, without light.

 `scripts/bench/item-effects.bench` scenario: Night at the tavern, bow on the ground, on the back and in the hand. Couples "' | game is" ours' filmed
on Mac. Stretched bow not removed: particles are born on the onion grid at rest ([restriction](../../../engine/2026-11-19-item-effects/README.md)).
Fire Arrows - after the engine gives effect to the arrow in flight.

## Fire arrows, circle 1 (2026-11-19)

The arrow received an effect in flight and after hitting ([ 2 effects of objects](../../../engine/2026-11-19-item-effects/README.md)),
the `FIRE_ARROW` arrow fire is replaced by its own (`magic_fire_set.py`, `fire_arrow()`).

**Design intent.** The fire arrow burns with a stake with a resin wound behind the tip, not the whole pole. The game burns flashes
`HUMANBURN` all over the arrow grid, 120 per second. In flight, the flame of the pakli is pressed back by the oncoming air along the
arrows, and the stuck arrow rises up.

The `ITRW_ARROW.MRM` grid is along X: tip on −71…−57 cm, plumage on +9…+23 cm. The projectile matrix unfolds
−X during the flight. Paklya - point −52 cm in arrow axes (`ARROW_TOW`). It grows out of it:
- flame 24 × 34 cm with an inclination through the air, like a fireball: in flight pressed back, the fixed arrow is standing;
-  13 × 20 cm, 30 per second. They follow an arrow with a share of 0,9 and leave a short tail in flight;
- corns that are lagging behind in flight;
- tar-smoke.

Lights are playful (`FIRESMALL`). Its radius by arrow level: 100 cm in hand, 300 in flight, 400 after hitting.

 6–9 cm cards were invisible: in the texture of the flame of the torch, the fire itself occupies a small part of the card. Sizes
now, like a torch in his hand.

**Scripts:**
- `scripts/bench/fire-arrow.bench` — two real firebow shots into the ground at the tavern at night: an arrow in the hand,
  side-flight in deceleration ×5, stuck arrow and it is through 20 s;
- `scripts/bench/fire-arrow-ground.bench` — two-arrow.

The video of the pairs " | Our Game" was shot on Mac (`.bench/item-effects/fire-arrow-pairs.mp4`, outside git).

**What didn't work out: a stuck arrow.** Our engine puts a sticking arrow at the beginning of its grid. Isa
94 see arrows 71 goes into the ground or body with a tip and pikes, the outside remains plumage. The fire of the game is there
it is visible because the pole is burning, and ours is underground.

Original: (`oCAIArrowBase::ReportCollisionToAI`, [g2-rmk](https://github.com/Hedede/g2-rmk)): Arrow
it faces its frame, that is, the point, and gets stuck only in the tree - shifts to 15 cm deep. From earth and stone
she bounces and lies down. It doesn’t stick in the body and disappears almost immediately.

The depth of the landing is decided by the engine, not fire. Corrected in PR 1640 ([note](../../../physics/2026-11-19-arrow-pin-depth/README.md)):
the point enters the entry point to the depth of the material - the 8 tree cm, the earth 15, the stone 2, the body 12. Firearm pack
in the ground burns at the surface (contract: 4 cm above it), in the tree and in the body - outside. Re-sold the same one
`fire-arrow.bench` (2026-11-20): the two arrows are on fire above the ground, ours is on the pile near the ground
pole-play. Through 20, the fire goes out, the arrow sticks out. Video - `.bench/item-effects/fire-arrow-stuck.mp4` (outside git).

User's word on the roller of a stuck arrow (2026-11-20), to the "question Take landing and fire stuck
Arrows?"I "accept, further.". Landing and fire of the stuck arrow accepted.
