# Physics-based animation and character control techniques in 2026

Records from 23 October 2026. They complement [`npc_body_control_architectures.md`](../npc_body_control_architectures.md). That document selects **tactical** policy: GRU picks primitives `FightAlgo`. The bottom level is disassembled here: how the character's body moves under the physics, when it is led to the animation pose, kept in balance or controlled by a trained network. What is already working in the project: Jolt, ragdoll from `HitZones` capsules to `SwingTwistConstraint`, kinematic "living bodies" in a radius of 20 m active limb chain after hitting an arrow, hero and NPC on `CharacterVirtual`, step 1/60 with and no more than two steps per frame ([docs/physics.md](../../docs/physics.md)). Stage 7 "Fight" marked "in question".

## What Approaches Are There and How They Differ (How They Work, Quality, Sustainability, Cost, Data, Application)

### Takeaway
There are three families of approaches. (1) Animation leads physics: motors or PD pull ragdoll to pose. It is cheap, data-free, well-studied and used in released games. But the slave body is not able to keep balance and needs to stabilize the root. (2) Kinematics plus IK and motion matching: the most responsive they have only secondary physics. (3) Trained physical controllers (DeepMimic, AMP, ASE, PHC, PULSE, MaskedMimic, SuperTrack) keep their balance and recover from shocks. Price: days or weeks of GPU training, MLP for millions of parameters per character and simulator binding. None of the works found are ready for real time in the game.

### Cited Findings

**Animation leads physics (Jolt, Unreal)**
-  Jolt has three ways to pose in `Ragdoll`. `SetPose` teleportation. `DriveToPoseUsingKinematics(pose, dt)` he gives the bodies speed so that they come to the posture for `dt`. `DriveToPoseUsingMotors(pose)` joint-engine. The `DriveToPoseUsingMotors(prevPose, pose, dt)` variant leads both in position and speed. There are also `AddImpulse`, `AddLinearVelocity`, `SetLinearAndAngularVelocity` for all ragdoll and `ResetWarmStart` after a sharp change of posture — [Jolt Ragdoll.h](https://github.com/jrouwe/JoltPhysics/blob/master/Jolt/Physics/Ragdoll/Ragdoll.h)
-  `PositionAndVelocity`: The Jolt engine creates power `stiffness·(target_pos − pos) + damping·(target_vel − vel)`. There is a spring in acceleration mode for setting the spring `ESpringMode::MassNormalizedStiffnessAndDamping`.  `RagdollSettings::CalculateConstraintPriorities` added: it increases joint priority closer to root — [Jolt Release Notes](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/ReleaseNotes.md)
- The frequency of the engine spring should lie in (0, 0,5 × simulation frequency]. For the 60 Hz simulation, the documentation calls 20 Hz hard and 2 Hz soft spring; damping 1 critically. The limit of the moment is set `mMaxTorqueLimit`. Position motors ignore the limit of the moment, angular motors ignore the limit of the force — [Jolt docs](https://jrouwe.github.io/JoltPhysics/)
- Default `mNumVelocitySteps = 10`, `mNumPositionSteps = 2`, `mBaumgarte = 0.2` — [Jolt PhysicsSettings.h](https://github.com/jrouwe/JoltPhysics/blob/master/Jolt/Physics/PhysicsSettings.h)
-  Jolt `PoweredRigTest` example: Each frame samples animation and calls `DriveToPoseUsingMotors` in Position mode or PositionAndVelocity — [PoweredRigTest.cpp](https://github.com/jrouwe/JoltPhysics/blob/master/Samples/Tests/Rig/PoweredRigTest.cpp)
-  Jolt has a `SkeletonMapper`: it carries a pose between the detailed animation skeleton and the simplified ragdoll skeleton in both directions.  ragdoll Bodies can be set in `PhysicsStepListener::OnStep` at the beginning of each step — [Jolt docs](https://jrouwe.github.io/JoltPhysics/)
- The main test of Jolt: "16 10 ragdoll (3680 bodies) clusters with motors on". From 1 to 8 streams acceleration 4,9×, with SMT on 16 streams 5,7×. Absolute values are only on the chart (scale to ~400 steps / s), in the text they are not — [Jolt Multicore Scaling](https://jrouwe.nl/jolt/JoltPhysicsMulticoreScaling.pdf)
- In Unreal, the basic mechanism of partial physics is `Set All Bodies Below Simulate Physics` and `Set All Bodies Below Physics Blend Weight`. With 1,0 weight, the bone and everything below it is completely led by physics, with 0,0, animation returns. The response to the impact is done as follows: find the bone, turn on the simulation, lift the weight to 1 and lower it back — [UE docs: Physics-driven animation](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-driven-animation-in-unreal-engine)

**Kinematics: motion matching and learned motion matching**
- Motion matching periodically searches for a frame in the mocap database based on the following features: position and speed of the feet, pelvic speed, future trajectory. Then goes to it and smooths the gap, for example, inertialization. New movements do not synthesize the method. First time applied in *For Honor* — [Ubisoft La Forge: Learned Motion Matching](https://www.ubisoft.com/en-us/studio/laforge/news/6xXL85Q3bF2vEj76xmnmIu/introducing-learned-motion-matching), [DReCon](https://www.ubisoft.com/en-us/studio/laforge/news/VjEIwquaIyEZZSw5RZI0V/drecon-datadriven-responsive-control-of-physicsbased-characters)
- Learned MM search and database are replaced by three networks: decompressor, stepper and projector.  CPU 's cost constant. Memory decreased in about 10× in a simple example and in about 70× in a large base 590 MB → 17 MB of weights, 8,5 MB after 16-bit quantization. There is no data on the release in the game in the article — [Ubisoft La Forge](https://www.ubisoft.com/en-us/studio/laforge/news/6xXL85Q3bF2vEj76xmnmIu/introducing-learned-motion-matching)
- DReCon (Ubisoft, SIGGRAPH Asia 2019) connects motion matching to physics. MM chooses movement along the trajectory, direction, style and continuity of the stops;  policy -trained tracks it on a physical character. Learning comes with the "worst user" who accidentally pulls the gamepad. The authors call the cost "surprisingly low," but the numbers are only shown on the chart (Xeon E5-1650 v3). In the game, the method is not stated — [Ubisoft La Forge: DReCon](https://www.ubisoft.com/en-us/studio/laforge/news/VjEIwquaIyEZZSw5RZI0V/drecon-datadriven-responsive-control-of-physicsbased-characters)

**Trained physical controllers: numbers**

| Method | Simulator, frequencies | Training | Data | Network, rentime | Source |
|---|---|---|---|---|---|
| AMP (2021) | Bullet,  1,2 kHz simulation, policy 30 Hz, PD targets | 100–300 million samples, **30–140 h on 16 cores CPU** per task | mocap-clips + keyframe | — | [AMP](https://arxiv.org/abs/2104.02180) |
| ASE (2022) | Isaac Gym, 4096  **single-handed V100** environments, 120 Hz simulation, low 30 Hz, high 6 Hz | >10 billion, **~10 day-to-day GPU** | 187 videos, ~30 mines, including gladiator with sword and shield | — | [ASE](https://arxiv.org/abs/2205.01906) |
| SuperTrack (Ubisoft, 2021) | 240 Hz, 20 iterations of the solver; **simulation 300–1000 frame** | balancing occurs through ~2 h GTX 1070; complete **20–40 h** (LaFAN 40 h, 50 h relief) | 20 thousand – 1,5 million personnel; for an interactive controller, the **10–20 min** recorded game with MM | **policy ~1800 frame**, ~20 MB of scales, Xeon E5-1650 | [SuperTrack](https://theorangeduck.com/page/supertrack-motion-tracking-physically-simulated-characters-using-supervised-learning) ([PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf)) |
| PHC+ / PULSE (2023/24) | Isaac Gym, policy 30 Hz, 60 Hz simulation, PD on 69 actuators, moment ≤500 N·m | PHC+ ~10^10 sample, PULSE ~10^9; time and GPU not specified | AMASS | MLP [2048, 1536, 1024, 1024, 512, 512]; latent 32; succession PHC+ 100% / 99,2% (train/test), PULSE 99,8% / 97,1% | [PULSE](https://arxiv.org/html/2310.04582v2) |
| MaskedMimic (2024) | Isaac Gym, 16 384 environment, controller 30 Hz, simulation 120 Hz | **~2 weekly 4×A100**, ~30 billion Steps (Teacher) / 10 billion (Student) | AMASS + HumanML3D + SAMP | prior on transformer; tracking 99,2%, VR 98,1%, relief 95,4% | [MaskedMimic](https://arxiv.org/html/2409.14393) |
| SLMP (march 2026) | Isaac Gym, physics and PD 60 Hz | **on 2×RTX 4090:**  ~24 h tracker, prior ~12 h, two ~8 agents fighting | 2 kickboxing (Xsens 180 Hz) + ~8 min boxing AMASS | tracker [2048…512]; survival of random runs on 10 s 99,8% (VAE 10,2%) | [SLMP](https://arxiv.org/html/2603.01294) |
| SuperMimic (preprint, oct. 2026) | "standard" rigid-body Simulator + Differentiable world model, BPTT | **~3 one-on-one GPU** exceed the baseline trained 7 day 128 GPU (model GPU nameless) | up to 264 motion | 25  129 514 vs. 179 at baseline | [SuperMimic](https://arxiv.org/abs/2610.28480) |

- On NVIDIA 's blog about MaskedMimic: "Optimizing inference speed may enable deployment in real-time games". On VR tracking MaskedMimic 98,1% success, PULSE 93,4%, ASE 37,6%, CALM 10,1% — [NVIDIA blog](https://developer.nvidia.com/blog/unified-whole-body-control-for-physically-simulated-humanoids/)
- SuperTrack on the comparison graph turned out to be more resistant to shocks than PPO, in the entire range of the magnitude of the push. It tracks the root's world position and interrupts the episode when the divergence is greater than 1 m or 90° — [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf)
- In PULSE, random runs are sometimes "stuck in a fallen or standing position." — [PULSE](https://arxiv.org/html/2310.04582v2)

**Application in released games**
- Euphoria (NaturalMotion, Dynamic Motion Synthesis) it was used in GTA IV, GTA V, Red Dead Redemption 1 and 2, Max Payne 3, Star Wars: The Force Unleashed 1 and 2, Backbreaker, Clumsy Ninja.  2017: NaturalMotion terminates licensing — [Wikipedia: Euphoria](https://en.wikipedia.org/wiki/Euphoria_(software))
- Jolt it is used in Horizon Forbidden West and Death Stranding 2 — [Jolt README](https://github.com/jrouwe/JoltPhysics)
- Half Sword (Half Sword Games) — medievalism. The game grew out of a student project with active ragdollwho slash each other with swords. Swimming, blocks and parrying is decided by physics; player controls arms and limbs from the first person. Description made by search: the article Epic Store returned 403, the engine is not confirmed — [Epic Games Store news](https://store.epicgames.com/news/how-half-sword-makes-bloody-brutal-medieval-combat-feel-real)
- EA  Frostbite spoke at GDC with a report "Physics Driven Ragdolls and Animation at EA: From Sports to Star Wars"about ragdoll that follows animation. Content unavailable: GDC Vault on maintenance — [GDC Vault](https://www.gdcvault.com/play/1025210/Physics-Driven-Ragdolls-and-Animation)

### Inferences
- In terms of price and quality, the natural order for us is: kinematics + IK for locomotion; active ragdoll on Jolt motors for reactions (it is already partially available); learned tracking only as a research branch. The reason is higher numbers: training costs days or weeks of GPU, and policy size PHC (~8–9 million parameters by layers [2048…512];  ~17 MFLOP on call) on 10 NPC × 30 Hz gives ~5 GFLOP/s on CPU games.
- For small teams, SuperTrack is most useful: learning with a teacher through world model, 20–40 h on GPU GTX 1070 level, interactive controller from 10–20 minutes of recorded game. But 1,8 ms on policy of one character on Xeon 2014 of the year do not fit into the budget of 10 characters, if the network is not reduced.
- All trained controllers are tied to their simulator: Isaac Gym/PhysX, Bullet. Transferring to Jolt without additional training within Jolt should not be considered working. There is no work on this, but learning in all cases relies on an accurate model of PD and contacts.

### Gaps
- No real `DriveToPoseUsingMotors` value figures per ragdoll in Jolt: graph is available, no numbers in the text.
- No documentation received Unreal Physical Animation Component and Physics Control: the page returned empty content. I did not describe their parameters from memory.
- There are no primary sources for physical animation in Uncharted, The Last of Us, Ghost Recon (GDC Vault not available) behaviorally Euphoria (balance, protective fall) and SIMBICON, virtual model, ZMP. Classical equilibrium controllers not checked in this passage.
- CALM  ControlVAE: There are no training and runtime numbers on arXiv pages.
- There is no confirmed data about the game released with a trained humanoid physical controller (DeepMimic, PHC and the like) in combat.

## Physical melee research: weapons, contacts, cost of training

### Takeaway
The main work on the topic is Won, Gopinath and Hodgins (SIGGRAPH 2021). The sword is attached to the **weld joint** hand, the simulation goes to 480 Hz, control on 30 Hz, stable PD. Training: Simulation Day and 2–5 Days of Competition on a Cluster of 24 Servers CPU. The result is plausible, but boxers are noticeably slower than professionals, and captures in this scheme do not fit. Next articleFresh Work (SLMP, 2026) Teaches Two Unarmed Agents to Fight  ~8 h on 2×RTX 4090 over the tracker, which took ~24 h. Resistance to tremors there was not measured, there are no weapons.

### Cited Findings
- **Won 2021, surroundings.** Boxing: enlarged glove-sized brushes, 5×5 m arena, blows only to the top of the body, round 60 c, wins the one who has done the most damage (physical strength). Fencing: "We attached the weld joint blade to the end of the right hand, mimicking a tightly clamped sword". Arena 12×2 m, touching only the torso, according to the rules of rapier; A counterattack during 1 c gives a draw. Control – target posture, moments count stable PD for all joints except the root — [Won et al. 2021, PDF](https://ai.meta.com/research/publications/control-strategies-for-physically-simulated-characters-performing-two-player-competitive-sports/)
- **Won 2021, number.** Simulation 480 Hz, control 30 Hz, DD-PPO in RLlib.  8 for boxing and 4 for fencing. Each expert - 2 layer on the 64 neuron and output 51. Boxing task encoder – double-layer LSTM on 128, fencing – MLP 128: long memory is not needed there. Iron - 12 machines by weight 2 Xeon E5-2698 v4. Simulation of ~1 day (2e8 transitions). Competition: Boxing 4–5 days (5e8–7e8), 2–3 fencing day (2e8–3e8). Competitive learning in ~1,5 is times slower because there are two characters — [Won et al. 2021](https://dl.acm.org/doi/10.1145/3450626.3459761)
- **Won 2021, restriction.** Multi-agent tasks need "nearly a billion" conversions against ~100 million for single-agent tasks. Fighting and Capturing a policy actor does not cover. Naturality is limited to the original mocap: a boxer with little experience gave slow characters — [Won et al. 2021](https://dl.acm.org/doi/10.1145/3450626.3459761)
- **SLMP (HKUST, march 2026).** Dataset - 2 h kickboxing: kicks and kicks, knees, elbows, slopes and dives. Fight through self-play with a rare reward: hit counts on contact within 0,3 m and a force greater than 30, knockdown gives +50, its own fall −50. Survival of random runs on 10 s — 99,8%. Resistance to tremors and weapons not investigated — [SLMP](https://arxiv.org/html/2603.01294)
- **ASE.** The dataset includes a gladiator with a sword and shield (Reallusion, 187 clips, ~30 min). Low-level skill learns ~10 in one day V100 — [ASE](https://arxiv.org/abs/2205.01906)
- Further multi-person work e.g. SMPLOlympics and "Simulation and Retargeting of Complex Multi-Character Interactions",  Won 2021 is used as a basis for — [SMPLOlympics](https://arxiv.org/html/2407.00187v1), [Multi-character interactions](https://arxiv.org/pdf/2305.20041)

### Inferences
- For the sword in Jolt, the Won approach is directly portable. A weapon is a separate body attached to it `FixedConstraint` (brush-to-brush weld). Alternative - a composite form of a brush with a blade. Fixed it is easier to break (disarm) and give it a limit of strength. Short weapons with a 120–480 Hz brush are at risk of passing through targets, so you need a CCD (`LinearCast`) or stepping.
- Even the research level (480 Hz, training days on hundreds of cores, slow boxers) does not give the "fast and readable" fight, familiar in games. For Gothic, where combat is held on clear attack windows and animations, the full physics of the fighter is a step into another game (Half Sword or Exanima genre), not an improvement Gothic.
- The most realistic gain from physics in combat is secondary effects: the blade’s return when hitting a block or wall, the reaction of the body and limbs, falling, disarming. This corresponds to the 7 stage of `docs/physics.md`: "repulsion of the weapon, physical block, blows in the direction of the blade".

### Gaps
- No separate work was found on physically simulated fencing or sword fighting after 2021. Search for "physics fencing"and "sword fighting RL"brings to tennis and robotics.  NVIDIA and Tencent combat agents not found.
- There is no data on how the blade block is modeled in studies: friction, rebound, grip strength limit.

## Determinism, step, iterations of the solver, cost on CPU

### Takeaway
Jolt determined with the same binary and order of calls API. Cross-platform determinism costs ~8% performance. Ragdoll  60 Hz: Horizon switched from 30 Hz to 2×60 Hz and became more stable and cheaper. Training systems use 60–1200 Hz, and contact and PD are noticeably tougher. In the 10 project, NPC kinematic bodies stand p95 0,285 ms one step further in physics M1 Pro.

### Cited Findings
-  Jolt determinism requires the same binary and the same order of calls that change the simulation. `CROSS_PLATFORM_DETERMINISTIC` it gives the same result on different compilers, OS and architectures at a price ~8%. The order of `BroadPhaseQuery`, `ContactListener` and `GetActiveBodies` results is not deterministic — [Jolt docs](https://jrouwe.github.io/JoltPhysics/)
- According to the documentation, the system is stable at 60 Hz with one collision step. In an example 60 Hz two collision steps every pass lasts 1/120 s — [Jolt docs](https://jrouwe.github.io/JoltPhysics/)
- Horizon Forbidden West he switched from the 30 Hz that has been used in all previous games by two steps on 60 Hz and spent less time on physics. On the boss Slitherfang was an average 3,3 ms with a surge of 21 ms, became 2,1 ms with a surge of 10 ms; ragdoll "it is much more stable due to the higher frequency" — [Rouwe, GDC 2022, notes](https://jrouwe.nl/architectingjolt/ArchitectingJoltPhysics_Rouwe_Jorrit_Notes.pdf)
- Frequencies of training systems: AMP — 1,2 kHz (Bullet), Won — 480 Hz SuperTrack — 240 Hz and 20 iterations ASE and MaskedMimic — 120 Hz PHC and PULSE — 60 Hz, SLMP — 60 Hz — [AMP](https://arxiv.org/abs/2104.02180), [Won 2021](https://dl.acm.org/doi/10.1145/3450626.3459761), [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf), [ASE](https://arxiv.org/abs/2205.01906), [MaskedMimic](https://arxiv.org/html/2409.14393), [PULSE](https://arxiv.org/html/2310.04582v2), [SLMP](https://arxiv.org/html/2603.01294)
- SuperTrack: physics 300–1000 μs per frame at 240 Hz and 20 iterations, policy ~1800 μs per frame (Xeon E5-1650) — [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf)
- **Project measurements by M1 Pro.** 10  NPC with kinematic bodies: median FPS OFF 73,61 / ON 77,39, median p95 step physics ON 0,285 ms, maximum step 35,668 ms (reference) — [reports/physics/2026-10-15-living-npcs](../../reports/physics/2026-10-15-living-npcs/validation-notes.md). Active Arrow Chain: Full `CollisionWorld::tick` ON 0,320 / 0,684 / 1,986 ms (medium/ p95 /max) vs. OFF 0,210 / 0,258 / 0,403 ms — [reports/physics/2026-10-15-arrow-reaction](../../reports/physics/2026-10-15-arrow-reaction/validation-notes.md). 20 concurrent deaths with ragdoll: ON 71,67 FPS / p95 20,16 ms OFF 66,59 FPS / p95 23,29 ms — [docs/physics.md](../../docs/physics.md)

### Inferences
- Hard motors under 60 Hz are limited to the top 30 Hz spring frequency. To keep the blade "in hand" in the impact, most likely you will need 120 Hz: two steps on 60 Hz per frame, as in the case of the Horizon. You can only turn on 2 collision steps when there is a fight nearby. The current limit of "no more than two steps per frame" allows.
- If you train inside Jolt on Ryzen (x86) and run on Mac (ARM), there is no byte repeatability without `CROSS_PLATFORM_DETERMINISTIC`. It is not needed to transfer policy, but to play the battle and e2e are needed.
- Active ragdoll compared to kinematic body in the project while standing tenths of a millisecond p95. Up to the ~2 ms budget for 10 fighters, the stock is available, but the full dynamic body with 10 iterations of the solo, contact with weapons and 120 Hz must be measured separately.

### Gaps
- No Jolt measurements for "10 fully active ragdoll on motors 120 Hz" on M1 Pro: neither external nor project.
- No data was found on how many iterations of velocity and position need a brush-sword chain with a rigid motor in the engine Jolt.

## What is realistically achievable in a small engine on Jolt: player and ~10 fighters on M1 Pro  60 FPS

### Takeaway
Realistic: Gothic Kinematic Animation Remains Owner of Motion and Root. Jolt leads **body** motors to animated posture: hands and body with weapons, with a strong impact the whole body. The pelvis is held by the "hand of God" (root speed through the velocity of the `DriveToPoseUsingKinematics` or `OnStep`). When knockdown - transition to a limp ragdoll, the rise has already been realized. Learned physics controller  10 fighters now rest on three things at once. The first rule of the project: models on Mac do not run. The second is the network delay to `dev-ubuntu` during the 30 Hz. The third is learning in a foreign simulator.

### Cited Findings
- Project rule: "Local models on MacBook do not run... ASR, LLM, TTS, emblems – nothing". Everything that requires GPU lives on `dev-ubuntu`. Ryzen  RTX 3080 10 GB – shared machine for learning and simulations under a common lock — [AGENTS.md](../../AGENTS.md)
- Delay to `dev-ubuntu`: urgent p50/p95 29/31 ms with 10 requests/s  33/88 ms with 40 requests/s — [npc_body_control_architectures.md](../npc_body_control_architectures.md)
- Trained trackers need policy-tic 30 Hz in the same cycle with physics (PHC, ASE, MaskedMimic, Won) – see the table above.
- Cost of training on one consumer GPU: ASE ~10 per day V100; SLMP ~24 + 12 + 8 eh **two-way** RTX 4090; SuperTrack 20–40 h on GPU class GTX 1070; AMP 30–140 h on 16 cores CPU — [ASE](https://arxiv.org/abs/2205.01906), [SLMP](https://arxiv.org/html/2603.01294), [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf), [AMP](https://arxiv.org/abs/2104.02180)
- The project already has "body modes off/kinematic/active/leaning". The limb chain after the arrow becomes dynamic, and the Jolt motors return it to animation, and the pelvis and game movement are preserved — [docs/physics.md](../../docs/physics.md)

### Inferences
- **Achievable (assessed low risk).** Active ragdoll with motors on 10 NPC near, similar to the working chain of the arrow. The weight of physics along the chain is given by the force of impact. Weakening of motors - "stagger", at the threshold of the impulse - knockdown in a lax mode. Recoil of the sword when hitting a block or wall: physical hand with blade plus Fixed constraint, then return to animation. Look  aim IK and foot IK are already available. This is enough for the 7 stage `docs/physics.md`.
- **Achievable with medium risk.** Soft balance without learning: the pelvis holds the "hand of God" with limited strength. If the error of the pose or the speed of the center of mass exceeds the threshold, the force is removed and the character falls. This is no longer SIMBICON or ZMP, but a "crutch" that is usually used for the purpose of the project.
- **Not yet within the rules.** Trained tracker (SuperTrack or PHC) for each fighter. On Mac, running contradicts the "no models" rule, and it cannot be serviced remotely: the 30 Hz cycle plus RTT ~30–90 ms destroys the equilibrium feedback. Only the user can allow this, for example, an exception for small policy in-game CPU.  learned physics is an experiment in the Ryzen.
- If an exception is given, it is worth training **inside Jolt  Ryzen** (CPU: 16 cores, 32)thread, SuperTrack or AMP scale approach. Arithmetic: Won-like fencing needs ~2,5e8 transitions × (480/30) ≈ 4e9 steps of a pair of characters. The time depends on the cost of the pair’s step in Jolt, which is to be measured. I didn't find her.
- Player: Keep on `CharacterVirtual` with kinematic root (section below). Physically do only hand with weapons and react to hits.

### Gaps
- No Measurement: How Much Does One Active ragdoll Jolt with M1 Pro motors at 60 and 120 Hz.
- There is no data on the cost of inferencing small policy (~100 thousand parameters, as Won experts) on ARM CPU in the game cycle. It can be appreciated, but not quoted.

## Hybrid architectures released games: Kinematics as a goal, physics follows, IK rules contacts

### Takeaway
In the games that have been released, which have been confirmed, kinematic animation remains the target or owner, and physics is the only one that can be proven. Examples: blend weight on bones in Unreal, motors to pose in Jolt, Euphoria. Motion matching (For Honor) and learned MM give kinematic target. DReCon  SuperTrack and show a research variant of "MM as a target → trained tracker in physics", but the release in the game is not claimed.

### Cited Findings
- V Unreal mix animation and physics by subtree of bones through `Physics Blend Weight`from 0 up to 1 — [UE docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-driven-animation-in-unreal-engine)
-  Jolt has motor-driven and kinematic-driven ragdoll, and `SkeletonMapper` for posture transfer — [Jolt README](https://github.com/jrouwe/JoltPhysics), [Ragdoll.h](https://github.com/jrouwe/JoltPhysics/blob/master/Jolt/Physics/Ragdoll/Ragdoll.h)
- Euphoria it is in Rockstar RAGE (GTA IV/V, RDR 1/2, Max Payne 3) and in the series Force Unleashed. Licensing terminated in 2017  — [Wikipedia](https://en.wikipedia.org/wiki/Euphoria_(software))
- Motion matching first-time *For Honor*. DReCon receives from MM trajectory and style, and the physical posture is conducted by a trained person policy — [DReCon](https://www.ubisoft.com/en-us/studio/laforge/news/VjEIwquaIyEZZSw5RZI0V/drecon-datadriven-responsive-control-of-physicsbased-characters)
- SuperTrack teaches a tracker on 10–20 minutes of recorded game with a kinematic MM controller and transmits policy root difference between simulated and kinematic characters — [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf)
- Overgrowth (Wolfire): procedural animation from a few key personnel.  GDC 2014 "Report: An Indie Approach to be published Procedural Animation". No details of the report, only a description is known — [Game Developer](https://gamedeveloper.com/design/video-an-indie-approach-to-procedural-animation)

### Inferences
- Generalized scheme for all sources: animation, MM or clip graphs set the target pose and root → IK (stops, eyes, sights) rules contacts → Physics leads selected chains to the position of motors with weight → when pushed above the threshold, the weight of physics increases, the motors weaken → when ragdoll falls, limp → lift through the body posture and animation. The project has already implemented most of this pipeline.

### Gaps
- The initial descriptions of Naughty Dog, Ubisoft (Ghost Recon), EA Frostbite and Guerrilla (characters Horizon). So, "how to AAA" is only validated for Unreal, Jolt and Euphoria at the capability level.

## How to keep the player responsive: input delay and root control

### Takeaway
Direct measurements of input delay for physical characters could not be found. Sources show a common reception: the root and trajectory are set by a kinematic controller (MM, character controller), and the physical body tracks it and can not go far. In the studies, this discrepancy is clearly limited; in physics games, it is secondary.

### Cited Findings
- DReCon:  MM provides responsiveness, and policy learns to be the "worst user" with random input. The authors describe responsiveness qualitatively, without numbers — [DReCon](https://www.ubisoft.com/en-us/studio/laforge/news/VjEIwquaIyEZZSw5RZI0V/drecon-datadriven-responsive-control-of-physicsbased-characters)
- SuperTrack transmits the world root difference to policy, fines drift and interrupts the episode when the divergence is greater than 1 m or 90° — [SuperTrack PDF](https://theorangeduck.com/media/uploads/other_stuff/SuperTrack.pdf)
- Half Sword gives the player direct control of the limbs and weapons in the first person. It is a separate genre of physical simulator, not classic responsiveness action-RPG — [Epic Games Store news](https://store.epicgames.com/news/how-half-sword-makes-bloody-brutal-medieval-combat-feel-real)
- In the project, the hero is already on `CharacterVirtual`, `MoveAlgo` sets the desired displacement, the physical root is accurate, the visual lag is limited to 10 cm — [docs/physics.md](../../docs/physics.md)

### Inferences
- For a hero, the root is not given to physics. `CharacterVirtual` the animation sets the pose, and physics only adds the deviation of the upper body and the arm with the weapon. The recoil is maintained but does not change when the player can act again.
- The physical reaction of the hero to the impact should be visual and short: the motors are weakened at 100–300 ms and restored, the root remains under the control of the engine `CharacterVirtual`. Block windows and attacks remain behind `FightAlgo` and animation.  100–300 ms numbers are a project hypothesis, there is no source on them.
-  NPC has more physics than hero: knockdown, stumbling, loss of weapons. Their sense of control does not care, and readability for the player is preserved due to the return to animation.

### Gaps
- No sources with measured input delay for active ragdoll or physical animation in released games.
-  GDC has no data on the implementation of "hand of god"in specific games. I describe the term and the method as generally accepted, but the original source in this passage is not found.
