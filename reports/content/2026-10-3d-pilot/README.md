# Pilot's objectives and concepts 3D

> **2026-10-20:**  3D generators are no longer in use; the pilot’s goals remain targets for the models that Claude builds in the world Blender.

The pilot was launched by the user 2026-10-20  [stage-line 2](../2026-10-3d-generators/README.md#pipeline). Five numerical goals and two concepts are ready for TRELLIS.2 / TRELLIS. The choice of option remains with the user.

![Five items, 1 variants and 2](concepts.jpg)

Dimensions - meters in space glTF: X reflected, +Y up, centimeters divided by 100. Dimension order: X × Y × Z (width × height × depth). Frequency: The number of visual instances in all `NEWWORLD.ZEN`, not just in the city. Full accuracy, allowed model files and future material keys [mesh3d-pilot.json](../../../data/content/mesh3d-pilot.json).

| Subject matter | Visually | Type | Dimensions, m | Triangles/budget | Copies |
|---|---|---|---|---:|---:|
| Barrel | `NW_HARBOUR_BARREL_01.MRM` | static MRM | 0,798436 × 1,107830 × 0,798436 | 60 / 1500 | 150 |
| Box | `NW_HARBOUR_CRATE_01.MRM` | static MRM | 1,200000 × 1,000000 × 1,000000 | 12 / 1500 | 105 |
| Tablet | `NW_CITY_TABLE_PEASANT_01.MRM` | static MRM | 2,000000 × 0,900000 × 1,200000 | 44 / 3000 | 52 |
| Chest | `CHESTBIG_NW_NORMAL_LOCKED.MDS` → `.MDL` |  MOB model, closed `S_S0` | 0,842117 × 0,774676 × 0,648678 | 66 / 3000 | 43 |
| Shop | `BENCH_NW_CITY_01.ASC` → `.MDL` | model MOB, bind pose | 2,000000 × 0,500209 × 0,756460 | 64 / 3000 | 43 |

| Subject matter | bbox_min, m | bbox_max, m | Origin inside bbox, shares X/Y/Z |
|---|---|---|---|
| Barrel | −0,398563; −0,558895; −0,400131 | 0,399873; 0,548935; 0,398305 | 0,499179; 0,504495; 0,501143 |
| Box | −0,600010; −0,499990; −0,499990 | 0,599990; 0,500010; 0,500010 | 0,500008; 0,499990; 0,499990 |
| Tablet | −1,000010; −0,449990; −0,599990 | 0,999990; 0,450010; 0,600010 | 0,500005; 0,499989; 0,499992 |
| Chest | −0,418043; 0,000005; −0,297961 | 0,424074; 0,774681; 0,350717 | 0,496419; −0,000006; 0,459336 |
| Shop | −1,000000; −0,000054; −0,378126 | 1,000000; 0,500155; 0,378333 | 0,500000; 0,000108; 0,499863 |

`origin_in_bbox = (0 − bbox_min) / (bbox_max − bbox_min)` on each axis: 0 is the lower boundary, 1 is the upper. In static objects origin near the center, in MOB - at the base; squatting 0–1. Bbox is considered to be the vertices of full detail, triangles - for all submesh.  MOB takes into account the hierarchy and binding of parts; the chest has a single frame closed `S_S0`. The root displacement of the selected chest is zero. Difference between bbox barrel and saved barrel bbox PR #309 less 0,00000004 m.

The barrel, drawer and table are designed for subsequent game substitution; the box and the shop are only checking the shape.  `WOOD` / `METAL` zones describe future materials: rivets/boards/supports and hoops/cuffs/mounts. `materials.json` they're not yet complete.

All ten English prompts are saved in [register](../../../data/content/registry.jsonl), records `mesh3d-pilot-<id>-v1/v2`, `kind: concept`. Proportions are given by words, meters and attitude X:Y:Z; palette and wear follow [style-book](../../../docs/content-style.md). The generator received only text, without original names, images, geometry or pictures. Tool — `image_gen.imagegen`; internal model/version and seed they're not open revision and seed — `null`, UTC written down by each concept.

PNG saved by byte in `~/.local/share/gothic-ai/content-sources/mesh3d-pilot/`, copy — `dev-ubuntu:~/gothic-ai/content-backup/sources/mesh3d-pilot/`. All right 10 SHA-256 match. Proportion of fully transparent pixels (`alpha=0`) — 31,52–71,38%; visible object (`alpha≥128`, the threshold of the style bible) does not touch the edges. Inconspicuous noise alpha=1 persists in the original bytes. For two barrels, one repeat with a wide field is made; the remaining eight concepts were received from the first call.  12 calls, no further laps.

 `sh scripts/content/mesh3d/check-concepts.sh` — **110 passed** on Mac, without GPU, network and archives.  C++20 and `uv` are required PATH. The interpreter can be selected through `PYTHON`; if he or she has a system `python3` no pytest, script runs itself `uv run --offline --with pytest --with pillow --with numpy python -m pytest` cache-dependent. With an empty cache, the check clearly ends with an error without contacting the network. First general launch: 109 passed, 1 failed due to identical ID in fixture; corrective — 110 passed. The real numerical decoder is separately assembled against ZenKit and measured all five originals. [measure_targets.py](../../../scripts/content/mesh3d/measure_targets.py) repeat; [concepts.py](../../../scripts/content/mesh3d/concepts.py)  PNG, CLI causes old `backup-sources.sh`, `sheet` reassembles JPG from constant sources.  3D models and Blender processing are among the following tasks.
