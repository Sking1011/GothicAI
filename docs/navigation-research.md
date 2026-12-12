# How characters learn to choose a direction and which approaches apply here

Overview of 2026-10-20 to [`navigation.md`](navigation.md). Four areas covered:

- **The embodied AI:** Habitat, Gibson, AI2-THOR.
- **Robotics:** privileged teacher → student, locomotion, parkour.
- **The gaming industry:** Ubisoft, EA, Microsoft, DeepMind, OpenAI, Embark, Sony.
- **Imitation traps** and the transition from imitation to RL.

Each work is open by reference, numbers are taken from the articles themselves. Exceptions: "Impossibly Good Experts" read only from the abstract; ARC Raiders — report-retelling;  GT Sophy iron - press release.

The budget is always the same: our **≈2,5 thousand decisions/s** is the **≈9 million per hour, ≈200 million per day**.

## Mainstream

1. **Our scheme is standard for the field.** Self-centered memory card → recurrent politics.
   - Ubisoft: local 3D employment + rays + LSTM.
   - EA  Battlefield 6: 50×50 employment card cheaper than 24 rays 14 vs. 27 µs.
   - Habitat: depth + GRU.

   We're not going away.
2. **All our failures are known diseases with known drugs:**
   - " copy-pupil;
   - collapse of DAgger at β=0;
   - teacher-student gap;
   -  PPO decline after iteration 35;
   - jumping.

   Summary table below.
3. **An honest teacher is the right direction, and this is most strongly supported by the data.**
   -  PIRLNav BC in shortest-track demonstrations gave **6,4%** success, in demonstrations of the research agent - **44,9%**, on human — **64,1%**.
   - Navmesh teacher v2 is the "shortest way". v3 in memory, it is "a research agent".
4. **For bypasses to visible objects, the most reliable hybrid:** the planner gives a sub-goal on his map, the learned controller leads the body.
   - GameRLand3D (Ubisoft): **69,6% → 85,9%** new-card.
   - Active Neural SLAM: **0,95 against 0,64**.
   - Gervet: in the real world, **90% against 23%** is a cross-cutting network.

   Our v3 is already such a scheduler and uses only memory NPC. It's a matter of decision, see. [last section](#what-to-decide).
5. **The planner does not predict the moving goal - here you need to RL.**
   - Habitat 3.0 he taught following a person with a "strip" reward for about 200 million steps, we have this day.
   - Ubisoft  EA has been taught to navigate with jumps on 100–300 million frames, we have 0,5–1,5 days.
   - Billion-dollar parkour budgets are not available to us.

## Our Failures and What the Field Does

| What do we have | Known cause | What helps | Location |
|---|---|---|---|
| BC I copied the past action and didn’t return to the path | Causal confusion. From the history of observations, you can guess the past action of the teacher, and the network copies it. We don't have past keys, but GRU sees shifting rays and maps | **DAgger** — that's the cure.  **weighting**: N/n_I weight where   past performance is labeled; Habitat-Web he does it in all his experiences. Plus the noise performed by the teacher with the tag-correction (DART). Keyframes (Wen 2021): frames where past action does not predict the next, weight ×5 | [de Haan 2019](https://arxiv.org/abs/1905.11979), [Wen 2020](https://arxiv.org/abs/2010.14876), [Wen 2021](https://arxiv.org/abs/2106.06452), [Wijmans 2019](https://arxiv.org/abs/1904.03461), [DART](https://arxiv.org/abs/1703.09327), [ChauffeurNet](https://arxiv.org/abs/1812.03079) |
| DAgger at=0 collapse | Early student sits at stops where tags are useless. The teacher was telling the student what he didn’t see | **β by condition, not by general.** The teacher takes control when stressing or avoiding carrots; floor≈0,1. Copy all rounds of data. With an honest teacher, the tags in the accents become doable | [DAgger](https://arxiv.org/abs/1011.0686), [SafeDAgger](https://arxiv.org/abs/1605.06450), [EnsembleDAgger](https://arxiv.org/abs/1807.08364), [CMP](https://arxiv.org/abs/1702.03920) |
| The teacher knows more than the student | "The gap of imitation:"expert answers are impossible with the knowledge of the student | Make the teacher honest: we have v3, formally — A2D. Or **ADVISOR**: weight of imitation by condition w = exp(−α·KL(teacher ‖ assist-head)). Where the student can not keep up, w→0 and works RL. PointNav: **88,2% against 78,2%** fixed-mix | [ADVISOR](https://arxiv.org/abs/2007.12173), [A2D](https://arxiv.org/abs/2012.15566), [Walsman 2023](https://mlanthology.org/iclr/2023/walsman2023iclr-impossibly), [COSIL](https://arxiv.org/abs/2211.01991) |
| PPO: best 35, 50 Validation 43 → 29, idle 41,72% | Detailed in the following table. Three well-known causes coincide: forgetting, a high LR actor, and "beneficial standing." | Recipe PIRLNav/VPT/Kickstarting, section ["PPO freshly"](#2-ppo-again-after-bc3) | [PIRLNav](https://arxiv.org/abs/2301.07302), [Wołczyk 2024](https://arxiv.org/abs/2402.02868), [VPT](https://arxiv.org/abs/2206.11795), [Kickstarting](https://arxiv.org/abs/1803.03835) |
| The sample is better than argmax (41 vs. 33–35 from the sample 60) | Expected: in partial observability, the stochastic policy is strictly better than any deterministic one, and argmax loops in similar places. The Habitat evaluator always samples | Leave the sample. Pick up the temperature on the heads: move closer to greedy, maneuvers sample, as in a CS:GO agent. Valuing it by a few seed: mistake 41/60 ≈ ±3,6 route | [Singh 1994](https://web.eecs.umich.edu/~baveja/Papers/ML94.pdf), [Habitat evaluator](https://github.com/facebookresearch/habitat-lab/blob/main/habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py), [Pearce 2021](https://arxiv.org/abs/2104.04258) |
| Jumping and climbing are rare (<1%), the pressings are explained by the entrance to 43% | The tags are noisy from the student's point of view. Re-weighing makes noise: in Minecraft BC, it didn't help | First **marker**: Jump only when an obstacle is visible in your memory. Then a separate head maneuver {no, jump, climb in}, windows ±1 with ×5, focal loss around the event. Separate episodes of obstacles, as in Robot Parkour | [Zhuang 2023](https://arxiv.org/abs/2309.05665), [Kanervisto 2020](https://arxiv.org/abs/2005.03374), [ANYmal Parkour](https://arxiv.org/abs/2306.14874) |
| Following 76% in the 2–5 m band, approach weak | Teacher doesn't predict purpose | RL with reward bandwidth, as in Habitat 3.0, and random paths and target speeds: in Luo **2547 against 840** without randomization | [Habitat 3.0](https://arxiv.org/abs/2310.13724), [Luo 2018](https://arxiv.org/abs/1705.10561), [EVT 2024](https://arxiv.org/abs/2404.09857) |

### Why PPO has lost: a reconciliation with our run

Our settings ([report PPO](../reports/navigation/2026-10-18-ppo/README.md)) vs. works where the transition from imitation to RL went smoothly:

| Parameter | We have | PIRLNav / VPT / Wołczyk | Conclusion |
|---|---|---|---|
| Warming up criticism | 3 iterations, ≈1 million solutions | ≈8 step; the actor is frozen, the last layer of criticism is near zero | Our warming up is 8 times shorter. Unprepared critic spoils actor's gradient;  PIRLNav without warming up 52,0 → 53,6 with early failure, with warming up → 61,9 |
| LR stageman | 3·10⁻⁵, iteratively 28 — **10⁻⁴** | 1,5·10⁻⁵ (PIRLNav), 2·10⁻⁵ (VPT), run-up 0 | After raising LR, the best point is through 7 iterations, then decline.  5–7 times higher than accepted |
| Anchor | KL frozen round 2: 0,083 → 0,01 for 10 million | KL with the floor (VPT: 0,2·0,9995ⁱ); better CE to the teacher on their own states (Kickstarting); 20%  BC buffer repeat (Wołczyk) | The anchor to the copy of the 2 round is weak and quickly went to zero. Rare states (transitions, water) are not protected, they are forgotten |
| Stress penalty | −0,05, only when commanded | Rudin: −1 a step if the speed <0,1 s/s further 0,5 in fact, not on command | The release of traffic removed the fine: idle 0,05% → 41,72%. Classic award hack |
| Length of collection | 40 s, then dumping | Full episodes or start from the middle of the route and from the saved (stops reverse curriculum) | Late dead ends (230–240 s) were not collected |

It is a coincidence with literature, not a proven cause. But every line is cheap to fix.

## Recommendations on the value of effort

### 1.  nav-bc3 (the next task already agreed)

It's all down cheap, it's zero (only training) and it's hitting our failures.

1. **Learn v3, DAgger with v3 as a marker** — confirmed, see above.
2. **The weight of the change points:**
   - w = N/n_I cut-off [1, 10] steps where the mark is   past performed action;
   - steps taken by the teacher, ×0,5.

   A few lines in `nav_bc_train.py`, now it's just class weights and heads.
3. **β as regards the floor 0,1:**
   - teacher takes control when stressing or avoiding carrots;
   - DART-noise in 10% episodes: 3–10 random key solutions, tag - teacher fix;
   - all rounds are piling up.
4. **Auxiliary Heads for Training Only:**
   - recover the true local map (wall, cliff, water) from GRU memory, weight 0,5;
   - geodesic distance and direction of Detour to target;
   - "I will be in water or in water through 2 ";
   - next-frame.

   Data:
   - the task of accelerating PointNav in **5,5 once** (Ye 2020);
   -  Mirowski depth from LSTM raised the area under the learning curve by 1,4–2,6 times;
   - recovery of the card from memory - the basis of the student Miki 2022.

   Heads are trained from navmesh, but do not enter into the random. This is the rule of "only teaches.".
5. **Many goals for one state.**
   - LbC "all-branch": the same state is marked by the teacher for several purposes. In CARLA, it boosted success from 16% to 64%.
   -  v3 is a function only from the student input. So, the saved frames can be re-marked for another purpose: another carrot, object, purpose of the following.
   - You need to check how v3 ’s response depends on the chain of your past actions.
6. **Jumping:** honest tags + head manoeuvre + windows ×5 + focal loss, as in the table.

Sources: [Ye 2020](https://arxiv.org/abs/2007.04561), [Mirowski 2017](https://arxiv.org/abs/1611.03673), [UNREAL](https://arxiv.org/abs/1611.05397), [Miki 2022](https://arxiv.org/abs/2201.08117), [Learning by Cheating](https://arxiv.org/abs/1912.12294), [BADGR](https://arxiv.org/abs/2002.05700).

### 2. PPO again, after bc3

The recipe is made from PIRLNav, Kickstarting, VPT, Wołczyk and legged_gym. Budget ≈40 million decisions, ≈4,5 h.

1. Start from the best bc3. Card and ray encoders frozen, learning GRU and heads.
2. **Warming up criticism of 5–8 million decisions:** the actor freezes and samples, the last layer of the critic is initialized near zero, the value goals are rationed.
3. **Dispersal:** LR stageman 0 → 1·10⁻⁵ for 2 millions of solutions LR criticism 2,5·10⁻⁴ → 2,5·10⁻⁵.
4. **Instead of KL to a frozen round 2** — cross-entropy to the v3 label at each state:
   -  1,0 → 0,1 for the first 10 million decisions, then the floor 0,1, not zero;
   - plus 20% sequences of each update from the DAgger buffer so that jumps and water are not forgotten.

   If we leave the markings in the teacher's place, the weight of the ADVISOR.
5. **The penalty of the stress on the actual speed:** −speed-decision <0,1 s/s further 0,5 m regardless of the team. It closes the benefit of standing.
6. **Episode length:** full episodes or start from the middle of the routes and from the saved stops a few seconds before the (failure reverse training program).
7. **Hygiene PPO:**
   - early-stage KL >0,02;
   - monitor the rank of signs and dead neurons GRU (Moalla 2024);
   - with height - L2 to the initial weights 10⁻⁴.
8. **Training programme:**
   - take pairs (district, type of goal) with current success 10–90%;
   - play off-seater (PLR).
9. **Waiting:** +5–10 the main gain on top of a good BC is stability.  PIRLNav increases from RL as it grows BC.

Sources: [PIRLNav](https://arxiv.org/abs/2301.07302), [Kickstarting](https://arxiv.org/abs/1803.03835), [VPT](https://arxiv.org/abs/2206.11795), [Wołczyk 2024](https://arxiv.org/abs/2402.02868), [legged_gym](https://arxiv.org/abs/2109.11978), [Rudin 2022](https://arxiv.org/abs/2209.12827), [Moalla 2024](https://arxiv.org/abs/2405.00662), [Florensa 2017](https://arxiv.org/abs/1707.05300), [PLR](https://arxiv.org/abs/2010.03934), [XLand](https://arxiv.org/abs/2107.12808).

### 3. Follow-up and approach: RL with reward stripes

Modeled on Habitat 3.0 SocialNav, where the 1–2 band is m; we're 2–5 m:

- fine closer to 2 m;
- strip-fly;
- reward for the closeness of the target (they have within 3 m);
- long-term retention bonus;
- −0,01 decision.

The target walks random paths and speeds. To "get to the monster" – a wandering or evading target (AD-VAT). Habitat 3.0: ≈200 million steps (we have a day), RL itself learned to retreat and yield in narrowness. You can start with v3 s β-noise — EVT has offline CQL per hour per hour 3090.

### 4. Humanity

Microsoft (Navigation Turing Test, "Navigates Like Me"): judges issue agent for sharp camera turns, zigzag, wall bumps, slow movement and circling. The only agent at the level of random guessing received:

- corner-breaker >0,15 and for hitting the wall −0,05;
- slow-motion −0,01;
- smaller corners, 6 to the side.

We have the same penalties in PPO, a sample with a temperature below 1 and a short hold of action instead of a short one argmax. Merilo is a small classifier of "person or agent" on recorded user runs in the test environment. Our goal of "≤15% corners on site" is a special case.

[NTT](https://arxiv.org/abs/2105.09637), [Milani 2023](https://arxiv.org/abs/2303.02160).

### 5. Engineering, as appropriate

- **Capacity.** V Sample Factory simulation CPU overlap GPU (146 thousand. FPS on VizDoom). Check that we have no withdrawal waiting for the collection.
- **The price of an eye in the game.** EA: observations, not the network: budget <100–200 μx on the solution, the map is cheaper than the rays. ARC Raiders caches rays on a static world in world coordinates.
- **Checking roads with your body.** PRM-RL and GameRLand3D only leave an edge of the graph if the agent actually passes it (≥85% of the graph 20). You can drive the author’s network of paths by a student: "familiar roads" will become only those that this body can do, and failed ribs – difficult examples.
- **Dangers from experience.** Qi 2020 and BADGR tags the cells by outcome: lean, get damaged, drown. Trained cost map lifts success on +45% vs pure geometry. This is the way to raise the ceiling of v3 (22/30 points even on a true map) and close the water.

Sources: [Sample Factory](https://arxiv.org/abs/2006.11751), [Gillberg 2023](https://arxiv.org/abs/2307.11105), [Sestini 2026](https://arxiv.org/html/2606.20210), [PRM-RL](https://arxiv.org/abs/1710.03937), [GameRLand3D](https://arxiv.org/abs/2112.11731), [Qi 2020](https://arxiv.org/abs/2001.02364).

## What's wrong with us

- **offline Q-learning (IQL, RLPD, Cal-QL):** you need a recurrent burn-in buffer and a lot of updates a step further. You can only filter DAgger tags primarily by critic.
- **ACT, diffusionism:** it is necessary for multimodal continuous actions. There is no benefit for discrete keys, except for a short macro jump.
- **A purely sparse reward "only at the end"** (Rudin 2022): 400 million steps to targets in 1–5 m. Just over the top of the teachers' members.
- **Separate batch simulator** (Galactic, Megaverse):  10–100 times faster, but we need to rewrite the physics of jumping and CV. Long-term.

## What to decide

The strongest data on bypasses to visible objects and outside familiar roads is in a hybrid: the planner gives a sub-goal on his map, the learned network leads the body. "NPC walks with its eyesight, only teaches, he" does not violate: v3 sees only memory NPC. But it changes "the body GRU"on"GRU + Planner in his memory".

Options:

- **And. Clean GRU.** Learn everything through bc3 and PPO as planned. Risk: In the literature, end-to-end policies are consistently weaker at the "last mile" and roundabouts.
- **B. Hybrids behind familiar roads.** v3  NPC gives carrots to `beyond_known` and visible objects, GRU leads legs, jumps, exits stops and follows. Redesigning through ~5 with no progress. Risk: The v3 (22/30 on the true map) comes into play. Raise it with a trained cost of cells.
- **V. First, A, B, as a backup,** if bc3 and PPO do not give ≥80% on rounds.

 1–4 points above are required for any selection.

## All sources by topic

- **PointNav scale:**
  - [DD-PPO](https://arxiv.org/abs/1911.00357): 2,5 billion people, success 0,997; 90% peak to 100 million;
  - [VER](https://arxiv.org/abs/2210.05064);
  - [Galactic](https://arxiv.org/abs/2306.07552);
  - [Emergence of Maps](https://arxiv.org/abs/2301.13261): decoded from memory with precision 98%;
  - [Partsey 2022](https://arxiv.org/abs/2206.00997).
- **Maps and modules:**
  - [CMP](https://arxiv.org/abs/1702.03920), [VIN](https://arxiv.org/abs/1602.02867), [GPPN](https://arxiv.org/abs/1806.06408), [Neural A*](https://arxiv.org/abs/2009.07476);
  - [Active Neural SLAM](https://arxiv.org/abs/2004.05155), [SemExp](https://arxiv.org/abs/2007.00643), [PONI](https://arxiv.org/abs/2201.10029), [Occupancy Anticipation](https://arxiv.org/abs/2008.09285);
  - [Gervet 2023](https://arxiv.org/abs/2212.00922), [SLING](https://arxiv.org/abs/2211.11746), [Chen 2019 exploration](https://arxiv.org/abs/1903.01959).
- **Teacher:**
  - [Learning by Cheating](https://arxiv.org/abs/1912.12294), [Lee 2020](https://arxiv.org/abs/2010.11251), [RMA](https://arxiv.org/abs/2107.04034), [Miki 2022](https://arxiv.org/abs/2201.08117);
  - [Asymmetric AC](https://arxiv.org/abs/1710.06542), [Baisero 2022](https://arxiv.org/abs/2105.11674): criticism needs history and state of affairs; we do;
  - [TGRL](https://arxiv.org/abs/2307.03186), [Swamy 2022](https://arxiv.org/abs/2208.02225).
- **Locomotion and parkour:**
  - [Rudin 2022 Advanced Skills](https://arxiv.org/abs/2209.12827), [ViNL](https://arxiv.org/abs/2210.14791);
  - [Lee 2024](https://arxiv.org/abs/2405.01792):  20 buffer of visited points and penalty for repeating against loops;
  - [Agile But Safe](https://arxiv.org/abs/2401.17583), [Extreme Parkour](https://arxiv.org/abs/2309.14341): A gate with the consent of the teacher instead of a general β.
- **Topological navigation:**
  - [SPTM](https://arxiv.org/abs/1803.00653), [GNM](https://arxiv.org/abs/2210.03370), [ViNT](https://arxiv.org/abs/2306.14846);
  - [NoMaD](https://arxiv.org/abs/2310.07896):  0,5 target mask gives one network and wander, and a hike to the goal;
  - [ViKiNG](https://arxiv.org/abs/2202.11271).
- **Games:**
  - [Ubisoft AAA](https://arxiv.org/abs/2011.04764), [EA Bergdahl 2020](https://arxiv.org/abs/2103.15819), [Gordillo 2021](https://arxiv.org/abs/2103.13798), [CCPT](https://arxiv.org/abs/2202.10057), [Sestini DAgger](https://arxiv.org/abs/2208.07811);
  - [FTW](https://arxiv.org/abs/1807.01281), [Cities without a map](https://arxiv.org/abs/1804.00168), [SIMA](https://deepmind.google/blog/sima-generalist-ai-agent-for-3d-virtual-environments/);
  - [GT Sophy](https://www.nature.com/articles/s41586-021-04357-7), [ARC Raiders, report GDC 2026](https://schedule.gdconf.com/session/learning-to-move-physics-based-enemy-locomotion-in-arc-raiders/917319).
- **Imitation and further education:**
  - [CIL](https://arxiv.org/abs/1710.02410), [Codevilla 2019](https://arxiv.org/abs/1904.08980): "inertia" and spread of seed to 42%;
  - [HG-DAgger](https://arxiv.org/abs/1810.02890), [ThriftyDAgger](https://arxiv.org/abs/2109.08273);
  - [JSRL](https://arxiv.org/abs/2204.02372), [DAPG](https://arxiv.org/abs/1709.10087), [WSRL](https://arxiv.org/abs/2412.07762), [Juliani 2024](https://arxiv.org/abs/2405.19153);
  - [Habitat-Web](https://arxiv.org/abs/2204.03514), [Focal loss](https://arxiv.org/abs/1708.02002), [ACT](https://arxiv.org/abs/2304.13705).
- **Persecution:** [AD-VAT](https://iclr.cc/virtual/2019/poster/1082), [Hide-and-seek](https://arxiv.org/abs/1909.07528).
