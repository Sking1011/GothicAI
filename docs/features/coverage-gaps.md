## Coverage gaps

Part of the [feature registry](../features.md). See the [column guide](../features.md#reading-the-columns).

These features are included, but no e2e script and no benchmark checks them. pytest here.

-  Responses requests for WebSocket (`--no-websocket`).
- Fast sounds while the model is thinking (`say.filler`).
- Planner's response to physical noise (`npc_event noise` → `npc_act investigate`). Engine part checks benches `physics-noise*`, server – no one.

Not checked in every run:
- **model-only dev-ubuntu:** battle-fight Gemma, track of the stroke (`m5` with `QUICK_URL`), planner in `day` and `initiative` (c `DECIDER_URL`);
- **lively:** who will wedge into the conversation (`interject`), character cards (`haggle`), showrunner on the real model (`showrunner_live`, `vanilla_line_live`).
