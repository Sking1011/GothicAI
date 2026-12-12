# Standing hero with gun slides down the slope

2026-11-03. User: On rough ground, the hero with a weapon in his hands slides down while the animation of breathing plays, and it looks strange.

## Freeze to the right

 `scripts/bench/armed-idle-slide.bench`, Ryzen, `CharacterVirtual` booths included. The hero test benchs 8 with no input on the slope of 22,6° at `BIGCROSS` (selection `character idle hero steeper`).

| Stand | Animation | The root is swaying (`hasMoveTr`) | Demolition per 8 s |
|---|---|---|---|
| weaponless | `S_RUN` | no | 0 cm |
| kulaks | `S_FISTRUN` | yeah, just in height | 0 cm |
| one-handed | `S_1HRUN` | yeah, ~0,16 cm per frame by X/Z | **100,2 cm** |
| double-handed | `S_2HRUN` | no | 0 cm |
| bow | `S_BOWRUN` | yes | **100,9 cm** |
| double-handed 17,2° | `S_2HRUN` | no | 0 cm |

Demolition rate around 12,5 cm/s, downhill. Probably the same demolition ruined the test bench `hero-balance` (#827): the hero shifted to 114 sm 30 shot-off.

## Reason

- `Animation::AnimData::setupMoveTr` (`animation.cpp:702`) includes the transfer of the root in motion, if the root in at least one frame has gone beyond 0,4 cm.  `S_1HRUN` and `S_BOWRUN` struts have roots that sway when breathing. The shift per cycle is zero, but per frame - no.
- `MoveAlgo::implTick` it only zeroes the shear vertical (`movealgo.cpp:332`) and transmits a tiny shift to the controller X/Z.
- `CollisionWorld::VirtualCharacter::move` (`collisionworld.cpp:1218`) includes "resting" friction only at strictly zero shift. Friction is a projection of the step of gravity on the normal support. Otherwise, Jolt gets a full step of gravity, and its frictionless contact solver adds each frame to a downhill velocity. Hence, about g·dt·sin θ·cos θ ≈ 12 cm/s at 30 FPS. The amount depends on the frame rate.
- The same condition `displacement==0` marked standing on a moving support (`idleSupportMotionObserved`, `collisionworld.cpp:1256`).

## How other projects solve this

- In character controllers (Unreal `CharacterMovementComponent` walking mode, Jolt controller by prescription from examples), the character standing on the passable floor does not slide down it from gravity. Gravity acts in a fall and on slopes steeper than the limiting.
- We already have this rule for peace without shifting (editing 2026-10-16, `character-virtual-fixes.bench`). It should be extended to a standing character whose root is swinging animation.
- Pitfalls:
  - do not remove the swing of the root: it is visible in the pose;
  - slip away steep-side (`Slide`);
  - not touch walking, steps and falling from the edge.

## Approach

`MoveAlgo` tells the controller that the character is standing: body at rest (`BS_STAND`, no melee assist step), shift - only rocking the rack. On a support on a passable slope, the controller then applies the same rest friction as at zero shift. The same applies to the mark of standing on a moving support. The shift from the root swing is still transmitted, so the posture and appearance do not change. Walking, attacking with step, rolling, steep slope and flight go the same way.

## Acceptance

-  `armed-idle-slide` test bench: each rack on 22,6° and 17,2° slides no more than on 2 cm per 8 s (root swing within the cycle is permissible). Without a gun and with a two-handed hand 0.
- Same for a NPC person with a one-handed and bow removed.
- `character-virtual-fixes`, `character-virtual-slopes`  `character-virtual` gives the same results: calm, slipping on steep, routes.
- The user takes the video: the hero stands with a sword and a bow on the slope of 10 with before and after.

## After editing

`MoveAlgo::implTick` ( `virtualWalking` branch) transmits the controller the flag "stands": `BS_STAND`, zero pitch of the melee assist, state not `Slide`. The flag goes through `DynamicWorld::NpcItem::moveVirtual` to `CollisionWorld::VirtualCharacter::move`. There, rest friction (projection of the step of gravity on the normal support, including `initialIdleGravity`) and the `idleSupportMotionObserved` mark act on the support of `OnGround` if the shift is zero or the character stands. The shift from the root swing is transmitted as before. On a steep slope (`OnSteepGround`) and in the air - the former gravity. No Settings Flag: This is an error correction.

 [`armed-idle-slide`](../../../scripts/bench/armed-idle-slide.bench) booth rewritten: new `character idle weapon fist|1h|2h|bow` team issues and removes weapons to current `character idle` actor (hero or NPC) without animation switch; the video is shot by `cam world 320 70 230.868` – a camera across the slope of `steeper`, then `cam hold`. Demolition horizontally beyond 8 s, Ryzen, both runs - the same test bench. "Before" - `origin/main` 4f0c45d9e with the commands of the test bench without editing physics (otherwise NPC can not be armed with the same hero).

| Actor, slope | Stand | Do, sm | After, sm |
|---|---|---|---|
| hero, 22,6° | weaponless | 0 | 0 |
| hero, 22,6° | kulaks | 0 | 0 |
| hero, 22,6° | one-handed | 92,82 | 1,44 |
| hero, 22,6° | double-handed | 0 | 0 |
| hero, 22,6° | bow | 92,51 | 0,30 |
| hero, 17,2° | weaponless | 0 | 0 |
| hero, 17,2° | kulaks | 0 | 0 |
| hero, 17,2° | one-handed | 35,63 | 1,34 |
| hero, 17,2° | double-handed | 0 | 0 |
| hero, 17,2° | bow | 36,21 | 0,24 |
| NPC `BDT_1013_BANDIT_L`, 22,6° | weaponless | 0 | 0 |
| NPC, 22,6° | kulaks | 0 | 0 |
| NPC, 22,6° | one-handed | 92,82 | 1,44 |
| NPC, 22,6° | double-handed | 0 | 0 |
| NPC, 22,6° | bow | 92,51 | 0,30 |
| hero, 22,6°, clip 10 s | one-handed | 115,78 | 1,25 |
| hero, 22,6°, clip 10 s | bow | 116,25 | 0,48 |

Residue to 1,4 cm is the position of the root in the rolling cycle of the rack at the time of the shot, not demolition: it does not grow from 8 to 10 s

Results of the audits:
- `character-virtual-fixes` on the branch and on `origin/main`: hero's peace and NPC on `gentle` and `steeper` — 0 sm 3 s  63,26 cm for 4,8 s, same as.
- `character-virtual-slopes`: demolition 13,5° — 0,25 see 24,5° — 0, 49,4° — 0,81 cm;  53,4° hero moves to 255,08 cm, NPC - to 344,25 cm in `S_SLIDEB`. All numbers are consistent with `main`.
- `gothic-physics-contract`:  `testCharacterVirtualStandingSway` is the new 22°, shift 0,15 cm/frame over X and Z sinus with period 2 c 8 with 30 FPS: with the flag "standing" 0,0000 cm, without the flag 90,79 cm as (on the flag `main`). The remaining checks of the contract were unchanged.
