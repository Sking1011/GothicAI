# The concept box in Blender

The second subject of the new 2, 20 October 2026, after the [barrels](../2026-10-barrel-from-concept/README.md). The way is the same: original → idea in words and numbers → concept `image_gen` → model in parts in Blender → your atlas → test bench in the game.  3D neural networks were not used.

![Concept, Blender and Game](crate.jpg)

On top is a concept and model with its own atlas: the 3/4 view and the long facet. Below is one frame of `own-mesh-crate` booth on Ryzen: the original and our box. The barrels in the right frame are also ours, both items in the same index.

## Original and conceived

[`prop-survey.cpp`](../../../scripts/content/mesh3d/prop-survey.cpp) — a small decoder against ZenKit, as `target-measures.cpp`. It only displays the numbers: where are the 105 copies of `NW_HARBOUR_CRATE_01` in NewWorld and the average color of the Texels used by the mix. What the original showed:
- **Geometry:**  12 triangle box, 1,2 × 1,0 × 1,0 m.
- **Textures:** side - `NW_HARBOUR_WOODCRATE_01`, top and bottom - `_02`, both 512². The detail is just drawn.
- **Colour:** on the area of visible faces the average linear RGB 0,0588 / 0,0482 / 0,0244. 22% lantern (R ≈ G). In the frame, it's a weathered tree on the top, not iron.
- **In game** ( `own-mesh-crate` test bench, row of boxes two meters from)the barrel: a deaf dark box, on each face of a frame of bars, inside the board. Top grey.

The idea of the original left: frame and boards. Improvements:
- real boards with slits instead of painted;
- forged G-shaped corners on all eight corners, two nails per corner;
- nail board-end;
- one-light-replaced board;
- wet-down.

## Concept

Fresh Codex thread with `image_gen`, text only. Four types: 3/4, long face, short face and top; types of faces - editing the first image. They're on the register as `mesh3d-pilot-crate-v3-{34,front,side,top}`. Transparency check for flat views reduced to 10% transparent pixels: the face fills the canvas, only a free edge is needed. For the 3/4 species, the threshold is the same, 30%.

The concept is longer than the goal, roughly 1,5:1. Box assembled to target, 1,2:1. Numbers of details removed from the concept: 6 boards on the side faces, 7 on the lid, a frame of 4 bars, a light third board at the bottom on a long edge.

## Model

[`crate.py`](../../../scripts/content/mesh3d/blender/crate.py) customized [`crate.json`](../../../scripts/content/mesh3d/blender/crate.json):
- **Bows of frames:** 9 × 2,5 cm.
- **Boards:** 2 cm, width ±12%, slits 6 mm. Each board is slightly protruding or recessed, up to 2 mm.
- **Dark box behind the cracks.**
- **Corners:** G-shaped plates 12 × 6 cm, thickness 4 mm. Each plate is divided into two convex faces, otherwise triangulation fills the inner corner.
- **Nails:** trihedral hats, sunk into a tree at 1 mm, without a base.
- **Edge and floor:** on the common edge, the edges do not overlap - the edge takes the edge with the highest priority: the top, then the ends, then the long ones. Down is not under construction; the sides reach the floor, the box stands on the ground.

Bottom line: **1410 triangle** from 1500, 174 parts, bbox matches target. The open edges of the 306 are exactly the base of the 102 hats hidden in a tree; no more open ribs. Assembly is deterministic, GLB `4ee56b61…7cdb63c`.

## atlas

[`bake_atlas.py`](../../../scripts/content/mesh3d/blender/bake_atlas.py) with [`crate-atlas.json`](../../../scripts/content/mesh3d/blender/crate-atlas.json):
- The tone is now taken from the part number of the `_part` attribute that writes `crate.py`. The barrel has corner sectors left.
- atlas 2048², because square several times the barrel. With 1024 and 4 samples, the tree was noisy and pixelated: the atlas accounted for about 2 pixels per centimeter, and the tiles had them 27.
- Color, coarseness and normals baked with 16 samples per pixel, this smooths out the fine fiber of the tiles. Baking on Mac — 92 s
- Wood - tile of barrel rivets raised to the box measurement: gain around 4–5 through channels. Contrast γ 1,3.
- The original has no iron, so the corners and nails took measured barrel hoop iron from the same port set.
- `pack_prop.py` it gives two keys, `OWN_CRATE_HARBOUR_WOOD` (`WOOD`) and `OWN_CRATE_HARBOUR_IRON` (`METAL`), to one key DDS. Before 2026-10-20 correction, all facets of GLB were in the wood material;  624 is now a wood face and 786 iron.

The barrel is overbaked with the same code (16 samples) and lies with the box in the general index `content-staging/mesh3d-props-atlas/`. Census of both frames: both meds and both atlases replaced.

## What you see in the game

- Boards, slits, frames, corners and boards cover read. Original in the same place - a dark box with lines drawn.
- Our box is a little lighter than the original. Front edges in the frame - 0,0121 and 0,0050 vs. 0,0107 and 0,0039, on 13–28% lighter. Top - 0,0080 vs 0,0047: it looks up to the sky and is bleached out when baked.
- The nails at the ends of the boards from this distance are almost invisible.

## Next steps

- User - evaluate the box and barrel in the game; whether they are connected to the shared content, he decides.
- Other Pilot Items: Table, Chest and Shop. The chest is MOB with a lid and animation, it needs a separate conversation about downloading.
