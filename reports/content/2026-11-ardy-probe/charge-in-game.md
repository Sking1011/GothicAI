#  ARDY charged kick in game

2026-11-15. Continuation [shock-test](README.md#strikes-on-our-key-positions-2026-11-09). There ARDY lost to Kimodo by dropout, but the refinement on its samples was not tried and in the game his shots were not watched. The author doubted: a faster human strike for a game may not be a disadvantage.

## Goal

Show the author a charged ARDY kick in the game next to the received Kimodo kick and answer two questions with numbers:
- is the game a quick brush as a flaw;
- what is left of the feet after the finishing.

The verdict is given by the author on the roller. Numbers are limiters.

## Work completed

1. **Samples.** Best ARDY samples from the sample (`strikes/picks.json`): `charge_windup_c2-2/02` swing, `charge_hold_c2-2/03` retention, release `charge_release_c2-2/06`. All three were screened out.
2. **Conclusion.** Same [`finish_set.py`](../../../scripts/content/anim/finish_set.py) and the same parameters as the hits ([`strikes-finish.json`](../../../scripts/content/anim/strikes-finish.json)): phase time, hand time, fixing and turning the support foot, lifting the dragging foot, joints of swings → release. Only the source has been changed. Refining Kimodo samples with the same code coincided with the byte-byte records installed at all three levels.
3. **Test content.** Two copies of working content: one packed with Kimodo charge, the other with charge ARDY. Work Content Not Touched.
4. **Shooting.**  [`anim-strikes-look`](../../../scripts/bench/anim-strikes-look.bench) script, all take-level 1H (`HUMANS_1HST2`) master: side and back, game speed and slowdown ×4, Gothic's own kick next to it `T_1HATTACKL`. Mac, framed window 800×600  1600×1200. In each take, `animinfo S_1HRUN` prints a 21 frame - the master's rack.
5. **Before and after screening.** All 16 swing samples and 16 output samples of each generator are brought the same (master level) and measured again.

## Roller

`render/charge-kimodo-ardy.mp4`, 28 s, three columns: Kimodo | ARDY | `T_1HATTACKL` Gothic.
- 0–5 s - side, game speed: swing, 3 retention with, release;
- 5–10 s - behind, speed of play;
- 10–19 s - side, ×4: swing, gluing, end of retention and release;
- 19–28 c-back, ×4.

Gothic's punch is shorter: it begins with the release, then stands his last frame.

## Measurements

Master's level. Records - 25 frames / s, game doubles - 30 frames / s.

| Mera | Kimodo | ARDY | Gothic `T_1HATTACKL`: beginner / fighter / master |
|---|---|---|---|
| Release: brush at peak on record, m/s | 8,1 | 12,9 | 7,7 / 13,1 / 8,6 |
| Release: brush faster 8 m / s, frames | 1 | 1 | 0 / 3 / 1 |
| Release: brush speed in three frames at peak, m / s | 6,9 → 8,1 → 7,1 | 5,9 → 12,9 → 5,6 | fighter 6,4 → 12,7 → 13,1 → 5,8 |
| Release: brush at peak in the game double, m/s | 7,7 | 9,2 | master 18,4 |
| Release: Blade per frame turn, largest/medium of five fast, ° | 84 / 51 | 100 / 51 | 48 / 43, 78 / 56, 46 / 38 |
| Release: point at peak, m/s | 34 | 46 | 25 / 43 / 21 |
| Swing: brush at peak, m/s; frame-blade, ° | 8,0; 63 | 7,8; 61 | — |
| The jump of the position in the double (`anim pop`, the largest), cm | 26, clip-in | 57, high-pitch | 78, thrust-in |
| Support foot in double, release: p95 / largest, cm per frame; way | 8,3 / 10,8; 64 cm | 15,5 / 18,0; 122 cm | master 3,3 / 5,3; 10 cm |
| Support foot in double, swing | 2,0 / 3,7; 11 cm | 1,4 / 1,7; 4 cm | — |
| Support foot in double, hold-up | 0,08 / 1,2; 2 cm | 0,08 / 1,2; 2 cm | — |

How readable:
- **Brush and blade on the record** — node `BIP01 R HAND` and blade axis (−X of the `ZS_RIGHTHAND` slot) between adjacent recording frames, together with the stroke of the root.
- **Brush in the double** —  `an_hand_v` column of the magazine test bench: brush speed in the animation pose to IK. The game plays 25 frames/s recording on 30 frames, so the one-frame peak is smoothed out.
- **Support foot in the double** — engine rule: the weight of the IK foot support `plant` is greater than 0,9 in two frames in a row; sliding - the path of the ankle after IK on the ground between them. The path is the sum of steps greater than 1 cm.
- ** `T_1HATTACKR` Gothic** brush at peak 6,9 / 19,2 / 9,4 m / s  61 / 82 / 68° blade per frame.

## Screening before and after refinement

16 so, the "before" is the sample after the skeleton transfer, the "after" is after the generator `finish_set.py`. The feet are measured inside the course, without leads to the rack at the ends.

| | ARDY up to | ARDY after | Kimodo up to | Kimodo after |
|---|---|---|---|---|
| Release: Sample dropout failures | 14 — sword up again, 3 - slipping | — | 8 — blade in the floor, 5 - sword up again | — |
| The path is the path of the earth, and the path is the path of (the earth) | 59 | 10 | 41 | 7 |
| Release: turning a standing foot larger than 10°, samples | 15 | 5 | 12 | 4 |
| Release: sword up again (hand above "head - 5 cm" after wiring), samples | 14 | 10 | 5 | 3 |
| Release: brush at peak, m/s (median, scattering) | 13,8 (10,4–18,0) | 13,7 (9,4–16,9) | 9,3 (6,8–14,3) | 9,9 (8,1–13,3) |
| Release: Blade per frame, (° median) | 134 | 102 | 81 | 82 |
| Release: blade in the floor, samples | 0 | 0 | 4 | 5 |
| Smash: sample dropout failures | 11 — slip | — | 0 | — |
| The path of the earth, the path of the earth, the (path of the) | 10 | 10 | 27 | 6 |
| Swing: tilt of standing foot, (° median) | 53 | 15 | 53 | 15 |

**That I took the decor ARDY:**
- sliding of the feet in the release: 59 → 10 cm, as in the Kimodo (41 → 7);
- slack-and-shoot;
- part of the blade jerks in the release: 134 → 102° per frame.

**Remaining work:**
- re-raise of the sword after wiring 10 samples from 16. Six hands rises 27–48 cm above the head: this is the second stroke, the hand does not remove it in time. The selected sample does not have an ascent (−19 cm);
- speed of the hand: the fine-tuning does not change it.  Kimodo, after compressing time, all 16 samples are also faster than 8 m/s;
- slip in swing: 10 cm before and after. The threshold of fixing the foot `lock_speed` 1,5 cm per frame is selected for Kimodo, the foot ARDY creeps on 1,4–2,8 cm per frame and does not fall under it.

The retention of ARDY was screened out in all 16 samples, its failures were not removed.

## Answers to two questions

**Is a quick brush seen as a flaw.** By numbers, the speed itself is Gothic 12,9 m/s ARDY - It's a Gothic fighter strike (13,1 m/s), a `T_1HATTACKR` faster (19,2). In the game, any shot of Gothic in addition begins with a jump from the rack on 78 cm, the brush in the master's double - 18,4 m / s.

The difference between ARDY is not in size, but in shape:
- the entire peak - one frame: the brush behind 1/25 with passes 52 cm, the blade turns on 100°. Gothic fighter has fast shots three in a row;
- to peak ARDY around 0,1 with longer Kimodo holding a sword overhead, then chopping;
- in the double game peak smoothed to 9,2 m / s against 7,7 Kimodo, and the jump of the posture inside the release - 57 cm against 26.

At the speed of the game, I see the difference as a later and whiplash, not a breakdown. On deceleration ×4 one quick frame above the head is visible. The disadvantage or style – the author’s eye decides.

**What's left of the foot slide.** The sample selected in the release is larger than that of Kimodo, and another type:
- ARDY rearranges both feet at the time of impact (0,13 s) and again in return (0,2 s). The ankles are raised only by 4–7 cm, the engine considers the foot to be a support, and such feet pass through the ground 122 cm against 64 y Kimodo;
- Kimodo in the drop drags the back foot on the sock about 56 cm, the front step; in the return of the foot, walk in turn;
- gothic foot impact is almost worth: 10 cm.

In swing and hold ARDY worse Kimodo: 4 counter 11 and 2 against 2. On the stop frames of the stops, I don't see the difference between the generators, it's in motion.

## Reservations

- One piece of sample. Among 16 ARDY issues, two screenings were held; the second (`c2-2/01`) after the fine-tuning goes on the ground 0 cm, but the brush has 15,7 m / s.
- The parameters of the debugging are selected for samples Kimodo.  `--warp`, `--lock-speed` and ARDY keys were not selected.
- The film is shot through `ani` with one recording `T_1HCHARGEDEMO`. The logic of the engine charge (loop, while the button is held, mixing 0,1 with at the release entrance) the test bench does not check.
- ARDY-KR (the second version of the scales) was not presented or removed.

## A by-product

In the working content of the game (`~/.local/share/gothic-ai/content`, set `working-20`) clips of the charge are not `T_1HCHARGE`, `S_1HCHARGE` and `T_1HCHARGEHIT` lie only `content-staging/anim-strikes` and `anim-uses-1`. The hero’s charged punch requires all three clips, so in a normal game he is not played now. In this work, the side of "Kimodo"is a copy of the working content with a packaged set `anim-strikes`.

## Location

 `anim/2026-11-15-ardy-charge-ingame/` Warehouse, copy on Mac — `~/.local/share/gothic-ai/research/ardy-probe/ingame/`:
- `render/charge-kimodo-ardy.mp4` — roller;
- `fin-ardy/`, `fin-kimodo/` — three-level recordings, `ardy-finish.json` - set of refinement ARDY;
- `content-ardy-models/` —  `models` Test Content Folder ARDY;
- `strikes-pair.bench` — film-play; `hd-kimodo/`, `hd-ardy/` — stand-up;
- `pop/` — 32 the sample of each generator, `pop/table.json` - their measurements;
- `measure-finished.json`, `measure-takes-hd.json` — table note;
- `tools/` — `strike_measure.py` (records), `take_measure.py` (doubles), `pop_finish.py`, `pop_table.py`, `compose_pair.py`.
