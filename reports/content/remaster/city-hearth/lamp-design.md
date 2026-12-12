#  `FIREPLACE_NW_LAMP_01` Street Lantern: Design and Research

Wave 3 set "Kitchen and hearth". User, 2026-11-02: "Lighting, then furniture".

## Design card

**Role of the role.** Mob of Fire (`oCMobFire`), 43 copies: Main Street of the Lower City and all streets of the upper quarter. During the day - a dark pole on the pavement, at night - a warm spot of light once in 15–25 m. The lantern says, It's fine, the city is watching the streets. This is the most well-groomed item of the set ([plan-sheet](intent.md), "Voltages").

**Place.**  `#665D37` cobbles in moss, half-timbered and hewn stone. The player passes the lantern in 1–3 m, the head of the lantern at eye level. At night you can see a dozen lights on the street right away.

**Measurement of the original mix (see para; beginning of coordinates - ground level).**

| Part part | Height | Size | Note |
|---|---|---|---|
| basement | −125…−90 | hexagon 40 × 35 | for the slopes, not visible |
| pole | −90…127 | hexagon 15 × 13 | same from head to head |
| bottom | 127…137 | square 23 × 23 | step-base |
| lamp | 137…182 | trapezoid: 23 at the bottom → 35 at the top | 4 elbow-line |
| cornice | 182…187 | square 35 × 35 | |
| cap | 187…197 | pyramid | moss and dust on the lid |
| fire `BIP01 FIRE` | 161 | | midlight |

96 triangles, textures `OBJ_CITY_STREETLAMP_01`, `_02`.  `ZS_POS0_DIST` knot on 98 cm in 1 m in front of the pole: here NPC lights the flashlight.

**Original fire** — tree `FIRETREE_LAMP.ZEN`:
- flat animated `FIRE_COMPLETE_A0` flame sprit (decal) in the middle of the flashlight;
- point light on 85 cm below: radius 5,5 m, `#FF7742`, changing three keys once per second.

**Save:**
- silhouette: a thin dark pillar, a trapezoid lamp, expanding upwards, a pyramidal cover;
- forged pattern of wine on all four faces - the main detail. It remains a thin lace: through it you can see the fire and the street;
- almost black iron, warm fire is the only bright;
- height: head at eye level, 1,3–2,0 m.

**Improve:**
- and the sleeve of the sleeve, and the belts, hexagon with chamfer, step base;
- lantern frame - forged corners in volume, pattern - thin cutout (alpha mask) in a volumetric frame, not on the plane;
- lid - sheet iron with a curved edge and top, smoker;
- fire is a living flame, not a sprite: see "Fire" below.

**Origins.** town-smith. The pillar is cast or wrought, the lantern is scraped from the strip and the rod, the pattern of the buckwheat is forged and glued to the frame from the inside. The lamp is cleaned and refueled every night. There are no rusty streams, only dark scallop and soot under the lid.

**What to avoid:**
- victorian gas lamp: tall thin pillar, glass cap, white light;
- rusty-fantasy lantern in the web;
- "ferro-powder";
- the pattern is larger and coarser than the original, solid glass without a pattern;
- bright white or yellow light half a quarter.

## Like it's in life

-  XVI–XVIII centuries street lamps – an iron frame with a candle or oil lamp inside. A broken horn, later made of glass; the horn does not beat and gives a soft warm light ([Lantern](https://en.wikipedia.org/wiki/Lantern); [lamp-horn](https://susanhollowayscott.com/blog/2019/8/3/everyday-history-18thc-tin-lanterns-with-horn-windows)). In Paris, lanterns at intersections with 1594 years, in London - on a cord above the street through 20 yards ([Street light](https://en.wikipedia.org/wiki/Street_light)).
- Flame of a candle or wick - 2–4 cm, almost does not waver behind the walls. Light around one candle: bright spot 2–4 m on the pavement, further dark. The shadow of the earth and the shadow of the earth.
- Above the flame soot: under the lid of the lamp a black spot.

## Like they do in games

- Flame - a card or a small mesh with a flipbook, next to a point light that flickers in the beat of flame.
- The patterned shadow of the grid is given not by shadows of point light, but by a mask of light - "cookie", "gobo": a cubic map with alpha in point light. Shadows from spotlight are expensive, and cookie is almost free ([Unity: cookies](https://docs.unity3d.com/Manual/Cookies-introduction.html)).
- Glass or horn – radiating material that lights faintly from the inside so that the lantern can be read from afar.

## Our engine's capabilities

Coded, 2026-11-02:
- **Alpha cutout** —  glTF `alphaMode MASK` loads as alpha test (`gltfmesh.cpp`).
- **Transparent glass** —  `BLEND` in its mixtures is allowed only water.
- **Shadows of spotlight** — with `-vsm` or ray tracing only. By default, both are turned off, so the pattern on the pavement itself will not lie down.
- **Masks of light (cookie)** — no. This is a new edit of the engine: a dot light mask from 6 faces or a procedural.
- **My flame** — is from the hearth: flipbook `"steady"` (language stands still), flickering light `color_ani`/`range_ani`, glow of interfering `"emissive"`.

## Fire: three options

1. **Candle in open pattern** (as in the original, without glass: you)can see the flame of the candle 3–4 cm and floated garlic. Light passes through the pattern. Without a mask of light, there is no shadow of pattern.
2. **Horn-ends behind the pattern.** You can't see the flames, the whole face glows: a warm matte glow behind a black lace. From afar, the lantern reads brightest. In the daytime, the honey-brown windows are new, the original does not have them.
3. **Candle in pattern plus mask of light** —  1 variant, and on the pavement and walls lies the lace shadow of the lantern. I need to edit the engine (cookie).

My opinion is the third option: the pattern of the original remains the main detail day and night, and the shadow of lace on the pavement makes the lantern a real one. Mask of light - a short separate edit of the engine after the model; the lights are still working as an option 1.

## Acceptance

Clips on 10 s, noon and midnight, 3 m and 1 m, next to the original. Look:
- pattern is read in thin lace, silhouette and height as the original;
- the flames stand still and shimmer;
- light is warm, spot 2–4 m, not half a quarter;
- for 3 variant - shadow pattern on the pavement.

## Log

**2026-11-02.** The user chose 3: "Candle and shadow of lace". Concept `city-hearth/concept-attempt-5.png`, key `lamp-concept` in `asset.json`.

- **Model** — `blender/lamp.py`, 786 triangles, exactly as the original. Lace - a separate mesh with a neckline of alpha (`alphaMode MASK`), to the baked model is glued to the baked model `hearth_set.py pack`. Tile pattern - `lamp_tiles.py`: stem, two large C curls on the half of the face, S curls at the edge, curls at the corners, leaves.
  - r1:  6 mm band on 4,5 m was less than a pixel, the pattern crumbled into strokes. The strip became 9 mm, stem and binding 12 mm;  61 % of facet.
- **Fire** —  `vobtrees.d/FIRETREE_LAMP.json` tree (engine: [kaifaty/GothicAI#770](https://github.com/kaifaty/GothicAI/pull/770)): the constant flame of the `OWN_LAMP_CANDLE` (`candle_flame.py`), halo `OWN_LAMP_GLOW` and flickering light with radius 650 cm.
  - Without a halo (r7), the 8–10 m candle was two pixels long, and the lanterns from afar could not be read by burning lights.
  - The radius of 450 cm gave a spot dimmer than the original: the mask lets about half the light through.
- **The shadow of lace** — light mask (cookie): `lamp_cookie.py` traces 128 flame points through the edges of the flashlight to a direction map 1024 × 512. The engine multiplies light by mask in `light.frag` (`LightGroup`, `cookie` light field in layer and wood). Light 47 % of the sphere; under the lamp a dark circle from the bottom and pallet; the four corners give dark rays on the pavement.
