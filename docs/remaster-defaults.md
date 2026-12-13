# Rejected defaults

A list of things that Claude and the image generator slide into themselves and that the user has already rejected. It is inserted verbatim into the concept prompt and into the reviewer’s package: Anthropic advises to name specific templates, because the general "don’t do it in a formulaic way" only changes one default to another ([research](../reports/content/2026-10-remaster-research/README.md)).

Replenishment order ([pipeline](remaster-pipeline.md)): each user's refusal on the gate or a comment on the view is added here in a separate line. In the line – what did the user’s words, as in the original, the asset and the date do. Lines are not removed; if the user changes his mind, it is added to the line.

## Shape and main feature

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

5d. **I build a model in detail and don’t check if it works like a thing.**
   - What did you do:
     - the cap of a wide fireplace came out in the game with a flat plate: its shell was turned inside out, and the engine cut off the sidewall;
     - the corners of the opening are stuck with oblique stones instead of a cut corner;
     - the carved belt hung a fringe strip in front of the cap and went beyond its edges;
     - the rains were baked on the masonry in the house, and the seams came out lighter than the stones;
     - the pen, hinges and bolts of the plate doors stood in one line and were read with a crossbar through the entire door.
   - Like in the original: the cap is volume, its sidewall is visible, and the belt around it; octahedral.
   - User's words: "The chimney has become a flat surface of some kind. Please pay attention to the logic of what is happening".
   - How to answer: before shooting, go through each subject with questions like "what is it made of, how does it work, what is supported, where is the smoke and water from?". Check that each closed part looks outward: `scripts/content/mesh3d/blender/volume_check.py` counts the volume sign of each part. In the game, compare the volume with the original from the side angle, not only from the front.
   - Asset and date: `city-hearth`, 2026-10-31.

5e. **I adjust the physical phenomenon to the original numbers.**
   - What did: the water in the boiler was selected to the average color and the brightness of the original water, although the original has a picture on an opaque disk; the transparency only came when the user asked.
   - The water is painted on the lid because in 2002 it was impossible to do otherwise; it's a limitation, not a design.
   - The user said, We "don’t need to make water close to the original, we need to make it close to reality.".
   - How to respond: water, fire, smoke, light, reflections and wear do as in life by means of the engine and check with reality; original check only the design ([original spirit, contemporary performance](remaster-pipeline.md)).
   - Asset and date: `city-hearth`, 2026-11-01.

5f. **I take the angle and place of details from the concept picture.**
   - What we did: on the three concepts of the torch, the belt was at the middle of the baton instead of two-thirds; on the baton tilted to 17° instead of 24°, although both numbers were in the brief. The list of preservation was written on the frames, and the second support of the komla, closed on them with a baton, did not get into it.
   - Like in the original: belt on 0,65 length, tilt 24,4°, two pins - all this is in the mix.
   - Source: reviewer R1 and-measure, `wall-torch-model`, 2026-11-14.
   - How to answer: angles, places of details and their number to take from the measurement of the mesh to the plan sheet, and not only from frames; model to build by measurement, concept - for the nature of the material. The number of corners in the brief generator does not hold: do not chase it for the angle.
   - Asset and date: `wall-torch-model`, 2026-11-14.

## Material and surface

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
   - Boundary: default on material tone, not light. The warm wood and the light of the house in the actual roof failure are not, although the original paints the failure in black: blackness there is (light in texture, 2026-11-02, [`city-roof-volume`](../reports/content/remaster/city-roof-volume/README.md#decision-on-the-gut-of-failure)).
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
     - material from parts to build model ([model](remaster-pipeline.md#material-from-the-model)), thickness to take historical samples;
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
   - Where it ends: the editing of the original (`market-15`) layout of blocks - the layout of the original. The reviewer found 9e from the original, and the user accepted the set. It should not be more exact than the original, and to "fix" it is already a retreat.
   - Asset and date: House by market, 2026-10-23.

9f. **The concept of the subject is lighter than the original.**
   - What did you do: all four concepts of the 1 wave set "kitchen and hearth" came out lighter than the original. Colors in the brief were given numbers, but these are average textures, not frames: iron is lighter by 40–67 %, stones are 1,5–2,4 times. background is bright.
   - As in the original: Edda's cauldron in the shade is almost black (`#0E1114`), firestones `#2D241F`.
   - Source: reviewer R1, `city-hearth`, 2026-10-31. Previously, this default was in the expected ("lighter and richer than the original").
   - How to answer: in the brief, give the tone of the subject as seen in the scene, and ask for a dark picture of the low key. Background to make dark gray, not light. The color of the model still sets the atlas on measurements; concept is judged by form, but reviewer measures and tone.
   - Asset and date: `city-hearth`, 2026-10-31.

## Method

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

14. **I write a list of preservation from memory, not from the original frames.**
    - What did: in the plan sheet of the tackle port, the bay of rope is described "by a flat spiral,"the heap of the "net is a flat heap"; the models are built with these words.
    - As in the original: both are hills. The bay is across and above 131 × 56 px versus our 120 × 42, scattering-dome with a height of 0,43 m.
    - Source: M acceptance3, moderation, 2026-10-30.
    - How to answer: each item on the save list is checked against the original frames in the game and with the substrate (`underlay_check.py`) to the model; form to describe the numbers of the relation (height to diameter), not adjectives.
    - Asset and date: `harbour-rigging`, 2026-10-30.

## Expected from other remakes but not yet observed

- Lighter and more saturated than the original, "pure and bright".  Gothic Remake 2019 teaser of the year scolded for "'not feeling like a prison'".
- The light shows more than the original showed. Darkness is part of the plan.
- "Typical fantasy" instead of the local form, like the creatures Gothic Remake.  2026-10-21 was found on materials - line 5b.
