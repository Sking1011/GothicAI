# gothic-decider

Service for decisions NPC. Enter NPC state and typed questions (choice / noul / score,  System One format as in Jev and strands-decider), the output is the probability of variants. The service doesn't know anything about the game.

Model: Strands Decider 2B (`StrandsAgents/strands-decider-2B-qwen3.5-v1-2610`). LoRA load-weight. Why is this model — [evals/npc-decisions](../evals/npc-decisions/README.md); how service is embedded in the game — [docs/npc-scheduler.md](../docs/npc-scheduler.md).

## How it works

- **Two lanes.**
  - `urgent` — player waits: goes first, no more 4 requests per pass.
  - `background` — everything else: collected in bundles on the assessment of value. One default pass is no longer than ~150 ms, so an urgent request waits for no more than one pass.
- **The limit of the background pack adjusts itself.** If the urgent does not meet the 300 ms, the limit is reduced by 10%, otherwise it is slowly growing.
- **The background receives no more than 60% of the time of the graphics card** last 2 s The rest is reserved for splashes and other models on the same map (Gemma).
- **Order inside the lane:** priority (above - before), then the nearest term, then the order of arrival.
- **Exactly one outcome for each `decide`:** `answers`, `expired` (expiration before the start,) `cancelled` or `error`. Closing the connection cancels its requests.
- **Bundles.** All the "state + question pairs" of all pack requests go in one pass, no more than 8192 tokens. The answers are consistent with the normal regime strands-decider.
- **Warm-up at start (~50 s).**  Triton cores are compiled for all pack sizes in advance, so the first requests do not slow down.

Protocol: docstring in [service.py](src/gothic_decider/service.py).

## Running

```bash
uv run gothic-decider serve --engine fake          # без видеокарты, для разработки
uv run pytest                                      # тесты на фейковом движке
```

On a GPU server (we have RTX 3090) the service is priced as `systemctl --user` unit `gothic-decider`, ~4,7 GB of video memory. The address sets `GOTHIC_DECIDER_URL` in `.env` (see below. `.env.example`): the game server is connected to the game, the service listens there.

```bash
scripts/deploy-gpu.sh decider   # из корня репозитория; первый раз ~10 мин: собирается causal-conv1d
ssh <gpu-host> 'journalctl --user -u gothic-decider -f'
```

The load with Mac:

```bash
uv run gothic-decider bench --url "$GOTHIC_DECIDER_URL" \
  --requests ../evals/npc-decisions/requests.jsonl --questions react --rate 25 --seconds 20
```

## Measurements (2026-10-11)

- **precision.** Set out 76 the scenes through the service coincide with the model without infusion LoRA: 228 from 228 the odds are no more than the odds of 0,018.
- **Delay**  Mac to Tailscale ( ~5 ms network itself)  `react`, 10% urgent, 20 s:

| flow | urgent: p50 / p95 / max | background: p50 / p95 / max | GPU busy |
|---|---|---|---|
| 10 request | 29 / 31 / 31 ms | 30 / 48 / 59 ms | 25% |
| 25 request | 31 / 47 / 57 ms | 32 / 62 / 113 ms | 60% |
| 40 request | 33 / 88 / 172 ms | 50 / 188 / 446 ms | 69% |

No request is overdue. The entire island is [plan](../docs/npc-scheduler.md) ≤ ~11 requests per second.

Untested: How much Voxtral (ASR) slows down while the service loads the same graphics card.
