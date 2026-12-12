# Long-range battle NPC: agree with the neighbor

Pre-editing study `FarWorld._fight` (`server/src/gothic_ai/npc_far.py`), 2026-11-01. Project Rule: The New Begins with Research.

**Purpose (refined by the user 2026-11-02).** The approaching hero sees the loser of the long-range battle as after the close. There is enough game approximation for the outcome; no exact matching of distributions is required.  v3 model from measured parts with F1/F2 fix is enabled despite not being accepted. There will be no third round of calibration.

## Initial state of the distance (before implementation)

`_fight` reads through `story_eval` level, strength (`ATTRIBUTE 4`) and HP (`ATTRIBUTE 0`) of both and compares them in order. With full equality, the culprit wins. Then he writes `npc_crime_reaction` and `npc_crime_defense{far:true}`, and when he wins the theft case, he transfers the thing to a proven one `story_effect give`.

HP, body condition and weapons do not change. No witnesses to the fight. Weapons, armor and talent are not counted, there is no accident. The strongest always wins.

## How a near-death battle changes bodies

Verified with engine code and runs `npc_deeds`.

**Who's fighting.**  NPC fight with NPC leads native G2: `ZS_ATTACK` and combat tactics. On top of it are our melee mechanics: physical hits, endurance, parrying, balance and a back kick. P30 he fights only against the hero and his companions (`BodyPilot._live_target`).

**One-strike damage** (`DamageCalculator::swordDamage`, branch G2):
- for each type of weapon damage: `max(STR + damage[i] − protection[i], 0)`;
- if the 0–99 roll is not less than `hitchance[талант]`, there is no crit and the damage is divided: `(v − 1) / 10`;
- minimum 5 (`MinDamage`);
- then the physical contact multiplier 0,5–1,5, ×1,5 stunned, ×3 back.

Weapons, armor and talent decide the battle is stronger than the level. For example, with STR 60,  30 sword and 30 defense kick with a crit takes off 60 HP, but without a crit — 5.

**Non-fatal.** `npc_act fight{deed:true}` it causes `setNonlethalFight` and damage is sustained `dontKill`. When HP drops to 1, it works `Npc::onNoHealth(false)`:
- HP it is put in 1, NPC is included in `ZS_UNCONSCIOUS` and plays crash animation;
- the weapon falls to the ground with a separate object with the owner-loser (`MdlVisual::dropWeapon`); shield and torch, too;
- viewers `ASSESSDEFEAT`;
- bridge removes the team at the moment of knockout, without finishing (`NpcObserver::checkRunning`).

**Next steps.** Scripts hold `ZS_UNCONSCIOUS` 20 s, then let go `ZS_HEALSELF`: NPC drinking a potion if you have (it small `HP_ESSENZ` grant +50 HP).  NPC does not regenerate in the scene. The winner stands with HP minus the hits received and returns to routine.

**Runs `npc_deeds`.** HP the film is written by Wine 10, Lobart 1000.

| Time, with | Previous state |
|---|---|
| 8,9 | Wine unconscious, 1 HP |
| 32,2 | `ZS_HEALSELF`, at Wine 1 → 51 HP |
| 34,3 | drunk `ITPO_HEALTH_01` |

In launch 9 Malet with 100 HP behind 120 lost 60 HP and did not fall.  NPC 's close fight with native HP is in minutes.

**No calibration runs.** `bodyduel` builds a mirror pair of bandit/paladin: 300 HP, the same sword and skin, deadly fight (`AR_KILL`).  NPC ’s relatives with their equipment and non-lethal combat were not filmed.

**A hero's dream.** `Wld_SetTime` → `World::setDayTime` → `resetPositionToTA` causes `B_RefreshAtInsert` in everyone NPC. In G2, this feature is supplemented by HP of people; this should be checked by `GOTHIC.DAT` when implementing. If so, after the dream of the hero, both losers, near and far, are healthy: here the consistency is obtained by itself.

## What a long-distance engine can do

- `WorldObjects::tick`  NPC gives a distance policy for the hero `AiNormal` to 30 m (this is `SIMULATION_CM`), `AiFar` to 60 m, `AiFar2` further. Script states and their timers go at any distance, silent only SVM. Therefore, in the distance you can call the same knockout engine, and the rise through 20 with and potion will play the scripts themselves.
- The bridge doesn't yet work:
  - lay NPC unconscious: `Npc::setRagdollDown(false)` in the engine is, out it is not displayed;
  - expose HP NPC as a separate effect: `story_effect set` only writes global script variables.  NPC fields can write graph triggers like in `npc_deeds`, but this is a stand-by workaround.
- A new atomic effect of `story_effect` is needed, which means the v59 protocol through armor. Last reservation — v58 (`claude/body-traces`).
- **Border safety lock.** The effect must fail if either of the two is already `AiNormal`: the hero could come between the solution and the effect. This is the same boundary as `NpcDeedSimulation` in the case, only on the reverse side. When the server fails, it moves to close-quarter combat with bodies.
- **Formula inputs** read the same `story_eval`: `LEVEL`, `ATTRIBUTE`, `HITCHANCE`, `PROTECTION`, `DAMAGE`, worn weapons via `NPC_GETEQUIPPEDMELEEWEAPON`. Can you read the fields of the subject-template, check when implementing.

## How other projects solve this

- **O'Halloran, TCD 2016** ([dissertation](https://publications.scss.tcd.ie/theses/diss/2016/TCD-SCSS-DISSERTATION-2016-055.pdf),  4.2.4–5.1)sections, multi-level simulation detailing:
  - the long-range outcome, duration and loss of HP are taken from a model trained in battles of complete detail;
  -  0,85–0,88 outcome accuracy at baseline level 0,55;
  - the winner gets `HP − hpLoss` after the predicted duration, as if the fight was going on;
  - if the player is approached in the middle of a fight, HP is interpolated by the fraction of the past time (not lower than 1), and the fight continues in full detail.

  Closer to our task.
- **Total War, Bannerlord** (Steam and Nexus): Autobatics and Manual Combat Differ in Both Sides. Players choose where they are most profitable. Angry when accident causes recruits to beat veterans. Lesson: A distant exodus should have the same distribution as a neighbor, not just a "reasonable" one, and chance should not outweigh force.
- **S.T.A.L.K.E.R.**: offline combat was solved by an abstract chance. According to modders, in the game it is actually turned off: offline -NPC pass by enemies. Lesson: What can't be reconciled, it's more honest not to simulate.
- **Brockington, Neverwinter Nights** (AI Game Programming Wisdom, 2002): five levels of behavior detailing; distance travel replaced by travel delay.

**Traps for us:**
- different distributions in the distance and next become the player's reception: he moved away to 30 m - and the fight was decided differently;
- randomness without grain changes the result when rebooting;  id Grain Case Leaves the Same Outcome;
- simulation border in the middle of a fight: the hero approaches while the fight "is going".

## User decisions

**Copy that 2026-11-01:** And1 body as after the next, B3 - formula with calibration, B1 - instantaneous outcome.  v59 protocol booked (PR #722).

**And. What body to leave behind.**
1. *Like a neighbor I (recommend it).* The loser is laid by the native knockout engine: HP 1, `ZS_UNCONSCIOUS`, weapons from the hands on the ground next to the. Next scripts: climb through 20 c, potion, if there is. Winner stays with HP minus damage, weapons removed. New atomic effect v59 with fuse is needed `AiNormal`.
2. *Only HP.* The loser stands with 1 HP, the winner with the remainder. No lying, no guns on the ground. Whether the `ZS_HEALSELF` script will run then, untested.
3. *Like a p. 1, plus blood on the battlefield*, when the step 4 in the tracks (`docs/physics.md` is ready 8). No blood in the engine yet.

**B. How to decide the outcome.**
1. *Table of probabilities for close-range battles Ryzen.* Corresponds to close combat in the removed classes of pairs. We need a new test bench and hundreds of 1–2 duels; couples outside the classroom will have to move closer.
2. *Formula "How many strokes before the fall"* on the damage G2 above: weapons, strength, armor, talent (chance of Crete), HP. Monte Carlo's Grain-off-Doll draw gives winner, loss of HP and duration. Cheap and no running. Tactics AI, parrying and endurance formula does not know.
3. *Formula with calibration (recommended).* Same formula and two or three coefficients: hits per second in talent level and proportion of reflected blows. They are driven in a small batch of real non-lethal duels on Ryzen: new test bench team with native NPC and their equipment, about 10 pairs on 20 duels, `batch`, 2–5 h machine.

   Acceptance - on deferred pairs:
   - the probability of winning far away differs from the frequency near no more than at 10 p.;
   - median loss of HP by the winner - within ±25%.

**V. Duration.**
1. *Instantly, like now.* Knockout at the moment of decision.
2. *The fight lasts the predicted time.* If the hero comes in the middle, HP is interpolated and the fight is passed on to the bodies (`npc_act fight{deed:true}` with the remainder HP). So closes the approach in the middle of a fight, but it's more expensive: a timer on the server, cancel, save in the middle.

## Acceptance of implementation

- Modularly:
  - formula distribution;
  - same grain after loading;
  - failure of effect in `AiNormal` translates the fight into a close-quarter;
  - no second fight after loading.
- E2e `npc_far` gets a ranged wicket: Loser 1 HP and unconscious, weapon on the ground, winner with loss HP. The hero's approach after 20 s: the loser got up, his HP and potions are the same as the next loser in the game `npc_deeds`.
- Size (at B3): report next to this note - pairs, frequencies near and far, coefficients.

## Calibration v1 - not accepted (2026-11-02)

 `npcduel` run on Ryzen: 12 pair × both roles × 10 grains limit 120 s - 240 duels  180 training (9 pairs) and 60 deferred (3 pairs). Fitting and full report - `codex/far-fight-fit` ([PR #742](https://github.com/kaifaty/GothicAI/pull/742)) branch, not integrated.

- Cross check "without one pair" chose the option with parrying on the talent of the defender.
- On postponed duels, the likelihood of this option is 0,323 on a duel. For the previous 0,141 coefficients, for the constant (model frequency of learning outcomes) 0,325.
- The time-outs and wins did not pass in 2 from 6 cells, loss of HP winner-in 3 from 5. `far_fight.json` remained `uncalibrated`.

Why. Analysis of `GOTHIC.DAT` scripts, engine code and strike logs:

- **34 timeouts are fights without hits, not slow fights.** The instigator made 1828 swings, two hits. The old hit check would count 622.  NPC 's contact body lives only within 20–22 m of the hero (`Npc::prepareLivingBody`). Native AI works up to 30 m, and in `physicsHits` the old `takeDamage` is not called. Defender on `B_AssessDamage` not responding before first strike. Repeat v2 on Mac up to #751 with a full simulation does not confirm routine care as the cause of empty duels: an unarmed instigator chooses a strike from a distance on a goal that does not yet meet the goal. In 281 swing, the median initial distance is 233 cm with a running stroke reach around 58 cm; shifting the target for a swing - only 8 cm, 244 stop magnet - `no_preview`, `legacy applied` — 68/281, physical hits with loss HP — 0. According to the analysis of v1 leading, in the role of striker he did not get into 16/20 duels, although defending, he fell into fists. In 2H seed 18 all 29 swings have pre-contact and `predicted`, but also do not reach: `legacy applied` — 24/29, minimum clearance - 4,9 cm. [Repetition fields and accepted test bench limit](../scripts/bench/README.md#native-npc-calibration-duels); the close-up is corrected separately.
- **`C_WantToFlee`  G2 always returns to the FALSE.** There is no level running, and there is no static ban on combat for these couples either.
- **Impact damage.** The model matched the magazine in 6,6 % of strokes. It does not have the engine multipliers: `meleeScale` 0,5–1,5, ×1,5 by stunned (381 from 2963 hits), ×3 by back (150). The minimum 5 is up to these multipliers. The frequency of the crites is the same as `hitchance`.
- **Frequency of hits** it depends on the talent of the enemy, that is, on parrying. In duels with punches, hits per second:

  | Weapons | Against talent 0 | Against talent 1 |
  |---|---:|---:|
  | 1H, talent 0 | 0,227 | 0,165 |
  | 1H, talent 1 | 0,269 | 0,132 |
  | 2H, talent 1 | 0,269 | 0,210 |
  | Kulaks | 0,115 | 0,089 |

- One duel from 240 ended in death: body damage in a fall bypasses non-lethal combat (`Npc::applyBodyImpact`). This is the second defect of close combat.

**User decision 2026-11-02:** to pour long range combat now with uncalibrated odds, calibrate v2 make next PR.

Plan v2 (implemented; bottom-line):
- the test bench holds both fighters in a full simulation at any distance from the observer;
- the model is assembled from measured parts: the frequency according to the talent of one’s own and the opponent, the distribution of the impact multipliers from the magazine;
- acceptance once on three new postponed pairs.

Defects of melee fix a separate task.


## Calibration v2 - measured parts, not accepted (2026-11-02)

Test setup v2 (#755) collected 300 duel 15 pairs × 2 roles × 10 grains, with full simulation of both fighters. The G2 damage base for recorded crit matched **3318/3318 once, 100%**.  20 duels with unarmed instigator excluded from training;  220 Learners and all 60 Deferred.

The v3 model uses measured swings/s by weapon type and its dash, p_hit by its own/other’s dash, `melee_scale × stun_bonus × backstab_mult` distribution and the delay of the defender’s first swing after the first hit. Primary <30 the first step is to unite the enemy, then his. Fists scored on defending unarmed. `far_fight_fit.py` evaluate these parts of learning;  v1 results search replaced, second tool no.

Single acceptance on three new deferred pairs (historical **correct F1/F2** numbers, not acceptance of the corrected model):

| Model | Average log-likelihood on 60 duels | Geometrical plausibility for a duel |
|---|---:|---:|
| Measured parts v3 | −0.369338 | 0.691192 |
| Current `uncalibrated` | −0.338377 | 0.712926 |
| Constant by 220 learning (125 A / 92 Z / 3 T) | −0.698141 | 0.497509 |

The number of wins of the instigator entered the central 95% interval `Bin(10,p)` **in all 6/6 cells**, but v3 did not surpass the current model in average LL. **Acceptance not passed; at this point, `far_fight.json` remained in place `uncalibrated`.** After holdout check nothing was adjusted. The F1/F2 review then found a double count of the defender's expectation: his time before the first answer was included in the denominator of the frequency, although the simulator separately adds this expectation. The score is corrected only on training: the defender gives `swings − 1` events for the time after the first response; the unanswered defense counsel has zero events and exposure. The first answer is excluded from the counter, because it is already being asked `response_delay`. Initial swings still define p_hit and unification. The corrected model does not have independent acceptance. The new user decision enabled it as a game approximation without a third round of calibration.

In the previous miscalculation, the biggest lag is `MIL_326_MILIZ → SLD_817_SOELDNER`: there is a 10 of defender victories, v3 gives him 65.75%, the current model — 80.25%; total LL of −4.193105 cells vs −2.200234.  v3 is too slow in 5/6 cells over the median;  68.648 versus observed 37.534 s. Duration and loss of HP reported, but not included in the acceptance. The causal contribution of tactics and individual parts is not established by this test.

** 2026-11-02 user decision: enable corrected v3 as a game approximation.** `far_fight.json` contains tables from the `far_fight_fit.py` result without `--accept` on 220 training duels; `source` reports of the unaccepted acceptance and this decision. Server loads v3, `npc_crime_defense` facts get `model: "hits_v3"`. Reference comparison after the user's decision on the same 60 delayed duels - **0.710424** corrected v3 vs **0.712926** uncalibrated; it's not an admission, it's not picked up. There will be no third round of calibration.

Famous simplifications:

- The first blow to the outgoing defender is a blow to the back ×3 approximately in 74% duels and often one decides the fight; model of such fights stretches.
- The test bench puts the pair's fighters equally in all grains.
- Unarmed striker excluded from assessment due to melee defect; the slacks are assessed on defending unarmed.

Engine, melee, protocol and test bench in this task did not correct. Influences `origin/main` with Linux build fix `bloodspawn.cpp` (`06a03e2a4`). All part tables, cell sizes, exceptions, historical acceptance and reference comparison — [ v2 section of the full report](Дальний%20бой%20NPC%20—%20калибровка.md#v2--measured-parts-acceptance-not-passed-2026-11-02).
