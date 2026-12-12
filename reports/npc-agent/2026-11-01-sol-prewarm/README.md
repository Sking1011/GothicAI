# Warming up Sol before NPC: freeze 2026-11-01

**Question.** Will the answer speed up Sol (`gpt-6.1-sol`, subscription ChatGPT) pre-sent request with instructions and history NPClike Gemma ([warming Gemma](../../../docs/npc-agent.md#remarks-in-battle-a-fast-model))?

**Bottom line: we won't accelerate, we won't build.** The subscription gateway accepts `generate: false` warming up, but it does not reach the model: the real request after it reads the prompt again, and the first word comes in the same way as without warming up. 20 pair: median 2,01 with no warming up and 1,93 with it. The pair difference is the median 0,16 s, 95% confidence interval −0,45…+0,39 s. Warming up faster in 12 pairs from 20, landmark test p = 0,50.  Sol time is not spent on reading the prompt: ~0,7 from to model, ~0,8 from model to first token, ~0,4 from to delivery.

## What happened before the measurement

- Each NPC has its own WebSocket, it opens in advance (`open_ahead`), handshake 1,3–1,8 with the player not waiting. From the second move, the prompt cache is running ([how it works](../../../docs/npc-agent.md#the-progress-of-the-conversational-model)).
- On live 18 and 20 tracks in October (already with WebSocket), the first step of the course without cache is the median 2,00 from the first word (12 moves, etc. p75 2,48 c), with a 4–6,8 thousand cache of 8–10 thousand  1,90 with (45 moves, p75 2,21 s).
- U WebSocket-Release OpenAI I've got warming up `response.create` with `generate: false` prepare the state of the next move and return id for `previous_response_id` ([documentation](https://developers.openai.com/api/docs/guides/websocket-mode)).

## Measurement method

[`probe.py`](probe.py) repeats the first step of the Cavalorne’s current move from the 20 route of October: instructions, 15 tools, history, settings and the hero’s phrase "Kovalorn, buddy", 8,3 thousand input tokens. The track is off git (`~/.local/share/gothic-ai/traces/2026-10-20.jsonl`, `t=1792510665.659`).

Each attempt opens its connection as `open_ahead`, and through 2,0 c after opening (hero speaks, then recognizes) sends a real request:
- **cold** — request in its entirety, nothing was sent before it: the first move with NPC now;
- **warm** —  `generate: false` warms up immediately after opening, with instructions, tools and history; the present request continues it through `previous_response_id` and sends only the situation and phrase.

Random tag at the beginning of instructions prevents attempts to share cache. Couples alternate order. In addition to the time on the client, the server breakdown from the `responsesapi.websocket_timing` event is stored: waiting for the model (`pre_inference_ms`), queue, time to the first token from the model and how many prompt tokens it took from the cache. Results — [`results.jsonl`](results.jsonl).

```bash
cd server
uv run python ../reports/npc-agent/2026-11-01-sol-prewarm/probe.py run ~/.local/share/gothic-ai/traces/2026-10-20.jsonl --t 1792510665.659 --pairs 20 --out ../reports/npc-agent/2026-11-01-sol-prewarm/results.jsonl
```

## Results

20  60 queries (40 current and 20 heating), no errors. Time – from sending a present request to the first text token or call arguments.

| | cold | warm |
|---|---|---|
| first word, median | 2,011 s | 1,930 s |
| p25 / p75 | 1,810 / 2,482 s | 1,724 / 2,554 s |
| minimum/maximum | 1,627 / 4,965 s | 1,554 / 3,943 s |
| server: up to model (`pre_inference_ms`), median | 710 ms | 694 ms |
| server: model queue, median | 199 ms | 169 ms |
| server: model up to the first token, median | 802 ms | 774 ms |
| prompt tokens from the model cache, median | 128 from 8 703 | 128 from 8 703 |
| the remainder (first word - before the model - model), the median | 405 ms | 384 ms |

**Warming doesn't load the model.**  `num_engine_calls = 0` warm-up: the server receives the request and returns id, but the prompt model does not give. Therefore, the present request reads all ~8,6 thousand tokens again, in both versions from the cache 128. `previous_response_id` from warming up works: the real request sends only the situation and phrase. The time to the model is not reduced: 694 ms vs 710.

**The price of warming up.** Median 0,58 s, maximum 1,93 s, on the 0,29 server with.  6 367 of input tokens is counted, no answer. On the subscription it is a quota every time, and the connection is all this time occupied: the real request would wait for the end of warming up.

**Cash and without warming up almost does not affect.** In 7 from 40 queries, the model accidentally took tokens from the 4 224–4 736 cache: the label at the beginning of the instructions did not cut off the common piece with tools for attempts. They were evenly distributed (3 cold, 4 warm). The first word in them is not faster: the median 2,60 vs. 1,91 vs. the rest, the model to the first 1 011 token ms vs 795. The sample is small, but this is consistent with the tracks: 2,00 with no cache and 1,90 with it.

## What does this mean

- Warm-up according to the Gemma Sol scheme does not accelerate: Gemma on 3090 has a prompt reading and there is almost all the delay of the first word, Sol has a small part of it.
- What the warming up could give is already there: the connection opens in advance (`open_ahead`), the continuations of the stroke go through the `previous_response_id`.
- Isa ~2 from the first word, we do not manage ~0,7 c to the model, neither ~0,4 delivery. This is a subscription gateway: checks, moderation, routing. The model time to the first token (~0,8 s) is almost independent of the cache.
- The server itself sends a time breakdown in the event `responsesapi.websocket_timing` (`timing_metrics`). If you need to disassemble Sol delays in the game, you can write it in the course of the course.
