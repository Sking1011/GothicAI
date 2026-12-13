# The original idea: Wall torch: model and heat of the head

Asset `wall-torch-model`. Sources:
- original footage - noon at "the Red Lantern," 1 m front and side, 3 m (`~/.local/share/gothic-ai/remaster/wall-torch-model/original/`, cutout — [original.jpg](original.jpg));
- geometry – measurement of the `OW_MISC_WALL_TORCH_01` (mesh scalar numbers, 13.11.2026);
- native-size texture — `MOMEBRAZIER.TGA` 256², `OBJ_CITY_STREETLAMP_01.TGA` 512 × 256.

The original frames are not provided to the generator. Fire, light and soot of the torch - a separate work, [note-up](../wall-torch/README.md).

![Original: side and front, 1 m, noon](original.jpg)

## What is this thing and where is it standing

- Most frequent fire in the game: 145 pieces one mesh. Xardas Tower - 23, temple in the lands of the trolls - near 50, monastery - 11, crypt - 9, in the port alone, at the entrance "to the Red Lantern".
- The same thing hangs in the tower of the magician, in an ancient temple and above the door of a port brothel. So it's a common item without jewelry and without a place-bound stick: a club that was stuck in the holder and set on fire.
- The player sees it at night with 1–8 m, often from the bottom and side: a dark slash from the wall and a fire at its end. On a day with 1–3 m, you can see the thing itself.
- The "Red Lantern" torch hangs on a dark bar above the door, next to the forged bracket of the signage. Colors of neighbors in the frame: `#60462B` bar, `#453422` half-timbered rack, plaster `#968D7E`.

## Main feature

- **A thick baton burning from the thick end.** Length 80 cm. The thickness grows from 7 cm at the kom to 13 cm at the burning end (at the corners of the hexagon), the ratio 1,8.
- **Slope** 24° from the vertical, the burning end from the wall.
- **Burning part** — upper third, 25 cm above the iron belt: black, charred, end cut with blunt point. The heat at the end is drawn in texture by an orange-red transition; end taken from the red "coal" square of the atlas.

From the game distance reads the silhouette of "thick oblique club" and a light iron belt on a dark tree.

## Silhouette and proportions

- Dimension 16 × 76 × 45 cm: height 76 cm, removal from the wall 45 cm.
- The club is a six-sided prism, 46 triangles. Iron – 88 triangles. Totally 134.
- Iron belt with a serrated lower edge - at 0,69 length from the com (55 cm). The second, smaller denture belt - on the very complex.
- The support is two, both are hexagonal pins from the wall: long under the upper belt (30 cm from the axis of the baton to the wall) and short at the kom (10 cm). The second is visible only in the measurement: on the frames it is closed by a baton, and in the first entry of the sheet (up to 14.11.2026) there was one support.
- The flame of the original stands in 31 cm from the beginning of the coordinates of the mesh, the light in 36 cm.

## Original features by intent and constraints

| Damn it | Class class | Action |
|---|---|---|
| Thick club, expanding to fire | design | we maintain length, thickness and ratio 1,8 |
|  24° slope from the wall | design | preserve |
| Six flat faces, 46 triangles | restriction | corn-tree elbow-face |
| Iron belt with prongs on 0,69 length and belt on the komb | design | we keep the place and the serrated edge; belt thickness |
| Supports - two pins from the wall, at the belt and at the com | plunder | both remain in their places; we make them the thing that holds them: how a pin is driven into a wall and what covers a baton |
| Black charred top third | design | preserve; charring - relief, not pouring |
| The heat at the end is drawn in texture | plunder | the "End of the Dead" plan is preserved; we make a real model glow |
| Almost black wood, in the shot `#191614` | plunder | the tone is dark, like the original; fibre and resin are read under the light |
| Texture 256², common brazier | restriction | atlas |
| The flame stands on the end like a candle | restriction | flame envelops the burning part ([concept](concept.md#flame-on-the-head)) |
| Nothing but wood and two belts: no cloth, no baskets | design | option A, keep it; fabric and basket - proposed deviations B and B |

## Ambiguities resolved by our own design

- **What's burning.** The original has a baton on fire. In life, only resin burns so much - a pine soaked in bait. Reading the club like a resinous pine: split end, splashed resin.
- **Why the teeth.** In texture, it's a saw-like edge of a strip. Read like a forged strip with cut-out teeth: a simple decoration of a blacksmith, it also holds the tar sludge.
- **What pins hold a baton.** In the original, they're against it. We have an upper belt, a ring at the end of a long pin: the baton narrows downwards and itself is wedged in the ring with a thick end upwards, hence the cone. The short pin at the koml is forged along with the lower belt and holds the slope: without it, the club would swing in the ring.
- **Like a pin sitting in a wall.** Wrought-forged crutch driven into a timber or masonry seam.

## Contrasts to preserve

- Rough but formidable: it is a club, not an elegant lamp.
- It is a little iron, but it is simple, but it is hard.
- Same everywhere: do not adjust to the port (moss, salt) - the same thing hangs in the dry tower and in the temple.

## District rules

- G1G2G3 [art-bible](../../../../docs/khorinis-art-bible.md#rules-of-the-quarters) - for all places: dark warm palette, everything old and made by hand, the darkness does not brighten.
- P4 "iron is not enough" - for the port; the torch has two belts and two pins, no more iron is added.
- The dampness rule P1 we do not use torch: a thing common to dry and damp places, and fire dries it.

## Preservation checklist

1. On 1 and 2, one thick wooden baton about 80 cm long that expands towards the burning end?
   1a. The ratio of thickness of the tree at the upper belt to thickness in the komla coincides within the limits of the ±25 %? Original 1,7 (12 and 7 cm). Measure by wood; waist-waist-free. Name both meanings.
2. The slope of the club from the vertical to 1 and 2 coincides within ±5°, the burning end from the wall? The original 24°.
3. The iron belt covers the baton about two-thirds of the length of the komla (0,69 ± 0,08) on 1 and 2?
   3a. Belt has a jagged edge?
   3b. There's a second, smaller belt on the komla?
4. Two supports: a pin from wall to baton at the upper belt and a short pin at the komla, without a patterned plate, chains and bowl?
5. Part above the belt - burning: charred, black?
   5a. The burning part on 1 and 2 is made the same way? Permitted Derogation (accepted by 14.11.2026): in one of the images, she is a winding of pikes and rags in resin under the wire, without an iron basket, no wider than 15 cm; on the other, the tree burns. This difference counts as "yes".
6. The tone of the baton during the day is almost black brown (in the frame of the original `#191614`), iron is lighter than wood and dull?
7. The size coincides within ±10 %: height 76 cm, removal from the wall 45 cm?

## Properties of our frame

P1. The club is read by a hewn tree: round, with uneven edges and fibers, not a prism.
P2. Iron is read wrought: the strip and teeth have thickness, traces of a hammer are visible, there is no shine.
P3. You can see how the thing works: what the pin holds in the wall and what holds the baton.
P4. The burning end smolders itself: the heat is visible in cracks and without flames, in the daytime in the shade.
P5. The flame begins on the sides of the burning part, not over the end: there is no gap between the head and the fire.
P6. At noon in the tree there are no holes in solid black: the relief is read.

## Deviations

- **Paragraph 5a, winding.** The top third of the baton is wrapped in tar and rags and tied with wire; the original tree burns. Why: This is what a torch looks like in modern games, the head gets volume and heat between turns. Consent of 14.11.2026 user on the list of three concepts: "B. Winding".  5a reviewer checks the winding, not the lack of it.

Not selected: "A Smolje" (no retreats) and B "Basket" (forged basket instead of belt).

Each departure is recorded with the line: what we change, why, the user’s consent to the date and his words.
