# Smoke from a simulation

 16.11.2026 user comment on "fire smoke: Smoke now from fire looks as if outdated". Solution: "Yes, download, let's make modern smoke". Smoke is done in the same way as flames: the club plays simulation footage rather than stretching one picture.

**Status on 16.11.2026.** When asked "Is this smoke good?" on the video of the fire, the user replied: "Yes, roll out.". The simulation footage translated smoke of a fire, soot of a wall torch and smoke of two port huts; atlases are presented in the general part `smoke-1`. All this is included in the game’s working content with the `working-24` set by the user’s word "Yes, turn on" (16.11.2026); shooting by a set of the same composition `smoke-view-2`. The smoke of the hut is removed from the same pair and sent to the user.

## Goal

Smoke is read by a stream that swirls, spreads and thins, and not by a chain of identical balls. It is illuminated by the sun, the sky and the fire beneath it. One way to fire, torch, braziers and pipes.

## Reference

- The smoke of dry wood is thin: the flame has almost no fire, it appears above the tips of tongues.
- The jet first goes quickly and narrowly, through a meter and a half slows down, expands and breaks down into strands.
- In the daytime, it is gray-blue against the sky, in the light - light gray. At night, only the lower lights are visible, illuminated by fire.

## What the engine can (do by code)

- **Particle frames** — `flipbook`  `particles.d`: Atlas `cols × rows`, each particle starts with its own frame and mixes adjacent ones (`particlecontent.h`, `pfx.vert`). It works for smoke (`BLEND`), not just flames.
- **Light** — straight and scattered as near the surface, plus the light of the near lamps per particle (`main.frag`, `mainForward`: `pointLight`).
- **Soft crossing** surfaces - `softParticle()` in `main.frag`. Whether it's on for smoke, not checked by personnel.
- **Movement** — vortex field and braking (`curl`, `drag`).
- **What's not:** club-shaped. The particle is illuminated entirely by one value, the volume gives only light baked into the frames of the (set top). The shadow of the club is not on itself or on earth.

## Approach

- **Footage** —  Unity Labs (CC0), WispySmoke01, 02, 03 and 03b:  8 × 8 atlases of 128 px, 64 frame of one club that turns and untangles. Archives - in storage, `wall-torch/smoke/unity-labs/`.
- **Atlas of the game** — `scripts/content/fire/smoke_atlas.py`: same atlas in DXT5, gray multipliers and opacity. For the fire taken the thinnest, WispySmoke03b, opacity × 1,5 (`wall-torch/smoke/ready/wispy03b.dds`); dense WispySmoke01 assembled in reserve for pipes.
- **The fire effect** (`campfire_set.py`): 4 particles per second, life 6 s, size 45 cm → × 4,5, 9 frames per second, start 1,1 m / s with braking, vortices. In the game, material `OWN_SMOKE_WISPY.TGA`.

## Unrolling (16.11.2026)

The texture belongs to one part of the set, and the smoke is common, so the atlases lie in their part: `scripts/content/fire/smoke_set.py --set smoke-1` puts `OWN_SMOKE_WISPY.TGA` (WispySmoke03b) and `OWN_SMOKE_DENSE.TGA` (WispySmoke01).

| What | atlas | How the accepted species is preserved |
|---|---|---|
| Smoke of a fire (`campfire-5`) | thin | sampled |
| Torch soak (`torch-model-12`) | thin, 10 frames/s | the former sprit was white, atlas gray 0,53: color 26 → 49, alpha 70 → 87 by medium alpha (0,118 against 0,095) |
| Smoke from the port hut (`motion-7`) | dense, 6 frames/s | gray atlas 0,41: colour 75 → 183; alpha 104 → 55 |

- **Smoke hut** adopted by 1.11 user as a veil ([port-note](../harbour-motion/README.md)). On the average alpha came out 70, but on the frames the pole was read darker than accepted: the club carries its chiaroscuro. With 55, the density on the frames is close to the previous, strands are visible in the smoke.
- **Port layer** it has not changed: `motion-7` carries a layer `motion-5`. `harbour_motion.py layer` without a set of earth shifts one mesh to 34 cm, so the layer file is taken from `motion-5`.
- **Torch soak** the temple is barely visible before and after; no pairing.
- **Not affected:** original `FIRE_SMOKE` smoke in the roasters, in the woods and at the lights under the lamps (near 120 places of the main world) - it will go away with their fire.

## Second round of fire smoke (16.11.2026)

User after switching on: "Smoke still looks very creepy". Analysis of the night frame: smoke glowed pale cotton balls in the dark sky; the clubs were separated, with sharp edges (4 particles per second, alpha 150); there was a gap between the flame and the smoke.

Fire effect correction (`campfire-8`, atlas former): gray 128–150 instead of white (fire light no longer makes smoke pale) alpha 46 → 0, 11 particle-size 70 cm → × 3,4, start inside the top of the flame. On the footage - a solid soft stream, dull at night. Video of the pair "former | new" sent to the user.

The user's response to the "clip: It feels like there are two smokes now. At the same time, the new normal and the old shitty". The second smoke is braziers in 4 and 6 m from the fire: they had smoke of the first circle (3 white particles per second, alpha 110), and above the fire it was read in cotton balls. The smoke of the brazier is converted to the same view in a third of the size (`brazier-4`); there are no lumps on the `smoke-view-4` set frames. Both are not included in the game: in the working content `working-27`, fire smoke and roasted former. The torch digging, the smoke streaming of the hearths and the smoke of the huts did not change.

**The smoke of the original under the fire (16.11.2026).** After editing the roast, the user circled a column of lumps directly above the fire. It was the `FIRE_SMOKE` of the original: it remained under the 42 bonfire from the first set ([campfire](../campfire/README.md)). So the first clip of the "former | new" that received the answer "Yes, roll" showed new smoke over the original video.  `campfire-9` 's original smoke cleared; in the `smoke-view-5` set frames, only a new jet remains above the fire, during the day it is barely visible. Included in the working content by the `working-28` set by the user's word "Yes, turn on" (17.11.2026) along with the smoke is fried.

## Acceptance

The video of the couple "former | new" at night and day, by the eye of the user. See: the whole stream or balls; is it too dense at night; day-light.

## Next steps

- Light in the shape of the club (light maps from six sides) - engine editing, a separate step if the flat light will be noticeable.
