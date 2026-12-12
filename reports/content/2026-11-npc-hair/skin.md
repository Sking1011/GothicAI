# Head skin in play and neck joint

2026-11-11. User asked why the face in the game looks so much worse than the render Cycles; [analysis](strands.md#why-the-face-in-the-game-is-worse-than-the-render) he called it light, black engine shadow, skin without material and head darker than body. To "Fix your face?" the user replied, Yes, "skin and joint.". Here is the step of the pipeline, which makes the head-colored map the material of the game, and a new section of the head at the neck. Light and engine exposure are not included here.

## Goal

The hero’s face in the sun and at the torch is read by skin, not matte clay, and the head sits on the neck of the body without a dark mask and without a jagged edge. Reception – the user’s eye on the frames of the test bench at three lights next to the render Cycles. Limiters: neck of the head and neck of the body in the sun - one tone; flare.

## Standard: What kind of skin is it

| What | Number | Source |
|---|---|---|
| Light skin color without light | sRGB (194, 150, 130), brightness 0,35 | patch "light skin" table [ColorChecker](https://en.wikipedia.org/wiki/ColorChecker) |
| Dark skin color | sRGB (115, 82, 68), brightness 0,10 | "dark skin"patch, ibid |
| Skin glare | Specular 0,35  Unreal (reflection of 2,8 % in the forehead) | [Epic, Digital Humans](https://docs.unrealengine.com/4.26/Resources/Showcases/DigitalHumans) |
| Roughness | about 0,4, in the areas of his face; depends on distance, age, humidity | [Epic, Human Skin](https://dev.epicgames.com/documentation/unreal-engine/creating-human-skin-in-unreal-engine) |

 3a Hero's Skin Map Removed From Generator Model. The bare skin on it - (150, 100, 77), the brightness of 0,16: closer to the "dark skin" of the table than to the light, although the hero is light-skinned. In Cycles, you can’t see it: three lights shine more than the sun in the game. Original body skin (`HUM_BODY_NAKED_V8_C0`) — (181, 130, 93), brightness 0,27.

## How other projects handle this

In Unreal, the skin has a separate model of light: two glares of different widths, scattering under the surface, a roughness map on the face and a small map of normals with pores over a large. We have no scattering in the game or in the standard Cycles; it's a separate step of the engine, not this one.

## Engine capabilities

- Its material (`materials.json`) has a normal map and a ORM map: shading of the sky, roughness, metal. Blik - one, GGX, reflection 4 % in the forehead.
- **The glare fades with roughness**: full to 0,5, zero from 0,8. A single-color card record gets 1 roughness - pure Lambert. So the skin was lit.
- Body of the original - without a record: Lambert without glare.
- The head is on the body of the original. The neck of the head of the original is not: its bottom rises from the chin to the back of the head, the neck of the body enters into the interior.

## Implementation

**leather** — [`skin_material.py`](../../../scripts/content/npc/skin_material.py), numpy. Entrance - head color map, grid with sweep, template reference points, body texture, head slice. No hands.

- **Light of concept.** From the open skin of the map, a 75 % brightness difference larger than 12 mm is removed: the color is removed from the generator model along with the light of the concept, and the forehead was almost twice as light as the cheek. The shade does not change, the lines of wrinkles remain.
- **Tone.** The skin of the body is in its texture in color, the open scalp is the forehead, cheeks and nose. The head gets body color, brightness and hue: strengthening through the channels, one for the whole head. The painted bristles get only brightness. Before 2026-11-13 was reduced one brightness (the hero 1,65), and in the sun the head was pink above the orange neck — [analysis](skin-sun.md).
- **Edge.** In the 4,5 band cm along the skin from the cut, the scalp color turns into body color: on the cut itself they are equal. The strip is measured by the grid, not by height, so the face does not go in.
- **Roughness** facial areas: 0,66 in general, nose and forehead - 0,59–0,61, lips — 0,38. Before 2026-11-13, there was 0,52: the engine extinguishes the glare of its material from 0,5 to 0,8, and the glare was at full strength - in white stripes under the low sun ([analysis](skin-sun.md)). Painted on the skin hair - matte. The cut of the skin is matte like the body: the glare does not break at the junction.
- **Normal.** Folds – where the map has dark lines: 20 % darker – 0,1 mm deeper. Pores - noise 0,1–0,3 mm height 0,008 mm. Eyes and painted hair - without relief.
- **Skin under hair** (`--groom`). Model generator drew her hair on the map. Under the strands they are not needed: in the lumens read flaps of texture. Where the roots of the strands stand (closer to 1,5 mm), the picture is removed, in its place the skin shaded in hair color at the roots (`--under`, the hero’s character (58, 40, 26)). The light in thick hair is read in depth, at the growth line the shadow disappears. The beard area is also cleaned `beard.py`.

Head Export ([`export_test_head.py`](../2026-11-hero-head/mpfb/export_test_head.py)) takes cards with `--skin-normal` and `--skin-orm` keys and writes them to the skin record.

**Slice of the head.** It was: the head ended at the level of the chin, and the triangles below it were thrown out entirely. This gave a serrated edge and a MPFB neck ring with a width of 15–17 cm around the neck of the body.
- The cut is a plane, not a choice of triangles: the edge is flat, the facial expressions are cut together with the grid.
- Flat - at the bottom of the head of the original: straight through the lower corners of its appearance from the side. The back of the head cut on 3–4 cm higher than the chin, like the original.
- The plane is written in `head.frame.json` (`cut`). It measures the skin step of the edge, and [`groom_export.py`](../../../scripts/content/npc/hair/groom_export.py) does not take hairs whose roots remain under the cut.

**Test setup** [`hair-light.bench`](../../../scripts/bench/hair-light.bench) it also takes a face facing the sun on the market: before, the sun always stood behind its back.

## Testing 1

Head of 3a hero with strands; content git: `~/.local/share/gothic-ai/content-tests/hero-head-3a-skin6`. Test setup `hair-light.bench`, Ryzen, 1920×1080, VSM. Footage and clips off git: `~/.local/share/gothic-ai/remaster/npc-hair/skin/r3/`.

![Cycles; play-off; game after - one camera, sun on the side](skin-3a-before-after.jpg)

![Torch; face-to-face; sun behind and candle](skin-3a-ingame.jpg)

![Before and after: Painted hair under the strands; pre-neck](skin-3a-details.jpg)

![Map of color before and after, roughness, relief](skin-3a-maps.jpg)

Numbers: Head lighter 1,65 times; roughness on the head 0,33–0,90, in bare skin median 0,53; normal slope – median 1,8°, 95 % to 4,2°. Cut: `up = 0,42 − 0,216·forward` cm, 435 hairs with roots below it not taken. Skin step counts less than a minute. Maps: color 4096² (11 MB) normal 4096² (22 MB) ORM 1024² (0,7 MB).

What do you see:
- in the sun and at the torch, the face is read by the skin: a glare on the forehead, nose and cheekbones, folds of the forehead and at the eyes;
- head and neck of the body – one tone, no dark mask;
- head edge is flat and goes under the jaw; there are no teeth or rings around the neck;
- on the temple and along the growth line under the strands - a smooth shadow, there are no flaps of texture.

## Findings

- **Horizontal cut is worse than jagged.** The first edit cut the head with a plane at the level of the chin: the teeth were gone, but the neck of the MPFB stood up with a "shelf" with a width of 15–17 cm around the neck of the body. The head of the original neck does not have at all - the cut went down its bottom.
- **Dark sharp triangles on the face - do not strand.** Without strands, they're the same; with new skin. They are visible when the sun slides down the cheek. The code for the reason is the shadow of the sun: the reference depth of each reference stretches along the plane of the triangle on which the shadow falls (`vsm_sun_shadow.glsl`, `planeN` from the depth buffer), and on a convex dense grid, neighboring triangles give a different answer. Not checked by editing: it's a common shadow code, it needs its own measurement.
- **The density of roots on the map is not counting.** Texels of the sweep on the back of the head is larger than on the face: the count of roots in the texel gave a spotted substrate. The coating is considered to be the distance to the nearest root.
- **Pores under the low sun sparkle.** At a height of 0,012 mm, the forehead at the edge of the shadow was grain; left 0,008 mm.

## Outstanding work

- **Shadow and engine exposure** — previous: face in its own shadow dark, sockets in the sun – failures. It's the light of the whole game, the graphics plan.
- **Dark triangles** on the face with the sliding sun and **candlelight** - shadow of the engine, see above.
- **No dispersion under the skin.** The edge of the shadow on his face is hard.
- **Map of normals - not with a dense model.** The folds are taken from a color map drawing; wrinkles and eyebrows from the generator model - step 3 [pipeline](../../../docs/npc-pipeline.md#3-skin).
- **The Cycles standard is not redrawn** with a new card: with the old lamps, it will light up the skin.
- The color of the shadow under the hair is given by the number, the concept is not removed. The hero’s body is the original: with his body, the tone and edge are considered the same, but not checked.
-  Mac wasn't filmed; the price of cards in memory and in the frame was not measured.

## Commands

```
W=~/.local/share/gothic-ai/mpfb/work; S=scripts/content/npc; C=<корень контента>; M=$W/skinmat3a/<круг>
B=~/.cache/gothic-ai/base/<отпечаток>/textures/HUM_BODY_NAKED_V8_C0.dds
python $S/skin_material.py $W/skinc3a/uv.npz $W/regc3a/groups.npz $W/regc3a/views.json $W/groom3a/f4/skin_shaved.png \
  $S/template_points.json $B $C/characters/hero/head.frame.json $M --groom $W/groom3a/g15/groom.npz
blender -b $W/probe.blend -P reports/content/2026-11-hero-head/mpfb/export_test_head.py -- $C --hero $W/regc3a/c1 $W/regc3a \
  $W/skin3a/eye_dark.png --skin $M/skin_game.png --skin-normal $M/skin_normal.png --skin-orm $M/skin_orm.png --brows $W/skin3a/brows_none.png
python $S/hair/groom_export.py $C/characters/hero/head.frame.json $W/skinc3a/uv.npz $W/regc3a/groups.npz <папка> \
  --hair $W/groom3a/g15/groom.npz --beard $W/groom3a/f4/beard_groom.npz
```

`head.frame.json` it's a cut-off, it's a head export, so it's the first time it goes to the skin step with any map.
