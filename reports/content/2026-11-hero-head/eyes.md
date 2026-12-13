# Eyes of your head: a study

2026-11-05, step 5 [engine-plan](engine-plan.md). Target: Hero's eyes are alive. They look at the interlocutor before their head and hold the target while their head catches up. Eyelids follow the eye. While the character is listening or thinking, the eyes jump over the face of the interlocutor and go to the side. There "is no dead look" at one point, no "running eyes".

## How the eyes move in practice

**saccades** — gaze-gaze.
- Duration increases in scale ("main sequence"): about 21 ms + 2,2 ms per degree. The jump on 5° lasts ~30 ms, at 20° ~65 ms.
- Peak speed - 300–500°/s. Speed profile with the bell: fast acceleration, smooth landing, without flight.
- Between eye jumps stands: fixing 200–600 ms in conversation, longer when a person listens.

**Tracking.** A target that moves slowly (up to ~30°/s) leads smoothly to the eye. If the target is faster, the eye catches up with it in short jumps.

**Eyes and head** (Freedman, Exp. Brain Res., 2008):
- When changing eyes, the eyes break off first and come to the target for 50–100 ms.
- The head starts turning almost at the same time as the eyes, but it goes slower and comes in via 150–300 ms.
- While the head catches up, the eyes in the sockets turn back (vestibular-ocular reflex), and the look is on the target.
- Without this rollback, the eyes "go" with the head – this is how the doll looks.
- The usual eye turn in the socket does not go beyond ±15–20°, then the head is connected. Mechanical limit is greater:
  - sideways 45–50°;
  - upward 30°;
  - downward 45°.
- For the game, take the limits from the plan: 35° sideways, 25° up, 30° down.

**Eye reduction.** Each eye looks at the target from its center. Interpupil distance 63 mm. At 1 m, each eye turns inside ~1,8°, at 0,5 m — ~3,6°. No special mechanism is needed: each eye aims for itself.

**Centuries** (Becker and Fuchs, J. Neurophysiol., 1988):
- The upper eyelid follows the vertical view almost one to one. So looking down covers the eye, and looking up opens it. The squirrel above the iris does not appear at the same time.
- The lower eyelid rises slightly when looking upwards.
- Horizontally, the eyelids barely move.
- A big change of gaze, from 30° and more, often comes with a blink. `EyeBlink` it already does `Gaze::shiftCount`.

**Where to look in conversation** (Argyle and Cook, "Gaze and Mutual Gaze", 1976; statistical model: Lee, Badler and Badler, "Eyes Alive", SIGGRAPH 2002):
- **Listening** looks at the 60–75% time interlocutor. Jumping between his eyes and mouth: from eye to eye 2–4°, to lips 5–8°.
- **Talking** he looks at the other person less 40%. He looks away at the beginning of the sentence and when he picks up the word. Returns them to the end of the sentence.
- **thinking** looks to the side and up or down search ("for an answer"). We already have it: `TalkGestures::eyesAside`. Only now does the head make it.
- Spread of spoken saccades is small: most are less than 10°, distribution drops from small to large.
- Without an interlocutor, the eyes occasionally jump to 2–8° around the look forward, once in 0,5–2 s a sensing of the sensing. A very still look looks empty.

## How others do and traps

- **MetaHuman, Unreal.** Apples twist bones or knots, they aim at the target separately. The eyelids are shaped like ARKit `eyeLook*`: their weight is taken from the corner of the eye, not from animation. We're taking the same reception.
- **"Eyes Alive"** gives a statistical model of saccads: the range, the interval, the direction, separately "for speaks" and "listens". It has procedural eyes for many games. We'll have a simplified version with numbers higher.
- **Pitfalls:**
  - **dead-eye** — the eyes are fixed relative to the head, without saccades;
  - **jogging** — saccades are too frequent or large, especially while the character is speaking;
  - **doll** — the eyes move smoothly with the head instead of rolling back;
  - **squirrel** — eyelids don't go down looking;
  - **eyelid** — turn-over;
  - **strabismus** — limitlessly on a very close target.

## What we have (by code)

- **`Gaze`** (`graphics/mesh/gaze.*`) turns the bones of the head, chest and belt to the goal `Npc::gazeTarget`: interlocutor, script, hero focus, attention. Head limits 65°, speed 180–270°/s. `shiftCount` shifting. The goal is the eye point of the other (`mapHeadBone`).
- **`TalkGestures`**: `isListening`, `isThinking`, `eyesAside()` (yaw, pitch, weight). Now he is "thinking" he is pulling away the `Gaze` target, that is, turning his head.
- **`FaceRig`** (stepping-step 3–4, PR #953) mixes the weights of the shapes and gives deformation to all the tops of the head through `setDeformation`Partially: only the changed range.  `eye_L` and `eye_R` are part of the same head (`GltfHeadMesh::parts`), they have no shapes, they are now rigid.
  - **So, virtual bones for the eyes are not necessary.** The turning of an apple is a rigid transformation of the vertices of a part around its center in the same deformation.
- **The shape of the century** — `eyeLook{Up,Down,In,Out}{Left,Right}` ARKit face (MPFB). Only the eyelids and skin move around, the apples do not touch. Measuring on the test head: at the weight of 1, the edge of the century shifts like this.

  | Form | Shifting the edge of the century, see | Arc on the apple |
  |---|---|---|
  | `eyeLookDown` | 0,43 | ~14° |
  | `eyeLookUp` | 0,30 | ~10° |
  | `eyeLookIn` / `Out` | 0,12 | ~4° |
  | `eyeBlink` | 1,46 | ~48° |

  The upper eyelid should follow a downward look almost one to one. Therefore, `eyeLookDown` is selected to ~20° view, and then the eyelid gains a share `eyeBlink`. It's profile data, I'm picking it up.
- **The apple of the test head**: center - on the sphere adjusted at the tops of the part, radius ~1,76 cm.  `eye_L` is the left eye of the character, it corresponds to the shapes `…Left`.
- **Dark eyes in play** (2)step: The eye of MPFB has a cornea over it. Its sweep gets into a transparent texture angle (black, alpha 0), and the engine draws it opaque, and it covers the iris. [`export_test_head.py`](mpfb/export_test_head.py) now leaves one apple, 276 tops on the eye. The cornea will return as a shader in step 7.

## How do you do it

- `FaceRig` receives eyes: rotating the vertices of the `eye_L`/`eye_R` parts (positions and normals) around the center of each eye, at two corners, in the scalp system (x upwards, y across, z forwards).
- The aim of the eyes is the same as that of `Gaze`, but in the current scalp bone system and from the center of each eye. Then the rollback when turning the head and the reduction are obtained by themselves.
- Change of point beyond threshold (~1°) – saccad with a main sequence duration and a speed bell. Slow movement of the target - tracking.
- Inside the conversation, the fixation point is the eyes or mouth of the interlocutor or a withdrawal. Probabilities and intervals depend on the state of "listening/speaking/thinking", the numbers above.
- " Thinking takes away mostly eyes. The head with eyes takes only a small fraction of the head. The original's heads are as they used to be.
- Weight of the eyelids - from the corners of each eye according to the profile table. They add up with the rest of the `FaceRig` scales: blinking, moods.
- Only close as a face (`processPolicy` ≤ `AiNormal`).

## Acceptance

- **Clips** (eye-popping):
  - "hearing:"Hero is big, the interlocutor speaks;
  - "thinks;
  - "rounds around:"the interlocutor stands at different angles around the hero;
  - "looking up and down:"The eyelids follow the eye.

  Compare with the basic clips of the original.
- **Numbers are only limiters:**
  - the angle of the eye in the eye socket does not go beyond;
  - after saccade error to the fixation point is less than 1° per 150 ms;
  -  1–3 saccades per second;
  - mixing with eyes is no more expensive than the current one by 50 µs.

## Upside down (2026-11-09)

User question: Does anyone make eyes, squints and eyebrows under the speech. The sections above - about looking in conversation. Here's what comes from the speech itself.

**How is it.**
- **Eyebrows follow intonation.** Rapid eyebrow rise coincides with tone rise in 71 % of cases: 10 speakers, reading, answers, conversation ([Cavé and others., 1996](https://www.isca-archive.org/icslp_1996/cave96_icslp.html)). 38 % eyebrow movements fall on the silence of the speaker: these are signals of the listener and change of queue. The lifting of the eyebrows begins a little before the percussion syllable ([Flecha-García](https://era.ed.ac.uk/items/c1dfbb39-7eef-4b4d-aec0-8102dcc50453)).
- **A real smile hurts your eyes.** The cheeks rise, the lower eyelids squint. A smile with one mouth is read with a sticker.
- **The listener answers with his face**, not just nods: brow flash, half smile.

**How other projects handle this.**
- **Speech Graphics** (SGX  SG Com for live sound). From the sound it gives lips, head movements, blinks, eye jumps, eyebrows and expressions of effort; thousands of lines of the game are run only on records ([80.lv](https://80.lv/articles/a-deep-dive-into-speech-graphics-facial-animation-solutions)).
- **JALI**, facial expressions Cyberpunk 2077. Their S3 (SIGGRAPH 2024) article: Turning the head and eyes in sound, line text and scene ([S3](https://dgp.toronto.edu/projects/s3-conversational-gaze)).
- **Scientific models**: speech-view — [TalkingEyes](https://arxiv.org/abs/2501.09921v1) (2025). Morgania is judged by speech more naturally than by chance: the works of Edinburgh, by the [survey Speech Graphics](https://impact.ref.ac.uk/casestudies/CaseStudy.aspx?Id=23946).
- **General reception.** Eyebrows, squint and small jumps of the eyes are taken from the sound. Where to look - from the behavior in conversation, according to statistics: in the sound it is not.

**What gives Audio2Face** (2026-11-09 tested for SDK and model data v3.0):
- The form solver includes `eyeBlink*`, `eyeSquint*`, `eyeWide*` and turns off `eyeLook*` (`bsSolveActivePoses` in `bs_skin_config_Mark.json`). So eyebrows, squints and wide-open eyes come with a step path 10. We're throwing away the morganization.
- **Turning the eyes is a separate exit**, 6 numbers per frame, 3 per eye (`IAnimatorEyes::ComputeEyesRotation`). It's the sum of two parts:
  - learned eye movement of the announcer (force `eyeballsStrength`);
  - saccad (`saccadeStrength`, `saccadeSeed`). In the `saccade_rot_matrix` 5 000 table, frames have two angles: a span of up to ±3,8°,  1,3° and 1,0° spread, jumping about once in 20 frames.

  Our [`a2f-weights.cpp`](a2f/a2f-weights.cpp) doesn't take that out.
- **The view of the interlocutor Audio2Face does not give.** Just small movements around the look forward.

**Current implementation.**
- **`TalkGestures` he's already moving his head under his speech:**
  - nod on the syllable louder than the previous ones and slow swaying while the voice sounds;
  - while the other is speaking, wiggling and nodding in words;
  - while thinking - tilt the head and look away from the head (`eyesAside`).
- **Mood of the line** (`moodFace`) puts the entire `S_*` expression on the line. The face of the listener does not change.
- **Eyebrows** they are taken only from `S_*`, and after the 10 step, from the track Audio2Face.  LAM 's backup path gives only mouth.
- **`LipSync`** finds syllables and their volume. Tone doesn't count.

**How do you do it** (supplement the "How to Do" above):
1. **Eyes are our model above.** It is the same as the Audio2Face track and without it.  Audio2Face Eye Output – Test after 10 Step: A layer of small jumps on top of our fixation point. It only works as long as the character speaks, and replaces our "talking" saccades rather than being added to them. The song is called "Our | Eyes Are Ours. + Audio2Face".
2. **Eyebrows without track** (LAM,  Inworld tags, voiceover without service). The tone rise on the syllable gives `browInnerUp` and `browOuterUp`, the beginning - a little earlier than the syllable. The question with the rise to the end of the sentence raises eyebrows to the end. The tone in the sound of the line is new: it is read by the server or `LipSync` on the same chunks of voice.
3. **Squinting at a smile.** `cheekSquint`  `eyeSquint` shares of smile weight, from any source: expression or track.
4. **The face of the hearer.** Eyebrow flashes and half-smile in stroke of `TalkGestures` nods, by mood. Rarely does a person not respond to every word.
5. **"Thinks"** — the eye, not the head already (in the "How to do it" above).

**Acceptance** — clips, by eye:
- "says a long line with" and without a track: eyebrows walk with intonation, eyes do not run;
- "listen to the"player: the face responds, but not every word;
- "smiles:"The cheeks and lower eyelids rise.

Frequency of brow flashes and eye jumps - limiters, thresholds are selected by clip.

### Plan: eyebrows in tone and face of the listener (2026-11-11)

Eyes Eyes (PR #1133) and gestures `glance`, `roll` (PR #1199) adopted. From the "How to do" above remain the points 2–4. The 10 (Audio2Face) step has not yet begun, so the eyebrows under the speech are only ours. They will remain necessary after it: voiceover of the original through Audio2Face does not go.

**What has changed against the above points.**
- **Squinting at a smile is already there.**  `S_FRIENDLY` expression in the profile from the very beginning moves `cheekSquint` and `eyeSquint`, and the fake smile when breaking a lie, the squint is cut off (PR #1129). The rule "squint – share of a smile" is only necessary for the Audio2Face track, so it goes one step further 10.
- **The question does not raise eyebrows to the end of the sentence - in Russian.** General question in Russian (IR-3) gives a sharp rise in tone on the percussion syllable of the main word and a fall after it, rather than a rise at the end, as in English. Therefore, the rules for punctuation marks will not: eyebrows go after the tone itself, and the question turns out itself.
- **Tone counts the engine, not the server.** Every voice in the game passes through `LipSync::Track`: the Inworld (`append`) and the sound of the original (`fromSound`). There is also considered tone, next to volume, the same step 10 ms. Server and protocol are not changed. The player’s voice in the engine does not sound, the hero has no eyebrows for his speech (as well as lips, to step 10).

**1. Tone of voice.** For every step 10 ms `Track` stores the main tone "or no voice".
- The method is YIN (de Cheveigné, Kawahara, 2002): the difference function on the window around 30 ms threshold of non-periodicity, clarification by parabola. It's the standard for speech: cheap, few octave errors.
- The sound first thins to 8 kHz: the tone of speech is enough, the score falls at times.  60–400 Hz Range, Gothic Voices Mostly Male.
- The tone counts when a piece of sound comes in, not in the frame.  Inworld stream comes twice as fast as speech, the sound of the original - the whole, so the tone is already known for the syllable ahead.
- The tone is taken relative to the voice of this line: halftones from the median of her voiced steps. That's how bass and high voice work.

**2. Eyebrows of the speaker.** The layer in `FaceRig`, only at its head.
- **Accentuate** — syllable, where the tone rises by several halftones for 100–200 ms and the voice is loud. On it, the eyebrows go up (`browInnerUp`, `browOuterUp*`), starting around 0,1 from the syllable to the syllable, like gestures of the upper face.
- **Not every accent:** between rises – pause, probability of NPC grain and line. According to Cavé, eyebrows are accompanied by tone rises often, but not every syllable.
- **In the mood:**  `angry` and `hostile` stress lowers the eyebrows instead of raising (`browDown*`): this is how the word in evil speech is emphasized.
- **Doesn't argue with the rest of the layers:** during the eyebrow gesture (`flash`, `doubt`, `frown`, `squint`) and the upper face breakthrough, the layer is silent. The sum with the expression, like everything in `FaceRig`, is cut to 1.
- Thresholds in halftones, strength, pauses and probabilities - limiters. We pick them by clip, not by numbers.

**3. The face of the hearer.** While the other one is speaking, `TalkGestures` is already nodding in words (`heard`).
- Sometimes a flash of eyebrows smaller than usual is added to the nod (`flash`).
-  `friendly` mood is sometimes added with a half smile, the same recipe as `S_FRIENDLY`, about half the strength, on 1–2 s a slimming, slimming, and slimming.
- In `angry` and `hostile`, the listener’s face does not smile, and sometimes frowns short `frown`.
- Rarely: no more than once every few seconds, the face does not respond to every word.

**Who's doing it.** This Face and His Time is a Visual Work: Claude Performer on Opus, Review Claude. Two tasks in turn, they share files: first the tone and eyebrows of the speaker, then the face of the listener.

**Done:** points 1 and 2 — PR #1214,  `brows-1` video received by user 2026-11-11 ([stepbook 5](engine-plan.md)).  3 - `listen_face` layer and NPC nod on speaker accents, clip `listen-1` (2026-11-12, [stepbook 5](engine-plan.md)); user-accepted 2026-11-12 (PR #1227). Plan completed.

**Acceptance -- clips, by eye:**
- "says a long line" - the voice of the original and the voice of Inworld: eyebrows go with intonation, not on every word;
- "asks:" Russian question with a rise on the main word;
- "Anger -" the stresses lower the eyebrows;
- "Listen" – the face responds with nods, eyebrows, and a half-smile, but not every word.
