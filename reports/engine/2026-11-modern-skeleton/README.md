# From the Gothic skeleton to the modern skeleton: research and plan

2026-11-08. The reason — [heroism](../../content/2026-11-hero-body/anatomy.md). The knee of the skeleton `HUMANS.MDH` is 5–8 cm higher than the human, so the body on it does not come out harmoniously. User suggested to move from skeletons Gothic to accepted in the industry. This is the "Stage Plan 3. People" from [play](../../../docs/own-content.md) ("new skeleton...bones matching layer"), only earlier and in a specific way.

## Summary

- **Standard - Humanoid in Names Unreal.** Ready version - Rig `game_engine` from MPFB 2: 53 bone, CC0, it is already our body. Later, he will be added to twisted bones and nests under the gun.
- **Comparison with other skeletons and bodies** (SOMA from Kimodo, SOMA-X, Anny, UE5, MetaHuman, paid generators)  [section](#comparison-of-candidates-2026-11-09).  MPFB and Unreal names remain; more advantageous than choosing a skeleton layer of roles, correction of the shape by posture and motion matching.
- **Transition in two steps, "without a big bang".**
  1. **Render-skeleton.** The game logic remains on the Gothic skeleton, and our meds (body, clothing) sit on the new skeleton. His posture is calculated from each frame Gothic. Get human proportions and modern rig at once, no game system touches.
  2. **Logical skeleton.** Engine systems gradually move to bone requests for roles. When the animations are enough, the new skeleton becomes the main one.

## How it works

- **The de facto standard is a humanoid Epic.**
  - Names: `root`, `pelvis`, `spine_01…`, `neck_01`, `head`, `clavicle_l`, `upperarm_l`, `lowerarm_l`, `hand_l`, three fingers each, `thigh_l`, `calf_l`, `foot_l`, `ball_l`.
  -  UE5 vertebrae 5, cervical bones 2, have twisted bones and bones IK ([hierarchy](https://forums.unrealengine.com/t/unreal-engine-rigging-bone-hierarchy-and-naming-for-animation-compatibility/2719914)).
  - These names are calculated Quaternius UAL, MPFB `game_engine` and, through the name table, Mixamo.
- **The same level of compliance is found in Unity and VRM.**
  - Unity Humanoid — obligatory and optional bones and a "muscle space" in which animation is transferred between any humanoids of the same structure ([Unity](https://docs.unity3d.com/Manual/AvatarCreationandSetup.html)).
  - VRM — open standard humanoid on glTF: required pelvis, spine, head, arms and legs; chest, neck, fingers, eyes and jaw - if desired ([VRM 1.0, humanoid](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/humanoid.md)).
- **Transferring animation to other proportions.**
  - From animation take turns, bone lengths - from the target skeleton. Taz - from animation with scale of height, root and bone weapons - as is ([Epic, retargeting](https://www.unrealengine.com/blog/intro-to-animation-retargeting-in-ue4)).
  - Turns are carried through the difference of the binding postures: the displacement of the bone is considered once out of the world turns of both binding postures. Simple copying of local turns twists limbs ([Orillusion Retargeter](https://www.orillusion.com/api/classes/Retargeter.html)).
- **The face in industry is shapes, not bones** (52 form ARKit). We already have `FaceRig` and Audio2Face.
- **Licenses.**
  - Names and hierarchy of bones - agreement, they can be taken.
  - Assets of the UE mannequin (mock, animation) - only inside Unreal.
  - Mixamo allows animations in games, but not source files in plain form. We don't put them in a public repository ([FAQ Mixamo](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775)).
  - Quaternius Universal Animation Library — CC0, 120+ humanoid animation UE5 ([Quaternius](https://quaternius.com/packs/universalanimationlibrary.html)).

## What our engine and tools can do

Review of the code - at the links below, excerpt.

- **Search for a bone by name** it's almost everywhere `Skeleton::findNode` (`skeleton.cpp:58`), `Pose::findNode` and `ProtoMesh::findNode`. Head caches in `Skeleton::BIP01_HEAD`.
  - The search for the exact name is in `footik.cpp`, `gaze.cpp`, `aim.cpp`, `aimwalk.cpp`, `bowdraw.cpp`, `lean.cpp`, `flinch.cpp`.
  - The hit zones (`hitzones.cpp`) and regdoll (`ragdoll.cpp`) look for bones by substring: `THIGH`, `FOREARM`, `" R "`. Under the names Unreal (`lowerarm`, `ball`) their rules will have to be rewritten.
- **Animations tied to skeleton by node indexes.**
  - MAN stores a list of nodes and pairs (shift, turn) per frame (`animation.h`, `pose.cpp:541`).
  - Root is knot 0 (`animation.cpp:681`).
  - Overlay must have the same number of nodes (`animationsolver.cpp:62`).
  - Bone lengths sewn into each frame (`pose.cpp`, `implMkSkeleton`).
- **Skeen tied to MDH nodes by index** (`SkinWeight`, `uint8 node_index`).  `MdlVisual` has one skeleton; GLB it can't replace the skin model.
- **Nests `ZS_*`** — skeletal.
  - They are used by weapons, shield, torch, bow, objects of events MDS (`npc.cpp:6786-6850`).
  - Effects refer to them from scripts FX (`effect.cpp:24`).
  - The orientation of the nest is important: the blade goes along −X `ZS_RIGHTHAND`.
- **Limit of bones of the skeleton — `255`** (`resources.h:76`, `materials_common.glsl:28`;  2026-12-01 raised from historic `96` to natural ceiling `uint8_t boneId[4]` — GPU long ago stores matrices in dynamic SSBO `instanceMem` by the actual number of bones of the mesh). This removes the restriction for UE5 Manny (~89 bones + nests/cloaks) and complex creatures; the final three-layer architecture (`BoneRole` + `glTF 2.0 skins` + UE/MPFB 65 as the QQ default humanoid) and face 2 approach (`ARKit 52 + correctives + wrinkle maps`) are recorded in [ standalone engine report](../2026-11-30-standalone-rpg-engine/README.md#7-decisions-taken-2026-11-30-updated-2026-12-01).
- **P30 and navigating bones by name doesn't read.**
  - Their observations depend on the height of the root, on the scalp bone (eye of navigation: head plus hips for the axis of the face), on names and timings of animations.
  -  Gothic 's logical skeleton doesn't move them; transition to a new one will move, check is mandatory.
- **Your animations**  Kimodo is born on the skeleton of SOMA (30/77 joints).  `scripts/content/anim/retarget_soma.py` then transfers them to `BIP01`, and `content_pack.py` records MAN under the 34 of the node. On the modern skeleton, this transfer will be easier SOMA nearer-humanoid Unrealthan Biped Gothic.
- **Our body is already on the right rig.** His rig — MPFB `game_engine`; the weights are then reduced to 24 nodes Gothic, and the fingers are in one `FINGER0`. On the new skeleton, this loss disappears.

## Comparison of candidates (2026-11-09)

The reason is the user’s question: what other options are there and what is more profitable for our engine.  MPFB was previously selected without a table. In [figure-study](../../content/2026-11-hero-body/anatomy.md), paid generators and MetaHuman are dropped in one line, above only the name standards are compared. The choice consists of three solutions: skeleton, body source, animation method.

### Skeleton

| Variant | Bones | What gives | What's in the way |
|---|---|---|---|
| **MPFB `game_engine` + twisting ()** | 65 |  Unreal, CC0, and the body, MakeClothes clothing and head | 3 vertebrae 1 neck (UE5 — 5 and 2) |
| Mannequin UE5 | ~90 | standard: 2 twist bones per segment, metacarpal bones | down-to-the-line 96 bone; the Manikin and the Manikin's Interface - Only in Unreal; topology can be taken, but the transfer of chains and so transfers between the spines of different lengths |
| SOMA (NVIDIA,  Kimodo skeleton and MotionBricks) | 77 (30 generationally) | the skeleton of our generators: turns without transfer | Kimodo trained on one proportion of the body, the length to carry anyway; there are no clothes or facial expressions for playing |
| Mixamo | 64 (`mixamo_unity` in MPFB) | library | sources cannot be accessed in an open repository |
| SMPL-X | 55 | it's got almost all the sets and motion models from science | non-commercial research only |
| Unity Humanoid, VRM | — | not a skeleton, but a "table role to bone" | — |

The last line is the industry’s main answer: the engine asks for "hand," "hip," "head," not the name of the bone. We have a 4 plan step, and it makes the skeleton selection reversible.

### Body

| Variant | License | What gives | What's in the way |
|---|---|---|---|
| **MPFB 2 (ours)** | assets CC0, code GPLv3 | 1258  MakeClothes, 15 forms of mouth Meta, 22 Microsoft and 54 form of facial expressions ARKit, eyes and eyelashes, five ready skeletons | body shape - MakeHuman statistics, not scans |
| SOMA-X (NVIDIA) | Apache 2.0, "ready for commercial use" | shapes from scans (128 component)  18 056 / 4 505 / 612 vertices 77 joints – the skeleton of Kimodo, takes the form of SMPL-X and Anny | model for machine learning: clothes and facial expressions in the description; grid, sweep and face unchecked |
| Anny (NAVER, 2025) |  Apache 2.0, CC0 Assets from MPFB 2 | the same MPFB bodies, but differentiable: fitting the shape to the standard | not a replacement for MPFB, but a tool next to it |
| MetaHuman |  2025 years and beyond Unreal under license Epic | standard |  713 bones at our 96 limit are required RigLogic; source not in an open repository |
| Character Creator, Daz, Human Generator | paid, for games - license for Asset | realistic-minded | not for public repository |
| Quaternius Universal Base Characters | CC0 | 6  ~13 thousand triangles, modular clothing on one skeleton | cartoonish; pattern of outfit design, not base |
| Human Base Meshes (Blender Studio) | CC0 | numerical | shapeless and skeletonless |

### Animation techniques

- **Clips, layers, mixing, grid poses** — we have Gothic and we have it.
- **Making the step fit for speed and direction** (warping  UE5): less foot slides with fewer clips.
- **Motion matching:** each frame engine looks for a large capture base piece, best continuing the pose; replaces state machines and mixing spaces ([Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine)). You need hundreds of clips - they can give Kimodo.
- **Learned motion matching:** same database compressed into small networks ([Holden etc., 2020](https://www.theorangeduck.com/media/uploads/other_stuff/Learned_Motion_Matching.pdf)). The rule is "small networks within the engine" P30.
- **Amendments to pose forms:** shapes or bone assistants that are switched on from the angle of the joint. So repair shoulders and elbows in linear skinning - our armpit fold section (Upside "the body" below).
- **Body physics:** rugdoll and active rugdoll. Rugdoll on Jolt we have.

### Conclusion

1. **Body and clothing — MPFB.** SOMA-X, maybe more specifically in body shape, but the transition would cost her head, clothes and all the work in Blender, and she doesn't have a game kit.
2. **Skeleton is a humanoid in the names Unreal on `game_engine`.** SOMA it would save you the shifting of turns for Kimodo clips, but not the length transfer: all Kimodo data is on one body proportion ([skeletons Kimodo](https://research.nvidia.com/labs/sil/projects/kimodo/docs/key_concepts/skeleton.html)), and the hero has his own personal character. Sliding feet in battle samples gave a transfer to Biped without IK feet, where the hip and shin stand in a different relationship ([analysis](../../Kimodo%20связки%20моделей%20и%20приёмы.md#sliding-feet-most-likely-adds-our-retarget)). kimodo-practical transfers Kimodo to its game rig with IK stop and gets 0,003–0,03 m/s. The transfer is done once during assembly, and between two human skeletons it is easier than the current transfer in the body Biped (`retarget_soma.py`).
3. **More profitable than any choice of skeleton:**
   - role layer (step 4);
   - shape corrections for shoulder position;
   - motion matching base Kimodo.

   For the last two, separate studies under the "rule first study".

Unchecked: grid, sweep and face SOMA-X; does the Quaternius UBC skeleton match the skeleton UAL; complete list of UE5 (~90  Reallusion).

Sources: [Kimodo-SOMA](https://huggingface.co/nvidia/Kimodo-SOMA-SEED-v1.1), [skeletons Kimodo](https://research.nvidia.com/labs/sil/projects/kimodo/docs/key_concepts/skeleton.html), [Kimodo-SMPLX — license R&D](https://huggingface.co/nvidia/Kimodo-SMPLX-RP-v1), [SOMA-X](https://nvlabs.github.io/SOMA-X/stable/model_card.html), [Anny](https://pypi.org/project/anny/) and [article](https://arxiv.org/abs/2511.03589), [skeletal UE5  Reallusion](https://manual.reallusion.com/Metahuman-Interoperability/Content/MetaHuman-Interoperability/17-Metahuman-Interoperability/Skeleton-between-CC-and-UE-Characters.htm), [twisting UE5](https://www.reallusion.com/FeedBackTracker/Issue/Inconsistent-twist-bone-hierarchy-in-Unreal-Engine-skeletons), [Quaternius UBC](https://quaternius.itch.io/universal-base-characters), [Quaternius UAL 2](https://quaternius.com/packs/universalanimationlibrary2.html), [MetaHuman outside Unreal](https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/), [form MPFB](https://static.makehumancommunity.org/mpfb/releases/release_2015.html), [person MetaHuman](https://dev.epicgames.com/documentation/en-us/metahuman/platform-support-and-lod-specifications-for-metahumans). Skeletons and number of MPFB forms - by delivery (`data/rigs/standard/rig.*.json`, `data/targets`).

## Transition options

**1. Render-skeleton. I recommend the first step.**

The logic remains entirely on `HUMANS.MDH`: MAN, MDS events, nests, IK, hit zones, regdoll, P30 and navigation. Our meds are sitting on a new skeleton. Each frame of the engine calculates his pose from the pose Gothic:
- turns are carried over the difference of the binding postures;
- the length of the bones - their own, human;
- pelvic height scales;
- the foot puts IK on a new skeleton;
-  Gothic hand with one `FINGER0` folds into three phalanxes of each finger;
- the swelling of the shoulder and forearm;
- the weapon is attached to the nest on the brush of the new skeleton so that the sword is in the visible hand.

Cost:
- Transfer - about 53 turns per visible NPC to frame.
- The visible hand and the logical are separated by centimeters. For hits it is imperceptible, for two-handed grip and stairs later you will need a IK brush.

**2. Complete transition at once.** All right MAN transferred to a new skeleton when importing the base, on the player's machine: these are derivatives of the original, they do not go into the assembly. All systems are translated from Gothic names at the same time. It's a big job:
- rugdoll and substrate hit zones;
- overlay;
- events FX;
- test;
- retest P30 and navigation.

Risk, everything breaks down at once.

**3. Stay on Gothic.** Body on the human knee through bone length swapping ([variant A in figure study](../../content/2026-11-hero-body/anatomy.md#approach)). Cheaper, but the rig remains poor: one finger, no twisted bones. Clothing and animations continue to be translated into Biped.

## Plan (for optional 1 → 2)

| step | what | ready when |
|---|---|---|
| 0 | User Decision: The Path and Standard of the Skeletal | pick-up |
| 1 | Render skeleton in the engine for one visual (hero): its own record of the skeleton and skin in the content, the Gothic match table → a new skeleton with alignment of the binding postures, corner transfer, IK stops, fingers, nests | hero walks, runs, beats, sits down, climbs stairs; the foot slip in the test environment is not worse than the current; clipboard |
| 2 | Body anew: only macros MPFB, human proportions, no fit to fit Gothic; weight of the MPFB Riga as is |  Blender views and clip accepted |
| 3 | Clothing - on a new skeleton (clothing plan, slots) | first-piece |
| 4 | Bone request by role (match layer for each skeleton: role → bone) in engine systems: IK, look, sight, bow, quiver, tilt, flinch, hit zones, regdoll, nest | the systems work on both skeletons, the tests are green |
| 5 | The animations are right on the new skeleton: Kimodo SOMA → humanoid, CC0 Quaternius as a trial set;  Gothic animations are transferred when importing the base | motion hero MAN Gothic |
| 6 | New skeleton becomes logical for humans; retest P30 and navigation | people without `HUMANS.MDH` (3 stage of their game) |

 5 step sample outside the game (2026-11-11, Kimodo run on a new body through the Gothic skeleton and directly, numbers and roller) [walk-note](../../content/2026-11-hero-locomotion/README.md#kimodo-test-to-get-new-skeleton).

 1–2 steps give the user what they asked for: a harmonious body with a human knee. The work is an animation module and render, my.  4–6 steps – long tail, according to systems.

##  1 step: pilot in Blender and engine specification

User decision (2026-11-08): **first render-skeleton**.

### Pilot

 [`retarget_pilot.py`](../../../scripts/content/hero_body/retarget_pilot.py) script: MPFB person (only macros, addition "B") on his `game_engine` rig plays Gothic clips - step, run, hit one-handed, joy. Algorithm:

1. **Leveling posture.**
   - MPFB stands in A-position, Gothic hands down.
   - Each arm and leg bone is once rotated in the direction of its Gothic bone in the binding position.
   - The spine, neck and head do not align: both binding postures are straight, and the Gothic nodes go down the back with a bend. They were sliding their heads down (pilot 3).
2. **Turn.** Each bone takes the world rotation of its Gothic node relative to the binding posture: `R = dR · A · R_rest`.
3. **Lengths and pelvis.** The length of their bones. Pelvis moves with Gothic pelvis, shift scaled by pelvic height.
4. **Feet - IK on two bones per ankle Gothic.** The ankle lies on the 5 cm below and on the 9 cm ahead of the foot knot. Knee bends to knee Gothic. The feet hold the contacts of the clip, and the knee stands humanly.
5. **Fingers.** The `FINGER0` fold is spread out over three phalanxes (1,0 / 0,9 / 0,7), the thumb goes with the brush.

Testing – the skeleton of Gothic red lines through the translucent body. Hands, legs and feet go on it, the knee is lower, the slope in the "joy" is in the clip itself.  IK-free brushes: MPFB hand is a few centimeters shorter, as seen on the extended impact.

### Engine, step 1

Where to embed (code review):

- **Palettes.** Each `MeshObjects::Mesh` has its own matrix palette (`meshobjects.cpp:257-262`, by the largest size `boneId`). Shader takes it via `animPtr`, no GPU editing needed.
- **Precedent.** There's already a render-only pose — `MdlVisual::renderedPose` (`setPhysicalPose`, `mdlvisual.cpp:182-227`).
- **Transfer step.** New `MdlVisual::retargetBodyPalette()` reads the final matrices of Gothic: `renderedPose`, and without it `skInst->transform()`. It's after IK, tilt, sight, look, flinch and rugdoll. Writes the body palette.
  - One `pushBodyPose()` replaces `view.setPose(...)` calls in `mdlvisual.cpp` (line 224, 233, 382, 489, 1133, 1274, 1324, 1355, 1546, 1571, 1607).
- **Tieting a mesh to your skeleton.** His own skeletal record in content (MDH on 53 bones plus nests) and MDM tied to him by indexes. The link "this mess on this skeleton" is needed new: table in content and `Mesh::setSkeleton(&свой)` in `implSetBody`.
- **Head and objects.** Head GothicObjects and nests remain on the nodes Gothic via `renderedBone()`. To have the sword in the visible hand, the nests of the hands are counted from the hand of the render skeleton.
- **Only Gothic.** The hit zones, `shapeOfSkin` and `minSkinnedVertex` remain on the skeleton of Gothic, their interference in them does not go. For a lying body, height can be taken on the skeleton Gothic.
- **Transfer data** — JSON near-record:
  - bone-matching Gothic;
  - alignment `A`;
  - ankle-point;
  - finger-point;
  - nest.

  They are considered by the script in the binding poses, as in the pilot, so that the engine did not have magic numbers.

Ready when:
- hero in a game with a body on his skeleton walks, runs, beats, sits down and climbs the stairs;
- the foot slip in the test environment is not worse than the current;
- video "Original | Ours" accepted by the user.

### Format and behaviour (step 1)

**Data in its content.**
- `models/HUM_RIG_MPFB.MDH` — recording of hierarchy in base format (`kind: hierarchy`): 53 of the MPFB `game_engine` Riga bone in the anchor position, in the same model space as `HUMANS.MDH`.
- `models/HUM_BODY_NAKED0.MDM` — body tied to this skeleton by indexes.
- `models/render-rigs.json` — transfer-table:

```json
{
 "format": "gothic-render-rigs", "version": 1,
 "rigs": {
  "HUM_RIG_MPFB": {
   "skeleton": "HUM_RIG_MPFB.MDH",
   "source": "HUMANS.MDH",
   "bones": [
    {"name": "pelvis", "source": "BIP01 PELVIS", "align": [1, 0, 0, 0]},
    {"name": "Root"},
    {"name": "upperarm_l", "source": "BIP01 L UPPERARM", "align": [0.92, 0.0, 0.38, 0.0]}
   ],
   "root": {"bone": "pelvis", "source": "BIP01 PELVIS", "knees": true},
   "legs": [{"thigh": "thigh_l", "calf": "calf_l", "foot": "foot_l", "ball": "ball_l",
             "source_foot": "BIP01 L FOOT", "source_knee": "BIP01 L CALF", "ankle": [0.0, -5.0, 9.0], "soft": 0.5}],
   "fingers": [{"source_hand": "BIP01 L HAND", "source_finger": "BIP01 L FINGER0",
                "chains": [["index_01_l", "index_02_l", "index_03_l"]], "shares": [1.0, 0.9, 0.7]}],
   "twists": [{"bone": "lowerarm_twist_01_l", "of": "hand_l", "against": "lowerarm_l", "axis": "hand_l", "share": 1.0}],
   "shoulders": [{"clavicle": "clavicle_l", "arm": "upperarm_l", "elbow": "lowerarm_l", "chest": "spine_03",
                  "share": 0.33, "from": 45, "max": 30}],
   "arms": [{"upper": "upperarm_r", "lower": "lowerarm_r", "hand": "hand_r", "source_hand": "BIP01 R HAND", "soft": 1.0},
            {"upper": "upperarm_l", "lower": "lowerarm_l", "hand": "hand_l", "source_hand": "BIP01 L HAND", "soft": 1.0,
             "holds": "hand_r"}],
   "sockets": {"BIP01 HEAD": {"bone": "head", "offset": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]}}
  }
 },
 "meshes": {"HUM_BODY_NAKED0.MDM": "HUM_RIG_MPFB"}
}
```

Explanations to the fields:
- **`bones`** — all the bones of the skeleton in his order.
  - The bone with `source` takes the world turn of `R = dR(source) · align · R_bind`, where `dR = R_source(t) · R_source_bind^T`.
  - Bone without `source` follows parent as in a binding posture.
  - `align` — quaternion (w, x, y, z), a conventional column-vector convention in the source model space.
  - `mpfb_write.py` puts `align` so that the bone in the Gothic binding position lies along the Gothic bone: spine, arms, legs. The clavicles are an exception to 2026-11-12: they have a `align` unit, and in the Gothic binding position, the MPFB collarbone lies as modeled.  Gothic ’s shoulder joint rests on 10° ahead of the collarbone root, and MPFB ’s on 2° behind. A copy of the direction brought our shoulders to the chest in each pose (["Shoulders from rest to rest"](../../content/2026-11-hero-locomotion/README.md#shoulders-from-rest-to-rest)). The old rule brings back `CLAVICLES=gothic`.
- **`root`** — root bone position: source pelvic matrix × point of our pelvis in source pelvic frame when binding.
  - `lift` (0…0,5) lifts the pelvis to this fraction of its height above the lower of the IK foot targets, up the (world Section "Legs").
  - `knees` (instead of `lift`) – knees bend like Gothic at any length of the clip’s legs (Audit "section"). The pelvis rises to a height where the legs that hold the body reach the feet with our lengths and the angle of the knee Gothic. The foot on the ground holds the ball on the Gothic ball and for the rest turns around it: the heel up or back to the flat foot Gothic. The foot in the air takes turns Gothic as is.
- **`legs`** — IK two bones per `ankle` point in the frame of the source foot node (see para). The knee bends to the "front" of the thigh: in front of the model (+z) the binding posture, rotated with the hip. To the knee knot of the source - only if this one lies along the leg in front. `soft` (cm) is a soft IK: last `soft` cm reach given by 1 − e^−x, leg doesn't straighten. The bone axis is the direction to the daughter bone in the binding position, the engine considers it itself.
- **`fingers`** — the bend of the source finger relative to the hand is decomposed by the `shares` lobes along the phalanges, a turn around one world axis.
- **`twists`** — twisting bones: sheet without `source` under the parent B. The bone follows B and rotates around the B axis (direction B → `axis` in the binding position) at `share` × twisting of the bone `of` relative to `against` from the binding posture (swing-twist around this axis). `share` from −2 to 2. They are considered the last after the whole posture.
- **`shoulders`** — clavicle lift with hand (scapula-shoulder rhythm): when the arm rises from the "bottom" of the chest above `from` degrees, the collarbone is turned to the hand at `share` × excess, no more than `max` and no further than the arm itself.  `arm` must have `source`, `chest` must be the ancestor of the collarbone.
- **`arms`** — IK the two hands are on the side of the hand, and the elbow is on the side where it is bent Gothic. Where the wrist goes, the game decides (`RenderRig::Hands`, state NPC, smoothed over 0,15 s a scalp):
  - `hold` — two-handed weapons, bows, crossbows or magic: a hand with a `holds` holds onto that hand as if it were a hand Gothic;
  - `world` — NPC mob (bench, anvil, cauldron, staircase): wrists on Gothic wrists, arms of different length;
  - both 0 - The hand takes turns Gothiclike the rest of the bones.
- **`sockets`** — attachments to these source nodes (head, arm nest) take `M_bone(t) · offset`, not the node matrix.
  - The head of Gothic sits on our neck, the sword in the visible hand.
  - `offset` counts the script of unloading, for the head - on the ring of the neck.
- **`meshes`** — what bodies are tied to the rig.

**Behavior.**
- When the body of the `meshes` visual is placed on the `source` skeleton, the mesh receives the Riga skeleton (`Mesh::setSkeleton`) and its palette.
- Whenever the posture goes into the meddling, it is considered a transfer `renderedPose`If it's not, it's from `Pose::transform()`.
- Impact zones, IK, physics, AI, P30 and navigation remain on the source skeleton.
- The switch is the `--no-render-rig` flag: the body is not shown in the riga. By default, enabled.
- Verification:
  - CPU-synthetic skeleton test: identical rig repeats source, IK pulls target with pole, finger lobes, nest;
  -  `hero-body-naked.bench` booth with riga content.

### Insert into `MdlVisual` (1 step, done 2026-11-08)

- **Tethering.** `MdlVisual::bindBodyRig` when changing body, armor or skeleton, the visual looks for body rig named mesh (`Resources::renderRigOfMesh`). Rig is taken if the visual is on its `source` (`RenderRig::fits`), and the palette of riga is enough to mix. Then the mesh gets the skeleton of the riga (`Mesh::setSkeleton`). Otherwise, the body remains on the skeleton of the visual, in the magazine one line `render rig <имя>: body ...` per pair "body, skeleton".
- **Position.** `MdlVisual::pushBodyPose` — the only way to posture. It is caused by body change (`implSetBody`, mobsy body), `setObjMatrix`, physical layer (`setPhysicalPose`, `clearPhysicalPose`), animation, tilt, IK stop, sight, look and flinch. Palitru thinks `RenderRig::solve` from `renderedPose`And without her, from `Pose::transform()`. If the Gothic matrices are not enough, the ribga binding posture is drawn.
- **Nests.** `MdlVisual::attachMatrix` gives an attachment on the node Gothic a nest of the `M_bone(t)·offset` rig if the node is in `sockets`, otherwise the node matrix. Through it go the head, sword, bow, shield, ammunition, subject of state, objects in slots, parts of armor and torch. Arrows in the body, quivers and effects remain on the nodes Gothic.
- **Skin.** `minSkinnedVertex` and skin sampling test bench (`destructionSkinSample`) take the palette of riga (`MdlVisual::skinPalette`, `skinSkeleton`). The quiver points are considered according to the rigu, solved from the Gothic matrices, and belong to the Gothic node of its bone. Fitting the hit zones puts the rig in the binding position of Gothic (`solve` from `Skeleton::tr`) and transfers points riga bones in a frame of her Gothic (`RenderRig::sourceOf`: `source` bone, otherwise the nearest ancestor, otherwise the root).
- **Downloading.** `Resources::indexRenderRigs` reads a table after `models.json` of your content (the skeleton of the riga is its record) and immediately builds the riga: `render rig <имя>: <N> bones, <M> meshes`. With `--no-render-rig`, no rigs are built, only the names of `meshes` bodies are taken from the table, their content records are removed, and the bodies are loaded from the database (`render rig: off`). The bodies of the broken rig are also filmed.
- **Particles from the skin.** Effects that give rise to particles on the skin of the body (burning, spells: emitter by the mesh), get together with the meddling palette of the riga (`Effect::setMesh(mesh, skin)` → `PfxEmitter` → `PfxEmitterMesh::randCoord`). Bone index checked by palette size. When changing the rig, the effects get a new mesh and palette. Without a rig, particles take bones from `Pose` as before.
- **Verification.** `gothic-render-rig-test` ( `sourceOf`), `hero-body-naked.bench` booth with and without `hero-body-rig-1` content.

### Fist (content, 2026-11-09)

The first inline test bench showed the palms open and the sword hung in the open hand. The reason is different binding positions: the Gothic brush is modeled clenched into a fist, and `FINGER0` in conventional animations almost does not rotate relative to the brush. Therefore, the proportions of `fingers` from the `FINGER0` fold leave the fingers of the rig as they were in the MPFB binding, that is, disclosed.

Fist is set by alignment, the engine does not change:
- `mpfb_export.py` puts the fingers of the rig in a power grip with a place under the handle. The angles of the pointer, middle, nameless and little finger are: 55/75/40, 62/80/45, 68/82/45 and 72/85/45° on the X axis of the bone. The thumb is on top of the fingers 25° by X and 30° by Z by the first phalanx 30° and 40° are the rest of the. World phalanx turns are written in `rig.json` (field `fist`).
- `mpfb_write.py` gives each `source` = `FINGER0` phalanx its hand (the thumb is the hand) and `align = A_hand · R_fist · R_bind^T`. The `fingers` block is removed from the table: with the palm open, Gothic rotates the entire block of fingers from `FINGER0`, and our compressed fingers rotate the same way.

### Feet (2026-11-09)

The user saw in the clips of knees coughing on the run, and the movement in general called "blanket". The analysis was on the offline test bench: `scripts/content/hero_body/rig_solve.py` repeats `RenderRig::solve` on numpy and prints a table on clips. `rig_preview.py`  Blender puts a naked body Gothic (`HUM_BODY_NAKED0`, linear skin) and our body in the rig in any clip Gothic. The clip test benchs still, side view, front or back view.

**Two mistakes in the legs.**
1. **Knees inside.** The IK pole was taken from the knee point Gothic. When the Gothic leg is straight, this point lies on the hip-ankle line, and the side of the fold becomes random. Our leg is still bent, see error 2, and bent sideways, usually inward: on the run from the back to 14 cm, legs letter X.
2. **Forever bent knees.**  Gothic animations are made under the legs of a different length than that of the `HUMANS.MDH` skeleton in the binding posture: the 40,9 thigh and shin to the node of the foot 44,9 cm vs. 39,3 and 49,1. Feet in animations on 2,6 cm shorter, the rest of the bones match. Our rig is fitted to the tying posture. The pelvis is at the height of the pelvis Gothic, so our legs are too long, and IK extinguishes it with a knee bend:

| clip | knee stronger than Gothic: average/max |
|---|---|
| pillar | +27° / 27° |
| walk | +15° / 30° |
| run | +10° / 37° |
| blow-up | +17° / 39° |

Here "it is" stronger against the own rotations of the Gothic joints on our bones, that is, against the FK.

**Correction (engine and table).**
- **Knee to the front of the thigh.** Before the model, the binding posture is rotated along with the hip, so the direction is determined on the straight leg. The indentation of the MPFB knee in the tether is not good: the legs of the MPFB stand apart, and the knee is deflected by 11° inward from their line, so the knees again reduce the knees.
- **`lift` 0,038.** The pelvis rises at 3,8% of its height above the lower leg target: in the stand on 3,4 cm. Sitting on the ground, lying down and in the water there is almost no rise: the pelvis is not higher than the ankles. The stairs are no longer than the length of the leg × 0,038. The height of the earth engine for this does not know: the poses come in world coordinates.
- **`soft` 0,5 cm** — soft IK at full leg length.

The result on the table `rig_solve.py` (option `v2` vs. variant `engine`):

| clip | knee against FK, was | knee against FK, became | knees in, Max., cm | football on the ground, cm |
|---|---|---|---|---|
| pillar | +27,1° | +2,5° | 8,5 → 0 | −0,2…−0,1 |
| run | +10,0° | 0,0° | 14,3 → 1,0 | −0,5…+1,8 |
| walk | +14,7° | +0,2° | 9,3 → 0 | −0,6…+2,2 |
| sneak | +5,4° | 0,0° | 1,4 → 0 | −2,6…+2,0 |
| "joy" | +16,8° | +0,7° | 7,6 → 0,3 | −0,5…+1,5 |
| blow-up | +16,6° | +6,1° | 9,3 → 6,1 | −1,4…+0,3 |

The feet on the ground are no worse than before: slipping to 0,6 cm per frame on the run.

**What's left in my legs.** In some shots, the knee diverges from Gothic to 20–27°: on the sock break and in the drop. The reason is the foot knot Gothic. He stands at 5 cm above and 9 cm behind his real ankle, and the Gothic foot turns around him. Therefore, when turning the foot, our ankle, which travels with the foot Gothic, then approaches the knee, then moves away from it, on 44,6…52,1 cm. Options – target on the tibia Gothic with the turn of the foot to the ball (`shin` in `rig_solve.py`: the knee is smoother, but the foot slides to 2–3 cm per frame) or their mixture. Deferred to video from the game.

### Upper body (2026-11-09)

The user chose to bring the top of the body to the outfit.

**Measurements on clips Gothic** (`rig_solve.twist_of` on our bones):

| twist | maximum | where |
|---|---|---|
| forearm | up to 120° | punches, laundry |
| — bow-stall | 117° | all the time |
| shoulder | up to 134° | slamming, "joy," swimming |
| hip-to-pelvis | up to 61° | double-handed |

 `game_engine` Riga has no twisting bones. With linear skinning, this turn squeezes the skin between the two bones, the wrist becomes a thin neck. Lifting the arm above 90° Gothic almost does not divide with the collarbone: the shoulder falls, under the armpit of the hole.

**How other projects do it.**
- Unity Humanoid by default, divides the twisting of the shoulder and forearm in half between the joints (`upperArmTwist`, `lowerArmTwist`, 0,5).
- The UE5 dummy has two twist bones per segment. The weight of the skin is laid down along the length of the bone: the wrist has a twisting bone, the elbow has the forearm itself.
- Corrective shapes and double-quternion twisting do not cure.
- The clavicle of a person rises with his hand after the first 30°, the average 2:1 (Inman 1944, Braman 2009: 2,3:1 when lifted).

**Done.**
- Twelve twist bones (`rig_parts.py`):
  - shoulder: shoulder twisting removed entirely (`share` −1), half in the middle;
  - forearm: in the middle half of the twisting of the hand, at the wrist - all;
  - hip: like a shoulder.
- A parent's skin weight is divided linearly along the length of the bone between him and his torsional bones (`twist_bones.py`, in `mpfb_export.py` before reading the scales). Rig became 65 bones.
- Rhythm of the shoulder: `share` 0,33 from 45°, no more 30°.
- On the offline test bench, the wrist in the blows is no longer clamped, the shoulder of the raised hand is rounder, the collarbone rises with the hand. In the game (test bench on Mac, `hero-body-rig-2`) rig loaded with 65 bones, no artifacts of skin.

**Remaining work.**
- **Armpillar fold through the chest** with the hand raised forward. This is the limit of linear skinning with weights MPFB. Treated with corrective forms or bone assistants (delta, breast), this is a separate job.
- **Slouching** " Gothic has a joy and a stand for battle: the pelvis and chest are inclined in the same way.
- **Head.** Its orientation in the game coincides with the head knot Gothic: the head nest repeats the turn of the knot. Neck tilt forward on 8–9° - MPFB neck geometry, not rig error.

### Audit (2026-11-09)

The user decided to bring the skeleton and animations to the modern level before textures and clothing. Audit passed 59 clips Gothic on the new Riga: sit, lie down, stairs, jumping, swimming, bow, two-handed, magic, work at mobs, falls, gestures. Tools: `rig_audit.py` (measurements from clips), `rig_preview.py` with `FRAMES` (framework sheets), test bench in the game `hero-rig-audit.bench` (the team of the `hero-mob <схема>` test bench puts the hero behind the nearest mob).

**What did they find.**
- **Slouching from the rig.** Spine and neck MPFB on its natural curve: the top of the back on 17° neck-to-neck 8,5° forwards stronger than Gothic. Every slope of Gothic lies on top, so sitting, in "joy" and in the stand to battle, the hero is hunched stronger than the body Gothic.
- **Knees straighten in tilts.** The boiler, when retrieved from the ground, when washing the knee was on 18–27° straighter Gothic. Lengths of legs in Gothic clips are different: 44,9 or 49,1 cm. The pelvis lift from the "legs" is selected for one length.
- **Brush past objects.** The body is 7 cm longer, the shoulders are wider at 4 cm, the arms on 2 cm shorter. The brush left Gothic on 15–17 cm on the stairs, 19 on the anvil, 18 at the alchemist's table. Left hand slipped from the handle of the two-hander on 11–12 cm.

**Done.**
- **posture:** `mpfb_write.py` aligns `spine_01…03` and `neck_01` in the Gothic "direction • Joint in" the binding position: 7,7°, 10,8°, 17,2° and 8,5°. The head does not change: where the face looks, decides Gothic. User took the posture on the sheet "Gothic | now | offer".
- **Knees (`root.knees`):**
  - pelvic height is selected so that the support leg reaches the foot with the angle of the knee Gothic;
  - the foot on the ground holds the ball on the Gothic ball and turns around it: the heel up to 50° over the rise of Gothic or down to the flat foot;
  - each foot on the ground gives a band of permissible heights of the pelvis, the pelvis takes the preferred height inside their intersection;
  - the foot that does not hold the body (lying, sitting on the ground), the height of the pelvis does not change, its foot stands in the place of the foot Gothic;
  - the foot in the air takes turns Gothic as is.
- **Hands (`arms`):** play-state. With a two-hand gun, the left hand holds the right hand as Gothic, the mob has both hands on the Gothic hands, the rest of the time turns Gothic.

**Measurements** (`rig_audit.py`, 59 the video was v2 "Nog" and it became):

| what | was | became |
|---|---|---|
| knee vs. Gothic twists, median on the worst frame of the clip | 8,9° | 2,9° |
| the scene where the knee is more than 15° | 21 | 5 |
| boiler / picking from the ground / washing, knee, worst frame | 25° / 27° / 18° | 0,3° / 0° / 0° |
| brush from Gothic, median of clips | 12,8 cm | 9,4 cm without IK hands; mob has 0 if the arm reaches out |
| left hand on right vs. Gothic, two-handed | 12,2 cm | 0 with `hold` |

**Remaining work.**
- Knee diverges from Gothic more than 15° in five clips:
  - bow `T_GREETNOV`, 25°;
  - death `T_DEAD`, 22°;
  - "dead on his back" `S_DEADB`, 17°;
  - dance, 22°;
  - sneaking, 19°: hind leg in drop, sock in five.
- The foot slides more 1 cm per frame in four clips:
  - (swimming);
  - sneak, 2,1 cm;
  - lift off the ground, 1,9 cm;
  - dance.
- There are no mob staircases in the city: the stairs are checked only offline. There, the brushes are on Gothic brushes, that is, on the crossbars.
- The fold from the armpit through the chest on the new posture became noticeably weaker: the chest no longer folds forward, the transverse line in the 1H stroke has gone. The weak line at the armpit at the front hand remained. Helper bones – if you can see her in clothes.

**In-game verification** ( `hero-rig-audit.bench` booth on Mac, one build, `hero-body-rig-2` content vs `hero-body-rig-3`):
- removed walking, sneaking, "joy", rebound from the ground, 1H and 2H strikes, anvil;
- rig loads with 65 bones, no errors in the journal;
- A chair, a cauldron by the harbor and an alchemist's table in a poor quarter, the hero takes, but in crampedness the camera test benchs against the walls;
-  `BENCH` benches are occupied by citizens at noon, `clear` does not release them.

### Heel (2026-11-10)

User on the video of walking from the game: knees twitch. Analysis - on offline copies of the solver by HR (`rig_solve.py`), the result is a variant of `v5`, in the engine — `root.heel`.

**What we found in the solver.**
- **Another foot length.** From ankle to ball foot we have 14 cm on the ground, Gothic from knot of foot to toe 22. The ball was on the ball GothicSo our ankle was on 9 front-knot Gothic.
- **The foot is tipped over through another point.** The back leg is an inverted pendulum over the ankle. Our pendulum stood at 9 cm in front, and the height of the pelvis, at which the knee remains like that of Gothic, grew throughout the reference period: +1,5 cm at the leg setting, +8 cm before the breakaway. Then the weight passed to the front leg, and the pelvis fell: 5,8 cm in three frames (0,1 s), in one frame - 3,6 cm. The clip pelvis at this time falls smoothly, no faster than 1,2 cm per frame. The whole body is hanging on the pelvis, so it shuddered whole.
- **Knee at a straight leg.** 1 pelvic height is the 17° of the knee fold when the leg is almost straight. Every discrepancy of the legs about the height of the pelvis, the solver extinguished the knee.
- **In flight, the climb was dropped.** No foot on the ground - the pelvic lift went to zero, on landing returned in one frame (run: 0,7 → 4,7 cm).
- **Knee back.** Foot in the air takes turns Gothic as is. If the `BIP01` chain is straighter than the binding posture – and in Kimodo clips it reached a straight line ([knee-back](../../content/2026-11-hero-locomotion/README.md#knee-back-and-heel-support)), our knee would bend backwards on 10°, and on the ground the solver would bend it forward: a click on each production.

**What is done (`root.heel`, included with the `knees`).**
- **Heel on the heel.** The foot, which stands on the foot, puts the ankle above the ankle Gothic: the point of support is a Gothic ball, shifted back by a stop difference. While the heel is raised, the shift goes along the ground: the foot rolls through its ball and the ball stands still. While the toe is raised, the shift goes along the foot: the foot turns around the ankle Gothic.
- **The foot is turning.**  Gothic ankle lifts long foot; ours is shorter and for the same lift turns stronger. At heel above 25–45°, the foot is torn off the ground earlier than the foot Gothic.
- **On the ground, at the bottom of the foot.** Previously, only the ball was looked at, and the foot on the heel with the toe raised was considered in the air.
- **The knee is not straighter than that Gothic.** If the pelvis is higher than the leg needs, the foot does not reach the ground, and the knee remains. The arched knee Gothic our repeats forward.
- **Memory between frames (`RenderRig::Gait`).** The pelvis rises to the target beyond 0,08 s, stays in flight while the leg looks down, and goes to zero lying down. It is not lower than a support leg with a flat foot is needed. `MdlVisual` memory-keeping; several calculations of the pose in one frame take one step.
- **Who's on the back.** The foot looks down, the thigh and the lower leg - too. The hips are lying on the bench, the pelvis holds the bench: such a leg remains the ball on the ball, as it was. The share changes for 0,3 with and only until the foot is near the ground: the lunge does not drag the foot, the leg after the mach lands the same.
- Previous mode – `"heel": false` in `root` of the rig table.

**Measurements** (`rig_solve.py`, it was `v4`  `v5`; snatch - the second difference in pelvic height between frames):

| clip | pelvic lift per cycle, cm | pelvic jerk, see at (the clip) | knee-back Gothic |
|---|---|---|---|
| walk Gothic | 1,1…5,8 → 3,7…4,4 | 1,9 → 1,2 (1,1) | −4…+10° → 0…+11° |
|  Kimodo walking, knee corrected | 1,5…8,1 → 3,5…5,0 | 3,2 → 0,6 (0,6) | −5…+18° → 0…+4° |
| run Gothic | 1,4…7,3 → 4,1…5,6 | 3,4 → 2,9 (4,1) | −2…+8° → 0…+8° |
| run V2 | 0,8…9,2 → 4,7…7,4 | 3,0 → 2,0 (1,6) | −7…+10° → 0° |

Audit on 81 clip Gothic (`rig_audit.py`, `LEGS=v4` against `v5`;  `skid` measurements have been added and `bob`):

| what | was | became |
|---|---|---|
| knee vs. Gothic corners, worst frame: median/clip average | 4,6° / 6,1° | 4,1° / 4,7° |
| the scene where the knee is more than 15° | 10 | 6 |
| jump in the pelvic lift per frame: clips better / worse | — | 20 / 0 |
| pelvis over the pelvis Gothic on a bench, chair, throne | +1,9 cm | +1,9 cm |
| foot rides on the ground while foot Gothic stands: clips worse | — | 9 |

**Remaining work.**
- Foot rides in nine clips, in worst shot: sideways step on 4,3 cm run (Gothic spins foot on toe, our support in 9 cm behind), death 3,4, 2–3,6 dancing, landing on the ground 2,4.
- Tried and rejected: heel on the heel at all feet (pelvis above the bench +9 cm) and heel only in the posture without memory (stop goes in drops to 5,8 cm per frame).
- The solver still does not know the Earth: "on the ground" is next to the lower foot.
- The memory of the ascent at the points where the skin is considered separate from the frame (quivers, hitting zones) is not used: there is a calculation without memory.

### Body by texture number (2026-11-11)

The table of rigs received a section `bodies`: `{"HUM_BODY_NAKED0": {"9": "HUM_BODY_HERO.MDM"}}`. `Npc::bodyVisual` asks `Resources::bodyOfVariant(тело, номер текстуры)` and draws the named model instead of the general body; the model must be in `meshes` and its rig must be collected, otherwise the body remains in common. So the new body with the outfit gets only the hero: his clothes in Gothic 2 - a version of 9 texture of the naked body. Test - `gothic-render-rig-test`, in play — [heroism](../../content/2026-11-clothing/outfit-pilot.md#in-game).

## Acceptance

- **Step 1:** clips original | our step, run, hit, with raised hand, sitting and on the stairs – in the eye of the user; measurement of foot slip and contact in the test environment (`hero-body-naked.bench`, test bench report).
- **Steps 4 and 6:** (`*_contract.cpp`) systems on both skeletons; checking P30 observations and eye navigation.
