# Liquid in dishes: a study

2026-11-01. Boilers, tripod pot, pan set `city-hearth`. According "to the rule new – first" research and the user’s "words we need to make it close to reality".

## 1. Real-world appearance

**What's in the dishes.** The cauldron at the hearth in the late Middle Ages is primarily soup (pottage): a liquid soup of cabbage, turnips, leeks and cereals, sometimes on meat or fish broth. She's languishing all day, and she's being reported on season ([Pottage](https://en.wikipedia.org/wiki/Pottage), [History Dollop](https://historydollop.com/2017/01/27/two-peasanty-pottages/), [Eats History](https://eatshistory.com/how-to-eat-like-a-medieval-peasant/)). Clean water in the boiler happens, but less often: it is water for washing or for cooking while it is warmed.

**Clean water in an iron boiler** (variant hearth-19b):
- water absorption at 30 cm depth is negligible, so you can see the bottom - rusty, in the sediment;
- fresnel reflection at n = 1,333: top about 2 %, when viewed under 60° about 6 %, under 80° about 36 % ([Ocean Optics](https://oceanopticsbook.info/view/surfaces/the-level-sea-surface/pdf), [pypolar](https://pypolar.readthedocs.io/en/stable/07-Fresnel-Reflection.html); I have calculated the values for 60° and 80° using the formula);
- from the height of the eye, the surface reflects mainly the inner wall and sky. The sun or the sky is the light of the sky, and the water is not the light of the sky.

**Soup:**
- cloudy, opaque already on 3–5 cm: brown-green, meat - gray-brown;
- near the wall, where the layer is thinner, lighter;
- on the surface of a greasy film with glare, floating pieces of cabbage and leach, at the edge of the foam and scale;
- on fire barely boils: rare bubbles burst near the wall, above the boiler of steam.

**Pan:** thin layer of fat, dark and shiny, it has food.

## 2. Like they do in games

I did not find a "ready-made recipe for a soup" boiler from large studios: there are no GDC-sorts of kitchenware Skyrim, The Witcher or Red Dead. The practice consists of four techniques:

1. **Flat disc with shiny material and running map of normals.** This is the most frequent path for soup and stew: opaque surface, low roughness, slow animated normal. It is even cheaper to pick up the disc by the dish profile and change its scale when the level changes ([forum Unreal](https://forums.unrealengine.com/t/how-can-i-make-a-shader-to-fill-a-bottle/491462)). Disadvantage: no transparency, the water is dyed.
2. **Transparent surface: refraction by copy of the frame, absorption by depth, reflection.** Under the surface is taken already drawn scene with a shift in the normal ([Froyok, refraction](https://www.froyok.fr/blog/2024-12-refraction)). The color thickens with the thickness of the layer: so made "soup shader" ramen - deeper darker, at the edge and the ingredients lighter and more transparent ([Automaton](https://automaton-media.com/en/news/20220711-13942/)).  Half-Life: Alyx bottles are made the same way: the inner wall plus the surface with noise and spring swaying, refraction in the screen space ([80.lv](https://80.lv/articles/simulating-liquids-in-a-bottle-with-a-shader/)).
3. **Volume ray-march** (Liquid Volume in Unity, [Fab](https://fab.com/listings/b85cbb11-177e-43b5-8b35-90eca4f23a6c)). Need for flasks and bottles where the liquid is visible from the side. You can only see it from above in the boiler, so it's superfluous.
4. **Boiling** — non-simulation. This is normal with a flipbook or noise on the surface, particles of bubbles and pairs sprites ([forum Unreal](https://forums.unrealengine.com/t/boiling-water-effect/49209), [80.lv, Houdini](https://80.lv/articles/creating-boiling-potion-fx-in-houdini/) - there is a simulation only for offline). In real time, the flipbook of liquids is baked in advance.

**Pitfalls:**
- level, given by the plane, in the tapering dishes climbs out behind the wall. We have a disc in every model, so we don’t have to worry about it;
- the refraction in the screen space loses what is not in the frame. In a shallow boiler, the bottom is all in the frame, so it is not scary either;
- the more the surface is "visible by itself", the sooner the fake shader falls apart, and then an honest grid is better ([realtimevfx](https://realtimevfx.com/t/have-anyone-seen-any-fake-interactive-water-surface/974)).

## 3. Our engine's capabilities

Water dishes go by way of 2: `mainWater` → `waterShading` in `shader/materials/main.frag` plus a separate passageway `shader/water/water_reflection.frag`. This is beneficial: the passage is already there, and a pixel of water in the boiler costs a penny.

| What | Like now | The difference from life |
|---|---|---|
| Refraction | normal-shift | fit |
| Refractive index | `IorWater = 1/1.52` (`shader/common.glsl:14`) — glass |  1,333: Fresnel on top of 4,3 % instead of 2 %, the reflections on all the water of the world are stronger than in life |
| Absorption | `waterTransmittance`: scale of 50 m | the water is clear to the bottom in the boiler, as in life |
| Turbidity |  `turbidity`: The constant proportion of albedo | in life, turbidity grows with the thickness of the layer (Buger-Lambert): the wall is transparent, in the middle tightly. The thickness in the shader is already there (`back.a`) |
| Reflection | sky and SSR × Fresnel | in the boiler, SSR reflects the wall |
| Sunshine | `sunBloom` it is considered, but does not fall into color (`water_reflection.frag:175`) | there is no glare in the boiler or in the sea. In life, it is the glare that says, "It is water." |
| Rifle | gerstner waves, amplitude not less than 10 cm (`waveAmplitude`), frequency of the sea | for a 60 boiler see it is either a fixed plate or waves larger than the boiler. We need ripples of scale |
| Boiling and steam | no. Bubbles from the original effect hang over water | the steam can be made as port M smoke5 (its own sprite, emitter), bubbles - normal and small particles at the surface |
| Floating | no | A few of your troubles in the boiler budget |

## 4. What do I suggest

The water of the boiler is made like the water of the sea: transparent, and in the boiler it is almost not visible. In life, the boiler at the hearth is more often full of soup, and the sign of liquid is glare and ripples. From here, order, from cheap to expensive.

**And. Engine common to all water** (shaders are my job):
1. `IorWater` 1,333 instead 1,52. Changes the sea and rivers: the reflection from above will be twice as weak as in life. This is a notable edit of the world, so first the footage of the sea before and after.
2. Sun's glare in reflection: add `sunBloom(refl) * sunColor` to the sky. Also on all the water.

**B. The dishes, the stuff:**
3. Thickness in layer thickness: `1 - exp(-толщина / длина_мутности)` instead of constant fraction. In `materials.json`, the length is set in centimeters: water has a meter and more, soup 3–5 cm.
4. Rifles of scale dishes for `turbidity > 0` or on a separate field: fine noise 2–5 cm, slow, without shifting the tops.
5. Soup by design, not the color of the original: brown-green albedo, greasy highlights (roughness), 5–10 floating pieces of cabbage and scavenging with their own meds. The fire is a fire, and the (fire is a fire5) and rare bubbles near the wall normal. The original bubbles hanging over the water, remove.
6. Pan - dark fat: opaque shiny material, no water passage.

**What the user decides:** what's in every dish. Options: soup in the boiler on fire and clean water in cold; or sip. Boiling in the original there (bubbles on the boiler), there is no fire under the boiler at the house.

## 5. Acceptance

- **Movement - by clip, not by stop frame:** 3–5 seconds of boiler at home and boiler on fire. Rifts, steam and glare are visible only in motion.
- **Footage** the sun and the sun are in the shade, from the height of the eye (about 45°) and from the side (about the sun 75°). Expected: from above you can see the bottom or soup, from the side the reflection of the wall and the sky is stronger; sunshine.
- **Sea and river** before and after 1–2 points from the same cameras: the water of the world did not darken and did "not become plastic".
- **Cost:** time of passage of water and frame on the flyby of Khorinis before and after, the difference is not more than 0,2 ms.
- **Reviewer R3** blindly paired "original | is" ours and the user’s question: "It looks like a real boiler?".

## 6. Outcome 2026-11-01

User solution: "Soup, cold - water". Done:
- `IorWater` 1,333: the sea is darker by 3–4 % (measured at the bottom left of the lighthouse frame, `water-look.bench`).
- The glare of the sun - a petal GGX with a shadow. The first version of `sunBloom` gave a fraction of Fresnel from `sunColor`, five times weaker than the white wall, and the glare was not visible.  0,1 's roughness produced a mirror no camera could catch. According to Cox and Manck by the sea 0,45, by the dishes 0,25. The glare is seen in the boiler against the sun (`hearth-20c-sweep`, turn 22,5°) and the path to the sea under the sun (`sea-1930-270`).
- Thickness in layer thickness (`turbidity_depth`), ripples of dishes, soup with pieces (`hearth-20`).
- The turbidity in the sun was π times brighter than its neighbors: without the Lambert multiplier.

Open:
- **There is no fire under the boilers in the original.** The fire under the boiler - mob without flame.  `CAULDRON_BUBBLES.PFX` bubbles are only found in Edda's boiler. Three boilers stand without a fire, one next to a stain of burns. Fire burns next to four tripods of seven. The boiler is replaced by the name of the visual, so the contents are one for all boilers. Question to the user - below, in the session response.
- Original bubbles over Edda's soup hang in the air; there is no fire in the fire, and there is no (fire in the fire5 in `main`).
- The camera test benchs look at the hero, so the glare on the sea is removed only where in the direction of the sun - water.

## 7. Steam over the soup and Edda's fire

User's decision: "Soup, fire Edde". In all pots of soup, under Edda's cauldron, over the dishes on fire of steams.

**Steam in life:**
- we see not the steam itself, but a fog of droplets condensed in the cold air a few centimeters above the surface;
- white and translucent, best seen in the shadows and on a dark background, in the bright sun almost not visible;
- above the boiling brew rises to 0,3–0,5 m / s, in tatters, and disperses beyond 0,3–1 m.

It is not the smoke of the hearth: it is gray-brown, thick and rises higher.

**How do you do it:** his PFX base `LIGHTSMOKE` smoke-prescription M5: white, alpha three times below smoke, particle lives near 2 s, ring of emission by size of dishes. The emitters are a `vobs.d` layer over the Edda boiler and over the pots of four tripods that have a burning nearby `FIRE_HOT`.

Edda fire - like the fried port: `FIRE_HOT` and `COALGLOW` on the fire, warm spot light.

The `CAULDRON_BUBBLES` (ID 21092) bubble layer cannot be removed: it is a `zCPFXController` with a stored state. You can’t replace their texture either: `BUBBLE.TGA` is common with effect `BUBBLES`. With fire boils, so the bubbles remain. You can only remove them by editing the engine.

**Acceptance:** video of 3–5 from Edda's boiler and tripods by the lighthouse. Steam in tatters rises and melts, in the shade it is visible, in the sun almost no, the smoke of the hearth does not cover.
