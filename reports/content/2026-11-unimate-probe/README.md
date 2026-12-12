#  UniMate test on Gothic (monsters private)

2026-11-09. The user asked if Kimodo and ARDY are suitable for monsters. The answer was "no animal": both models know only human skeletons. Then the user offered to watch UniMate and, having learned about the license, chose a private sample: Yes, privately, I'm not sure "if I'm going to use it.".

## Goal

Find out if the generator "for any skeleton" can move our monsters through the text and how close to native animations Gothic. We can’t take UniMate into the game, so the test only gives you the knowledge: is this approach ready for monsters and is it worth waiting for a similar model with a license for commerce.

## License and what it means

 UniMate code under MIT and weights under CC BY-NC 4.0, that is, for non-commercial use only ([card](https://huggingface.co/Linzhan/UniMate)). The learning data isn't clean either ([repository](https://github.com/Friedrich-M/UniMate)):
- Mixamo — conditionally Adobe;
- Objaverse-XL — each of the objects has its own license, there are non-commercial ones;
- Truebones ZOO — pay-set; some of his animals are said to have been pulled out of commercial games, but the authors have not verified this.

The authors do not guarantee that the generated movement is free from the rights of others. So, like with [HY-Motion](../2026-11-hy-motion-probe/README.md):
- no video or UniMate frame is available in git, in the video, forums and in the game;
- the exit is only in the storage and on Mac;
- we don’t teach anything at the exit and don’t transfer anything from it to our clips;
- in this note, only numbers and words.

## Model (by code)

- Diffusive transformer on 74 million parameters, checkpoint `unimate_uniml3d_f60_v3` (1,2 GB). Text encodes flan-t5-base. Article — SIGGRAPH Asia 2026.
- Trained on 13,8 thousand clips on 7,4 thousand different skeletons: bipeds, quadrupeds, birds, fish, insects, snakes, mechanisms. No retraining under the new skeleton.
- Entrance – Rig in GLB or FBX to 70 joints and phrase like "An object …". Every bone `rig_preprocess` reduces to a common vocabulary of body parts (`Bip01 L Thigh` → `Left Thigh`) and sets a pair of joints, which determines where the beast is looking.
- The output is exactly 60 frames (2 with 30 frames / s): joint positions from the root, turns and root speed. The root path and speed can not be set, there is only the extension of the clip and the substitution of frames.
- The model does not know contact with the ground, rare skeletons, according to the authors, come out frozen or twitched.

## Approach

- **Beasts.** Wolf (35 bones) and scavenger (30 bones) from the game's base.  Gothic skeletons are assembled on the names Biped, so the signatures of the bones made the UniMate rules, without external LLM. I checked them manually and corrected one: `PONYTAIL1` in both - the lower jaw, it is below and ahead of the head and in the attack turns to the lower jaw 50–65°. The forelegs of the wolf in the dictionary remained "hands": the same signed animals on Biped in the training data.
- **Moves.**  8 samples on the go, grain 1, CFG 3,0 by default:
  - wolf: walking, running, throwing with a bite, howling;
  - scavenger: walking, running, slandering, slandering on the ground.
- **Comparison.** Each move is matched by the native Gothic clip of the same beast on the same model: `S_FISTWALKL`, `S_FISTRUNL`, `S_FISTATTACK`, `R_HOWL`, `S_EAT`.
- **Measurements.** Speed along the look, lateral demolition behind 2 s, slipping of the support paw (paw below 3 cm above the floor and slower 0,6 m / s), height of the lower paw above the floor. Meters are obtained from canonical units on one scale per beast - according to the height of the pelvis.

## Acceptance

Decides the user's eye on the roller. On real Gothic models, on the side and slightly on top, there are three clips in each row: the native Gothic clip, the best UniMate sample by one rule and the (typical medium by the same rule). Numbers are just a fence.

## Result (2026-11-09)

Median and spread over 8 samples.

| beast | move | Gothic, m/s | UniMate, m/s | lateral demolition by 2 s, m | slip of the paw, cm/frame (Gothic / UniMate) | lower paw above the floor, p90, cm (Gothic / UniMate) |
|---|---|---|---|---|---|---|
| wolf | walk | 0,94 | 0,72 (0,62–0,98) | 0,12 | — / 0,48 | 3,1 / 5,0 |
| wolf | run | 4,95 | 3,84 (3,23–4,87) | 0,30 | 1,03 / 1,12 | 9,0 / 16,2 |
| wolf | bite-throw | 0,88 | 0,27 (0,00–0,92) | 0,02 | 0,11 / 0,38 | 1,6 / 5,2 |
| wolf | howl | 0 | 0,01 | 0,01 | 0,01 / 0,24 | 0,1 / 1,3 |
| scavenger | walk | 0,70 | 0,61 (0,00–0,79) | 0,05 | 0,12 / 0,80 | 0,3 / 5,2 |
| scavenger | run | 5,51 | 0,05 (0,02–2,03) | 0,03 | — / 1,04 | — / 6,6 |
| scavenger | slander | 1,25 | −0,06 | 0,02 | 0,02 / 0,48 | 0,2 / 2,0 |
| scavenger | ground-blank | 0 | 0,00 | 0,00 | 0,02 / 0,35 | 0,0 / 1,3 |

A dash at Gothic: in the walk of the wolf, the rule of support did not find support frames, and in the run of the scavenger of the paw almost all the time in the air, and the sex on the clip cannot be determined.

- **Wolf** it's better than we expected. Walking is a common animal, slightly slower than in Gothic: 0,6–1,0 m/s vs 0,94. Running is a gallop with a phase of flight, 3,2–4,9 m / s against 5,0 in Gothic, but in 2 seconds the wolf blows sideways at 0,1–0,6 m. Half of the samples are thrown almost in place, and the best one – in its own way: the wolf stands on its hind legs and falls forward, rather than slipping low, as in the case of the wolf Gothic. The howl is in place, as it should be.
- **Slaveman** — rare skeleton: a bird with two legs with a long neck. He's not a good model. Walking forward came out of 5 samples from 8, the run only moved from the 2 from 8then 1,4–2,0 versus 5,5 in Gothic. Kleep attack in place, while in Gothic the scavenger makes a push forward.
- **Feet and floor.** The legs slide 3–25 times more than in the Gothic. The exception is the wolf’s running: there the slide is the same, about 1 cm / frame. The legs are more often hanging above the floor: walking the lower leg in every tenth frame above 5 cm, in Gothic - above 0,3–3 cm. This is what the authors warn: the model does not know contact with the earth.
- **Speed.** 32 A sample of one beast, along with its own render UniMate, took about 6 minutes to complete 3090; net generation time is not measured. Model Gothic on the movement of UniMate wears without transfer: the same skeleton.

**Conclusion.**
1. **The "any skeleton by text" approach for monsters works, but only for frequent beasts.** The wolf appears to be close to the frequent tetrapods in the data and moves lively. The scavenger is not. Our monsters are mostly rare: mole rat, harker, glork, blood fly, glorkorys.
2. **No management.** You can't set the path, the speed, the pose of the beginning and the end, and that's what makes the move playable, as shown by the show [sample ARDY](../2026-11-ardy-probe/README.md). Clip exactly 2 of a second.
3. **Feet need cleaning** even in a lucky wolf: in the game it is a IK paw on the ground and smoothing.
4. **There's nothing to play.** The path to its monsters remains a separate exploration: hand-animation in Blender, procedural gait with IK paws, physics, or a model with a commercial license when it comes out.  UniMate code under MIT, but we have nothing to teach it again: we need our own data of animals and, according to the authors, 4–8 H100 graphics cards for 12–54 hours.

## Location

- Model removed from `dev-ubuntu` with flan-t5-base encoder: only about 12 GB. Installation and launch scripts saved near the exit (`gen/`). Blender you don't need a host for this `gen/blender` script-start UniMate module `bpy` from his entourage.
- Output, numbers, video and scripts: on the `anim/2026-11-09-unimate-probe/` storage and on Mac. The video is `render/probe.mp4` for your eyes only.
