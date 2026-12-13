# Fire on the Body: Research and Design

 2026-11-18 Study, Concepts and Circle 1. Not included in the game;  1 circle awaits the user's eye.

User on the video of an arrow hitting a "person: We can make a recerch, as now in games do fire
human. It looks normal, but it seems to be pretty old.»

## What now

Body fire – the effect of the original `VOB_MAGICBURN`, common to arrows, balls, storms, pyrokinesis and fire rain
([census](census.md)). This is a chain of seven identical `MFX_MAGICFIRE_HUMANBURN` emitters on bones: the root,
shoulders, hands, feet, plus smoke `MFX_MAGICFIRE_HUMANSMOKE`. Each one gives a 10 of particles per second of the picture `HUMANBURN.TGA`
10 they grow five times in half a second. Light: Stops `FIRESMALL` at the Root.

Why it looks outdated:

- seven separate torches on the joints, between them the body does not burn;
- the flame has no connection to the surface: it hangs at the bone point, rather than rising through clothing;
- no stages: the fire is turned on all at once and also switched off;
- the body does not change under fire: it does not darken, does not smolder;
- there is almost no smoke, no heat and no coals.

## Like they do in games

Primary analysis of Red Dead Redemption 2, Baldur's Gate 3, Elden Ring and God of War searched for. Below are the receptions
from parsing and tools, by family.

| Reception | How it works | Strengths and weaknesses |
|---|---|---|
| Particles on bones | joint-radiator (Gothic, 2002) | cheaply; it is read with torches on the joints, in motion it breaks into tangles ([complaint](https://devforum.roblox.com/t/help-with-fire-effects-and-movement/380607)) |
| Particles from the surface of the body | languages are born at random points in an animated character grid | the flame repeats the silhouette and posture; you need a density and mask of zones, otherwise a flat "coat" |
| Shell | replica of a body grid, bloated to normal, with a shader of fire (Divinity: Original Sin 2, [analysis](https://engineered.at/articles/the-divine-fire)); option - ready-made grids of flame with baked animation on top of the body ([tool UE](https://forums.unrealengine.com/t/yung-jie-huang-character-fire-vfx-tool/2693106)) | the fire does not slide or redraw; near and at an acute angle, polygons are visible, suitable for a camera from above |
| Simulation of gas | the field of fire is considered in the frame ([Ignitement](https://unity.com/blog/real-time-fluid-simulation-fire-vfx-ignitement-breakdown)) | lively; dear, we're too busy |

What's on top of any reception:

- **stage**: input, loop, output (Divinity has three phases of effect);
- **charring**: mask on body material darkens from the impact site, the edge of the mask smolder
  ([shader-scanning](https://deepspacebanana.github.io/blog/shader/art/unreal%20engine/Flowmapped-Burn-Shader));
- **smoke, coals, marsh** separate layers, fire into smoke and ash at the end;
- **light**: the flame illuminates the character and the ground and flickers - without it, the fire looks like a sticker.

## Real-world appearance

Estimates in order of magnitude, not measurements; the source with numbers about burning clothes in motion search did not give.

- The flame rises upwards over the clothes and merges over the shoulders and head into one torch: the body works like a fire
  wick. There are no separate lights on the hands and feet.
- The height of the flame above the burning place 20–60 cm, above the shoulders - up to a meter.
- The fire is thundering back, the fire is growing; the running man inflates it.
- The smoke is dark, soot, goes up the pole.
- Fabric darkens and smolders at edges after flames have gone.

## Engine capabilities

- Bone emitters - as they are now.
- The birth of particles on an animated creature grid (`Effect::bindAttaches` → `pfx.setMesh(meshEmitter, pose,
  skin)`, `shpType MESH`). For our effects, untested.
- Our Fire: Atlas of Languages, Brightness, Inclination and Demolition of Flame by Motion (`lean`, `inherit`), Coal, Haze, Smoke,
  flashing.
- No: masks of burning on the material of the body of creatures, propagation from the point of impact, stages of effect.

## Design intent

The body burns like a wick: fire goes on the surface, not hanging on the joints.

1. **Flames from the surface.** Languages are born on the grid of the body: little on the legs, more on the torso and hands, merge over the
   shoulders in one torch height 60–90 cm. Our atlas and brightness. On the run, the flames blow back.
2. **Smoke, coals, heat.** Dark column of smoke overhead, rare coals, haze over the torch.
3. **Light.** The fire is burning and the earth is burning.
4. **Stages.** Flash at the site of impact, for half a second, the fire disperses throughout the body, holds, at the end falls to
   smoldering.
5. **Coaling.** Clothing and skin darken from the site of impact, the edge smoldering. The Biggest Work in the Engine: Material
   creature.

Order: 1–3 steps (content and small engine edits), then 4, 5 step - a separate solution together with the balls.

## Concepts

User, 2026-11-18: "Let's first generate the images, the concepts we're going to aim for. Choose from
three" `image_gen` concepts via Codex, Arrow Scene (Night,
market,)full-length man without wounds:

| Variant | Design intent |
|---|---|
| A | wick: flames crawl on clothes and converge into a torch over the shoulders, dark smoke, coals |
| B | smoldering: clothes blacken from the chest, low tongues on the smoldering edge, sparks and thick smoke |
| C | magic spiral: ribbons of fire wrap around the body and converge in a pole above the head |

User selection: "A, wick".  `.bench/magic-fire/concepts/body-*.png` files (outside git, not registered in the registry).

## Done: circle 1

`body_fire()` in `scripts/content/fire/magic_fire_set.py`. The effect of the original `MFX_MAGICFIRE_HUMANBURN` (seven
^ Bone Radiators) replaced by name:

| Layer | The effect | Purpose |
|---|---|---|
| Short languages | `MFX_MAGICFIRE_HUMANBURN` | born on the grid of the body, 24 × 40 cm, 30 per second per emitter |
| High languages | `OWN_BODY_TALL` | also on the grid, 34 × 60 cm, rise higher and converge over the shoulders |
| Smoke, coals, heat | `OWN_BODY_SMOKE`, `OWN_BODY_EMBERS`, `OWN_BODY_HEAT` | a seventh portion for each of the seven bones |

Stages are given by the ejection keys: the fire disperses in half a second, holds and falls for the last 0,7 s; everything
4,3 s, as in the original. The game triggers the effect once, not in a cycle: without the keys, it gave one burst.

Engine:

- its effect with the shape of `MESH` gets a net and skin of the body, as the effects of playing with a node `=`;
- the grid point at its effect is taken by the world: the emitter sits on the bones, and the turn of the bone scattered tongues
  room;
- the constant flame of the emitter, which has left the cycle, lives as long as its ejection keys last the arrow (has an arrow
  no keys, it goes out on impact, as before).

 `.bench/magic-fire/body-fire.mp4`: The original and ours, then ours three times slower; tavern
standing, back-to-side view.

### The man running (2026-11-18)

 `scripts/bench/magic-firebolt-run.bench` scenario: A peasant stands in 2,5 m in front of a hero on a large farm field, after which he is a farmer
the camera runs away, the camera follows him until the end of the fire.

On the first take, the flame lagged behind the body: the tongues were carried behind the bone on the 0,5–0,6 of its path (`inherit`), and when running
5 A chain of individual lights hung behind his back, and his chest remained bare. Now short tongues take 0,92 pathway,
high 0,85: Fire is held on the body, old (upper) particles lag behind more and the flame slightly blows back.
The sprites are still vertical, there is no tilt of the picture against the movement. The user has not yet seen the edit.

### Not done or decided in the circle 1

- Torch one card over the shoulders did not work: the effect put in place of the smoke of the original
  (`MFX_MAGICFIRE_HUMANSMOKE`, one emitter on the root), quenched in doubles in less than a second, the cause is not found.
  The smoke of the original is left as is, the torch is assembled from high tongues.
- Tongues are collected at the hands, feet, shoulders and head, on the back of them are few (the reason is found in the circle 2: depth, see below).
- Light – stops the original at the root; no charring.
- Man runs, beast, night, price with a few burning - not removed.

## Circle 2 (2026-11-18)

User after clip with running: "Let's finish it". What was found and what was done:

- **The fire was just a rim along the contour.** In the 1 circle, it seemed there were few languages on the back. By measuring points are born
  symmetrically; A sprit born on the surface is half-stuck inside the body and has not been tested
  the depths, so that only the languages behind the silhouette were visible. Now the sprit of its effect, born on the grid, is drawn
   10 cm closer to the camera: fire covers the chest and back on either side.
- **The wind blew all the tongues to one side.** The winds of the tongues were like a torch (0,5); now 0,1 is short
  and 0,2 high.
- **Hand and foot scatter.** Tongues are carried behind the body (the skin root bone when it is) rather than behind the bone
  radiator.
- **Areas of the triangles of the body** they were in the coordinates of the bones, the fire was drawn to the joints; now they're measuring
  once-in-a-time. At the same time, the indexes of the vertices of the second and next parts of the grid were corrected.
- **Light.** The game light burning — a point radius 1 m on the belt, the ground almost does not reach. To its effect at the root
  (`MFX_MAGICFIRE_HUMANSMOKE`, original smoke saved) given its light: 4,5 m, warm, range keys by stages
  the fire is flashing, played once and ends with zero - the light goes out with the flame.

Scenarios: `scripts/bench/magic-firebolt-run.bench` (run), `magic-firebolt-stand.bench` (stand, back and side view).
Filmed day and night on a large farm. The user watched three clips running at (night, running during the day, standing) and accepted: I "accept, then continue." (2026-11-18).

Not done: the tilt of the language itself against the movement; charring; beast; price-per-flight;
the hero on the render skeleton is not removed (he has his own skin, the same path according to the code, the eye is not checked).

## Acceptance

- Clip next to the original: man standing, man running, beast; night; user-eye.
- On the stop frame on the side, the flame closes the torso and converges over the shoulders, there are no individual lights on the hands and feet.
- Price for Ryzen with five burning in the frame.

## Not checked

- The birth of particles on the grid of the body for its effects and its price.
- How many seconds does the game keep burning and what does it take off.
- How the effect falls on animals and skeletons.
- The games are not primary sources.
