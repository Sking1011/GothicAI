# Fire Arrow: the parsing of the 1 circle and the design

 2026-11-18 study after user abandons 1 circle, concepts and circle 2. Not included in the game; circle 2
waiting for the user's eye.

## What's not accepted

User words on the side flight frame, 2026-11-18:

> It doesn't look very good. Let's think about how to improve. First, it has a plume and as from a normal flame. And secondly
> and the usual, as in the original, the plume. They are also separated from each other as if they were normal
> flame, below. It looks like some kind of visual bug.

## Reason

The arrow of the 1 circle is made up of three layers, each taken from another fire:

| Layer | Wherefore | Like it's in the frame |
|---|---|---|
| Glow (`OWN_BOLT_GLOW`) | original ball compressed into a comet | flight-axis |
| Tail of the tongues (`OWN_BOLT_TAIL`) | torch-tubes | standing-to-tongue image, always vertical, rising up; there are a number of candles "on the way" |
| Flames (`MFX_FIREBOLT_CAST`) | flame card lean-on 86° | raised half the height to "stand" on the emitter |

The error is not in the shift numbers, but in the design: the layers do not have a common axis and a common shape. Two tails of different nature are read
like two effects superimposed on each other. A picture of a standing tongue cannot be a trace of a flying body. Fitting
this is not treated, so the layers of the torch from the flight leave entirely.

## Real-world appearance

Numbers - estimates in order of magnitude, not measurements.

- The speed of the 10 m/s is the wind 36 km/h in the face of the flame. The rise of hot gas is about 0,5 m / s, that is
  deviation upwards near 3°: flames lie along the path, not standing. In works on flames in the transverse flow, the slope
  it grows at wind speed to the limit, the flame is pulled into a tapering cone.
- The gas ceases to glow beyond 0,1–0,2 s At 10 m/s, it is 1–2 m, and only the first third of the light is bright. Individuals
  there are no languages left behind: the flame is one, it holds on to the burning body and breaks at the end.
- Longer live only sparks (0,5–1 s, they are blown back, they fade and fall) and smoke, at night almost invisible.
- Light: At night, flying fire is most visible on a spot of light that runs on the ground and walls.

## Like they do in games

- **Head and tail are one body.** The head is the core of a flying body, the tail follows it
  ([Kodeco](https://www.kodeco.com/23120977-vfx-in-unity-getting-started?page=3)): head--- stretched out
  hemisphere flight, tail - particles from a narrow cone back, 50 per second, life 0,1–0,3 s
- **The brightest and sharpest is at the front.** The body of the effect in medium tones, the maximum brightness is taken care of for
  flash ([ VFX League rules of Legends](https://www.vfxapprentice.com/blog/10-league-of-legends-vfx-design-tips)).
- **Tail: A tape or particles that are stretched out in speed.** Separate sprites on a fast body give beads; reply
  community-ribbon ([Unreal forum](https://forums.unrealengine.com/t/particle-system-attached-to-bone-not-updating-fast-enough-trying-to-make-wingtip-contrails/67393)).
  The tape is thin at the head, rapidly expanding and narrowing towards the end; texture runs backwards, distortion grows to the old
  finish. A sweep along the path traveled, not stretching over the entire length
  ([Stride](https://doc.stride3d.net/4.1/en/Manual/particles/ribbons-and-trails.html)).
- **A tail without a ribbon can also happen:** fire with satin, which is given the speed from the body backwards, and sparks with a twist
  ([80.lv, fireball UE5](https://80.lv/articles/how-to-design-and-animate-a-fireball-vfx-in-unreal-engine-5)).
  The particle size is small at birth and death, large in the middle of life.
- **Tail short.** Long tail reads mud.

The firearm from Elden Ring, Dark Souls or Baldur's Gate 3 search did not give.

## Engine capabilities

- **Trail of the original** (`trlTexture`, `trlWidth`, `trlFadeSpeed`, `PfxBucket::tickTrail`): particle-plate
  leaves the tape in its path. One particle that travels with the emitter will give a tape along the flight of the arrow. V
  `particles.d` tape fields not removed. Narrowing along the length, running the texture and our brightness of the fire tape is not – it is
  not checked by shader, only by assembly code.
- **Pulling at speed** (`stretchMs`): yeah, they've got torch sparks.
- **Layers under one name, tail along the path, inheritance of the course** — circled 1.
- **Light:** preset of the original `FIRESMALL` rides with an arrow; no flash when hit.
- **Gap:** the tail particle left in the world hardly moves, and it is impossible to pull it out "in speed". I need it
  radiator orientation.

## Design intent

Original silhouette - bright comet, performance - real fire. One body on one axis.

1. **Head.** White-yellow core 10–12 cm with sharp front edge. The only place to be full of brightness.
2. **Body of flame.** One flame pressed by the stream to the path: begins at the head, the widest immediately behind it
   (about 18 cm), descends into a ragged point on 70–90 cm. Color from yellow to orange and dark red at the end.
   The edges run backwards. No standing tongues.
3. **Sparks.** A little, break back and to the sides, stretched out in speed, go out in half a second.
4. **Smoke.** Thin thread behind the tail or nothing: solved by the clip.
5. **Light.** A spot on the ground and walls rides with an arrow; flash when hit - the brightest moment.

The flame body method is a tape engine with narrowing, texture running and our fire brightness. Spare - particles of atlas
light-oriented along the direction of the emitter. Choice after reading the tape shader.

## Concepts

User, 2026-11-18: "We will be able to generate a concept first and then try to implement it.
Let’s try to generate several variants using" code. – Three `image_gen` concepts via Codex, one each
fresh-trend. The scene is common: night, market, wall, view strictly from the side, arrow about a meter by a third long
frame, frozen without lubrication. The colors of the scene are given by numbers from the game frame: wall `#17131d`, sky `#181833`, spot
 `#6b4f32` wall, `#fdfaec` core, flame `#e1b868`.

| Variant | Design intent |
|---|---|
| A | flame pressed by the wind: a white core, one solid flame descending into a torn spear, several sparks |
| B | twisted dart: head-to-edge, two or three ribbons of flame around the axis, a chain of coals |
| C | comet coals: a lump of fire, a short flame bursts to shreds, a long rare trail of smoldering coals |

User selection: "A with coals from C".  `.bench/magic-fire/concepts/` files (outside git, not registered in the registry).

## Done: circle 2

Flight reassembled in `scripts/content/fire/magic_fire_set.py`, layers of torch and glow-comet removed:

| Layer | The effect | Purpose |
|---|---|---|
| Head | `OWN_BOLT_HEAD` | glow of the original 25 cm in the emitter system, without its tapes and without shift 20 cm from the axis |
| Body | `MFX_FIREBOLT_CAST` | flame card 40 × 100 cm, lies along the path (tilt to 87°), sole at the head |
| root | `OWN_BOLT_ROOT` | short bright 36 × 50 cm card inside the body |
| Coal | `OWN_BOLT_EMBERS` | 110 they stay in the way, they cool from orange to dark red, and they settle |

What's revealed from the staff:

- The engine tape was not needed: the flame body is already a ready-made inclined card of the 1 circle, one, without the tongues.
- "Rays" at the head on the camera - tape-traces of the effect of the original (`trlTexture`, `trlWidth`), which is taken
  head-on; stripped `set`.
- On camera, the card retained three-quarters of the height and stood a meter pole next to the head.  `lean` added
   `along` (previously defaulted 0,75); arch 0,2.
- Smoke removed: near the camera his clubs glowed cream spots.

Video of the pair with the original `.bench/magic-fire/firebolt-round2.mp4`: sideways, on camera, then flying six times
slower.

### Launch

User on the first clip of the circle 2, 2026-11-18: At "the time of launching the arrow, the flame is at the top, although, according to the user, the flame is at the top of the arrow
and the idea is that it's already accelerated. And the body itself is above the arm... the very transition of the arrow needs to be done somehow more
smooth, so that the fire from the hand more smoothly flows into the image of the arrow itself during the flight.»

Reason: the first frame of the new emitter is not considered motion, and the card in full growth (100 cm) was standing
pole-pitch.  `lean` adds `grow` and `grow_from`: a new emitter card is born with a fraction
it grows in size and size in a given time. The arrow's body starts with 16 cm (like a light on the palm), the root with
12 both grow beyond 0,3 s while the flames lie along the path. At the same time, the emitter, taken from the old slot, is more
he does not inherit the air and the air of the former.

### Heat

User, 2026-11-18: "We can do some effects, shaders around the flying flame to make it appear
real, so that there came from it temperature, some trembling of air ... from the fiery arrow much to expect
it should, but some small effect can be added. Later, when we make a fireball or a storm, there we go,
of course, you'll need something more beautiful.»

Mare engine (`haze`, as above the fires) in two layers, without engine edits:

| Layer | The effect | Purpose |
|---|---|---|
| The flames are hot | `OWN_BOLT_HEAT` | spot 60 cm flies with arrow, shift 4 |
| Track | `OWN_BOLT_WAKE` | remains on track, 0,4 s (about 4 m), expands by half, shift 7 |

Shift 9 at the flame tore the head of the arrow: the hare shifts and the flame below, so the head it is weak.
At night on a dark wall, the marevo is almost not read, in the day you can see the walls behind the arrow on the stones. clip —
`.bench/magic-fire/firebolt-haze.mp4`: A night without a marsh and with it, day, day eight times slower. It's also taken off
day-time-take. For the ball and storm need a flash of light, a ring of haze from the explosion and a glow around
kernel - work in the engine, not done.

### Hitting

User on the haze and the next step, 2026-11-18: "Yes, it turned out well. Let's get to the hit."

What's it that turns out:

- The impact of hitting is one splash, not a fire that is held on the target: the effect without the ejection keys,
  when not in a cycle, the engine releases `ppsValue` particles simultaneously.  1 "lap record play holds effect until goal
  burning" was wrong.
- After the impact, the game leaves the arrow effect to live, and its constant card of flame stood against the wall with a pillar
  half-second. Engine: a constant flame of the emitter that was in the cycle and (stopped arrow hit),
  blow out.
- The light of the hit at the effect of the original is already there (preset `FIRESMALL`): the spot on the wall lasts for about a second.

Layers of hit (all splashing):

| Layer | The effect | Purpose |
|---|---|---|
| Outbreak | `OWN_BOLT_HIT_FLASH` | 6 glow of the original on 55 cm on 0,18 s |
| Spraying fire | `MFX_FIREBOLT_COLLIDE` | 45 swelling and scattering in the air for 0,3  |
| Sparks | `OWN_BOLT_HIT_SPARKS` | 50 spark by arc, 0,8 s |
| Smoke | `OWN_BOLT_HIT_PUFF` | 3 club, satin once |
| Heat | `OWN_BOLT_HIT_HEAT` | 3 marsh spot 55 cm on 0,4 s |

Stand - `scripts/bench/magic-firebolt-hit.bench`: Coragon Tavern wall, no guards, camera behind the flight line.
The bound target (`pin`) does not catch the arrow, so the hit in the creature in the test environment is not removed. clip —
`.bench/magic-fire/firebolt-hit.mp4`: the original and ours, then ours six times slower.

The user took the wall hit, 2026-11-18: "Yes, it looks good. Cool. What about getting in
human?»

**In a man.** Stand - `scripts/bench/magic-firebolt-man.bench`: peasant frozen in place of hero, hero
flies off at 1,7 m and shoots, side view. `put` and `put-at` in the tavern puts a man on the roof, tethering `pin`
no arrow. clip — `.bench/magic-fire/firebolt-hit-man.mp4`. There are two different effects in the frame:

- the burst of hitting is ours, the same as the wall: a flash at the hip, the tongues and sparks fly and fall at the feet;
- fire on the body (hands, legs, head, holds for seconds) – the effect of the original `VOB_MAGICBURN` with its daughters
  effects common to fire spells. It is not reworked: it is the next step in the order of work ("fire on the body").

Not done: fire on the body, trace of soot on the wall, night double hit, price. The flash is pale on light
wall and body. The user did not see the person.

### Not done in a circle 2

- The slope is considered only horizontally: an arrow, launched steeply up or down, carries the flame horizontally.
- Price Ryzen, light arrow (preset of the original); day taken with one take on the side.
- The type of start after editing and marevous user did not watch.

## Acceptance

- Flight clip sideways and on camera next to the original, night and day; user-eye.
- On the side of the stop frame, the entire glow lies in one band: the height of the band is no more than 1,3 of the width of the flame body.
- Tail without beads at 30 and 60 frames per second.
- The shooting is removed separately, on the spot without guards.

## Not checked

- Numbers of the section "in life" - estimates.
- The tape's shader is unread.
- The exact contribution of each layer to the shift in the frame is not measured: the layers are removed entirely.
