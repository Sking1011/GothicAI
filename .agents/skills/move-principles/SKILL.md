---
name: move-principles
description: Evaluate character movement from GothicAI frames or clips. Select poses and variants and assess support, weight, rhythm and silhouette.
---

# Principles of progress

For Kimodo or key postures, describe the phases of movement, support and weight transfer. In the evaluation, compare the neighboring frames in each phase and at transitions. Tell me where the flaw is seen and when it starts. Use BIP01 for the measurement of clips [own-animations](../own-animations/SKILL.md).

## Gothic frame

- **People are heavy and standing on the ground.** A mercenary in armor with iron in his hand, not an acrobat. Weight is more important than spectacle.
- **Like life.** The body does not shrink or stretch, does not spring, postures do not exaggerate beyond what a person can. Readability is given by pace and silhouette, not exaggeration.
- **Blows are slow and readable.** Gothic's 1H strike lasts 1,2 s The player has time to see the swing and respond - this is the battle.
- **Skill is seen in motion.** The beginner is clumsy, the fighter is clean, the master is economical. Difference in pace and lift, the move remains the same.
- **Looking from the back.** Camera after hero, so the silhouette is checked from behind and in three quarters, not just from the side.

## List

For acceptance, see the Blender sheet (side, front, three-quarters) and the game double on 1× and `slowmo 3`. When analyzing the submitted video, evaluate only the available phases and angles. Missing moment: note not "visible".

| № | Principle | Question | Where to look |
|---|---|---|---|
| 1 | **Zama** | Do you see before the action that it will be? The body first goes in the opposite direction: squat before rolling, withdrawal of the sword before the blow. The stronger the action, the longer the stroke | first-frame; `envelope.py`: to 10 % of the path around 0,20 s |
| 2 | **Weight** | The movement comes from the pelvis: the pelvis, then the chest, then the head and hands? Acceleration and stopping smoothly? Heavy armor takes longer to lift, not slower to start | `timeline.py`; acceleration and peak against accepted moves |
| 3 | **Doogie** | The spear, hand, pelvis and head go in arcs without fractures? Straight and broken read like a robot | post-post; `scan.py` |
| 4 | **Dogon** | After the body stops, the sword, free hand and head reach the 2–4 frame later? Nothing freezes in one shot with the whole body | last-frame; double `slowmo 3` |
| 5 | **Rhythm** | Phase of different lengths: slow, fast, slow? The main pose is held by the 2–3 frame so that it can be read? A steady pace is a lack of rhythm | `timeline.py`, keynote `--warp` |
| 6 | **silhouette** | In the main poses (swing top, hit, lower point) behind and in three quarters: the sword is not hidden behind the body, arms and legs are separated from the body, from the foot to the tip one line? | three-quarter leaf and front; play-shot |
| 7 | **support** | Does the support point remain in one place relative to the ground from staging to separation? You can see the weight shifting to the other leg? Is the body not falling down? | side-sheet; `feet.py` |
| 8 | **Level** | Do you see the level difference? Beginner: Excessive movements, wide, get up longer. Master: In short, the sword is always ready | `levels_bench.py`: three levels |
| 9 | **Sword** | Blade leads the edge of the path? By the end of the evasion, the sword and the eye are back on the enemy? | blade-leaf; finish |
| 10 | **A thousand times** | Is there a quirk that will start to annoy on repeat: a thrown leg, a nod of the head, a flap of the hand? The more often the move is played, the calmer it is | double-double |

Camera, particles, stop frame and sound evaluate separately from the clip.

## Outcome of passage

For a complete analysis, attach the table "No | | principle yes, no or no | frames | what to offer to the list of flaws". For the question of one moment, withdrawal and frames or timecode are enough.

- **"No" is a point for the user, not an edit.**  `own-animations` only confirms the. Add a item to the list of flaws marked "view" and suggest edits: time through `--warp`, posture through `fix_layer.py`, or another sample Kimodo.
- **First, look for the cause in the sample.** Swim, arcs and weight almost always come from Kimodo. If they are not in the sample, the edit layer will not create them: take another sample or add a key to the request.
- **The principles do not cancel the user's eye.** The move is taken by the user on the roller. The list is needed so as not to show the move that you see the weak.
- **Clips of the original temporary.** Don't polish them on this list.
