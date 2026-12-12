#  P30 service moved to dev-ubuntu

27 october 2026. The user decided that all models that work during the game live on one
the same as the Gemma and Strands. The goal is for a player with a 16 GB graphics card to run everything
on one computer with one button.  P30 left Ryzen, where he lived with 18 in October
([past-measuring](../2026-10-18-p30-service-load/README.md)).

**The result: service on dev-ubuntu keeps the budget of the 10 stage, and the build of CI it no longer interferes with.** On the machine itself
p95  5 ms and p99 12–19 ms, with and without CI. Late answers - hundredths of a percent, no timeouts.
With Mac, the tail is larger, it is added to the network and loaded Mac.

## Work completed

- **dev-ubuntu.**
  - Unit `gothic-body` on.
  - Drop-in [`live-cores.conf`](../../../body-service/deploy/live-cores.conf) gives it the 0–1 cores from 12:
    `CPUAffinity=0 1`, `CPUWeight=1000`, `MemoryLow=512M`.
  - `gothic-gemma`  `gothic-decider` is bound to 2–11 cores via
    [`off-live-cores.conf`](../../../body-service/deploy/off-live-cores.conf).
  - Both files put up `install.sh --live-cores`.
- **CI nucleated 0–1.** Forgejo CI (`forgejo-runner` two `forgejo-trigger-*`) works in
  system.slice, user units do not change their binding. At the request of the user
  delivered `sudo systemctl set-property <unit> AllowedCPUs=2-11`. The runner's assemblies go straight into his
  unite ( `host` performer), so all their processes run on cores 2–11. Docker-trigger-assemblies
  they go through `docker.service`, they're not tied.
- **Ryzen.**
  -  `gothic-body` unit stopped and turned off.
  - `body_url` in the launcher settings on Mac and Ryzen now indicates dev-ubuntu. Standby
    copy: `settings.toml.bak-20261027-body`.

## Measurement method

Same ones 12 battle-fighting P30which 18 october 4 flow, each has its own TCP, `valid_for_ms` = 100.
Script — `scripts/body_policy_net_check.py load`.

| Run | Steps | p50 | p95 | p99 | p99.9 | max | obsolete (>100 ms) | timeout |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| with Mac, 10 min | 43 211 | 7,7 | 28,8 | 52,2 | 152 | 802 | 489 (1,13 %) | 16 |
| on dev-ubuntu, 3 min | 13 170 | 2,3 | 5,0 | 19,0 | 61 | 91 | 2 (0,02 %) | 0 |

Milliseconds. The full report is next to: `mac-10min.json` and `local-3min.json`.

- **Conditions.**
  -  CI on dev-ubuntu was silent during the run: load average 0,2–0,4.
  - Load average Mac  26–67 was due to other people's sessions.
- **Network.** Ping  Mac to dev-ubuntu was on average for 5,9 ms, the worst package is 30 ms. Do Ryzen —
  average 3,1 ms, worst 11,6 ms.
- **Client dev-ubuntu.** In the second run, the client was working on the machine itself, on the cores 2–11.
  This is how the service itself is seen, without the network and without it Mac.

## What does it mean

- **Service is budgeted.** Budget phase 10 "observation → action" - 20 ms p95.
  On the machine itself p95 5 ms.
- **Tail with Mac make the network and itself Mac.**
  - 18  dev-ubuntu was given without load with Mac p99 23 ms in October, today 52 ms.
  - The service has not changed since then, and Mac is now loaded in 2–4 times more than in the second
     18 run in October.
  - When the game and the models are on the same computer, as intended for the player, the network is not at all.

## Under assembly CI

After binding CI to 2–11 cores, the dev-ubuntu observer waited for assembly CI. When CI took from two cores,
he ran the same 10-minute run from the machine itself. The assembly took longer, and just after the first run
went second. It was a real assembly CI another project: first Javathen rustc. Every 10 with was written,
how many nuclei it takes CI.

| Run | CI busy | peak CI | Steps | p50 | p95 | p99 | p99.9 | max | obsolete | timeout |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | last ~2,5 min | 9,9 nucleus | 43 821 | 2,3 | 4,7 | 12,4 | 53 | 106 | 4 (0,01 %) | 0 |
| 2 | first ~3 min | 8,7 nucleus | 43 820 | 2,6 | 4,7 | 19,5 | 59 | 113 | 16 (0,04 %) | 0 |

Moments with minute-by-minute p99 and CI: `ci-run1.json` and `ci-run2.json` (field `ci_cores_per_10s`).

- **CI no longer touching the service.**
  - At the time CI occupied all ten of its cores, p99 was 7–20 ms.
  - In quiet minutes of the same runs - to 32 ms.
  - Tens of milliseconds of tails are not related to CI. Rather, they are given by the virtual machine planner.
- **For comparison.** 18 in October, CI without core binding raised p99 service to 134 ms, and 6 % of responses
  late.
- **What's not verified.** Docker-assemblies of triggers go through unattached `docker.service`. For
  they didn't run away.
