# Concept: Roofs of the city

The original design, which is being tested, is [plan-sheet](intent.md). Here - how the roofs are arranged and how to draw them.

## Construction

- **gonth (`ROOF_01`).** Spruce gontins, about 96 × 68 cm of visible part, nailed to a horizontal crate on the rafters.
  - The end of 2,2–3,2 cm, to the head of the gontine thinner 1 cm. Gontine length in 2,3 series, so each row lies on the bottom and above it the end is a step.
  - Seams run open, between neighbors a gap of 6–16 mm: the tree swells from dampness. Gontins of different widths, places with cracks from the end and broken corner.
  - Where the gontins fell out, you can see the crate: the reiki through the row, so in each dip you can see one. In a big dip with a rake cross stands a rafter, behind them the darkness of the attic. From above in the sinkhole hangs the wreckage of gontine.
  - On the edge of the ramp is a dark wind board, the skate has a skate board.
- **Slate (`ROOF_04`).** Heavy hand-split tiles, 12–22 mm, visible part about 41 × 37 cm, wider than its height, on boardwalk horizontal rows. Seam - arc from top left down to right, steep at the top, at the tail goes to the right. The arc is the convex left edge of the right tile, which lies on the left. The edges are covered with a hammer, on the tails of chipped, at some of the tiles the corner is broken off. The row lies on the row below, so at the edge of each row a step of several centimeters.
- **Inside out (`ROOF_INSIDE_01`).** Hewn rafters 42 cm through ≈4,8 m. They are transversely rare crate: 20 rows of narrow short boards, 12–17 cm with a step of 32 cm, the joint in the junction along the length. Between the boards wide gaps, they can see the inside of the gontine. The upper and lower edges are strapped, heavier than the rafters.

## Materials and ageing

| Texture | Materials | How old it is | Purpose of original tone (Oklab L) |
|---|---|---|---|
| `ROOF_01` | spruce | it is gray, the lower face fades brighter; stains on the front and green border at the lower edges; under each end is a dark, damp stripe with streams, the longest under the joints of the row above; the tree has rotted and darkened; squirrels crack and fall out | 0,418, olive-grey |
| `ROOF_04` | slate | rain-dark; black moss and dirt in the crevices, at the seams and in the corner under the edge of the row; tail-drive; wet spots and raw tiles shine in parts; tail-crack; squirm | 0,377, cold-grey |
| `ROOF_INSIDE_01` | spruce, planks and rafters | squirting, squirting, and squirting; dust-board; waterspots where they flowed; dry, moss-free and glossy | 0,320, dark-grey-brown |

## What is voluminous, what is drawn

- Skates, skates and overhangs - the geometry of the world. Texture does not paint a shadow from the skate and overhang.
- Gaunt, dips, crate in failure, wind board and skateboard - drawn in `ROOF_01`.
- The slate tiles - drawn in `ROOF_04`.
- The rafters, the strapping and the boards of the inside out - drawn in `ROOF_INSIDE_01`, their relief gives the model.

The relief of all three roofs is a map of the normals of their model: the ranks, the bend, the fiber, the edges of the boards and the rafters.

## Texture layout

| Texture | Square | Repeat | Positional features |
|---|---|---|---|
| `ROOF_01` | 2:1, 13,4 × 6,8 m; 14 hunt U, 10 row V |  U and V; in 27% places is a panel on one slope | wind board on the left and right edge (about 3% width), skate board on the upper edge (about 2% height); five failures in the original locations ([plan-sheet](intent.md#main-feature)) |
| `ROOF_04` | 1:1, 6,6 × 6,6 m; 16 tiles on U, 18 rows V |  U and V | no |
| `ROOF_INSIDE_01` | 2:1, 14,5 × 6,4 m; three fields on U, 20 rows of boards V | panel | rafters on U ≈ 0, 0,33 and 0,67, strapping on the upper and lower edges |

## Concept

Slate and shingle - models in Blender ([path](../../../../docs/remaster-pipeline.md#material-from-the-model)). The model gives layout, thickness, shading, masked moss, normal and roughness.
- **Slate** — `scripts/content/slate_bake.py`. The generator six rounds drew fish scales and identical tiles. From the generator - only the surface of the stone (`city-roofs-slate/reference-attempt-1/2`).
- **gonth** — `scripts/content/shingle_bake.py`, with 2026-10-22. The previous shingle was an edit of the `image_gen` concept: the dips came out neat windows, moss - spots of paint. The concept of the shingle - a dummy from Blender, shown to the user 2026-10-22. From the generator - only the surface of the crushed spruce (`city-roofs-shingle/reference-attempt-1/2`).
- **Inside out** — `scripts/content/inside_bake.py`, with 2026-10-22. The measurement of the original showed a rare crate: narrow boards on wide dark slits, rather than solid flooring. From the generator - the same surface spruce.

## Links

- The port rule on dampness - in [plan-sheet](intent.md#district-rules).
- Port hut and marketside house show `ROOF_01` in their footage. The sets of these assets are removed along with a set of roofs (`building_set.py compose`).
