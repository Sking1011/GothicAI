# Review packet market-house/r3-m14-basement-window/order-1

Stage: ingame. Mode: Blind couple: two frames from the game from one point, one camera and in the same light; which one is new is not reported.

## Images

- `image-1.png`: play-shot, 2560×1440
- `image-2.png`: play-shot, 2560×1440

Coordinates of areas in pixels of these sizes.

## What to check

house by the market, lower city: half-timbered over a stone socket, angle basement-window, noon

This is the only thing that comes into the admission. Differences of neighboring buildings, earth and sky - finds of the species `context`.

## Preservation checklist

Comparison of 1 and 2 images.

1. The upper floor of the front wall on 1 and 2 is divided into fields in one order: window, wall, window, wall, window?
2. Each window on 1 and 2 is a small closed opening with a shutter in the upper middle of its field, and plaster is visible on the sides and bottom of it the window (does not occupy the field entirely)?
   2a. The portion of the field width that the window occupies coincides with 1 and 2 within the limits of the ±25%? Name both meanings.
3. Painted struts and crotches on 1 and 2 are noticeably thinner than the volume corner racks and the belt beam?
4. On 1 and 2, the frame is darker than the filling as clearly: a dark tree on a light field?
5. Fronton on 1 and 2 is broken by the same frame: struts, rigs, tarps?
6. Below on 1 and 2 - a butt of flat layered stones lying in rows, with dark seams? If the stone is larger or more flat, which one is.
7. Above the boot on 1 and 2 is a dark bar, and near the ground - a number of large hewn blocks darker than the boot?
8. The bottom on 1 and 2 is equally darker down and with greenery near the ground?

## Properties of each image

Check each property in each image separately, it is not a comparison.

P1. The filling reads like an old matte limestone plaster, dirty like the original: whitewash with spots, mold under the rigs, streams - not as a clean white wall and not as a speckled or cracked pattern?
P2. The frame and shutters read like a tree with a volume: fiber, edges, a gap at the plaster, and not like flat paint?
P3. Booth reads like stones with thickness and deep seams, not as a flat picture of stone?

## Allowed deviations

No. The user took 2026-10-21 and canceled 2026-10-23: "We have a wall not as dirty as the original. White walls near the houses in the upper quarter, it kind of distinguishes part of the city".

## Rejected defaults

Any of them in the image is a find of a species `default`; please indicate which image.

### Shape and main feature

1. **Reduce and simplify the main detail.**
   - What did we do: the port hut in the first concept window was a small opening 65 × 70 cm with shutters. In the texture, then there is also a small opening, a cross and two shutters.
   - As in the original: a large window - two flaps with rhombic lead glazing in a wide boardboard almost in the whole field.
   - User's words: The "concept has fewer windows than the original design"; "the original window... more, it occupies most of the wall and looks more interesting, more beautiful".
   - Asset and date: port hut, 2026-10-21.
   - Same day correction: Large original window - separate model (line 5a). In the texture of the wall, the original has a small dark opening. Defult remains: the main detail of the building, wherever it is, do not reduce or simplify.
2. **I straighten and clean up the poor.**
   - What did you do: the cabin in the first concept came out smooth and neat.
   - As in the original: the roof slanted, there is a slight asymmetry.
   - Users say: Self-building "is a little more smooth... if we put a lot of these houses flat, then the feeling of a poor neighborhood will disappear.".
   - Asset and date: port hut, 2026-10-21.
3. **The window in the entire width of the field between the beams, the painted beams are thicker than the volumetric ones.**
   - What we did: iteration of the 3 quality pilot.
   - User's words: Windows, "not like windows, but the width between ... beams. The beams are too thick".
   - Asset and date: House by market, 2026-10-21.
4. **I repeat the drawn frame with pure, even geometry and add iron from myself.**
   - What did you do: iron corners on all eight corners of the box.
   - As in the original: no corners, for the entire port one or two forged stripes.
   - User words: "boxes of Counter-Strike".
   - Asset and date: market boxes, 2026-10-21.

5a. **I draw in texture what is a separate model in the original.**
   - What we did: a large window with lead binding was painted in the texture of the hut wall `HAFEN_HOLZWAND_02`.
   - Like in the original: this window is a `NW_CITY_WINDOW_WOOD_OUT_01` model in front of the wall, and in the texture is a small dark window without glass. In the game on the right field, instead of a poor opening, a second elegant window appeared.
   - Reason: did not watch the preview of the original texture and the census of models nearby, judged only on the game frame.
   - Asset and date: port hut, 2026-10-21.

5b. **Replace the local form of the material with a typical.**
   - What they did: the generator in all three roof concepts drew narrow high gontins (about 24 in the row) instead of wide ones (14 in the row 96 × 68 cm) and symmetrical fish scales of slate are twice as large instead of small tiles with slanted tails. On the carved board instead of a column of rings with lilies came out Celtic wicker.
   - As in the original: gontina wider than its height; slate 16 × 18 tiles squared, tails beveled, rows go oblique wave; thread - four rings, a square in the middle, a lily on top and bottom.
   - Source: reviewer R1common assets `city-roofs` and `city-timber`, 2026-10-21. Previously, this default stood in the expected "as a typical fantasy instead of a local form.".
   - How to answer: set the form of the material in the brief number and words of the original, call the typical replacement directly in the `[AVOID]`.
   -  2026-10-22: "Four rings" is misread - that's two eights, line 5c.

5c. **I'm reading the form on a reduced preview.**
   - What did you do: the thread board of the stable `WOOD_ORNAMENT_01` was built in four separate rings, two joints.
   - As in the original: two eights, each one ribbon crossed at the waist, as a sign of infinity; each loop has a dark crevice.
   - Users say, There are "eights in the style of the infinity sign, and you did two circles. Well, it's basically a little thing".
   - Reason: Preview measurement of 64 × 256, and texture 128 × 512. Previews trimmed to 256 px on long side.
   - How to answer: the shape to look in the native size and on the form ×4 (step 0 [pipeline](remaster-pipeline.md)), the course of each thread line to describe the model - where the tape is continuous, where it crosses.
   - Asset and date: `city-timber`, 2026-10-22.

### Material and surface

5. **Less moss and dampness than in the original.**
   - As in the original: in the port the house is more overgrown with moss and from this greenish.
   - User's words: "In the original, there was even more moss... a little greenish hue"; "the concept of the port quarter is that there is constant dampness, moisture, and this should affect all buildings".
   - Asset and date: port hut, 2026-10-21.
6. **Plaster with a pattern of craquelure or lichen.**
   - What did: fitting the part increased the noise of the generator in a pattern that plaster does not happen.
   - Users: The "plaster has no such texture".
   - Asset and date: House by market, 2026-10-21.
7. **The tree is an imitation.**
   - What did you do: the normal tiles were 4 times stronger than needed; the canopy looked like a slab, not sagging fabric.
   - User’s words: Tree is "not a tree at all".
   - Asset and date: market items, 2026-10-20.
8. **A clean grey tree in a warm yard.**
   - What did: adjusted the middle color stretching gray tiles instead of the color of the original boards.
   - Asset and date: market boxes, 2026-10-21.
9. **Bright colored spots on large details.**
   - What did: red or honey boards, which when repeating the texture stand in stripes.
   - How to answer: keep the tone of the boards within the shades of the original. Replaced boards are only slightly browner than neighbouring ones.
   - Source: Market boxes and port hut boards, 2026-10-21. User's comment on boxes; on the hut boards caught Claude in the selection.
9a. **New, clean and even material from parts; flat-piece.**
   - What we did: `ROOF_04` slate, collected by code in 2D, steps by steps:
     - clean new tiles, shadow painted with strokes;
     - straight-line;
     - then flat tiles without thickness, without black areas and without shine.
   - Like the original:
     - the tiles are different, worn, in some places faded;
     - the stains are stained with black and stained with stains;
     - the tiles are thick, under the rows black stripes;
     - wet parts reflect light.
   - User's words:
     - "too new... too clean... looks like a shadow generated and just brushstrokes";
     - "too perfect and too flatly laid out... black moss accumulated between the joints. It gives him the volume";
     - "the tile is still too thin... a centimeter there, or a half";
     - "in the original it seems to be parts ... wet, it reflects the light".
   - How to answer:
     - material from parts to build model ([model](remaster-pipeline.md#материал-из-модели)), thickness to take historical samples;
     - dirt, moss, streams and wet put on masks of shapes, not noise;
     - shine to roughen parts, not film on the entire surface.
   - Asset and date: `city-roofs`, 2026-10-21. The user accepted the model: "it turned out super cool.".

9b. **Flat relief model; volume is judged only in the shadow.**
   - What did: the boards of the `hut-8` port hut were built almost flat: the bend of 4 mm on 30 cm, the edges are rounded on 1 cm. The average slope of the normal card was 5°, and the accepted boards `WOOD_01` it 8°. The footage was taken at noon, when the wall is in the shade, and the map of the normals there is almost invisible.
   - Like in the original: the volume is drawn with light and shadow directly in the texture and can be read in any lighting.
   - Users’ words: "Boards, they seem flat".
   - How to answer: the relief of the part to take historical samples, as thickness (9a). The slope of normals to check with already accepted material of the same kind. The sun is on the wall, morning or evening, and not only at noon.
   - Asset and date: port hut, 2026-10-22.
9c. **I thicken the wear to the edge of the square, and when I repeat one row stands out.**
   - What did they do: on the gable of the `hut-8` hut, moss thickened down the square of texture. When repeated, the lower row of boards above the opening came out darker and different than the rest; the tone of the rows was 52–94 vs. 58–77 in the original.
   - As in the original: all the rows of the pediment are the same.
   - Users said: The bottom "board above the opening on the right became something else...the left had the same boards.".
   - How to answer: in the texture repeating by V, wear does not depend on the height in the square, but goes in shape (slits, overlaps). The tone of the parts is measured by rows and checked with the original.
   - Asset and date: port hut, 2026-10-22.
9d. **Clean whitewash in the lower city.**
   - What did they do: the plaster top `market-house` kept flat and light, on the model adopted on the `house-2`. The average color was the same as the original, but the brightness spread was three times smaller: p10/p90 146/166 vs 115/193.
   - As in the original: whitewashing spots on top of olive soil, black and green mold under the rigs, streams, chips to the ground.
   - Users say, The wall "is not as dirty as the original wall. White walls near the houses in the upper quarter, it kind of distinguishes part of the city".
   - How to answer: the cleanliness of the walls is a sign of the quarter, not the taste of execution. In the lower city, we compare the plaster with the original not only by the average, but also by the brightness and color of the dark and light parts. We put dirt in shape: under the rigs, streams, at the timber.
   - Asset and date: House by market, 2026-10-23.
9e. **Laying of identical parts on a grid.**
   - What did you do: a butt of rounded rectangles with wide seams in even rows; blocks near the ground of the same height, with light embroidery at all "seams - a flat new brick".
   - As in the original: crushed slabs with wedges and lenses, tight, rows break. Blocks are unequal, roughly trimmed, the bed sits tightly in a dark line, lime remained in places in vertical seams.
   - User words: I agree with the reviewer - but... "smoother and more rectangular than the original"; "squats are too good".
   - How to answer: the shape of each part is wrong in itself (narrowing, skewing, chipping), seams and embroidery are unequal in width and safety. Check by the appearance of ×4 of the original.
   - Asset and date: House by market, 2026-10-23.

### Method

10. **I'm driving numbers instead of a whole plan.**
    - What did it do: the iteration of 3 hit the target contrast and detail, but the textures "are painted on the wall".
    - Users say, There is "no single concept, no single design... just textures slapped on the wall.".
    - Asset and date: House by market, 2026-10-21.
11. **I make textures one by one, without a common building.**
    - How to answer: textures of the building - edits of one accepted concept.
    - Asset and date: House by market, 2026-10-21.
12. **Plastered common plaster instead of a module for the seat.**
    - What did you do: the first set took the wall of the house as a "regular plaster".
    - User's words: "garbage".
    - Asset and date: city-1, 2026-10-19.
13. **The scale and direction of the drawing is not like the original.**
    - What did: the picture in 3–4 times smaller, the boards are turned on 90°, the 2,3:1 panel is drawn squarely.
    - Asset and date: city-3, 2026-10-20.

### Expected from other remakes but not yet observed

- Lighter and more saturated than the original, "pure and bright".  Gothic Remake 2019 teaser of the year scolded for "'not feeling like a prison'".
- The light shows more than the original showed. Darkness is part of the plan.
- "Typical fantasy" instead of the local form, like the creatures Gothic Remake.  2026-10-21 was found on materials - line 5b.

## Measurements from code

None.

## Criteria

silhouette and proportions (`silhouette`), main detail (`main_feature`), curvature and wear (`crookedness_wear`), tone and light (`tone_light`), readability of material (`material`), integrity of the building (`coherence`).
