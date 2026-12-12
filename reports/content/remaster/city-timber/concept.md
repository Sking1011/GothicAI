# Concept: City tree - beams and boards

The original design, which is being tested, is [plan-sheet](intent.md). Here - how the tree is arranged and how it is drawn.

## Construction

- **`WOODBEAM_02` — lamb-bar.** The edges are cut with an axe, fiber along the bar. The beam dried and cracked: three long cracks for the full length. Where the crack is dangerous, the bar is pulled by a forged strip on two nails.
- **`WOODBEAM_03` — ship-bar.** A tree with a reddish tint, wiped with hands and ropes, one forged strip.
- **`WOOD_ORNAMENT_02` — slab-and-bar.** Sheds, small buildings, structures of fishermen. No iron or jewelry.
- **`WOOD_ORNAMENT_01` — plank.** The pattern is carved into the thickness of the board: two eights, a square in the frame between them, a lily on top and bottom.
- **`WOOD_01` — wide-floor boards and flooring**, about 18 cm, the gaps between them.

## Materials and ageing

| Texture | Materials | How old it is | Purpose of original tone (Oklab L) |
|---|---|---|---|
| `WOODBEAM_02` | oak | darkens almost to black; dampness with spots, green coating at cracks and stripes; vent; rusty-flowing | 0,274, pristine |
| `WOODBEAM_03` | pine-pine | wiping out to a reddish shine on the fiber, darkens in cracks | 0,361, darned |
| `WOOD_ORNAMENT_02` | spruce | silver and gray-brown, small cracks, dirt in them | 0,371, grey-brown |
| `WOOD_ORNAMENT_01` | spruce | light weathered surface, dark grooves of thread | 0,428, grey-white |
| `WOOD_01` | spruce | dark olive boards, damp green spots | 0,348, pristine |

## What is voluminous, what is drawn

- Stacks, beams, masts and boards - geometry. Texture does not paint shadows from neighboring details.
- Cracks, axe marks, strip and nails, carvings - drawn. The relief gives a map of the normals from the albedo, weakened (`relief`), so that the hewn bar is not read by bark.

## Texture layout

| Texture | Square | Repeat | Positional features |
|---|---|---|---|
| `WOODBEAM_02` | 1:2, 0,5 × 3,4 m | strip along V (60%), panel (32%) | stripe on V ≈ 0,22–0,27, two nails; full-length cracks |
| `WOODBEAM_03` | 1:2, 1,2 × 7,4 m | strip V | stripe on V ≈ 0,71–0,76, two nails |
| `WOOD_ORNAMENT_02` | 1:4, 0,45 × 3,7 m | strip V | no |
| `WOOD_ORNAMENT_01` | 1:4, 0,39 × 3,3 m | strip V | two eights on the ≈0,2 length of the board, in the middle of the board |
| `WOOD_01` | 4:1, 2,75 × 0,54 m | strip and panel U | three-board V |

## Concept

One `image_gen`-list: five orthogonal samples next to each other, in their proportions - frame bar with strip, ship's timber, simple board, carved board, floor boards. Textures - edits of this sheet in the same thread.

Texture review R2 they are stained, stained, and stained with a slender, straight, and parallel sleeve. With 2026-10-22, the tree is built by the model ([path](../../../../docs/remaster-pipeline.md#material-from-the-model)), the texture concept is a bar of Blender. One is the frame timber:

![slutty WOODBEAM_02](WOODBEAM_02-blockout.jpg)

Edge of the beam in the proportions of the texture: tes axe, fiber, pockets along the fiber, erased ribs; cracks of the original in measured places up to 5,5 cm; forged-strip. On the right is a wall of such bars, stretched along, as in the game.

The other four are by the same builder of `timber_bake.py`, each by the size of its original:

![Boats of ship's beam, simple and carved board, boards](timber-four-blockout.jpg)

- ship's bar: tes softer, three short cracks, rusty strip low, on v 0,72–0,76;
- simple board: sawn spruce, dark line along the entire length, bitch;
- carved board: lily, eight, square in frame, eight, lily. Eight is one ribbon crossed at the waist, like ∞; inside the loops of the notch with a dark sickle on the left, outside on the right black sickle. The tapes stand between soft grooves. The first version with four separate rings (preview 64 × 256) is converted into a new version `timber-7`:

  ![Carved board timber-7: a bar in oblique light and albedo](carved-eights-blockout.jpg)

- boards: three boards with gaps at the joints of the original, knots, cracks.

## Links

- Port hut and marketside house show `WOODBEAM_02` in their footage. Their sets are removed along with a set of wood (`building_set.py compose`).
- `WOODBEAM_01` (the dark oak with the strip of) the hut remains in the hut asset: it stands only on the huts.
