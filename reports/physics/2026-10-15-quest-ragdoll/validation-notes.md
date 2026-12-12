#  NPC people return after dangerous KO

 1 Point 3 corrected by 15 October 2026 revision. Protection is on by default. Disconnection: `[GAME] ragdoll_quest_guard=0` or Marvin `toggle ragdoll_quest_guard`.

Living NPC people, except the hero, remember the last stable dry position and direction.  KO is a drop below this point of more than 1000 cm or the body entering the water. When lifting, NPC returns to the point and is held there until the animation is over. Water under a dry solid support does not cause a return. Monsters and hero excluded.

Previous `setRagdollDown` test of immortal bypassed the real damage: immortal does not lose HP and thus does not stun the game. Now positive cases use mortal and ordinary `takeDamage`: HP 2 → 1, unconscious state without death, then physical impulse. Point, cause and uncompleted return are still stored in a separate optional record NPC; old saves are compatible.

Build, `check-physics`, `check-ragdoll` — **PASS**. [Test setup](../../../scripts/bench/immortal-return.bench) — **6/6 PASS** after correcting the selection of the hero in the test bench itself. There was no third run.

| Chance | Result |
|---|---|
| Deadly, cliff: fall 1012,31 cm | One return, error 0 cm |
| Deadly, water: drop 710,04 cm with immersion | One return, error 0 cm |
| Safe KO | No refunds |
| Deadly, defenses off | No refunds |
| Hero and troll | No point, mount and return |

All four of them KO confirmed true damage HP 2 → 1No death, no complete end of the ascent, no native-bodies and incomplete transitions. In two positive cases, save/download saved the point and pending return. The time of the step in this run was not recorded and the criterion for this edit is not. Raw data remains in local `data/physics/stage3/quest-return-review/`.

[Initial video booth, 18 seconds](quest-return.mp4) physical return and lift with forced KO; it's not a new test of real damage. Total `m5b` is launched once after the entire patch chain.
