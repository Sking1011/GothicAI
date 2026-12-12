# Arrow pulse and active body - step 3, point 3

2026-10-15. **PASS.** Build, `check-physics`, `check-ragdoll`, game booth and e2e `m5b` (14/14) passed.

The arrow transmits the impulse to the bone of the already selected hit. For a living NPC, the affected arm or leg chain becomes dynamic; the real Jolt motors bring it back to animation. The pelvis remains kinematic, the normal capsule and the game movement of NPC are preserved. After the reaction is attenuated, the parts are again kinematic. In KO or death from this hit, the delayed impulse is received by the lying body exactly once.

Included by default: `[GAME] arrow_physics=1`; shutdown - `arrow_physics=0` or Marvin `toggle arrow_physics`. Live reaction operates in the radius of the bodies `living_bodies` — 20 m. When you turn off, you have to keep the old one flinch. The displayed physical posture is stored separately from the usual animated pose, which is used by aiming and game rays.

[Test setup](../../../scripts/bench/arrow-reaction.bench): **7 in the case of 8, the actual hits**. Checked off mode, weak and strong arrow in the shoulder, leg, repeated hits, KO and death. The pulse is calculated as the mass of the projectile 80 g × actual velocity: weak/full tension was given about 2,81/4,01 N·s and peak weight **0,351/0,501**.

| Chain | Peak local deviation of the physical body → the last active value |
|---|---:|
| Shoulder, weak punch | 52,31° → 10,78° |
| Shoulder, full of tension | 40,48° → 11,21° |
| Leg | 52,78° → 17,82° |

Angles measured relative to conventional animation. Recovery by motors tested by **up to** final transition to kinematics; then the deviation disappears. NPC stays alive and restores balance with the usual wobbling animation. Maximum step of the root - 12,49 cm, without teleportation. Number of parts - 24, the number of bodies of the world in living NPC is constant: 7168. Both removals return it to the 7144.  KO and death delivered on one pulse, no take. KO for this check is forced to be switched on by the test bench after this hit before the physical transition; lethality.

Bench full pitch `CollisionWorld::tick`, average / p95 / maximum **ON 0,320 / 0,684 / 1,986 ms**, OFF 0,210 / 0,258 / 0,403 ms. Positive steps of the same booth are measured; A separate FPS series has not been launched.

 `aim.bench` and `manual-aim.bench` are removed by an old binary, then repeated with a new build. **All 47 outcomes and zones matched** (4 + 43), squat-free. Continuous animation and time numbers are not included in this criterion. Complete regression has not started.

[Video, 18 s](arrow-reactions.mp4): off mode, weak / full tension in the shoulder, leg. Raw frames, matrices, CSV and logs remain in `data/physics/stage3/arrow-reaction/`, not included in the commit.


### PR #67,  7 remark: chest hit

Added eighth `chest` case: Real arrow picks SPINE2 conventional primary hit. The first run without production-correcting found sagging of the upper body  52.337° / 78.104 maximum cm reset left 13.014° / 10.803 cm. Relative recovery criteria alone were not enough.

Correction limits dynamic breast response to selected branch SPINE; the head and hands are performed by ordinary animation. The joint is only on for the dynamic daughter body, so the kinematic shoulders/neck do not anchor SPINE at multiple points. Direct hits to the head, arm and leg retain the previous chains. Force, torque, motors frequency, primary queries and root movement unchanged.

Second, final run of eight cases — PASS. At the same pulse 4.01098 Ns, the SPINE2 response was 13.165° → 0.1608° to reset; wet displacement of active bone 12.210 → 0.00884 cm. Head and both hands remained kinematic: maximum error WORLDPoses regarding the last completed animation 0.004151 cm / 0.000789°. Comparison with completed pose takes into account the regular transfer of the animation target to the following physics step; parental basis does not hide sagging. Native body count 7168 stable, parts of the riga 24; maximum step of the root 12.243 cm, the path 43.790 cm;  purekin return confirmed. OFF, weak/strong shoulder, leg, repeated, KO and death also PASS.

`Gothic2Notr`, `check-physics`, `check-ragdoll` — PASS. Native chest-contract 3 Ns measure the turn SPINE: 0.15826° → 0° up to reset; head, arms, pelvis and legs retain the exact world animated pose.  constrained pivot, the bone beginning displacement is not a correct measurement of the rotation; observability checked in degrees (>0.1°), starting-point recovery-criterion 0.65*peak+0.05 preserved. Total guard 50 cm does not apply to active parts, native80cm/control0 common2cm push pass.

Raw runs: `.bench/review67-chest-before`, `.bench/review67-chest-after`. Reproduction: `scripts/bench.sh arrow-reaction`, then `scripts/arrow_reaction_compare.py functional`. No new aim/FPS/full-regression series has been launched.
