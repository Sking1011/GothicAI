# Engine layer census

The image on `e790cadc3` is created by the current `scripts/engine_layers.py` (then `census.py` is in this folder); the rules of layers -- it's in it.

## Layers

| Layer | Files | Stroke | Turn on VM scripts directly | Get to VM through inclusions | ZenKit |
|---|---:|---:|---:|---:|---:|
| Platform (`platform`) | 255 | 78233 | 3 | 113 | 0 |
| Frame RPG (`rpg`) | 166 | 46278 | 3 | 81 | 0 |
| Gothic (`gothic`) | 156 | 31652 | 20 | 80 | 0 |
| Gothic imports (`import`) | 22 | 9194 | 0 | 0 | 9 |
| The AI Bridge (`bridge`) | 62 | 16059 | 4 | 27 | 0 |
| Stands and tools (`tools`) | 114 | 49007 | 15 | 69 | 4 |

## Links between layers

The line - who includes, the column - who. Fatty - forbidden by the rule.

| | `platform` | `rpg` | `gothic` | `import` | `bridge` | `tools` |
|---|---:|---:|---:|---:|---:|---:|
| `platform` | 609 | **77** | **67** | **7** | 0 | **6** |
| `rpg` | 186 | 395 | **105** | 0 | 0 | **42** |
| `gothic` | 113 | 81 | 259 | **2** | **1** | **7** |
| `import` | 26 | 0 | 13 | 16 | 0 | 0 |
| `bridge` | 26 | 92 | 39 | 0 | 117 | **6** |
| `tools` | 189 | 308 | 128 | 2 | 13 | 216 |

Total violations: **320**.

## Platform: Where do violations go

157 incorporates from 75 files.

| File included | It's layered | How many layer files include it |
|---|---|---:|
| `common/gothic.h` | `gothic` | 23 |
| `common/world/world.h` | `rpg` | 22 |
| `common/world/objects/npc.h` | `rpg` | 16 |
| `common/game/constants.h` | `gothic` | 10 |
| `common/gothicglb.h` | `gothic` | 9 |
| `common/game/serialize.h` | `rpg` | 9 |
| `common/testbench.h` | `tools` | 6 |
| `common/game/definitions/definitiontypes.h` | `gothic` | 5 |
| `common/baseimport.h` | `import` | 4 |
| `common/world/objects/interactive.h` | `rpg` | 4 |
| `common/world/objects/item.h` | `rpg` | 4 |
| `common/world/chunkresidency.h` | `rpg` | 4 |
| `common/world/objects/pfxemitter.h` | `rpg` | 3 |
| `common/daedalus/classes.h` | `gothic` | 3 |
| `common/contentcensus.h` | `import` | 3 |

| Violated layer file | Prohibited inclusions |
|---|---:|
| `common/camera.cpp` | 7 |
| `common/physics/dynamicworld.cpp` | 7 |
| `common/graphics/mdlvisual.cpp` | 6 |
| `common/physics/arrowtrace.h` | 5 |
| `common/physics/collisionworld.cpp` | 5 |
| `common/resources.cpp` | 5 |
| `common/graphics/effect.h` | 4 |
| `common/graphics/mdlvisual_quiver.cpp` | 4 |
| `common/graphics/mesh/animationsolver.cpp` | 4 |
| `common/graphics/mesh/pose.cpp` | 4 |
| `common/graphics/visualfx.h` | 4 |
| `common/musicdata.h` | 4 |
| `common/physics/ragdoll.cpp` | 4 |
| `common/graphics/effect.cpp` | 3 |
| `common/graphics/lightgroup.cpp` | 3 |

## The framework RPG: where do violations extend

147 incorporates from 64 files.

| File included | It's layered | How many layer files include it |
|---|---|---:|
| `common/gothic.h` | `gothic` | 33 |
| `common/testbench.h` | `tools` | 19 |
| `common/game/gamescript.h` | `gothic` | 16 |
| `common/game/constants.h` | `gothic` | 10 |
| `common/navdemos.h` | `tools` | 7 |
| `common/game/damagecalculator.h` | `gothic` | 6 |
| `common/game/bodyarena.h` | `tools` | 6 |
| `common/world/triggers/abstracttrigger.h` | `gothic` | 5 |
| `common/game/bodytrajectory.h` | `tools` | 4 |
| `common/daedalus/classes.h` | `gothic` | 3 |
| `common/npcdayjournal.h` | `tools` | 3 |
| `common/world/triggers/cscamera.h` | `gothic` | 3 |
| `common/game/fightalgo.h` | `gothic` | 2 |
| `common/game/savegameheader.h` | `gothic` | 2 |
| `common/game/globaleffects.h` | `gothic` | 2 |

| Violated layer file | Prohibited inclusions |
|---|---:|
| `common/world/objects/vob.cpp` | 13 |
| `common/world/objects/npc.cpp` | 8 |
| `common/world/worldobjects.cpp` | 8 |
| `common/world/world.cpp` | 7 |
| `common/world/worldsound.cpp` | 5 |
| `common/game/simulationstep.cpp` | 4 |
| `common/world/objects/npc_attack.cpp` | 4 |
| `common/world/objects/npc_damage.cpp` | 4 |
| `common/world/objects/npc_melee_shadow.cpp` | 4 |
| `common/game/archerai.cpp` | 3 |
| `common/game/movealgo.cpp` | 3 |
| `common/game/playercontrol.cpp` | 3 |
| `common/game/serialize.h` | 3 |
| `common/world/bloodspawn.cpp` | 3 |
| `common/world/objects/npc.h` | 3 |

## Gothic: where do the violations stretch

10 incorporates from 9 files.

| File included | It's layered | How many layer files include it |
|---|---|---:|
| `common/testbench.h` | `tools` | 6 |
| `common/baseimport.h` | `import` | 2 |
| `common/navdemos.h` | `tools` | 1 |
| `ai_bridge/aibridge.h` | `bridge` | 1 |

| Violated layer file | Prohibited inclusions |
|---|---:|
| `common/game/gamescript.cpp` | 2 |
| `common/game/damagecalculator.cpp` | 1 |
| `common/game/fightalgo.cpp` | 1 |
| `common/gamemusic.cpp` | 1 |
| `common/mainwindow.cpp` | 1 |
| `common/outputunits.h` | 1 |
| `common/programdata.h` | 1 |
| `common/ui/inventorymenu.cpp` | 1 |
| `game/main.cpp` | 1 |

## AI Bridge: Where are the violations stretching

6 incorporates from 6 files.

| File included | It's layered | How many layer files include it |
|---|---|---:|
| `common/testbench.h` | `tools` | 6 |

| Violated layer file | Prohibited inclusions |
|---|---:|
| `ai_bridge/aibridge.cpp` | 1 |
| `ai_bridge/aibridge_debug.cpp` | 1 |
| `ai_bridge/fateend.cpp` | 1 |
| `ai_bridge/necromancy.cpp` | 1 |
| `ai_bridge/npcobserver.cpp` | 1 |
| `ai_bridge/stucklogger.cpp` | 1 |
