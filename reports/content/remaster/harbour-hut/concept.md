# Concept: The Hut of the Poor Port Quarter

The concept of the building, both attempts of the concept and the user’s decision on them [hut concept report](../../2026-10-harbour-hut-concept/README.md) (PR #367). The original design, which is being tested, is [plan-sheet](intent.md).

What has changed since the adoption of the concept (the decision in the [journal](decisions.md)):
- A window in texture is not a small opening with shutters, as on the concept, but a large window of the original: two flaps with a rhombic lead binding in a wide boardboard (`HOLZWAND_02`, attempt to 4);
- moss and green plaque more than on the concept: the rule of the port quarter about constant dampness.

## Textures

With the `hut-4` (2026-10-22) set, all four textures are built by the model in Blender ([model](../../../../docs/remaster-pipeline.md#material-from-the-model)), not by editing the concept `image_gen`.  `image_gen` leaves only the surface of the tree. The layout - in original size and on the form ×4 (`original_view.py`).

| Texture | What it's portraying | Layout | Positional features |
|---|---|---|---|
| `HAFEN_HOLZWAND_01` | ten standing stone boards 25–42 cm with wavy edges and slits 0,8–2,4 cm; slackboard; nails on two hidden rigs, one or two per board | square 3 × 3 m, repeat by U and V | gap original u 0,068 … 0,996; foot-land v 0,84; overhang |
| `HAFEN_HOLZWAND_02` | the same boards and a small dark window of the original: the upper board, the window sill, two joints, the inner shutter of six boards | as in `HOLZWAND_01`, the field 2,34–2,49 × 2,72 m is visible | window u 0,345–0,627, v 0,283–0,56; large lead window - `NW_CITY_WINDOW_WOOD_OUT_01` model, stage 2 |
| `HAFEN_GIEBEL_01` | eight rows of wide boards overlapping, each lower edge with obosh goes a long uneven arc and stands above the bottom board on 2,3–6 cm; shadow-edge | square 3 × 3 m, repeat by U and V | edges on v 0,156 … 0,955, joints on u 0,59, 0,435, 0,545 – like the original |
| `WOODBEAM_01` | rough-hewn dark gray-brown beam of farms, short cracks along the fiber, forged strip on two nails | face 0,5 × 1 m, stretched along the bar |  v 0,219–0,266 strip, u 0,16 nails and 0,81 |
