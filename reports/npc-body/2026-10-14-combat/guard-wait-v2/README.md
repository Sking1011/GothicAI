# Guard wait v2: paced load-loop

**75 passed, 0 failures, 0 errors, 0 skipped** on dev-ubuntu. Same three files checked: `test_body_runtime_delivery.py`, `test_body_policy_diagnostics.py`, `test_body_policy_load.py`.

 pending native guard load-loop now uses a regular `env.step()`: paced heartbeat, native deadline, events and numerical drain. Immediate pull preserved for the healthy stale/masked refresh. The new loop test tests two such steps, the locked periodic row, actual handoff/terminal, rejected denominator saved and no new commands/accepted credit.

New immutable snapshot: `~/gothic-ai/body/data/stage8-guard-wait-v2`.  manifest 32 files saved before launch; everything 15 actually imported project modules coincident SHA. Limits and general lock: CPU 200%, Memory 6 GiB, Tasks 128, Nice 10, GPU visibility empty, `body-simulation.lock`. Pytest — 0,18 s; complete process - 0,34 s, max RSS 56 144 KiB. /PID of four services and GPU memory 19 011 MiB not changed.

This is protocol receipt tests: Simulations and real model forwards were not run quality/selection credit is missing. Native grace, watchdog, action masks, observation model-control thresholds unchanged. The real arena remains a separate test. [v1: 74 PASS](../guard-wait-v1/README.md) preserved as a standalone snapshot.

[bindings.json](bindings.json) contains manifest, actual module/resource/service receipts and SHA JUnit/logs. Full receipts remains on the dev-ubuntu; raw journals and the weights didn't copy here.

- Snapshot manifest SHA256: `7e5d18d8e546a71303d984b44fa2095a0c939cfe5d4003c3fa1af7fcf92d8aca`.
- JUnit SHA256: `58ab303bfd4d842f959cea015eba50d3b612f883810433b9bc50dbad6d1d9de6`.
- Compact bindings SHA256: `458937638a3b02786c0e279ec92237d43873370dc13ad85027040a352403cb02`.
