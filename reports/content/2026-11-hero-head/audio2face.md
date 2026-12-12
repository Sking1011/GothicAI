# Audio2Face-3D: how much

A brief 2026-11-05 study before putting facial expressions of the whole face on the sound plan. The question is how demanding the model is and whether it will pull `dev-ubuntu` next to other models.

## Purpose

Audio2Face-3D from NVIDIA on speech sound counts movement of facial skin, jaw, tongue and eye turn. There are two models:

- **v2.3, regression** (CNN). Each frame is counted from the 0,52 s sound window, the rest of the frames do not affect it.
- **v3.0, diffusion** (about 180 million parameters, HuBERT at the input, 2 step of diffusion). Each pass takes a second of sound and produces 30 frames, from which the average 0,5 s the sound is taken. The window shifts to 0,5 s

The exit first goes to the tops of their face (Mark, Claire, James). Then the shape solver (blendshape solve, 0,3 ms) translates it into weight ARKit. Our head is built on the same 52 forms of ARKit, so weights are placed on it without translation. A separate Audio2Emotion network guesses the emotion from its voice and feeds it to the input as a tag.

Licenses:

- SDK — MIT;
-  NVIDIA Open Model License, allows commercial use;
- Audio2Emotion  Hugging Face is closed: it is issued after agreeing to the license under your account.

## Requirements

| | v2.3 regression | v3.0 diffusion |
|---|---|---|
| Video Memory, by article (TensorRT, 1 stream) | 0,6 GB on 8 streams | 1,4 GB; 4,0 GB on 8 streams |
| Video memory, plug-in Unreal | 2,9–3,0 GiB | 4,4 GiB |
| Speed on RTX 4090, TensorRT, 1 stream | 453 frame/s | 3269 personnel |
| Flows by 30 frames/s per RTX 4090 (NIM) | 80 | 35 |
| Delay on window installation | ~0,26 forward | to ~0,75 from sound forward |

Sources: [article NVIDIA](https://arxiv.org/html/2508.16401v1), [plugin-table Unreal](https://archive.docs.nvidia.com/ace/ace-unreal-plugin/latest/ace-unreal-plugin-support-matrix.html), [measurement NIM](https://archive.docs.nvidia.com/ace/audio2face-3d-microservice/latest/text/interacting/performance.html), [SDK](https://github.com/NVIDIA/Audio2Face-3D-SDK), [card v3.0](https://huggingface.co/nvidia/Audio2Face-3D-v3.0).

What do you think:

- SDK: TensorRT ≥ 10.13 and < 11, CUDA ≥ 12.8 and < 13, Linux or Windows, 4 GB of video memory and more;
-  NIM service in Docker: about 9 GB of video memory. It's too heavy for us.

RTX 3080  3090 is on the list of verified cards v3.0.

## What does it mean for us

**Calculation is a trifle.** The line of length 5 s on diffusion is the 10 passes measured on 4090 near 0,1 with work.  3090 will be slower, but in the same order. The video card is occupied by fractions of a percent of the time, and Gemma and Strands will not notice this.

**Video memory fits in.**  `dev-ubuntu` is occupied by 16,1 GB from 24 (`nvidia-smi` 2026-11-05), loosely 8 GB. One stream of v3.0 will take 1,5–4,5 GB. But to the goal of "all on one PC from 16 GB of video memory" this adds another 1,5–4,5 GB, and our models have already taken 16 GB.

**Bypassing the system.**  `dev-ubuntu` is the driver of 610 and CUDA 13.3, and SDK requires CUDA 12.x. System CUDA cannot be changed. Right 12.x and TensorRT 10 there are peep wheels (`nvidia-cuda-runtime-cu12`, `tensorrt-cu12`): they can be put in `~/gothic-ai/a2f/.venv`, and the new driver can execute CUDA 12. Docker  NIM is not needed.

**Delay is the main limitation.** Models need 0,26–0,75 sound from the front of the frame. So the server has to run the first piece of sound through Audio2Face and then give it to the game. It's like that:

- If you wait for the whole line, voice NPC start 0,1–0,3 c Later than now Inworld it gives a line faster than real time, and the run of the entire line is about 0,1 s
- If you give in pieces, you need a buffer about 0,75 c on the diffusion or about 0,3 c on the regression.

**Russian language not checked.** Model taught in English and Chinese. She builds her lips by sound, not by words, so the Russian should work, but there are no measurements in Russian. This is the main risk and should be checked before any integration.

**Mac and the players without NVIDIA.** The Mac model does not work TensorRT. So it's a `dev-ubuntu` service, and a player without a NVIDIA card has a face that's left on our procedural facial expressions and step-by-step visages 6.

## What do I suggest

1. **Checking our votes, half a day.** Put SDK in `~/gothic-ai/a2f/` on the `dev-ubuntu`. To drive 5–6 Russian Inworld lines: calm, angry, scared, with pauses, with quick speech. Pass them through v2.3 and v3.0 and lose weight ARKit. In Blender, put them on the test head and collect clips with sound. Measure the time of passage and video memory on 3090.
   - Accepted by the clip with a sound: lips fall into syllables, eyebrows and eyelids live in the rhythm of speech. Takes the user in the eye.
   - Download SDK and weights (about 10 GB with TensorRT engines) – with the permission of the user. Audio2Emotion  Hugging Face account is required, so without it: we take the emotion from `mood` lines.
2. **If clips are accepted** — service `gothic-a2f` on `dev-ubuntu`. The server sends him the sound of the line, and the game gives the sound along with the scale track, and the track goes to `FaceRig` (steps 3–4). This is a new step in the plan after 7.  6 (Inworld) step remains a backup for players without NVIDIA and in case the service drops.

## Testing on Russian speech (2026-11-05)

Paragraph 1 is done. The video is outside git, in `~/.local/share/gothic-ai/remaster/hero-head/a2f-check-1/a2f-ru-check.mp4`: it has original voice and voice from the microphone. There's also a weight in personnel. The video features six 9 cues on the test head, each with three columns:
- v2.3;
- v3.0 how;
- v3.0 lip-corrected.

Remarks:
-  Inworld clones: Xardas and the hero;
- original Russian voiceover: hero, Silvio and Biff;
- player microphone from the recorded session.

The new paid TTS was not ordered.

**How it's set.** Everything is in `~/gothic-ai/a2f/` on `dev-ubuntu`, the system was not touched.
- SDK  GitHub, weight v3.0 and v2.3 Mark with Hugging Face. Claire, James and Audio2Emotion didn't swing.
- TensorRT 10.13.3 from the NVIDIA archive under CUDA 13, system CUDA 13.3. SDK  CUDA 12 is required but is made with two edits:
  - in two `*_cuda.cu` files, `thrust::pair<…> minmax` is replaced by `auto`:  CCCL 3 of CUDA 13 does not have this type;
  -  gcc 15 added flag `-include cstdint`.
-  TensorRT engines assembled by `trtexec` per pack to 4 (v2.3) and up to 2 (v3.0) streams.
- Weights on the frames give a small program [`a2f/a2f-weights.cpp`](a2f/a2f-weights.cpp): wav at the entrance CSV with 52 ARKit and 16 language scales at output. It's going to be an example inside SDK. Form solver -- on CPU.
- Clip rendering [`a2f/render_a2f.py`](a2f/render_a2f.py) (Blender, Workbench). Numbers count [`a2f/sync.py`](a2f/sync.py).

**Measurements by RTX 3090** (Gemma, Strands, FRIDA and laughter detector):

| | v2.3 | v3.0 |
|---|---|---|
| One-pass network (`trtexec`) | 1,2 pics | 5,7 ms to the window in 1 s |
|  9 line with the whole, with the solver on CPU | 0,54 with | 0,95–1,07 with |
| Download the model (only in the service) | 0,45–0,58 s | 0,8–1,0 s |
| Outside footage | 30/with | 60/with |
| Video memory over busy, peak | ≤ 1,6 GB (both runs in turn, frozen once in 0,2 s a s) | |

The line is considered 10–17 times faster than it sounds. Time is spent mainly on the form solver on CPU and copying. The v3.0 network itself takes about 6 ms per second of speech, so with a GPU solver it will be faster.

**What do you see.** Lips compared with volume: opening the mouth against the envelope sound.
- **v3.0.** Lips follow the sound without shift: the best match on the zero shift in 5 lines from 6, on 33 ms in one. Mouth opens before 0,5–1,0. Eyebrows live in the rhythm of speech: `browInnerUp` and `browOuterUp` reach 0,26–0,37. On loud and striking places the face is tense.
- **v2.3.** Lips lag behind at 33–66 ms. The mouth opens twice as weak, until 0,24–0,52. Eyebrows are almost in place, not higher 0,09. It looks like a neat mouth, and the rest of the face is dead.
- **Russian speech.** There are no obvious failures in the clones of Inworld, nor in the original voiceover, nor in the microphone of the player. The worst match is Silvio (0,16): he speaks with aspiration, his mouth is mobile, but not loud. You gotta look at it.
- **Morgana and the look.** Model does not give them: `eyeBlink` to 0,07, `eyeLook*` form solver disables. The look remains at the step 5, the blinking - on our `EyeBlink`. The network gives out eye turns separately, they were not removed in the check.
- **Lip break on v3.0.** In 7–18% frames, the lower lip falls inward: the model puts strong `mouthRollLower` and `mouthClose` with the jaw almost closed.  ARKit `mouthClose` is set over the open jaw, and the MPFB forms are deeper than the one in the upper jaw Mark. The amendment removes the break:
  - `mouthClose` more `jawOpen`;
  - lip-tip ×0,5.

  This is the rule of weight transfer in `FaceRig`. It will be replaced by corrective forms.

**Outcome.** Technically, v3.0 is suitable:
- fast;
- about 1,5 GB of video memory;
- it gives the whole face, not just the mouth;
- russian speaking.

v2.3 it is worth keeping only as a backup path with less delay. The final word - for the user on the roller.

## Comparison with LAM Audio2Expression (2026-11-05)

[LAM Audio2Expression](https://github.com/aigc3d/LAM_Audio2Expression)  Alibaba is the only open-source model that gives off 52 weight by sound ARKit.  Apache 2.0 license is specified for both code and scales Hugging Face (`3DAIGC/LAM_audio2exp`).

Design:
- the sound is disassembled by `wav2vec2-base-960h`, the English model of speech recognition;
- it's got a decoder on top of it, 30 frames per second;
- after the decoder are smoothing and accidental blinking.

Supplied in `~/gothic-ai/a2f/lam/`: its venv, PyTorch 2.1.2 under CUDA 12.1. Run all the lines — [`a2f/lam_run_clips.py`](a2f/lam_run_clips.py). The movie next to the first, outside git: `a2f-check-1/a2f-vs-lam.mp4`. Left Audio2Face v3.0 as amended, right LAM.

**Measurements:**

| | Audio2Face v3.0 | LAM |
|---|---|---|
| Line 9 s, GPU | ~1,0 s | 0,03 s (after warming up; first run of 12 s) |
| Line of 9 s, CPU, 4 stream | no, just TensorRT | 0,31 s ([`a2f/lam_cpu_probe.py`](a2f/lam_cpu_probe.py)) |
| Video memory overloaded | ≤ 1,6 GB | ~1,1 GB, of which 0,57 GB is the model itself |
| Downloading | 0,8–1,0 s | ~1,0 s |

On CPU, the weights are equal to GPU  0,0001. Only blinks diverge because they are accidental.

**What do you see:**
- **Roth.** LAM opens its mouth wider: until 0,84–0,95. Lips are more strongly tied to volume: the match 0,46–0,81 vs 0,16–0,62  v3.0. But the shift is walking from line to line, from −66 to +231 ms.  v3.0 is stable with 0–33 ms.  LAM is more likely to keep its mouth ajar with its teeth where v3.0 closes its lips.
- **Eyebrows.**  LAM has 0: the network does not move them. The code has only the option of random movement of eyebrows on volume, it is turned off. The face above the mouth lives only by blinking.
- **morphia.** LAM inserts random blinks before 0,9. We already have a blink in `EyeBlink`, they need to be cut.
- **Russian speech.** No obvious failures. But the sound is analyzed by the English model of recognition, so the accuracy of the shape of the lips on Russian sounds should be judged by eye.

**Conclusion.**
-  Audio2Face v3.0: eyebrows, stable synchronization, without excessive mouth opening.
- LAM  30 times lighter and runs faster on the processor than real time. So it's a good way for players without NVIDIA and for Mac: mouth and jaw in sound, and eyebrows, gaze and blink give our layers. It's better than a visae on volume, but decide by roller.
- Model weighing about 95 million parameters on CPU is already a matter of the rule of "large models on MacBook do not run". You can only play it on Mac with the user’s decision.

## Emotions at the entrance (2026-11-09)

User question: can you add eyes, eyebrows, squints to the face by sound on the Mark ([facial expressions](face-shapes.md)) forms - so that the emotion is read on the face, and not only the movement of the mouth.

**What a model does.** Audio2Face v3.0 the entry is marked with emotions: ten emotions, each with its own strength from 0 to 1 (`network_info.json`):
- surprise (`amazement`), anger (`anger`), mischief (`cheekiness`), disgust (`disgust`), fear (`fear`);
- grief (`grief`), joy (`joy`), shortness of breath (`outofbreath`), pain (`pain`), sadness (`sadness`).

Without a label, the emotion is neutral, and in all previous runs there were zeros. In addition to the tag, the face of Mark has its own `upper_face_strength` and `lower_face_strength` (`model_config_Mark.json`), both of which are both in the same position 1,0.

**Implementation.**
- [`a2f/a2f-weights.cpp`](a2f/a2f-weights.cpp) I got the last optional argument, a mark on the whole line: `anger=0.8,disgust=0.3`.
- Three lines (Xardas clone, original hero, and Biff), each neutral and with seven emotions on the force 1,0. Neutral run coincided with the previous one to the sign.
- Video - on the head with the shapes of Mark ([`a2f/emotions.sh`](a2f/emotions.sh)): on the line of the grid 4 × 2, eight faces under one sound.

**What drives every emotion.** Average weight by three lines:

| The Domain | Neutrally | Anger | Joy | Fear | Sadness | Pain | Mischief | Disgust |
|---|---|---|---|---|---|---|---|---|
| eyebrow (`browInnerUp`, `browOuterUp*`) | 0,15 | 0,03 | 0,49 | 0,72 | 0,16 | 0,20 | 0,46 | 0,03 |
| down-brow (`browDown*`) | 0,01 | 0,69 | 0 | 0,48 | 0,25 | 0,39 | 0,01 | 0,61 |
| squint (`eyeSquint*`) | 0,01 | 0,05 | 0,55 | 0,02 | 0,05 | 0,37 | 0,29 | 0,33 |
| wide-eyed (`eyeWide*`) | 0,12 | 0 | 0,05 | 0,49 | 0 | 0,10 | 0,18 | 0,01 |
| eyelids are lowered (`eyeBlink*`) | 0 | 0,14 | 0,04 | 0 | 0,15 | 0,06 | 0 | 0,24 |
| cheek-up (`cheekSquint*`) | 0 | 0 | 0,06 | 0,01 | 0 | 0,50 | 0,06 | 0,41 |
| smile (`mouthSmile*`) | 0,01 | 0,02 | 0,52 | 0,01 | 0,01 | 0,17 | 0,28 | 0,01 |
| mouth-corners (`mouthFrown*`) | 0,08 | 0,09 | 0,10 | 0,64 | 0,07 | 0,52 | 0 | 0,13 |
| nose-wrinkle (`noseSneer*`) | 0,01 | 0,38 | 0,01 | 0 | 0,06 | 0,20 | 0,14 | 0,61 |

The network draws faces that the psychology of emotions knows:
- **joy** — smile with squint: the lower eyelids rise, as with a real, rather than polite smile;
- **fear** — eyebrows raised and reduced, eyes widened, mouth stretched down;
- **sadness** — raised inner ends of eyebrows (0,45) with reduced eyebrows (0,25), eyelids lowered, chin squeezed (`mouthShrugLower` 0,29);
- **anger and disgust** — down-brow; the nose is more wrinkled and the cheeks are raised.

And it goes along with speech: lips still follow sound.

![One frame of the hero's line: neutral and seven emotions on the power of 1,0, head with shapes Mark](a2f-emotions.jpg)

**What you can see.**
- Emotions are read at first sight, and each is different from the neighbors, even sadness from pain.
- On the strength of 1,0 face exaggerated: anger – grimace, pain – grimace. For a normal conversation, it seems enough 0,4–0,7; it'll solve the game's roller.
- **Eyes sniffs.** With joy and fear in the corners of the century appear dark tears, and in the upper century - a fold. The shape comparison has already found on raised eyebrows; with emotions, the eyebrows work harder, and you can see it more often. Squint and wide-open eyes in this set from MPFB, eyebrows - from Mark. A sniff at the junction of their movements.
- **Eyes on this render are bad judgments.** Workbench paints apples white, without iris, and eyebrows and eyelashes - bare plates without texture. How the eyes convey emotion is seen only with textures or in play.

**Roller** —  git, `~/.local/share/gothic-ai/remaster/hero-head/emotions-1/a2f-emotions.mp4`: three 9 cues, each with eight faces. Weight, same place `weights/`. At the junction of the second and third lines one click; for the working roller, this is permissible.

**What does it change in [step 10 of the plan](engine-plan.md#10-face-in-full-sound-after-step-7).**
- Tag – from the mood of the line: `friendly` → joy, `angry` → anger, `hostile` → anger with disgust, `afraid` → fear, `pain` → pain. The power and mixture of emotions LLM can put and itself, out of ten.
- `eyeBlink*` tracks are the level of the eyelids, not the blinking, and it cannot be discarded. Morgania `EyeBlink` lays on top.
-  `S_*` expressions don’t overlap the emotion track, otherwise the expression will double.

**What the model doesn't do.** She taught how a face speaks in emotion, not how a face communicates without words. She won't do it herself:
- smirking with one eyebrow raised from disbelief, grinning with one corner of the mouth;
- lips tight, eyes rolled, eyes to the side;
- eyebrow flash;
- A brief flash of real feeling under the shown when the character is lying.

The label is constant for the entire line, so the change of feeling inside the phrase model also will not show: for this, the label must be changed in time, `IEmotionAccumulator` allows this. These facial gestures and leaks are a new layer on top of the track, and you need your own research before it.
