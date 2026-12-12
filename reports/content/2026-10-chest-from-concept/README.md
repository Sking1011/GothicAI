# The concept box in Blender

The fifth subject of the new 2, 20 October 2026, after the [barrels](../2026-10-barrel-from-concept/README.md), [drawer](../2026-10-crate-from-concept/README.md), [table-shop](../2026-10-table-bench-from-concept/README.md). First item with movable part: chest - model MOB with two attachments, the lid is animated. The way is the same: original → idea → concept `image_gen` → model in parts → your atlas → test bench.

![Concept and model](chest.jpg)

Top row: concept: 3/4 and three orthogonal views made by editing it. The bottom row is our model with baked satin. Last frame - the cover is open on 35,2°, as in animation `S_S1`.

## Original

`CHESTBIG_NW_NORMAL_OPEN.MDS` → `.MDH` + `.MDM`, 9 copy NEWWORLD. Numbers shot by ZenKit, geometry and textures of the original were not transferred anywhere.

- Nodes: root `BIP01 CHEST_BIG_0` with a matrix diag(−1, 1, −1), i.e. with a rotation on 180° around Y.  `BIP01 CHEST_BIG_1` lid – child of the root with transfer (0; 50,10; 29,58) cm. Hero point — `ZS_POS0`.
- Two rigid attachments: the housing (28 triangles) and the cover (24), soft-skin no. Dimensions in bind pose — 84 × 77,5 × 59 cm hull height 50 cm.
- Animations only move the node of the cover. In `S_S0` it is closed, in `S_S1` it is turned on 35,2° around its axis X. Bind pose coincident `S_S0`: the root is turned on 0,35° less, the difference is no more 0,3 cm. Therefore, GLB is set in bind pose, like a (bench user decision).
- The axis of the loop is the beginning of the node of the cover, in the space of the model (x; 50,10; −29,58) see: top edge of back wall. In Blender, it is the y = 0,2958 line m z = 0,5010 m, in front of the chest looks in −Y.
- One texture `OBJ_CITY_CHESTALL_01` 512²; middle color of the tree - linear 0,0471 / 0,0273 / 0,0124, iron (4% texels) — 0,0164 / 0,0161 / 0,0121 (`prop-survey`).
- `CHESTBIG_NW_NORMAL_LOCKED` it's different: four attachments, he has his own lock `BIP01 CHESTLOCK`. He needs his GLB.

## Concept

The concept of the `mesh3d-pilot-chest-v2` pilot is based on text and numbers. Three orthogonal species (`-front`, `-side`, `-top`) are made by editing it in a fresh thread Codex. In the prompt only text: dimensions, cover on the hinges at the back, three stripes, lining in front, without a hanging lock. Species and prompts are recorded in the registry, PNG is stored in `content-sources/` and in backup on the dev-ubuntu.

From the views read the details:
- corner racks and 4 horizontal boards on each wall;
- arch cover: lower belt and 8 arc board;
- on the ends of the lid - a thick arched rim of segments, inside it a drowned shield;
- three lanes through the lid with rivets, the two extremes continue on the body at approximately 17 cm;
- square-sided patch with a turnkey slot hangs from the front edge of the cover;
- rear-loop.

## Model

[`chest.py`](../../../scripts/content/mesh3d/blender/chest.py) + [`chest.json`](../../../scripts/content/mesh3d/blender/chest.json) detail [`parts.py`](../../../scripts/content/mesh3d/blender/parts.py). Target is written directly in the settings (`goal`): this chest is not in the pilot's kit.

- **Two GLB nodes by attachment names:** `BIP01 CHEST_BIG_0` — body, hinges, body strips, nails of racks; `BIP01 CHEST_BIG_1` — cover, cover strips, lining. The new `finish_nodes` function in `parts.py` writes each set of parts by a single object, and the old `finish` calls it with a single node.
- **The cover lies entirely in front of the axis of the loop and above it:** axis not less than 4,4 mm. Therefore, when turning on 35,2°, it does not enter the body: after turning, its lower point is 4,8 mm above the axis. Both numbers are scripted in `metrics.json`. Loops - hexagonal pins exactly on the axis, they turn in place.
- **Internal facets** — inside, bottom, bottom of the lid – get their `OWN_PROP_WOOD_INNER` zone to color twice as dark as wood. When baking, the lid is closed and the AO inside is almost black; the separate zone does not allow it to pull the average color of the exterior tree.
- **You can't see through the cracks.** The slits of opposite walls are kept no closer 1 cm from each other. The boards of the lid and rim on the seam sit directly on the body. Checking rays through the chest on X and Y with a step of 1 mm - 0 lumens. The first assembly gave 5 clearances: light stripes on the render.
- **No matching visible faces.** Every second segment of the lid rim is already at 3 mm on each side (`rim_step`), the wall boards end at the pillars, the bottom is raised by 1 mm. Before 2026-10-21 editing, the ends of the neighboring segments lay in the same plane, and on the render there were black wedges at the joints ([journal](../../../docs/own-content.md#plan-and-log)).

  ![Before and after: the black wedges at the rim joints disappeared](chest-coplanar.jpg)
- **1209 triangle** on a budget 3000: the 442 case, the cover 767. Open edges 129 = 43 nail cap × 3, no other. bbox — within 1 cm: loops protrude backward at 8 mm, top below target at 4 mm.

## atlas

[`chest-atlas.json`](../../../scripts/content/mesh3d/blender/chest-atlas.json): 2048², wood and iron tiles - like a bench, color - according to the measurement of the chest, without algae.  `bake_atlas.py` has a setup `nodes`. With it, GLB objects are baked into one atlas, and then divided again into the same named nodes. Without it, the script works as before.

- 2 material of the atlas: `OWN_CHEST_NORMAL_WOOD` (`WOOD`, 728 faces) and `OWN_CHEST_NORMAL_IRON` (`METAL`, 481 facets). It is already baked with correction of indexes of materials from `main`. The first baking before it gave all the facets to the tree: the texture is the same, but the sound and physics of iron would be wooden.
-  37%: Smart UV 's sweep gives many small islands.
- `pack_prop.py` collects the `content-staging/mesh3d-chest-atlas/` content root with the key `CHESTBIG_NW_NORMAL_OPEN`.

![Open cover and rear view](chest-open.jpg)

## Checks

- After taking out `finish_nodes`, the box, bench and table were reassembled: GLB matched to byte (`4ee56b61…`, `e2d7d7d7…`, `e28b66ff…`).
- Zone coloring and Cycles render of closed and open chest viewed. The lid rises around the back edge, the lining goes away with it, inside a dark tree.
- Substitution in the game - loader of several attachments MOB and test bench `own-mesh-chest` on Ryzen, separately.

## Next steps

- The board "after repair" on the concept is light; we have lighter 35% (`light_part`), but it is almost invisible in the render. If you don’t see it in the game, raise it to 1,6–1,7.
- `CHESTBIG_NW_NORMAL_LOCKED`  `CHESTBIG_NW_RICH_*`: Your goals and your nodes (`ZM_CHESTMEDIUM`, `BIP01 CHESTLOCK`; a rich chest width of 120 cm).
