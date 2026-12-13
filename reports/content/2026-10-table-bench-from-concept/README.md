# The table and shop on the concept in Blender

The third and fourth subjects of the new path of the stage 2, 20 october 2026 year after [barrels](../2026-10-barrel-from-concept/README.md) and [drawer](../2026-10-crate-from-concept/README.md). The way is the same: original → idea → concept `image_gen` → model in parts → your atlas → test bench. The table is set up in play. The store is not yet substituted: this is a MOB model, and the GLB bootloader replaces only static ones `.3DS/.MRM` (`Resources::implLoadMeshMain`).

![Table and shop](table-bench.jpg)

## Original

[`prop-survey.cpp`](../../../scripts/content/mesh3d/prop-survey.cpp) now reads and models (`.ASC/.MDL`): all attachments and soft-skin meddling are taken into account MDL. Just numbers again.

**Tablet** — `NW_CITY_TABLE_PEASANT_01`, 44 triangle, 52 copy.
- Texture - atlas `OBJ_CITY_TABLEPEASANT_01` 512², used 14%.
- The average color of the tree is linear 0,0407 / 0,0300 / 0,0221. 7% dark gray texels (0,0212 / 0,0207 / 0,0153) – iron.
- In the game (copy of 20448 in the house by the harbor, by candlelight): thick countertop on a deep tsarga, four spaced tapering legs, iron stripes at the junction of legs and tsargas.

**Shop** — `BENCH_NW_CITY_01.ASC`, MOB, 64 triangle, 43 copy.
- Two textures: seat - floor boards `NW_CITY_BODENDIELEN_01`, average 0,0611 / 0,0578 / 0,0321, grey-olive. The pillars are the wall `NW_MISC_STRONG_STONEWALL_01`, 0,1012 / 0,0694 / 0,0330.
- In the game (copy of 20649 at a wooden wall): a thick slab on two squat supports.

The bench supports are stone, and the pilot was waiting for a wooden frame. Therefore, the areas of the store are redefined in the settings: `OWN_PROP_STONE_PIER` with the group `STONE`.

## Concepts

Fresh Codex threads with `image_gen`, text only, four types. Registered: `mesh3d-pilot-table-v3-{34,front,side,top}` and `mesh3d-pilot-bench-v3-{34,front,side,top}`.

Improvements to the original design:
- **table-top** — table tops with end boards and nails, tsarga, spaced legs, iron stripes at the joints, lower bars at the ends;
- **shop-side** — seat of two thick boards on pillars of hewn stone in garment, an iron bracket on each board above each pillar.

The table concept below the target. Table assembled by target: height 0,9 m.

## Models

General details are made in [`parts.py`](../../../scripts/content/mesh3d/blender/parts.py): board, tapering timber, stone, G-corner, strip, nail and export with details numbers. The box is assembled by the same module; his GLB matched to byte (`4ee56b61…`).

- **Tablet** — [`table.py`](../../../scripts/content/mesh3d/blender/table.py) + [`table.json`](../../../scripts/content/mesh3d/blender/table.json):
  - countertop: 5 boards on 6 cm between two end boards, under it a dark substrate covering the slits;
  -  20 cm, 6 cm;
  -  12 → 9 cm, collapse 5,1°. Concept asks for 8°, but legs would go beyond bbox target; angle is considered;
  - pole-bar;
  - on each leg two iron stripes with nails in the middle of the tsarga. Under the top of the tabletop they were not visible.

  **390 triangle**, bbox precise, GLB `e28b66ff…`.
- **Shop** — [`bench.py`](../../../scripts/content/mesh3d/blender/bench.py) + [`bench.json`](../../../scripts/content/mesh3d/blender/bench.json):
  - two stone pillars of three rows in bandage (2 × 3 and 1 × 2 stone), seams on 1 cm, dark solution inside;
  - two boards on 9 cm;
  - four brackets bent along the edges of the board.

  **552 triangle**, bbox  0,2 mm, GLB `e2d7d7d7…`.

Both assemblies are deterministic.

## Atlases

[`table-atlas.json`](../../../scripts/content/mesh3d/blender/table-atlas.json):
- 2048²;
- table-sized;
- the table is in the house, so there is no algae: a new setting `algae` = 0.

[`bench-atlas.json`](../../../scripts/content/mesh3d/blender/bench-atlas.json):
- **seat** — flat-tile;
- **stone** —  1 `city-3-nw-city-stonewall-02` step material, uneven stones in solution. At 0,4 scale, its small stones were repeated on our rocks and looked like a cork; at 0,15, each stone shows a piece of the surface of one. The weak spot remains: you need a hewn stone material without seams, a separate task;
- **iron** — barrel-hoop.

## In game

Table on test bench `own-mesh-table`: same house, same candle. Census: table, barrel and box general (index replaced `content-staging/mesh3d-props-atlas/`).
- Countertop boards, end boards, tsarga, spaced legs and stripes are read.
- Candle and books are on the tabletop: its top at its former height.
- The original is a nearly complete dark box. Under our table you can see the floor as if under the real.
- Candletop 0,18 vs. 0,21 in the original, darker on 14%.

The store in the game can not show until the downloader can not replace the model MOB. This is work in the engine: replace the model's mesh, saving its nodes the (points where they sit NPC).

## Next steps

-  GLB bootloader for MOB models - bench, chest. The solution and task for the engine, separately.
- Material of hewn stone without seams for stone parts.
