# Dataset audit and selection view — stage8-combat-v6

Date: 2026-10-14T08:45:05.920067+00:00. Source: `/home/kaifat/gothic-ai/body/data/stage8-combat-v6`.
This is a diagnostic data audit before completing the training; he doesn't change preregistered gates. Full SHA, episode IDs source, class weights, and contexts are in the [audit.json](audit.json).

Parent contains a 144 episode. Selection view contains 135: 112 train, 8 fresh eval, 7 stored by test and 8 OOD. Isa eval removed 9 previously legacy-episodes. The range selection uses only seed 223/227, both physical side and open/near_wall, with a continuous state at real boundaries actor/epoch/generation. Test/OOD not participate in the selection.

All the binding checks have passed. Normalization is calculated only by train, contains exactly 184 feature and 52 892 train surveillance. The list of train episode IDs matches the dateset; parent  child uses the same normalization by byte. New genuine teacher labels after causal alignment: approach 183, turn 67, front attack 158 and by 24 for strafe left/right and wait 200/300.

| Action | Train labels | Fresh eval labels |
| --- | ---: | ---: |
| approach | 374 | 67 |
| turn_to_target | 93 | 23 |
| strafe_left | 58 | 0 |
| strafe_right | 61 | 0 |
| jump_back | 25 | 0 |
| attack_front | 205 | 59 |
| attack_left | 36 | 0 |
| attack_right | 55 | 0 |
| block | 37 | 0 |
| wait_200 | 75 | 8 |
| wait_300 | 49 | 0 |

Total train — 1 068 tags, fresh eval — 157. Seven classes are absent fresh eval; fixed macro F1  11 has an upper limit of 4/11 ≈ 0,363636, even if the classes are classified perfectly. Fresh eval does not measure block, bounce, side attacks or maneuvers. Train block=37 and jump_back=25 not grown up v9: New full-length battles have not produced any confirmed primary defense label. Balancing leaves jump_back weight 3,884, block 2,624, front attack 0,474; the presence of large weights does not replace new protective examples.

 24 has new primary train combats 806 of the physically permissible periodic ticks: 408 tagged and 398 without loss-label. The last 260 they don't have a team 138 have a command without a confirmed label. Among the unlabeled states of 236 — incoming attack outside of w-range, 46 — incoming attack inside w-range.  8 primary eval combats, respectively 180/142/38;  3 incoming attack states within w-range are not marked.  15 eval tags are also used native opponent.

The calculation is based on immutable approved records, exact observation_seq for scripted primary and usable_for_bc transition; SHA manifest/records indexed. Physical eligibility doesn’t mean every tick was the last available shot on the team: initial/cadence rows could also be left without a command. But the rule teacher does not intentionally choose to act upon incoming attack outside w-range with focus5; these passes cannot be converted into wait labels. Runtime chooses the permitted primitive in its eligible command boundaries, so behavior in such states requires separate verification after fixing the weights.

Forward verification both models were tested on dev-ubuntu: GRU p95 0.140443 ms MLP p95 0.119564 ms. Training and combat quality are not confirmed by this audit. Models, games and tests the audit agent did not run; test/OOD predictions  fresh-screen gameplay did not open.

| Tethering | SHA-256 |
| --- | --- |
| Parent dataset | `e0dcadc86555f3f110504ee84d0e2ef0e9ddc48d89308063f02e86bef0ab0313` |
| Selection dataset | `f75fdcb02ec9389bab77fac1ef2da661d5f48f61add36727a1a57c6ed3fbcfe6` |
| Selection profile | `e9c5ca6db72f21e81fd874826edb7714fa88be17c9efcaf0635425c56b7dc6d4` |
| Train normalization | `76fc89990193b087085787d0aada1cb4683db934a81be17cbf0bc51d96f459b6` |
| Engine compatibility | `d32850fa13f18bb877676e60e98c17872b1bddccf544e86c6e570a39a6fd36e0` |
| Frozen stage8 config | `506cae01813644e53acaf5d9124f887d4ebdab5e198a89e8ce07840b6778b9ac` |
