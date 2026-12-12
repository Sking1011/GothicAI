# Guard wait: check-out dev-ubuntu

**74 passed, 0 failures, 0 errors, 0 skipped.** Three files checked:

- `scripts/tests/test_body_runtime_delivery.py`;
- `scripts/tests/test_body_policy_diagnostics.py`;
- `scripts/tests/test_body_policy_load.py`.

The checks cover the expectation of actual native guard after confirmed `target_invalid`, the retention of failure and numerical history recovery only on new periodic observation, native handoff without success credit, waiting restriction and failure in case of context mismatches. Simulations and real model forwards were not performed; results do not yield quality or selection credit.  handler testing in this arena remains a separate stage.

The run is made from the new snapshot `~/gothic-ai/body/data/stage8-guard-wait-v1`, under the general `body-simulation.lock`.  SHA manifest 32 files saved before launch; everything 15 actually imported project modules coincident snapshot. Frozen Gate11 unchanged.

Actual limits: CPU 200%, Memory 6 GiB, Tasks 128, Nice 10, `CUDA_VISIBLE_DEVICES=''`. Pytest took 0,18 s; complete process - 0,33 s, max RSS 55 920 KiB. The state and PID of the four secure services are the same before and after; GPU memory — 19 011 MiB both-shot.

[bindings.json](bindings.json) contains the original manifest, actual module bindings, cgroup/resource/service receipts and SHA JUnit/logs. The complete receipts source is stored on dev-ubuntu along the paths specified in JSON; raw game journals and the weights didn't copy here.

- Snapshot manifest SHA256: `cd19e5a89b2feda186163ca62d722b1b064cef61b959ecc6652a7283e080f1f5`.
- JUnit SHA256: `2fdaf2dc1dee1f7eae90d1ade1d4ace1d1613b0bdd548b754fce2d1e06defdfe`.
- Compact bindings SHA256: `8dfa87cd4efd5eb6829e1ba415d82ffa2f1b6ad9f9a4317f91e0ccc92811e76c`.

After a separate read-only audit, it was found  load-loop at guard hold bypassed paced `env.step()` and could repeatedly make empty drain. Correction and additional loop test checked in separate [guard-wait-v2](../guard-wait-v2/README.md).  v1 snapshot and its **74 PASS** result are saved.
