# Seamless world: measurements and streaming plan

Research from 2026-10-30. Question: Is it possible to OpenGothic hold Khorinis (`NEWWORLD`), Mine Valley (`OLDWORLD`) and Yarkendar (`ADDONWORLD`) in one space, without loading screens, and load the world in a stream, not the whole. Irdorat (`DRAGONISLAND`) remains a separate world, there sail on a ship. The game code in this PR does not change: here only measurements, analysis and plan.

## Summary

- **It's possible, and the shape of the landscape has nothing to do with it.** Landscape Mesh – The Cheapest Part of Loading. The 64 m (`chunks/<x>_<z>.glb`) pieces read are packaged for GPU and are converted into a Jolt collision over ~1,2 with Mac and ~1 with on Ryzen. Khorinis loads ~10 with Mac and ~5 with Ryzen. The rest of the time is spent on objects of the world, starting scripts with the insertion of ~1050 NPC and (on Mac) textures.
- **Streaming objects, NPC and textures, not just the earth.** Textures of the remaster working set in Khorinis already occupy 302 MB against 92 MB of the original, ×3,3, and this is the main growing memory item.
- **Worlds are built around a single origin of coordinates** and overlap by ±450–900 m. The valley can be placed south of Khorinis along the pass so that dense pieces do not intersect: shift (+240, −15, −872) m. Only the backs of mountains, 57 pieces, ~22 thousand triangles intersect, and the heights at the junction diverge by ~15 m. Pass will have to be stitched: this is the main detail of the world, you need the consent of the user (questions below). The portal’s fairground is blocked by Khorinis, it is placed separately, ≥1,3 km to the east, and the portal remains a teleport within the world.
- **The main blockers are not graphics, but the logic of "entry into the world".** These are `STARTUP_*`/`INIT_*`/`B_ENTER_*`, dubbed characters on worlds (`DIEGOOW`/`DIEGONW`, 37 instances `*_NW`), save format with one world name and NPC, which only go on a loaded collision.
- **The first step is streaming one `NEWWORLD` piece by piece, without merging worlds.** Logic (vob's, objects, NPC, plot) remains in the memory as a whole, only heavy representation is streamed: the landscape interferes with GPU, collision, visuals of objects and NPC, textures. Then the first step does not affect the save, scripts, or protocol.
- **Evaluation:**  1 step (Khorinis streaming) – ~40–60 person-days; the merging of three worlds on top of it is ~35–60, plus crosslinking (5–15 days of visual work) and run-through of chapters. This is the sum of the rows of the blocker table, the uncertainty is big.

## Measurement method

 [`load-probe.patch`](load-probe.patch) is not included in `main`. He writes the `[loadprobe]` line to the game log at each loading stage. In the line - stage time, time from the beginning of the session, process memory (`resident`, and on Mac `phys_footprint`, which includes Metal memory), GPU memory and texture (counters number, bytes in format and mipam, load time).

- **Memory GPU.** On Mac, it's `MTLDevice::currentAllocatedSize`. On Linux, this is the sum of the `vkAllocateMemory` allocator's live Tempest: allocator pages, not exact bytes of resources. Therefore, the absolute GPU numbers on two machines are not compared, only sets and worlds on the same machine are compared.
- **Stages.** `GameScript` (VM and `GOTHIC.DAT`), reading the world data (`vobs/waynet/bsp/rooms`), reading pieces of mesh, packaging the landscape for GPU and creating `WorldView`, static Jolt physics, fabric creation of vob's, `WayMatrix::buildIndex`, dialogues, player `initScripts` (`STARTUP_*`/`INIT_*`, NPC), a in the change of the world - preservation of the departing world and restoration of the visited.
- **Regimes.** Normal Mode: Landscape and physics are built in two streams in parallel, as in a game.  `OPENGOTHIC_LOADPROBE_SERIAL=1` mode builds them in turn to spread memory through stages.
- **Scripts.** [`loadprobe-idle.bench`](loadprobe-idle.bench): new game in the world of `WORLD=…` and 5 with standing. [`loadprobe-chain.bench`](loadprobe-chain.bench): Khorinis → Yarkendar → Valley → Khorinis regular change of the world.
- **Sets.** "The" original runs with `OPENGOTHIC_CONTENT=` and `OPENGOTHIC_TEXTURES=`. "The" remaster is a `working-8`: 30 of its materials (105 MB) and 394 textures of `hd-textures` (224 MB on disk).
- **Machines.** Mac — M1 Pro, Metal, `BENCH_HOST=local`. Ryzen — 3950X and RTX 3080, Vulkan, `BENCH_HOST=ryzen RYZEN_BENCH_CLASS=quiet`.  `RelWithDebInfo` build, 800×600 window, single-print base.
- **Repeats.** One round at a time, after the heat. The first run after assembly on Mac is called "cold" and shown separately. The probe's raw lines and summary CSV lie in [`measurements/`](measurements/).

## Measurements

### Part-time loading, warm start, MS

New game, normal (parallel) mode. Landscape view packaging and physics are two streams in parallel, " so the total is less "than" the sum of the columns `initScripts`. The column "view of the landscape" includes loading the textures of the landscape, the column "vob's" - the creation of objects and the finalization of movable objects.

**Mac.**

| Peace, set | VM | world-wide | sack-piece | packaging | landscape | physics | fabric | vob'you | pathologic | dialogue, player | starter | **total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Khorinis, original | 190 | 366 | 661 | 202 | 718 | 344 | 115 | 2 232 | 1 040 | 406 | 3 318 | **9,1** |
| Khorinis, remaster | 196 | 574 | 672 | 158 | 1 895 | 275 | 114 | 2 562 | 710 | 329 | 3 191 | **10,3** |
| The Valley, the original | 253 | 94 | 248 | 28 | 459 | 61 | 0 | 1 688 | 137 | 378 | 2 259 | **5,5** |
| Valley, remaster | 486 | 76 | 210 | 28 | 584 | 62 | 0 | 2 484 | 141 | 349 | 2 248 | **6,6** |
| Yarkendar, original | 126 | 146 | 540 | 154 | 508 | 295 | 0 | 1 768 | 116 | 340 | 1 734 | **5,3** |
| Yarkendar, remaster | 192 | 194 | 443 | 110 | 725 | 241 | 0 | 2 132 | 148 | 367 | 1 844 | **6,1** |

**Ryzen.**

| Peace, set | VM | world-wide | sack-piece | packaging | landscape | physics | fabric | vob'you | pathologic | dialogue, player | starter | **total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Khorinis, original | 106 | 299 | 508 | 222 | 272 | 324 | 33 | 700 | 796 | 210 | 1 878 | **4,9** |
| Khorinis, remaster | 115 | 302 | 537 | 222 | 297 | 335 | 35 | 722 | 794 | 207 | 1 896 | **5,0** |
| The Valley, the original | 110 | 90 | 165 | 41 | 150 | 75 | 0 | 396 | 136 | 212 | 1 095 | **2,4** |
| Valley, remaster | 111 | 80 | 110 | 40 | 92 | 76 | 0 | 366 | 135 | 211 | 1 038 | **2,1** |
| Yarkendar, original | 110 | 146 | 439 | 150 | 263 | 282 | 0 | 453 | 116 | 210 | 851 | **2,6** |
| Yarkendar, remaster | 106 | 132 | 376 | 145 | 192 | 280 | 0 | 437 | 116 | 209 | 779 | **2,5** |

- **Khorinis loads ~9–10 with Mac and ~5 with Ryzen.** Valley and Yarkendar - 5–6,5 with Mac and 2,1–2,6 with Ryzen.  Mac adds 0,6–1,2 (with texture,) Ryzen adds nothing noticeable.
- **Pieces of Mush, Packaging and Physics** are occupied by Mac 1,2–1,4 s, by Ryzen ~1 s The rest is divided (Mac, Khorinis figures):
  - creation of vob's: 2,1–2,5 s  2331 subject, 996 interactive objects, static mesh, light, sound and fabric;
  - starting scripts: 2,5–3,3 s This is the 1053 NPC insert with their models and textures;
  - textures: 0,9–2,5 with totality at all stages;
  - `WayMatrix::buildIndex`: 0,7–1,0 s Time goes down for each ~3000 point (`adjustWaypoints`) and can be counted once in the database.
- **Cold start** — first launch after assembly, Mac, original, Khorinis: **17,1 with**, of which 7,8 s - landscape view creation. It never happened again. Most likely, this is a compilation of Metal pipelines with an empty cache **(guess, profile not taken)**.

### Partial memory

Mode in turn (`SERIAL`): process memory and GPU increase at each stage, MB. Footprint  Mac includes both CPU and GPU because the memory is shared. Before the world loads, the process already takes ~130 MB footprint, VM scripts add ~78 MB.

**Mac**, growth stage, MB (footprint / Metal):

| Peace, set | world-wide | sack-piece | packaging | landscape | physics | vob'you | slug-free | starter (NPC) | **ending** | **peak** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Khorinis, original | +79 | +102 | +72 | +102 / +99 | +28 | +178 / +33 | -244 | +152 / +24 | **712 / 225** | 776 |
| Khorinis, remaster | +76 | +133 | +73 | +203 / +201 | +28 | +190 / +59 | -231 | +229 / +105 | **946 / 437** | 946 |
| Valley, remaster | +7 | +54 | +4 | +79 / +72 | +6 | +102 / +37 | -66 | +191 / +71 | **619 / 252** | 619 |
| Yarkendar, remaster | +19 | +84 | +45 | +161 / +150 | +28 | +107 / +48 | 0 | +154 / +69 | **840 / 337** | 840 |

**Ryzen**, growth stage, MB (footprint / Vulkan):

| Peace, set | world-wide | sack-piece | packaging | landscape | physics | vob'you | slug-free | starter (NPC) | **ending** | **peak** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Khorinis, original | +45 | +31 | +51 | +67 / +128 | +28 | +111 / +0 | 0 | +69 / +128 | **982 / 788** | 982 |
| Khorinis, remaster | +45 | +48 | +42 | +58 / +128 | +23 | +121 / +128 | 0 | +78 / +128 | **970 / 916** | 970 |
| Valley, remaster | +9 | +10 | +2 | +24 / +0 | +8 | +70 / +0 | 0 | +100 / +128 | **820 / 660** | 820 |
| Yarkendar, remaster | +16 | +38 | +37 | +43 / +0 | +35 | +44 / +128 | 0 | +66 / +0 | **876 / 660** | 876 |

On Ryzen, the numbers are rougher. The allocator Vulkan takes memory pages over 128 MB, so the GPU column is stepwise. RSS  Linux does not drop when the whole block is released: glibc holds the released block. The memory separation is therefore taken with Mac, and Ryzen confirms the order of values.

- **A complete disturbance of the world in memory is temporary.** It is read in its entirety, then it is built from a GPU package and collision, and at the end of `World::World` is released: in Khorinis −230…−245 MB. The loading peak is therefore higher than the desired. When streaming pieces of this stage will not be.
- **Landscape on GPU in Khorinis:** 36 MB of slugs (747 200 vertices, 2,24 million indices) and 60 MB of textures in the original or 160 MB in the working set.
- **Static collision Jolt cheap:** +28 MB in Khorinis, 0,25–0,36 s
- **NPC.** Starter scripts add +150 MB in the original and +230 MB in the workset. Differences - textures NPC: 13 MB vs. 94 MB.

### Original and working set of remaster

New game, normal mode. Textures – Everything that the texture cache uploaded per session.

**Mac.**

| Peace | setup | texture | textures, MB | loading of textures, with | footprint finally, MB | GPU finally, MB | total loading, with |
|---|---|---:|---:|---:|---:|---:|---:|
| Khorinis | original | 925 | 92 | 0,9 | 687 | 225 | 9,1 |
| Khorinis | master-master | 986 | 302 | 2,5 | 890 | 437 | 10,3 |
| valley | original | 748 | 68 | 0,8 | 521 | 162 | 5,5 |
| valley | master-master | 754 | 157 | 1,3 | 629 | 252 | 6,6 |
| jorkendar | original | 692 | 96 | 0,7 | 748 | 216 | 5,3 |
| jorkendar | master-master | 715 | 224 | 1,3 | 896 | 337 | 6,1 |

**Ryzen.**

| Peace | setup | texture | textures, MB | loading of textures, with | footprint finally, MB | GPU finally, MB | total loading, with |
|---|---|---:|---:|---:|---:|---:|---:|
| Khorinis | original | 925 | 92 | 0,1 | 1 016 | 660 | 4,9 |
| Khorinis | master-master | 986 | 302 | 0,2 | 1 049 | 916 | 5,0 |
| valley | original | 748 | 68 | 0,2 | 823 | 660 | 2,4 |
| valley | master-master | 754 | 157 | 0,2 | 830 | 788 | 2,1 |
| jorkendar | original | 692 | 96 | 0,2 | 905 | 660 | 2,6 |
| jorkendar | master-master | 715 | 224 | 0,2 | 906 | 788 | 2,5 |

- The working set covers mainly the city of Khorinis and 394 textures `hd-textures`. But he already triples the memory of the textures of Khorinis and doubles it in the Valley and Yarkendar.
- Texture loading time on Mac increases from 0,7–0,9 to 1,3–2,5 s On Ryzen, textures for any set are loaded for 0,1–0,2 s, and the load time from the set does not change.
- If the remaster goes worldwide with the same density of textures, their volume will become the main memory item. Then streaming textures (visibility in pieces plus distance mipas) will be needed even without the merger of worlds.

### Three worlds in a row in one session

Working set, `loadprobe-chain`: Khorinis → Yarkendar → Valley → Khorinis again with a regular shift of the world. "Download" - from shift request to the end `initScripts`.

**Mac.**

| Step | world | loading, with | preservation of the departed, MS | recovery, MS | starter scripts, MS | new textures, MB | footprint, MB | GPU, MB | NPC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Khorinis | 9,7 | 0 | 0 | 3 426 | 302 | 943 | 437 | 1053 |
| 2 | jorkendar | 6,4 | 671 | 0 | 1 308 | 67 | 1 337 | 541 | 512 |
| 3 | valley | 5,0 | 300 | 0 | 1 561 | 37 | 1 408 | 566 | 714 |
| 4 | Khorinis | 6,6 | 195 | 537 | 857 | 0 | 1 598 | 597 | 1047 |

**Ryzen.**

| Step | world | loading, with | preservation of the departed, MS | recovery, MS | starter scripts, MS | new textures, MB | footprint, MB | GPU, MB | NPC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Khorinis | 5,0 | 0 | 0 | 1 923 | 302 | 1 013 | 916 | 1053 |
| 2 | jorkendar | 2,0 | 221 | 0 | 538 | 67 | 1 233 | 1 044 | 512 |
| 3 | valley | 1,4 | 98 | 0 | 756 | 37 | 1 154 | 1 044 | 714 |
| 4 | Khorinis | 3,6 | 108 | 572 | 649 | 0 | 1 351 | 1 044 | 1047 |

- **Cash texture is never released.** After the three worlds, all three are in memory: +302, +67, +37 MB. The game already seems to live in a common world.
- **The Abandoned World is Keeping a Serialized Block** in memory: Khorinis 9,75 MB, Yarkendar and Valley by ~4,6–4,7 MB. Khorinis' block record takes 0,67 s, freeing the world 0,2 s. Return to Khorinis: Restoration of 0,54 s, repeat `initScripts` without `STARTUP` 0,86 s
- **Footprint after the circle, 1,6 GB on Mac and 1,35 GB on Ryzen.** The change of the world to Ryzen takes 1,4–3,6 s, to Mac — 5–6,6 s. Memory growth is a consequence of the cache of textures and the fact that the allocator holds the released (the same phenomenon as in the case of the [growth-report RSS](../2026-10-19-rss-growth/README.md)).

### What does it mean for "all loaded at once"

If you just glue the three worlds together and load them whole, you get the sum of the stages ~21–23 with Mac (workset, warm start) and ~9–10 with on the first stage Ryzen. Footprint  Mac – around 2 GB, peak higher due to temporary wholemesh. On machines with 16 GB, this fits, but the load is twice as long as the current one, and each next quarter the remaster adds memory. So the plan starts with streaming.

## What's stopping me from merging worlds

Detailed analysis with references to lines - in [`blockers.md`](blockers.md). Dimensions and intersections count [`tools/`](tools/) scripts by world base: `ext2.py` writes triangles by pieces in [`measurements/*_tric.json`](measurements/), `overlap.py` looks for shifts without intersections.

**Coordinators.**

| Peace | piece | triangle | X, m (p1.p99) | Z, m (p1.p99) | point-of-way |
|---|---:|---:|---|---|---:|
| NEWWORLD | 403 | 473 502 | −135..868 | −361..435 | 2959 |
| OLDWORLD | 429 | 87 963 | −619..588 | −415..402 | 1408 |
| ADDONWORLD | 371 | 331 888 | −462..355 | −297..358 | 1510 |

- **Passage.** The `NW_2_OW_ORETRAIL` trigger and the `START_OW_ORETRAIL` point give the Valley shift (+240, −15, −872) m, it is (+4, −14) a piece. The thick chunks (≥200 triangles) do not intersect. Common chunks 57These are the backs of the mountains on both sides 12 002 triangle NW and 10 234 OW. The heights at the junction diverge by ~15 m.
- **Abandoned mine** — second-entry. Its points give a shift, which on 250 m over Z diverges with the shift of the pass: there is a teleport or ~250 m of tunnel.
- **jorkendar.** Shifting the portal (+779, +48, +315) m gives 51 the intersection of dense pieces, so you can not put it. Without intersections, the Yarkendar stands at +1344 m by X (on dense chunks) or at +2176 m (on all) when the Z shift to +5 chunks. Portal on the plot of the magical, geometric connection is not needed.
- **Dimension of the common world** —  X −0,8…+3,3  Z −1,5…+1,35 km. The accuracy of float does not interfere: at 3 km, the step of float32 in centimeters ~0,03 cm  Jolt ~0,24 mm, and the render is already counting relative to the camera.
- **Names** hardly conflict.  waypoint's are only `TOT` and `START`. The triggers, the muvers, the interactive objects and the BSP sectors have no matches.

**Blockers and evaluation.** Assessments – in man-days for an engineer who knows the code. Phase " C – One World Streaming, 1 Step. Phase "M:" The merging of worlds.

| Blocker | Where in the code | What to change | Phase | Evaluation |
|---|---|---|---|---|
| The world lives as one solid mesh: the pieces stick together when reading | `worldbase.cpp:13-76`, `worldchunks.cpp:614`, `world.cpp:116-189` | Pieces as a unit in a random: table of pieces, residentity manager | S | M, 5–8 |
| GPU-landscape – one `PackedMesh` with common SSBO meshlets and BVH | `graphics/mesh/landscape.cpp:11-38`, `worldview.cpp:12-16` | Package per piece, two-level BVH or list reassembly; frame-up | S | L, 8–12 |
| Static collision is one `landscape` body with global triangle numbering | `physics/dynamicworld.cpp:749-805`, `physicvbo.cpp:430-462` | Body on a piece, material and sector by pair (body, triangle), water and fabric by pieces | S | L, 8–12 |
| Vob'everything is created, with light, sound, particles and messes | `worldobjects.cpp`, `world.cpp:177-178` | Logic is resident, visuals and light streamed in a piece; objects and movable objects in the unloaded piece sleep | S | L, 8–12 |
| Faraway NPC walk full `MoveAlgo` radiantly Jolt | `worldobjects.cpp:256-325`, `movealgo.cpp:1093,1579-1594` | Out-of-zone "level:"jumping routinely without physics like `resetPositionToTA`, landing on the floor when loading a piece | S | L, 8–12 |
| Cash texture without displacement | `resources.cpp:728-746` | Counter links by pieces, LRU with a budget; then-mips by distance | S | M, 4–6 |
| Network of tracks corrects altitudes with rays in living physics | `waymatrix.cpp:33-60,194-196` | Calculate the heights of points in the database when converting | S | S, 1–2 |
| Worlds overlap, common center | database | Transformation to region in manifest | M | S, 1–2 |
| Seam at the pass: backs of mountains, 15 m difference | chunks of NW `-1..1_-8..-7` and OW | Cut backs, sew geometry (visual work, with consent) | M | M–L, 5–15 |
| The bootloader knows one world | `resources.cpp:375`, `worldbase.cpp` | Composite: three bases, transforms, materials fusion, id triangle spaces, vob trees by region | M | M, 5–8 |
| Singles of the world: sky, fog, far plane, music, BSP and rooms, `TOT`/`START` | `world.h:236-286`, `world.cpp:612-680,1484-1489`, `sky.cpp:48` | Region as an entity, choice by position | M | M, 4–6 |
| "Entering the world" in scripts: `STARTUP_*`, `INIT_*`, `B_ENTER_*`, `CurrentLevel`, `B_NPC_IsAliveCheck`, chapters | `gamesession.cpp:404-462,530-552` | Emulation of the entrance at the border of the region: `STARTUP` lazy at the first entrance, `INIT` at each;  `oCTriggerChangeLevel` transitions as regional events | M | L, 8–12 |
| Characters-doubles and direct checks NPC "alien" world | `GOTHIC.DAT` (`DIEGOOW`/`DIEGONW`, `*_NW`, `*_IS_ALIVE`), `gamescript.cpp:1562-1580` | Inventory; hide duplicates of the "not your" region by head or patch checks | M | M–L, 5–10 + chapter-run |
| Conservation: One name of the world, blocks of other worlds, local coordinates | `gamesession.cpp:125-246`, `worldstatestorage.cpp`, `worldobjects.cpp:75-160`, `serialize.h:35` | Keys by region, objects in the coordinates of the region with transformation; older saves (55 version) are read by the same functions | M | M–L, 6–10 |
| Our systems are called world | `ai_bridge` (`aibridge.cpp:2089`, `storytriggers.cpp:152`), server (`bounty.py:68`, `knowledge.py`, `places.py`, `lore.py`, `triggers.py`, `occasions.py`), `voblayer.cpp:252` | The field "region" in the protocol and data; contents in region coordinates | M | S–M, 3–5 |
| Forever | `physics/navmesh.cpp` | It's tiled; assembly and cache in the region, while only the test bench | M | S–M, 2–4 |
| The Irdorate remains separate | `gamesession.cpp:373-462` | The old way of changing the world next to a composite | M | S, 1–2 |

## Streaming scheme

### What's streaming and what's left

Proposed rule: **logic is resident, the show streams.** It can be entered without touching saves, scripts and protocol.

| It's always in your mind | Streaming through pieces |
|---|---|
| World data: tree vobF's, the network of paths BSP and rooms (all Khorinis ~20 MB in JSON) | Landscape Package on GPU (Mashlets and BVH piece) |
| Logical vob's: triggers, moovers, state of interactive objects and chests | Static collision of the piece (body Jolt) |
| Objects and NPC as objects of logic: inventory, routine, perception, plot |  vob visuals: static mixes, light, particles, sounds, fabric |
| VM, quests, relationships | Models, animation and physics of NPC and objects |
| Heights of the track network points (from the base) | Textures with counting references by pieces |

### Rings around the hero

- **Near Ring: 3×3 or 5×5 pieces**, radius ~100–160 m. Everything is loaded full: collision, visuals, NPC with full simulation. The running hero (of the order of 4–5 m/s, score) crosses the piece behind the ~13–16 with the. The middle piece of Khorinis is worth it ~25 ms loading work (10,3 with / 403). A dense piece of city is larger, by eye ×5–10, that is, 0,1–0,25 from background work. I'm running out of stock. Bottlenecks – what to do in the main stream: adding Jolt bodies, registering visuals, unloading on the main stream GPU. Need a budget for the staff, for example ≤2 ms and queue.
- **The far ring - to the far plane 1 km** (`Camera::zFar` = 100 000 cm). Now the engine draws up to 1 km full bag, and LOD does not. The Gothic fog hides the far, so for one Khorinis HLOD is not needed: it is enough to hold a full landscape mesh (36 MB) and unload only objects. HLOD need when the frame will be neighboring regions: Valley from the pass, distant views.
- **HLOD.** Prepared by base conversion (`content-convert`) tiles 4×4 piece (256 m): simplified earth, merged large static mesh, one satin texture. Tile replaces the near pieces in distance with hysteresis.
- **Textures.** First counting links by chunks and crowding out by LRU with a budget. Then the meeps by distance: keep the tail of the meeps always, the upper levels - only for the near ring. For a complete remaster, it is a must.

### NPC off-load

Now the engine is ticking every frame NPC world. Closer 30 I'm working `AiNormal`before 60 m- `AiFar`further — `AiFar2`. But they all go through `MoveAlgo` with rays Jolt. The abandoned world is frozen, and when returned, `resetPositionToTA` teleports everyone to their routine. Proposed levels:

1. **Complete** — near ring, as it is now.
2. **Without physics** — NPC loose-block. Logic, routine and perception work. Motion is a jump to the point of order when it changes: the same as `resetPositionToTA`, only one at a time NPC. Position held at the heights of the network of paths from the base. No animations and no model.
3. **Landing** — when the piece is loaded, NPC is placed on the floor by collision, as `fixNpcPosition`.

At the level of "no physics" fights are not simulated; in the original, the abandoned world is worth it. If later events are needed in the distance (a wolf raid on a farm), they can be solved abstractly, throwing. This is a separate solution, 7 question below.

### Where to find a new geometry of joints

Down below is the main detail of the world. We do not change it without the user’s consent, decisions are made in questions.

- **Khorinis Pass, the Valley:** the back of the mountains on 57 pieces on both sides and the elevation difference of ~15 m at the gate.
- **Abandoned mine:** second entrance to the Valley at 250 m diverges from the pass. Need a tunnel or teleport inside the mine.
- **jorkendar:** no geometrical connection. The Adanos portal remains a teleporter within the shared world, without a download screen.
- **irdorat:** it is a separate world, the ship is operating as it is now.

### Order of steps

** 1 Step – streaming one `NEWWORLD` piece by piece, without merging worlds** (~40–60 days). The saves, scripts and protocols are not changed.

1. The heights of the track network points in the database (S). Remove 0,7–1,0 from download and the dependence of the track network on the loaded physics.
2. Pieces as a unit in the runtime and residentity manager with debugging overlay and flyby test bench (M). The test bench runs the route through the city, harbor and forest and measures the p99 frame delays and loading.
3. Landscape on GPU by chunks (L).
4.  Jolt collision over pieces; objects and movable objects of the unloaded piece sleep (L).
5.  vob's visuals are chunked, logic remains (L).
6. NPC without physics outside the near ring and landing at loading (L).
7. Textures on budgeted chunks (M), then mips on distance.

Ready when:
- Khorinis starts by loading only the near ring synchronously;
- footprint  Mac is well below current ~950 MB;
- flyby of the test bench without NPC failures and without visible objects near;
- regression e2e green;
- old preservations loaded.

The download target is ≤4 s on Mac vs. ~10 from now. This figure is not yet: it must be confirmed by measuring after points 2–5.

** 2 Step: Region as Essence and Valley near Khorinis** (~30–45 days plus 5–15 for crosslinking):
- transformer;
- sky, fog and music across the region;
- squirrel-in-the-region "entry" at the border;
- double-record;
- maintaining the keys of the regions;
- crosslinking of the pass - visual work Claude on the pipeline of the remaster, after the user's response.

** 3 Step: Yarkendar and Portal as a Teleporter within the World** (~5–15 days). Plus run 1–6 chapters on save.

** 4 — HLOD of the far ring** (~10–15 days). It is necessary when from one region it becomes visible to another.

## Role of the role SDF

SDF we do not consider it as a substitute for a landscape meddling, it has already been rejected. Where SDF gives something:

- **Generation HLOD.** The 4×4 piece tile is voxelized in the distance field, a waterproof simplified surface (dual contouring) is removed from it, which is sewn together with neighbors without cracks. It's an offline converter step on Ryzen. The game is a regular mesh, there is no random price.
- **Lighting by bit.** Rough field of distances per piece (64 m for example 64³ × 8 bit = 256 The CB) gives soft shadows of the sky and AO distance.  RT rays on M1 Pro are off and the field is a cheap replacement. Streaming with a piece. This study and a separate task, it does not apply to seamlessness.
- **Destruction.** Local field is needed only where the ground is damaged: a funnel from a fireball rebuilds the mesh of one piece. Pieces as a unit in the 1 step are exactly the boundary that is needed for this.

## Questions to the user

**User responses from 2026-10-30** — in [document](../../../docs/world-streaming.md#user-decisions). In short: we re-stitch the pass; shaft - tunnel ~250 m (user clarification, replaced the "hidden teleport"); Yarkendar separately, ≥1,3 km east, portal without loading screen; each character is one, the world takes merge into a (persona user clarification, replaced "by double only in its region"); first streaming Khorinis; the long-distance panoramas remain, but are optimized, so HLOD moved 1 (User specification, replaced by fog "and fog 1 mile"); NPC in the distance, they continue to live according to the same logic in a (simplified world the user's clarification, "replaced by jumping over the schedule").

1. **Passage.** The valley rises south of Khorinis without intersections of dense geometry, but at the junction the backs of the mountains on both sides will overlap, and the heights will diverge to ~15 m. Sewing the pass again, preserving its appearance (gates, trails, rocks), or leaving a short dark passage at the gate that hides the joint?
2. **Abandoned mine.** This is the second entrance to the Valley, and it's 250 m away from the pass. Tunnel or teleport inside a mine?
3. **jorkendar.** We set it separately, ≥1,3 km to the east, and the Adanos portal is left with a teleport without a download screen. It fits?
4. **Duals of characters by chapter** (Diego, Horn, magicians and pirates `*_NW`). Keep vanilla logic and show the take only in "his" region, or rewrite the checks so that the character is one?
5. **Procedure.** Start with Khorinis streaming as in the task, or first a quick prototype of the "three worlds loaded at once" to feel seamless beforehand? The price of the prototype is the download of ~21–23 with Mac.
6. **Distant species.** Leave Gothic fog and 1 km of visibility (HLOD will be needed later) or want to see the Valley from the pass and distant panoramas (HLOD earlier)?
7. **NPC far away.** It is arranged that outside the near ring NPC "jump" according to the routine, as in the original when returning to the world, and not go with their feet?

The permanent probe is now in `main`: `OPENGOTHIC_LOADPROBE=1`, launch - `scripts/loadprobe.sh`, CSV — `scripts/loadprobe_summary.py` (see below. [how it works now](../../../docs/world-streaming.md#how-it-works-now)).
