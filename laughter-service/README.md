# gothic-laughter

## How it works now

HTTP-the service considers the probability of laughter for the windows of the hero’s voice. Model
`zencastr/laughter-detection` (MIT) moved from `asr-service` without revision,
inputs and checks of the downloaded file. `asr-service` he stays next to the game and sends it
window HTTP; the Mac model is no longer available.

Download, load, mandatory warming up and all requests of the model are performed
sequentially. HTTP responds during loading and warming up.
The default is CUDA with `arena_extend_strategy=kSameAsRequested`;
before the creation of the session `onnxruntime.preload_dlls()`.
The first window is performed when warming up to the service readiness.

The model is maintained in
`~/.local/share/gothic-ai/laughter/849623f83383/model.onnx`.
If the file is not, run it from Hugging Face to `model.onnx.part`, checks
 362 287 206 byte and SHA-256 byte, then atomically renames the file.
Audit: `849623f8338341d7e07be00a487337e0086ec14d`.
The service does not store the received sound.

## Contract

`GET /health` the `503 {"error": "loading"}` returns to the end of the heating, then:

```json
{"model_revision": "849623f8338341d7e07be00a487337e0086ec14d", "device": "cuda", "provider": "CUDAExecutionProvider"}
```

`provider` — the first actual ONNX session provider.

`POST /window`: raw float32 little-endian, mono 16 kHz  1 to 64 000 samples
(four seconds). Answer: `{"laughing": 0.75}`.
The service complements the window with zeros to 64 000 samples and transfers the number of real models
sample `n_valid`.

Empty body, length not multiple of four, more 64 000 samples and nonnumerical/infinite
value `400 {"error": "<причина>"}`. Correct window until model ready
receiver 503. Model error or infinite probability gives a 500 s a JSON error;
service continues to accept requests.

## Running

On a GPU server:

```bash
uv sync --locked --extra gpu --no-dev
uv run --no-sync gothic-laughter serve --host 127.0.0.1 --port 47838
```

`--device cuda|cpu` default `cuda`. For CPU, the set extra `cpu`
instead `gpu`eh `--threads` sets the number of (threads default four).
Extras `gpu` and `cpu` mutually exclusive. Without extra, the package and tests work without ORT;
this model can only be used after installing one of the extras.
Large models on Mac are not launched.

`--host` and `--port` is redefined `LAUGHTER_HOST` / `LAUGHTER_PORT`.
The default service listens `127.0.0.1:47838`.

## Deployment and logs

From the root of the repository with `GOTHIC_LAUGHTER_URL` in `.env`:

```bash
scripts/deploy-gpu.sh laughter
```

The command copies the packet to `~/gothic-ai/laughter/`, installs the environment through
`uv sync --locked --extra gpu --no-dev` and user unit `gothic-laughter`.
`GOTHIC_LAUGHTER_URL` it is converted to `LAUGHTER_HOST` / `LAUGHTER_PORT`
`~/gothic-ai/gothic-ai.env`. Unit is tied to 2–11 cores and restarts when error occurs.
Deployment is done separately from code change.

On a GPU server:

```bash
systemctl --user status gothic-laughter
journalctl --user -u gothic-laughter -f
systemctl --user disable --now gothic-laughter
```

Readiness marks `listening on H:P device=… provider=…` string after warming up.
The last command stops the service and disables autorun.

## Checks

```bash
uv run --locked pytest -q
uv run ruff check .
```

Contract is verified by a fake session without a model and external network. Verification of this
the model is omitted if there is no model file or ORT.

## Plan and log

- 2026-11-03: the detector is moved from local `asr-service` to a separate GPU service.
  On Mac, under load, the four-second window did not fit the waiting limit
  result; now the recognition is evaluated by HTTP with `dev-ubuntu`.
