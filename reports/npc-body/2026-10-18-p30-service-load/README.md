#  P30 under load: Ryzen vs dev-ubuntu

18 october 2026. This is the condition of 3 deciding where to live for the policy service P30
([compute.md](../../../docs/compute.md), "Where to live for the P30")Policy Service section: before admission
 10 service runs 10 minutes on each host under load. If Ryzen does not hold p99 ≤ 20 ms,
becomes the main dev-ubuntu.

**Bottom line: Ryzen holds.** Under the full lockstep collection on 24 workers, the result is:
- p99 17,3 ms;
- no outdated answer and no timeout on 43 780 steps.

Service moved to Ryzen, launcher address switched. The dev-ubuntu copy remains manual
reserve: switching - changing `body_url`.

## Measurement method

- **Service.** `gothic-body serve-net` from main, model `models/working` (P30), CPU, 2 inferencing stream.
  - Ryzen: unit drop-in [`live-cores.conf`](../../../body-service/deploy/live-cores.conf):
    `CPUAffinity=0 1 16 17`, `CPUWeight=1000`, `MemoryLow=512M`. `gq` no application here.
  - dev-ubuntu: kernelless.
  - The decisions of both hosts on the same recorded battle matched in all 230 responses. One difference —
    profile service field torch see 4 nucleus 12.
- **Client.** S Mac `scripts/body_policy_net_check.py load`
  ([PR #176](https://github.com/kaifaty/GothicAI/pull/176)).
  - 4 flow, each has its own TCP and its policy session as four NPC battle-fighting.
  - Each stream plays 12 round recorded realtime P30 (6 in the open arena battles,
    6 on the wall) according to their observation schedule, about 40 steps per second per stream.
  - Initial phases of streams random, `valid_for_ms` = 100.
- **simultaneity.** Both hosts were measured simultaneously, with two client processes. So much for the noise Mac
  same-sex.
- **The load.**
  - Ryzen: lockstep-collection P30 against native bid `gq` class batch: 24 Worker, 25 Streams,
    nucleus 2–15. Script: [`load/ryzen-collect-load.sh`](load/ryzen-collect-load.sh).
  - dev-ubuntu: instead of CI, reassembling the engine in a circle in 6 threads, `CPUQuota=600%`, nice 0.
    That's the bid budget from compute.md. Script: [`load/dev-ubuntu-ci-load.sh`](load/dev-ubuntu-ci-load.sh).
- **Phase.**
  1. 2 mint-in.
  2. 10 minutes under load, first run. Gathering on Ryzen ended 8000 episodes over 402 s, so
     Ryzen it was only under load for the first ~5,7 minutes.
  3. 10 minutes, second run. Collection on 20 000 episodes went all 10 minutes; and compiled on Ryzen
     session. On dev-ubuntu in the middle of the run started a real Forgejo CI (rustc, nice 0)
     on top of our build: downloading 14–16 on 12 vCPU.

## Figures

RTT — from sending a step to answering Mac. Age — from time to time to time to response. Lag — lateness
schedule-off; it involves waiting for the previous response to the flow.

| Phase | host | Steps | p50 | p95 | p99 | p99.9 | max | age p99 | obsolete (>100 ms) | timeout | lag p99 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| loadless, 2 min | Ryzen | 8 727 | 3,5 | 11,8 | 22,8 | 40,8 | 660 | 27,6 | 2 (0,02 %) | 0 | 10,3 |
| loadless, 2 min | dev-ubuntu | 8 749 | 3,7 | 12,9 | 22,8 | 48,3 | 696 | 35,4 | 49 (0,56 %) | 0 | 12,8 |
| load 1, 10 min | Ryzen | 43 780 | 4,0 | 9,8 | 19,1 | 42,1 | 267 | 25,1 | 32 (0,07 %) | 0 | 8,5 |
| load 1, 10 min | dev-ubuntu | 43 795 | 3,4 | 9,3 | 18,3 | 40,7 | 176 | 24,1 | 21 (0,05 %) | 0 | 8,4 |
| **load 2, 10 min** | **Ryzen** | 43 780 | 4,2 | 9,1 | **17,3** | 37,7 | 91 | 22,2 | **0** | 0 | 6,7 |
| load 2, 10 min | dev-ubuntu | 43 698 | 4,7 | 42,2 | 134,0 | 328,2 | 700 | 356,4 | 2 632 (6,02 %) | 0 | 302,8 |

Milliseconds. Full reports, including p99 by minutes and flow meters, lie next to each other
(`idle-*.json`, `load-*.json`, `load2-*.json`). Raw lines - on Mac in
`~/.local/share/gothic-ai/body/load-runs/2026-10-18/`. Fallback, errors and reconnections – 0 everywhere.

## What does it mean

- **A row Ryzen.**  0–1 cores protect the service from the load on the Ryzen. Full-time and stranger
   p99 compile lower than no load.  p99 is held in 14–23 ms.
- **Tails make Mac.** During the first phases of load average Mac was 87–145 due to other people's tasks.
  Hence, the common emissions for both hosts are up to 0,7 s in the no-load phase and lag client in 10–13 ms.
  In the second run, Mac was quieter (13–15) and the Ryzen tail shrank. So p99 around 20 ms is basically
   Mac scheduler, not network or service.
- **dev-ubuntu vulnerable to neighbors.** As long as CI is modest (first run), it is no worse Ryzen. When
   CI with nice 0 came on top, the service began to respond to 0,1–0,7 s, and 6 % of responses
  they are old; they have nothing to protect themselves. That's what makes it work Ryzen.
- **The goal of the step 1 — 5 ms over p95 on the circle Mac → service → Mac.** Single fight on Ryzen gives you
  p95 3,8–5,4 ms. Four simultaneous streams – 9–10 ms: NPC steps are waiting for each other on a common lock
  ferrence. The budget of the 10 stage "observation → action" in 20 ms over p95 is maintained with a margin.
- **Not to be confused with engine window.** After merging with Jolt, the runner pitch grew to ~25 ms and the window for the team
  before the next step, it was compressed to 2–4 ms
  ([check-up](../2026-10-17-merged-engine-recheck/README.md)). Service response for 4 ms over p50 in such
  window often does not fall. Pilot misses `stale_observation` failures as temporary. Their share
  in a live game, it is a matter of the engine step profile, not the service host.

## What changed

- Ryzen: `~/gothic-ai/body-net` — code from main, `.venv`  CPU torch. V `~/gothic-ai/gothic-ai.env`
   `BODY_HOST` is written in Ryzen address Tailscale.  `gothic-body` unit is enabled, with drop-in cores.
  `install.sh --live-cores` puts it drop-in.
- Mac: `body_url` in `~/.config/gothic-ai/settings.toml` indicates Ryzen. Backup copy —
  `settings.toml.bak-20261018-ryzen`.
- dev-ubuntu:  `gothic-body` unit is operating as before, it is a manual reserve.

## Open

- ~~Linger on Ryzen~~ — included on the same day by the user's decision: the service lives without login
  systemically.
- **Hot reserve with automatic switching** (2 compute.md condition,) optionally not made.
  The pilot now knows one address.
