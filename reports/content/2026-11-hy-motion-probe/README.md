#  HY-Motion 1.0 vs. Kimodo (private)

2026-11-09. The user asked if the quality could be checked HY-Motion 1.0 (Tencent), and after the license was reviewed, he said, "Yes, check it out".

## Goal

Find out how far Kimodo is behind the strongest open-source propulsion generator on our moves. We cannot take HY-Motion, so the test only gives knowledge: is it worth waiting for more from the generators, where Kimodo has a weak spot and what is treated with a binding.

## License and what it means

 Tencent HY-Motion 1.0 is valid worldwide except for the EU, UK and South Korea. Outside this territory, the model, its output and results cannot be used, copied, distributed or shown (. 5c). The output cannot be used to improve other models (p. 5b). Therefore:
- no video or HY-Motion frame is available in git, in the video, forums and in the game;
- the exit lies only on our machines: on the storage and on the Mac. Model with `dev-ubuntu` after the sample is removed, the generation scripts are saved next to the output;
- we don’t teach anything at the exit and don’t transfer anything from it to our clips;
- in this note, only numbers and words.

## Model (by code)

- MMDiT  flow matching, 1,0 billion parameters, 27 layers 50 steps Euler, CFG 5,0 by default.
- Text: Qwen3-8B (context) and CLIP-L (phrase vector).
- Skeleton: SMPL-H on 52 joint. The model generates the 22 of the body joint: root shift, root rotation, 21 turn and 22 position (`input_dim` 201). Fingers are not generated.
- 30 personnel/s, up to 360 frames (12 s).
- There is a source tag "Game" (`use_special_game_feat`): game animation data in training are marked separately.
-  README requires 24–26 GB of video memory. Almost all of it — Qwen3-8B. As with Kimodo, the encoder is counted on CPU, and the generator is counted on the graphics card next to the services.

## Approach

Same queries as Kimodo samples, 8 samples:
- running and walking from [walk-test](../2026-11-hero-locomotion/README.md#testing-kimodo): smooth running, smooth walking, "soldier, "muscular";
-  [battle-test](../../Свои%20анимации%20для%20боя.md) avoidances: pull back, roll back, heavy roll back, charged punch;
- running, "soldier" and rolling again with the tag "Game".

HY-Motion it only gets text and duration. The root path, key poses and speed he has no. Kimodo in our samples, it was the root path, so the speed and length of the step are compared with the standard of people, and not between models directly.

Measurements - in the native skeletons of both models, without transferring to our rig to measure the model, not transfer:
- pace, step length, knee in mach, turn of pelvis and shoulders, tilt of body, pelvic swing;
- slip of the support foot – one rule of support for both models (toe height and speed), because the HY-Motion has no support marks;
- for evasions - duration, root path, lower point of the pelvis, proportion of frames upside down, gender divergence and jerks of the joints.

## Acceptance

The user’s eye decides by the roller: in each pair, Kimodo and HY-Motion go side by side, on the same shapes, on the side, at normal speed. Kimodo paired - already accepted by the user sample, where it is: S4 running, walking No 1, rolling back. Numbers are just a fence. The video is on the storage and on Mac, not in the git.

## Result (2026-11-09)

Total 88 samples: 11 moves 8. The run of 8 samples is generated around 30 s, video memory is needed 6,6 GB next to services. Qwen3-8B counted CPU.

**Running and walking.** In the median table and the spread over 8 samples. Kimodo the root path was Gothic, HY-Motion received only text.

| | Kimodo | HY-Motion | folks |
|---|---|---|---|
| "level running": speed, m/s | 3,44 (given) | 1,21 (0,98–1,78), jock | 3,45 |
| "smooth running": step, m | 1,21 (1,00–1,43) | 0,47 (0,35–0,68) | 1,23 |
| "soldier:"speed, m/s | 3,45 (given) | 3,51 (3,15–3,91), himself | — |
| "soldier:"pace, pace, and minute | 181 (156–226) | 164 (151–205) | 171 ± 11  3,5 m/s |
| "soldier": knee in swing, ° | 100 (94–109) | 122 (117–135) | 109 ± 11; Gothic 129 |
| "soldier": hull forward, ° | 2,2 (0,5–8,5) | 11 (8–16) | forward |
| "soldier": slip of the foot, cm/frame | 0,30 | 0,80 | — |
| walking: speed, m/s | 1,43 (given) | 1,02 (0,86–1,08) | — |
| walking: step, m | 0,77 (0,71–0,86) | 0,54 (0,50–0,62) | ~0,75  1,43 m/s |
| walking: slipping of the supporting foot, cm/frame | 0,11 | 0,38 | — |

Sliding is considered one rule of support for both models: socks within 3 cm of its lower height and slower 0,8 m / s. Therefore, Kimodo has a higher score than in the gait report, where the support was taken from the labels of the model itself.

- **Running "soldier".** HY-Motion without a path, picking up the speed of running Gothic. Running powerful: the lower leg is thrown high back, the body is tilted forward. That’s what we wanted from Kimodo in the second round of the run. Price – the feet slide 2,5–3,5 times harder.
- **"Smooth run"**  HY-Motion has a slow jock.
- **Walking**  HY-Motion is slow and short, hands are removed from the body.
- **Mark "Game"** the same grains give almost the same samples, the numbers differ in tenths. She doesn't change anything on these moves.

**Evasions and punch.** Kimodo in the sample of the battle went with a full posture of the stand at both ends and with the path of the root, HY-Motion - only in text.

| | Kimodo | HY-Motion |
|---|---|---|
| jolt back | 8/8, path 2,0 m (set) | 6/8, path 0,7–2,0 m; pole-start; floor in the rack and in the jerk diverges by 3–8 cm |
| rolling back: rolling back | 4/8 | 8/8 |
| reverse: The path beyond 1,7 s | 3,0 m (subject) | 4–10 m |
| reverse: the floor in the rack and in the rolling diverge | 0 |  9–34 cm: in the first frame, the feet hang on the 18–39 cm above the rolling floor |
| rolling back: jerk of joints p95, cm / frame² | 5,2 | 9,3 |
| back-roll | 8/8 rack-to-stand | samples start sitting or lying down, there is no roll over the back (upside down 0–10 % of frames), by the end they stand up |
| charged-up | 8/8, pelvisless 0,80 m | 8/8, top-down impact with deep squat (pelvis up to 0,65–0,76 m) |

**Conclusion.**
1. **The main difference is management, not quality.** HY-Motion you cannot start and finish in the Gothic rack, set the path, speed and length of the stroke. For the game, it is more important than liveliness: every move begins and ends in the rack, and the path of the root determines the game speed. Kimodo it's all taking.
2. ** HY-Motion is stronger on a single request.** "The" soldier is running powerfully from the first time. Kimodo they were then selected and edited. So, generators of this class already know how to run from text, and from the next versions of Kimodo this can be expected.
3. **Feet and floor are worse HY-Motion.** Sliding of feet in 2,5–3,5 times more. The floor model puts at the lowest point of the entire clip, and in the roll it diverges from the floor of the rack on 9–34 cm.  Kimodo has its own foot cleaning.
4. **No Kimodo replacement.** The license does not let HY-Motion into the game, and it is inferior in management. We do not transfer his output to clips or training.

Video for "Kimodo | HY-Motion | HY-Motion Game", sideways and back it is stored in `anim/2026-11-09-hymotion-probe/render/probe.mp4` (for your eyes only). There is also a table for all samples and scripts of measurements. Decides the user's eye.
