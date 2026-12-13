# Bodies as footprints - stage 8step 4b (engine)

Step Contract – decisions of the user and the host, recorded in [footprint](../2026-11-01-traces/README.md) (section 4b). Here is the engine part and its acceptance. The server ( `trace_found` stimulus, suspicion under the chest rule) is made in a separate branch.

## How it works now

- **Flag.** `[GAME] body_traces=1` default. Shutdown: `=0`, Marvin `toggle body_traces`, `BODY_TRACES=0` in `scripts/bench.sh`, and `scripts/ryzen.sh`. The flag is read every time, without restarting the world.
- **Trace of body.** A Dead Man ( `< GIL_SEPERATOR_HUM` Guild, not a Hero) enters `World::physicsTraces()` as a species trace `body`:
  - `id` — `<мир>:body:<n>`;
  - `name` — "body";
  - position;
  - six points of view – bones `BIP01 HEAD`, `PELVIS`, `L/R HAND`, `L/R FOOT`, each on 20 cm above;
  - `appearedAt` — minute-of-death;
  - `culprit` — `PLAYER` the killer symbol (`lastHit` at the time of death);
  - `npc` — dead-instant.

  The body of a monster is never next.
- **Recoil `npc_view`.** The body goes into `npc_view.traces` according to the same rules as the other tracks: up to 6 closest within 15 m and range of senses, visibility through the `canRayHitPoint`. Fields — `id, kind, name, npc, waypoint, distance, age, hero_cm, from_hero`.
  - `age` — game minutes from death, `null` from save bodies before this step.
  - The culprit in JSON does not fall.
  - `ProtocolVersion = 58`. The engine version of the server does not know: the protocol has only `hello` from the game. Therefore, it gives `body` whenever the flag is turned on, and cuts off the server via `hello.protocol >= 58`, as was the case with the previous version `broken`/v40.
- **A death record.** `Npc::onNoHealth(death)` when the dead are dead, they are dead:
  - number - the world counter, numbers are not reused;
  - the minute of death is the beginning of life;
  - guilty.

  Recording is done with any flag to ensure that the age is correct when the flag is switched on later. One death makes a record once (`BodyTraces::stampsDeath`). As long as NPC owns `BodyController`, `ZS_Dead` is delayed and `isDead()` is still false. The following strikes number, minute and the perpetrator of the first fatal strike do not change. The new record is only received by the body that was already lying in `ZS_Dead` and rose again (necromancy). A dead person who has been caught in `ZS_Dead` bypassing `onNoHealth` ( `AI_StartState(ZS_Dead)` script) receives a record on the nearest check, like the body of an old save: a new number, `diedAt = -1`, term from this minute, without the culprit.
- **Save.** The format version is the same, both recordings are optional:
  -  NPC — `worlds/<мир>/npc/<i>/body-trace` (`BDT1`, schema 1);
  - the world has `worlds/<мир>/body-traces` (`BTS1`, next number).

  Assemblies without this step such records are missed.
- **Bodies from an old save.** When downloaded, they receive a number in the order of NPC in the save. `diedAt = -1` (age unknown, life)span counted from minute loading. The world counter is taken not less than the largest loaded number + 1.
- **Lifespan of the body**, monster:
  - 3 game day, i.e. 4320 minutes from `clockFrom`;
  - the body leaves only when the hero is further than 30 m and no ray from his eyes (`mapHeadBone`, in either direction, on the landscape and objects, bodies and people rays do not delay) reaches any of the six points;
  - disappears through `WorldObjects::removeNpc` along with the inventory: the body goes to `npcRemoved` and is no longer written in the save, and the link from the script remains, `Npc_IsDead` gives the truth.

   `World::sweepBodies` in `World::tick`, no more than once per game minute (≈4,1 with a ×14,5). It's one pass on the active NPC; the rays are only released to bodies that have already passed all other conditions.
- **Don't disappear:**
  - body `ITM_MISSION` (`Inventory::hasMissionItems`);
  - dragons (Gothic II, `GIL_DRAGON=47`);
  - `IMMORTAL`;
  - story-type `NPCTYPE_MAIN=1`, `NPCTYPE_OCMAIN=4`, `NPCTYPE_BL_MAIN=7`. Values are read from scripts by the name of the symbol. If there are no three characters, the numbers are taken from the `GOTHIC.DAT`; if there is at least one, the missing ones do not match anything (−1), so that in the Gothic I script set, 4 and 7 types are not exceptions. Other types: `AMBIENT=0`, `FRIEND=2`, `OCAMBIENT=3`, `BL_AMBIENT=5`, `TAL_AMBIENT=6`.
- **Stands and training.** Disappearance checks are not going:
  - while the arena of bodies, frozen world or navigation demonstrations are turned on;
  - at any test bench other than `body_traces`, which asks for it itself (`TestBench::allowBodySweep`): the test benchs have their own pointers to the actors.

  The actors of the arena and navigation and NPC under `BodyController` she always misses. Body records are being put up there.
- **Deviation from vanilla (leader's decision, option A).** In `body_traces=1`, the clock jump does not remove or carry the dead: sleep (`Wld_SetTime`), Marvin `set time`, `debug time` bridge, re-entry into the world (`World::setDayTime` / `GameSession::initScripts` → `WorldObjects::resetPositionToTA`). Bodies lie where they fell and only go away according to the 3 rule of days. After the jump, the living return to the ordering points as before. Bodies sent to `deadPoint` still-assembly main or when the flag is switched off, remain in `npcInvalid`.  `=0` is like main: bodies without quest items go to `deadPoint`, quests and dragons are transferred to the point of order.

Modules:
- `common/world/bodytraces.h` — rule-of-law;
- `common/world/world.{h,cpp}` — `physicsTraces`, `sweepBodies`, saving the counter, the bodies of old saves;
- `common/world/worldobjects.cpp` — `resetPositionToTA`;
- `common/world/objects/npc.{h,cpp}` — death-file;
- `ai_bridge/npcview.cpp`, `aibridge.cpp` —  `npc`, v58 and `TestBench::npcView` field for the test bench.

Stands - [`body-traces*.bench`](../../../scripts/bench/body-traces.bench), fixture — `common/game/bodytracesbench.cpp`. Contract — `gothic-physics-contract` (`testBodyTraces`).

## Test setup

New `NEWWORLD.ZEN` game, the valley at the Xardas Tower (`NW_XARDAS_TOWER_VALLEY_091`), Ryzen. Fiction inserts bandits and wolf into 7 m in front of hero; kills them with the hero's hand (`setLastHitBy` + `setRagdollDown`) and puts a live `BDT_1004_BANDIT_M` observer with their perceptions turned off so he doesn't search the bodies. `npc_view` it is read by a real bridge writer. Time moves in two ways: `advance` changes only the clock, `sleep` sleeps like a bed (`World::setDayTime`, steps no larger than 23 h). Any failure to follow the rule drops the run through `body_traces_error`.

role:

| Role of the role | instant | Checks |
|---|---|---|
| `victim` | `BDT_1000_BANDIT_L`, `NPCTYPE_AMBIENT` |  `body` trace and disappearance |
| `wolf` | `WOLF` | the monster has no trace, but there is disappearance |
| `mission` | `BDT_1001_BANDIT_L` + `ITKE_BANDIT` (`ITM_MISSION`) | remains |
| `immortal` | `BDT_1002_BANDIT_L`,  `IMMORTAL` flag on body | remains |
| `story` | `BDT_1003_BANDIT_M`, type `NPCTYPE_MAIN` | remains |
| `sleeper`, `sleeper_mission` | `BDT_1005_BANDIT_M`, `BDT_1006_BANDIT_H` + key | sleep-in |

### ON (`on1`, 34 with on Ryzen, code 0)

| Step | Game minute | Result |
|---|---:|---|
| death | 720 | id 4 (victim), 5 (wolf), 6–8;  1–3 numbers receive three new game deaths to test bench |
| `view first` | 721 | watcher 6,15 m: `{"id":"NEWWORLD.ZEN:body:4","kind":"body","name":"тело","npc":"BDT_1000_BANDIT_L","waypoint":"NW_XARDAS_TOWER_VALLEY_09","distance":615,"age":1,"hero_cm":700,"from_hero":"ahead"}`; 4  `body` (victim, mission, immortal, story), the wolf has no string in `npc_view` or in the `physicsTraces`; engine-wheel — `actor_truth: PLAYER` |
| `advance 17`, `view aged` | 738 | same id, `age` 1 → 18 (+17) |
| `save created` | 738 | `session-created.sav`, 5 body |
| `advance 4320`, hero | 5060 | everything 5 spot-on; victim  8,6 m, wolf in 7,3 m |
| hero in 37,4 / 39,3 m and sees | 5061 | everything 5 spot-on |
| hero in 37,1 / 36,1 m, rays closed | 5063 | victim (id 4)  wolf (id 5) is gone; mission, immortal, story spot-on |
|  1 h sleep, hero in 7,9 / 8,3 m from fresh bodies | 5064 → 5124 | sleeper and sleeper_mission in place, shift **0,0 cm** |
|  72 h sleep, hero in 42,2 / 41,4 m, rays closed | 5125 → 9445 | sleeper (id 9) left; sleeper_mission at the place of death, the shift of **0,0 cm**, to the ordering point is not moved |

### OFF (`BODY_TRACES=0`, `off2`, 35 s, code 0)

-  `npc_view` and `physicsTraces` `body` **0** strings: both `traces: []` types main.
- The numbers and minutes of death are recorded as id 4–10, minute 720 and 5063.
- After 3 days on one watch, with the hero in 37 m and the rays closed, all 5 bodies are in place: our rule does not work.
- An hour's sleep gives a vanilla picture.  `deadPoint` (44,5 km) has gone victim, wolf, immortal, story and sleeper. The key bodies are transferred to the ordering points: mission to 405,7 cm, sleeper_mission to 111,0 cm. That's what makes it so different.

The first run of OFF (`off1`) rested on `TIMEOUT=600`: the test bench time stopped at 19,4 from playing time due to a drawdown of the window on the game Ryzen. The same code was repeated after 35 s. `scripts/bench.sh` does not consider the game killed by timeout a failure, so a full run is recognized by the last event `check sleep-far`.

### Save → Exit → Download (`body-traces-reload`, new process)

`SAVE=on1/session-created.sav`,  `python3 scripts/body_traces_compare.py on1 reload1` — **pass**, 5 bodies:
- `id`, `trace_id`, `died_at` (720), `clock_from`, `culprit_truth`, symbols and positions before 0,0 cm match;
-  738, `npc_view` gives `NEWWORLD.ZEN:body:4` with `age: 18`, countdown continues from save.

### Old build save main

`body-traces-legacy-make.bench` run by `origin/main` 9d2a88f46 assembly (before this step), only by common test bench commands;  `session-legacy.sav` (10 MB) with a dead man and a wolf. The new build loads it without errors.

| | ON (`legacy-on`, 20 s) | OFF (`legacy-off`, 19 s) |
|---|---|---|
| number | victim 1, wolf 5, save-style | same |
| `died_at` / start | −1 / 721 = minute-load | same |
| `npc_view` | `body` at victim, **`age: null`** |  `body` no strings |
| +4320 min, hero next | spot-on | spot-on |
| hero in 37,4 / 36,6 m, rays closed | both gone (minute 5044 ≥ 721 + 4320) | spot-on |

After relocation to `origin/main` 3c2dc95c2, the test benchs are repeated to Ryzen: `on3` (50 s), `off3` (38 s), `reload3` and comparison (**pass**). The numbers matched the tables up to a centimeter and a minute.

After revisions (one entry for death, entries for `ZS_Dead` bypassing `onNoHealth`, types with incomplete character set, exclusion of test benchs and training, etc. separation of the body at viewer range) pair repeated on Mac: Ryzen was occupied by the window of another task longer than 30 minutes. The result is `on4` (112 game with) and `off4` (36 s), the code of 0 in both. Numbers, minutes, distances to the hero and outcomes matched the tables; the observer's lines differ no more than in 1 cm. In OFF, the key bodies are shifted to 405,9 and 111,2 cm.

The data is in `.bench/body-traces/{on1,off2,reload1,legacy-make,legacy-on,legacy-off,on3,off3,reload3,on4,off4}/`: `events.jsonl`, `game.log` and both saves.

## Contract and verification

- **`gothic-physics-contract` → `testBodyTraces`**:
  - flag is on by default, deadline 4320;
  -  4319/4320 boundary minutes, hero exactly in 30 m - body remains;
  - sees, `ITM_MISSION`, dragon, `IMMORTAL`, story type, OFF, live, hero, unknown beginning of term - the body remains;
  - the visibility is checked last;
  - `isTrace` for humans, monsters, dragon, OFF, living and hero; `NPCTYPE` 1/4/7 — story, 0/2/3/5/6 - no.
- **`~/.codex/checks/gothic/engine-targets.sh . gothic-physics-contract gothic-ragdoll-contract gothic-ragdoll-save-contract gothic-placed-items-contract`** — all four were completed on Ryzen twice branch-base 029fd3bd2 and after relocation to `origin/main` 3c2dc95c2 (there's added `melee_dodge` and v57). Mac- `Gothic2Notr` build is clean, without warnings in modified files. After the revision, the third run, all four green;  `testBodyTraces` adds one death record (`stampsDeath`) and replaces the missing character with a death record −1 (`storyTypes`).
- **`python3 scripts/check.py run`** — before relocation 104 + 38 + 179 (128 subtests) + 2 passed. After that, `scripts/tests/test_e2e_live.py` 2–3 test drops on its 10-second timeout under load Mac. On pure `origin/main`, the 2 test of the same file fell at the same time, so it's not about this branch.

## Limitations

- Visibility is from the eyes of the hero, not from the camera. The third-person camera hangs 2–3 m behind, so the body behind the low shelter may disappear in plain sight.
- The rays have no range limit, and the body on the open plain remains as long as the hero can see it. The rays are launched once a minute and only to expired bodies beyond 30 m.
- Bodies that the main build or OFF mode has already sent to `deadPoint` (`npcInvalid`), when the flag is turned on, do not return and the 3 rule does not remove days: they are already out of the world and lie in a save like on a save main.
- Fixture puts `NPCTYPE_MAIN` and `IMMORTAL` type inserted by the bandits themselves: live `IMMORTAL` can not be killed by damage. The key in the inventory is the real subject of scripts with `ITM_MISSION`.
- After saving the old build (without writing the `/body-traces` world), the numbers start again when downloading. These may match the body numbers that the server has already memorized `TRACE:`.
- NPC, which has a clean body left in the target or in the queue, can go to it, as well as on main after `Wld_RemoveNpc`.
- `GameSession::initScripts` causes a discharge to the points of routine and at the first entry into the world. Therefore, in ON, bodies killed by the script during the chapter change (`B_KillNpc`) remain at the place of death, rather than go to the site of death `deadPoint`.
- Contract checks permanent {1, 4, 7} and the rule of character substitution; reading the characters themselves from scripts covers only the test bench.
