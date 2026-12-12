# The Edda hearth is one thing: boiler, stones, firewood, coals, fire

User, 2026-11-01, after second fire failure:
- "Just from different points of the stream of fire, alternately changing ... it is clear that the fire is not real";
- "they are completely uncharred, uncharred, and uncharred";
- "to consider compositionally completely, not to improve each element separately, but first to think about the composition, and then to think about how to implement it correctly".

## Why fire doesn't read real

Mistake in design, not settings.

1. **Wrong fire model.** Each `OWN_POT_FIRE_FB` card is a whole small fire of three logs with its own flat base. Six to fourteen of these fires are ringed around the boiler and in turn are born and extinguished: hence "jeeps from different points". There's a fireplace under the boiler. The flame grows from the coals and ends of the firewood, beats at the bottom of the boiler and goes out where there is a gap.
2. **Fire is not fuel-related.** Tongues hang over pure logs and stones. No coals, heat in cracks, charred ends, ash.
3. **Fire is not related to boiler.** The flames do not lick the bottom or lick the sides from below. There's no soot on the boiler.

## How it works in life

The boiler on the fire is the same hearth as the original: an uneven ring of 8–9 stones 1,1–1,2 high 0,16 m. The boiler stands right on the rocks ([plan-sheet](intent.md)). There is a hole below it, the height of stones, and there is fire in it.

Numbers - limiters, acceptance - by eye on the clip.

- **Woodwood.** 3–4 log   5–8 cm, length 0,6–0,9 m. They are stuck under the cauldron through the gaps between the stones, the "star", and moved as they burn. Each log is lengthy:
  - inner end under the boiler burns: 10–20 cm coal with orange heat in cracks, rings;
  -  10–20 cm of charred black wood;
  - outside the ring is a whole log with bark.
- **Coal and ash.** Under the boiler lies a pile of coals   about 0,4 m: glows orange-red, brighter in the middle, the heat slowly pulsates. Around and in between - gray-white ash, the stones ashes.
- **Flames.** Under the boiler it is almost not visible: it is covered by stones and the boiler itself. You can see the languages in the gaps where the logs enter. They break out, bend up and crawl along the wall of the boiler on 20–40 cm, to the middle of the belly. Downstairs, yellow-orange, orange-red at the tips. The air is shaking above the edge with heat.
- **Light.** Below is illuminated the belly of the boiler, the inner sides of the stones and the ground in the gaps. Light flickers with tongue frequency, 2–10 Hz: it is visible throughout the environment.
- **Cauldron.** Bottom and belly up to half in soot, velvet-black, without shine. Above is a rusty-gray scale, at the edge - metal. Steam comes from the brew, smoke - on the sides of the boiler outside.
- **Stones.** The insides are smoky black, the outers are dusty, it's already in the concept of the set.

The original Gothic here gives a fireless boiler on a ring of stones. Edde flame added by user decision. The shape of the boiler and the ring, the place and the poor yard remain as the original. The only thing new is what makes fire real: firewood, coals, flames, soot, light.

## Like they do in games

- Fire fire is collected from several layers: flames on flipbook, coals, smoke, sparks, air trembling, flickering light. A separate shader is needed for a burning tree: dark bark, glowing cracks, a pulsating mask of heat ([fire-blast UE4, 80.lv](https://80.lv/articles/creating-a-campfire-vfx-in-ue4)).
- Languages tied to fuel. Emitters produce flames in places of burning trees, not in circles ([fire-blow Realtime VFX](https://realtimevfx.com/t/bruno-afonseca-sketch-48/19028)). In one of the analyses, flames are not particles at all, but motionless meddlings with a flipbook and top animation: the language grows out of its place and does not go anywhere.
- The heat of coals is a radiating mask: orange-red, brighter in cracks, fades and flares up with a slow noise in time ([heat-mapping](https://aitextured.com/articles/mastering-seamless-pbr-fire-textures-realistic-3d-fire-effects.html)).
- The flame that flows around the object is simulated with it: the boiler is an obstacle (effector) in the Mantaflow ([of obstacles to Mantaflow](https://packtpub.com/en-ec/product/learn-blender-simulations-the-right-way-9781803234151/chapter/chapter-1-an-introduction-to-mantaflow-2/section/what-you-need-to-create-a-simulation-ch02lvl1sec06)).

## Current implementation

- **flipbook** in `particles.d` particles: atlas to 8 × 8, each particle has its own frame, vertical cards (`yaw`), mixing frames. Tested in Edda's boiler game and dough `gothic-vob-layer-test`.
- **Mantaflow and Cycles**  Ryzen: Run the simulation with render takes about 10 minutes.
- **Soft particles, HDR, bloom, fire light on smoke and steam** — done ([fire-fighting](../../../engine/2026-11-01-fire-rendering.md)).
- **There are no radiating maps in the mix.** `materials.json` knows `albedo`, `normal`, `orm` near water — `turbidity`. The heat in the cracks now nothing to draw: you need to edit the engine – a `emissive` card and slow noise in time.
- **A particle that is not born or extinguished,** — you need to check: the emitter with one long-lived particle in place without changing. Otherwise, the tongue will flash with each particle change.
- **Spotlight flickering** layer of objects - you need to check whether the light layer can animation color.

## How do you do it

The focus is made by one scene in Blender: a ring of stones, a cauldron, logs "star", coals, ash. From this scene come the model, the atlas and the flame simulation. Procedure:

1. **The concept of a hearth in a scene** (`image_gen`, edda's cauldron on a ring)of stones against the wall, three logs in the gaps, tongues from the gaps on the wall of the boiler, soot on the belly, coals, ash, evening. I'll show the user before the model.
2. **The model of the hearth.** Loads with a transition of the bark → coal → heat along the length, a lot of coals, ash. The boiler gets soot from the bottom in the satin. The ring stones - the inside of the smoked.
3. **Engine, heat.**  `emissive` map of the mesh material and slow pulsation by noise. The coals and ends of the logs glow themselves, without particles.
4. **Flames from the same scene.** Mantaflow: boiler and stones - obstacles, fuel - the inner ends of logs. Render of languages that come out of the gaps, on the side of each gap, on black with a cauldron and stones as a mask. For each interval in the game - its permanent language, without birth and death, in its place at the log.
5. **Light.** Warm low point light under the boiler with flickering in time to the tongues, air trembling - then, in a separate step.
6. **Acceptance.** Clips 10 with 3 m and 2 m, day and midnight, slowing down ×4 next to the original. Look:
   - from where the fire grows, you can see that the wood;
   - tongues don't blink or jump;
   - firewood only burns where fire is burning;
   - boiler.

 3 and 4 – Engine and Content with Unknown. After consenting to the design – a short check of two unknowns: a permanent particle and light with animation.

## Log

**2026-11-02.** Users chose the concept 3 ("Take 3"): `city-hearth/concept-attempt-3.png`key `edda-hearth-fire` in `asset.json`. Rocks and soot - by measurement and this note, not by picture.

Both unknowns are closed by the engine code:
- **A constant particle** — `flipbook.steady` in `particles.d`. The emitter once puts `ppsValue` particles, they do not age, do not fade or move, the frame of the atlas goes on the emitter's clock. Decal mode (`ppsValue<0`) is not suitable: its buffer on GPU is updated only when reset, the frame and light on it are standing.
- **Light flickering** — light of the `color_ani`, `range_ani` and `ani_fps` field objects layer, as in the light of the original (`colorAniList`, `rangeAniScale`). Keys blend seamlessly.

A heat without new texture: `materials.json` `"emissive"` (0.1). Mask of glowing - alpha ORM (DXT5), color - albedo. `main.frag` multiply the mask by slow breathing: noise in place and time, 0,55–1, spots 20–40 cm. The code is placed in the `orm.a` G buffer below the "bit its material": `1 − 0,49·доля`. Under the heat, the albedo darkens to a fraction of the glow: the glowing coal is black, and the lamp of the fire should not paint it in an orange tree. The passage of ambient light adds a heat color along the lobe, from dim red (about 700 °C) to orange in the crack (about 1000 °C), `· доля · 0,6` with the same exposure amplification as the flame particles.

Model: 9 stones, three gaps wide ×1,7. Three stars are being sent to the star 6–7 see: bark 10–16 cm `CHAR` → 9–13 cm `GLOW` → slug-hole. On the pile coal 0,5 I'm two burnt-out pieces.  `own_hearth_glow` and `own_hearth_char` (`fire_tiles.py`) tiles – charred wood with 1,5–2,5 blocks see: long cracks along the fiber, short across.  `GLOW` has a fever in cracks, thin ash on parts of blocks.

Fire: `fire_tongue.py` - one simulation of the entire focus. Cauldron and stones - obstacles, fuel - coals and ends of logs. Each gap is filmed with its camera outside, the cauldron and stones are carved out (holdout). It turns out three atlases and one permanent language per interval.

**2026-11-02, filming r1–r6** (`ingame/fire-glow-r*`, bench `city-hearth-fire-fb.bench`):
- r1: language cards were on r 0,32 m, inside the boiler, and were not visible. Moved to r 0,48 m, in between.
- r2: flat "wings" - gas, which in the simulation leaked between the boiler and the stones. `fire_atlas.py --cone "0.07 0.42"` leaves only a cone from the frame, expanding upwards. The burning ends were hidden under the boiler, so the heat zone is extended to 0,32–0,36 m.
- r3–r5: scorching three times:
  - r3: at peak 4, the cracks went white;
  - r4: at the peak of 0,5, a beige strip came out: cracks in mm with 2 m less than a pixel, and the color gave ash under the lamp;
  - r5: at the peak of 1,5 came out pink colored stripe.

  The reason for the shader's design, not the numbers: the color of the glow was albedo, and the lamp of fire in 10–20 cm illuminated it as orange paint. With r6, the albedo darkens under the heat by a fraction of the glow (coal is black), and the color of the glow goes by temperature (`emberColour`).  `own_hearth_glow` tile: cracks redder, ash on a fifth of blocks, smolder more than half.
- r6: the ends of the logs are read with red-hot coal, the tongues stand on their logs and do not blink.

User, 2026-11-02, via r6"clips: Admitted". The following remains open: 20–25 languages do not rise on the wall of the boiler, the belly is poorly lit from the bottom, there is no air trembling.
