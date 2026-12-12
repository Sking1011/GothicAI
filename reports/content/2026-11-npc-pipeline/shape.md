# Transfer of form from concept to head: where it is lost (2026-11-12)

Why: In the second face, the user saw that the skull, hair volume and face shape change in 3D, although the concept of bald and full sheets converge. The question is how to transfer the form without loss and whether ready-made models are needed for this. Its scheme: the generator (Pixal3D, Tripo) gives a grid, the grid must be correctly transferred to the head with facial expressions, without losing shape and size.

This is our scheme: the steps of 2 and 3 [pipeline](../../../docs/npc-pipeline.md#scheme). Therefore, first measured at which step the form leaves, and only then compared the methods.

## What is measured in the second face

All three things are brought together in the camera concept (face and profile) with the [`shape_report.py`](../../../scripts/content/npc/shape_report.py) tool: a bald concept, a bald model of the generator in its colors, our head after a stretch. On the right, our skin is painted in a deviation from the model: white - within 1 mm, blue - inside, red - outside.

![Contours concept, generator model, our head on the way out of the model](shape-face2.jpg)

| Transition | What's the comparison | Outcome |
|---|---|---|
| The full concept of the bald concept | 478 face-point | median 0,9 mm, largest 3,2 mm: bald sheet retains face |
| The bald concept of the generator model | circuit face and profile | contour converges: the discrepancy of the areas 1,7 % in face and 1,1 % in profile; no tilt (turning to 2° worsens by half). The chin of the model ends at 3–5 mm higher, the ears are wider at 2 mm on each side |
| The model of the generator - our head, distance | skin surface | forehead and vault 0,2 mm, face 0,4 mm, cheeks 0,3 mm, back of the head 0,1 mm (medians of the module); jaw angles 1,4 mm and 7 mm at 10 % of vertices; neck - body of the template, up to 17 mm |
| Model generator → our head, contour in face | headwidth under the eyes | at the level of the ears, our head is already a concept at 22 mm (153 vs. 175 mm) at the level of the jaw - at 15 mm (121 vs. 136 mm) |
| Full model → hair, beard, skin color | position head-up | in the assembly, which the user saw, shifting 15 mm up and 3,5 mm forward, assembly error (below) |
| The complete concept of hairstyle | thickness of hair above the skull in the profile, from forehead to back of the head |  10–37 mm; before correction, ours was thicker at the top of the head at 9–15 mm and thinner at the back of the head at 11 mm; after - thinner concept at 4–8 mm throughout the arc |

What does this mean:
- **Face and skull are transferred accurately.** Where the stretch pulls the skin to the model, the indentation is a fraction of a millimeter.
- **The ears and corners of the jaw are not stretched.** The distance to the model does not see this: the tops of the ear lie on the model, but do not reach the edge of her ear. Sees the contour: in the face head below the eyes is already a concept on 15–22 mm. The reason is that the weights of the stretch are matched to 3a, which had a beard on the model: the face is considered data only in the oval in front, up to 30 mm behind the plane of the eyes, and the ears are held by hand points that the second person does not have.
- **Neck and shoulders are patterned.** The neck of the body of the probe is thicker and wider than the neck of the concept back and forth and already on the sides.
- **The chin is shorter by 3–5 mm already at the generator.** This is the only noticeable difference between the model and the concept on the contour.
- **The hair is smaller than the concept.** After correction, the hair layer is exactly 4–8 mm thinner than the concept: the outer surface is taken at the ninetieth percentile of the hair points of the model, and the full model after staging came out to 2,3 % less bald.

## The Assembler Error: A Shifted Model

`place_ref.py` stores the model "as uploaded" to `ref_unplaced.npz` and takes it from there if the file is available. The second-person `reg` step was launched twice, with different model coordinates beginning in the `params.json`; the second launch put the concept model of the first. The stretch was on her, so the skin lay down correctly. But the hair, beard and skin color take the model anew, with a new beginning and an old adjustment of staging - and lay on a 15 mm above the head and a 3,5 mm closer to the face.

What it gave on the sheet: hairstyle above the concept on the crown and lower on the back of the head, the model's eyebrows are baked with a stripe on the forehead, the shadows of the eyes and nose are shifted.

Fixed: `reg` and `full` steps remove `ref_unplaced.npz` before unloading. At the same time, the box with which `reg_export.py` cuts the model to the head was expanded: its rear edge stood in a 160 mm behind the eye of the template and after staging cut off the 7 mm of the second-person head; now 200 mm. The outline of the skull in the profile then goes into 1–3 mm from the bald concept all over the arc, the back of the head was in 5–6 mm.

Second person reassembled from step `reg` in 46 minutes on loaded Mac. On the left, the concept in the middle of the old assembly, on the right new:

![Concept, Assembly with a shifted model, Assembly after correction](build-face2-placed.jpg)

What has changed: the eyebrow strip left the forehead, the detector eyebrows fell into the 0,9 mm from the concept (there was 3,4 and 1,8 mm), the spot on the nose disappeared, the hairstyle lies flat, as on the concept, a layer of hair above the skin - 11 mm in the median instead of the hair 20,5. What is left: a dark stripe from temple to cheek (the hair of the model fell into the)skin color, small ears, narrow jaw, thin beard, neck of a tester, tail "sausages".

## How other projects solve this

- **Same scheme.** Fresh works divide the head just like we do: a bald head on a grid with facial expressions and hair in a separate layer ([One-shot Compositional 3D Head Avatars](https://yuansun-xjtu.github.io/CompHairHead.io/), [HairPort](https://github.com/deepmancer/HairPort)). Automatic rig of any grid also begins with stretching the pattern on dense points and transfer of forms by deformations: [OmniFaceRig](https://arxiv.org/abs/2606.08043), [RigAnyFace](https://arxiv.org/abs/2511.18601).
- **No code ready.**  OmniFaceRig and RigAnyFace have no code or weight;  TopoRig search didn't give anything.
- **The hair is pictured.** [DiffLocks](https://github.com/Meshcapade/difflocks) — image → about 100 thousand strands, code and weights are laid out, but the license is "only non-commercial research" and applies to the results: in an open repository you can not. [Im2Haircut](https://github.com/Vanessik/Im2Haircut) — CC BY-NC-SA. [HairLRM](https://arxiv.org/abs/2606.15238) builds strands on the grid of the generator, that is, exactly our case; code not found.
- **Paid and closed** —  [survey 2026-11-10](../2026-11-hero-head/auto-tools.md): KeenFace, Headshot, addons Blender. Rejected by the user: you can not pay for the head.
- **Traps common to all stretches:** ears (in hand tools they put on a dozen points), sliding of the net along the surface, the interior of the mouth and eyes, the shape of facial expressions on the face of other proportions.

## What our tools do

- The stretch (`reg_solve.py`, ICP non-hard Amberg) is accurate where it is allowed to pull. Weights and frames are given by numbers in the pixels of the 3a frame: the oval of the face, boxes of eyebrows, mustaches, ears.
- Facial points put the detector only on the eyelids and mouth. Ears, jaw line and chin among the targets are not.
- Hairstyle: The outer surface of the hair is removed from the full model by the thresholds of the color 3a and the numbers of the position of the tail; slinging-back.
- A beard is a shell on the same thresholds of color, it has no volume.
- Forms of facial expressions are carried by shifts of vertices; mouth-divergence 16–21 mm ([analysis](../2026-11-hero-head/face-shapes.md)).
- Measurement of the shape by steps in the assembly was not: `measures.json` considered the skin indentation from the model and the detector point on the finished sheet. The first one does not see the ears, the second depends on the texture.

## Approach

A specialized model is not needed and is not available here: losses are not in the idea, but in three places of our own transfer. Order - by the amount of loss on the sheet.

1. **Measurements of form in assembly.** `shape_report.py` after each assembly: the sheet and the numbers by steps. It's done, it's the final step of the assembler (`shape`).
2. **A stretch all over the bald head.** Done, section below.
3. **Head on the contour of the concept.** Bald model is put on the concept for whole species, and the last passage of the stretch puts the edges on the model and the contour of the head - on the contour of the concept in the face and profile. Done, [section](#step-3-head-on-the-contour-of-the-concept-2026-11-13).
4. **The volume of hair - according to the difference between full and bald models**, not by color: The outer surface of the hair is a complete pattern where it is higher than the bald. The strands fill this layer. Measurement - the thickness of hair in directions, as on a leaf. Done, section below.
5. **Size of beard** — the layer between the bald and full models. Made there too.
6. **Neck.** Now the neck is the body of the probe. Needs a concept neck to the gate and transition to the ring of the body.
7. **Forms of facial expressions by transfer of deformations** (Sumner and Popović) instead of shifts - a separate task, after the form.

Comparison of generators (Pixal3D, Tripo, Hunyuan3D) on the same sheet by the same measures makes sense after the step of 2: now the discrepancy of the model with the concept is less than the loss of our transfer.

## Step 2: stretching all over bald (head made 2026-11-12)

What's changed:
- **All skin of the bald model - data** (`reg_solve.py`,  `bald`)mode: vault, cheeks to ears, jaw with corners, submandibular area, neck to gate. Previously, the skin pulled only the oval of the face in front and vault.
- **Tissue doesn't pull.** The model shirt is separated from the skin by color: points that are closer to the bottom of the sides of the model than to the face, collected in one piece from the bottom. On the second face of the gate found at 126–130 mm under the eyes behind and from the sides and at 171–173 mm front. The edge on which `reg_export.py` cuts the model is not data either. For this, `ref.npz` carries the color of the model.
- **Ears - on automatic points of the edge** ([`ear_points.py`](../../../scripts/content/npc/ear_points.py)). The ear is searched for the same on the model and on the template, on the side: the map "how far the surface from the middle of the head" opens with a disk wider than the ear; the ear is what stands above the open map, and its edge is where the card also breaks off at 5 mm for 3 mm. The edge goes in directions from the top through the back to the lobe in the frame of the ear itself; the top of the pattern takes the model point of the same direction. Another pair is the most protruding point of the ear. On the second person, the ear of the 41×64 mm model vs. the 28×53 mm at the template and stands at 13 mm further back;  11 points on the ear.

![Edge of the ear on the model (left) and on the pattern (right), left and right ear](ears-face2.jpg)

Head width in face by height under the eyes, (mm total, on the side - half less):

| Height | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 110 |
|---|---|---|---|---|---|---|---|---|---|---|
| concept | 175,4 | 172,6 | 168,6 | 161,4 | 154,6 | 136,6 | 135,8 | 135,0 | 134,6 | 134,6 |
| model | 180,2 | 177,0 | 172,2 | 163,8 | 154,2 | 135,0 | 136,6 | 136,2 | 135,4 | 135,4 |
| ours, was | 153,4 | 151,0 | 148,2 | 135,0 | 129,4 | 125,4 | 121,0 | 118,6 | 117,8 | 119,8 |
| ours, became | 175,4 | 174,2 | 170,6 | 163,8 | 149,8 | 135,0 | 134,2 | 135,0 | 135,0 | 136,2 |

Worst places - top of the ear and lobe: 2,4 and 2,2 mm on the side of the model. The retreat of the skin from the model in the corners of the jaw - 0,1 mm in the median (was 1,4 mm and 7 mm at the tenth part of the vertices of the vertices); face, arch and back of the head have not changed. Skin triangles are turned 55 instead of 92. Facial points of the detector on the sheet: median 1,5 mm from the concept instead of 1,9, jaw 6,3 instead of 8,3 mm.

What's tried and discarded:
- points on the crest of the curl instead of the edge: the edge was left without support, the lobes came out to 10 mm shorter;
- more often, through 15°: the middle of the ear is already at 4 mm;
- weakening of points towards the end of the stretch so that the ear itself sits on the model: the lobes return back to 9 mm on each side. Points hold on to the end.

What was revealed: with ears of real size, bundles of short strands, 178 pieces sticking out sideways at the temples. The hairstyle builds the surface of the skin with rays from the center of the head only next to the hair, and in the remaining cells copies the radius of the nearest known; in the second person, the nearest cells were ear cells, and the "skin" near him came out on 2 cm further than the head. His rule "ear – skin further than 84 mm from the middle" at the wide head caught only the edge of the ear. Now `ear_points.py` writes a template ear mask (`ears.npz`), and `groom.py` does not take the radius from the ear, does not grow roots on it and does not consider it a measured surface of the hair. Sideways 85 mm 0, widest point of hair above eyes 83 mm.

On the left, the concept, in the middle of the assembly to the step 2, on the right after:

![Concept, until stretched all over the head, after](build-face2-wrap.jpg)

![Contours, model and indentation of the skin after step 2](shape-face2-wrap.jpg)

##  4 and 5 steps: hair and beard layer between head and full model (2026-11-13)

The idea is that hair is where the full model is above our head, and as thick as it is above it. First measured where the volume was lost.

### Where hair volume was lost

| Place | What's the comparison | Loss of loss |
|---|---|---|
| Making a full model | the face of the model and our skin from the eyebrows to the base of the nose | the model was 3,9 mm in front of the head and 3,2 mm lower; on the back and back of the head, the hair came out thinner by the same millimeters |
| Hair surface removal | surface of the cap and the outer surface of the model by cell | up to 1 mm: color threshold and percentile volume did not lose |
| Poodle | outer layer of strands and surface of the model | median 5,9 mm, in 60 % of cells greater than 5 mm; ears, on the back of the head and at the tail knot 10–25 mm |
| Tail | number-frame 3a | the tail got his half and the shirt behind him: 123 mm instead 78 |

Causes:
- **The stage footage cuts off the head.** `place_ref.py` compares the contours in the stretch frame - 24 cm around the face. The frame ends in 9 cm above the eyes and in 15 cm behind them: the theme and back of the head, on which the scale is visible, do not fall into it. The scale was selected in width and face, the shift along the gaze of the contour does not hold at all.
- **The layer grew from any edge of the mask.** `groom.py` limited the layer to the edge of the mask, 0,45 mm per millimeter. For the growth line, that's true. But the edge of the mask is also the ears, the back of the head and the knot of the tail, where the hair does not begin, but passes through. In addition, the strand gained its layer level beyond the 30 mm path from the root.
- **Tail was searched by numbers 3a.** The second person’s generator hung the tail on a 24 mm to the left of the middle of the head: the frame ±40 mm took his half. The shirt of the second person is not grey, and the color check did not cut it off.

### Work completed

- **The full model is put on its head** ([`place_face.py`](../../../scripts/content/npc/place_face.py)), last-step `full`. Shift - open face: the points of the model from the eyebrows to the base of the nose stretch to our skin according to its normal values; eyebrows and eyelashes weigh little. The scale of the face does not hold: ±2 % change the facial slug to 0,05 mm, and the hair on the back of the head is shifted to 4 mm. So the scale is oversized, for each shift is adjusted to the face, and there is one in which the contour of the head with hair above the eye line best lies on the full concept in both whole species. The second person was +0,75 %, the hero 3a +2 %; low-pitch.
- **Hair layer** ([`hair_layer.py`](../../../scripts/content/npc/hair/hair_layer.py) instead `hair_cut.py`). On the same grid of directions around the center of the skull: the skin of the cell is the outermost point of our skin, the hair is the outer surface of the model (97 % of its points lie inside the model). Hair where the model is above the skin at 3 mm, above the eyes or behind the ears, up to the back of the head, not on the ear. Color is not asked.
- **Tail shaped.** In the cut of the model on 2 cm in both directions from the middle, side, head hair is a strip a centimeter thick, and the tail is a lump on it. Com is what remains of the points behind the head, if you remove everything already 2 cm. The cut is transferred to the middle of the coma, wherever the generator hangs it. Tail – a lump from interception (cord): the ring that lies deepest under the widest rings on either side. The tail is placed in the middle of the head. The second person has 117 mm, of which 39 mm is a node above the cord; tail 78 mm, on the concept around 90 (on the eye on the sheet).

  ![The thickness of the layer in cells with the contour of hair and ears; side-cut tail-axis](layer-face2.jpg)
- **The strands fill the layer** (`groom.py`). The layer is what is measured, all the way to the edge. The row reaches its level beyond 8 mm of the path from the root (63 %). Three rules appeared on the sheet:
  - the level of the strand is considered down from the outer surface, within 12 mm: the hairstyle is a shell per centimeter, and where the layer is thicker (4 cm above the back of the head, where the hair goes to the node), the air under it. Smeared all over the layer, the strands there shone through;
  - near the ear, the hair is pressed to the head and gain a height of 0,6 mm per millimeter. The rods go around the ear, and there is a trace behind it; at full height, it was a gap from the ear to the node, in which you can see the dark inside of the hairstyle;
  - short hairs of the growth line and those that end in the ear remain in the skin (up to 2,5 mm).
- **Beard layer** ([`beard_layer.py`](../../../scripts/content/npc/hair/beard_layer.py) instead of `beard_shell.py`): how much the full model is above the skin of the lower face, by the rays from the middle of the jaw. Surface - the far end of the first piece of the model on the beam; the piece that starts at 5 mm further is already the neck or gate.
- **Merc** (`shape_report.py`): the thickness of the hair is now in the full model above our skin - you can see what lost the generator, and what strands; bearded elevation; skin mask - only skin the (template on the crown has a joint mark, it gave zero hair in the direction "of up").

### Hair thickness

Thickness in silhouette on the cameras of the concept, mm. Concept - full contour minus bald; model - the outline of the full model minus our skin; strands - our strands minus our skin. Direction: 0 - up; in the face plus - to the right, in the profile plus - back. A dash in the lines "was" - the direction where the former skin mask captured the mark of the joint on the crown.

| Profile, direction | −45° | −30° | −15° | 0° | +15° | +30° | +45° | +60° | +75° | +90° | +105° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| concept | 2,6 | 10,2 | 12,4 | 14,0 | 15,6 | 21,2 | 26,2 | 32,2 | 34,8 | 36,7 | 35,2 |
| full-size | 1,4 | 9,8 | 13,0 | 13,6 | 12,8 | 21,6 | 29,0 | 36,9 | 36,4 | 35,2 | 33,4 |
| strands, was | 4,0 | 5,0 | 8,4 | 8,4 | 9,8 | 16,2 | 21,8 | 26,8 | 27,8 | 28,4 | 27,6 |
| strands, it became | 0,0 | 6,0 | 11,4 | 13,2 | 16,2 | 23,6 | 30,6 | 37,9 | 37,1 | 38,3 | 36,4 |
| the hair line against the full concept was | −0,2 | −6,2 | −5,4 | −6,8 | −8,4 | −7,8 | −6,8 | −7,2 | −7,8 | −9,9 | −9,2 |
| the hair line against the full concept | −4,2 | −5,2 | −2,4 | −2,0 | −2,0 | −0,4 | +2,0 | +4,0 | +1,6 | 0,0 | −0,4 |

| Fast, direction | −75° | −60° | −45° | −30° | −15° | 0° | +15° | +30° | +45° | +60° | +75° |
|---|---|---|---|---|---|---|---|---|---|---|---|
| concept | 12,4 | 13,2 | 12,4 | 13,4 | 12,4 | 12,0 | 15,2 | 12,6 | 13,6 | 15,8 | 14,2 |
| full-size | 15,0 | 16,6 | 14,8 | 18,2 | 14,2 | 9,6 | 13,0 | 13,0 | 20,2 | 18,4 | 15,0 |
| strands, was | 8,8 | 9,8 | 9,0 | 10,4 | 8,6 | — | 9,2 | 10,6 | 12,2 | 13,4 | 10,4 |
| strands, it became | 10,0 | 14,8 | 16,0 | 16,4 | 14,2 | 12,4 | 14,2 | 16,8 | 19,2 | 21,2 | 12,0 |
| the hair line against the full concept was | −4,2 | −4,0 | −5,2 | −5,0 | −6,2 | — | −8,2 | −3,8 | −3,0 | −2,8 | −3,4 |
| the hair line against the full concept | −3,0 | +1,0 | +1,8 | +1,0 | −0,6 | −2,0 | −3,2 | +2,4 | +4,0 | +5,0 | −1,8 |

Head contour with hair vs. full concept: face – from −3,2 to +5,0 mm, average 2,3 mm modulus (was from −8,2 to −2,8, on average 4,6); in profile - from −5,2 to +4,0 mm, on average 2,2 mm modulus (was from −9,9 to −0,2, on average 6,9). The rods do not reach the surface of the model at 1,2 mm in the median (was 5,9 mm);  5 mm greater in 19 % of cells, almost all near the ears where the hair is pressed intentionally. The layer above the skin is 15,9 mm in the median instead of 11,2.

Where else diverges: the growth line has a forehead of a strand below the concept at 4–5 mm (profile, −45° and −30°): the roots there are just beginning to rise, and our forehead at 2 mm behind the concept. Above the forehead in the center of the model itself below the concept at 4–5 mm (fas, 0° and  +15°).

On the left, the concept, in the middle of the assembly to the step, on the right after:

![Concept, up to the layer, up after](build-face2-layer.jpg)

![Contours on the bald concept, model and skin indentation after steps 4 and 5](shape-face2-layer.jpg)

### beard

After facing the full model stands above our skin as follows (median and ninth tenth, mm): upper lip 1,3 and 4,5; chin on the front of the 1,3 and 2,5; under the chin of 2,1 and 6,5; cheeks and jaws 3,4 and 4,4. Previous indentations (median 5,1 mm) were overstated by the shift of the model to 3,9 mm forward.

There is almost no layer in front of the chin, although the beard is the thickest there. The reason for the bald sheet: the image generator shaved off the beard, but left the chin in its size. The complete outline of the concept at heights of 100–108 mm under the eyes lies on the 1–4 mm **behind** bald. The beard is already sitting in the skin.

Therefore, "beard or bristles" on one thickness of the layer is not solved. Rules in `beard.py`:
- beard - where the layer is thicker than 2,5 mm (bristles - up to 1 mm: this is the gap of two generations of one face) **or** where the skin map is completely hair color;
- the beard hair ends on the measured surface: the thinner the layer, the more it lies from the measured surface (42° up to 12°). Length - as before, 1,8 layer thickness, not shorter than 6 mm.

| Fass, height under the eyes, mm | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 |
|---|---|---|---|---|---|---|---|---|---|
| concept: beard on the side | 0,4 | 0,8 | 4,6 | 4,6 | 1,4 | 2,0 | 2,2 | 0,2 | 0,0 |
| full-size | −1,6 | −1,6 | 3,8 | 2,2 | 1,0 | 1,4 | 0,8 | 4,0 | 25,8 |
| hairs | 0,0 | 0,0 | 0,8 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |

| Profile, height under the eyes, mm | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 | 130 |
|---|---|---|---|---|---|---|---|---|---|
| concept: beard forward | 2,4 | 6,8 | 4,4 | 1,6 | 4,0 | −1,2 | −2,0 | 6,0 | 22,4 |
| full-size | 2,0 | 0,4 | −0,4 | 4,8 | 0,4 | −0,8 | 0,0 | 13,2 | −3,6 |
| hairs | 3,2 | 1,6 | 0,0 | 2,4 | 1,2 | 0,8 | 1,6 | 16,4 | 0,0 |

| Under the chin, mm behind his tip | 20 | 30 | 40 | 50 |
|---|---|---|---|---|
| concept: beard down | 5,6 | 5,2 | 3,6 | 1,6 |
| full-size | 6,8 | 2,0 | −1,6 | −2,8 |
| hairs | 6,0 | 5,6 | 2,4 | 0,0 |

Under the chin, the hairs give a 2,4–6,0 mm at a 3,6–5,6 mm at the concept. In front at the height of the lips and under them (60–70 mm under the eyes) the concept beard is not in either the model or us: 4–7 mm against the face 0–2. On the sides of the jaw in the face of the contour holds the neck: it is the same width as the jaw, and the beard does not protrude for it. Beard hair 15,5 thousand 10,5bristles 1,1 thousand 3,8; beard hair length 5,6 mm in median.

### What's revealed

- **Our head in profile at 2 mm is smaller than the bald concept throughout the arc.** Facial line from forehead to nose tip - 2,0 mm behind concept (median), theme lower at 1,2–2,6 mm, the back of the head closer at 1,6 mm. The face width is the same, and the theme is lower at 2,4 mm. The reason is the same as the full model: the frame of the production does not see the head and back of the head, and the scale of the bald model is selected by width. The model itself is slightly flattened relative to the concept: on one scale, both types cannot be reduced. Full and bald sheets of the concept at the same time coincide on the face to 0,4 mm. Sample on whole species (from the crown to 60 mm under the eyes, the proportion of contours mismatch): how is it - fas 0,022, profile 0,020; one scale of +0,7 % — 0,021 and 0,009; three scales (width −1,4 %, depth +1,1 %, height +1,2 %) — 0,013 and 0,009. It's a step of the 3 way; he's changing his whole head, so he didn't come in here. Made next, [section](#step-3-head-on-the-contour-of-the-concept-2026-11-13); three scales there discarded.
- **Generator loses his forehead and mustache.** Above the forehead full model below the concept at 4–5 mm (in the face of the direction 0° and +15°, in the profile +15°): hair combed up from the growth line, the model puts flat. Above and below the lip, the concept protrudes in front of the bald contour at 5–7 mm, the full model above our skin at 0–3 mm. The layer between the models won't bring it back; only the concept can be re-created.
- **Head 3a.** The full model was 2 % smaller. With the new staging, the hero's hair layer is 4,7 mm thicker than the accepted (median), the tail is shaped 62 mm from the cord instead of 99 mm on the frame. The head of the hero was not reassembled: her appearance was accepted, a new one must be shown.

## Step 3: Head on the contour of the concept (2026-11-13)

The outline of our bald head in face and profile lies on the contour of the bald concept. First measured what the 2 mm.

Measurement of this section: whole kinds of concept, from the crown to 140 mm under the eyes. For each pixel of one circuit, the distance to the other is taken with a sign: minus is inside the concept. Directions are considered from the middle of the head: 0° - to the right in the picture (in the profile it is the back of the head), 90° - up, 180° - to the left (in the profile of the face).

### What is the 2 mm

| Place | What's the comparison | Loss of loss |
|---|---|---|
| Staging a bald model | the outline of the model and the outline of the concept | the model stood at 0,7 % smaller: in the profile on 0,7–2,1 mm inside the concept throughout the arc, in the face theme is lower at 1,7 mm |
| Edges of the pattern | points on the skin and the surface of the model | the edges of the skull pass under the model: on average in area per 0,31 mm, on the head edge contour on 0,9–1,5 mm inside the contour of the model |
| The model | the outline of the model after a new formulation and the contour of the concept | lower chin higher at 3–5 mm, lower lip at 1–3 mm behind, back of neck at 1,5 mm inside; ears in face wider by 2,3–3,1 mm to the side |

Causes:
- **The footage of the production cut off the head** — same reason as the full model: 24 cm around the face, without a crown and back of the head.
- **The pattern grid on the skull is rough.** Above 7 cm above her eyes she has a 44 vertex, ribs on 2–3 cm. The stretch puts on the model of the top, and the flat edge between them cuts the chord under the convex surface. Measure "skin in 0,2 mm from the model" was considered on the tops and did not see it.
- **Generator smooths out.** He pulled the skin under his chin and removed the ledge of his lower lip. The concept is right: it was accepted by the user.

### Work completed

- **Whole-species staging** ([`place_ref.py`](../../../scripts/content/npc/place_ref.py), frame — [`concept_view.py`](../../../scripts/content/npc/concept_view.py)). The outline of the model is placed on the contour of the concept in whole forms, above 100 mm under the eyes: below - the bottom of the chin, neck and shirt. Scale and shift are not overstepped, but solved: each point of one circuit knows the distance to the other and the direction to it, the step of the least squares is repeated before convergence. Points beyond the limit are not (counted ear, strand, tail, hanged elsewhere); limit is compressed from 12 to 3 mm. The production takes 30 seconds. The scale of the bald model increased by 0,7 % in the second person and 0,4 % in the 3a (hero a black copy, the hero’s head was not reassembled).
- **Scale one, not three.** Three scales reduce the discrepancy more strongly, but go behind the model's ears: the width goes to −0,7 %, and the skull in the face becomes already the concept on the 0,7–1,0 mm to the side. With one scale, the skull in the face lies within 0,7 mm of the concept, only the ears diverge.
- **Last stretch pass** ([`head_outline.py`](../../../scripts/content/npc/head_outline.py), the new `outline` builder step after `solve`). It's two things.
  - *The facets on the model.* Points on each face are measured to the model along the normal face. The tops move along their normal so that the edges lie on the model on average in area. Shift smoothed on the grid: on the face it is close to zero, on the skull it reaches 0,8 mm.
  - *Contour to concept.* Each pixel in our circuit knows the distance to the concept circuit and votes for the nearest vertex near our circuit. The top should move to its average distance towards the contour of the concept, in the plane of view; depth along the view does not specify the contour. The rest of the head follows the stiffness of the same stretch (Amberg): this is the smoothest change that the circuit performs. The head, short in front of the back, stretches out whole, and the bottom of the chin is moved by a piece.

- **The complete model is measured by the same contour** ([`place_face.py`](../../../scripts/content/npc/place_face.py)). Her scale was chosen by the contour of hair above the eyes. With a new head, he came out on 1 % less than on the entire circuit: the hair of the generator is wider than the concept on the sides and the area on the back of the head and over the forehead. The beard layer on the cheeks fell from 3,4 to 2,0 mm, and the beard on the leaf became bristles. Now the scale is taken along the entire circuit above 100 mm under the eyes, with the sides of the beard; a point further than 4 mm from another circuit is considered to stand in 4 mm. Shift still in open face.

Rules of passage appeared on the samples on the second person and on the hero 3a:
- **Eyebrows don't stretch.** On the outline of the concept in the profile, the eyebrows are hairs, they stand above the skin at 3 mm. The stretch there doesn't trust the model, and the contour too. The pixels of the contour at the eyebrows vote for their tops, not for the neighboring ones: otherwise the skin next to the eyebrow swelled up.
- **The fabric doesn't stretch.** Tops closer to 15 mm to the shirt model is not asked, and below 140 mm under the eyes nothing moves. Without this, the skin at the gate went to the contour of the shirt, and the shoulder went away at 12 mm.
- **Ears don't stretch.** The edge puts it `ear_points.py`.  3a 's character has ears on a 9–10 mm concept, and the contour stretches one ear per 5 mm, and the other does not touch the concept.
- **The mouth is in the face, but not in depth.** The corners of the mouth are where the detector put them; the midline points do not hold – this is the profile contour. With the held middle, the lower lip came forward with a dent in the middle.
- **Distances smoothed along the circuit** (6 mm). The average of one peak makes noise by half a millimeter; the head that goes behind each top is wrinkled.
- **The edge shift is smoothed out a lot.** With a small smoothing of the top, the faces went for the small relief of the model, and the face on the clay render was covered with folds.

### What happened

Our contour versus bald concept, mm, in directions (median on the 15°):

| fascis | 0° | 30° | 60° | 75° | 90° | 105° | 120° | 150° | 180° | 210° | 315° | module-average |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| was | −0,3 | −0,7 | −2,0 | −2,5 | −2,6 | −2,6 | −1,9 | −0,1 | +1,0 | −1,1 | −0,9 | 1,31 |
| became | −0,7 | −0,1 | −0,1 | −0,3 | −0,3 | −0,1 | −0,1 | +0,1 | −0,2 | −0,1 | −0,1 | 0,62 |

| Profile | 0° | 30° | 60° | 75° | 90° | 120° | 150° | 165° | 180° | 210° | 225° | 330° | module-average |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| was | −1,9 | −1,4 | −2,2 | −2,4 | −1,7 | −1,1 | −2,3 | −2,0 | −0,9 | −1,9 | −2,5 | −2,5 | 1,74 |
| became | −0,1 | +0,1 | −0,2 | −0,1 | +0,3 | +0,3 | −1,1 | −0,9 | +0,1 | +0,1 | +0,1 | −0,3 | 0,45 |

In the profile on 150° and 165° remained a millimeter: these are eyebrows, their contour – hairs.  0° and 195° face ears, up to 0,9 mm.

Low chin in profile, mm under eyes:

| Behind the tip of the chin, mm | 4 | 8 | 12 | 16 | 20 | 24 | 28 |
|---|---|---|---|---|---|---|---|
| concept | 116,5 | 119,7 | 121,5 | 122,3 | 122,9 | 123,3 | 124,3 |
| was | 113,1 | 115,5 | 116,7 | 117,3 | 117,9 | 120,1 | 121,3 |
| became | 116,7 | 119,7 | 120,9 | 121,7 | 122,3 | 124,5 | 125,3 |

Face line in profile, mm in front of the eyes:

| Height above the eyes, mm | +40 | 0 | −20 | −40 | −60 | −75 | −80 | −100 | −110 |
|---|---|---|---|---|---|---|---|---|---|
| concept | 11,4 | 24,0 | 39,6 | 48,0 | 31,6 | 30,8 | 29,0 | 32,2 | 32,6 |
| was | 9,4 | 22,2 | 38,6 | 47,2 | 31,2 | 28,4 | 24,2 | 31,4 | 31,0 |
| became | 11,0 | 23,4 | 40,0 | 48,6 | 32,0 | 30,8 | 28,0 | 32,2 | 33,2 |

Lower lip (75 and 80 mm under the eyes) was on 2,4 and 4,8 mm behind the concept, was on the 0 and 1,0 mm. The tip of the chin - 33,4 mm in front of the eyes at 33,2 concept, was 31,6. Head width in face at the head, at 80 mm above the eyes: 83,3 mm at 83,1 at the concept, was 74,3.

The edges against the model: on the skull on average in the area of −0,01 mm instead of −0,31. The skin per pass has shifted by 0,44 mm in the median, 1,4 mm at 5 % of the vertices, most under the chin - 4,3 mm. The corners of the mouth in the face remained in place (0,13 mm), the twisted faces of the passage did not add.

White is the outline of the concept, red is the head to step, green is after:

![Contours in face and profile and lower face in profile](outline-face2.jpg)

### Hair and beard after step

The head became larger, the full model stood on it again (the scale of 0,990 instead of the full model 0,984). Numbers to step - in brackets.

| Merca | Steel (was) |
|---|---|
| The layer of hair between the head and the full model, median | 19,8 mm (20,2) |
| Strain layer above the skin, median | 14,5 mm (15,9) |
| Hair contour vs full concept, modulo average: fac/profile | 2,1 / 2,4 mm (2,3 / 2,2) |
| Beard layer: cheeks and jaw / under the chin / chin in front / upper lip, median | 3,0 / 1,3 / 0,6 / 1,7 mm (3,4 / 2,1 / 1,3 / 1,3) |
| Beard hair/mustache/bristles | 14,8 / 1,7 / 2,0 thousand. (15,5 / 1,5 / 1,1) |
| Detector face points on a sheet versus concept: median/jaw/nose | 1,6 / 3,5 / 2,1 mm (1,6 / 4,6 / 1,5) |
| Skin's twisted triangles | 50 (55) |

Under the chin, the layer of the beard became thinner: the skin dropped to a 4–5 mm to a bald concept, and the bottom of the full model’s beard remained where it was. The strands there give 5,6 and 2,4 mm on the 20 and 30 mm behind the tip of the chin  5,6 and 5,2 mm in the concept: the beard is held by the color of the skin map.

The tops of the skin are no longer on the model: on the vault and forehead they are 0,5 mm from her in the median was (the model 0,2). So it is intended: the model are the edges, and the outline is on the concept.

On the left, the concept, in the middle of the assembly to the step, on the right after:

![Concept, before step 3, after](build-face2-outline.jpg)

![Contours on the bald concept, model and indentation of the skin after step 3](shape-face2-outline.jpg)

### Remaining work

- **Hair generator is different shape than on the concept:** wider on the sides on 2–5 mm, the area on the back of the head and above the forehead on 2–4 mm. One scale of the full model does not reduce to the concept of hair and beard. With a scale of one hair, the hair contour was in 1,4 and 1,6 mm from the concept, but the beard on the cheeks was losing layer. Only the outline of the concept, not the model, can return the shape of the hairstyle.
- **The "beard or bristles" rule is on the threshold of noise.** Layer thresholds - 1 and 2,5 mm. The gap of two generations of one face is about 1 mm, and half a percent of the scale of the full model is another 0,4 mm at the jaw.
- **Eyebrows on the contour.** In the profile at the height of the eyebrows, our contour is millimeter inside the concept: there are hairs, and our eyebrows are drawn in the skin map.
- ** 3a hero's head not reassembled.** On a draft copy, the passage reduces its profile from 0,93 to 0,37 mm on average. Her ears in face on a 9–10 mm already bald concept; the passage of the ears does not touch, it is a matter of points of the edge.
- **Neck and facial expressions** — steps 6 and 7. In the game, the second person was not checked.


## Acceptance

- Numbers: `shape.json` - width in the face and facial line in the profile by heights, indentation of the skin in parts of the head, thickness of hair and contour with hair in directions, beard in heights. `outline/outline.json` — bald head contour versus concept in directions before and after the last pass, face against model, skin shift; `reg/place.json` — the outline of the bald model against the concept.
- User’s eye: `likeness.jpg` reconciliation sheet on the concept camera, `shape.jpg` and `outline/outline.jpg` sheet with three contours.

## Log

- 2026-11-12 — second-person measurement; found and corrected the builder error with the old model; pruning-box; written `shape_report.py`; second-person reassembled.  2–7 steps are waiting for the user’s decision.
- 2026-11-12 —  2 step by user decision: stretch over the entire bald head, ears on automatic edge points, the fabric is separated by color. Contour in face - in 0–2,4 mm to the side of the model at all altitudes; second-person reassembled.
- 2026-11-13 —  4 and 5 steps to the user's solution: hair and beard - the layer between the head and the full model, without color thresholds. The full model is placed on the head on the face and the outline of the hair, the tail is in shape, the strands fill the layer. Hair contour – average 2,2–2,3 mm from the full concept instead of the full concept 4,6–6,9; second-person reassembled. Opened: head in profile on 2 mm less than the concept – the frame of the production cuts the theme and back of the head.
- 2026-11-13 —  3 step by user decision: bald and full models are put on the concept along the contours of whole species, the new step of the `outline` assembler puts the edges of the skull on the model, and the contour of the head on the contour of the concept. The bald head contour averages 0,6 mm from the concept in the face and 0,45 mm in the profile instead of 1,3 and 1,7; lower chin dropped to 4 mm to the concept, lower lip came forward at 2,4–3,8 mm; second-person reassembled.
- 2026-11-13 — after step 3, the face inside the circuit remained smoothed: [creases and eyes](likeness.md). The relief of the model now goes to the tops before fitting the contour.
