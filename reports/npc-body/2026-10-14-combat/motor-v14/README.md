# Motor v14: native-checks and unsecured queue coverage

Runner SHA-256:
`ac2dfe85bc7dd255f08e3eff5502594f854241ee04985f698569f527d2652263`.

Results obtained from dev-ubuntu without models. They confirm the native mechanics
transport, but do not give GRU/MLP combat standings and do not close the stage 8.

Successful inspections:

- [Native parity, profile full](native-parity/headless-parity.json): seeds
  17/29/43, there are no discrepancies in ordered events, physics and animations.
- [Realtime](realtime-probe/summary.json): four-way NPC individual
  animation stream, about 29,97 step/s, watchdog/terminal boundaries,
  lack of catch-up after preparation and 12 options for wall accommodation.
- [Visibility boundary](visibility-boundary-probe/summary.json): reproduced
  64 team;  1801 physics/poses line to 7567 ms. The present is preserved
   70 HP and stumble impact on 360 ms; in case of loss of visibility, decisions are prohibited,
  early release is not. Visibility restored at 7633 ms, owners of four
  characters saved. It's a reproduction of the border, not a new model fight.
- [Compact reply](compact-reply-probe/probe.json): 10/10 check-up RNG
  in preparation, allowable reduction of active responses, immutability
  numerical state and complete terminal data.
- [Combat API](faults/body-api.json): 37/37 scenario,
  `status=complete`, `full_stage4_evidence=true`, `issues=[]`.
- [Resolver](resolver-tests.json): 12 sets, 2534 approvals.

**Priority queue coverage not passed.**
[Source pending-input sample](pending-input-probe-failed/summary.json)
collect 1508 diagnostic lines 61 BEGIN, 61 END and 1386 READ. Real
priority Recordings Before due tick — **0**. The audit is over
fault-fission; `source_collection_status=collected` means collecting the original
data, not a successful audit. This result is maintained as `status=failed`.
Violation of native order or admission restriction by this run is not proven.
[Four reader tests](tests/pending-input-tests.xml) passed, but not replaced
real case of taking command before tick.

[Independent summary](native-summary.json) re-excrete API37, visibility8
 compact10 with precision frozen reader modules. The results are consistent with
preserved; JSON- API keys are compared after normal serialization.
The original data was not rewritten, new simulations, tests and models were not rewritten
no reading.

Full reports and journals remain in
`/home/kaifat/gothic-ai/body/data/stage8-motor-v14/` on dev-ubuntu.
Large realtime/visibility/pending reports are presented here in compact formats
extracts with the path, size and SHA-256 of the original; manifest-files saved
near. Weights, binaries and big magazines were not copied.
