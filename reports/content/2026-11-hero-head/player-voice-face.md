# Player's voice → hero's (face research, 2026-11-13)

 10 [head-plan](engine-plan.md#10-face-in-full-sound-after-step-7) step and final step point 6. The user chose him next 2026-11-13.

## Goal

The player holds the conversation key and speaks into the microphone, and the hero's face speaks with him. The mouth opens on vowels and closes in pauses, the eyebrows walk in tone. The lag of the mouth from the voice should not be noticeable to either the player behind the keyboard or the viewer of the video.

The player's lips do not move to the player's voice. The microphone writes the server, and the engine receives only the keystroke ([step 0](test-head.md#the-heros-lips-when-the-player-speaks)).

## How to do it: a standard with numbers

- **Live lips go before the sound.** The human mouth begins to move for 100–300 ms to the voice ([Chandrasekaran et al. 2009](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1000436)). Any way to sound is causal: the mouth does not move before the sound. So, the face in a live voice always goes later than the live one, the only question is how much.
- **The threshold of visibility.** In ITU-R BT.1359, the viewer notices lips later than the sound with about 45 ms, and with 90 ms this is no longer acceptable. Lips are longer than sound: −125 and −185 ms ([BT.1359-1](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf)).
- **V VR** avatar animation delay after sound suffers worse with 320 ms ([ISMAR 2022](https://computer.org/csdl/proceedings-article/ismar/2022/532500a026/1JrRe0qKUZG)).
- **Your avatar to your lively voice.** Studies where the variable would be delay, was not found. The player hears himself without delay, and the viewer of the video sees the same thing as any viewer. So we measure on the threshold BT.1359.

**Budget:** from sound in the microphone to the mouth on the screen – no more than 90 ms, the target is 60 ms.

## How other projects handle this

| What | What moves | Delay | License, status |
|---|---|---|---|
| VRChat | 15  OVRLipSync visaem or jaw volume | unreleased | — |
| OVRLipSync (Meta) | 15 visage laugh-measure | unreleased | lifted; license Oculus |
| Meta Audio To Expression | face, ARKit-like shapes, on the device | unreleased |  Quest, Oculus SDK license, not suitable for us |
| uLipSync (Unity) | vowels A/I/U/E/O and "H" on MFCC vs profile, volume | small; open your mouth to the sound can't | MIT; profile is calibrated to voice and microphone |
| Audio2Face-3D SDK, flow | full-face | v3.0 it gives out images in packs on 0,5 s. On the forum for smooth running needed a stock of 30 frames - about 0,5 from above ([thread](https://forums.developer.nvidia.com/t/audio2face-digital-human-sdk-v3-0-diffusion-model-frame-gap-during-streaming-inference-posting-here-as-digital-human-board-is-closed/361109)) | MIT |
| LAM Audio2Expression, flow | 52 form ARKit |  1 pieces with sound ([handler OpenAvatarChat](https://raw.githubusercontent.com/HumanAIGC-Engineering/OpenAvatarChat/main/src/handlers/avatar/lam/avatar_handler_lam_audio2expression.py)) – not less than 1 with | Apache-2.0 |

Traps that are described in others:
- **Breathing and noise open your mouth.**  uLipSync has a silence class and a lower volume threshold for this.
- **The laughter over the visaem looks creepy** — warning Meta.
- **Spatial sound spoils the analysis.** We need to take a raw signal apart.

Our trap on top: NPC voice from the speakers hits the microphone while the player holds the key.

## What our engine and tools can do

- **Server.** While the key is pressed, `voice.py` (`Microphone`) writes the microphone: 16 kHz, mono, pieces on 50 ms, and sends them to the microphone ASR. The sound is not playing.  `WavSource` is available for checks: recording "talked" to the microphone at real pace.
- **Engine.** `LipSync::Track` it already takes the voice in pieces (`append`, so goes streaming TTS bridge) and immediately knows:
  - volume in speech band for every 10 ms; hum and hissing;
  - tone (YIN) – through 25 ms after sound.

  The volume of the mouth leads `VISEME`, the tone of the eyebrow leads `SpeechBrows`. Bridge does so for NPC: `onSayAudio` adds PCM to the line track.
- **Gaps:**
  - no message with player sound;
  - there is no "silent" track: the player’s voice cannot be played back, so the playback time is counted as the pieces arrive, not as the audio stream;
  - the hero has no speech until he says the voiced line of the game.
- **Audio2Face** ( `gothic-a2f`, SDK on `dev-ubuntu`). SDK can flow: sound accumulates without `Close`, and the passage starts when the sound is enough (`GetNbAvailableExecutions`). But the model windows are long:
  - **v3.0, diffusion** — window 1 c, take the average 0,5 c  0,5 step with (`network_info.json`: 15 + 30 + 15). The frame comes out via 0,25–0,75 with after its sound, packs.
  - **v2.3, regression Mark** —  0,52 window with (`buffer_len` 8320 at 16 kHz), frame in the middle (`buffer_ofs` 4160). We need 0,26 from sound forward.
  - Account and network - a small thing: the frame is about 1–3 ping Mac ↔ `dev-ubuntu` 1,7 ms. Our service only counts the line in its entirety.

| Path | Mouth after voice | What's moving |
|---|---|---|
| **Engine player sound, mouth volume, eyebrow tone** | ~40–80 ms: 20 ms piece, CoreAudio ~10 ms input, 16–33 ms | mouth-opening, eyebrows |
| Audio2Face v2.3, flow | ~0,3–0,35 s | full-face |
| Audio2Face v3.0, flow | 0,25–0,75 s, packs | full-face |
| LAM, flow | from 1 s | mouth |

In the budget 90 ms fits only the first way. Audio2Face  LAM is behind 3–10 times above the threshold. The shift of sound in OBS is only treated in the recording, not in the game.

## Approach

**Step 1 - now. Engine player sound; mouth volume, eyebrows tone, ready-made layers.**
- **Server.** While the key is clamped, except for ASR, sends the PCM microphone into the game in pieces on 20 ms. New message (working name `ptt_audio`) - with reservation of a room in [`docs/protocol.md`](../../../docs/protocol.md#reserving-a-number). A piece of microphone - 20 ms instead 50; ASR they can still collect them.
- **Bridge and engine.** On `ptt_start`, the hero starts a live `LipSync::Track` track without playback. Her time is from the first piece, minus the margin for jitters around 20 ms. Pieces are completed upon arrival, `ptt_stop` and `ptt_cancel` close the track. The hero speaks (`startSpeech`), and the mouth (`VISEME`) and eyebrows (`SpeechBrows`) go like the voices NPC.
- **Voice NPC in the microphone.** While NPC is speaking, the hero’s track is muffled in level: the game knows whose voice is now sounding. How much it is necessary, will show the measurement.
- **Mouth span on shapes Mark.** Jaw Mark the same weight opens the mouth less in the same way (30,7 mm against 43,6).  `VISEME` weights in the Mark profile were not recalculated - check by clip and, if necessary, bring.

** 2 step - after the clip of the 1 step, his research. A small causal network in a lip shape engine.**
- Teacher – Audio2Face v3.0 tracks according to the voiceover of the original: thousands of Russian lines are in the installation.
- The student sees no more 30–60 ms of sound forward and gives the shape of the mouth: "closing to"m / p / b, rounding "to"u / o, width to "i / e".
- The network is counted in the engine on CPU and goes with the game as P30 ([decision 2026-10-28](../../../AGENTS.md#where-models-run)).
- The same network could be a backup for NPC voices without service instead of a new one LAM.
- To take or not – the decision of the user on the clip step 1.

**No taking:**
-  Audio2Face stream for live voice – 0,3–0,75 s;
-  LAM stream from 1 s;
- Meta Audio To Expression - license Quest;
- OVRLipSync — withdrawal of support, license Oculus.

## Step-taking 1

- **clip.** The character says four phrases from the recording of the 2026-10-21 game session (outside git): "I think 200 gold will be enough for me for the first time." "Okay, come on, I’m 10 gold, and you’re my name," "Listen, I only have 7"..., "Dog, dog, quiet, quiet.…". Recording is like a microphone through `WavSource` at real speed. The sound in the clip - how the microphone heard it, without shifting. Sheet - frames on "m / p / b", "y", loud vowels and pauses.
- **Lag behind.** The mutual correlation of the envelope voice (10 ms step) and the mouth opening on `face.csv` gives a delay of no more than 90 ms, the goal is to — 60. Plus through measurement by logs: from a piece in the server to the game frame.
- **Pauses and noise.** In pauses from 150 ms, mouth closed (`jawOpen` < 0,05). Breathing and noise below the threshold do not open the mouth.  NPC voice from the columns of the hero's mouth does not open.
- **Live check-up.** The user speaks to NPC himself.
- **Tests.** `gothic-facerig-test` — live track: time, end, cancellation, silent track does not play the sound. Server and protocol tests.

**Who's doing it.** Server and protocol - the executor of `agent-router`. Bridge and face layer – Claude Opus, like all work on the view.

## Outcome of step 1 (2026-11-13)

The player's sound leads the hero's face in the game. Delivery — PR #1299 (v64 `ptt_audio`). View set by measurement and personnel. Device - in [characterization](../../../docs/own-content-characters.md), section about the face by sound.

**What's changed in the live track** (`LipSync::Track` with `setLiveInput`, `PlayerVoice` bridge):
- **Level support.** The mouth opens in the sound level relative to the loudest place of the phrase.  NPC stream knows the location, and the live microphone at the beginning of the phrase has only breath, and it was stretched to the mouth open. By copy of the rule on the user's phrases: before the first word, the mouth was opened on the 0,89–0,93 (phrases 2 and 3). Now the support is not lower than −16 dB in the speech band (`LiveRef`; the user's phrases peak −9…−11 dB).
- **Hurry up:** opening 15 ms, closing 40 ms (`LiveAttack`, `LiveRelease`;  NPC — 25 and 60 ms).  150 ms pause closes the mouth, there is no advance in the live voice.
- **The clock.** The track time goes along the piece that came first relative to its place in the phrase, with a margin of 10 ms (`LiveBuffer`). The piece that has not yet reached holds the past step, not drops its mouth to zero. Previously, the clock was from the first piece with a 20 ms. On a cold server, the first piece came late, the rest came in a pack, and the whole phrase lagged: from piece to display 85 ms instead 30.
- **Voice NPC in the microphone.** While near the hero (do 20) m sounds voice NPC more 150 ms after, chunks of microphone quieter on 18 dB (`LiveDuck`).
- **Eyebrows.** The live voice is searched for the first 80 ms syllable, not 150 ms. The movement begins immediately if the syllable started no more than 150 ms ago. Before the stress was already after his syllable, and the eyebrows under a live voice did not move.
- Parameters change on the go: `lips param Live* <значение>`.

**Test setup** — [`player-voice-clip.bench`](../../../scripts/bench/player-voice-clip.bench) ([drop off](../../../scripts/bench/README.md#player-voice-clip)). Ryzen, 1280×720,  30 frame/s recording, server on Mac without model and TTS, ASR `fake`. The head of the 3a character with Mark:  `hero-head-3a-voice1` content – a copy of `hero-head-3a-mark3` (the same `hero-head-3a-skin6` with `"shapes": "mark"` build) with a profile [`mark.face.json`](mpfb/mark.face.json). Phrases – four recordings of the user’s microphone, the server plays them like a microphone at real pace (`ptt <wav>`).

**Measurement** — [`a2f/live_lag.py`](a2f/live_lag.py). Mouth opening – the gap between the middle of the lips in mm by weight `face.csv` on the head mesh. The reference point is the first piece in the server: `first_ms` and `first_delivery_us` from the bridge log  Ryzen − Mac = 6,8 ms by measurement before and after take.

| A phrase | Mouth lag, MS | r | Mouth to first word, `lip_open` | Pauses from 150 ms, `lip_open` |
|---|---|---|---|---|
| 1 "I think 200 is gold…" | 31,2 | 0,90 | 0,000 | — |
| 2 "Okay, come on…" | 30,4 | 0,87 | 0,005 | — |
| 3 "Look, I got it…" | 28,9 | 0,83 | 0,011 | 220 ms: 0,001 |
| 4 "Doggie, doggie…" | 30,3 | 0,90 | 0,000 | 150 ms: 0,012 |

- **Lag behind** — median 30 ms, worst phrase - 31 ms. Measured from sound in the microphone of the server to the frame weights.
  - Through measurement by magazine: from a piece in the server to the tick of the game that shows it - median 17,5–23 ms, p95 33–37 ms in six phrases. This includes the SSH-tunnel of the test bench (Mac → Ryzen) and the waiting for a tick at 30 frames / s.
  - **Live microphone will add** 20 ms: it gives the piece at the end, and `WavSource` at the beginning. About 10 ms - input CoreAudio (not measured) and before the frame on the screen (≤ 33 ms at 30 frames / s, ≤ 17 ms at 60).
  - Estimation from sound at the mouth to the screen - 60–75 ms at 30 frames / s, 55–65 ms at 60: at the limit of 90 ms, near the target 60.
- **Pauses and breathing.** Both pauses from 150 ms closed the mouth (`lip_open` ≤ 0,012, slit ≤ 0,2 mm). My mouth doesn't open until the first word (≤ 0,011).
- **Voice NPC in the microphone.** Xardas's line plays in the game, and the microphone hears it on 12 dB quieter than the hero's (voice hard case: laptop speakers without a headset).
  - Without muffling, the hero's mouth opens to 0,62 (11,7 mm). With a subdued 18 dB — 0,000.
  - 18 dB is the smallest thing that closes the mouth when a leak is 12 dB below the voice: −23 − 18 = −41 dB below the threshold −40.
  - Price: If the hero speaks over the voice of NPC, the mouth opens half as small - 0,54 vs. 0,92, the gap of 10,3 mm vs 16,1.
- **Spread of mouth.** `VISEME` on the head with Mark forms, the same MPFB: `viseme_aa` 21,1 mm on both, and the jaw Mark 29,1 mm against 44,9 y MPFB. `VISEME` jaw-free.
  - Under the live voice, a gap of 15,7–16,8 mm (p95 15,1–16,1). Under the recorded voice of the hero on the same head (two of his original lines) – 16,9 mm (p95 15,1).
  - Mouth same, Mark profile not ruled.
- **Eyebrows:** phrase-motion 4–5,7 s, accents found 2–3 by phrase (by voices NPC the rule is about one movement 2,4 s). The clip doesn't twitch.
- **Lipative and "u".** On the "p" ("dog, | dog") lips converge three frames before `lip_open` 0,017. The " (bow"is") short, the mouth is only covered until 0,16. On the "y" mouth is open as on any vowel: the volume does not know the shape of the lips. This is a gap in the 1 step, it is closed by the step 2.

**Outside git** — `~/.local/share/gothic-ai/remaster/hero-head/player-voice-1/`:
- `clip.mp4`, 46 s: "Was | became" on four phrases and on Xardas' voice in the microphone, then "no muting | with muted". The sound - how the microphone heard it.
- `sheet.jpg`: pairs of frames on "p", "b", "y", loud vowel, pause and voice Xardas.
- `key.txt`: clip parts, footage, all numbers.
- `run/now2`  `run/before1`: The run "was became" "and was"; `run/now1` — first take, until the clock is corrected.

Gathers [`a2f/player_voice_clip.py`](a2f/player_voice_clip.py).

Remains: acceptance of the clip by the user and live verification - the user once speaks to NPC himself.

## Nod of the head (2026-11-13)

**What the user saw.** "During the speech of the hero, the head twitches". Reason - nod to percussion syllable (`TalkGestures::updateHead`):
- the spring was pushed with speed, and the head in one frame (33 ms) was lowered to 4,3° from 5, the top - through 67 ms;
- the nod was on almost every syllable: the syllable is 10 % louder than the average, the interval 350 ms. In the phrase 1 - six nods for 2,5 s, a total of 13 in four phrases;
- this is a common layer of voices: under the recorded voice of the hero nods of the same shape.

The nod of the listener was arranged the same (up to 2,6° per frame in the clip `listen-1`). Head shaking – no more than 0,41° per frame; he didn't touch it.

**How about now:**
- **Form.** Nod – movement along the curve of the minimum jerk (Flash, Hogan 1985): down behind 150 ms, back behind 320 ms, without a speed jump. Live voice down 120 ms: its syllable is estimated by the first 80 ms, and the top would otherwise go beyond the syllable. The new nod starts from where the head is now.
- **Percussion** — louder than the average past syllables of a line on 1 dB (`Stress`). Volume is considered in the dB speech band, before saturation of the oral scale: the loudest 10 ms of the first 150 ms syllable, in the live voice - the first 80 ms (`LipSync::judgedDb`).
  - The previous ratio of volumes 0.1 saturated: in the phrase 1 nod was on each syllable, in the phrase 4 – not a single.
- **Spanning** —  0,55 to 1 from 3,5° by syllable allocation (up to +4 dB above the threshold).
- **Intermediate** between nods - at least 800 ms.
- Listener's nod: same curve, down behind 200 ms, back behind 400 ms.
- Parameters — `gestures param` (`Nod`, `NodWeak`, `Stress`, `StressTop`, `NodGap`, `NodDown`, `LiveDown`, `NodBack`, `ListenDown`, `ListenBack`).

**Threshold picked up** copy-rule of syllables in Python. At the threshold of 1,5 dB, the copy gave 8 nods on phrases and 2 on lines, the game - 7 and 2: the copy converges with the game. At the threshold of 1,5 dB, the first player line went without any nods at all, with 1,0 dB - 9 and 6 by copy. Got a 1,0 dB.

**Measurement** — [`a2f/nod_clip.py`](a2f/nod_clip.py)  `ge_pitch` in `metrics.csv` test bench `player-voice-clip.bench`, 30 frames / s. "It was" - `player-voice-1/run/now2`, "became" — `player-voice-2/run/now`.

| | kiva | Step by frame, ° | First frame nod, ° | Spanning, ° | Down, Ms | Back up, ms | Interval of, ms |
|---|---|---|---|---|---|---|---|
| A live voice, it was | 13 | up to 4,26 | up to 4,26 | 1,35–4,99 | 67 | 200–400 | 367 |
| A living voice, it became | 7 | up to 1,62 | up to 0,46 | 1,94–3,50 | 133 | 267 | 1066 |
| The voice of the hero from the recording was | 5 | up to 1,72 | up to 1,72 | 1,49–2,05 | 67 | 300–334 | 534 |
| The voice of the hero from the recording became | 6 | up to 0,94 | up to 0,18 | 1,95–2,41 | 167 | 267 | 834 |

- Time "down" - from the last still frame to the top, "back" - to 0,1° from the original frame.
- **Top of the nod** syllable `lip_picks`. In recorded voice - through 0,13 s after the beginning of the syllable at the mouth (the mouth is ahead of the sound at 40 ms, that is, about 0,09 s after the sound): the syllable is known immediately.
- In a live voice - through 0,17–0,23 s after the beginning of the syllable: 80 ms for syllable assessment, 120 ms down and before the frame for tick. It's the second half of the percussion syllable. It will not come out without a speed jump: at 120 ms down step per frame already changes to 1,5°.

**Outside git** — `~/.local/share/gothic-ai/remaster/hero-head/player-voice-2/`:
- `clip.mp4`, 34 s: "Was | became" in four phrases (mic sound) and two hero lines (game sound);
- `nod.png`: `ge_pitch` time on the phrase 1 and the first line, with syllables and beginnings of nods;
- `key.txt`: number and time of all nods;
- `run/now`: run "became" with the threshold 1 dB; `run/now-stress15` — double with a 1,5 dB threshold.

**Third clip and selection (2026-11-13).** The user also did not accept a smooth nod: the "movements of the head are still sharp, twitching, unnatural.". The third round was not made: four options were shot on the same test bench and allowed to choose with eyes.  2×2 clip and metering - out git, `~/.local/share/gothic-ai/remaster/hero-head/player-voice-3/` (`clip.mp4`, `key.txt`).

| Variant | Nod, naib. speed, °/s (live / record) | Swinging, °/s | Shift of face on screen off-screen, live voice: naib. (p95), px | Same recorded voice, px |
|---|---|---|---|---|
| 1 now: `Nod` 3,5, 150 / 320 ms | 49 / 28 | up to 11 | 5,1 (1,2) | 23,7 (8,1) |
| 2 nodless: `Nod` 0 | 0 | up to 14 | 1,5 (0,5) | 9,0 (3,1) |
| 3 slow: `Nod` 2, 350 / 600 ms, once in 1,5 s | 11 / 7 | up to 11 | 2,2 (0,8) | 23,8 (8,3) |
| 4 no movement from voice: `Nod` 0, no swaying | 0 | 0 | 0,4 (0,2) | 9,4 (3,3) |

- Facial shift was measured by frames: optical flow of eyebrows, eyes and noses against the wall behind the head; 1 px ≈ 0,106° angle.
- **In a live voice** screen head movement - only nod and sway: shear-step correlation `ge_pitch` — 0,88. The hero has no hand gestures, the camera does not shake.
- **In a recorded voice** jerks give hand gestures (`T_DIALOGGESTURE_*`), not a nod: they are also in the variant 4.
  - Animation of the gesture turns its head (up to 3,8° per frame), the look turns it back; the remaining screen is 8–11 px per frame.
  - The strongest is the tilt of the head to the side at the gesture 6. When the gesture is cut off, the head is straightened beyond 0,27 s, to 23,7 px per frame (frames 306–314 `own.mp4`).
  - The gesture is selected randomly, so this jerk hit only in 1 variants and 3.

**User Selection (2026-11-13) – 2 variant: no nods, swaying remains.** The speaker’s nod to the percussion syllable is turned off by default (`Nod` 0) – in the hero and in NPC, the layer is common.  `Nod` 0 nods are not solved, `ge_nods` does not rise. The code of the smooth nod and its parameters remained: for experiments (`gestures param Nod 3.5`) and as the movement of the nod of the listener (`ListenNod`). Head jerks from hand gestures on recorded voice - a separate task.

**Verification** — `gothic-facerig-test`:
- the default speaker does not nod (`ge_nods` 0, tilt 0), and the head sways; the rest is with `Nod` 3,5 given in the test:
- first frame nod less 1°;
- step-by-frame changes less than 1° (in a live voice - on the basis of a live voice 1,6°);
-  2–3,5° swing, top through 100–200 ms, return;
- gap of at least 800 ms;
- live nod - top in syllable; nod smooth-hearing.

Previous spring push inserted instead of curve falls test on first frame: 2,96°.
