# Skin of the head according to the concept 3a

2026-11-10. After [under-drawn 3a](README.md#a-concept-driven-draught-3a-2026-11-10), the head in the game was bald, with pink skin MPFB. The user's task is "texture and beard". The face map has not been done yet, so first a short study.

## Goal

The hero in the game is recognized as a concept 3a in full face, in three quarters and in profile: tone and pattern of skin, a beard with a mustache, bristles on the jaw, eyebrows, a line of combed hair. Facial expressions and blinking do not pull other people's pixels: there is no protein and iris on the eyelids, there are no teeth on the lips.

## How it happens and how others do it

- **Projection of photos on a grid** — the usual path from images or concept to a color map: the front view and the side views are projected onto the sweep, mixed as the surface is turned to the camera, and the invisible is drawn. This is how Mari, Substance Painter and projection brush work Blender.
- **Pitfalls:**
  - in the picture baked light: shadows under the eyebrows, nose and jaw will fall in color, and the light of the game will fold with them;
  - the open eye of the picture falls on the eyelid, which then closes;
  - where the surface is almost along the beam (top, back of the head, under the chin), the picture is stretched in stripes;
  - the beard and hair in the picture are voluminous, and on the skin will become flat paint.
- **Beard in games** — three layers: bristles with paint in the color map, short hair with shells on top of the skin (several copies of skin with a normal shift and a transparency map), long hair with strand cards.

## Current implementation

- **Deployment MPFB**: one map for the whole body, the head is a separate island on the right; mouth, eyes and ears inside it.  4096 px has a face of about 0,14 mm per tex.
- **Engine**: the head in `materials.json` is now only set `albedo`; threshold transparency (`alphaMode: MASK`) works in eyebrows and eyelashes. Normal and ORM maps have their materials ([play](../../../docs/own-content.md)), not checked on the head. Shader skin, eyes and hair is not - it is [step 7 plan](engine-plan.md#7-shaders-of-skin-eyes-and-hair).
- **Matching grid and concept**: after stretching, the standard lies on the concept within a pair of pixels, the reference points - in 0,6 mm. So, the concept pixel can be taken directly from the coordinates of the head point, without manual fitting.

## Approach

[`skin/project.py`](skin/project.py), input - [`skin/dump_uv.py`](skin/dump_uv.py) (span, points and normals of the stretched head):

1. Every texel of the island of the head gets a point and a normal on the head.
2. The point is searched on the face and on the profile of the concept by the same formulas that set the standard. The right side takes the profile mirrored.
3. Two types mix in normal: the weight of the face - the square of the turn to the camera in front, the weight of the profile - to the camera on the side.
4. Weightless are the background of the concept, the shirt (below 13 cm under the eyes at the front and 16 cm behind) and the open eye: protein and iris between the centuries. These texels are filled from the nearest known and smoothed out.
5. The rest of the card is MPFB skin, reduced to the color of the hero's forehead. On the shirt line, the head smoothly passes into it.

Eyebrows are drawn in a skin map, so MPFB eyebrow cards are hidden with a transparent map. Iris darkened: brightness of 0,6 instead 0,85 ([`fit/reg/eye_tex.py`](fit/reg/eye_tex.py)).

```sh
W=~/.local/share/gothic-ai/mpfb/work
blender -b $W/reg3a/r4/reg.blend -P skin/dump_uv.py -- $W/skin3a/uv.npz
python skin/project.py $W/skin3a/uv.npz $W/reg3a/groups.npz $W/reg3a/views.json fit/params-3a.json \
  $W/fit3a/front_ref.png $W/fit3a/profile_ref.png <кожа MPFB>.png $W/skin3a 4096
blender -b $W/probe.blend -P mpfb/export_test_head.py -- <каталог контента> --hero $W/reg3a/r4 $W/reg3a \
  $W/skin3a/eye_dark.png --skin $W/skin3a/skin.png --brows $W/skin3a/brows_none.png
```

## Acceptance

Takes the user by eye: footage and video from the game next to the concept 3a and the original, peace, mood and line. Restrictions:
- on closed eyelids and on the lips there is no white and blue;
- the seam between the head and body cannot be read from the dialogue camera;
- beard and hair are not lighter or redr than the concept.

## Circle 1

![Head map: Scroll Island after projection](skin-3a-map.jpg)

![ Blender under soft light: full face, three-quarters, profile](skin-3a-blender.jpg)

 90 % of the island's texels are known, the rest is filled. What do you see in Blender:
- face recognized: beard with mustache, bristles, eyebrows, hairline and ears in place;
- on the crown and back of the head hair stretched in stripes, there is no tail: it is paint on the bald skull, not hairstyle;
- flatbeard; under the jaw a dark spot - beard and shadow of the concept together;
- the baked light of the concept remained: shadows at the eyes, under the nose and under the lower lip;
-  MPFB neck skin is pinker and cleaner than face.

In the game, the 1 circle came out darker and redder than the original (forehead 119/82/75 vs 158/120/104). The general lightening of 1.16/1.36/1.35 color made the skin gray-green: it was the wrong lever, the circle was thrown away.

**User Verdict (2026-11-10): Not accepted.** "Not at all like it 3a". [One-camera reconciliation](likeness-3a-1.jpg) showed the reasons: there is no volume of hair and beard, eyes are narrow, the color from two drawings carries their light and spots. Receiving a bald head on clay was a mistake of the way: from this circle, each reconciliation is a concept, a model of the generator and our head on the same camera (`skin/likeness.py`).

##  2: color and hair from the generator model

The user asked about a more automatic path; paid services he rejected ([survey](auto-tools.md)). The free local path was already in our hands: the Pixal3D model on 3a carries color in the tops (`color`, linear), and we took only the form from it.

![Model generator in its own color](generated-3a-colour.jpg)

Work completed:
- **Skin color** — `skin/bake_ref.py`: head texel takes the color of the nearest points of the model. The eye area is read from the front: the eyelids are deeper than the model's sculpted eyes, and the nearest point in space is the eyebrow or cheek. Eyeballs and shirt models are not taken.
- **Hair** — `skin/hair_cut.py`: the head, 17 900 triangles. The cap is a grid of directions around the center of the skull with the outer radius of the hair points, the tail is a tube around its axis, the color is baked from the model.

Three things about the model found on the road:
- the edges are wound in both directions, the sign of normal means nothing;
- hair is a torn layer: cut as is, it does not simplify below the 775 000 triangles;
- model is not closed: voxel strap loses 40 % of the surface.

![Concept, model generator, our head: face and profile](likeness-3a-2.jpg)

What you see on the correlation:
- hairstyle, tail and hairline matched the model; skin and hair color;
- the beard is only paint, without volume, there is a gray spot on the chin: the model beard is further than 7 mm from our skin, and the color there is not located;
- tail below the lace is torn, the ears of the hat is ledges the pole (of the grid is there);
- above the left eyebrow our surface in 7–10 mm from the model (on the right - 4 mm): the eyebrow is poorly registered;
- jaw wider than the model; eyes in render without texture.

This lap didn't land in the game. Commands:

```
python skin/bake_ref.py $W/skin3a/uv.npz $W/reg3a/groups.npz $W/reg3a/views.json fit/params-3a.json \
  <raw.npz модели> <кожа MPFB>.png <каталог круга> 4096
python skin/hair_cut.py $W/reg3a/views.json fit/params-3a.json <raw.npz модели> $W/hair3a 2048
blender -b $W/reg3a/r4/reg_sub.blend -P skin/render_skin.py -- $W/reg3a/views.json <круг>/skin.png <круг> s \
  $W/hair3a/hair.npz $W/hair3a/hair.png
python skin/likeness.py $W/reg3a/views.json fit/params-3a.json <raw.npz модели> $W/fit3a/front_ref.png \
  $W/fit3a/profile_ref.png <круг> <круг>/likeness.jpg
```

## Circle 3: New head, beard shell

Made on the head with a lowered skull, already within the pipeline NPC: [report](../2026-11-npc-pipeline/README.md#color-hair-and-beard-head-in-play-2026-11-10). What has changed in the tools of this folder:
- the full model is put on the concept and is reduced to its tone (`--place`, `--tone`, [`skin/ref_model.py`](skin/ref_model.py), [`skin/tone_ref.py`](skin/tone_ref.py));
- the eyeband and eyebrow strip is taken from the concept (`bake_ref.py --front`), not from the front-facing model;
- beard piece, [`skin/beard_shell.py`](skin/beard_shell.py); the skin underneath is painted with the color of a beard (`bake_ref.py --offsets`);
- `render_skin.py` puts the camera on the pattern’s eye point (`views.json`), takes any number of parts and an eye map.
