# Review packet city-timber/r1-concept-r3/order-1

Stage: concept. Mode: with a reference: image 1 - original (standard), image 2 - candidate.

## Images

- `image-1.png`: standard, preview of original textures, one square each, in the same layout, 1536×1024
- `image-2.png`: candidate, 1536×1024

Coordinates of areas in pixels of these sizes.

## What to check

A leaf of five wood samples. Upper row from left to right: frame bar WOODBEAM_02 (1:2),  WOODBEAM_03 (1:2) shipboard bar, simple WOOD_ORNAMENT_02 (1:4) board, carved board WOOD_ORNAMENT_01 (1:4). Bottom: boards WOOD_01 (4:1). On the standard - the original textures themselves, one square each; the candidate has the same five concepts.

This is the only thing that comes into the admission. Differences of neighboring buildings, earth and sky - finds of the species `context`.

## Preservation checklist

Comparison of 1 and 2 images.

1. The heavy racks and frame beams on 1 and 2 are equally dark, darker boards and plasters next to each other? If not, where is the lighter.
2. On the frame bar on 1 and 2, one narrow iron strip with nails runs across, and the stripes on the visible length are the same?
3. On the frame bar on 1 and 2 long deep cracks along the fiber and damp spots, approximately equally? If not, where less.
4. The ship's horn on 1 and 2 is a reddish-brown, wiped tree with one iron strip?
5. Bruss and boards of light buildings on 1 and 2 - a simple gray-brown tree without patterns and iron?
6. The carved board on 1 and 2 features a pattern of the same pattern - loops over each other in the middle of the board - and a loop of the same size within the range of the same pattern ±25%?
7.  `WOOD_01` boards on 1 and 2 of the same width within ±25% and the same dark olive brown tone?

## Properties of each image

Check each property in each image separately, it is not a comparison.

P1. The beam reads like a hewn tree—fibre, axe marks, cracks—not like bark, stone, or noise?
P2. The iron strip reads like wrought iron on top of a tree, not like a painted strip of paint?

## Allowed deviations

None.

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

- timber frame WOODBEAM_02: brightness Y, saturation, hue: image 1: 0,0203, 0,081, 43°; picture 2: 0,0341, 0,080, 39°
-  WOODBEAM_03 ship timber: brightness Y, saturation, hue: image 1: 0,0454, 0,076, 24°; picture 2: 0,0550, 0,121, 21°
-  WOOD_ORNAMENT_02 simple board: Y brightness, saturation, hue: image 1: 0,0482, 0,073, 34°; picture 2: 0,1056, 0,094, 31°
- carved WOOD_ORNAMENT_01 board: brightness Y, saturation, hue: image 1: 0,0731, 0,100, 35°; picture 2: 0,0852, 0,087, 30°
-  WOOD_01 boards: brightness Y, saturation, hue: image 1: 0,0384, 0,117, 59°; picture 2: 0,0283, 0,113, 57°
- how the candidate is assembled: five separate image_gen concepts, one per texture; the stripe of each is cut in gray fields and reduced to the proportion of the original (1:2, 1:2, 1:4, 1:4, 4:1) one Lanczos as in processing. The bars were already drawn around 1:3,5, so their fiber is stretched across about 1,8 times
- brightness: the average tone is given to the original purpose in processing

## Criteria

silhouette and proportions (`silhouette`), main detail (`main_feature`), curvature and wear (`crookedness_wear`), tone and light (`tone_light`), readability of material (`material`), integrity of the building (`coherence`).
