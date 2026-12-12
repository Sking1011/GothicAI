# Data on transitions to CharacterVirtual — 19 October 2026

Prepared by **121 transition**, **267 route** and **267 NAVDEMO v2 / 71 669 decision-making**. The teacher made the transition and reached the goal in **211/267 (79,03%)**: jump **136/174 (78,16%)**, climb **55/63 (87,30%)**, drop **20/30 (66,67%)**. User accepted 267 instead of ≥300 routes and drop 66,67% instead 70%; these deviations are not hidden by the counting. **Training didn't start.**

Data on Ryzen: `~/gothic-ai/nav-jumps/` and `~/gothic-ai/nav-demos-jumps/final/`.  git only codes this report and SVG.  PPO, its processes and files have not changed.

## 99 previous links and new test

First Commite moved `8beeadd1` – CV protection from NaN normal support. Precisely directed links retested by the same native forced sample CV.

| Type | They're still out 99 | Lost | New / Candidates | Totally CV | Routes |
|---|---:|---:|---:|---:|---:|
| jump | 58/65 | 7 | 18/525 | 76 | 174 |
| climb | 16/16 | 0 | 6/525 | 22 | 63 |
| drop | 17/18 | 1 | 6/144 | 23 | 30 |
| **Totally** | **91/99** | **8** | **30/1194** | **121** | **267** |

Loss of the past links: **jump — 5 `landing_not_reached`, 2 `native_requests_climb`; drop — 1 `landing_not_reached`; climb — 0**. In the second case, native `tryJump` chooses to climb, so the attempt does not confirm exactly what it is jump.  `aaab14a7906e` gives exactly 30 a new test; stop "less than 30" did not work.

For new candidates, the start is shifted inside the original support, put beam down on the physical floor, then required **400 ms steady-stay CV**. After correction, the Detour without links should remain ≥3× straight and longer at least on 10 m or be absent.  link Acceptance: Native action, landing ≤60 cm in 3D, ground Detour ≤1,5 m/ snap ≤25 cm, 300 ms support, without damage. Preparation may reject the candidate; the fee is terminated only when runner/incomplete response fails.

| Reasons for the refusal of new candidates | jump | climb | drop | Totally |
|---|---:|---:|---:|---:|
| `takeoff_no_local_ground` | 191 | 191 | 80 | 462 |
| `native_requests_climb` | 173 | 0 | 0 | 173 |
| `native_transition_not_witnessed` | 0 | 129 | 37 | 166 |
| `native_has_no_climb` | 0 | 78 | 0 | 78 |
| `landing_not_reached` | 48 | 18 | 8 | 74 |
| `takeoff_deep_water` | 36 | 36 | 0 | 72 |
| `takeoff_ground_correction_too_far` | 28 | 28 | 3 | 59 |
| `takeoff_ground_not_walkable` | 16 | 16 | 7 | 39 |
| `damage` | 12 | 11 | 2 | 25 |
| `native_action_rejected` | 0 | 9 | 0 | 9 |
| `adjusted_not_shortcut` | 1 | 1 | 0 | 2 |
| `adjusted_transition_out_of_bounds` | 1 | 1 | 0 | 2 |
| `damage_during_preparation` | 0 | 1 | 1 | 2 |
| `landing_did_not_settle` | 1 | 0 | 0 | 1 |
| **Refusal** | **507** | **519** | **138** | **1164** |

Main reasons left uncorrected by the user's decision: `takeoff_no_local_ground` - local beam did not find the floor (**191 jump + 191 climb + 80 drop**); `native_requests_climb` — jump-kinship-testing climb (**173**); `native_transition_not_witnessed` — the required native state is not confirmed (**129 climb + 37 drop**).

## Locations and routes

Accepted links covering **15 district**. The area is the nearest named place in the list of places, not proof of a specific form of obstacle. In limited 1194 candidates **conventless**; there are no accepted transitions there either. Urban examples are not declared roofs without geometric confirmation. Xardas Tower and the robber camp behind Sekoba Farm are presented on the map and examples.

| District | jump | climb | drop | New | Totally links |
|---|---:|---:|---:|---:|---:|
| bigmill | 1 | 1 | 0 | 2 | 2 |
| castlemine | 2 | 0 | 0 | 0 | 2 |
| city | 1 | 1 | 0 | 1 | 2 |
| crypt | 12 | 7 | 12 | 0 | 31 |
| farm2 | 1 | 0 | 0 | 1 | 1 |
| farm3 | 1 | 0 | 0 | 1 | 1 |
| farm4 | 1 | 0 | 0 | 1 | 1 |
| lobart | 1 | 3 | 1 | 4 | 5 |
| magecave | 2 | 0 | 1 | 3 | 3 |
| mediumforest | 1 | 0 | 1 | 2 | 2 |
| pass | 0 | 1 | 0 | 1 | 1 |
| shellspawn | 0 | 1 | 0 | 1 | 1 |
| shipwreck | 6 | 0 | 1 | 7 | 7 |
| trollarea | 9 | 8 | 7 | 6 | 24 |
| xardas | 38 | 0 | 0 | 0 | 38 |
| **Totally** | **76** | **22** | **23** | **30** | **121** |

Selection `c24d1cd7b060`: **5754  1577 Qualified Plans → 267 of Different Routes 92 links**. Tested specific id transition in the selected v2 teacher plan before the carrot, not the neighborhood with it; everywhere 267 notebook id there is also in fact trace plan. Among the qualified options, up to three approaches on link with different sides / distances were selected. More suitable routes with this restriction did not work out; user took 267.

Planning failures: start without support - 1929, transition is absent in the chosen path - 776, incomplete path - 689, excessive snap to the grid — 783. No changes to familiar roads and carrots. The goal may lie outside the familiar behind the obstacle; the reduction is not imposed by a road that bypasses it.

Partition – by transition: **25 spatial clusters**, all variants of one link/place in one part. Between the ends of links routes of different parts at least **32,06 m in 3D / 31,81 m by XZ**.  id or site intersections between parts.

| Part part | jump | climb | drop | Routes | Successful demonstrations | All decisions |
|---|---:|---:|---:|---:|---:|---:|
| train | 120 | 30 | 18 | 168 | 126 | 61 158 |
| validation | 15 | 24 | 6 | 45 | 45 | 2 961 |
| test | 39 | 9 | 6 | 54 | 40 | 7 550 |
| **Totally** | **174** | **63** | **30** | **267** | **211** | **71 669** |

| District | jump | climb | drop | train | val | test | Routes | Lucky |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bigmill | 3 | 3 | 0 | 6 | 0 | 0 | 6 | 0 |
| castlemine | 6 | 0 | 0 | 6 | 0 | 0 | 6 | 2 |
| city | 3 | 3 | 0 | 3 | 0 | 3 | 6 | 6 |
| crypt | 30 | 18 | 8 | 56 | 0 | 0 | 56 | 49 |
| farm2 | 3 | 0 | 0 | 0 | 0 | 3 | 3 | 1 |
| farm3 | 3 | 0 | 0 | 0 | 0 | 3 | 3 | 2 |
| farm4 | 3 | 0 | 0 | 0 | 0 | 3 | 3 | 3 |
| lobart | 3 | 9 | 3 | 6 | 0 | 9 | 15 | 11 |
| magecave | 3 | 0 | 3 | 6 | 0 | 0 | 6 | 6 |
| mediumforest | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 0 |
| pass | 0 | 3 | 0 | 3 | 0 | 0 | 3 | 2 |
| shellspawn | 0 | 3 | 0 | 0 | 0 | 3 | 3 | 3 |
| shipwreck | 18 | 0 | 3 | 3 | 0 | 18 | 21 | 17 |
| trollarea | 27 | 24 | 12 | 6 | 45 | 12 | 63 | 54 |
| xardas | 72 | 0 | 0 | 72 | 0 | 0 | 72 | 55 |
| **Totally** | **174** | **63** | **30** | **168** | **45** | **54** | **267** | **211** |

##  v2 teacher's notes on CV

Complete **`1f07b8390ab1`** collection completed, code 0. Limit to every attempt **240 with**; all successes and failures are preserved. `python3 -I scripts/nav_demos.py check`  267 passed (`validated: true`), including retesting in the `8b87fd7c46d3`. There is no rollout to improve the final numbers.

Demonstration success – **`demo_goal_action_landing_side_v1`**: target achieved, actual action witnessed, landing-side completion without return to takeoff. For different ground components, the end component is compared; within the common component - the end-ground. Components are not combined off-mesh links. XZ/Y, snap, path, HP and duration of support are metrics, not demonstration failure criteria. Strict test conditions remain the conditions for taking link into the grid.

| Type of route | We got to the target | Successful demonstration | Reachability | All decisions | jump decision-making | climb decision-making |
|---|---:|---:|---:|---:|---:|---:|
| jump | 160/174 | 136/174 | 78.16% | 46 305 | 587 | 0 |
| climb | 59/63 | 55/63 | 87.30% | 14 599 | 0 | 273 |
| drop | 26/30 | 20/30 | 66.67% | 10 765 | 0 | 0 |
| **Totally** | **245/267** | **211/267** | **79,03%** | **71 669** | **587** | **273** |

Successful demonstrations include **16 765 decision-making, jump 230 / climb 82**; they are only involved in explainability. They cover **75 links (48 jump / 19 climb / 8 drop), 20 locations, 13 districts**. Other attempts are saved for analysis and are not declared positive examples. The difference between 245 and 211 demonstrations is the lack of complete evidence of the required transition, not the substitution of the target flag for the attainability of the target.

### Landing metrics

These are **211 successful demonstrations** metrics, not additional acceptance conditions. median [p10; p90]. XZ/Y taken in the first completed position on the landing side; snap — in the first support after the event (at another moment, if the completed posture is still without support). Maximum support series measured from physical frames after the event; 0 ms means one supported frame before completion, not no support.

| Type | N | XZ until the end, sm | Y at the end, see | Snap first support, cm | Maximum support line, MS | Support in the completed posture |
|---|---:|---:|---:|---:|---:|---:|
| jump | 136 | 138.3 [32.0; 375.5] | -9.4 [-37.5; 18.0] | 15.6 [7.1; 53.2] | 1566.5 [0.0; 3833.5] | 136/136 |
| climb | 55 | 15.3 [3.7; 96.8] | -13.9 [-28.6; -4.6] | 17.6 [7.5; 31.1] | 333.0 [0.0; 2454.0] | 54/55 |
| drop | 20 | 153.7 [84.0; 204.8] | -7.1 [-24.8; 49.1] | 11.7 [7.1; 15.2] | 683.0 [0.0; 4227.3] | 20/20 |

| Demonstration | jump | climb | drop | Totally |
|---|---:|---:|---:|---:|
| `completed_landing_side_not_witnessed` | 14 | 1 | 3 | 18 |
| `landing_side_ambiguous` | 11 | 0 | 0 | 11 |
| `native_action_not_witnessed` | 0 | 4 | 7 | 11 |
| `returned_to_takeoff_after_landing` | 6 | 3 | 0 | 9 |
| `goal_not_reached:body_blocked` | 3 | 0 | 0 | 3 |
| `approach_never_on_transition` | 2 | 0 | 0 | 2 |
| `final_pose_not_on_landing_side` | 2 | 0 | 0 | 2 |
| **Totally** | **38** | **8** | **10** | **56** |

Drop received by the user on **66,67%**, i.e. on **3,33 percentage point** below the target. His ten rejections:

| Episodes / link | Number | What's not attested | Goal |
|---|---:|---|---:|
| 170–172 / 92, crypt | 3 | `native_action_not_witnessed`: fall relatively beginning 0–12,93 see the window to be checked, not sufficient to indicate descent >20 cm | 2/3 |
| 188–190 / 325186183, shipwreck | 3 | `native_action_not_witnessed`: in the action window decline 14,12–16,02 cm; two-way `body_blocked`one `path_timeout` | 0/3 |
| 191 / 880268177, mediumforest | 1 | `native_action_not_witnessed`: decreased by 36,74 cm, but passed **85/85 staff actual CV**, without a marked break; no landfall is declared drop | 1/1 |
| 201–203 / 1230208767, trollarea | 3 | The real 246–260 descent cm is; `completed_landing_side_not_witnessed` — not confirmed completion at the site/component end | 3/3 |

Volume on disk (bytes; `du` — real-block):

| What | Size |
|---|---:|
| Gzip NAVDEMO samples final 267 | 1 142 387 783 |
| Episode catalogues taken into account NAVDEMO check | 1 479 547 819 |
| All `nav-demos-jumps/final/`, files | 1 492 965 234 |
| All `nav-demos-jumps/final/`, `du` | 1 503 105 024 |
| All previous checks + finals, files | 1 800 933 278 |
| All previous checks + finals, `du` | **1 814 994 944 (~1,69 GiB)** |

Total limit of 10 GB met. Uncompressed NAVDEMO — 12 458 804 166 byte; it is read in portions and not stored unpacked.

## Explanation at the student's entrance

All right 267: **jump 587, climb 273, beginning of the fall/jump 32 solution**.  drop does not have a separate key: decisions are considered before the beginning of a confirmed physical fall, including unplanned ones in failed attempts. 23 the events are on drop routes, two on jump routes, seven on climb routes. **21** the label is directly tied to the native event of the given drop; the rest are confirmed by comparing 100-MS dynamics with physical drop. Raw 100-MS air diagnostic 55: this is the **not** number of jumps.

Explained for **211 successful episodes / 16 765 solutions**: jump 230, climb 82, beginning drop 21: **20 on drop routes and one additional drop in the jump episode 0178**. 18 the tags are directly tied to the native event of the given link;  0258/0260 beginning found on the dynamics of NAVDEMO and confirmed by native fall. Selection requires the original `transition_success=true`, target and exact version of the criterion; the external table cannot replace the outcome of the episode. Failures are saved in the total tally, but are not involved in the selection of thresholds.

The signs are taken only from `nav_demos.learner_input()`: eye, memory, speed/head and carrot. World, id link, path, future states and current teacher keys are not involved in the rule. They are only used for the marking of the outcome. Native cadres tie in drop with one continuous physical fall containing the event, cut off the late phase jump/climb short prep-air.  NAVDEMO/native doubles are combined by physical event. Native actions/air and ±800 ms near confirmed drop; the usual approach to jump is a negative example.

Direction - horizontal speed at ≥20 cm / s, when stopping - forward along the body as an estimate of the upcoming forward-action. The angle per carrot is measured separately; carrots don't pick out the rays. The rays are coming in the direction ±15°; memory - cone ±20°, 25–600 cm. Only fresh rays are used for the exact position of the hit `age_ms=0`.

### A simple rule of obstruction

Choosing only train on F1 vs. normal walking: **visible vertical surface in the direction of movement, height of sample 75–250 cm above the leg evaluation and distance <75 cm**. Thresholds fixed before validation/test; it's a descriptive calibration of a rule, not a policy training.

| Part part | jump explained | climb explained | jump+climb | False on normal walking |
|---|---:|---:|---:|---:|
| train | 89/175 (50.86%) | 14/29 (48.28%) | 103/204 (50.49%) | 249/2668 (9.33%) |
| validation | 0/18 (0.00%) | 18/25 (72.00%) | 18/43 (41.86%) | 80/1635 (4.89%) |
| test | 10/37 (27.03%) | 2/28 (7.14%) | 12/65 (18.46%) | 26/1009 (2.58%) |
| All right | 99/230 (43.04%) | 34/82 (41.46%) | 133/312 (42.63%) | 355/5312 (6.68%) |

Objective ≥80% for the basic rule **failed**: 133/312 (42.63%); laid-back 30/108 (27.78%).

To separate the choice of threshold from the absence of the feature itself, a predetermined wide range of **25–300 see d<600 cm** is also checked - the upper limit of the coverage in the used threshold grid, rather than evaluating all eye information.

| Part part | Broad range: jump+climb | False walking |
|---|---:|---:|
| train | 186/204 (91.18%) | 2338/2668 (87.63%) |
| validation | 22/43 (51.16%) | 1025/1635 (62.69%) |
| test | 27/65 (41.54%) | 480/1009 (47.57%) |
| All right | 235/312 (75.32%) | 3843/5312 (72.35%) |

### The rule of the edge for jumping

Selected on train by F1:  near/far memory is in front of **cell** `drop≥0.5` on d<75 cm. Probability and distance are taken from one cell.  `ledge` describes the top pad and does not prove descent by itself.

| Part part | The beginning of drop explained | False on normal walking |
|---|---:|---:|
| train | 10/12 (83.33%) | 33/2668 (1.24%) |
| validation | 6/6 (100.00%) | 69/1635 (4.22%) |
| test | 3/3 (100.00%) | 44/1009 (4.36%) |
| All right | 19/21 (90.48%) | 146/5312 (2.75%) |

 **20 well-route drop**: The edge rule explains **19/20 (95%)**. The table above also includes an additional drop in the jump episode of 0178, for which the rule didn't work.

### What you see in your eyes, memory and carrots

In the table - **median [p10; p90]**, centimeters for distance / height, degrees for the angle of the carrot relative to the body. Height - Estimate the height of the visible surface above the legs; **not elevation**. For drop, a beam is shown to the lower surface, for the rest, a beam to the vertical surface.

| Solution | Number | There's a dimension d/h | d, cm | h, cm | Carrot angle, ° |
|---|---:|---:|---:|---:|---:|
| jump | 230 | 191/230 | 48.8 [39.9; 325.3] | 230.2 [47.9; 267.8] | 0.0 [-7.4; 8.4] |
| climb | 82 | 50/82 | 37.2 [30.5; 49.2] | 129.7 [43.0; 212.6] | 0.0 [-9.2; 10.8] |
| drop_onset | 21 | 16/21 | 134.9 [117.5; 349.5] | -211.7 [-257.0; -136.9] | 7.7 [-15.5; 36.4] |
| ordinary_walk | 5312 | 4307/5312 | 196.6 [63.2; 629.1] | 160.5 [41.3; 277.5] | -0.1 [-35.0; 29.7] |

Memory: the proportion of solutions where the maximum probability of the corresponding channel in the selected cone is ≥0,5. These are descriptive signs;  drop rules also check the distance of the same cell.

| Solution | near ledge | near drop | far ledge | far drop |
|---|---:|---:|---:|---:|
| jump | 57/230 (24.78%) | 82/230 (35.65%) | 42/230 (18.26%) | 81/230 (35.22%) |
| climb | 28/82 (34.15%) | 26/82 (31.71%) | 13/82 (15.85%) | 30/82 (36.59%) |
| drop_onset | 5/21 (23.81%) | 20/21 (95.24%) | 1/21 (4.76%) | 16/21 (76.19%) |
| ordinary_walk | 2270/5312 (42.73%) | 1403/5312 (26.41%) | 1502/5312 (28.28%) | 1221/5312 (22.99%) |

### Why the rule doesn’t explain all the clicks

| Reason for missing the basic jump/climb rule | Decisions |
|---|---:|
| Signal is available, but outside the height/distance of the threshold selected for train (`outside_fitted_height_or_distance`) | 108 |
| There are hits, but no vertical surface in front (`no_vertical_surface_in_direction`) | 33 |
| No vertical surface sample at height 25–300 cm (`no_surface_sample_25_to_300cm`) | 23 |
| No fresh beam hitting in the selected direction (`no_fresh_direction_hit`) | 11 |
| There is no agreed support for assessing eye height (`no_eye_height_anchor`) | 4 |

The absence of a vertical sample does not prove the absence of an obstacle: a ledge / tear can only give horizontal surfaces, the edge can be closed, and a close edge can be outside the narrow direction. Test confirms possibility link;  jump is not required for CV walking. The teacher uses the starting point of link and the grid that are not present in the student's input.  ledge/drop memory and carrots don’t give a single signal for every click; the frequency of walking above shows this ambiguity.

The boundary of the measurement is also significant: NAVDEMO v2 does not store the beginning of the beam, horizontal displacement of the eye, roll and the posture of the outdated beam. Eye height is derived from ≥3 matched fresh ground hits and memory; leg level – the nearest known memory height. Therefore, `no_fresh_direction_hit` means no accurate fresh measurement in the chosen cone, **lens-free**: the student receives and old distances. The analysis uses raw `learner_input()` to pooling/ NavPolicy quantization, the loss of fine detail was not evaluated. These restrictions do not allow to declare all omissions as proven blindness of the student.

Neither eyes, memory, teacher, or learning to achieve 80% have changed. The numbers above capture the quality of the simple explanation and the limits of measurement.


## Map and four examples from above

![121 transfer to the XZ and 25 map of the routes](figures/map.svg)

Colour — jump/climb/drop; A circle is one of 91 's former links, a triangle is one of the new 30 's. The rings and tables refer to **25 routeway / 92 links**. Others 29 accepted links are shown without a fictional route or split. The gray cloud is only the 384 of the center of places, not the surface of the earth and not the grid.

| Episode | Type | Place | Link | Part part | ΔY ends, m | Time, with |
|---|---|---|---:|---|---:|---:|
| [0000](figures/episode-0000-jump.svg) | jump | sardas | 1 | train | +0.68 | 2.033 |
| [0182](figures/episode-0182-climb.svg) | climb | passage from the city gate to the market | 99 | train | +0.04 | 2.967 |
| [0213](figures/episode-0213-drop.svg) | drop | lake-cave | 1781784787 | train | -1.25 | 7.300 |
| [0210](figures/episode-0210-jump.svg) | jump | robbery camp in the woods behind Sekoba's farm | 1574318776 | test | +0.81 | 3.633 |

All four achieved the goal and counted the transition. Dashed dotted – the original qualifier plan v2, blue – recorded trajectory (100 ms + last frame), colored arrow – directional link. No further plans are imposed. The gold markers show the interpolated position at the time of the native event and the recorded first completed landing. ΔY of the link ends is not issued as the height of the obstacle.

### 0000: sardas, jump

![ 0000 Route: Plan, Transition and Actual Trajectory](figures/episode-0000-jump.svg)

### 0182: passage from the city gate to the market, climb

![ 0182 Route: Plan, Transition and Actual Trajectory](figures/episode-0182-climb.svg)

### 0213: lake-cave, drop

![ 0213 Route: Plan, Transition and Actual Trajectory](figures/episode-0213-drop.svg)

### 0210: robbery camp in the woods behind Sekoba's farm, jump

![ 0210 Route: Plan, Transition and Actual Trajectory](figures/episode-0210-jump.svg)

## Corrections and verification

Until full collection, the teacher is minimally corrected: holds the selected local path on the approach to link to the same carrot; approaches the start within 10 cm, waits for standing/alignment in run-idle, then includes running and native action. Drop continue to move along a narrow corridor. Changes to familiar roads, carrots, eyes, memory, keys, NavPolicy and learning are not. In the last phase, only offline accounting/analysis and illustrations were changed; there are no new teacher passes. Forced CV mode is maintained, but native flight/entry routinely temporarily shuts down the actual controller.

-  Ryzen collected `Gothic2Notr` and `gothic-body-runner` (RelWithDebInfo) passed `check-navmesh` / `check-navkeyteacher`; the most recent 30/30 (`fb62947c15f8`) test included `check-navmesh` and **44 collector-test**.
- The final compilation of these two goals on Mac was completed without the game being run or tests; C++ it hasn't changed since.
- Recent developments in the analysis: **21 test `test_nav_jump_observability.py`**;  pytest and e2e regression are not triggered.
- NAVDEMO check everyone 267: `validated: true`, **71 669 record**. Explained: `e6c0d7abc206`, `gq batch` 2 stream / 6 GB;  train thresholds only, splitting into places.
- Five SVG drawn and viewed. The geometry of the world is not finished on them.
-  `build/` on Mac and `~/gothic-ai/nav-jumps/build/` on the Ryzen **removed**. Records, links, grids and environments saved.

Repeated analysis: `scripts/nav-jumps-remote.sh analyze` (separate application, including NAVDEMO check). Detailed JSON/CSV stays on Ryzen in `~/gothic-ai/nav-jumps/analysis/{observability.json,decisions.csv,navdemo-check.json}`. Cards build `scripts/nav_jump_figures.py` from `accepted-links-cv.txt`, `places.json`, `routes/routes.jsonl` and compact `episode.json` / `trajectory.txt`; he doesn't need samples or weight.

<details>
<summary>Previous 19 Failure Reviews Still Sample Criteria</summary>

This is the story before the adoption of the criterion of demonstration and full collection. Her previous foot and temporal states do not describe the final set above.

## Why did the first recording stop

 `0635e3128fcf` 's application retained all 30 attempts jump 4/10, climb 7/10, drop 2/10 in reference accounting. All 17 failures are disassembled by `teacher-paths.jsonl`, `trajectory.txt`, `actions.txt` and body fields NAVDEMO v2. Numbers below are the original route indices, they are saved when rechecked.

| Class class | Routes | What happened |
|---|---|---|
| `approach_never_on_transition` (5) | 76, 84, 85, 86, 123 | The minimum distance of XZ before starting 12,4 / 12,3 / 12,3 / 12,3 / 8,5 cm. Carrot matching target, `beyond_known=true`; it's not a trip around a familiar road. Each grounded replan changed drop to a parallel jump: 44→45, 47→48, 63→64 with the same ends. Instead of jumping, the teacher pressed jump. |
| `teacher_never_pressed_jump` (2) | 4, 8 | V 4 Detour substitute link 2 neighbouring 1; jump pressed, but for another id, the closest hit to a given start is 47,4 cm. In 8, the closest hit is 31,8 cm: the broad "inside the corridor" condition already included running, and the pressing window required ≤25 cm. NPC cross-bar jump. |
| `teacher_never_pressed_climb` (1) | 83 | Side start at approximately 35 cm. The teacher immediately considered the body to be on link, ran to the landing and then circled against the wall of 240 s a sleeve of the sleeve. At least before the start of 22,1 cm, but alignment and stop at the same time are not achieved. There is no climb key ever. |
| `landing_not_witnessed` (6) | 1, 2, 6; 75, 77, 127 |  jump 1/2/6 's target achieved; the trajectory is in 38,6 / 44,3 / 38,6 cm from landing. The 100 ms solution also required `along≥0.8`; last grounded decision 1/6 was 0,79/0,78before landing 70,6/79,6 cm. The episode ended without waiting for the end of the native jump; NAVDEMO flagless BS_JUMP.  drop 75/77/127 actually performs neighboring jump, landing relative to a given drop far: minimum on the trajectory of 181,0 / 181,0 / 159,4 cm. These are drop it is not possible to declare a successful radius mitigation. |
| `native_action_not_witnessed` (3) | 5; 91, 92 |  jump 5 pressing in 16,9 cm from start, angle −1,2°, speed 0; `walk=0`,  57,7 rise cm, but no 100-MS solutions are complete until the episode is completed `in_air`. It is the absence of a full statement in the record, not a proven denial jump.  climb 91/92 pressing in 20,8/19,8 cm, angle −2,9/−4,2°, speed 0, `walk=0`; only 29,4/29,7 cm and no state climbing. It was a normal jump against the wall; the target is not reached by 240 s |

Two drop (128/129) scores also used the neighboring jump 67 after the initial score drop 66. The new accounting rejects this combination; the above initial results are not recalculated retroactively.

## Minimum correction

- The teacher keeps the selected local corridor to the same carrot on the approach to the transition. After planting, when leaving the route or changing the carrot Detour is recalculated. This prevents the substitution of parallel links; familiar roads and carrots don’t change.
- For all three types, lateral proximity to the corridor no longer means that the transition has begun. The teacher walks to the beginning of link within 10 cm in XZ, waits for standing and alignment in `walk=false, forward=0` mode, then includes running and action (for drop - only running). The test also starts the native action from rest, immediately setting `WM_Run`: run in a few meters it does not use. Continuing drop is recognized by positive speed along link in a corridor with a width of 10 cm; he doesn't stop again for the sake of standing.
- The teacher's recording is supplemented by `transition-frames.jsonl`: id, type, physical position, native jump/climb, support and landing check on each physical frame.  NAVDEMO v2 format and student input unchanged. Completing a recorded v2 episode requires real support, not just no-holds-barred `in_air`.
- Accounting requires a given id and the corresponding press, native action then support in 60 cm from landing and on foot Detour to its point ≤1,5 m with snap ≤25 cm. These are the geometric and physical test criteria;  `along≥0.8` and radius 1,5 m replaced.  NPC after hit stops at 300 ms; the route continues to move, so the accounting indicates physical support during the passage, does not require the teacher to stop at 300 ms.  drop Pressing jump/climb between start and fall is prohibited. Damage still rules out success.

Recheck – exactly the original 30 routes, new folder `repair-1/` (at the second corrected attempt `repair-2/`). The original records are retained in `episodes/`. If the result is ≥7/10 of every type and successful `nav_demos.py check` the application itself submits a separate application `gq batch` full-time 267 route `final/`. Without reaching this threshold, full collection is not allowed.  10 GB limit counts across all `nav-demos-jumps/`, including previous attempts.

First corrected inspection `4b9fe271a3f4`: engine/runner assembled `check-navkeyteacher` and **46 Python-test passed**. The run was stopped manually after **0/6 completed** (jump 0/3: 6, 8, 0; climb 0/1: 73; drop 0/2: 127, 84), another attempt interrupted. All files are saved in `repair-1/`; it's an incomplete result, not 0/30.

The reason for the unsuccessful first editing is established on the new physical frames  climb 73 release forward in walk mode started at 6,6 cm before start but the residual animation of the step went even around 20 cm. The body left the 10 window before it became standing and returned cyclically. In the second edit, the wait is returned to the previous `walk=false, forward=0`, in which in the initial successful episodes, the stop took one decision.  drop 127 broad condition grounded traversal included run in 30 cm sideways from start; the breakaway with the wrong direction of speed gave the first overturned landing approximately in 135 cm from the given. Now drop also requires a precise approach and alignment; continuation of movement is determined by a narrow corridor and positive speed along the link.

**Second corrected inspection — `49933174cdf9`**, on the same 30 indices in `repair-2/`, completed: **climb 10/10, jump 1/10, drop 0/10**. All 19 bounces — `landing_not_witnessed`. Stop after the second attempt worked; no full collection. Detailed analysis of each refusal below. The quick contract of the second edit was compiled and passed. Final **RelWithDebInfo- Gothic2Notr and runner compilation on Mac **, without running the game and testing; local `build/` has been removed.

Acceptance of the set is not completed: complete collection, explainability, map of places and four examples from above are not available. Work stopped by stop rule; available data and all attempts saved.

## Stop after second check: all 19 landing failures

Historical analysis according to strict test criterion. The following are the reasons for the previous refusal; the current demonstration criteria are given in the following section.

`49933174cdf9` completed the original 30 routes: **climb 10/10, jump 1/10, drop 0/10**. All right 30 hitting;  19 failures cause `landing_not_witnessed`.  267 **served**: ≥70% check ended with error before submission command. The teacher and the criteria did not change after that, the rerun was not started.

Sources: Unaltered `repair-2/episodes/NNNN/{episode.json,transition-frames.jsonl,teacher-paths.jsonl,trajectory.txt,actions.txt}`  Ryzen; end of link - from `routes/routes.jsonl`. All physical frames after the witnessed action are considered, not just the 100 ms. The projected Detour endpoint matches the original end of link in all these episodes with an accuracy better than 0,01 cm.  endpoint/id, 10 Second Window and Lost Frames Do Not Explain Failures.

**How to read tables.** XZ and ΔY is the position at **first physical support after the action** relative to the end link; negative ΔY means below it. "Not supported" - the interval of continuous `supported=false` containing native action, up to the first `supported=true`, in increments approximately 33 ms. In jump, it includes animation BS_JUMP; flag `in_air/falling` it's only on at the end, so both "times are" separate 3DDistance among all subsequent frames with support; snap shown in this frame. The support in this record is the same native predicate as in the sample (body state and beam to the floor ±20 cm).

**Limitation of CV telemetry.** Each frame has `supported`, but not `characterVirtualActive`. All episodes have `physics_mode=cv`; total `cv_frames` proves CV 's performance in an episode, but does not by itself determine the moment of return after flight. In CV, "no tail" means that the recording ended in the first frame of the support; "not measured" - tail is, but the unit does not share it with the approach. For six drop can be strictly proved CV **on the frames with a support after the first landing**minimum = `max(0, cv_frames − (frames − число последующих кадров supported=true))`. This is the bottom line on the counters, not the assumption of absence `in_air`.

### Jump: 9 rejection

| Route / link | First support XZ / ΔY, cm | Unsupported / in_air, with | CV post-support | Goal/finishing, with | The nearest support 3D / snap, see | Why not counted |
|---|---:|---:|---|---:|---:|---|
| 0 / 1 | 22.3 / -25.2 | 1.000 / 0.033 | no tail | yes / 2.033 | 33.7 / 32.30 | snap 32.30 > 25 |
| 1 / 1 | 22.8 / -25.0 | 1.000 / 0.033 | no tail | yes / 3.433 | 33.8 / 33.00 | snap 33.00 > 25 |
| 2 / 1 | 26.2 / -25.8 | 1.000 / 0.033 | no tail | yes / 4.833 | 36.8 / 35.21 | snap 35.21 > 25 |
| 3 / 2 | 35.7 / -18.0 | 1.000 / 0.033 | no tail | yes / 2.233 | 40.0 / 40.03 | snap 40.03 > 25 |
| 4 / 2 | 32.1 / -17.2 | 1.000 / 0.033 | measured | yes / 4.967 | 25.4 / 25.43 | snap 25.43 > 25 |
| 5 / 2 | 31.8 / -17.2 | 1.000 / 0.033 | no tail | yes / 3.333 | 36.2 / 36.16 | snap 36.16 > 25 |
| 6 / 4 | 77.1 / -25.4 | 1.000 / 0.033 | measured | yes / 2.433 | 41.9 / 41.92 | snap 41.92 > 25 |
| 7 / 4 | 72.7 / -25.1 | 1.000 / 0.033 | measured | yes / 7.133 | 38.0 / 38.00 | snap 38.00 > 25 |
| 8 / 4 | 68.0 / -24.8 | 1.000 / 0.033 | no tail | yes / 3.333 | 72.4 / unsolicited | no support ≤60 cm (min. 72.4) |

### Drop: 10 rejection

| Route / link | First support XZ / ΔY, cm | Unsupported / in_air, with | CV post-support | Goal/finishing, with | The nearest support 3D / snap, see | Why not counted |
|---|---:|---:|---|---:|---:|---|
| 75 / 44 | 204.8 / -10.9 | 0.600 / 0.600 | no tail | yes / 3.800 | 205.0 / unsolicited | no support ≤60 cm (min. 205.0) |
| 76 / 44 | 206.4 / -11.0 | 0.633 / 0.600 | no tail | yes / 5.500 | 206.7 / unsolicited | no support ≤60 cm (min. 206.7) |
| 77 / 44 | 204.8 / -10.9 | 0.600 / 0.600 | no tail | yes / 3.800 | 205.0 / unsolicited | no support ≤60 cm (min. 205.0) |
| 84 / 47 | 178.1 / -16.5 | 0.667 / 0.633 | no tail | yes / 2.300 | 178.8 / unsolicited | no support ≤60 cm (min. 178.8) |
| 85 / 47 | 178.1 / -16.5 | 0.667 / 0.633 | yes, ≥24 of personnel | yes / 3.733 | 154.0 / unsolicited | no support ≤60 cm (min. 154.0) |
| 86 / 47 | 178.1 / -16.5 | 0.667 / 0.633 | yes, ≥50 of personnel | yes / 4.600 | 97.5 / unsolicited | no support ≤60 cm (min. 97.5) |
| 123 / 63 | 191.2 / -7.1 | 0.733 / 0.700 | yes, ≥45 of personnel | yes / 5.433 | 102.0 / unsolicited | no support ≤60 cm (min. 102.0) |
| 127 / 66 | 133.0 / -7.1 | 0.700 / 0.667 | yes, ≥57 of personnel | yes / 5.833 | 109.7 / unsolicited | no support ≤60 cm (min. 109.7) |
| 128 / 66 | 133.1 / -7.1 | 0.700 / 0.667 | yes, ≥28 of personnel | yes / 4.867 | 81.8 / unsolicited | no support ≤60 cm (min. 81.8) |
| 129 / 66 | 133.1 / -7.1 | 0.700 / 0.667 | yes, ≥21 of personnel | yes / 4.633 | 65.4 / unsolicited | no support ≤60 cm (min. 65.4) |

### Comparison with the adopted native sample

In the sample: native action; **3D ≤60 cm** finish; foothold; Detour before landing complete, length ≤1,5 m and **startSnapDistance ≤25 cm**; then stop and **300 ms continuous support in this area**; damageless. Snap — the distance in 3D is not only XZ. The second test required the same geometry/backbone /Detour/snap, but takes one valid frame, **does not require 300 ms**. Thus, in time it is weaker than the sample, rather than rejecting a successful 300-MS landing. `allowTransitions=false`  nearest/snap does not tighten: both branches are looking for the nearest point on the ground polygons; native-test links I was on the net off-mesh links.

| Link / type | Landing of the received CV sample: 3D, cm | Time from action to acceptance, c | Reliance on acceptance |
|---|---:|---:|---|
| 1 / jump | 19.8 | 1.334 | ≥300 ms |
| 2 / jump | 15.2 | 1.334 | ≥300 ms |
| 4 / jump | 14.9 | 1.467 | ≥300 ms |
| 44 / drop | 42.4 | 2.400 | ≥300 ms |
| 47 / drop | 47.8 | 2.333 | ≥300 ms |
| 63 / drop | 45.9 | 2.466 | ≥300 ms |
| 66 / drop | 52.6 | 2.200 | ≥300 ms |

**Eight jump (0–7).** Accounting for the support sees: it got inside the 60-cm sphere, the path request is executed and complete, but snap is **25,43–41,92 cm**, above the same 25-cm sample threshold. The path is short (0–6,91 cm). This is the discarding of the measured result under the additional condition of the sample, without loss of support or id.  snap itself is not decomposed in the record on XZ/Y, so it cannot be said that NPC stood above the gap: the physical support is not the same.  0/1/2/3/5 episodes end in first frame of support; 4 still writing 34 ms; 6/7 still 200 ms, but inside 60 cm fixed **133 ms** continuous support and snap stays above the threshold. A successful test, on the other hand, brings NPC to an accurate landing and takes it after stopping at 300 ms. In these records, such a finale is not witnessed.

**Jump 8.** The real support appeared for **68,0 cm in XZ and 24,8 cm below end** (72,4 cm in 3D): underpass to the required zone. The episode ended in the same frame over the radius of the target 1 m. Footage of support inside 60 see no.

**All ten drop.** Physically jumped and landed, but past the predetermined zone: the first support in **133,0–206,4 sm XZ** from the end, on the ground **7,1–16,5 below**. Six episodes then continued on the ground;  CV return on the support is proved by the specified lower bounds. None of the ten contains a frame of support inside the 60 cm even when walking: the closest result is 65,4 cm in the next step 129. `landing_path_complete=false` there's no evidence of bad Detour: writer does not ask for a way outside 60 cm. Reason for failure - landing geometry.

**Why Achieving a Goal Does Not Save the End.** The episode ends at the distance to the target <1 and the scoring, while the test leads to the very end link. Therefore, the goal can be achieved by flying short of the landing zone or after flying through it in the air. All of them 19 the finish line is within the target range (43,6–99,8 cm); it's not a flag mistake `success`.

**Cut and stop.** There is no proven error in which the frame satisfies the landing criterion, and the accounting for it loses: in 19 episodes, **0 staff** was found, simultaneously passing 60 cm + support + Detour/snap. Eight jump they can’t be called falling past – they physically landed in the sky 60 see, but not given full evidence of the test conditions; recordings are too early to be checked by 300 ms. One jump and all drop did not make it to the desired area on the backbone. The thresholds haven't eased; teacher, accounting and routes were not corrected; 30 never repeated; complete training and training is not started. At this stage, the stop was maintained after two corrected attempts; the user's further decision is given below.

| Type | Achieving goals | Counted | Landing |
|---|---:|---:|---|
| climb | 10/10 | 10/10 | All taken into account the second inspection |
| jump | 10/10 | 1/10 | 8 — support ≤60 see snap >25 cm; 1 — shortfall, 72,4 cm 3D |
| drop | 10/10 | 0/10 | 10 — landing past, 133–206 cm XZ |

Own Ryzen `~/gothic-ai/nav-jumps/build/` removed after parsing; local `build/` removed after previous successful compilation. Records, source links, grids and Python environments saved. The arithmetic of all 30 episodes and the classification of all 19 failures; no new engine or builder changes, no reassemblies or tests have been started.



</details>
