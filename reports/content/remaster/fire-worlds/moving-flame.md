# Flames in motion and in the wind: a study

 17.11.2026 user's word about the "torch in his hand: No, in motion the fire now looks bad. Also, he is poorly attached to the torch itself that the character holds. Let's do a recercis, how to make a moving fire that's influenced by the wind. How to make the flame visible, so that it moves from the inertia of the object on which it is located".

This is a study note.  1–5 steps and smoke from the flames are made (the "Made" sections below) and included in the work content set `working-34` 18.11.2026.

## Goal

The flame on an object that is moving and the flame in the wind behave as one phenomenon: the air passes the fire. Flames:

- it is solid and bright at any speed, without tears;
- he sits on the wick in every frame;
- tilts against the movement and in the wind, the stronger the faster the air;
- responds to a jerk and stop with a short delay, not instantaneously and not a train of several meters.

## What's wrong now

Analysis of the frames of the shooting 17.11.2026 (night, market, running, side view).

| What do you see | The reason is data and code |
|---|---|
| The flames on the run stand as a candle in a room | The Body of the Flame – Three Permanent Flipbook Cards (`steady`). They are carried behind the emitter entirely and are always vertical: no inclination, no bending (`pfxbucket.cpp`, `pfx.vert`) |
| Behind the hero hangs a chain of individual lights up to 2 m long |  `OWN_TORCH_LICKS` languages are born in the 30 world once per second and live with 0,42. On the run about 5 m/s between neighboring 17 cm with a width of 13 cm: gap. All the particles are born at one point, the current location of the emitter (`tickEmit`) |
| The flame appears to be torn off the torch | Three possible causes, none measured: the card is tied in the middle in 18 cm above the wick, not the base; fire may lag behind bone per frame (8 cm at 60 frames / s and 5 m / s); the torch itself is dark at night, and the flame hangs over an invisible stick |
| The original flame is pulled back solid tape | His clubs are large (overlapping) and live in world: the slope from the movement is obtained by itself. The tape length 1,5–2 m - longer than in life |

Footage: `.bench/oldworld-fire/run-strip-own.jpg`, `run-strip-original.jpg`, `run-zoom-own.jpg` (outside git).

## Like it's in life

Numbers below - estimates on known dependencies of fire science (height of the Heskestad flame, speed of McCaffrey gas, frequency of pulsations of Chetegen, slope by Frood number). The network was broken when searching, and the coefficients for the primary sources were not checked; the surveys found confirm the type of dependencies and the spread of the inclination coefficient 1,2–1,9. For our task, we need an order of magnitude.

- **Torch.** Power 2–5 kW, flame 25–40 cm, gas rises at a speed of 1–2,5 m / s. A particle of gas lives in a 0,15–0,3 flame. Pulsations – 5–6 once per second at the 6–8 cm.
- **The flame has no mass of its own.** "Inertia" is a trace of hot gas: a flame is a line of portions of gas released from the wick during the last 0,15–0,3 s Therefore, the motion of the torch and the wind are the same: only the air is significant relative to the wick.
- **Slope.** The tangent of the angle from the vertical is approximately equal to the ratio of the air velocity to the velocity of the gas rise; froud number `tan θ ≈ k·U/√(g·H)`, `k` from 1,2 to 1,9. Single small flames are tilted at 50–70 % weaker than the formulas for large foci.

| Chance | Air past wick | Vertical inclination |
|---|---|---|
| It's cool | 0 | 0°, only shiver |
| Step | 1,5 m/s | 35–45° |
| Run | about 5 m/s | 65–75°, flame almost lies |
| The wind of the world (`WorldWind::sample`) | 2,2 m/s, gusts to 5,65 m/s | 50–75° open-air |

- **Length.** In the wind, the flame does not stretch in meters: the best mixing burns gas faster. The visible length remains near the height in the calm, up to one and a half times. It becomes narrower, brighter at the base and ripper to the tail.
- **Response.** The flames fall back behind 0,1–0,3 s At the stop, the tail comes forward and the flame briefly swings behind the vertical, then stands up.
- **Sparks and soot** they are in the air, and they are in the wind, and they are in the wind.

## How other projects do it

- **The body of flame is in the space of the object, the tail is in the world.** The usual solution in Unity and Unreal: the flame of the torch is counted in the local space, so that it does not lag behind, and sparks and smoke in the world ([discussion Unity](https://discussions.unity.com/t/smoke-on-a-moving-object/783541)). Trap: Local space turns flame with hand; only be treated with a binding position, without turning ([forum Unreal](https://forums.unrealengine.com/t/how-to-maintain-particle-direction-when-the-parent-object-is-rotated/13865)). We have already done this: `up_cm` and the transfer of permanent cards.
- **Slop and bending of the card in the shader.** The tops of the flame are shifted along the mask of height: the base is standing, the tip goes farthest ([ Unreal forum, shift on top coloring](https://forums.unrealengine.com/t/vertex-painting-and-world-position-offset-problem/344687), [flame-shader Godot](https://godotshaders.com/shader/stylized-botw-fire/)).
- **History of speed.** The tip of the flame takes an older speed than the base: an arc and a delay are obtained ([ Unreal forum, "grease" mesh](https://forums.unrealengine.com/t/world-offset-bend-in-material-mesh-smear/1286699)).
- **The speed of the = particle is lift + wind + its own.** This is how the academic model of fire particles is arranged ([Fuller etc., I3D 2007](https://www.cs.ucdavis.edu/~hamann/FullerKrishnanMahrousHamannJoyFirePaperFor_I3D2007AsSubmitted11012006.pdf)).
- **Pitfalls.** Inheritance of speed in local space counts motion twice. Particles born once per frame at one point give beads at speed. Bones, updated after particles, give a backlog per frame. The card's anchor point in the middle, not the base, breaks off the flame when tilted.
- **Volumetric light with rays** (real-time simulations – a) different order of price; no need for torch.

## Engine capabilities

There is:

- flipbook permanent cards following the emitter (`steady`, `ImplEmitter::steadyAt`);
- vertical shift of the `up_cm` tree record: fire does not tilt with the hand;
- vortex particle-fence (`curl`, `drag`, `pfxmotion.*`). The code says: speed goes out to zero, there is no "wind in the world";
- one wind of the world `WorldWind::sample` (`physics/worldwind.h`): it already swings the fabric and vegetation;
- flashing of a flame and a lamp from a single signal (`flicker`, `flicker_from`).

No:

- wind-movement;
- the emitter's speed: the basket of particles only knows its position;
- the tilt and curve of the card: it is always vertical;
- particle birth along the emitter path inside the frame;
- signs of "under the roof" by the fire: the wind in the house should not blow.

## Approach

One value per emitter is **air-breath past**: the wind of the world with a shelter coefficient minus the emitter speed, smoothed by a spring with time around 0,15 with a small flight. It's all coming out of it.

1. **Tethering.** Measure the gap: debugging tag at the point of the wick, shooting 60 frames / s, step by frame. If the fire is behind the bone, correct the order of the frame. Move the card binding point to the base of the flame.
2. **The body of the flame bends and bends.** The permanent card receives a shift vector: the base is on the wick, the tip goes through the air, the height is the arc. The angle above with the limit about 70°; in high air, the card is slightly shorter and brighter at the base. Shift is considered in shader (`pfx.vert`), the vector is in the free field of the particle.
3. **Tail without tears and no longer than a flame.** Languages are born along the emitter's path per frame, and their number grows at a speed so that neighboring overlaps. Part of the emitter's movement they inherit: the tail on the run is kept within 40–60 cm, not two meters.
4. **Sparks, soot, marsh** — in a world with wind demolition: `drag` pulls speed to wind, not zero.
5. **Wind on standing fire.** Same slope at fires, roasts, torches on walls. Coefficient of shelter in the layer: in the room 0, on the street of the city less than in the field. The wind power for fire is a separate number: with the full wind of the world, the street torch would lie under the 60°.
6. **Light.** The lamp goes behind the middle of the tilted flame; in high air, flickering more often and deeper.

The order of work: steps 1–3 on the torch in the hand (he sees the trouble best), then 4, then 5–6 on the fire of the worlds. The particle files belong to the `platform` layer: before the merge - the run of the island.

Price: one spring per emitter on the processor and several operations in the shader of the tops; no new passages or textures. Measure on Ryzen the pair "was | became" on stage with many lights.

## Acceptance

Movement is taken by clip, not by stop frame. Couples "Original | Ours," Night and Day:

- side view: worth → step → run → sharp stop;
- turning and flapping (torch pulling and removing);
- back-view;
- standing fire in the wind with a gust: torch on the wall, fire, brazier; the same fire in the house, without wind.

Staff measurements:

- base of flame no further than 3 cm from the torch head in each frame;
- tilt on the step and on the run - according to the table, ±10°;
- between the adjacent elements of the tail there is no clearance in any frame of running;
- response time to the snatch and stop 0,1–0,3 s;
- fire-length on the run is not more than one and a half heights in the calm.

Finally, the view is taken by the user on the clip.

## Doing: 1–3 steps on torch in hand

17.11.2026, as the user says, "Yes, start.".  `fire-worlds-7` set, not included in working content.

- **Engine.**  `particles.d` records have two new fields ([format](../../../../docs/asset-migration.md#world-data)). `lean` tilts a permanent flame card through the air past the emitter: air minus the emitter's motion through the spring. `inherit` gives a living particle a fraction of the emitter's path.
- **Content.** Effects of a torch in the hand `OWN_HAND_FLAME`, `OWN_HAND_FLAME_SIDE` (`lean`: rise 1,8 m/s, limit 70°,  0,12 s) and `OWN_HAND_LICKS` (`inherit` 0,75) are the heirs of the wall torch effects (`world_fire_set.py`). Fire on site unchanged.
- **Tethering.** The card now stands on the bottom edge, not tied in the middle. In footage of step, running and standing, the base of the flame sits on the torch head; there is no visible backlog of personnel. The mark at the point of the wick was not measured.
- **Pair view of the Mac** (night, market:)at the step the flame is tilted back, on the run lies under the corner limit, at the stop stands up; there is no chain of individual lights behind the hero. From the back the flame is visible, but it is noticeably smaller than the original, and the ground below it is darker and redder - this is the size of the flame and the color of the lamp, they did not change.
- **Not done:** response time and angles are not measured; the wind of world, the demolition of sparks and soot, the light behind the inclined flame (steps 4–6); price Ryzen; day, first person, torch at NPC.

## Done: steps 4–5, wind

17.11.2026, by the user's choice "Wind and sparks". Work content is not included; parts not reassembled.

- **Engine.**  `wind` field `particles.d` records - the share of the wind in the world. The `lean` card tilts in the wind, the `drag` particle it carries. There is no wind under the roof (beam up at 30 m), behind the wall in 6 m on the windward side remains 0,35.
- **Content.** `scripts/content/fire/fire_wind.py` gives wind to the effects of fire, brazier, hearth and torch: flame - `lean` and fraction 0,5; tongues - resistance 2 1 / s with upward thrust, fraction 0,5; spark 0,6; smoke 1; marevo 0,5. Gas Rate: 1,8 Torch, 2,2 Breathe, 2,5 Fire, 2,8 Fire m/s – the higher the flame, the less it lies down. Candles of wind can't feel.
- **Pair view of the Mac** (night, port, camera across the)wind: the fire leans and swings with a gust, the brazier lies in a gust about half, the smoke blows away; the house is as flat as without wind. The wall torch under the roof overhang of the wind did not receive - so conceived by the probe.
- **The proportion of 0,5 is my number.** At 0,33, the tilt of the fire was on average around 16° and was not readable on the frames.
- **Step 6 was not taken:** the lamp would have moved to 15 cm at a range of meters - not visible.
- **Not done:** focal points not measured; price Ryzen; day-day; open wall torch and street lamp not removed; torch in hand in the wind not removed.

## Done: smoke from tilted flame

18.11.2026, according to the user: "We need to refine the smoke to better follow the flame, because now it is not fully correctly emanating from the fire.".

- **Reason.** Smoke emitters, sparks and haze stand vertically above the fire. In the wind, the flame is tilted, and the smoke was born away from its tip and the first seconds went up: the resistance was gaining wind only for 3 s the air.
- **Engine.**  `plume` field: The particle is born at the same distance along the tilted flame and at the speed of its wind.
- **Content** (`fire_wind.py`): `plume` the fire, the fire, the fire, the fire, and the torch, with their heights above the base. Everything above the fire takes a share of the wind of the 0,5 flame (formerly 0,6 sparks, 1 smoke): with full wind, the smoke was ripped from the flames and stretched to invisibility. Street lights smoke is 1,7 times denser at birth: it is no longer stored by clouds above fire.
- **View Mac** (night, port:)smoke of fire and brazier comes out of the tip of the flame and goes in the wind at the same angle.
- **Not done:** day, torch in hand and wall torch with new smoke not removed; the cloud of smoke over the fire in calm (in the house, under the roof) remained the same.

## What the user decides

- How much the wind puts a standing fire in the city and in the field (step 5): in life - strongly, for the kind of game, it may be worth taking a third.
- Do you need a short tail, like in life, or a long ribbon of the original.
