#  RPG frame without Gothic's VM: step research 7

Study, 2026-11-14, `main` on `855d3d83d`.  2026-11-14 user says start stage A; 7.1  7.2 sample taken on the same day, all 7.2 closed 2026-11-15; the result - in the "section Order of work". The question started with a 2026-11-14 user asking if it was possible to take a 7 [layering](../2026-11-10-engine-layers/README.md) step without a second game and without a separate repository, and said to start with a study. The note answers that the RPG frame takes from Gothic now, as others decide, how to cut in pieces and how to accept the result.

Numbers count [`census.py`](census.py) in this folder (layers and inclusions graph takes from `scripts/engine_layers.py`):

```bash
python3 reports/engine/2026-11-14-rpg-records/census.py
```

## Summary

- **Second game and separate repository are not required.** The 7 step is entirely inside the layer `rpg`. The second consumer is being replaced by the island and our plans: our content and the G1–G3 end-to-end campaign, where the `C_NPC` class of games is different.
- **The model is not generalized.** The frame remains the framework of a game like Gothic: the same attributes, talents, defenses, body states and perceptions. One thing changes: NPC and subject records become our types, and VM and script go beyond the interface. We don’t know what we’ll need to "anything. RPG".
- **There will be no copy of the data.** The record is inside the VM instance, the scripts are written in the same memory as before. There are no two sources of truth and synchronization, behavior and preservation do not change.
- **Nodes four.** If the framework ceases to include `gamescript.h`, `damagecalculator.h`, `daedalus/classes.h` and `gothic.h`before VM harass 3 his file instead 75.
- **The work is divided into two phases.**
  - Stage A – the framework does not see VM: names, records, rule interface, guard. His acceptance - numbers and parity of behavior. It doesn't require content.
  - Stage B – the frame is assembled and works without Gothic: its own library, layout check, NPC and the item on the island. The volume will be known after stage A, according to the layout census.
- **What a step:** the player will not see the difference, the speed will not change.

## How other projects solve this

- **OpenMW divides the record and state of the instance.** Basic records (`ESM::NPC` and others) are downloaded from files and are not changed. Variable state of the copy (`CreatureStats`, `NpcStats`) is laid separately in [`CustomData`](https://github.com/OpenMW/openmw/blob/master/apps/openmw/mwworld/customdata.hpp)And access is through [`MWWorld::Class`](https://github.com/OpenMW/openmw/blob/master/apps/openmw/mwworld/class.hpp). Scripts trigger engine functions and memory objects don't see.
- **The OpenMW Trap – A Complete Generalization of Rules.** Transfer of game mechanics from C++ Lua ("dehardcoding") the team names [one of the main priorities](https://forum.openmw.org/viewtopic.php?p=71171) years.  0.52 (November 2026) has skills, attributes and weather, but the mechanics are not the same Morrowind [still requires them](https://www.gamingonlinux.com/2026/11/openmw-0-52-0-for-morrowind-gets-a-fresh-release-candidate-to-test-new-features/). Hence the 7 step frame: records and interface - yes, transferring Gothic rules to data - no.
- ** Daedalus instance is the memory of the engine object.** A member of a script class is tied to bias in an object C++. In Ikarus, an instance is obtained from the engine object pointer (`MEM_PtrToInst`), and [documentation warns](https://gothic-modding-community.github.io/gmc/zengin/scripts/extenders/ikarus/functions/parser): if you link the `oCNpc` pointer to the object class, the data will not be read. Our VM (copy of ZenKit) is arranged in the same way: `register_member` remembers the field shift from the beginning of the instance. Therefore, writing inside an instance is a native method for this VM, not a bypass. The original engine did not test this.
- ** `C_NPC` Classes Gothic 1 and Gothic 2 are Different** ([reference GMC](https://gothic-modding-community.github.io/gmc/zengin/scripts/classes/c_npc)): in addition, there were `effect`, `hitChance`, `bodyStateInterruptableOverride` and `noFocus`, and `aivar` grew from 50 to 100 cells. As long as the framework stores `daedalus::INpc`, it is tied to the layout of one game. Your record removes this binding for an end-to-end campaign.
- **General rule**  [layer-notes](../2026-11-10-engine-layers/README.md#how-other-projects-solve-this): Generalize when there is a second consumer. We respect it by not changing the model.

## What the frame takes from Gothic now

 `rpg` — 176 files, 50 545 strings. Of 128 breaches of 127 layers it is: 104 inclusion of the Gothic layer and 23 inclusion of test benchs.

### Inclusions

To VM through inclusions get 75 files of the framework, to any file of the upper layers — 100. Below is how these numbers fall if you remove inclusions by one title. Order greedy: at each step removes what gives the biggest fall.

| What to remove from the frame | The frame files include | Get to it VM | It reaches to the top layers |
|---|---:|---:|---:|
| nothing (now) | | 75 | 100 |
| `game/gamescript.h` | 16 | 72 | 99 |
| + `game/damagecalculator.h` | 6 | 62 | 99 |
| + `daedalus/classes.h` | 2 | 34 | 99 |
| + `gothic.h` | 33 | 3 | 99 |
| + `particlecontent.h`, `musicdefinitions.h`, `ui/dialogmenu.h` | 3 | 0 | 98 |
| + `game/constants.h` | 12 | 0 | 86 |
| + `globaleffects.h`, `gamemusic.h`, `fightalgo.h` | 6 | 0 | 39 |
| + `world/triggers/abstracttrigger.h` | 5 | 0 | 21 |
| + test benchs: `navdemos.h`, `bodyarena.h`, `bodytrajectory.h`, `npcdayjournal.h` and more 3 | 23 | 0 | 4 |
| + `savegameheader.h`, `ui/inventorymenu.h`, triggers | 21 | 0 | 0 |

`daedalus/classes.h` only two frame files, `npc.h` and `item.h`, are included, but VM sees 28 files through them.

### Data

- **`Npc` and `Item` keeps copies VM.** `Npc::hnpc` — `std::shared_ptr<daedalus::INpc>`, `Item::hitem` — `std::shared_ptr<daedalus::IItem>`. The perpetrators of the attacks and the purpose of the special reception — `std::weak_ptr<daedalus::INpc>`.
- ** VM types are named in 25 framework files, 69 times:** `INpc` (11 file), `IItem` (9), `DamageType` (3), `NpcFlag` (3), `DaedalusVm` (5), `IFocus` (2), `NpcType` (1). There are few direct mentions: the rest of the code goes through the methods `Npc` and `Item`.
- **The frame reads the instance fields directly in 32 files:** 181 reading and 39 recordings. Most of the time, it's `attribute`, `visual`, `symbol_index`, `material`, `weapon`, `senses_range`. Stands make more 73 reading and 63 writing in 29 files, AI bridge – 17 appeals, Gothic — 16.
- **Scripts write in the same fields themselves.**  `C_NPC.ATTRIBUTE` → `INpc::attribute` in `daedalus/classes.cpp` gives VM field offset. Each assignment in the script changes the memory of the instance without participation `Npc`. So a copy of the record next to the copy would have gone with it.
- **Two service fields of the copy** the frame uses as its own: `symbol_index` - the type number NPC or object (55 addresses together with `instanceSymbol()`), `user_ptr` - the inverse pointer to the object.
- **Conservation** write the field of the instance one by one: `Serialize::implWrite(const daedalus::INpc&)` and `readNpc`. The layout of the structure in the file does not fall.

### Challenges

- **Script (`GameScript`):** 175  52 methods from 30 files. Major groups:
  - search for a character by name or number – 46 (`findSymbol`, `findSymbolIndex`): an item by the name of an instance, the name of the type NPC, state functions;
  - guild tables - 22 (`guildVal`): swimming and diving time, damage from falling;
  - random — 10;
  - spells, focus, AI states, messages on the screen - the rest.
- **singleton `Gothic`:** 268  38 methods from 33 files. Of these, 149 — `physicsFlags()`, a fine forwarding to the platform settings.  43 — `world()` and `camera()`, and it’s already available `GameServices`. The rest is loading effects, loading progress, hooks of hero actions and perception.
- **Gothic rules:** `DamageCalculator` include 6 files of the framework, `FightAlgo` — 2.
- **Constants `game/constants.h`** (gothic layer) framework uses 713 times in 46 files, although it is explicitly included 12. Most of all, AI actions `Action` (230), `Attribute` (94), `PercType` (72), `ItmFlags` (52), `Talent` (51), `Guild` (39). It's a dictionary of the frame, not the rules of Gothic. The state of the `BS_*` body is already in the platform, in the `engineconstants.h`.

### What's already done

- **Sample recordings without VM** — step 2 the layer plan `Def::*` in `common/records/definitions.h`, binding VM - `common/game/definitions/`. Listings `ItemMaterial` and `SpellFxKey` they've been moved there VM constant.
- **Interface samples** — `GameServices`, `PhysicsHost`, `BenchHooks`: the layer below defines the interface, the layer above implements it, without the object, the queries give calm values.
- **Guard and layout check** — `EngineLayerGuard.cmake` and `engine_link_map_check` accept the list of layers, which can be extended to the framework.

## Approach

### Recording inside a copy

```cpp
// common/world/records/ —  rpg layer, without VM
struct NpcRecord {
  int32_t     id;
  std::string name[5];
  int32_t     attribute[AttributeCount];
  // ... same fields as C_NPC
  uint32_t    kind = uint32_t(-1);   // type-name symbol_index
  };

// common/daedalus/ — gothic
struct INpc : DaedalusInstance, NpcRecord {
  static void register_(DaedalusScript& s);
  };
```

- VM still writing in the field by displacement from the beginning of the copy. The binding names the class explicitly so that the displacement is considered from `INpc`not from `NpcRecord`. This is a small edit of `register_member` in our copy ZenKit.
- `Npc` keeper `std::shared_ptr<NpcRecord>`. For Gothic, it is a pointer to a portion of a `INpc` instance with a shared ownership counter. For the island - a regular entry filled out of code.
- The copy creates a Gothic layer through a rule interface, not a rule interface `Npc`. The `user_ptr` back pointer is placed there.
- Conservation writes the same fields in the same order, but takes `NpcRecord`.
- With objects (`ItemRecord`), focus and guild tables, as well.

`NpcRecord` — condition. The immutable definition of NPC in the database is described in [note: "NPC as data"](../2026-11-14-npc-data/README.md); the record must be filled out from it.

The first task is the `INpc` test: binding, one run of `npc-day-parity` and saving reconciliation. If the test does not pass, the method is revised to the remaining tasks.

### The rules of the game behind the interface

The framework defines the rule interface, it is implemented by `GameScript` and `Gothic`. Without an object, requests give calm values: there are no AI states, damage is counted by recording, there are no messages. There go the script calls, damage calculation and close combat AI. `physicsFlags()` the framework reads directly from the platform settings, `world()` and `camera()` – through `GameServices`.

Transfer of the rules themselves into the data is not included in the step: the damage formulas, guild tables and AI state remain in the Gothic layer.

## Workflow

### Stage A: The frame doesn't see VM

1. **7.1. No names VM.**
   - `NpcType`, `NpcFlag`, `ItemFlag`  `DamageType` moves from `daedalus/classes.h` to record; VM plugged in.
   - `game/constants.h` divided: dictionary of the framework (`Action`, `Attribute`, `Talent`, `PercType`, `ItmFlags`, `Protection` and the like) goes to the head of the `rpg` layer, the list of Gothic guilds remains.
   - These are transferences without behavior change.
   - **Done 2026-11-14** ([#1380](https://github.com/kaifaty/GothicAI/pull/1380)). The dictionary literally moved to `common/game/rpgvocabulary.h`: 21 enumeration, 287 values, reconciliation in order, names and basic types matched.  `constants.h` stayed in `Guild`. Ten frame files changed one line of inclusion; `world/bloodspawn.cpp`  `game/deedwitness.h` includes `constants.h` for the sake of guilds to step 7.3. Layer disorders 128 → 118.  VM transfers the sample 7.2.
2. **7.2.  NPC records and items.** Sample, then `NpcRecord`, `ItemRecord`, focus recording and guild tables. `Npc` and `Item` stops being included `daedalus/classes.h`. AI test benchs and bridge read fields through recording.
   - **Sample made by 2026-11-14, method works** ([#1381](https://github.com/kaifaty/GothicAI/pull/1381)). `NpcRecord` it is `common/world/records/npcrecord.h` and does not include any of the VM. The same move was made to `NpcType`, `NpcFlag`, `DamageType` and `NpcAttribute`;  `daedalus` still has pseudonyms. `INpc` inherit `DaedalusInstance` and `NpcRecord` and do not declare its fields. The binding is made by the added overload `register_member<INpc>`: the offset is considered from the beginning of `INpc`, the check of the type of context remains on the `INpc`. The remaining VM classes are tied in the old way.
   - **Sample reconciliations:**
     - snapshot1 assembly `main` and from the branch, five files matched by byte 1002 NPC, 16 168 755 byte;
     -  `INpc` size former: 880 bytes on Mac, 952 on Linux; the recording begins with a 32 byte;
     - `npc-day-parity` — event log coincided by byte (13 722 event, 1 002 177 byte) 289 lines of counters matched without three time fields;
     - statelines 2 from 304 317, both on 0,1 see `PAL_227_SCHIFFSWACHE#0` on minute 1390 and `BAU_969_BAUER#0` on minute 800. The first is the same line that in the 6 step diverged between two runs of the same base, so it is the noise of the test bench;
     - e2e `load_rewind` (4 inspections)  `m5b` (14 have) been tested Ryzen;
     - `body-watch` — 47  5360 inspections.
   - **Layout test** in `gothic-npc-snapshot-contract`: shifting each of the 32 field which has been received VMequal to the field displacement in `INpc`; the order of bases, the order of fields and the size of arrays are recorded in the test. Substitution of the order of fields and size of `aivar` drops it.
   - **There's one line in the frame:** pre-Advertise `NpcFlag` in `graphics/mdlvisual.h`. `Npc`, the game’s external functions and functions are still working with `INpc`. Translation of the frame to `NpcRecord` and the same for items - the remaining part 7.2.
   - **Subject and focus recordings, side VM** ([#1386](https://github.com/kaifaty/GothicAI/pull/1386)). `ItemRecord` and `FocusRecord` are in `common/world/records/`; `IItem`  `IFocus` inherits them in the same way that they do `INpc`. The sizes are the same: `IItem` — 624 bytes on Mac and 728 on Linux, `IFocus` — 112. Picture D1 coincidentally;  `FocusRecord` (76 byte) is fixed in the layout test.
   - **`Npc` on `NpcRecord`** ([#1387](https://github.com/kaifaty/GothicAI/pull/1387)). `Npc` keep a record and a separate type number.  VM creates, downloads, copies and binds a layer of Gothic into a `game/gamescript_records.cpp`; the recording field serializes `Serialize` in the same order. Reconciliation with `main`:
     - `npc-day-parity` — event log and all 304 317 status lines matched byte;
     -  NPC recording in save - 762 byte matched;
     - the save made by the `main` (1053 NPC) assembly was loaded with the branch;
     - `body-watch` — 49  5369 inspections.

     Review caught a change in behavior: the `npc_checkinfo` handler received a copy of the instance instead of the current one. Fixed in the same PR and covered by verification.
   - **`Item` and focus on the records** ([#1390](https://github.com/kaifaty/GothicAI/pull/1390)). `Item` stores `ItemRecord` and the view number, focus world reads `FocusRecord`. Reconciliation with `main`:
     - `npc-day-parity` — 304 317  13 292 events coincided byte;
     - `Item::save` — 519 byte matched;  `main` saved, all 5378 items in place;
     - e2e `load_rewind`, `m5b`  `see` (wears armor) – 27 checks.
   - **The order of bytes of records in the preservation is fixed**  `gothic-ragdoll-save-contract`: length and SHA-256 of the object record (433 byte standard `main` up to #1390) and NPC (762 byte standard `main` up to #1387). The contract goes without game data. The same rearrangement of two fields in writing and reading it drops it.
   - ** 7.2 score 2026-11-15.** The framework does not name `INpc`, `IItem` and `IFocus`; `npc.h`  `item.h` does not include `daedalus/classes.h`. Layer disorders 118 → 116. The frame file with direct inclusion VM was one, became 0.
   - **What's left of the step 7.3:**
     - to VM through inclusions get the 74 frame file: `npc.h` includes `game/gamescript.h` and `game/fightalgo.h`;
     - guild tables (`IGuildValues`) frame receives through `GameScript::guildVal()`, they do not have their record;
     - in the 19 framework, mentions of `daedalus::`: 13 is a pseudonym for enumeration of the record (`DamageType`, `NpcFlag`, `NpcType`), 5 — `DaedalusDataType`, 1 — `DaedalusVm` in `world/voblayer.cpp`.
3. **7.3. Rule interface.** The framework ceases to include `gamescript.h`, `damagecalculator.h`, `fightalgo.h` and `gothic.h`. The task is divided into groups of calls: settings and services, symbols and views, AI states, damage and combat, spells and messages.
   - ** 7.3 (2026-11-15, user: "Start 7.3").** Census on `main` after 7.2: The frame makes 188 calls of the 61 script method from 31 file 268 challenge 38 singleton `Gothic` from 33 file. Decisions:
     - **Two interfaces in a frame, not one.** `GameRules` — what the frame asks of the script; implement `GameScript`. `GameHost` — what the frame asks the game program (dialogue is open, hero's action, loading progress, modes); implement `Gothic`. Without an object, both give calm meanings.
     - **`World::script()` remains** it still gives `GameScript&` to the top layers: it's called 569 once throughout the engine. `world.h` only announce `GameScript` in advance. The frame walks through a new one `World::rules()`.
     - ** VM types do not pass through the interface.** The symbol is given by number and name, guild tables and spells by entries like NPC and the subject in the QOQ 7.2. Small script types (`ScriptFn`, `DlgChoice`, `PerDist`, `PhysicalSpell`) move to the frame header, while `GameScript` remains pseudonymous.
     - **`physicsFlags()`, `options()` and settings** the framework reads directly from the `Settings` platform (159 calls) `world()`, `camera()`, `player()` and effects loading – from `GameServices` (about the same time 50).
     - **`GameSession` gothic-style.** It loads scripts, calls the functions of starting the world through VM, conducts dialogues and writes saving - 30 of script references. The frame includes it in three files for sound and camera; these challenges are going into `GameHost`.
     - **`FightAlgo` becomes a frame file.** His headline VM it doesn't include the condition lying inside `Npc` and preserve. He's starting to take it `GameRules&`. The calculation of damage remains the rule of Gothic and is called through `GameRules`; types of results move into the frame.
   - **Challenges 7.3:**
     - **7.3?** —  `Gothic` singleton from the frame: `Settings`, `GameServices`, new `GameHost`; `gothic.h` it doesn't include any frame file;
     - **7.3b** — guild recordings and spells inside VM instances, small script types in the framework;
     - **7.3in** — `GameRules`, `World::rules()`, symbols without VM, `GameSession` in the Gothic layer; `gamescript.h` it doesn't include any frame file;
     - **7.3s** — damage and close-range AI combat, the last three inclusions (`particlecontent.h`, `musicdefinitions.h`, `ui/dialogmenu.h`).

     7.3and 7.3b are parallel: files do not overlap. 7.3oc 7.3then they both go on to rule, and they both go on to rule `npc*.cpp`.
   - **Done 2026-11-15.** Four tasks are infused; the framework does not include `gamescript.h` or `gothic.h` and does not reach VM.

     | Task | PR | Layer disorders | The frame files are VM |
     |---|---|---:|---:|
     | up to 7.3 | | 116 | 74 |
     | 7.3a - `GameHost`, singleton `Gothic` from the frame | [#1400](https://github.com/kaifaty/GothicAI/pull/1400) | 80 | 72 |
     | 7.3b - Guild records and spells, `scripttypes.h` | [#1401](https://github.com/kaifaty/GothicAI/pull/1401) | 80 | 72 |
     | 7.3in — `GameRules`, `World::rules()` | [#1403](https://github.com/kaifaty/GothicAI/pull/1403) | 65 | 62 |
     | 7.3d - damage, AI combat, latest inclusions | [#1414](https://github.com/kaifaty/GothicAI/pull/1414) | 53 | 0 |

     - **Repository layout.** `common/game/gamerules.h` — mandatory interface of rules: symbols by number and name, creation and download of instances, AI state, guild, spells, damage, battle tactics, messages, random numbers. `GameScript` implement `game/gamescript_rules.cpp`; `World::rules()` reads the index that the session transmits to the world when creating. `common/game/gamehost.h` — program interface with calm values without object; `Gothic` implement `gothichost.cpp`. `FightAlgo` became a frame file, the types of damage lie in `game/damagetypes.h`, the tactics of combat - in the `game/fighttactic.h`. The analysis of the object layer gets the PFX name check by the finished function, VM in `voblayer.cpp` does not.
     - **What is left of VM in the frame:** one name is an opaque `daedalus::IInfo*` pointer in `scripttypes.h` upon prior announcement. There are no `script()` calls from the frame, except for the very `World::script()`.
     - **Reconciliation with `main`** on each task: the NPC day log is bypassed, the arrow track is bypassed in 7.3- Another fight (`body-melee`, 11 410 magazine lines 129 decision-making AI); keeping `main` loaded; e2e `m5b`, `load_rewind`, `see`. Checking the methods of the interface with numbers - at the end `tests/body_watch_test.cpp`.
     - **Cut corner:** list of Gothic guilds (`game/constants.h`) is attributed to the layer of the frame, the frame itself decides "man, monster, undead" by the numbers of the guilds - duty [#1415](https://github.com/kaifaty/GothicAI/issues/1415). Isa 12 violations that have been 7.3d, two from this change of layer.
     - **Not covered by inspections:**  `whirlwindDuration`, `aiState`, `storyNpcTypes` (no symbol in scripts); substituting `playercontrol.cpp` dialog call and losing anchoring `mainwindow.cpp`.
     - **Brief lessons.** Next Next post: Prohibit the logic of a neighboring file, not a file: ban on `damagecalculator.cpp` stopped 7.3 in due to one line of inclusion. The Gothic headline, leaving the frame, carries away what came through it in passing 7.3d The list of guilds has been published.
4. **7.4. The frame guard.** `EngineLayerGuard` drops the assembly if the frame file reaches VM.
   - **Done 2026-11-15** (user: "Yes, start it 7.4"). `cmake/EngineLayerGuard.cmake` monitors the `platform` and `rpg` layers: the frame file, which through inclusions reaches `common/daedalus/`, drops the `Gothic2Notr` and `gothic-body-runner` assembly with the shortest chain and label layer. On `main` after 7.3d 370 platform files 201 frame file, up VM missing one. Checked by substitution: inclusion of `game/gamescript.h` in `npc_weapons.cpp` drops `gothic-layer-guard` target, rollback returns pass. Tests — `scripts/tests/test_engine_layer_guard.py`.

After stage A, the census must show VM snatch 0 squash files, breaches of layers around 55 instead 128.

**Stage A closed 2026-11-15:**  VM gets 0 files of the framework, violations of the 53 layers instead of 128, the guard is on the assembly of the game. Stage B – a separate user decision.

### Stage B – the frame works without Gothic

Decided after stage A. Preliminary tasks:

5. **7.5. Factories and hooks.** Triggers create `vob.cpp` (13 inclusions), dialog menu and inventory opens `playercontrol.cpp`. They're being recorded by the Gothic layer. 23 the slacks are turned on as if on a step 6.
6. **7.6.  `engine-rpg` Library and Composite Census.** How to take 8.2–8.4 steps for the platform: find symbols that the frame will not be enough without Gothic, close them and check the layout map.
7. **7.7. NPC entree.** The island program is assembled with a platform and a frame. On the island stands a mannequin with his skeleton and animations from the generator, the hero picks up the object. The `scripts/island.sh` route checks it out.

## Acceptance

**Stage A:**
- **By numbers:** `engine_layers.py report` — `per_layer.rpg.vm_transitive` 75 → 0;  7.4 guard stands on the assembly of the game.
- **Behavior as before:**
  - `npc-day-parity` before and after: the event log coincides byte, as in a step 6;
  - `body-watch` — 47  5360 inspections;
  - `archery-smoke` with the arrow track - CSV coincides by byte;
  - e2e `m5b`.
- **Preservation of the past:** the save written in `main` is loaded with a branch; the preservation of the branch coincides with it bytely without time stamps ZIP.

Control on `main` is removed once per batch of neighboring tasks. For 7.1, transfer without behavior change, bench parity over `AGENTS.md` is not required.

**Stage B:**
- **By layout:**  NPC program is assembled from the platform and framework, check the map confirms this.
- **In fact:** run of the island on Ryzen in a clean environment, in the clip of a dummy and a selected object.

## What does it do without a second game

- **NPC the item can be filled out without Daedalus.** This is what our content needs: we are rebuilding the world ourselves, not porting scripts.
- **The framework is not tied to the `C_NPC` layout of one game.** It's a condition of a cross-cutting campaign G1–G3.
- **The frame boundary is checked by assembly.** Now she's only holding a warning in her hand PR.
- **After stage B** frame tests run without downloading scripts and without a database.

## Price and risk

- **Hot files.** `npc*.cpp`, `item.*`, `inventory.*` — there are about 16 thousand lines, they work on combat, navigation and bodies. The steps must be narrow and short, otherwise merger conflicts will occur.
- **Debt ratchet.** These files should not grow: new code will be added to new files.
- **Tethering VM.**  `register_member` is applicable to all scripts. She's being tested.
- **Stage B requires content.** Mannequin with skeleton and animations - visual work, it does Claude.
- **Animation names.** `MdlVisual` and the animation solver are waiting for a set of states with Gothic names (`S_RUN` and similar). For a dummy, it's either a accepted frame dictionary or another interface. Decided in stage B.

## Outside the box

- Transferring Gothic rules to data: damage formulas, combat AI, `ZS_*` states, dialogues.
- New model of characteristics "for any RPG".
- Separation of repositories (9 step): Delayed until there is an external consumer.
- Triggers, menus and music as frame parts: they remain in the Gothic layer.

## User decisions

1. **Step frame:** the frame of the game like Gothic, the record repeats the fields `C_NPC` and `C_ITEM`, the model is not generalized. Adopted with paragraph 2.
2. **Start stage A with 7.1 and tests 7.2.** Adopted by 2026-11-14: "Yes, start stage A".
3. **Stage B** — solve after stage A of the census layout. Proposal. Phase A closed 2026-11-15, stage B decision still pending.
4. ** 9 step delayed** to an external consumer: someone else’s game or platform as a separate library.  2026-11-14"user: We can stay like this for a long time".
5. **7.2, 7.3, 7.4** — each step is started by a separate consent: "Yes, go ahead 7.2," "Go ahead 7.3"Yes, start it." 7.4" (2026-11-15).

## Gaps

- **The frame layout census is not removed.** Includations are read, but references to symbols are not. At the step 8 at the platform at zero inclusions found 32 character-hole.
- **The world of an island for a frame.** `World` the frame loads the world from `worldbase`, the island is now assembling its stage from parts of the platform. How long it takes for `World` to discover the island is not studied.
- **Network of paths.** For a mannequin to walk, the island needs points of path; generator doesn't give them away.
- **How the original engine is built**, verified only by Ikarus documentation, not by source.
- **Volume 7.3 by group** it is estimated by the number of calls, not by reading each place.
