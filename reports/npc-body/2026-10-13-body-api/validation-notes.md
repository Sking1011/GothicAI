#  4: Combat API and Body Arbitrator

**Ready.**  `stage4-v5` complete run on dev-ubuntu passes 13 October 2026. [Independent report](body-api.md) confirmed 37/37 scripts, without omissions or errors; [JSON](body-api.json) contains the results and 113 SHA-256 of the source journals. The code is in a separate worktree, branch `codex/npc-body-api`.

## Implemented features

Total `BodyController` owns the NPC body through a lease. Headless JSONL common bridge cause parser, pure `FightAlgo` resolver existing `Npc::implAttack`. There are 12 primitives, authoritative masks, goal/ownership versions, freshness/TTL, bounded pending command, receipts for repeats and actual performance log. [Contract API](../../../docs/npc-body-api.md) describes wire and version boundaries.

Native routines, soft actions, attach and the conversation doesn't pick the movement at the same time provider.  takeover, timeout and disconnect Prohibit Next External Choices; the protected segment ends, then the control returns native AI. For lockstep, the loss of provider ends the episode as infrastructure failure. A brief loss of visibility inside strafe keeps the segment running, but hides the signs of the target and blocks new solutions.

## Measured inspections

| Verification | Result |
|---|---|
| All 12 primitives | Adoption/actuality start/completion; `continue` retain execution |
| Masks and freshness | Pure resolver, repeat purity/RNG/queue invariance, weapon/range/barrier |
| Commands | Duplicate, out-of-order, stale session/world/generation/disconnect/goal/observation, TTL, invalid target |
| Life cycle | Death, loss of target, reset, pause/resume, accepted team expiration before start |
| Ownership conflict | Real soft/attach/dialog guards; second provider rejected |
| Story-driven takeover | Lock 1121 game MS saved; native restored  17661 ms, native choice of the same actor at 17761 ms |
| A chain of one lease | `attack_front → wait_300 → attack_right`; HP goal 1000000 → 999930 → 999860 |
| Realtime watchdog | Detected via 1017 wall ms at timeout 1000 ms, at the established tolerance of 100 ms |
| Realtime disconnect | Native return via 1124 wall ms with lock 1121 remaining in-game MS |
| Lockstep watchdog |  1009 wall ms: infrastructure failure, `advance` stopped; native duel uncontinued |
| Native-off parity | Seeds 17/29/43 the following are 1077 ordered mechanics and 3198 physics steps; drift position/angle — 0 |

Parity compare ** headless archive of the 3 stage refactor** current headless runner. New rendered run is not included in the 4 stage. `def_par_window` these baseline seeds not exercised; the report maintains this limitation.  scripted provider strikes confirmed by native hit events bound and present reduction HP.

On dev-ubuntu assembled `gothic-body-runner`, `Gothic2Notr` and CPU test executable. Native test [2419 assertions](resolver-tests.json).  26 tests passed parser report and 26 tests Python body adapter. The latter use four native encoder payload precisions from `stage4-v5/wait_300`, including strict decoding and ordinary bridge cache; fixture contain source/binary/IPC hashes.

## Resources and stored data

Complete suite occupied 95,85 s wall and 143,85 s CPU. `/usr/bin/time` recorded peak RSS 753764 KiB (736,1 MiB); 397 `/proc` samples  runner PID has a maximum of sampled RSS 648340 KiB (633,1 MiB), 17 threads and 10 FD. Separate cgroup metric systemd — peak 647M. [Summary](validation-summary.json), [time output](resources.txt), [manifest](manifest.json).

Manifest the lack of graphics/window/audio device and model.  samples is missing GPU device/display socket descriptors. Voxtral  VoxCPM remained active/running with the same PID 3366349 and QQQ 630559. One server runner used a common simulation lock and transient user unit: CPUQuota 200%, MemoryMax 12G, TasksMax 128. Docker the system packages have not changed. Runner completed after inspection.

Full unchanged run, magazines, source archive and binary: `dev-ubuntu:~/gothic-ai/body-api/runs/stage4-v5/`. Base Git HEAD — `979d343354ea7bf711a53fce1331c83b31080a27`; the archive includes added source codes, suite and configs. SHA source archive: `beea806afa913716259c3650a0de77cd0054028ca6f17fbf899425cefdfed05f`. Binary SHA: `875b7a970bd29f88025f3b1cfbeb58487f7a7ab70bfad7528cd6a0c1cc7a59a7`; source tree SHA: `63d4776a2de1d368c1a29b933b8739af8ba56c26213aa229482a0cf5301c9e7b`.

After successful suite, the final report was recalculated from the same raw data to `~/gothic-ai/body-api/reports/stage4-v5-final/`:  labels scope/comparison kind archived only updated parity. Comparator  readiness gates has not changed; `reporter_sha256`  JSON records the exact current reporter.  run and its original report are saved.

## Reproduction and boundaries

From the root of the repository:

```sh
scripts/body-api-remote.sh preflight
scripts/body-api-remote.sh sync
scripts/body-api-remote.sh build
scripts/body-api-remote.sh run stage4-repeat
scripts/body-api-remote.sh collect stage4-repeat
```

Choose a new name for each launch. Large IPC/observation/mechanics journals stay on the server. Smoke checks infrastructure and does not establish readiness.

Checked one controlled melee NPC single target. Fixture establishes real initial states and introduces failures; animation, movement, collisions and damage performed by the engine. API v1 it is working on the current native target; strategic goals, Selecting Another Target, neural policy, inference latency and Training Not Yet Implemented. Results do not measure the quality of duel wins, training throughput or the load of multiple controlled NPC. Next stage – Arena and runner episodes.
