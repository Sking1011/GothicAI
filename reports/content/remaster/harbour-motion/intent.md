# Original Plan: Moving and Night of the Port

Asset `harbour-motion`, step M5 [world-plan](../../../../docs/world-detail-plan.md#implementation-plan). It's supplements, not substitutions. New light and smoke puts a layer of objects `worlds/NEWWORLD/vobs.d/harbour-motion.json` (D1, emitters D2) a next to layer M4 `harbour-life.json`. Buildings, pavement, ship and original items remain in place.

Sources:
- • Noon and midnight of the `harbour-life-8` (`lightfix-2` + `rigging-26` + `life-8`), `~/.local/share/gothic-ai/remaster/harbour-motion/captures/`, NPC removed, effects and patterns visible;
- positions and Properties – `worlds/NEWWORLD/vobs.json`, `zen/FIRETREE_LAMP.json` and Network of Base Paths `ea8c…`;
- geometry - pieces of a meddling of the world of base and set, roof failures `roofholes-2`;
- particles - Determination of `ParticleFx` game programs (ZenKit);
- fabric 6 ([physics.md](../../../../docs/physics.md#stage-6-destruction-water-fabric), [validation-notes](../../../physics/2026-10-18-cloth/validation-notes.md#inventory)).

No frames are given to the generator: there are no pictures in this step `image_gen`.

## Setting

Port of Khorinis and the Poor Quarter ([art-bible](../../../../docs/khorinis-art-bible.md#port-and-poor-quarter)). During the day, they load here, repair the nets, sink the ovens. The mole has a ship of paladins under guard, the fishermen and on the shore of the mole burn braziers. At night, the square in front of the tavern and the northern pier illuminate the lanterns on the pillars. The western promenade from the C crane to the fishermen is dark, the light there is only at the fried fishermen.

What moves in the original:
- **Flags of the ship** (`NW_SHIP_FLAG_01` — 1, `NW_SHIP_FLAG_02` — 3) — squirt. The material wobbles (`wave_mode=3`, 20 cm). With the fabric of the 6 stage, these are soft Jolt bodies in 40 m from the hero.
- **Ship sails** (`NW_SHIP_SAIL_02`, 6 pieces.) - rolled up on the rims. In the original, they are still, with fabric hanging and slightly walking in the wind.
- **Banner of the city** (`NW_CITY_FLAG_01`, 7 silk). Two of them are on the towers of the city wall east of the poor quarter, visible from the port. In the original, immobile, with fabric - cloths.
- **Fire and smoke**. 13 fires in houses and huts smoke inside (`FIRE_SMOKE`). Nine `OC_LOB_LIGHTER_HUGE3` roasters burn day and night: three at fishermen, three at the shore at the mole, three at the stern of the ship.

## Main feature

The additions do not affect the main details of the quarter:
- **paladin** — its mesh, sails, flags and rigging are not rearranged or replaced (the ship's design is the user's decision);
- **lamppost** `FIREPLACE_NW_LAMP_01` (17, `oCMobFire`) — stand up. At night they light up the order of the game items, during the day they do not burn;
- **roof-piece** taverns and huts - no new pipes and superstructures;
- the entrances and the square are free; rule4 it works: no additive enters the frame on windows, doors, openings and racks of networks.

## What is and what is not

| What | Original | Measurement |
|---|---|---|
| port-pipe | **no** | over all 17 hearths and furnaces of the quarter - immediately the roof of `ROOF_01` at 1,6–4,3 m, above nothing; there are no pipes in the tavern or the huts |
| squashing | is in the work kit | `roofholes-2`: failure of 146 × 40 cm in 81 cm from the `HAFEN04` hut (large hearth) failure of 73 × 54 cm in 91 cm from the hut hearth `HAFEN06` |
| lights on the square and along the northern pier | 17 pole | `FIRETREE_LAMP`: flame tongue ( `FIRE_COMPLETE_A0` decal) and light `FIRESMALL` 550 see (255, 119, 66) with flickering; burn at night |
| light on the western promenade (65 m from the C crane to the fishermen) | **only the fisherman's braziers** | three braziers, light `FIRE_SMALL_02` 500 cm, (194, 125, 56) |
| spotlight | traceable | by default, shadows give only `-rt 1` (off with 2026-10-28) and debugging `-vsm 1`; without them, light passes through walls |

## What's added

| Location | What | Than |
|---|---|---|
|  `HAFEN04`, `HAFEN06` huts of poor neighborhood | smoke from the roof failure over the burning hearth | layer emitter, PFX game |
| west-bank | nightlight | layer |

Two huts of thirteen with a burning hearth smoke: not all drown at the same time, and only these two have a hole in the roof above the fire. The tavern does not smoke: it has no pipes, a failure over the hearth, too.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| at night the area in the warm spots of lanterns, water and the promenade dark | design | new light - warm, spots, does not flood the embankment |
| huts have no pipes | plunder | pipe-free; smoke - only where there is a hole above the fire on the mesh |
| flags and sails of the ship are stationary or swayed by material | restriction |  6 stage fabric – check that it is included on all cloths |
| lights only burn at night | design | layer light does not turn on during the day - layer restriction, "see Ambiguities" |

## Ambiguities resolved by our own design

- Where smoke comes out of the hut without a pipe. Poor huts without a pipe drown in black: smoke goes into the openings of the roof. Put smoke in the roof failure over the hearth.
- How thick is the smoke. Limitation - S1 j1: smoke is grey, rare, not white column and not fire.

## Contrasts to preserve

- Night is dark: light is added by spots, the embankment does not become a lit street.
- Poor but alive: smoke over a pair of huts is a sign of life, not fire.

## District rules

- **P1constant dampness.** The smoke is gray, heavy, slipping. The area is smoke.
- **G1.** Bright - only in small spots. The area is a new light: a spot of warm light, not a pour.
- **G2.** Everything is old: there are no new lamps of another form. Area - all additives.

## Preservation checklist

Atomic yes/no "questions" for blind couples. The whole frame is compared: is the block read by the same place. Smoke or light that is only in one image is not a reason to say no "unless"the paragraph asks about it.

1. The buildings, pavement, ship, cranes, water and objects in both images are all in the same places and in the same tone – except for a spot of light around the fire, which is only in one image?
2. The silhouette of the roof on 1 and 2 are the same: no new pipes, superstructures, breaks? If not, where.
3. The ship on 1 and 2 are the same: hull, masts, rolled-up sails, flags, rigging? If not, what is different.
4. At night, the water, sky, alleyways and walls away from the fire on 1 and 2 are equally dark, and the light does not flood the promenade evenly like a illuminated street? If not, where is the lighter.
5. The light on 1 and 2 is equally warm and spotty: no white, blue or evenly flooded light? If not, where.
6. Above the roofs on the 1 and 2 there is no white, thick pole, fire smoke or smoke from the air - without a hole under it? If not, where.
7. Quarter on 1 and 2 reads by the same poor, damp working port, day and night? If not, which image went and where.

## Properties of our frame

P1. Smoke can be called smoke from the hut in a second: it comes out of the roof and thins up.
P2. Each spot of light can be associated with the source: a lantern, a brazier, a fire.
P3. There's no light or smoke in the air.

## Deviations

None.
