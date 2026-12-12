# Mobility vob vs. level

## Inventory, 2026-10-16

PR #100 the 21132 table in the Coragona Tavern does not overturn because its convex hull is clamped with a static counter and beam. So, all **943** mobile vob four state worlds tested against level. The check was on the fresh world without a save: `WORLD=<мир> MOVABLE_VOBS=1 scripts/bench.sh movable-census`, parsing — `scripts/movable_census.py`.

- **touching.** `movable clamps 1`  Jolt `CollideShape` for hull in the initial position ZEN. Contact settings are the same as the simulation: `IgnoreBackFaces`, only active edges, gap 1 cm. The request is against `C_Landscape`, `C_Object` and other mobile devices vob.
- **Awakening sample.** `movable wake` wakes all bodies without a push, `movable drift` through 3 and 15 with writes shift from the original posture.

**Connection of penetration and jump on awakening.** Before **4 cm**, the awakening is quiet; this is twice as much as `PenetrationSlop` Jolt (2 cm).

| deepest contact, see | n | median shift, see | p90 | ≥ 2 cm | ≥ 10 cm |
|---|---:|---:|---:|---:|---:|
| < 1 | 116 | 0,4 | 2,9 | 18% | 4% |
| 1–2 | 103 | 0,0 | 1,1 | 7% | 2% |
| 2–3 | 102 | 0,5 | 0,9 | 5% | 0% |
| 3–4 | 73 | 1,3 | 2,2 | 14% | 1% |
| 4–5 | 73 | 2,3 | 2,9 | 64% | 4% |
| 5–7 | 74 | 3,6 | 5,0 | 91% | 1% |
| 7–10 | 69 | 5,6 | 20,3 | 97% | 19% |
| 10–20 | 122 | 10,6 | 26,7 | 98% | 57% |
| ≥ 20 | 147 | 28,0 | 96,8 | 99% | 91% |

**Groups.** Each item falls into the first suitable group:

- "hanging" - from below nothing closer to 1 cm;
- "grown" - penetration deeper than 4 cm into the wall, floor, structure or neighboring moving thing; lid-smallness is not considered;
- "holds" - on the lid is a static vob larger than 80 cm;
- "small" thing – on the cover is a static vob to 80 cm;
- "it's okay." Everything else.

| map | everything | hanging | wall | floor | construction | movable | hold | trifle | fine |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NEWWORLD | 566 | 30 | 53 | 153 | 16 | 77 | 5 | 47 | 185 |
| OLDWORLD | 233 | 22 | 17 | 72 | 6 | 15 | 8 | 1 | 92 |
| ADDONWORLD | 119 | 12 | 3 | 52 | 4 | 0 | 3 | 7 | 38 |
| DRAGONISLAND | 25 | 0 | 4 | 6 | 2 | 5 | 0 | 1 | 7 |
| **everything** | **943** | **64** | **77** | **283** | **28** | **97** | **16** | **56** | **322** |

| class | everything | hanging | wall | floor | construction | neighbouring | hold | trifle | fine |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| barrel | 374 | 25 | 28 | 169 | 16 | 5 | 3 | 11 | 117 |
| crate | 246 | 25 | 6 | 56 | 5 | 15 | 8 | 4 | 127 |
| cupboard | 146 | 4 | 22 | 11 | 4 | 70 | 0 | 6 | 29 |
| table | 177 | 10 | 21 | 47 | 3 | 7 | 5 | 35 | 49 |

**Shift on awakening without push, by groups**, cm:

| group | n | median | p90 | max | ≥ 10 cm |
|---|---:|---:|---:|---:|---:|
| hanging | 64 | 8,2 | 70 730 | 70 740 | 30 |
| wall | 77 | 5,0 | 17,7 | 70 592 | 18 |
| floor | 283 | 7,6 | 42,4 | 66 212 | 124 |
| construction | 28 | 9,8 | 62,8 | 1 423 | 13 |
| movable | 97 | 20,7 | 79,0 | 214,5 | 65 |
| hold | 16 | 1,0 | 2,7 | 4,9 | 0 |
| trifle | 56 | 0,6 | 1,5 | 7,0 | 0 |
| fine | 322 | 0,4 | 2,2 | 205,9 | 8 |

Hanging and deep-grown fall through the floor to the **707 m**. Of the eight "in order" shifts ≥ 10 cm, four are cascades from a neighbor that hangs or grows. Four more - tables and a barrel on an uneven floor, slide on 16–23 cm.

**Who's holding up:**

- **trifle** — `NW_CITY_CANDLE_01` **55**, `DT_BOOKS_01` 1. Candle children: fire sprite `FIRE_COMPLETE_A0.TGA` and 1–2 `zCVobLight`. In the ZEN tree, the candle almost never lies under the furniture: from the 943, the mobile candle-child has a movable candle 4;
- **hold** — `AW_CRATEPILE_01` 7,  `ADDON_MISC_BOHLEN_01` boards across 2, `DT_BOOKS_01` 2, `NW_CITY_WEAPON_BAG_01` 2, shield, `NW_CITY_CUPBOARD_RICH_02`, `CAULDRON_OC`;
- **movable** —  `NW_CITY_CUPBOARD_POOR_01/02` rows inserted into each other up to 88 cm (71), stacks `AW_CRATE_01` (13);
- **floor** —  264 landscape, carpets `NW_CITY_CARPET_*` 11; depth: 4–7 cm - 100, 7–10 cm - 45, 10–20 cm - 80, ≥ 20 cm — 58;
- **wall** — landscape walls, such as a table in the wall of the Old Camp in 46,7 cm.

**Table 21132 from PR #100.** Hull enters the rack on 2,8 cm and in the beam on 2,0 cm; hanging-up edge-on. This is less than the threshold, so the table is "in order": it can be pushed away from the rack and beam, you can not overturn it in their direction. The 21133 and 21134 tables have candles. The 21135 table from the noise test bench only touches the beams.

**User decision.**

- The candle becomes mobile: fire and light travel with it.
- Things that hang, grow deeper than 4 cm or hold a large static, when loaded remain static, as when you are not using the device `movable_vobs=0`.
- The rest are mobile: touch on one side is physically correct.

## Correction

**PASS requirements Updated in the Review:** maximum awakening is not greater than 1 m, not less than 95% of the total sample of four worlds is less than 5 cm, all things more than 10 cm are listed below.  **1154 candidate** checked, of which **580 static / 574 mobile**; **558/574 (97,21%)** moved less than 5 cm, maximum **38,939 cm**, no failures through the world. The share is considered by the total number of things, not the average percentage of cards;  OLDWORLD — **92,93%**, the other three cards are higher 95%. The Geometric Rule and the ZEN-ID Exceptions Have Not Changed. NEWWORLD received on the already performed sample, not re-started.

The engine tests all hull after creating a complete vob tree, before the first step of simulation and applying shifted poses from the save. Contacts are requested with simulation settings and 1 cm; decisions are made simultaneously, until the exclusion is replaced hull starting-stir `C_Object`. Deep Couple Rules Out Both Things. In the original `movable_vobs=0`, the original geometry is also checked, then the OFF path is restored: later inclusion uses the original solution, regardless of the open doors and saves. The shifted saved posture of the excluded thing is ignored with one line in the log.

`NW_CITY_CANDLE_01`  `DT_BOOKS_01` added as small things that don't block walking. Measured weight of **0,319520–0,319604 kg** candle, stacks of books **2,032626–2,032640 kg**.  vob daughters get physical posture with initial local displacement; independent dynamic body is passed through. Light updates the source position, sprites the decal position and its data for GPU. Original tree matrices and save format are retained.

### Before and after census

The reasons are mutually exclusive: "first"it hangs, then deep penetration, then it "holds". The column "movable" combines the former "trifles" and "in order". The "after" lines include new candles and books. Time – contact request, classification and recovery of initial collisions, without loading the interferences and initial construction hull.

| map/state | everything | hanging | wall | floor | construction | movable | hold | static | moveable | check-up |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NEWWORLD up to | 566 | 30 | 53 | 153 | 16 | 77 | 5 | 334 | 232 | — |
| NEWWORLD after | 744 | 46 | 54 | 153 | 11 | 81 | 4 | 349 | 395 | 84,869 |
| OLDWORLD up to | 233 | 22 | 17 | 72 | 6 | 15 | 8 | 140 | 93 | — |
| OLDWORLD after | 240 | 22 | 17 | 72 | 6 | 17 | 7 | 141 | 99 | 11,466 |
| ADDONWORLD up to | 119 | 12 | 3 | 52 | 4 | 0 | 3 | 74 | 45 | — |
| ADDONWORLD after | 138 | 13 | 3 | 52 | 4 | 0 | 2 | 74 | 64 | 4,672 |
| DRAGONISLAND up to | 25 | 0 | 4 | 6 | 2 | 5 | 0 | 17 | 8 | — |
| DRAGONISLAND after | 32 | 0 | 4 | 6 | 1 | 5 | 0 | 16 | 16 | 0,746 |
| **all** | **943** | **64** | **77** | **283** | **28** | **97** | **16** | **565** | **378** | — |
| **after** | **1154** | **81** | **78** | **283** | **22** | **103** | **13** | **580** | **574** | — |

Previous 943 Things Now Have **558 static / 385 mobile**: Seven Things Freed After Translating Small Things From Top to Dynamics. In all four worlds **1154/1154 the engine was designed to coincide with an independent `scripts/movable_census.py` (`decide_all` / `decide`)**. Two previous NEWWORLD processes have selected the same set of 744 things; the first test was 85,927 ms, the final – 84,869 ms.

| map | candle-light | candles | candle-moving | book-book | books are static | book-books |
|---|---:|---:|---:|---:|---:|---:|
| NEWWORLD | 157 | 16 | 141 | 21 | 3 | 18 |
| OLDWORLD | 0 | 0 | 0 | 7 | 2 | 5 |
| ADDONWORLD | 18 | 1 | 17 | 1 | 0 | 1 |
| DRAGONISLAND | 7 | 0 | 7 | 0 | 0 | 0 |
| **everything** | **182** | **17** | **165** | **29** | **5** | **24** |

Static candles: **15 hanging 2 grooved movable**; book: **2 hang / 1 in the wall / 2 in the adjacent mobile**. The rest of us are in the rule. In all 141 movable NEWWORLD candles, the awakening yielded less than 5 cm, a maximum of 2,611 cm.

**Moving things with a `item` solution and static trifle on top that's not candlelight or books: 0; there are no visuals like that.**

### Awakening

Fresh worlds: `WORLD=<мир>.ZEN MOVABLE_VOBS=1 NO_BUILD=1 scripts/bench.sh movable-census <каталог>`. Awakening of all remaining dynamic bodies without momentum, control through 3 and 15 s The test bench retains the maximum shift over the entire interval, including the time jump, not just the last pose. All 574 of the body is measured, there are no non-numerical or missing values.

| map | mobile/measured | less than 5 cm | maximum, cm | more than 100 cm |
|---|---:|---:|---:|---:|
| NEWWORLD | 395 / 395 | 386 / 395 (97,72%) | 31,544 | 0 |
| OLDWORLD | 99 / 99 | 92 / 99 (92,93%) | 38,939 | 0 |
| ADDONWORLD | 64 / 64 | 64 / 64 (100%) | 4,075 | 0 |
| DRAGONISLAND | 16 / 16 | 16 / 16 (100%) | 2,386 | 0 |
| **everything** | **574 / 574** | **558 / 574 (97,21%)** | **38,939** | **0** |

All things with a maximum shift greater than 10 cm:

| map | ZEN-ID | visual | maximum, cm | at the end of 15 s, cm | cause by initial contact |
|---|---:|---|---:|---:|---|
| NEWWORLD | 20647 | DT_BOOKS_01 | 31,544 | 31,544 | lies on the movable table 20681, penetration of 2,355 cm; he is on a sliding footing and relative to it |
| NEWWORLD | 20681 | DT_TABLE_V2 | 23,547 | 23,547 | shrinkage; reliance on the landscape with penetration of 3,138 cm, below the threshold; before the edit slipped to 23,4 cm |
| NEWWORLD | 25640 | NW_HARBOUR_BARREL_01 | 19,371 | 15,897 | baseline on the landscape with penetration of 0,560 cm; shrinkage/swinging |
| NEWWORLD | 17538 | NW_HARBOUR_BARREL_01 | 17,867 | 3,957 | reliance on the landscape with penetration of 0,889 cm; partial-return |
| OLDWORLD | 583 | AW_CRATE_01 | 38,939 | 38,850 | top box on 1030, penetration of 0,705 cm; tilt and shrinkage of the movable support in the stack |
| OLDWORLD | 1030 | AW_CRATE_01 | 15,519 | 15,519 | it is based on a 1029 box with a gap of 0,933 cm, holds 583; slope near-stack 15° |
| OLDWORLD | 624 | AW_CRATE_01 | 14,664 | 5,730 | top box on 625 with a gap of 0,881 cm; shrinkage pole-swing |
| OLDWORLD | 1009 | AW_CRATE_01 | 12,748 | 12,745 | relying on static AW_CRATEPILE_01 and mobile 1007; depth 0,723 / 0,688 cm, shrinkage at the border of two supports |
| OLDWORLD | 625 | AW_CRATE_01 | 11,224 | 4,525 | the middle box between 1024 and 624; penetration into the support of 1,357 cm, temporary swing with partial return |

 OLDWORLD causes are established by initial contacts, tilt and shift, without separate visual run. Two more boxes OLDWORLD moved more 5 cm, but less 10: **1024 — 8,118 cm** (at the end 3,475 see the bottom of the same chain is 687 → 1024 → 625 → 624), **1107 — 5,385 cm** (at the end of 5,382 cm, support for 1106 box with 1,000 cm). These seven boxes explain local 92,93%; they are included in the total share without exception.

The old 30 cm threshold in NEWWORLD previously gave 36,859 cm and after correcting the initially overstated masses - 31,544 cm. In (Claude), table subsidence and book movement are considered natural, the threshold is replaced by 1 m; geometric rule, friction and initial postures for acceptance did not change.

### Candle on the table

`MOVABLE_VOBS=1 NO_BUILD=1 scripts/bench.sh movable-candle <каталог>` on the same old Khorinis save as the two game booths below. Selected **table 21134**, **22912** candle, free side 99,928 cm. A pair of opposite native impulses are applied to the edge of the countertop and the center of mass, as in the case of `physics-noise`.

`python3 scripts/movable_candle_compare.py <каталог>` — **10/10 PASS**.  4000 gaming MS performed 122 surveillance. Maximum table tilt — **179,999985°**; the candle left the tabletop and moved to **294,161 cm**. Images read the positions of the real visual/data light sources, not just the matrix of the tree vob.

| candle-child | ZEN-ID | maximum displacement, cm | maximum error of the initial displacement relative to the candle, see |
|---|---:|---:|---:|
| FIRE_COMPLETE_A0.TGA | 22913 | 333,410 | 0,001329 |
| zCVobLight | 22915 | 365,632 | 0,000122 |
| zCVobLight | 22916 | 349,345 | 0,001368 |

The frame is saved at the first separation of the candle and the tilt is greater 45°; maximum 180° measured over the entire run:

 `.bench/movable-clamps-candle/movable-candle-tip.png`: 21134 table capsizes, 22912 candle with fire and light leaves tabletop.

### Game checks

| check-up | result |
|---|---|
| build `Gothic2Notr` | PASS, including updated test bench preparation |
| `check-physics` | PASS; five new geometry/save/switching contract scenarios and existing contracts |
| `movable-census`, four-world | PASS  558/574 less than 5 cm, maximum 38,939 cm, no dips |
| `movable-candle` | 10/10 PASS;  21134 — 180°, fire and two lights within 0,001368 cm |
| playful `movable-vobs` | PASS: 19 things **0 cm for 60 000 ms**, 0 awake without intervention |
| `physics-noise` | **24/24 PASS**, table 21135 — **145,111786°  2 with** |

 `movable-vobs` was observed with **12 permitted map vob** (4 table, 4 barrel, 4 candle) and **7 tableware**. The test bench preparation uses the geometrically resolved `ok`/`item` directory equally when ON/OFF; the things that are excluded are static in the real world. Walk shifted floor mug to **32,716 cm**, NPC passed **313,087 cm**. A real fireball moved **9 things are more than 20 cm**, including a table and a candle;  15 with all 19 things asleep. Full save recorded, **9 754 006 byte**.

In `physics-noise`, turn to hit - for **667 ms**, **21/21**, the event received a sound, the wall and range cut off listeners, the immunity of the real Coragon dialogue passed. New game checks of candle, furniture and noise passed on first try; ADDONWORLD and DRAGONISLAND from the first run. OLDWORLD it was not repeated: the total share of the four worlds passes the chosen threshold, the local share is saved in the table.

The first launch of the new `check-physics` in the previous stage revealed a mistake in preparing a static test box: the wrong direction of the original triangles after the conversion of Gothic → physical interference. The test mesh was corrected, then all `check-physics` passed. The wall contract measured penetration **4,999994 cm**; pair contact, small change on top and large cargo are also checked. OFF contract → initial geometry → movement of obstacles → ON confirmed the independence of the solution from the current obstacle posture. The contract for downloading a shifted save of the excluded thing confirmed the initial pose and the absence of a trace, in the log - one line.

Local reference measurements: `.bench/movable-clamps-NEWWORLD-final/`, `.bench/movable-clamps-OLDWORLD/`, `.bench/movable-clamps-ADDONWORLD/`, `.bench/movable-clamps-DRAGONISLAND/` (`movable-clamps.jsonl`, `movable-drift.jsonl`, `game.log`); analysis — `python3 scripts/movable_census.py <четыре каталога>`. Game test benchs: `.bench/movable-clamps-candle/`, `.bench/movable-clamps-movable-vobs/`, `.bench/movable-clamps-physics-noise/`, the results of the corresponding readers — `movable-candle-result.json` / `result.json`.

Hero, `CharacterVirtual`, NPC movement and decisions, noise and footprints, ragdolls did not change.  `pytest` and e2e are not fully operational. PR prepared for Claude review, merger and layout not performed.
