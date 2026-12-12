# Concept: port tackle

Asset `harbour-rigging`, [plan-sheet](intent.md). Nine port items – their models in Blender according to the concepts of `image_gen` and the measurement of the original. The original mesh lies with a substrate only for reconciliation of dimensions. The dimensions, origin of coordinates and budget of triangles of each model [`data/content/mesh3d-rigging.json`](../../../../data/content/mesh3d-rigging.json) ([`rigging_targets.py`](../../../../scripts/content/mesh3d/rigging_targets.py)). Box and a bunch of boxes - the former goals of the pilot and the market.

## Common to recruitment

One tree, one iron, one rope, one mud and one moss for all the port items (1P4).

- **Tree** — coarsely sawn pine and hewn oak, dark, olive-brown with dampness. No paint. Moss down and on top of the bars.
  - Box board tiles – `crate-tiles` market, `image_gen` accepted with drawers 2026-10-21.
  - Lap and racks - `own_prop_wood_frame` market.
- **Iron and iron** — dark, gray-brown, matte.  0 metallicity: Rusty and dirty iron is almost non-metal ([barrel default](../../2026-10-barrel-from-concept/README.md)). Rust – with leaks under parts (`streaks`), not spots.
- **Rope** — hemp, oh, oh, oh. The bay and the cove are lighter than the stone, like the original. The nets and the slings are darker, the tarred.  `own_prop_rope` market tile (`image_gen`): strands run along the rope, sweep once around.
- **Network** — tiles [`net_tiles.py`](../../../../scripts/content/mesh3d/net_tiles.py). The generator does not give a net with pure alpha, so we draw the network in code, like wax and glass of the market.
  - Node twisted rope, knot at each crossroads, alpha on the cells (alpha test).
  - Network of vorokha - `own_prop_net_heap` tile on the device of the original network: 24 cell, thin twisted cord in two strands with a dark border, weave, coating 64 %. The tile is laid as the original: 1,04 m at a large heap (4,3 cm cell), 0,63 m at a small (2,6 cm). The net of the lower layers, where it is covered by the layer above, is darker (`OWN_PROP_NET_UNDER`, 0,02 / 0,016 / 0,01 against 0,06 / 0,048 / 0,03 at the top) so the cells on top are visible at a dark depth, not on the same light network.
  - Small network of rack canvases: 3 cm, 54 %.
  - The color of opaque teksels is specified by the package: heap 0,036 / 0,029 / 0,019,  0,032 / 0,027 / 0,018 – by the tone of the original networks in the frame.
- **Colour** — measured averages of the original as a limiter (`targets` in `*-atlas.json`). Atlas counts open-face average (`measure_ao`) as market boxes.
- **Moss** — spots on the tops, at the bottom and in the shaded corners (`moss` in `bake_atlas.py`), the proportion of the zone: boxes 7 %, carriage 7 %, barrel and shell 3 %, bar racks 20 %.

## Subject by subject

| Subject matter | Script | What | What's the volume instead of the drawing |
|---|---|---|---|
| box | `crate.py`, `crate-rig.json` | port box, 2 (2026-10-21) variant, without handles | boards, struts, nails |
| pile | `crate_pile.py`, `crate-pile-rig.json` | ten boxes of three sizes on the places of the original boxes, reflected by x | three-tier pile, lid shifted, handles at two boxes |
| smashed-box | [`crate_broken.py`](../../../../scripts/content/mesh3d/blender/crate_broken.py) | same box without a lid and a pen | V-a breach in the end to a quarter of the height, the torn ends of the boards with a zigzag chip 4–12 cm, the board inside |
| harbour | [`rope_coil.py`](../../../../scripts/content/mesh3d/blender/rope_coil.py) | one bay, rope 8 cm | 10,7 winding of the hill 1,8 × 1,9 m with a flat top, outer end on the ground, inner over the turns |
| gun | [`cannon.py`](../../../../scripts/content/mesh3d/blender/cannon.py) | sleeves on the surface, the ship's sleeves | cone, belts, tsapfs under linings, socket, vent 13 cm; step frames, axles, four wheels on checks, wedge under the treasury, tail |
| rope-and-nothing | [`bollard.py`](../../../../scripts/content/mesh3d/blender/bollard.py) | cast-post | octagon plate with bolts, neck and cap, 5 turns of rope 5,5 cm and end to the plate |
| large and small network – **non-set** (original, future line of plan) | [`net_heap.py`](../../../../scripts/content/mesh3d/blender/net_heap.py) | five layers of the network, each smaller than the bottom | original profile: edge on the ground, steep ascent to the plateau at 0,6–0,86 radius, top; the contour is soft and (uneven polar grid); the folds to the edge are extinguished, the sweep of each layer is turned |
| net-stand | [`net_rack.py`](../../../../scripts/content/mesh3d/blender/net_rack.py) | A thick hewn frame on the backing | four racks, paired upper beams with clamps, second tier, communication, rack, crotches, bandages on knots, three folds, spindle rolls and a column with bandages through 0,6 m, hanging ropes |

Places of racks, beams, canvases and rolls of racks, boxes of heaps - on the substrate of the original (`underlay_check.py`, components of the base mix): the number of places and sizes, the tops are not copied.

## Build

[`rigging_set.py`](../../../../scripts/content/mesh3d/rigging_set.py):
- `tiles` — tiles;
- `models` — model Mac;
- `bake --ryzen` —  Ryzen atlases in one application `gq batch`;
- `pack --set rigging-N` — set `content-staging`.

The nets are not baked. The network material has its own tile and its own `materials.json` key, in GLB it has `alphaMode: MASK`, a two-way network. The rack fabrics merge with the baked frame model ([`merge_glb.py`](../../../../scripts/content/mesh3d/blender/merge_glb.py)). Each model is written in [`data/content/prop-models.jsonl`](../../../../data/content/prop-models.jsonl): script, config, target, triangles, atlas and SHA-256 of the issued files.
