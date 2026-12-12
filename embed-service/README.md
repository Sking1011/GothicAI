# gothic-embed

## How it works now

HTTP-the service encodes queries and old NPC lines for searching in memory. Default is used
`ai-forever/FRIDA`: 1536 component, `bfloat16`, `cuda`, about 1,9 GB of video memory.
Model selected by [measurement recall](../reports/npc-memory/2026-11-01-recall-eval/README.md):
47  50 retellings against 22 from 50 in search according to.

The model is loaded and heated by a single request in the workflow. Until the end of the warming up, HTTP responds
503. All encoding requests are executed sequentially in one thread under lock; HTTP-cycle
remain free. Prefixes add the service on the table from
[`recall_eval.py`](../scripts/recall_eval.py): FRIDA and USER2 — `search_query: ` / `search_document: `,
e5 — `query: ` / `passage: `, e5-instruct — instruction to search for lines for the request and an empty prefix
document. For model outside the table with the prompt `query` are used `encode_query` /
`encode_document`; ordinary `encode` without prefix.

The service does not store lines or vectors. The memory client is implemented separately. Checks are being used
fake encoder without torch, weight loading and GPU. The service will be deployed on dev-ubuntu 1 in November
2026 year-end. Measured during deployment, occupied video memory grew from 13,4 to 15,3 GB; request
 Mac through Tailscale takes 25 ms over p50.

## Contract

`GET /health` warm-up:

```json
{"model": "ai-forever/FRIDA", "dim": 1536, "dtype": "bfloat16", "device": "cuda"}
```

Ready to go: `503 {"error": "loading"}`.

`POST /embed`, body:

```json
{"texts": ["Что ты говорил о барьере?", "Барьер пал."], "kind": "query"}
```

`kind` — `query` or `document`; the client sends text without prefixes. Answer:

```json
{"model": "ai-forever/FRIDA", "dim": 1536, "vectors": "<base64>"}
```

`vectors` — base64 from float32 little-endian array in row order: `len(texts) × dim`.
Each line of L2 is normalized in float32. `model`  `dim` corresponds to the loaded model.

Disabled JSON, body not object, empty `texts` or no string list, more than 256 texts,
text longer than 4000 characters and incorrect `kind` give `400 {"error": "<причина>"}`.
 256 and 4000 boundaries included. While the model is loading, the correct `/embed` also receives the 503.

## Settings and start-up

| Variable | Default | Purpose |
|---|---|---|
| `EMBED_MODEL` | `ai-forever/FRIDA` | Model name sentence-transformers |
| `EMBED_DTYPE` | `bfloat16` | `bfloat16`, `float32` or `float16` |
| `EMBED_DEVICE` | `cuda` | Model device |
| `EMBED_HOST` | `127.0.0.1` | Address HTTP |
| `EMBED_PORT` | `47837` | Port port HTTP |

 FRIDA `float16` is prohibited: launch ends with an understandable error before model load.
Measured cosine with fp32 compiled 0,958 for fp16 and 0,998 for bf16.

On a GPU server:

```bash
uv sync --locked --extra gpu --no-dev
uv run --no-sync gothic-embed serve --host 127.0.0.1 --port 47837
```

 `--host` and `--port` arguments override environmental variables. On Mac, large models do not run.
The main dependencies are `aiohttp` and `numpy`; `sentence-transformers` and torch are only included in extra `gpu`.

## Deployment and logs

From the root of the repository, after the review, with `GOTHIC_EMBED_URL` in `.env`:

```bash
scripts/deploy-gpu.sh embed
```

The script copies the packet to `~/gothic-ai/embed/`, creates `.venv` via `~/.local/bin/uv` with extra `gpu`,
installs and restarts the user unit `gothic-embed`.
`GOTHIC_EMBED_URL` convert to `EMBED_HOST` / `EMBED_PORT` to `~/gothic-ai/gothic-ai.env`.
This file reads systemd. Model, dtype and device are transmitted from `.env` via
`GPU_EMBED_MODEL`, `GPU_EMBED_DTYPE`  `GPU_EMBED_DEVICE`: Script removes prefix `GPU_`.
Unit is tied to 2–11 cores and restarts when error occurs. First launch downloads weight.

Commands on a GPU server:

```bash
systemctl --user status gothic-embed
journalctl --user -u gothic-embed -f
systemctl --user disable --now gothic-embed
```

Readiness marks `listening on H:P model=… dim=… dtype=…` string after loading and warming up.
The last command stops the service and disables autorun.

## Checking without a model

```bash
uv run --locked pytest -q
uv run ruff check .
```

## Plan and log

- 2026-11-01:  HTTP contract, sequential coding, tests without GPU and
  user unit with integration into `deploy-gpu.sh`; FRIDA deployed dev-ubuntu.
  Video Memory: 13,4 → 15,3 GB, about 1,9 GB FRIDA;  Mac via Tailscale — 25 ms p50.
