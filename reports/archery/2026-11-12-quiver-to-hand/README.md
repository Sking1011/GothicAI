# Knee in hand in shooting - study

2026-11-12. Branch `claude/quiver-reload` (PR #943). User suggestion to 3 recharge circle: "During shooting, push the quiver closer under the right hand ... when pulling the bow with one hand at the same time with his right hand he moves the quiver ... when walking the quivers from behind, and during shooting should be right at hand". Why it is necessary - section "Circle 3" [pilot-reloader](../2026-11-05-quiver-reload/README.md): the axis of removal from the quiver behind the back passes in 13 cm from the shoulder, and the hand on the removal breaks.

Game footage and sheets (Gothic content, outside git) are deposited in the vault: `anim/2026-11-12-quiver-reload-r3/`.

## Goal

- While the bow is removed, the quiver hangs as it is now: 50° behind the right side. The seat accepted doesn't change.
- When the hero takes out the bow, the right hand in the same fractions of a second takes the quiver by the ring and moves it waist forward, to the side. There he hangs while the bow is in his hands: in sight, on the step and on the run.
- When the bow is removed, the hand returns the quiver back.
- Reload pulls arrow from quiver at side. The path of the hand is shorter, the axis of withdrawal passes by the shoulder.
- All the archers: the hero and the NPC.

## 1. How is that

- **Belt seat.** In the High Middle Ages, quivers were worn on a belt, usually on the right thigh. "can be pulled forward comfortably by their heads" (Sachers, [Bow International](https://www.bow-international.com/?p=4827)). Other sources: [Wikipedia: Quiver](https://en.wikipedia.org/wiki/Quiver) and image counting in [recharge](../2026-11-04-reload-from-quiver/README.md).
- **Place and tilt adjust.** Knee on the hip "you can actually rotate… forward, backward, or bring it tighter or farther away from your bow" ([GoHunt](https://www.gohunt.com/browse/tips-and-tricks/archery/quiver-options-for-any-bowhunter)). The most popular for beginners is on the side, inclined forward: tails in front of the archer ([Improve Your Archery](https://improveyourarchery.com/buying-an-archery-quiver/)). The field quivers have arrows on the side of the thigh, tilted back so as not to interfere with the arrows ([KUIU](https://kuiu.com/products/archery-hip-quiver-ash)).
- **Trap.** The elbow is touched by arrows when stretched (forum [Rokslide](https://rokslide.com/forums/threads/quiver-on-your-hip.273803/)). We have an elbow when stretched at shoulder height, and plumage at the belt: does not interfere with.
- **A quiver that is moved by hand in battle.** No direct description found. This is the conclusion from two facts above: the seat on the belt is regulated, and the belt in a vagrant without a rigid attachment.
- **Games.**  KCD has quivers on its back for technical reasons, KCD2 is not known ([recharging](../2026-11-04-reload-from-quiver/README.md#2-how-other-games-decide)). Kolchana, who moves when snatched, in no game **foundless**.

## 2. What does G2 do while it pulls out the onions

Clip `T_MOVE_2_BOWMOVE` (`HUMANS.MDS`, 19 frames on 25 k / s, 0,76 s; removing `T_BOWMOVE_2_MOVE` - the same clip in reverse). Points from the pelvis, see: x to the right, y to the up, z to the forward.

| frame | right-hand | left-hand |
|---|---|---|
| 0 | 29; −6; 4 | −25; −3; −6 |
| 6 | 28; 1; 3 | −7; 28; −24 (behind the back, by the bow) |
| 10 | 25; 11; 5 | −24; 15; −27 |
| 14 | 21; 18; 22 | −35; 3; −11 |
| 18 | 2; 14; 26 | −28; 2; 20 |

While the left hand reaches behind the back behind the bow (frames 0–10, 0,4 s the left hand), **right-hand**. Then she goes forward. The window for the gesture is already in the clip G2: the hand in 20 cm in front of the quiver ring on 50° takes the ring, leads the quiver along the waist (arc about 20 cm) and lets go, and from the frame 10 goes to the bow, as in the case of the quiver G2. When removing the onions - the same in reverse order.

## 3. Where should he hang while the bow is in his hands

### Offline: the line of removal in the position of sight

Pose - `C_BOW_5` of 0, light skin. The place is set by the angle on the belt from the right side back (minus - forward) and the slopes of the bottom. Measurements: gap of the line of withdrawal (arrow to the end drawn) to the shoulder joint, body and head; pipes - up to the thigh (capsule, roughly); path end-to-end bow-out. Script and table - in storage, `scan.py`, `scan0.json`.

| place | shoulder-to-shoulder | corpus | head | hip | shelf-high |
|---|---|---|---|---|---|
| now: 50° back, bottom back 20°, out 8° | 15,4 | **−5,3** | **−1,3** | 3,6 | 72 |
| 0° (sideways), same inclinations | 21,1 | 6,4 | 9,5 | −1,2 | 73 |
| 10° forward | 23,7 | 7,6 | 11,3 | −1,3 | 73 |
| 20° forward | 26,3 | 8,7 | 13,0 | −1,5 | 72 |
| 40° go out 16° | 30,3 | 9,1 | 9,6 | 0,3 | 63 |

In place on the side, the line moves away from the shoulder on 6–11 cm further and out of the body and head. The swelling of the former was the. The coarse capsule touches the thigh on 1–1,5 cm; in the game, he is given a recoil (below).

### Game: booth `quiver place`

Stands – `aim-places.bench` and `run-places.bench` on storage; quiver-side-point deviation off. Light skin, onions `ItRw_Bow_L_01`, Mac. Touchage - `qv_leg`, `qv_armor`, `qv_arm` (see in the tube); returns - `qv_swing` (limit 12°).

| place | sight | bow-step | bow-running |
|---|---|---|---|
| Current, 50° | no touching | no touch, recoil 0,4° | **leg in tube 4,2 cm**, yield 11,9° |
| 0° | yield 1,2° | no touch, recoil to 3,9° | no touch, recoil to 3,9° |
| 10° | — | no touch, recoil to 10,2° | no touch, recoil to 7,2° |
| 20° | yield 12° | **maximization** | **limit** |
| 30–40° | yield 11–12° | — | leg 0,5–2,6 cm, at limit |

Eye (leafs `aim-places.png`, `run-places.png`):
- **0° and 10°.** The quiver hangs along the right leg on the side, arrows at the hand.
- **20–40°.** The quiver lies across the thigh in front, his leg presses back.

### Offline: Reload clips in a new location

This is a 3 circle generator with old keys, only the quiver in the new place, without turning to the line.

| place | wrist | elbow | forearm | hull-to-hull |
|---|---|---|---|---|
| 50° (now, without a turn) | 74 / 80 | 148 / 147 | 7,6 / 5,5 | **−5,4** |
| 0° | 74 / 76 | 144 / 145 | 15,3 / 15,4 | 7,3 |
| 20° forward | 74 / 76 | 143 / 146 | 14,5 / 15,5 | 9,1 |

(0 step 2). The keys to the approach to the quiver are designed for a place behind the back. So the elbow folds now on the approach (0,17), and not on the removal, and the hand goes faster than necessary. The keys will have to be rebuilt.

## 4. What Engines and Tools Can Do

- **`Quiver`** (`graphics/mesh/quiver.*`). Place - one, `Around` 50°: the ring is pushed back by armor in the position of anchorage (`fit`), recoil - turn around the ring to 12°, ground, deviation in the sight (`lift`). There is a test test bench (`quiver place`), but there is no second place in the game. **Need to:** two seats (without bow and bow), each with its `fit` on armor, and moving between them along the waist, guided by a gesture. Land and Recourse Work Anywhere.
- **Deviation in sight** (`lift`, step 1b) and turn the quiver to the line of removal (`ReloadTurn*`) were needed because the axle behind the back was running through the side. On the side, the line is clear. They can be left in stock or removed – this will be decided by measurements after moving.
- **Right hand gesture.** No clip of his own. Approaching the way, like a recharge: IK brush in the engine over the `T_MOVE_2_BOWMOVE` and `T_BOWMOVE_2_MOVE`. The brush goes to the ring of the quiver, leads it, releases it and smoothly returns to the clip G2. So NPC and the hero are the same, and the ring is taken alive, taking into account the armor. There's a two-boned IK  `twoBone`. He has a trap found in the 3 circle: the plane of the fold is taken along the current brush, and with a large shift of the target, the elbow is thrown over. The elbow tip should be taken from the middle of the hand.
- **Recharge generator** (`reload_quiver.py`) after a 3 circle, he holds his wrist, elbow and twist. He needs a new quiver in `reload-quiver.json`: a side seat, no turning to the line. We need new keys to approach and take out.
- **Stand and railing.** You need columns of the place of the quiver on the belt (the angle of the move), gesture (the hand at the ring, the miss) and `rq_wrist`/`rq_elbow`. Touching the hand with the trumpet during the gesture measures `qv_arm`.

## 5. Approach

1. **A place with onions: 0°** (right sideways,)the tilts of the former. This is a recommendation, the decision is up to the user. Argument: the pull line is clean, running and step with a bow without touching, recoil to 4°, quiver under the hanging hand.  10°: on 2,6 cm further from the shoulder, but the recoil to the upper arm 10°.  20° and beyond, the leg is pressing all the time.
2. **Engine, quiver.** Second place and moving up the belt (angle on the belt, ring on `fit` of both places). While the gesture is not completed, the quiver moves itself in the frame window 0–10 snatch; gestured.
3. **Engine, gesture.** IK the right hand to the ring over the snatch and remove the bow, the entrance and exit smoothly. The move comes after the brush.  NPC 's got it, too. Elbow hint for `twoBone` in gesture and in recharging take from the middle of the hand.
4. **Recharge clips** side-wise. Keys to approach and take out new ones, turn to the line — 0. Deviation in sight - by measurement.
5. **Test setup.** Grab and remove bows from front-right and back-right (2× slowdown), running and step with bow, recharging three stages. It's like, "was | became.".

## 6. Acceptance

- **The user's eye on the video "was | became":**
  - snatching and removing the bow: the hand takes and leads the quiver, and not the quiver rides itself;
  - run and bow-step;
  - reloading: the hand bends in the shoulder and elbow.
- **railing.** These are limiters, not targets:
  - wrist-in-game 80°elbow no more 145° (G2 — 72° and 138°);
  - hand during gesture at the ring, miss to 3 cm;
  - touching the quiver with a leg and hand in running no more than now (foot 4,2 cm);
  - effluent case head;
  - the 2 reload railing is no worse;
  - the price of the quiver in the frame is the former.

## 7. User decisions

- Place of quiver with onions: 0° (side) or 10° forward.
- Do you make a gesture with your hand immediately or first the quiver moving itself, and the gesture the next round.
