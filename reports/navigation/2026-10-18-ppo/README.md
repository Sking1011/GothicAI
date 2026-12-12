# Navigation: Final of the recurrent PPO — 18–19 October 2026

**The main gain was given by a selection of actions; the additional increase from PPO is within the noise range.** On the independent `holdout-cv.jsonl`, the 2 round/iteration of 35 reached argmax in **33/60 / 35/60**,  softmax sample - on average **40,3/60 / 41,3/60**.  **sample** mode selected for its own validation prior to test launch.  **≥42/60 and ≤15% corners not reached on site** objective: PPO with sample **68,89% success, 18,36% turns**. Two seed gave 42/60But none of them have completed the turn limit; the best seed was not selected on the test.

Training is stopped by the user after ** 50 / 16 006 484 iteration of the decisions made**: `manual_stop_after_validation_decline`. Validated Checkpoint Selected — **35**. The reason, the last five measurements and the best checkpoint are saved in `run/state.json`, the reason is also in the string 50 `curves.jsonl`. Current 50 weights left for parsing, cycle not restarted. In a normal game, trained navigation is not yet enabled.

## Comparison conditions and choice of regime

 **gq `547be2ad2457`** bid completes all **16  60 = 960 episodes**, four Malet controls and contract. Same current `drive`, CharacterVirtual, save and start pairs;  **240 with** limit, teacher management — **0 decision-making**.  2 round is measured in this application; former 33/60 not tabled. His new argmax gave 33/60 and 31,70% turns again.

**60 route** repeat with three pre-fixed seed **18102027 / 18102028 / 18102029**; it **180 episodes, not 180 independent routes**. Seed the action shifts to the original pair index; seed the couple's world is preserved. Argmax measured once for each set of weights. First, the full validation of both weights and regimes is completed; `final/mode-selection.json` fixed before the first test process. Choices are the largest combined share of success; and then there are fewer turns, then there are more argmax. The test shows both modes, the choice did not change.

| Libra | Mode | I got seed, from 60 | Average | Success, % | Turn, percent of decisions |
|---|---:|---:|---:|---:|---:|
| Round 2 | argmax | 38 | 38,0/60 | 63,33 | 34,56 |
| Round 2 | sample | 42 / 43 / 46 | 43,7/60 | 72,78 | 19,94 |
| Iteration 35 | argmax | 43 | 43,0/60 | 71,67 | 29,23 |
| Iteration 35 | sample | 50 / 45 / 48 | 47,7/60 | 79,44 | 18,89 |

Validation preferred sample both scales **43,7/60** round-round 2 and **47,7/60** at PPO. The difference in self-validation is four routes; on the independent test, there was one left.

## Independent test

| Libra | Mode | I got seed, from 60 | Average | Success, % | Turn, percent of decisions |
|---|---:|---:|---:|---:|---:|
| Round 2 | argmax | 33 | 33,0/60 | 55,00 | 31,70 |
| Round 2 | sample | 39 / 41 / 41 | 40,3/60 | 67,22 | 21,66 |
| Iteration 35 | argmax | 35 | 35,0/60 | 58,33 | 38,78 |
| Iteration 35 | sample | 40 / 42 / 42 | 41,3/60 | 68,89 | 18,36 |

Sample added 2 **7,3 route** round relative to its argmax, iteration 35 — **6,3**.  PPO added **2** to the argmax and **1** route on average in the sample. With the same first/second/third seed restored **4/2/4** failure round 2 lost **3/1/3** success: net result every time **+1**, not just acquisition.

Couple bootstrap by **60 route**, with the preservation of three seed within each route and ten the routes of each district give for the addition PPO **95%  −2,0…+4,3 route interval 60** (10 000 repeats, seed 19102026). Zero within the interval. This is a conditional estimate for these routes and three seedwithout re-training PPO; no Proven Increase in PPO.

### Time, stuck and jumping

Rotating – a solution with non-zero turn and zero forward/strafe; it doesn't measure the entire physical reversal. Stress - the former `drive` detector for motion and retained input. Small-shift series – combined windows ≥3 with a displacement ≤25 cm. Success time is conditional on the achieved, so comparing different sets of successes does not in itself prove acceleration. Sample junction; the number of episodes and the total seconds he has three times more.

| Weights/regime | Episodes | Median success/all, with | Stress, (c % of time) | Stamp series | Episodes/Small Shift Series | Passed, km | Jumping/km |
|---|---:|---:|---:|---:|---:|---:|---:|
| Round 2 argmax | 60 | 38,77 / 154,28 | 1954,8 (22,99%) | 46 | 34 / 84 | 3,362 | 0,0 |
| Round 2 sample | 180 | 43,43 / 72,08 | 4346,5 (19,65%) | 217 | 99 / 454 | 11,419 | 0,0 |
| Iteration 35 argmax | 60 | 38,90 / 128,98 | 1113,8 (13,77%) | 34 | 29 / 97 | 3,284 | 0,0 |
| Iteration 35 sample | 180 | 41,42 / 91,00 | 4226,7 (19,29%) | 213 | 88 / 352 | 12,114 | 0,0 |

Jumping and climbing — **0 in all four test groups**. The back and sideways movement was also not out. PPO  sample reduced the percentage of corners from **21,66% up to 18,36%**, but the total portion of the stop time changed little: **19,65% → 19,29%**. Median of all episodes has grown **72,08 → 91,00 with**. Reduced turns are not equal to reliable achievement of the goal.

### By district: argmax

All paired cells are lower order **round 2 /iteration 35**. Each district has ten identical routes.

| District | Got it, from 10 | Turn, % | Median success, with | Stress, with | Small-shift series |
|---|---:|---:|---:|---:|---:|
| Market | 3 / 4 | 31,51 / 47,70 | 21,87 / 20,92 | 641,5 / 226,7 | 18 / 11 |
| Port port | 3 / 4 | 48,26 / 53,91 | 43,50 / 84,73 | 361,8 / 35,8 | 15 / 17 |
| nahar | 6 / 9 | 6,62 / 5,89 | 38,37 / 38,90 | 532,6 / 6,7 | 13 / 5 |
| Lobart | 8 / 6 | 28,55 / 39,21 | 50,67 / 52,05 | 222,1 / 357,8 | 8 / 41 |
| Port streets | 7 / 6 | 13,57 / 16,38 | 38,77 / 36,83 | 193,6 / 486,8 | 13 / 10 |
| Upper quarter | 6 / 6 | 44,34 / 41,69 | 92,03 / 91,93 | 3,2 / 0,0 | 17 / 13 |

### By district: sample

 **30 neighborhood**: same ten routes × three seed; order again round 2 /iteration 35. The average return on ten routes is equal to a numerator divided by three. Jump/km in all areas of both regimes — **0**.

| District | Got it, from 30 | Turn, % | Median success, with | Stress, with | Small-shift series |
|---|---:|---:|---:|---:|---:|
| Market | 15 / 13 | 23,88 / 28,58 | 21,90 / 21,17 | 972,2 / 1011,8 | 130 / 119 |
| Port port | 12 / 13 | 34,27 / 25,79 | 81,22 / 98,80 | 799,4 / 1025,7 | 89 / 80 |
| nahar | 26 / 26 | 10,47 / 8,90 | 40,07 / 37,77 | 125,0 / 32,7 | 22 / 18 |
| Lobart | 23 / 24 | 19,78 / 6,02 | 51,83 / 51,08 | 963,2 / 1136,7 | 94 / 63 |
| Port streets | 24 / 25 | 14,29 / 11,81 | 47,37 / 55,60 | 824,5 / 859,6 | 57 / 35 |
| Upper quarter | 21 / 23 | 14,76 / 14,18 | 42,73 / 44,03 | 662,2 / 160,2 | 62 / 37 |

The weakest areas have survived: **port**.  sample even worsened the **15/30 → 13/30** market, the port changed **12/30 → 13/30**. Onar’s argmax improvement is accompanied by a loss of success at Lobart and on port streets.

## All iterations, retuning and downturn

![All 50 iterations PPO](images/curves.svg)

All 50 points are taken from `run/curves.jsonl`: validation, average reward, weighted components and their absolute shares, KL to the 2 round and its coefficient, entropy of six goals, rotation and focus. Gray area – warm-up of the critic, purple line – reconfiguration with 28, green – the best checkpoint 35, orange – stop 50. Validation here **argmax**, as with the selection of weights;  sample final test does not replace learning history.

**Warming up:** three-iteration / **960 410 decision-making**, KL = 0; three-way `.navbc` coincidentally with the round 2. Sample on one collection: the **0,1 / 1 / 10** coefficients gave KL **0,003825 / 0,002006 / 0,000703**; chosen **0,1**. The entropy of the sample was compared to the original policy on the same observations.

On iteration 27: **8 643 602 decision**, KL **0,02963**, award **0,02883**. By decision of the user with **iteration 28**:

| Parameter | Do | After |
|---|---:|---:|
| LR stageman | 3×10⁻⁵ | 10⁻⁴ |
| A window in a bag | before 8 one episode | to 32 of different episodes |
| Calculation of the coefficient KL | 0,1 → 0,003 for the total ceiling 150 million | 0,083 → 0,01 for the next 10 million |
| `target_kl` sample | 0,03 | 0,1 |

 **8 643 602** anchor and shift history are saved in `state.json`; restart didn't shift schedule. Two eras, the **32 / burn-in 16** window, the **0,003** entropy coefficient and the rewards remained the same. Real-life inter-episode packaging retains individual GRU states, burn-in and tail mask. Iteration of 28: **31,87 / 32**, **658** steps of the optimizer **639,76 with** vs **684,98 with** on 27, acceleration **6,60%**. Peak allocated CUDA grew **0,0896 → 0,2416 GiB**; this is a Torch allocator, not all of the driver memory.

| Iteration | Solutions, millions | Validation, from 60 | The Validation Turn, % | Idle validation, % | Reward/collection decision | KL round-round 2 | Coefficient KL |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5 | 1,601 | 40 | 32,35 | 0,01 | 0,02671 | 0,00551 | 0,09705 |
| 10 | 3,201 | 37 | 32,96 | 0,17 | 0,02719 | 0,02209 | 0,09349 |
| 15 | 4,802 | 41 | 28,65 | 0,02 | 0,03040 | 0,01946 | 0,09005 |
| 20 | 6,403 | 40 | 35,74 | 0,03 | 0,02721 | 0,03179 | 0,08675 |
| 25 | 8,003 | 40 | 30,83 | 1,93 | 0,02892 | 0,02866 | 0,08356 |
| 30 | 9,604 | 42 | 24,64 | 0,03 | 0,02800 | 0,03414 | 0,07248 |
| 35 | 11,205 | 43 | 29,23 | 0,05 | 0,03184 | 0,04594 | 0,05166 |
| 40 | 12,805 | 41 | 34,41 | 0,06 | 0,03123 | 0,05294 | 0,03681 |
| 45 | 14,406 | 39 | 19,65 | 19,20 | 0,03449 | 0,06822 | 0,02624 |
| 50 | 16,006 | 29 | 16,77 | 41,72 | 0,03794 | 0,09897 | 0,01870 |

Best argmax — **35: 43/60**. Then **41 → 39 → 29**, although the fee reward rose **0,03184 → 0,03794** and validation turns declined **29,23% → 16,77%**.  50 **41,72% decision-making — idle** vs **0,05%** on 35. It is a degradation of goal achievement with letting go of movement, not a successful getting rid of the stuck. KL  **0,04594 → 0,09897** increased with a decrease in the coefficient **0,05166 → 0,01870**.

Stopping — **hand-held**, `manual_stop_after_validation_decline`. On 50- It's the first time a single drop has accumulated >15 pp. relative to the historical best; automatic collapse stops need two in a row.  30 million threshold and 150 million ceiling not reached. They are not issued for passed inspections.

Entropy has not gone zero in all heads, but diversity remains almost exclusively in forward and the brain turn. The values below are measured at different collections, so are not in themselves a comparison on the same observations.

| Head | Iteration 3 | Iteration 35 | Iteration 50 |
|---|---:|---:|---:|
| forward | 0,106572 | 0,110797 | 0,0897293 |
| strafe | 1,05121e-05 | 1,87912e-05 | 7,45998e-05 |
| turn | 0,410838 | 0,424222 | 0,343349 |
| walk | 7,88217e-06 | 1,31565e-05 | 0,000181236 |
| jump | 7,9019e-06 | 1,1083e-05 | 3,48361e-05 |
| climb | 8,38821e-06 | 1,2028e-05 | 1,89129e-05 |

**The awards haven't changed:** +1 per meter of progress Detour, +10 for success, −0,05 for the stop interval −0,1 for HP drop, −10 for death −0,1 for jump/climb, −0,01 for solution. Disabled paths masked. On 50, the absolute share of progress is **79,00%**, success is **7,38%**, time is **11,53%**, focus is — **2,05%**; the remaining components are almost zero.

**Recession explanation – hypothesis based on data, not established cause.** Growth in short-term progress not consistent with full-time trip success. The collection of each iteration is limited to **40 with**, after which runner and episodes begin anew; late 230–240 states from the parsing below do not fall into such fees. Bootstrap criticism correctly takes into account truncation, but does not create missing visits to late dead ends. In addition, the stop penalty requires a movement command: letting go of movement reduces it, not getting closer to the goal. This is consistent with idle ’s rise on 45–50, but there was no separate reward/horizon causal sample.

## Six pairs of images: sample, same first seed

This is **tracked**, not a new launch or a reconstruction from a model. Round 2 left, iteration right 35; CV, sample, **18102027**, parochial. The choice of illustrations provides a restored failure, deterioration and overall failure, then coverage of areas. The unit above uses all routes; these images do not measure the frequency of success.

**1. Port Streets - Failure of the 2 round was a success.** `NW_CITY_HABOUR_POOR_AREA_BACK_ALLEY_02` → `FP_STAND_CITY_05`.

![Comparison 1](images/comparison-01-recovered.png)

**2. Narr - The success of the 2 round is lost.** `NW_BIGFARM_HOUSE_10` → `FP_SMALLTALK_NW_BIGFARM_SMITH_02`.

![Comparison 2](images/comparison-02-regression.png)

**3. Port - Both missed.** `NW_CITY_HABOUR_HUT_01` → `FP_SMALLTALK_CITY_26`.

![Comparison 3](images/comparison-03-persistent_failure.png)

**4. Lobart: Failure of 2 round was a success.** `NW_FARM1_OUT_02` → `FP_ROAM_NW_FARM1_MILL_01_04`.

![Comparison 4](images/comparison-04-recovered.png)

**5. Upper Quarter - Failure of the 2 round was a success.** `NW_CITY_UPTOWN_HUT_04_IN` → `FP_SMALLTALK_CITYKNEIPE_02`.

![Comparison 5](images/comparison-05-recovered.png)

**6. Market – The success of the 2 round is lost.** `NW_CITY_MERCHANT_HUT_01_FRONT` → `FP_SMALLTALK_CITYKNEIPE_03`.

![Comparison 6](images/comparison-06-regression.png)

## Last 10 seconds of twenty iteration failures 35

 **sample, seed 18102027** only, without a choice of convenient seed. He's got a 40/60 of success on him; everything **20 failure** broken up. `actions.txt` it contains real policy action; `NAVDEMO.keys` — teacher's marks and for behavior **not used**. The absolute clock of the sensors is matched with the time of action and trajectory; maximum divergence **0,0000664 cm**. The trajectory includes the last complete 10 s; sensors end on the last solution before the terminal frame.

Four NPC the shift is almost zero and is kept forward all "the time" (**00, 34, 47, 49**); **36** twitch within 27 cm. **03, 09, 11** mainly change course in place, with 73–93% turn-only. Eight others continue to move/scour; four more (**07, 10, 52, 56**) increase the direct distance to the target. Direct removal can be part of a bypass, so it is not declared proof of an incorrect route. Back, sideways, jumping and climbing are not used in any of these tails.

In the "path/shift table," the physical length of XZ and the final displacement per 10 s are. The angle is the course, not the sum of all the "corners <2 m" - the proportion of frames with a fresh front beam of any pitch and |normal_y|≤0,3; A mobile interference with a different normal does not enter this counter. Memory checked in the last frame and four more tail frames.

** raw memory chain / input:** `да` — 4-linkage chain free-cell carrot; `у тела` — the launcher contains a hazard signal; `неизв.` — start or target not observed; `вне/неизв.` — carrots outside the near map and the local point in its direction is unknown. Unknown is not considered free. /free/ **0,2** confidence threshold, additionally free 0,1/0,4 and 30 cm. It's a chain **does not prove a gap to the body or understanding the path of the network**; the absence of a chain does not prove the absence of a real bypass.

| № / scheme | District | Behavior | Path/shift, m | Scope of course, ° | The wall <2 m.% of staff |  raw chain/entry |
|---|---:|---:|---:|---:|---:|---:|
| [00](images/failure-000.png) | Market | Standing, snooping on course; forward 100% | 0,45 / 0,04 | 24,1 | 10,00 | body |
| 01 (Ryzen) | Market | Come on, coming | 4,82 / 2,85 | 198,0 | 55,00 | out-of-the-box / out/out/out of control. |
| 02 (Ryzen) | Market | Stepping turns; turn-only 59% | 5,68 / 3,70 | 171,0 | 75,00 | unborn/by the body |
| 03 (Ryzen) | Market | Change course on the spot; turn-only 93% | 0,96 / 0,86 | 225,0 | 96,00 | unborn/by the body |
| 06 (Ryzen) | Market | Looking for footsteps; turn-only 46% | 5,67 / 2,77 | 252,0 | 63,00 | unstoppable. |
| 07 (Ryzen) | Market | Removed from target at 2,69 m | 4,31 / 3,86 | 99,0 | 23,00 | outside/out of the body |
| [09](images/failure-009.png) | Market | Running course ±; turn-only 89% | 0,98 / 0,96 | 72,0 | 50,00 | out-of-the-box / out/out/out of control. |
| 10 (Ryzen) | Port port | Removed from target at 2,27 m | 6,57 / 6,39 | 63,0 | 62,00 | unborn/by the body |
| 11 (Ryzen) | Port port | Rotating/swinging; turn-only 73% | 1,22 / 0,20 | 378,0 | 95,00 | body |
| 12 (Ryzen) | Port port | Going to the target, not in time | 8,00 / 7,85 | 36,0 | 84,00 | unstoppable. |
| [15](images/failure-015.png) | Port port | Moves near the wall | 4,85 / 2,88 | 144,0 | 100,00 | body |
| 18 (Ryzen) | Port port | Stepping turns; turn-only 79% | 2,72 / 1,76 | 270,0 | 55,00 | out-of-the-box / out/out/out of control. |
| 24 (Ryzen) | nahar | Wandering, with little progress | 7,02 / 5,03 | 126,0 | 56,00 | outside/out of the body |
| 29 (Ryzen) | nahar | Come on, coming | 7,99 / 6,87 | 99,0 | 56,00 | unstoppable. |
| [34](images/failure-034.png) | Lobart | It's worth it; forward 100% | 0,00 / 0,00 | 27,0 | 79,00 | yes |
| [36](images/failure-036.png) | Lobart | Twitching at the jam; forward 100% | 0,59 / 0,09 | 27,0 | 98,00 | body |
| 47 (Ryzen) | Port streets | He's on a good touch; forward 100% | 0,00 / 0,00 | 9,0 | 100,00 | body |
| [49](images/failure-049.png) | Port streets | Standing on a free front; forward 100% | 0,00 / 0,00 | 18,0 | 0,00 | yes |
| 52 (Ryzen) | Upper quarter | Removed from target at 3,56 m | 6,74 / 6,10 | 90,0 | 0,00 | out-of-the-box / out/out/out of control. |
| 56 (Ryzen) | Upper quarter | Skeeper, removed at 1,02 m | 5,36 / 1,87 | 261,0 | 51,00 | unstoppable. |

In git left six indicative schemes: **00, 09, 15, 34, 36, 49**, with a palette of 128 colors and width 1500 px. The rest of **14** (01, 02, 03, 06, 07, 10, 11, 12, 18, 24, 29, 47, 52, 56), as well as the originals of all twenty circuits are on Ryzen: **`/home/kaifaty/gothic-ai/nav-ppo/final/failure-analysis/failure-NNN.png`** (NNN is a three-digit number). In the table and text, they are marked "Ryzen". The curves are only preserved in SVG; six pairs of trajectories are also compressed to a 128 color palette.

Numbers are the original `index` in [holdout-cv.jsonl](../2026-10-18-rl-env/holdout-cv.jsonl); full start to goal is written on each chart. In the diagrams, green is known as free, red is any channel of danger, gray is unknown. The rays are shown approximately in yaw/pitch: the recording does not contain the origin of the eye, the roll of the head, and the original posture of the old far beam. Old rays from age>100 ms excluded from geometric evaluation.  free channels and hazards are independent and can be high at the same time; free does not confirm the free volume of the capsule. This is a diagram of observations, not an accurate collision map. Arrows projected into XZ, signed distances — 3D.

### What is seen and known

**00, market: The movable interference is already visible.** The final shift of **4,4 cm**, the path of **44,7 cm**, the rate swings within **24°**, "forward" — 100%. Horizontally the nearest wall is far away, but fresh rays down fall into **movable vob** on the surface **0,38–0,49 m** (kind=3, normal_y≈0,537). The front central cells of raw have movable=1; the actor's input after the average remains **0,25 / 0,50**. Politics does not turn this signal into a waste/bypass. The initial cell is dangerous, so our conservative test doesn't confirm the bypass, but it's not "the eye sees nothing.". [Scheme 00](images/failure-000.png).

**36, Lobart: Low barrier visible to the rays down.** In the absence of a close wall in the horizontal section, the rays from pitch near **−71°** see a surface with normal_y≈0 on the surface of the surface **0,68–0,76 m**. Wall in front of the body, stored as **1,0** in raw and **0,50–0,75** in the network input. All tail is held forward, shift **9,2 cm**. The objective is ** 2,92 m higher** of the current situation; it requires a change in route height, but the record does not say whether you need to jump, climb or stairs. This is a specific case of unused available signal, not a reason to increase range of view. [Scheme 36](images/failure-036.png).

**34, Lobart: memory contains local bypass, command does not change.** Zero offset when 100% forward.  near has a wall front and ledge; one fresh tilted beam hits static vob on the **1,71 m**. The straight to the carrot crosses the dangerous cells, but the **in all five pictures** and raw and the averaged input contain a free chain to it; in the last frame, the chain is maintained even when the dangers are extended on 30 cm. Carrot **4,70 m / 9,4°** off course; goal in the other direction, divergence of direction **115,9°**. The physical permeability of this chain has not been proven, but the statement "memory does not know local bypass at all" is incorrect here. [Scheme 34](images/failure-034.png).

**49, port streets: real lack of traffic is not explained by map recording.** Zero physical path length, 100% forward, carrot **6,10 m / 0,7°**. All right **25 cell-line** in raw known and free, all **13** the average cells, too; the chain is stored in five images and after the spread of dangers. Horizontally the nearest wall near **9,5 m**, fresh rays down see the ground, not the wall;  **0,62°**, air/fall/climb/swim/sliding off. You can't honestly call it standing face to face in a visible wall. Vision-unresolved contact/geometry or movement that is not present in the contact record is possible. Rays from the head may not touch a low interference close to the legs, and the observed free segment above it does not prove a gap for the capsule. It is impossible to distinguish them from the insufficient behavior of exiting on this tail. This is a separate case for point repeat with contact diagnosis, not a proven memory defect. [Scheme 49](images/failure-049.png).

**03 / 09 / 11: not just a wall, but an unsustainable turnaround decision.**  **225° / 72° / 378°** course size, change of direction turn **40 / 48 / 22** in ten seconds.  09 has the entire last two-meter front in the memory input known and free, and 89% solutions — turn-only; squirting/carrots on the side of the 98°.  03/11 has obstacles in raw and input, but no coherent bypass in the last frame is confirmed. To call these tails a unidirectional rotation would be inaccurate: a significant part of the turns are fluctuations of the course. 03 (Ryzen), [09](images/failure-009.png), 11 (Ryzen).

**15 and some of the moving dips: the wall is visible, the complete bypass memory does not confirm.**  15 has a front wall closer to 1 m in 91% horizontal frames and closer to 2 m in all frames, taking into account the inclined rays; final hit **9,4 cm**. The signal remains in the network input, but NPC continues to move/turn around the network.  01/06/10/12/18/24/29/52/56 has a part of the approach to the goal unknown; local freedom before the body does not mean a certain way. For example, a 12 raw chain in one of the five images is present, and after averaging at this point there is no connectivity. [15](images/failure-015.png), 12 (Ryzen).

In the last frame, the carrot line contains dangerous cells in **19/20** cases in both raw and input; squatters in the **18/20 raw**, **13/20 entrances**. The confirmed chain to the carrot in the last frame is only in **two-way** cases (34/49); for the rest, the obstacle at the start cell or unknown does not allow to conclude about the knowledge of the bypass. These are diagnostic thresholds of analysis, not a new planner or characteristic of a latent state GRU.

### What's missing from these records

**First of all – a sustainable exit from the emphasis and the choice of local bypass.** There are cases where the obstacle and the free alternative are already present at the input, but the action remains forward or frequent opposite turns. In the observed sample, there is no back/sideway movement or crossing an obstacle;  strafe/walk/jump/climb heads are almost deterministic. Another one as short PPOCollection has no proven advantage: first you need to visit late dead ends and exit sequences, not just the first ones 40 route. This is the direction of the next experiment, not edited here.

**The eyesight was not blind in general.**  00 movable interference, low 36 surface and 15 wall visible. But 49 remains an inconsistency of "forward + free entry + no movement"; here you need to check the contact with the observation before you attribute everything to the learning. The v2 eye input also lacks the age/position of the cached far beam, although memory takes into account its original posture. In frequent turns, this is a limitation of representation, but the causality for these failures is untested.

**Memory contains local signs, but does not guarantee a bypass plan.**  raw near — 25 cm, far — 2 m; network gets average **50 cm/ 8 m**. Averaging can mix free domain and danger and change connectivity. Confident local freedom doesn't fill the unknown around the corner. The data does not allow to conclude that one additional capacity of GRU or memory replacement is sufficient.

**Leaping carrots unconfirmed.** In all twenty tails of its world-wide sweep **less than 0,00002 m**.  **16/20** already has `beyond_known=true` and the carrot matches the target; the other four are still, too. So the body turns and the changing angle to the carrot can't be called the tremor of its world-spot. The problem of too direct/early transition from the familiar road to the target is possible: in most of these tails, the line to the target crosses the danger/unknown. But the correctness of this transition and the physical achievability of the straight line at the current place were not separately tested. The eye, memory and carrots did not change during this process. Five failures (10/24/29/36/52) have a goal higher or lower than 2 m: they cannot be reduced to a plane-turning task.

## Malet and contract from the same final bid

Control - Mallet at the fence, `pasture_fence_current_pose` → `FP_ROAM_FARM1_SHEEP_09`, weights **35**, CV, 240 s, without a teacher.

| Mode | Seed | Got it | Time, with | Stress, with | Small-shift series |
|---|---:|---:|---:|---:|---:|
| argmax | 18102027 | 1/1 | 29,567 | 0,0 | 0 |
| sample | 18102027 | 1/1 | 28,500 | 0,0 | 0 |
| sample | 18102028 | 1/1 | 28,833 | 0,0 | 0 |
| sample | 18102029 | 1/1 | 28,133 | 0,0 | 0 |

 [`check_nav_policy.py`](../../../scripts/check_nav_policy.py) + `gothic-navpolicy-contract`: **1000 successive decisions**, NAVDEMO v2, GRU hidden 256 with state transfer; fixture taken from test argmax before cutting raw records. For frozen iteration scales 35:

| The magnitude | Maximum error |
|---|---:|
| Pre-treatment | 9,53674×10⁻⁷ |
| Logits | **2,86102×10⁻⁶** |
| Hidden state | **7,18981×10⁻⁷** |

 logits/hidden **10⁻⁴** tolerance is met. Log — `final/parity.log`; weights coincide `run/iter-000035/update/policy.navbc`.

## Data, training and verification

Actor – former v2 network, starting with the 2 round scales, separate recurrent critic with additional Detour residue, first angle, focus and air. The actor doesn't get the net;  `.navbc` and C++ `NavPolicy` formats saved. GAE, recurrent state recovery, invalid path masks and bootstrap of real final observation are checked by profile tests.

**2400 pairing**, by 400 to area, seed 18103003 complete Detour **10,05–411,91 m**. Both directions of the final test, previous measurements are excluded 27+30 from `nav-bc` and own validation; the generator received 1296 of excluded directed pairs. The first 5 million solutions – **1858 pair ≤60 m**, then the whole set. Own validation: 300 of independent candidates seed 18103001, teacher v2/CV, seed 18103002, the first ten successes of the district in the initial order - **83 try**, 60/60 teacher successes. It is selected prior to the student's assessment and does not overlap with the learning/test.

The original stop mechanics was real: two identical fees **286 935 decision-making** fell runner 4 slot 7 / 6,8 s Repeatedly found collinear decoded triangle landscape No351692: Jolt normalized cross in NaN normal CharacterVirtual. At a separate user permission, a minimum protection at source is added - the last final non-zero normal of the character is either up and the counter is added CV; the correct normal is maintained by the. [Journal of Physics](../../../docs/physics.md).  **8×100 / 40  320 140 decisions / 1006 episodes** replay went through, including the problem slot and everything 800 bootstrap. One bad episode is now isolated; stop only at a fraction >0,1%. In accepted 50 iterations **49 817 closed episodes, 0 nonnumerical rejections**.

Checks are performed only on the task:

- After the merger `origin/main` (`815ddb1c`including #274): **313 passed  6,65 with**, the entire profile set `scripts/tests/test_nav_*.py`, `gq quick ee8d236a9ca5`.  CV protection is the same as `main`; both stories of the journal are saved without repetition.  Mac recompiled `Gothic2Notr` and `gothic-body-runner`: configure/build **RC 0**, its `build/` removed.
- Final run `547be2ad2457`: Linux build `Gothic2Notr`, runner and contract; **79 passed  1,06 with** (`test_nav_drive.py`, `test_nav_rl.py`, `test_nav_ppo_final.py`); 960 episodes, 4/4 Malet and C++/NumPy described above.
- Report building and record parsing – `gq batch bc4adba3edad`, then final render with low interference details and log entropy scale — **785b34c528bc**; **19 passed  1,57 with** (`test_nav_ppo_report.py`, `test_nav_ppo_failures.py`). Check the real source of action, clock, ray conversion, separation of the earth / low wall, unknown, channel averaging, full regional set, combining three seed and paired bootstrap. After adding the target height and separate 3D signatures of the circuits – `gq 87ef26ff44cf`, another **6 passed  0,09 with** analyzer. No new trips or test selections were made in this process.
- Before reconfiguration: **52 passed  3,78 with** on optimizer and cycle. For all accepted iterations, the maximum error is replay log-prob **1,28746×10⁻⁵**, logits **9,53674×10⁻⁶**, both <10⁻⁴; maximum peak allocated CUDA **0,241592 GiB**.
- After the last edit of C++ compiled `Gothic2Notr` and `gothic-body-runner` on the Mac, configure/build **RC 0**.  C++ has not changed in this final course. Full pytest and e2e regression did not start, models on Mac did not start.

Weights and game records remain on Ryzen, in git – code, report and charts. The base of all paths is below — **`/home/kaifaty/gothic-ai/nav-ppo/`**:

| Path | Contents |
|---|---|
| `reference/round2.navbc` | baseline |
| `run/iter-000035/update/{policy.navbc,last.pt}` | selected actor and training checkpoint |
| `run/iter-000050/update/`, `run/state.json`, `run/curves.jsonl` | final state, manual stop and all 50 iterations |
| `training-pairs/pairs.jsonl`, `validation/holdout.jsonl` | frozen training/validation pairs |
| `final/policy.navbc`, `final/completed.json`, `final/mode-selection.json` | unchanged 35 weights, completion and selection of pre-test regimen |
| `final/{validation,test}/{round2,iter35}/{argmax,sample}/SEED/` | all 16 `metrics.json`, actions, trajectories, known paths and `tail-10s.bin.gz` |
| `final/control/`, `final/parity/`, `final/parity.log` | Malet, fixture and contract results |
| `final/plots/batch_metrics.json`, `final/plots/comparison_pairs.json` | summary, regional numbers, bootstrap and selection of illustrations |
| `final/failure-analysis/failures.json`, `final/failure-analysis/*.png` | all twenty parsings, five memory shots per episode and diagrams |
| `source/scripts/nav_ppo_report.py`, `source/scripts/nav_ppo_failures.py`, `render-final.sh` | reproduction of summary and analysis without a game/model |

SHA-256: round-trip 2 — `2c6623d9adfe3930737d4a6fda59c7f75c781c1556d4a652f7d22b5ecf23132a`; iteration 35 — `6bd122914fa04a09ba567b2366793159564175580940d8a41e4ecb4c72aa665a`.

Raw full records of accepted fees were deleted after the update. In the final measurements after counting the metrics, the original records of the last 10 with are left without transcoding; full actions/trajectories are maintained.  `build/` on Mac and Ryzen removed;  Ryzen after cleaning freely **57 GB**. Alien folders haven't changed. For future driving, runner must be reassembled through `build.sh` under the `gq`.
