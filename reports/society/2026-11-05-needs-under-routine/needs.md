# Needs under schedule: tables

 `d61da63506831f77` unloading, `40427f4db371c519` setting, grain 0. People - `person` unloading. Tables are written by `scripts/society_needs_report.py`, conclusions are in README.

## Day, 370 person

| Need | They make a sedative state | We got to "low." | We got to "critically." | Clock in "Critical": the median of all | median | maximum |
|---|---|---|---|---|---|---|
| food | 51 | 344 | 323 | 10,0 | 10,4 | 12,2 |
| sleep | 105 | 355 | 271 | 5,0 | 6,1 | 8,3 |
| toilet | 2 | 369 | 369 | 16,8 | 16,8 | 17,7 |
| intercourse | 120 | 208 | 151 | 0,0 | 3,7 | 9,4 |
| case | 185 | 233 | 209 | 7,9 | 12,8 | 14,6 |
| faith | 13 | 0 | 0 | 0,0 | 0,0 | 0,0 |
| leisure | 42 | 279 | 209 | 0,7 | 2,8 | 5,2 |

Does a person make at least one state for a run that quenches the need: reached the critical "/ people," the median of the clock in "the critical".

| Need | Got something to quench | Nothing to quench |
|---|---|---|
| food | 4/51, 0,0 h | 319/319, 10,4 h |
| sleep | 6/105, 0,0 h | 265/265, 6,1 h |
| toilet | 1/2, 2,5 h | 368/368, 16,8 h |
| intercourse | 1/120, 0,0 h | 150/250, 1,7 h |
| case | 26/185, 0,0 h | 183/185, 13,0 h |
| faith | 0/13, 0,0 h | 0/357, 0,0 h |
| leisure | 0/42, 0,0 h | 209/328, 1,1 h |

In what states do the clocks pass in "critical the" (proportion of man-hours):

- food: `ZS_SLEEP` 19%, `ZS_STAND_GUARDING` 14%, `ZS_SMALLTALK` 12%, `ZS_SIT_CAMPFIRE` 8%, `ZS_STAND_ARMSCROSSED` 7%
- sleep: `ZS_STAND_GUARDING` 18%, `ZS_SMALLTALK` 13%, `ZS_SIT_CAMPFIRE` 10%, `ZS_BANDIT` 8%, `ZS_STAND_ARMSCROSSED` 8%
- toilet: `ZS_STAND_GUARDING` 14%, `ZS_SLEEP` 13%, `ZS_SMALLTALK` 13%, `ZS_STAND_ARMSCROSSED` 8%, `ZS_BANDIT` 6%
- intercourse: `ZS_STAND_GUARDING` 25%, `ZS_STAND_ARMSCROSSED` 16%, `ZS_MM_RTN_ROAM` 8%, `ZS_STAND_EATING` 6%, `ZS_BANDIT` 6%
- case: `ZS_SMALLTALK` 19%, `ZS_STAND_ARMSCROSSED` 12%, `ZS_BANDIT` 11%, `ZS_SLEEP` 11%, `ZS_MM_RTN_ROAM` 10%
- leisure: `ZS_STAND_GUARDING` 17%, `ZS_SIT_CAMPFIRE` 12%, `ZS_SMALLTALK` 11%, `ZS_MM_RTN_ROAM` 10%, `ZS_STAND_ARMSCROSSED` 7%

Worst of all for each need (hours in "critical" for running):

- food: Tramp (`BDT_1002_BANDIT_L#1`, bandits, `ZS_BANDIT`) 12,2; Fenya (`VLK_476_FENIA#0`, townspeople, `ZS_STAND_GUARDING`) 12,2; Workers (`VLK_4005_ARBEITER#0`, townspeople, `ZS_STAND_SWEEPING`) 12,2; Saturas (`KDW_1400_ADDON_SATURAS_NW#0`, Water Magicians, `ZS_STUDY_WP`) 12,2; Boltan (`MIL_313_BOLTAN#0`, militia, `ZS_SIT_CHAIR`) 12,1
- sleep: Lares (`VLK_449_LARES#0`, no guild, `ZS_STAND_GUARDING`) 8,3; Bandit (`BDT_10313_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 8,3; Mo (`VLK_432_MOE#0`, no guild, `ZS_STAND_GUARDING`) 8,3; Bandit (`BDT_1047_BANDIT_L#0`, bandits, `ZS_SIT_CAMPFIRE`) 8,3; Knight (`PAL_234_RITTER#0`, Paladin, `ZS_SMALLTALK`) 8,3
- WC: Ship's Guard (`PAL_220_SCHIFFSWACHE#0`, Paladins, `ZS_STAND_GUARDING`) 17,7; Knight (`PAL_240_RITTER#0`, Paladin, `ZS_STAND_GUARDING`) 17,7; Bandit (`BDT_10312_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 17,7; Kathi (`BAU_941_KATI#0`, settlers, `ZS_STAND_ARMSCROSSED`) 17,7; Peasant (`BAU_920_BAUER#0`, peasants, `ZS_SMALLTALK`) 17,7
- communication: Coragon (`VLK_420_CORAGON#0`, citizens, `ZS_STAND_ARMSCROSSED`) 9,4; Borka (`VLK_434_BORKA#0`, townspeople, `ZS_STAND_ARMSCROSSED`) 9,1; Rosie (`BAU_936_ROSI#0`, peasants, `ZS_COOK_STOVE`) 9,1; Garwig (`NOV_608_GARWIG#0`, novices, `ZS_GUARD_HAMMER`) 9,0; Rupert (`VLK_458_RUPERT#0`, townspeople, `ZS_PEE`) 8,6
- case: Sentenza (`SLD_814_SENTENZA#0`, mercenaries, `ZS_STAND_EATING`) 14,6; Orc Warrior (`ORCWARRIOR_ROAM#2`, Orcs, `ZS_MM_RTN_ROAM`) 14,6; Orc Warrior (`ORCWARRIOR_ROAM#15`, Orcs, `ZS_MM_RTN_ROAM`) 14,6; Bandit (`BDT_10302_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_STAND_ARMSCROSSED`) 14,6; Meldor (`VLK_415_MELDOR#0`, townspeople, `ZS_SMOKE_JOINT`) 14,6
- leisure: Peasant (`BAU_972_BAUER#0`, settlers, `ZS_SMALLTALK`) 5,2; Orc Shaman (`ORCSHAMAN_SIT#2`, orcs, `ZS_MM_RTN_ORCSIT`) 5,1; Bandit (`BDT_10312_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 5,1; Orc Warrior (`ORCWARRIOR_ROAM#5`, Orcs, `ZS_MM_RTN_ROAM`) 5,1; Buster (`SLD_802_BUSTER#0`, mercenaries, `ZS_SMALLTALK`) 5,1

By guilds: hours in "critical" per day per person, in brackets - the proportion of those who reached him.

| | People | food | sleep | toilet | intercourse | case | faith | leisure |
|---|---|---|---|---|---|---|---|---|
| townspeople | 92 | 6,9 (70%) | 2,2 (44%) | 16,4 (99%) | 0,9 (21%) | 5,9 (55%) | 0,0 (0%) | 0,6 (25%) |
| bandits | 50 | 10,4 (100%) | 5,9 (98%) | 16,9 (100%) | 1,5 (50%) | 10,8 (84%) | 0,0 (0%) | 2,0 (76%) |
| paladin | 41 | 10,4 (100%) | 5,2 (83%) | 16,8 (100%) | 1,6 (49%) | 3,5 (32%) | 0,0 (0%) | 2,1 (73%) |
| settler | 40 | 8,9 (88%) | 4,8 (82%) | 16,7 (100%) | 1,3 (30%) | 4,5 (48%) | 0,0 (0%) | 1,8 (70%) |
| militia | 28 | 9,2 (89%) | 3,9 (75%) | 16,7 (100%) | 1,8 (57%) | 3,2 (29%) | 0,0 (0%) | 1,4 (54%) |
| hired-man | 25 | 8,4 (88%) | 3,8 (72%) | 16,8 (100%) | 0,8 (28%) | 9,0 (72%) | 0,0 (0%) | 1,4 (52%) |
| orcs | 23 | 10,0 (100%) | 6,0 (100%) | 16,7 (100%) | 2,6 (87%) | 13,4 (100%) | 0,0 (0%) | 3,0 (87%) |
| peasantry | 21 | 7,9 (76%) | 4,7 (76%) | 16,9 (100%) | 1,6 (33%) | 6,3 (62%) | 0,0 (0%) | 1,5 (67%) |
| guildless | 18 | 8,9 (89%) | 6,4 (94%) | 16,9 (100%) | 2,6 (56%) | 7,4 (61%) | 0,0 (0%) | 2,0 (78%) |
| novice | 14 | 9,6 (93%) | 1,5 (29%) | 16,6 (100%) | 1,5 (29%) | 4,9 (36%) | 0,0 (0%) | 0,2 (14%) |
| fire-bender | 11 | 10,9 (100%) | 5,6 (82%) | 16,9 (100%) | 2,1 (64%) | 3,5 (27%) | 0,0 (0%) | 1,6 (55%) |
| water-magicians | 6 | 11,0 (100%) | 5,8 (100%) | 16,5 (100%) | 3,8 (67%) | 4,8 (33%) | 0,0 (0%) | 2,4 (83%) |
| pirate | 1 | 10,3 (100%) | 3,5 (100%) | 17,0 (100%) | 0,0 (0%) | 12,9 (100%) | 0,0 (0%) | 4,0 (100%) |

By occupation of the day (the state where a person spends the most time without sleep): hours in the "critical" per day per person, in brackets - the proportion of those who have reached him.

| | People | food | sleep | toilet | intercourse | case | faith | leisure |
|---|---|---|---|---|---|---|---|---|
| ZS_STAND_GUARDING | 61 | 9,5 (93%) | 4,8 (80%) | 16,6 (100%) | 2,4 (67%) | 0,0 (5%) | 0,0 (0%) | 1,6 (66%) |
| ZS_SMALLTALK | 56 | 8,6 (88%) | 3,9 (66%) | 16,7 (100%) | 0,0 (0%) | 11,1 (88%) | 0,0 (0%) | 1,3 (52%) |
| ZS_STAND_ARMSCROSSED | 38 | 9,7 (95%) | 4,1 (76%) | 16,8 (100%) | 2,6 (60%) | 11,6 (100%) | 0,0 (0%) | 1,4 (58%) |
| ZS_BANDIT | 22 | 10,6 (100%) | 5,9 (100%) | 16,8 (100%) | 1,5 (59%) | 12,7 (100%) | 0,0 (0%) | 1,8 (73%) |
| ZS_MM_RTN_ROAM | 18 | 10,1 (100%) | 6,2 (100%) | 16,5 (100%) | 2,5 (89%) | 13,4 (100%) | 0,0 (0%) | 3,2 (94%) |
| ZS_SIT_BENCH | 14 | 8,1 (79%) | 3,4 (57%) | 16,8 (100%) | 1,8 (43%) | 10,9 (100%) | 0,0 (0%) | 1,0 (36%) |
| ZS_PICK_FP | 12 | 9,2 (92%) | 4,1 (75%) | 16,6 (100%) | 0,3 (17%) | 0,1 (25%) | 0,0 (0%) | 1,8 (58%) |
| ZS_PRACTICE_SWORD | 12 | 10,1 (100%) | 2,5 (42%) | 16,8 (100%) | 0,0 (0%) | 0,0 (8%) | 0,0 (0%) | 0,8 (42%) |
| ZS_GUARD_PASSAGE | 11 | 9,9 (100%) | 5,9 (100%) | 16,9 (100%) | 1,0 (55%) | 0,0 (0%) | 0,0 (0%) | 2,8 (73%) |
| ZS_SIT_THRONE | 11 | 10,4 (100%) | 3,6 (55%) | 17,0 (100%) | 1,2 (27%) | 0,0 (0%) | 0,0 (0%) | 1,3 (36%) |
| ZS_RAKE_FP | 9 | 8,5 (89%) | 4,2 (67%) | 16,6 (100%) | 0,0 (0%) | 0,0 (0%) | 0,0 (0%) | 1,9 (67%) |
| ZS_SIT_CAMPFIRE | 9 | 10,2 (100%) | 5,9 (100%) | 16,6 (100%) | 0,0 (0%) | 13,1 (100%) | 0,0 (0%) | 3,2 (100%) |

## 7 day, 370 person

| Need | They make a sedative state | We got to "low." | We got to "critically." | Clock in "Critical": the median of all | median | maximum |
|---|---|---|---|---|---|---|
| food | 51 | 348 | 339 | 154,0 | 154,3 | 156,2 |
| sleep | 105 | 360 | 297 | 149,0 | 149,7 | 152,3 |
| toilet | 2 | 369 | 369 | 160,8 | 160,8 | 161,7 |
| intercourse | 120 | 258 | 251 | 140,8 | 145,7 | 153,4 |
| case | 185 | 233 | 217 | 80,2 | 156,8 | 158,6 |
| faith | 13 | 256 | 252 | 67,8 | 79,8 | 130,1 |
| leisure | 42 | 333 | 331 | 144,7 | 145,1 | 149,2 |

Does a person make at least one state for a run that quenches the need: reached the critical "/ people," the median of the clock in "the critical"; same for the last 7 day.

| Need | Got something to quench | Nothing to quench |
|---|---|---|
| food | 20/51, 0,0 h; last day 20/51, 0,0 h | 319/319, 154,4 h; last day 319/319, 24,0 h |
| sleep | 32/105, 0,0 h; last day 32/105, 0,0 h | 265/265, 150,1 h; last day 265/265, 24,0 h |
| toilet | 1/2, 28,1 h; last day 1/2, 4,2 h | 368/368, 160,8 h; last day 368/368, 24,0 h |
| intercourse | 3/120, 0,0 h; last day 3/120, 0,0 h | 248/250, 145,7 h; last day 248/250, 24,0 h |
| case | 34/185, 0,0 h; last day 33/185, 0,0 h | 183/185, 157,0 h; last day 183/185, 24,0 h |
| faith | 0/13, 0,0 h; last day 0/13, 0,0 h | 252/357, 70,3 h; last day 252/357, 24,0 h |
| leisure | 6/42, 0,0 h; last day 6/42, 0,0 h | 325/328, 145,1 h; last day 325/328, 24,0 h |

In what states do the clocks pass in "critical the" (proportion of man-hours):

- food: `ZS_STAND_GUARDING` 16%, `ZS_SMALLTALK` 14%, `ZS_SLEEP` 9%, `ZS_STAND_ARMSCROSSED` 9%, `ZS_BANDIT` 7%
- sleep: `ZS_STAND_GUARDING` 17%, `ZS_SMALLTALK` 14%, `ZS_STAND_ARMSCROSSED` 9%, `ZS_BANDIT` 8%, `ZS_MM_RTN_ROAM` 7%
- toilet: `ZS_STAND_GUARDING` 14%, `ZS_SMALLTALK` 13%, `ZS_SLEEP` 10%, `ZS_STAND_ARMSCROSSED` 8%, `ZS_BANDIT` 6%
- intercourse: `ZS_STAND_GUARDING` 21%, `ZS_STAND_ARMSCROSSED` 11%, `ZS_BANDIT` 9%, `ZS_SLEEP` 8%, `ZS_MM_RTN_ROAM` 7%
- case: `ZS_SMALLTALK` 21%, `ZS_STAND_ARMSCROSSED` 14%, `ZS_BANDIT` 12%, `ZS_MM_RTN_ROAM` 10%, `ZS_SLEEP` 6%
- faith: `ZS_STAND_GUARDING` 22%, `ZS_SMALLTALK` 14%, `ZS_STAND_ARMSCROSSED` 9%, `ZS_SLEEP` 7%, `ZS_GUARD_PASSAGE` 5%
- leisure: `ZS_STAND_GUARDING` 16%, `ZS_SMALLTALK` 14%, `ZS_STAND_ARMSCROSSED` 9%, `ZS_SLEEP` 8%, `ZS_BANDIT` 7%

Worst of all for each need (hours in "critical" for running):

- food: Tramp (`BDT_1002_BANDIT_L#1`, bandits, `ZS_BANDIT`) 156,2; Fenya (`VLK_476_FENIA#0`, townspeople, `ZS_STAND_GUARDING`) 156,2; Workers (`VLK_4005_ARBEITER#0`, townspeople, `ZS_STAND_SWEEPING`) 156,2; Saturas (`KDW_1400_ADDON_SATURAS_NW#0`, Water Magicians, `ZS_STUDY_WP`) 156,2; Boltan (`MIL_313_BOLTAN#0`, militia, `ZS_SIT_CHAIR`) 156,1
- sleep: Lares (`VLK_449_LARES#0`, no guild, `ZS_STAND_GUARDING`) 152,3; Bandit (`BDT_10313_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 152,3; Mo (`VLK_432_MOE#0`, no guild, `ZS_STAND_GUARDING`) 152,3; Bandit (`BDT_1047_BANDIT_L#0`, bandits, `ZS_SIT_CAMPFIRE`) 152,3; Knight (`PAL_234_RITTER#0`, Paladin, `ZS_SMALLTALK`) 152,3
- WC: Ship's Guard (`PAL_220_SCHIFFSWACHE#0`, Paladins, `ZS_STAND_GUARDING`) 161,7; Knight (`PAL_240_RITTER#0`, Paladin, `ZS_STAND_GUARDING`) 161,7; Bandit (`BDT_10312_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 161,7; Kathi (`BAU_941_KATI#0`, settlers, `ZS_STAND_ARMSCROSSED`) 161,7; Peasant (`BAU_920_BAUER#0`, peasants, `ZS_SMALLTALK`) 161,7
- communication: Coragon (`VLK_420_CORAGON#0`, citizens, `ZS_STAND_ARMSCROSSED`) 153,4; Borka (`VLK_434_BORKA#0`, townspeople, `ZS_STAND_ARMSCROSSED`) 153,1; Rosie (`BAU_936_ROSI#0`, peasants, `ZS_COOK_STOVE`) 153,1; Garwig (`NOV_608_GARWIG#0`, novices, `ZS_GUARD_HAMMER`) 153,0; Rupert (`VLK_458_RUPERT#0`, townspeople, `ZS_PEE`) 152,6
- case: Sentenza (`SLD_814_SENTENZA#0`, mercenaries, `ZS_STAND_EATING`) 158,6; Orc Warrior (`ORCWARRIOR_ROAM#2`, Orcs, `ZS_MM_RTN_ROAM`) 158,6; Orc Warrior (`ORCWARRIOR_ROAM#15`, Orcs, `ZS_MM_RTN_ROAM`) 158,6; Bandit (`BDT_10302_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_STAND_ARMSCROSSED`) 158,6; Meldor (`VLK_415_MELDOR#0`, townspeople, `ZS_SMOKE_JOINT`) 158,6
- faith: Pyrocar (`KDF_500_PYROKAR#0`, Fire Magicians, `ZS_SIT_THRONE`) 130,1; Knight (`PAL_298_RITTER#0`, Paladin, `ZS_GUARD_PASSAGE`) 128,8; Heaglas (`KDF_510_HYGLAS#0`, Fire Magicians, `ZS_READ_BOOKSTAND`) 128,5; Cerpentes (`KDF_501_SERPENTES#0`, Fire Magicians, `ZS_SIT_THRONE`) 128,4; Ship's Guard (`PAL_225_SCHIFFSWACHE#0`, Paladins, `ZS_STAND_GUARDING`) 128,3
- leisure: Peasant (`BAU_972_BAUER#0`, settlers, `ZS_SMALLTALK`) 149,2; Orc Shaman (`ORCSHAMAN_SIT#2`, orcs, `ZS_MM_RTN_ORCSIT`) 149,1; Bandit (`BDT_10312_ADDON_RANGERBANDIT_L#0`, bandits, `ZS_BANDIT`) 149,1; Orc Warrior (`ORCWARRIOR_ROAM#5`, Orcs, `ZS_MM_RTN_ROAM`) 149,1; Buster (`SLD_802_BUSTER#0`, mercenaries, `ZS_SMALLTALK`) 149,1

By guilds: hours in "critical" per day per person, in brackets - the proportion of those who reached him.

| | People | food | sleep | toilet | intercourse | case | faith | leisure |
|---|---|---|---|---|---|---|---|---|
| townspeople | 92 | 15,3 (84%) | 10,3 (70%) | 22,5 (99%) | 10,5 (53%) | 10,5 (62%) | 8,5 (98%) | 14,7 (76%) |
| bandits | 50 | 22,1 (100%) | 21,0 (98%) | 23,0 (100%) | 15,8 (76%) | 18,8 (84%) | 0,0 (0%) | 20,4 (98%) |
| paladin | 41 | 22,1 (100%) | 17,8 (83%) | 23,0 (100%) | 14,1 (68%) | 6,1 (32%) | 16,5 (95%) | 19,3 (93%) |
| settler | 40 | 19,4 (90%) | 17,7 (82%) | 23,0 (100%) | 10,8 (52%) | 8,0 (50%) | 10,3 (95%) | 18,8 (92%) |
| militia | 28 | 19,9 (93%) | 16,1 (82%) | 23,0 (100%) | 16,2 (79%) | 5,1 (29%) | 10,2 (100%) | 18,5 (89%) |
| hired-man | 25 | 18,9 (88%) | 14,7 (72%) | 23,0 (100%) | 12,2 (60%) | 15,3 (72%) | 0,0 (0%) | 18,8 (92%) |
| orcs | 23 | 22,0 (100%) | 21,4 (100%) | 22,9 (100%) | 20,9 (100%) | 22,5 (100%) | 0,0 (0%) | 21,0 (100%) |
| peasantry | 21 | 16,8 (76%) | 16,4 (76%) | 23,0 (100%) | 12,5 (62%) | 10,9 (67%) | 9,7 (90%) | 20,4 (100%) |
| guildless | 18 | 19,7 (94%) | 20,4 (94%) | 23,0 (100%) | 17,3 (83%) | 12,7 (61%) | 11,3 (100%) | 18,5 (89%) |
| novice | 14 | 20,5 (93%) | 6,1 (29%) | 22,9 (100%) | 17,2 (86%) | 8,0 (36%) | 5,1 (29%) | 18,5 (93%) |
| fire-bender | 11 | 22,1 (100%) | 17,6 (82%) | 23,0 (100%) | 20,6 (100%) | 6,1 (27%) | 15,6 (91%) | 16,9 (82%) |
| water-magicians | 6 | 22,1 (100%) | 21,4 (100%) | 22,9 (100%) | 14,2 (67%) | 7,5 (33%) | 17,3 (100%) | 20,9 (100%) |
| pirate | 1 | 22,1 (100%) | 21,1 (100%) | 23,0 (100%) | 0,0 (0%) | 22,4 (100%) | 0,0 (0%) | 21,1 (100%) |

By occupation of the day (the state where a person spends the most time without sleep): hours in the "critical" per day per person, in brackets - the proportion of those who have reached him.

| | People | food | sleep | toilet | intercourse | case | faith | leisure |
|---|---|---|---|---|---|---|---|---|
| ZS_STAND_GUARDING | 61 | 20,6 (98%) | 17,4 (85%) | 22,7 (100%) | 19,8 (95%) | 0,1 (5%) | 11,6 (87%) | 19,8 (97%) |
| ZS_SMALLTALK | 56 | 19,1 (93%) | 14,3 (71%) | 23,0 (100%) | 0,0 (0%) | 19,2 (96%) | 7,3 (68%) | 17,7 (89%) |
| ZS_STAND_ARMSCROSSED | 38 | 21,1 (100%) | 16,6 (90%) | 23,0 (100%) | 17,1 (82%) | 19,5 (100%) | 8,9 (79%) | 18,4 (90%) |
| ZS_BANDIT | 22 | 22,1 (100%) | 21,4 (100%) | 23,0 (100%) | 20,6 (100%) | 22,4 (100%) | 0,0 (0%) | 20,8 (100%) |
| ZS_MM_RTN_ROAM | 18 | 22,0 (100%) | 21,5 (100%) | 22,9 (100%) | 20,9 (100%) | 22,5 (100%) | 0,0 (0%) | 21,0 (100%) |
| ZS_SIT_BENCH | 14 | 17,6 (93%) | 13,1 (79%) | 23,0 (100%) | 16,3 (86%) | 19,6 (100%) | 7,5 (86%) | 17,5 (86%) |
| ZS_PICK_FP | 12 | 20,6 (100%) | 16,0 (75%) | 22,9 (100%) | 8,4 (42%) | 0,2 (33%) | 9,8 (92%) | 19,4 (100%) |
| ZS_PRACTICE_SWORD | 12 | 22,0 (100%) | 8,9 (50%) | 23,0 (100%) | 4,6 (25%) | 0,0 (8%) | 11,7 (92%) | 18,6 (92%) |
| ZS_GUARD_PASSAGE | 11 | 22,0 (100%) | 21,4 (100%) | 23,0 (100%) | 20,4 (100%) | 0,0 (0%) | 13,8 (91%) | 20,9 (100%) |
| ZS_SIT_THRONE | 11 | 22,1 (100%) | 12,2 (64%) | 23,0 (100%) | 19,8 (100%) | 0,0 (0%) | 8,8 (82%) | 18,4 (91%) |
| ZS_RAKE_FP | 9 | 20,1 (100%) | 14,6 (78%) | 22,9 (100%) | 6,6 (33%) | 0,0 (0%) | 8,1 (78%) | 20,6 (100%) |
| ZS_SIT_CAMPFIRE | 9 | 22,0 (100%) | 21,4 (100%) | 22,9 (100%) | 0,0 (0%) | 22,4 (100%) | 4,0 (33%) | 21,0 (100%) |
