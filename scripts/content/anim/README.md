# Custom human animations

Offline tools of step 6 battle port: the basis of movement from Kimodo, transfer to the skeleton of Gothic, viewing in Blender, recording in the database format. Plan, goals of moves and acceptance — [research](../../../reports/Свои%20анимации%20для%20боя.md). The order of work on the move and scripts of measurements, sheets of frames and rollers - skills [`own-animations`](../../../.agents/skills/own-animations/SKILL.md). The game doesn't run these scripts.

## Files

- `gothic_anim.py` — reading and writing skeleton (`*.MDH`), animations (`*.MAN`, `quantized16` and `float32`) and body weights (`*.MDM`) from the database.  Python with numpy, and works in Blender.
- `retarget_soma.py` — transfer of SOMA (Kimodo, 30 or 77 joints) to the skeleton `BIP01`. Retranslation of Gothic poses in SOMA is needed for restrictions.
- `bvh_to_soma.py` — live-actor BVH (skeleton Xsens kit 100STYLE, CC BY 4.0) as follows reading `retarget_soma.py`: Joints in SOMA layout, turns from resting posture. `--frames a,b` picker segment; `--straighten S` straightens the path: the actor walks around the room in circles, each frame is viewed from its place and course on the path smoothed in S seconds (two steps - 2,5 s), and is placed on a straight line along the path +Z. `--info` prints skeleton, frequency and root path. Next steps — `retarget_soma.py --src-fps 60`, `loop_cycle.py`, `knee_floor.py`, `fix_layer.py`.
- `kimodo_moves.py` —  Kimodo generation folders: query, frame length and keys. The key is put in any frame:
  - posture (`fullbody`);
  - hand or foot with a turn (`right-hand` and others) - only such a key holds the turn of the hand with a sword;
  - pelvis (`hips`);
  - points of the path (`root2d`) along the portion of the path, rare or dense (`dense`).

  Pose is taken from the rack, from the frame of the base clip or from the recording in the posture folder.  CFG Settings Grid Writes by Folder to Setup. The form of the first sample (`moves-probe.json`: rack at the ends, `end_free`) is also readable.
- `moves-probe.json`, `moves-probe2.json` — first and second sample. Second is laid out [practice-based Kimodo](../../../reports/Kimodo%20связки%20моделей%20и%20приёмы.md#second-sample-plan).
- `probe2_poses.py` — key poses of the second sample from the clips of Gothic: top of swing, hit, wiring, knee, injection, shoulder contact. Poses are derivatives of the original, so they lie locally and are suitable only for testing; clips for delivery need their poses.
- `own_poses.py` — their key poses on the `BIP01` skeleton by numbers, without frames of Gothic clips. Each bone begins with a binding posture:
  - pelvis, chest and head are set by angles;
  - legs and free arm – IK to the point with the direction of the knee or elbow;
  - hand with a sword - from the direction of the forearm and blade: the grip of the skeleton across the hand, so the edge and fold of the wrist are removed from them.

  Prints checks of posture: misses, angles of joints, wrist fold, blade at the body, center of mass. Number of poses in `poses-strikes.json`, where they come from and how to take them in [note](../../../reports/Свои%20ключевые%20позы%20ударов.md).
  For poses that target ragdoll motors (`poses-brace.json`), the hand has three more fields: `wrist_ext` – the hand is bent backwards from the side where the palm looks; `turn` — squirt around the forearm from the requested palm; `forearm_twist: 0` — the whole turn of the hand is in the wrist, because the elbow of the ragdoll is a hinge.  `{"mirror": "<имя>"}` pose – same posture with left and right sides rearranged. The three-numbered foot in `pos` is torn from the floor: it is the ankle itself, the ankle holds the angle of binding to the lower leg (`heel` > 0 pulls the sock).
- `poses-brace.json` — defensive postures of the knocked-down, two in the direction (forward, backward, left and right sides): `S_BRACE_*` "reaching for the ground" and `S_BRACELAND_*` "taken a hit" ([note](../../../reports/physics/2026-11-14-fall-bracing/README.md)). These are the goals of ragdoll motors, so only the angles of the joints are important: the posture is set standing.
- `ragdoll_limits.py` — posture against the limits of the joints of the human ragdoll engine: repeats the table of the joints `ragdoll.cpp` in the binding position and measures frame recording in terms of the joints themselves - the proportion of the cone, bend, divert, torsion, bend of the hinge and rotation outside its axis. The goal of the motor outside the joint causes the motor to press into the limiter.  1 exit code if the joint is outside the limit; judge - contract engine, script gives the first look at the selection of numbers.
- `moves-strikes.json` — push, charged kick and rhypost on their postures: moves and keys of the second try, from the rack `S_1HRUN`.
- `moves-riposte-victim.json` — victim of repost: an injection in the stomach, folds and retreats half a step; only requests and stand in the first frame.
- `probe_eval.py` — sifting samples: transfers each to `BIP01` with IK stop, measures pace, slip, trembling, blade through the floor, hand keys, turning the foot on the support (`pivot_deg`), lifting the sword after wiring (`rearm`) and the main property of the stroke and rejects at the thresholds. Numbers cut off broken samples, eye takes move on clip.
- `run_kimodo.sh` — run-through `dev-ubuntu`; `kimodo_textencoder_local.py` —  Kimodo text encoder on local copies of models.
- `finish.py` — fine-tuning of the moved stroke: uneven compression of time on keys (`--warp`, monotonous curve), hand with a sword from the rack (`--sword-arm`: Kimodo does not know a sword hand drives the blade through the)body, in rolls, jerks and push - the withdrawal of this hand (`--clear-sword`, `clear_sword` field set: hand and blade above the floor and outside the body; turning of the forearm, bending of the elbow and turning in the shoulder, smoothly on frames; floor - on socks that the stand writes,)recording `float32`.
- `finish_set.py` — it brings a set of moves for three levels of talent and puts them in the content folder. Blow-up — `strikes-finish.json`. For punches, `finish.py` has:
  - `--arm-window` — his hand with his sword during the blow and goes to the stand in return;
  - `--start-ref` / `--end-ref` — end of the clip for another record: swinging into the retention loop, looping into itself;
  - `--lock-speed` — speed-limit;
  - `--lift-skims` — lifts the foot that Kimodo drags across the floor;
  - `--lock-turn` — the foot on the support holds and turn, not only the position.
  - `--arm-ref` ( `arm_ref` field) - hands are drawn not to the rack, but to the frame of another recording of the base: the victim of the repost has a sword hanging as the master walks `HUMANS_1HST2-S_1HWALKL:9`.
  - `--ref-below` — the bottom of the slate is the one that is not written. The stand of the `HUMANS_1HST2-S_1HRUN` master does not write the right foot, and without this the end of the turn did not come to it: the foot remained from Kimodo, with a sock in the floor.

  The `hit` and `sfx` sets fields give the impact of the event, like Gothic strikes: the shot of the `DEF_OPT_FRAME` hit, the end of the entire `DEF_HIT_END` hit (like Gothic, the penultimate frame: the engine considers the hit finished on it and puts the rack), the `ZS_RIGHTHAND` hand and the sound.

   `"concat"` recording in the set glues the completed moves into one record for the test bench: `ani` does not know how to swing chain → loop → release.

  Charges are being watched by the test bench `scripts/bench/anim-strikes-look.bench`. Push and repost removed from the game 2026-11-14 (19 and 20 [port-plan](../../../reports/Боёвка%20No%20Rest%20for%20the%20Wicked%20на%20рельсах%20Готики.md#user-decisions)): their clips remained in the set unused, doubles in the test bench and the test bench of the pair of reposts removed.
- `fix_layer.py` — layer of small edits on top of the moved move: the Kimodo move remains a frame in the frame, details (correct user decision 2026-11-03). The edit calls the limb or bone and the frame window, comes in and out smoothly; the frames outside the windows do not change, the script checks it. For feet of gait: `move` shifts the foot to the vector (leg thrown forward and up before staging), `tread` puts the sock on the floor for the entire support (time sole does not swing).
  - `step` — the foot goes from point to point in an arc instead of moving on the ground;
  - `lift` — the foot or hand is raised, the turn is the same: the foot that turns in place does not cut the ground;
  - `tuck` — knee or elbow bends more strongly, the end pulls up to the hip or shoulder;
  - `soles` — where the sock has gone to the floor, the foot rises just enough to stand on the pillow; the angle enters and exits no faster than the frame, the first and last frame remain on the rack;
  - `rot` — additional bone rotation, `calm` - smoothing the bone jerk on neighboring frames;
  - `hold` — the bones keep their turn from a given frame: the hand with the sword lies motionless relative to the chest and turns over with the body. So the blade in the flip over the shoulder does not jump from one side of the body to the other: `--clear-sword` looks for a pose where the blade above the floor and outside the body, in each frame separately, and at the bottom point of the coup at the beginner threw it behind the frame on the body 178°.
  - `keep` — the bones keep their turn in the world as they were before the layer. The parent's edit does not shift what hangs below: both collarbone are attached to the neck, and the smoothing of the neck otherwise turns the hand with the sword (the newcomer in the roll forward blade dropped from 10 to 3 cm above the ground).

  - `wrist` — hand, bent from the line of the forearm more than `max` degrees, returns to it, the rotation around the forearm is the same.  Kimodo runners have their wrists bent on 25–70°, while Gothic has up to 3°;
  - `pelvis` — the pelvis swings up and down (front view) only by a fraction of `roll` of its sweep of about the average per cycle. The body holds its turn, legs reach the same feet, so only the hips move. Strong swing reads like a woman's walk: women's Gothic 11°, men's 5°.

  - `steady` — the last bone of the list holds `share` 's share of its swing in the world near average, and the desired turn is divided equally between the bones of the list. So the runner keeps his head straight while his chest swings. Both of them are hanging around your neck, so put them together `keep`.

  - `breath` — breathing over the strut loop: a whole number of breaths per cycle, chest straightens (`SPINE1`, `SPINE2`), shoulders rise by turning the collarbone, lower back returns the neck to place. Head and shoulder bones keep turning in the world.  Kimodo rack samples do not breathe.

  `"loop": true` in the edit file - recording of the loop with movement (`loop_cycle.py`): the last frame - the first, shifted on the path. The window can go beyond the last frame of the cycle and continue from the frame 0 (`[18, 23, 25, 29]` in the cycle from 21 frames - 18–20 and 0–8 frames), and the last frame is collected from the first again. Heel cover in the run - `rot` of the lower leg around the axis of the knee, local axis `[0, 1, 0]`.

  The legs and arms are solved by IK on two bones, the knee and elbow remain in their plane. With `joint_clear`, the plane turns exactly so much at the step, lift or bend that the knee or elbow remains above the floor.
- `layer_use.py` — drinking and eating with your left hand over the battle stand ([design](../../../reports/Питьё%20с%20оружием%20в%20руке.md)). The clip moves only the left hand and head, the 21 layer: a stand or walk underneath it holds the spine, legs and hand with a weapon, so the sword does not move.
  - The keys of the hand are in the chest axes (`BIP01 SPINE2`): `stance`, its `chest` point or `mouth`. `mouth` — `ZS_LEFTHAND` in the axes of the head, measured by one frame of the video of Gothic: it sets only the point at the mouth and the tilt of the object.
  - Each key is solved by IK once, between the keys the joints are rotated smoothly slerp. The keys are there, and the hand is not turned anywhere.
  - The item can rotate around its axis (the bottle along the `+Y` slot) so as not to twist the wrist.
  - Prints checks: the object at the mouth, the displacement of the sword, the gap of the elbow to the spine and forearm with a bottle to the blade, torsion of the wrists, bone speed.
  - Set – `uses-weapon.json`, preview – `blender/gothic_rig.py` with `"bottle": true`.
- `loop_keys.py` —  Kimodo task, in which a new walking or running loop is tied to the finished posture (Gothic `S_WALKL` walking): the loop is timed to 30 frames per second in posture recording, keys - complete body postures equally in cycle, 2, 4 or 8 per cycle (`--keys`), one stroke per density. The fewer keys, the more the generator draws. Samples cut `loop_cycle.py --period <секунды цикла>`.
- `loop_cycle.py` — walking or running from a straight stroke ([note](../../../reports/content/2026-11-hero-locomotion/README.md)): step period in height of the feet, double step with the quietest seam, the remainder of the seam (rotation of the knots, height and demolition of the root) is carried around the cycle with a smooth ramp. The cycle is rotated right along the way, begins with the setting of the left foot (the stop stood up when the heel or sock almost does not travel on the ground) and is written by agreement of the engine: the last frame is the first one shifted to the path. Frame rate is selected for the speed of Gothic (`--speed`), the frames of Kimodo are not touched. Prints the seam before and after, pace, step and frames of the production - from them the sounds of steps `sfx_ground`.
- `loop_idle.py` — loop of the rack in place from the sample Kimodo ([note](../../../reports/content/2026-11-hero-locomotion/README.md#pilot-step-2-stand)): a pair of frames with the quietest seam, the remainder of the seam is carried around the cycle, the cycle turns shoulders along the line +Z. The root remains still, its swing goes to `BIP01 PELVIS`: the engine subtracts the root displacement from the pose, and the recording with a moving root carries the character himself. The foot, which does not go beyond `--pin` cm during the cycle, is nailed to the middle place, the leg is solved IK. With `--onto`, only movement remains from the sample: turning each node near its average per cycle and swinging the pelvis are transferred to the pose of the first frame `--ref`. The loop holds the Gothic strut and moves like a pattern, and the Kimodo habits (curved back, reclined collarbone, bent wrists, socks apart) go away along with his average posture.
- `trans_clip.py` — transition between the stand and the loop from the Kimodo sample: start of the `T_RUN_2_RUNL` run, stops `T_RUNL_2_RUN` and `T_RUNR_2_RUN` ([note](../../../reports/content/2026-11-hero-locomotion/README.md#pilot-step-3-start-and-stop-running)). Cuts out the frame window, puts the ends on the poses between which the clip plays (stand, frame loop under the desired leg), removes the demolition of the root sideways and fixes the standing feet. `--mirror` changes left and right: one sample stops on both legs. The stop is packed with the 65 (`MOVE` + `SETTLE`): the engine lets another animation as soon as the root has risen. `--plant`: the foot, which stands the entire clip (the foot on which the step stops), remains in place under both postures of the ends - the root path moves to it, without increasing speed at the joints.
- `run_style.py` — posture of the runner layer over the clip, posture after posture: pelvis below (knees bend to the same feet), pelvic tilt of the body with a straight back and a flat head, elbows open. Root and foot paths don't change. The proportion of the layer by frames (`--w`, `--wdrop`) and the "bell" of the slope (`--bump`) lead to the start in the posture of the loop and stop from it; the same numbers give one pose from the same pose, so the ends of the transitions converge with a stylized loop ([note](../../../reports/content/2026-11-hero-locomotion/README.md), "Running rejected: posture and acceleration").
- `knee_floor.py` — knee does not bend backward: the smallest bend of the chain "hip → knee → node of the foot" `BIP01`, passing through the finished clip. When the body leg is straight, the chain is bent to 13,5° (binding posture); the Kimodo transfer pulled her into a line and the knee arched back at 10° a quarter of the walking cycle. The fold smoothly rises to the binding posture, the foot moves to the hip no more than at 0,6 cm. Put it before `run_style.py` ([note](../../../reports/content/2026-11-hero-locomotion/README.md#knee-back-and-heel-support)).
- `retime_clip.py` — finished clip is played in places faster or slower: `--keys 0:0,6:3,13:10` (clipshot: new frame) compresses the first six frames twice. The postures of the ends and the path of the root remain, standing feet are fixed again. So removed the sluggish start of the run: the sample Kimodo first 0,2 with carries weight, the root is almost worth it.
- `content_pack.py` — puts the finished `BIP01` entries in the folder of the game content: `models/models.json`, `MAN` and `script-overlay` records to the script of the model with new names.
- `xsoma_export.py` — direct native X-SOMA exporter (Stage M1–M2, zero `BIP01` retargeting): solves Kimodo `somaskel77`/`somaskel30` `.npz` or 100STYLE/LAFAN1 `.bvh` directly onto `HUM_RIG_SOMA.MDH.json` with 2-bone ankle IK, monotone cubic `--warp`, `--trim`, `--fps`, `--mirror`, `--root-motion keep|zero`, seamless stationary looping (`--loop`, `--loop-sec`), and `--mask full_body|upper_body --mask-root Spine1`. Writes format-1 `.json` (preserving arbitrary fps) or glTF 2.0 `.glb` using the exact inverse of `gltfTrsToSample`.
- `xsoma_pack.py` — validates and packs native X-SOMA clips into `<content>/animations/xsoma/` (`gothic-xsoma-animations` v1 `manifest.json`): blocks path traversal and `BIP01*` tracks, checks bone names against `HUM_RIG_SOMA.MDH.json`, validates `STEM:ANI` keys against `--base-models <base>/content/models` (`--strict-keys`), deterministically merges manifests, and supports `--remove` rollback. Coverage telemetry analysis and before/after diffs: `scripts/xsoma_anim_coverage.py`.
- `blender/gothic_rig.py` — gothic rig in Blender: skeleton, body and animation as actions. Rendering footage from the side, front, back and three-quarters. The camera goes behind the root, on the floor a meter grid.
- `blender/soma_view.py` —  Kimodo sample as it is generated, on Kimodo (SOMA, its own skinning), without transferring to Gothic skeleton: the same views, size and camera as `gothic_rig.py`'s to put frames next to each other. Need a `kimodo/assets/skeletons/somaskel77/skin_standard.npz` body file with `dev-ubuntu`. With `"seq"`, he draws a ready-made body sequence in the same scene (a new body from the `hero_body/rig_direct.py`). Numbers to this comparison - `transfer_cues.py` Skill `own-animations`.
- `test_anim_tools.py` —  `MAN` recording circle and retarget. Retarget is checked by the direction of the bones, by the circle of the rack through SOMA with and without IK feet and by the hit of the ankles in the ankles SOMA.

## Agreements

Base agreements:
- matrixes are stored in columns;
-  `MAN` sample quaternion – conjugated to normal (`animmath.cpp`);
- centimeters, Y up, the person looks at +Z;
- the left coordinate system, the right hand of the person +X.

 SOMA has a right-hand system, meters, and a person is also looking at the +Z. Between them is a mirror X.

The sword blade lies along the −X slot `ZS_RIGHTHAND`: So the engine is mounting a weapon mix. Bags converted to `.glb` are reflected by X and show the blade along +X - do not take the axis on them.

 Blender is in meters (x, z, y): the character looks at the +Y.

**Bone lengths are taken from clips, not from the skeleton of the binding.** Gothic animated on Biped with other proportions: thigh 40,9 cm instead of 39,3, tibia 44,9 instead of 49,1, the same in all clips. Therefore, the retarget takes the displacement of the nodes from the rack (`--ref`). Without it, the body jumps centimeters at each crossing. The pelvis and collarbone in the original clips also shift, SOMA has no such shifts.

**retarget.**
- Global SOMA turns are transferred to the `BIP01` bones with the displacement found in the overall T posture: Gothic bone rotates in the shortest arc along the bone SOMA. The bone is directed towards its daughter node `BIP01`, not along the local axis X: footy Biped pivot X slouch `TOE0` on 61°, and alignment X tilt each foot the same way.
- Hip joints match: the middle of the thighs of Gothic stands in the middle of `LeftLeg`/`RightLeg` SOMA, the path is scaled along the length of the leg. Gothic's pelvis sits lower above the joints than SOMA, and when relying on the thighs of SOMA, the legs lacked ~8 cm to the ankles.
- IK stop (default): Gothic's ankle stands in the ankle of SOMA, carried by the same scale; the thigh and tibia are resolved by IK on two bones, the turn of the foot remains. When the heel is raised and the support on the toe, the Gothic sock remains where it touched the ground: the Gothic foot is longer (26 cm to `TOE0` vs. 14 cm to the ground `ToeBase`). Without IK, the support foot glide: median 0,3 cm per frame, peaks 1–4 cm on 72 samples of the first sample; with IK — 0,00 and no more than 1,5 cm, as in the output itself Kimodo.
- The feet descend to the height of the ankle.

Check - circle of the 1H rack through SOMA and back 0,0 cm and 0,0° without IK, up to 1 cm IK.

## Commands

```sh
B=~/.cache/gothic-ai/base/<отпечаток>/models
# probe folder → dev-ubuntu → generation
python3 scripts/content/anim/probe2_poses.py $B /abs/poses
python3 scripts/content/anim/kimodo_moves.py scripts/content/anim/moves-probe2.json $B <soma.npz> /abs/probe /abs/poses
rsync -a /abs/probe/ dev-ubuntu:gothic-ai/kimodo/probe/
ssh dev-ubuntu 'bash ~/gothic-ai/kimodo/run_kimodo.sh ~/gothic-ai/kimodo/probe'
# sample
python3 scripts/content/anim/retarget_soma.py out_00.npz $B/HUMANS.MDH.json /abs/HUMANS-T_X.MAN.json \
  --name T_X --ref $B/HUMANS_1HST1-S_1H.MAN.json
# native X-SOMA sidecar export & pack (zero BIP01 retargeting)
python3 scripts/content/anim/xsoma_export.py out_00.npz ~/.local/share/gothic-ai/content/models/HUM_RIG_SOMA.MDH.json \
  /abs/T_DIALOGGESTURE_01.json --name T_DIALOGGESTURE_01 --fps 30 --mask upper_body --mask-root Spine1
python3 scripts/content/anim/xsoma_pack.py ~/.local/share/gothic-ai/content \
  --base-models $B --strict-keys \
  --key HUMANS:T_DIALOGGESTURE_01 --file /abs/T_DIALOGGESTURE_01.json \
  --layer-mask upper_body --mask-root Spine1 --fps 30 --blend-in-ms 80 --blend-out-ms 100
# coverage analysis / diff
python3 scripts/xsoma_anim_coverage.py /abs/before/anim_coverage.json --humans-only --top 40
python3 scripts/xsoma_anim_coverage.py --humans-only --compare /abs/before/anim_coverage.json /abs/after/anim_coverage.json
# view
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
  -P scripts/content/anim/blender/gothic_rig.py -- /abs/rig.json
```

`<soma.npz>` — exit KimodoAnd from it comes the shifting of peace SOMA.

Kimodo  `dev-ubuntu` in `~/gothic-ai/kimodo/`: your venv, without service.
- Its text encoder is LLM2Vec on `Meta-Llama-3-8B-Instruct`. Meta the model is closed in form, so the copies are in `~/gothic-ai/kimodo/models/`: open copy `NousResearch/Meta-Llama-3-8B-Instruct` (SHA-256 all four scale files are the same as the repository Meta) and both adapters LLM2Vec. The Llama 3 license is valid for them. `kimodo_textencoder_local.py` runs the Kimodo server on these copies; the copy is next to the `run_kimodo.sh`.
- The encoder runs on CPU, about 16 GB of memory, with a 22 GB. Generation takes up less than 3 GB of video memory.

 `.blend` files and Gothic body shots are original content: none in git.
