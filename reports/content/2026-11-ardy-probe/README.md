#  ARDY vs Kimodo

2026-11-09. User: Let’s "try it out ARDY".  [linkage Kimodo](../../Kimodo%20связки%20моделей%20и%20приёмы.md#what-to-quit-and-what-to-avoid) ARDY has been shelved as a "model for live play, not offline clips".

## Goal

Answer two questions:
- is ARDY as good as or better for our offline clips than Kimodo;
- can it move a character live when the engine sets the path and the goal. That's what ARDY is all about.

## License

Code under Apache-2.0. Weights under [NVIDIA Open Model Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-agreement/): on the model card they are allowed for commerce, the scope of application is the whole world ([card](https://huggingface.co/nvidia/ARDY-SOMA-RP-30FPS-Horizon60)). Training data - Bones Rigplay 1The same as the Kimodo-SOMA-RP.  ARDY output, unlike HY-Motion ([sample](../2026-11-hy-motion-probe/README.md)), can be displayed and taken. We don't put media in anyway git.

## Model (by code)

- Autoregressive diffusion with hybrid representation: explicit root path plus latent body code ([article](https://research.nvidia.com/labs/sil/projects/ardy/), SIGGRAPH 2026).
- 192 million parameters: denoiser 157 million and tokenization of 36 million. Text encoder is the same as Kimodo: LLM2Vec  Llama 3 8B. We took the Kimodo encoder server: it has the same API.
- Option for SOMA: 30 joints in generation, output 77, as in the Kimodo. 30 frames/s, 60 frame window (2 s), history to 240 frames (10 learning window c), 10 diffusion steps.
- Two weight options: `ARDY-SOMA-RP-30FPS-Horizon60` (root is the pelvis itself) and `…-KimodoRep-Horizon60` (smooth root, like the pelvis Kimodo). In the tables, they're ARDY and ARDY-KR.
- The limitations are the same as Kimodo and the restrictions file is the same: root path, whole body posture, hands and feet. Post-processing of the stops - the same MotionCorrection.
- Offline generation — `scripts/generate.py`. Live mode – `autoregressive_step`: window outside, text and restrictions can be changed between windows.

## Approach

**offline.** Same 8 moves as in the HY-Motion sample: three-type running, walking, jerking back, rolling back, heavy rolling back, charged kick. Each move received the same query, grain, CFG 2,0/2,0, 8 samples, and the same restriction file as Kimodo in its samples: the root path at Gothic speed for running and walking, the posture of the first and last frame for evasives and hitting. Kimodo compared to the same samples as in the sample HY-Motion. Measurements – the same code and one rule of support for all; pelvic departure from the predetermined path.

**Live stream.** One chain of five windows on 2 s, the request changes on each window: go → runs → stops in the rack → bounces back → stands in the rack. Two 8 runs of samples:
- text;
- text and path to new frames of each window, as the engine would know it: walking 1,43 m / s, acceleration to running 3,45 m / s, stop, bounce back on 1,5 m, look all the time forward.

**Speed.** One window on 60 of new frames over the full story in 240 frames, one character, text embedding counted in advance. Normal PyTorch without TensorRT, on 3090 next to working services.

## Acceptance

Decides the user's eye on the roller. It has three rows: Kimodo, ARDY and ARDY-KR, side and back, at normal speeds. The best sample of each model is chosen by one rule, as in the sample HY-Motion. At the end of the video, there's a live stream. Numbers are just a fence.

## Result (2026-11-09)

**Running and walking.** Median and spread over 8 samples. All three models followed the same path.

| | Kimodo | ARDY | ARDY-KR | folks |
|---|---|---|---|---|
| the sliding away from the path, (see median) | 2,9–3,1 | 1,6–2,4 | 2,5–2,9 | — |
| jog swing, ° | 99–101 | 106–112 | 101–116 | 109 ± 11; Gothic 129 |
| hull forward, ° | from −4,9 to +2,2 | 12–30 | 25–35 | 5–18 |
| running: slipping of the supporting foot, cm/frame (median / p95) | 0,30–0,40 / 1,5–1,8 | 0,30–0,33 / 0,8–0,9 | 0,31–0,38 / 1,0–1,3 | — |
| running "smooth": the pace of people ± 10 steps | 5/8 | 5/8 | 7/8 | 171 ± 11  3,5 m/s |
| running "muscular": the pace of people ± 10 steps | 3/8 | 5/8 | 3/8 | |
| walking: step, m | 0,77 | 0,71 | 0,75 | ~0,75  1,43 m/s |
| walking: the pace of people ±10 steps | 6/8 | 3/8 | 7/8 | |
| walking: sliding, cm/frame (median) | 0,11 | 0,16 | 0,10 | — |

The inclination of the body is considered to be in the line from the pelvis to the neck relative to the vertical. The standard of people is taken from [walk-in](../2026-11-hero-locomotion/README.md).

**Evasions and punch.** The position of the rack at both ends after post-processing all three models fall exactly.

| | Kimodo | ARDY | ARDY-KR |
|---|---|---|---|
| snatch back: made a move | 8/8 | 8/8 | 8/8 |
| jerk back: joint jerk p95, cm/frame² | 4,3 | 5,1 | 4,6 |
| reverse: rolled over the back | **4/8** | **8/8** | **8/8** |
| rolling back: upside down, % of frames | 8 | 27 | 26 |
| rolling back: jerk of joints p95, cm / frame² | 5,2 | 7,7 | 9,1, in one sample 20 and flooring on 17 cm |
| back-roll | 8/8 | 8/8 | 8/8 |
| charged-up | 8/8 | 8/8 | 8/8 |

**Live stream.**

| | text | text, ARDY | text, ARDY-KR |
|---|---|---|---|
| walking, m/s (plan 1,43) | 0,5–1,4 | 1,41–1,43 | 1,40–1,48 |
| run window, m/s (plan 3,18 together with acceleration) | 0,4–1,4 | 3,11–3,14 | 3,08–3,17 |
| bounce back, m (plan 1,5) | 0,3–0,9  2–3 from 8, the rest do not | 1,50–1,56 at 8 from 8 | 1,34–1,40 at 8 from 8 |
| the most significant deviation from the "forward", ° | — | 3–10 | 3–6 |
| pelvic departure from the (path, see median / maximum) | — | 1,6–2,4 / 11–16 | 3,1–4,9 / 12–21 |

U ARDY the joints at the joints of windows are no more than inside the movement 7,4 cm/frame² on joint 7,4–8,8 by p95. In ARDY-KR in 3 samples from 8, the joint gives a spurt of 9–14 at 7 inside. Sliding of feet after post-processing of the entire stream - 0,02–0,07 cm / frame.

**Speed on 3090** near the service, no TensorRT:

| | window-time 2 s | videomemory |
|---|---|---|
| 1 character, 10 steps | 84 ms (p95 90) | 0,9 GB |
| 1 character, 4 step | 36 ms (p95 38) | 0,9 GB |
| 8 characters in a Pack, 10 Steps | 0,19–0,36 s | — |

Offline generation 8 the samples take a fraction of a second, almost all of them ~11 from the call to the loading model. Kimodo  100 steps spent about 8 with 8 short samples. We didn’t look at the 4 steps. The text encoder we have works on CPU, so live set of phrases is encoded in advance, as in the cache of the demo (`scripts/interactive_demo/embedding_cache.py`).

**Conclusion.**
1. **For offline clips, ARDY is no worse than Kimodo in management.** The path, postures at the ends and the format of the restrictions they have in common, the skeleton is the same, our transfer fits without changes.  ARDY rolls back in all samples, Kimodo in half. Peaks of slipping feet on the run at ARDY are half lower, knee in the swing closer to people.
2. **The main difference on the run is the slope of the body.** ARDY runs, tilting the body from the pelvis forward to 12–30°, ARDY-KR to 25–35°, Kimodo almost vertically. People have a tilt 5–18°. We asked Kimodo for a strong sloped run in the second round, but ARDY may be overly scalable. It's the eye that decides.
3. ** ARDY listens to the way, not just the words.** Only in the text he does not accelerate to the run and rarely bounces. With a path the engine knows, a five-move chain is executed in all 8 samples. In ARDY, the window joints are not visible in numbers, in ARDY-KR, sometimes give a jerk. In terms of speed and memory, live mode is placed on our 3090 next to services.
4. **What does it mean for the game.** Live ARDY would be a new driving system: service on `dev-ubuntu`, window stream over the network, transfer SOMA to `BIP01` in the engine, docking with physics and combat. This is a separate decision of the user, not a test result. Closer and cheaper is another: take ARDY as the second generator in [pipeline](../../../.agents/skills/own-animations/SKILL.md) on moves where Kimodo is weak, such as rollovers.

**Not checked:** quality at 4 steps; TensorRT; turn and change of direction in the live stream.

## Strikes on our key positions (2026-11-09)

The user suggested switching to ARDY and recording them beats and other moves; the first step is the test Yes, (with"the test of the strokes").

**Approach.** Five strokes that are already in play ([slap-poses](../../Свои%20ключевые%20позы%20ударов.md)): charge swing, charge retention, charge release, shoulder push and repost. ARDY he received exactly the folders from which Kimodo made the received samples: the same request, grain, length, full poses and keys of the sword brush, both CFG (2/2 and 3/2), on 8 samples to configure. Weedout – the same [`probe_eval.py`](../../../scripts/content/anim/probe_eval.py): transfer to `BIP01` with IK stops and thresholds on which the strikes were selected Kimodo. Kimodo run away.

 ARDY fell on the push: the root path with the direction of view from our restriction file it loads into normal memory, and the rest into video memory. In the `dev-ubuntu` copy, this is corrected by one line (`ardy/constraints.py`, `Root2DConstraintSet.from_dict`: `device=device`).

**Result.**  16 samples were screened out (two CFG settings for 8) and why they were rejected:

| | Kimodo | ARDY | ARDY-KR |
|---|---|---|---|
| charge-stroke | **16** | 5: foot-slip | 1: foot-slip |
| charge-holding | 0: snatching up 19° | **16**, slip 4° | **16**, slip 7° |
| discharge | **6**: blade in the floor, sword up again | 2: sword | 4: sword up again, slipping |
| shoulder-push | **15** | 11: slip | 9: slip |
| ribod | **16** | 2: slip | 0: slip |

Median by sample:

| | Kimodo | ARDY | ARDY-KR |
|---|---|---|---|
| brush-key miss, see | 0–5,4 | 0–5,3 | 0–4,3 |
| slip of the supporting foot, the largest, cm / frame: swing / repost | 0,6 / 0,8 | 2,3 / 4,9 | 3,6 / 6,4 |
| tilt of foot on the support, °: swing / repost | 20 / 23 | 53 / 34 | 9 / 17 |
| release: brush at peak, m / (s in humans 4–8) | 8,9 | 17,2 | 16,6 |
| :: the swelling of the swelling, relative Kimodo | 1× | 1,8× | 2,1× |

The keys are held the same: on the key frames, all three are in the same position. The difference is between the keys. In the ARDY release, the sword is held at the top longer and cuts later, for 3–6 frames before hitting the brush accelerates to 12–20 m / s;  Kimodo is straight, 5–8 m/s. On the swing and rhypost, ARDY often moves the supporting feet.

**Reservations.** Queries, keys and CFG we selected several circles for Kimodo, and dropout thresholds are configured for its samples. The Kimodo also had a tilt and foot slip, and they were treated by `finish.py` (`--lock-turn`, `--lift-skims`), so some of the ARDY failures would probably have been removed by the fine-tuning. We didn't check that.

**Conclusion.** On the blows on our keys, ARDY is weaker than Kimodo: on four moves out of five, fewer samples passed, he holds his feet in place worse, his release is sharper than a human one. It is better only in charge retention, where Kimodo turned the foot. Changing the generator completely does not give grounds. It gives reason to hold both and take the best dropout and eye for each move: ARDY - rolls and retention, Kimodo - key strikes. "Kimodo in | ARDY | ARDY-KR" in five strokes, at normal speed and half as slow, — `render/strikes.mp4`.

**User decision (2026-11-09):**  Kimodo, ARDY - spare generator; the pipeline is not changing, new animations are not added now ([decision](../../Свои%20анимации%20для%20боя.md#user-decisions)).

**In-game verification (2026-11-15).** The reservations above are checked on a charged kick: the best ARDY samples are brought in the same way as the received Kimodo strikes, and filmed in-game with "Kimodo | ARDY"pairs next to Gothic's strike. The video, the table of measurements and answers to questions about the fast brush and the slip of the feet - in [note](charge-in-game.md). Verdict behind the author.

## Location

- Model: `dev-ubuntu`, `~/gothic-ai/ardy/` - code, its environment (6,5 GB) and both weights (734 MB). Start offline sample - `run_ardy.sh <папка ходов>`, live stream - `run_stream.sh <папка> [path]`, speed — `latency.py`.
- Samples, tables, video and scripts of measurements: on Mac `~/.local/share/gothic-ai/research/ardy-probe/`, on storage `anim/2026-11-09-ardy-probe/`. Casts - `render/probe.mp4` and `render/strikes.mp4`, beats and their screening — `strikes/` (`eval-*/report.json`, `picks.json`).
-  ARDY charged kick in-game: on Mac `~/.local/share/gothic-ai/research/ardy-probe/ingame/`, on storage `anim/2026-11-15-ardy-charge-ingame/` ([note](charge-in-game.md)).
