# Your sheaf: modern performance

User, 2026-11-20: The original sheaves look better than our first ones, but that doesn’t mean you don’t need your own – you need to make them modern. Note - the plan, the method and what happened. View awaits the user's words.

## Why did the first snoop lose the original

- **Ours (Step A):** body in eight faces with a flat picture of straw and a fan of three cards of ears tinted in red. There is no shadow between the straws, no relief, the top was read with red flakes.
- **Original (`NW_MISC_STRAW_02`):** rough shape, but on the texture there are dark gaps between straws, a bandage and an uneven top. It reads in a drawn contrast. The sheaf itself is twice as large as the present one: 1,9 m high and 1,2 m at the base.

## Real-world appearance

- A sheaf of rye is a sparrow of stems about 1,2–1,4 m long, tied with a tourniquet of the same straw (binding) above the middle of the; the coms are spreading, the ears are upstairs.
- Sheaves are dried in mustards: 5–12 sheaves are put with a hut, ears up and to each other ([Stook](https://en.wikipedia.org/wiki/Stook)). A stand-alone sheaf is rare, a lying sheaf is just tied.
- Color: straw is paler than rye, a spike of the same tone as on the field.

## Approach

1. **A straw model.** [`sheaf_model.py`](../../../scripts/content/mesh3d/blender/sheaf_model.py)  Blender builds a sheaf as it is bound: 900 solomine from divergent lumps across the waist under a bandage of two tourniquets to an open top. Each straw ends with its neck and spike with bones; the straws are of different lengths, so the top is torn. The short ends fill both ends, inside the dark core.
2. **One surface for play.** The body of rotation in the 14 faces goes from the com to the place where the straws diverge (1,04 m), and continues with an open collar through the ears to 1,38 m; inside it is the second collar in the 8 faces - the ears of the middle. Snope - 384 triangles.
3. **One texture.** Color, relief (map of normals) and shadow between straws (AO) baked with straws on the entire surface, satin 1024 × 1024. On the collars, the baking coating serves as a cutout. Therefore, the spike stands on the same straw that is visible on the body, and in the same scale.
4. **Placement** ([`crop_field_set.py`](../../../scripts/content/crop_field_set.py)): soul - five or six sheaves, tilted heads to each other (three variants); lying sheaf and sheaves in the cart - the same sheaf on the side. Sheaves of the original in the fields (`NW_MISC_STRAW_02`, 21 piece) are removed by a layer, in their place stands our mustard: there are no doubles. The bales of the original (`_01`, `_GROUP_01`) remain, our sheaf is not placed closer to 2,5 m to them.
5. **Materials** `OWN_CROP_SHEAF`: colored, cut, normal, ORM; average sheaf color – `SHEAF_MEAN`, one step paler than the standing rye, one strengthening on straw and ears. The shadow between the straws is also laid in the color: from afar, the sheaf is read by it.

The concept of `image_gen` was not made: the subject is simple, the standard is a real sheaf and cloth.

## Outcome

**First round (PR #1695).** The ears were a ring of individual cards with their tone over the body. User: "reads as two different objects, just clumped together" – another gamut, ears sticking out of the wrong base. Corrected not by selection, but by method: 1–3 points above.

**Second round.**  `crop-field-18` (outside git): 140 musters and 107 lying sheaves in nine sites 94 original item removed (73 coupe ears and 21 sheaf).  [`crop-sheaf.bench`](../../../scripts/bench/crop-sheaf.bench) runs on Mac, frames in `.bench-out/sheaves-8/`.

![suslon; cart and sheave](shots/sheaf-own.jpg)

- Body straws go into ears without a seam, gamma one.
- In the course corrected: the head came out darker than the (body the shadow of the dense model is weakened on the collars, the relief there is)smoothed, a line was visible on the border of the body and the (collar weakening gradually increases).

## Not done

- The head is dense and reads more like a trumpet than a loose bundle; on the shadow side it is darker than the body.
- The silhouette of the body is smooth: there are no individual straws that have broken out of the sheaf.
- Sheaves in the cart are longer than her body and lie without a drawdown.
- Footage - Mac, no rays;  Ryzen not filmed. Price not measured: 140 of the musters on 1920–2304 triangles against the previous 24–32.
- The cell of the old sheaf remained in the atlas of rye cards, no one reads it.
- Work content is not included.
