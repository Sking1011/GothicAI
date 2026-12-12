# Eyebrows

2026-11-10. User deflected eyebrows on 1 [hairshade](README.md) step clips: "look bad, need to do better" - and asked to research how eyebrows do the right thing. Here is the analysis, the chosen method and the first test on the head of the hero 3a from the [pipeline NPC](../../../docs/npc-pipeline.md).

## What was wrong

- **On the clips of the step 1** eyebrows - MPFB `eyebrow006` cards on a bald pink head. Their texture is a rare fine touches under the mixing. Alpha test leaves them a pencil line, hashed alpha - a rare stripe. It’s content, not shader: there’s nothing to paint.
- **On the head 3a** eyebrow projected from the concept. The shape and place are correct, but the concept is 0,4 mm per pixel: instead of hairs, a soft dark spot comes out.

## How this works in practice

- In the eyebrows 275–400 hairs; this is the hair transplant clinic number, not the measurement ([Donovan](https://donovanmedical.com/hair-blog/2015/5/5/cjgw8qq9hy8n0q2qxvl8sxjdu655y2)). Hair grows one by one, not bundles.
- The hair comes out of the skin at a very sharp angle and lies on it; the head is at an angle of about 45° (same source).
- The direction changes along the eyebrow: the nosebone hairs are almost vertical, to the temple lie along the eyebrow ([survey, Springer](https://link.springer.com/article/10.1007/s40257-022-00729-5)). In the middle, the upper and lower rows converge cross-cross.
- Hero's eyebrow on concept 3a, by measurement: the area is about 485 mm², thickness 7–9 uh, bushy, upper hairs sticking up.
- In the dialog, the screen pixel is about 0,5 mm ([hair-mark](README.md#rows-and-sizes)), the hair is 0,07–0,1 mm. A single hair is never seen. Read the contour, density, strokes in the direction of growth, loose upper edge and skin in the gaps.

## How other projects handle this

- **Two paths**: bak hair into the texture of the head or put cards. Baking is easier, cards are needed where skin should be visible through the hair, and when the hairstyle is changed without overcooking ([ 3D-artist's handbook](https://sidney-eliot.github.io/3d-artists-handbook/mesh/hair)). Eyebrows and eyelashes are often placed on the same satin as hair ([80.lv, Avasilcutei](https://80.lv/articles/creating-hair-for-real-time-game-characters/)).
- **Substrate**: under the hair skin darkened in the color of the roots. Naked skin in the lumens is the most common sign of cheap hair ([Stray Spark](https://www.strayspark.studio/blog/blender-hair-grooming-to-unreal-engine-pipeline-2026)).
- **MetaHuman**: strands of hair to hair only on PC and near-level detail, then on Mac - cards ([Epic](https://dev.epicgames.com/documentation/metahuman/platform-support-and-lod-specifications-for-metahumans)).
- **Pitfalls**, ours and strangers:
  - rare texture of strokes under alpha test gives a line, not an eyebrow;
  - A card above the skin gives a strip of shadow and SSAO under it;
  - the eyebrow from the library doesn't match the concept's eyebrow, and the eyebrow is half the facial expression.

## Engine capabilities

- The material is carried by `albedo`, `normal` and `orm` ([play](../../../docs/own-content.md)). So, the eyebrow in the skin map can get both the relief of the hairs, and its roughness.
-  `MASK` cards are cut by the threshold 0,5. Hashed alpha under TAA - in draft [PR #1165](https://github.com/kaifaty/GothicAI/pull/1165), not accepted.
- Map of the scalp - 4096 px for the whole body MPFB. On the face of the texel - 0,216 mm by measurement: hair 0,11 mm - half of the texel.

## Approach

The eyebrow is two layers, the first is mandatory for all NPC.

1. **Hair in the skin map** — [`brow_paint.py`](../2026-11-hero-head/skin/brow_paint.py). The concept gives only what it has: the place, contour, density and color of the eyebrows. Contour – points of the eyebrows of the face detector, extended upwards, and the darkness of the concept relative to the forehead. The hair is drawn again in the resolution of the map:
   - roots scattered over the thickness;
   - direction - by anatomy: the nosebone up, in the body of the eyebrows, the lower go up and out, the upper ones lie on them, in the tail - along the eyebrow; the parameter of bushness raises the upper hairs;
   - the color of each hair is from the scattering of eyebrow color on the concept, from the shadow between the hairs to the illuminated hair;
   - under the hairs - substrate: skin with soft hair shade. Projected spot replaced by skin from edges.
2. **Cards on top** — sparse layer of short strands on the upper edge, for silhouette in profile and close-up plot faces. It is made with a beard on the hair shader (6 [hair-mark](README.md#steps) step) and waits for a hashed alpha.

The first layer does not require engine edits and is assembled by itself according to the concept, so it is suitable for hundreds of persons.

## Acceptance

Takes the user by eye: close-up next to the concept and frames from the game at a distance of dialogue. Restrictions:
- the eyebrow is neither darker nor thicker than on the concept;
- with the eye closed and raised, the hairs do not stretch in stripes.

##  1 sample: head 3a

![Top concept, bottom our head in Blender: full face and three-quarters](brows-3a-blender.jpg)

![Eyebrows in the skin map](brows-3a-map.jpg)

![In the game: eyebrows with MPFB cards, a spot from the concept, hairs in the map](brows-3a-ingame.jpg)

Po Po Po 605 eyebrow hair, area 485 mm², hair-color 68/45/30.  MPFB eyebrow cards are hidden by a transparent map, as in the previous circle.

What do you see:
- eyebrow reads eyebrow: direction, loose edge, individual protruding hairs;
- against the concept it is flatter and thicker, "combing": the concept of hairs thicker and lighter, skin in the lumens more;
- under the eyebrow in Blender lies the shadow of the eyebrow from the light from above; it's light, not paint.

## Outstanding work

- Relief and roughness of the eyebrows is not: hair so far only in color.
- No layer of cards.
- Eyelashes - former MPFB cards, with the same black teeth under the threshold 0,5.
- Parameters are selected on one head. For another eyebrow, they will need to be removed from the concept: hair thickness and bushiness.
- Texel 0,216 mm larger than hair. Separate head map 4096 px would 0,1 mm.
- At the outer corner of the right eye remained a red dot - an unpainted island of the map, it was before.

## Commands

```
W=~/.local/share/gothic-ai/mpfb/work; H=reports/content/2026-11-hero-head; R=$W/regc3a; F3=$W/regf3a
~/.local/share/gothic-ai/mpfb/venv-mp/bin/python scripts/content/npc/face_points.py $F3/points concept_front=$F3/concept_front.png
python $H/skin/brow_paint.py uv.npz $R/groups.npz $R/views.json $F3/concept_front.png $F3/points/concept_front.json \
  <карта кожи>.png <карта с бровями>.png
```
