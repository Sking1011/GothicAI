# Hairstyle strands: a source for hair in the game

2026-11-10.  1 Step from [parsing](quality.md#what-do-i-suggest): Hairstyle 3a Hero in Blender and render it in Cycles next to the concept. This is the standard of hair type: according to it, the user takes the hair themselves to the engine, then the strands in the game are compared with him. Nothing got into the game at that step.

## Implementation

Two instruments in [`scripts/content/npc/hair/`](../../../scripts/content/npc/hair/).

**Poodle** — [`groom.py`](../../../scripts/content/npc/hair/groom.py), numpy. The input is what the pipeline is already measuring: the haircut surface and the tail of the generator model (`cap.npz` from `hair_cut.py`), the head mesh and the skin map. No hands in hairstyle.

- **Roots** scattered evenly over the area of the scalp inside the hairline. Hairline – the edge of a measured mask with slow noise so that it is not flat.
- **The path of the hair**: back, and in 6–14 cm from the node - turn directly to the node of the tail. Where the straight path goes beyond the hair (ear), the hair goes along the field of distances to the knot.
- **Layer**: hair comes out of the skin and rises to its level between the skin and the measured surface of the hairstyle. The hairline has a thin layer and grows inwards.
- **Locks**: the hair is attracted to the leader hair of its curl. Two levels: curls about a centimeter and bundles of a dozen hairs - unwashed hair lies strands.
- **Tail**: at the node, the hair passes the lace and fills the measured tail shape. The hair is on the side of the tail from which it came; they end up with hair at different lengths.
- **Little change**: 2,5 % hairs knock out of the curl and rise, short hairs soften the hairline, each hair trembles slightly to the tip.
- The color of the strand - displacement on the curl and bundle: from the shadow to the golden strand.

**Rendering** — [`groom_render.py`](../../../scripts/content/npc/hair/groom_render.py), Blender Cycles: hair curves with shader Principled Hair, hair thickness 0,08 mm at the root, lace - five turns of skin. The lights and cameras are the same as the head resemblance sheets.

## Findings

- **The shortest way to the knot is not to comb.** From the forehead it goes around the head from the side, not through the top: the head is longer than the wider.
- **The direct path to the knot also didn't smudge.** The point opposite the knot is the middle of the hairline, and the strands fanned away from it, the whirlwind over the forehead. So the hair goes back first, and to the node - only near it.
- **The beam from the center of the skull can go past the scalp to the shoulder.** The roots sat on the neck, and on the sides of the tail "hung wings". Take the first meeting of the beam with the skin, not a long-distance.
- **At the hairline, the measured surface is above the skin**  1–2 cm: head fits to bald model, and her forehead does not match model's forehead with hair up to a millimeter. My hair was rolling. The thickness of the layer now grows from the hairline.
- **The hairstyle grid has holes at the poles, and the poles are right above the ears.** There was a bare spot over the ear. Grid extended to 8°, whether hair grows there - says skin map.
- **The hair that comes into the ear lies on top of it** and sticks out. Ear closed to paths; the hair that has gone out by the hair ends at this point.
- **The tail root on the model merges with the hair of the head**: tail radii are there with emissions, they are cut off in the median.

## Testing 1

![Concept, generator model, our head with hair strands](groom-3a-likeness.jpg)

![Anfas, three-quarters, profile, back, hairline, node](groom-3a-views.jpg)

78 563 hair, 2 034 out and 13 003 short; 1 151 curl and 6 716 bundles; 48 hair-point. Hair length – median 23 cm, tail 99 mm. Render – 256 samples per pixel, about a minute in view M1 Pro.

What do you see:
- hairstyle reads with hair: comb, grooves from the comb, golden strands, depth between curls, fluff on the silhouette;
- from the back and at the node - the similarity with the concept is the best;
- hair is cleaner and smoother than the concept: there are strands stuck together, with dark gaps between them;
- hairline - with the cape in the middle, the concept it is straighter: it is the shape of a measured mask;
- the color is set by three numbers in the render and is matched by the eye by the concept, not removed from it.

## Outstanding work

- **Beard and mustache** on the sheets above - the former shell with dark seams along the edge. Made hairs later: [beard.md](beard.md). Bukenbards are short hairs without their shape.
- About 6 thousand hairs are cut where their path went beyond the hair and remained short; at the top of the ears in frontal form still visible thin blonde hairs. 159 hair found no way to the knot.
- The tail does not swing: there is no simulation.
- There are no strands in the game: tape, baked self-shading and price measurement - step 2 and 3.

## Commands

```
W=~/.local/share/gothic-ai/mpfb/work; S=scripts/content/npc/hair; O=$W/groom3a/<круг>
python $S/groom.py $W/hairc3a/cap/cap.npz $W/skinc3a/uv.npz $W/regc3a/groups.npz $O 90000 1 --skin $W/skinc3a/b4/skin.png
blender -b $W/regc3a/c1/reg_sub.blend -P $S/groom_render.py -- $W/regc3a/views.json $W/skinc3a/b4/skin.png $O/groom.npz $O s \
  --part $W/skinc3a/k10/beard.npz $W/skinc3a/k10/beard.png --eye $W/skin3a/eye_dark.png --size 1200 --spp 256
```
