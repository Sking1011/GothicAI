# Motor v13: engine-check

All checks are done dev-ubuntu. This is evidence of the behavior of the engine and
transport; they do not give GRU or MLP a combat quality score or close the stage 8.
Models in these samples were not loaded, inference and training were not performed.

Runner SHA-256:
`cd8abf1364b736a2d961f3969316e73b99a04b39881f644bbc711550506a2a8c`.

Verified results:

- [Native parity, profile full](native-parity/headless-parity.json): seeds 17,
  29, 43;  294, 364 and 419 are ordered events; there's no discrepancy.
- [Realtime-sample](realtime-probe/summary.json): four-piece NPC,
  four separate animation streams, about 29,97 step/s, no catch-up
  after preparation, watchdog/terminal boundaries and 12 placements at present
  wall-wall. Model battles and service loads were not evaluated here.
- [Reproduction of loss of visibility](visibility-boundary-probe/summary.json):
  64 saved commands through the present API; the 1801 line of physics and
  animations to 7567 ms. The actual impact on 70 HP is saved and forced stumble
  at 360 ms. In the invisible purpose, decisions are forbidden; premature release
  no, visibility did recover at 7633 ms, four owners
  preserved. Reproduction ended after verification of recovery;
  this is not the result of a new 20-second model battle.
- [Compact reply](compact-reply-probe/probe.json): 10 check-ups
  runner with `--compact-replies`. /armed preparations remain unchanged
  RNG; after activation, only repeated RNG lines are reduced and
  `arena.initial_state`. Numerical data, masks, poses, HP and gaming clocks
  match; initial, activation and Terminal Answers.
- [Combat API](faults/body-api.json): 37/37 scenario, `status=complete`,
  `full_stage4_evidence=true`, `issues=[]`, native parity match.
- [Resolver](resolver-tests.json): 12 sets, 2534 approvals. JUnit:
  [compact reply — 10](tests/compact-reply-tests.xml),
  [final evaluation — 49](tests/final-evaluation-tests.xml); no mistake.

[Independent reading summary](native-summary.json) re-excrete API37,
eight-five visibility boundary ten compact reply preserved
source logs with accurate frozen reader modules. API-comparison
after the usual serialization of JSON, which converts integer keys
line-line. Native results and source journals have not changed.

Full reports and journals are kept in
`/home/kaifat/gothic-ai/body/data/stage8-motor-v13/` on dev-ubuntu.
Large realtime/visibility reports are presented here by compact extracts;
each contains the path, size and SHA-256 of the full report. Manifest-files saved
near. Weights, binaries and large journals are not copied to the repository.
