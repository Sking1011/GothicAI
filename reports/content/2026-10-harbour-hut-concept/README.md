# The Hut of the Poor Port Quarter: The Concept of the Building

The second building, made according to the "rule Building before texture" ([docs/content-style.md](../../../docs/content-style.md)).  [market-house](../2026-10-market-house-concept/README.md): Users adopted its house-2 21 textures in October 2026. The cabin was selected by census and game footage: [ B037 measurement, drawings and pictures of the original](../2026-10-harbour-house/README.md). The same design is repeated in blocks B031, B036 partly B035. The original is to understand how the cabin is constructed; the pixel generator does not receive.

![The long side of the hut by geometry](../2026-10-harbour-house/hut-front-geometry.png)

## Building history

A fisherman's cabin in a poor quarter of the port, she is forty years old. They built it cheaply and quickly. Oak frame: heavy struts and strapping, possibly taken from an old ship. Walls - no plaster, pine boards, nailed stalls. Inside one room and hearth, under the roof dry nets. The cabin was never painted. Fixed what was: cracked board was changed new, the gap was hammered with a bar. The sea wind with salt whitened the boards to gray, the dampness gave greenery and black streams. The roof of the shingle has sunk. The house is poor, but alive: they live in it, not abandoned.

There is a house near the market, and the materials with it are common. The oak frame is the same, dark, the same shingle. Only the wall was plastered and whitewashed by the merchant, and the fisherman left the boards naked. The same boards cover the back wall of the house by the market and the lower floors of the "tavern and the Red" Lantern under their plaster (`WALL_03`), so they should fit both buildings.

## The port quarter rule

Users said: "The concept of the port district is that it is constantly damp, moisture, and this should affect all the buildings that are there". This is the general rule for all port buildings, not just for the hut:
- the tree overgrown with moss and a green coating of algae: in the cracks, on the edges, in the shadow of the overflows, on the window sills and horizontal faces; this makes the tree green;
- dampness darkens the ends and bottoms, iron rusts and leaves streams, salt whitens open faces;
- aging is large and is associated with the device of construction (board, slot, nail, flyover), and not small noise.

The average color of the textures remains according to the original purpose (gray-olive-brown, `#4e4837` at the wall): greens give a distribution of moss and plaque, not a general color shift.

## How built

| Part part | Construction | Size, cm |
|---|---|---|
| Plan | one floor, rectangle on the axes of the walls | 900 × 720 |
| Walls | land-to-bear; bottom of the field goes down 50 | 222 overfloor 272 |
| Corner racks, doorway racks | oak, volumetric geometry (`WOODBEAM_02`) | 40 × 40 |
| Top bandage | oak, volumetric geometry | 40 × 44 |
| Roof | gable, shingle (`ROOF_01`), slope near 30°, overhang and skating with a deflection | skate 489 floor |
| End-spinning boards | oak, volumetric geometry | near 30 × 30 |
| Attic farms | two, oak (`WOODBEAM_01`): puff, rack, two scaffolds; I can hardly see it outside | 30 × 24 |
| The long side | two windows and a boardwalk between them; voluminous field-to-field **no** |  234 and 249 windows, boards 338 |
| Backside | one window field, the rest of the board | window 249 |
| End with entrance | doorway between oak racks, on the sides of the board, over the gable | fronton 720 × ≈245 |
| The far end | boardwall and pediment | — |

The main rule: the frame tree is heavy and voluminous, the wall is thin boards. There is no window and boardwalk between the windows. Therefore, the edges of the window texture are ordinary boards that continue the wall, without a painted rack or frame on the edge.

### The wall: `HAFEN_HOLZWAND_01`

- Vertical pine boards, rough sawn, width 22–36 cm, on average 30. The square texture of 3 × 3 m is 10 boards.
- The boards are solid to the full height of the square. The junction along the length is at the edge of the square: on the hut it is hidden by a strap and earth, on high walls a flat row of ends is obtained through 3 m.
- The boards are nailed to two hidden inner rigs, so two rows of wrought-iron nails go through the entire wall.
- Between the boards of the 0,5–1,5 cm gap, behind them is darkness.
- The edges are slightly wavy, some boards have cracks along the fiber.
- The square is repeated on both axes: in the port warehouse it lies on the wall 10 × 9,5 m three times in height. Therefore, there are no horizontal bands of dirt and moss. Ageing changes from board to board, not in height.

### Window: `HAFEN_HOLZWAND_02`

On the hut, the 234–249 × 272 cm field covers almost the entire square of texture. Visible U 0,10…0,95 and V 0,05…0,97, V goes top-down; floor V ≈ 0,80. Below V 0,80, the wall goes into the ground.

- Same boards as in `HOLZWAND_01`, with the same pitch. The edge of the square - regular boards.
- In the middle of the width - the opening is about 90 × 100 cm. The top of the frame on V ≈ 0,17 (185 cm above the floor) window sill on V ≈ 0,55 (75 cm above the floor). The size is taken from the original: on the game frame its glazed opening is about 1,1 × 1,1 m in a boardboard with a width of about 1,9 m. The first concept with a 65 × 70 opening cm the user considered too small.
- Frame of the opening - wide oak boards about 15 cm: a jumper, two joints, a window sill with a takeaway. The frame is a little skewed like the whole hut.
- In the opening a simple wooden cross of two bars, behind it the darkness of the room.
- Two shutters of vertical boards on forged loops, one on each side, are open and lie flat on the wall. Each is about 45 cm wide, the whole group is about 2,1 m and is placed in the visible part of the square. The right shutter hangs slightly crooked on a loose loop.
- Under the windowsill dark streams from the rain, the loops have rusty tracks.

### fronton: `HAFEN_GIEBEL_01`

- Horizontal boards overhead, obsol on the bottom edge. The visible width of the series is about 37 see: 8 rows per square 3 × 3 m.
- The length of the board is about 150 cm, joints in adjacent rows are indiscretion.
- Under each cover there is a deep shadow, on the lower edges in places the remains of the bark. In the shade of the fly, there is a green moss.
- The square repeats on both axes, the rows should coincide at the edges.

### Beam: `WOODBEAM_01`

Same oak as `WOODBEAM_02` at home by the market, slightly lighter and grayer ( `#403935` versus target `#2d2718`). Longitudinal fibre and cracks, one transverse iron band on rivets in the upper quarter. These are the attic farms here and the beams in other buildings in the city.

## Materials and weathering

- **Boards.** Pine, never painted. The front side is bleached by the sun and salty wind until a cold grey-olive. In the fiber and closer to the top under the overhang remains a warm brown. One or two boards per square were replaced later: they are browner and less faded. On individual boards - a green coating of algae, black streams from nails down, dark dampness on the ends. Average wall color ≈ `#4e4837`: medium-dark gray-olive-brown, lighter oak and much darker whitewash at home near the market (`#8c8b77`).
- **fronton.** Same pine boards, slightly lighter walls (`#544f3c`): rain hits them harder, and no earth splashes.
- **Dusk.** Like a house by the market: dark gray-brown, deep longitudinal cracks, faces in the rain silver.
- **Iron.** Dull, rusty streams down.

The surface reads like a tree: fibers, crevices, nails, cracks. There is no small rattle, "noise" and pattern of lichen: all aging is large and associated with boards.

## Concept

![Hut concept, 2 attempt: long side and end with entrance](hut-concept.jpg)

 `image_gen` calls are only in the text of this concept, in a pure (thread empty directory, no files and pictures). On one sheet there are two orthogonal views: a long side with two windows and an end with an entrance and a pediment.

[Attempt 1](hut-concept-attempt-1.jpg) it was checked, but the user did not accept it. The windows came out smaller than in the original design, and the hut - too flat. In the original, the roof sank and slanted, there is a slight asymmetry, and a number of flat huts would lose the feeling of a poor quarter.  2 attempt made on new prompt:
- the horse has sunk and dropped to one end, the cornice is wavy;
- the pillars are slightly littered, the bandage is curved, the pediment is slightly asymmetrical;
- boards of different width and not parallel, the gaps are different, there are inserts and nailed over the slit of the bar;
- windows are larger, in skewed frames, with two shutters and a cross in the opening.

The original PNG and the exact prompts of both attempts lie in the `content-sources/harbour-hut-concept/`.  dev-ubuntu copy verified by SHA-256: 4/4 file matched.

**Accepted by 21 user in October 2026** with a remark: in the original house more overgrown with moss and from this it was greenish. This is the rule of the entire port quarter (see below), so there is more moss and algae in the textures than on the concept.

What does the concept mean for textures:
- boards of different widths, on average about 30 cm: gray, in places with brown replaced boards, uneven cracks, inserts, rows of nails;
- boardage, no stripes in height;
- windows in a skewed oak frame with two open shutters and a cross, around the board;
- the pediment of the boards is covered with bark on the edges, the rows are not quite smooth, moss in the shade of the overflow;
- heavy dark oak frame with iron linings, the same as the house by the market.

The game won't show that:
- **The curvature of the house.** The sown skate, wavy cornice and blockage of racks in the game is set by the geometry of the hut itself: the measurement shows the slopes of the 26,5–31,6° stingrays and uneven cornice. Textures add irregularity to boards, frames and shutters.
- **Rotten ends of boards by the ground.** The bottom of the field on the hut goes into the ground, and `HOLZWAND_01` repeats in height on high walls, so there are no ragged ends in the textures. The boards go all the way through the square.
- **Height of the wall.** The concept wall is higher (about 2,75 m vs. 2,2 m above the floor). For textures, it doesn’t matter: the square of `HOLZWAND` — 3 × 3 m, and the hut field occupies it almost entirely.
- **The window's high.** The window in the texture is measured: the top of the frame on V ≈ 0,17, the window sill on the V ≈ 0,55.
- **Roof, racks, straps.** It is a separate geometry with its own textures: `ROOF_01` and `WOODBEAM_02` are already accepted in the world house-2. The concept shows them only for the integrity of the house.

The user rules or accepts. Textures `HOLZWAND_01`, `HOLZWAND_02`, `GIEBEL_01` and `WOODBEAM_01` are then derived from the accepted concept in the same thread as edits of its image. `WOODBEAM_02`  `ROOF_01` is already accepted in house-2 and does not change.

Processing - as in house-2: color by materials (boards - according to their goals, a common set of amplifications for `HOLZWAND_01`/`02` and pediment, oak window on `T_oak` through a mask), without fitting the parts and Marigold. In-game check-ups - photos of the same hut B037 (`harbour-hut.bench`): original | ours.
