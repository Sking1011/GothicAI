# gothic-a2f

## How it works now

HTTP- `dev-ubuntu` service counts the face track by the sound of the line Audio2Face-3D v3.0 (diffusion), face Mark,  52 weights of ARKit, 30 frames per second. It's a step 10 [head-plan](../reports/content/2026-11-hero-head/engine-plan.md#10-face-in-full-sound-after-step-7); model sample, SDK assembly and measurements - in [audio2face.md](../reports/content/2026-11-hero-head/audio2face.md). The AI server calls it for each voiced line and sends a path to the game (`server/src/gothic_ai/face_track.py`, v63 `say_face` protocol), the engine leads the face of its head through it.

Modules:
- [`native/a2f_engine.cpp`](native/a2f_engine.cpp) — counting within SDK: one track, same bundle, window, shift and diffusion noise as the [`a2f-weights`](../reports/content/2026-11-hero-head/a2f/a2f-weights.cpp). Model loads once; before each line, the track, the sound drives and the emotions and noise are dropped, so one line always gives the same weights. I'm only going out with skin, 60 frames per second; language. Build - [`native/build.sh`](native/build.sh), against collected SDK.
- [`src/gothic_a2f/engine.py`](src/gothic_a2f/engine.py) — wrapper `ctypes` above `liba2f_engine.so`.
- [`src/gothic_a2f/track.py`](src/gothic_a2f/track.py) — request analysis and track format. PCM s16 it is divided into 32767, as in `AudioFile`  `a2f-weights`. Another frequency is translated into 16 kHz (`scipy.signal.resample_poly`). From 60 frames of the network are taken frames 0, 2, 4..., weight → byte `round(w·255)`.
- [`src/gothic_a2f/service.py`](src/gothic_a2f/service.py) — HTTP (aiohttp). Download, warm up for a second of silence and all the lines go in one workflow: the second request waits in line while the first is considered.

**Form solver -- on CPU.** V SDK squire GPU (`useGpuSolver`), but it is another method ADMM with four iterations sewn in `blendshape_solver_gpu.cpp`. The exact solver BVLS on Eigen (`bvls.cpp`): ATb counted GPUThe search itself, on CPU. On the `orig_hero` 9 line, the GPU solver differs from the `a2f-weights` average on 0,028, up to 0,54 in individual frames (`mouthRollLower`, `mouthShrugLower`, `eyeWide*`), with emotion up to 1,0. So the default is CPU, it's the same `a2f-weights`. Almost all the time lines go to BVLS: about 1,5 ms per frame 60 frame / s. The frames are solved in turn, because the time smoothing takes the past frame. Build SDK with `-march=native` has accelerated it only by 5 %. `--solver gpu` (`A2F_SOLVER=gpu`) includes a solver on GPU: 9 with per 0,15 s, but weights other.

Limitations:
- Only NVIDIA and TensorRT. On Mac and the player without such a card there is no track, the face is on the same path (step 6).
- The label of emotion is one for the whole line.
- Line to 30 s Two requests are not counted together: the second is waiting for the first.

## Contract

`GET /health` until the end of the loading and warming up - `503 {"ok": false, "error": "loading"}`, then:

```json
{"ok": true, "model": "v3.0", "face": "Mark", "fps": 30}
```

`POST /v1/face?rate=<Гц>[&emotion=<метка>]`, body: PCM s16le mono. Tag: `anger:0.8,disgust:0.3`, names Audio2Face v3.0: amazement, anger, cheekiness, disgust, fear, grief, joy, outofbreath, pain, sadness. Whether or not an empty label is neutral. Answer:

```json
{"fps": 30, "shapes": ["eyeBlinkLeft", "..."], "frames": 270, "data": "<base64>", "ms": 852.3}
```

- `shapes` — 52  ARKit forms in order of solver.
- `data` — base64  uint8 bytes: frames in a row, in a frame byte per form in order `shapes`, weight = bytes/255.  0 is the first sound count, i is the i/30 time with.
- `ms` — line account in the service, without a network.

Refusal — JSON `{"error": "<текст>"}`:
- `400` — empty body, odd length, no `rate` or not whole, frequency outside 8000.48000, unknown emotion, strength outside 0.1, or repeating a name;
- `413` — sound longer than 30;
- `503` — model still loads;
- `500` — erroneousness; the service continues to work.

## Startup and settings

You need the following collected on the SDK host and the TensorRT ([audio2face.md](../reports/content/2026-11-hero-head/audio2face.md), "As delivered") `~/gothic-ai/a2f/sdk/_build/release` (CUDA 13.3, TensorRT 10.13.3, two edits under CUDA 13 and gcc 15) and `~/gothic-ai/a2f/gen/v3/network.trt` (package up to 2). Service code - in `~/gothic-ai/a2f-service/`, on the host only the `native/build/` assembly and `.venv`.

Catalogue of the model — `~/gothic-ai/a2f/model/v3.0/`. It links to `gen/v3` files, and it puts them in `install.sh` if there is no directory. The solver form file (`face-shapes.md`, "Solution") is placed instead of the `bs_skin_Mark.npz` link `systemctl --user restart gothic-a2f`. Another directory sets the `A2F_MODEL_DIR` unit setting: the `GPU_A2F_MODEL_DIR=…` string in the `.env` repository sends it `scripts/deploy-gpu.sh`.

| Key key | Circumstances | Default |
|---|---|---|
| `--host`, `--port` | `A2F_HOST`, `A2F_PORT` (from `GOTHIC_A2F_URL`) | `127.0.0.1:47839` |
| `--model-dir` | `A2F_MODEL_DIR` | `~/gothic-ai/a2f/model/v3.0` |
| `--face` | `A2F_FACE` | `Mark` (name `identities` model) |
| `--solver cpu\|gpu` | `A2F_SOLVER` | `cpu` |
| `--model-name` | `A2F_MODEL_NAME` | `v3.0` (field `model` in `/health`) |

## Deployment and logs

From the root of the repository, with `GOTHIC_A2F_URL=http://<адрес dev-ubuntu>:47839` in `.env`:

```bash
scripts/deploy-gpu.sh a2f
```

The team copies the packet to `~/gothic-ai/a2f-service/`, assembles `native/build/liba2f_engine.so`, puts environment (`uv sync --locked --no-dev`) and custom unit `gothic-a2f`: 2–11 cores, restart when dropped. Readiness marks a line of the magazine `listening on … ready in … s`.

```bash
systemctl --user status gothic-a2f
journalctl --user -u gothic-a2f -f
systemctl --user disable --now gothic-a2f
```

## Checks

```bash
uv run --locked pytest -q        # контракт на поддельном движке, без GPU
uv run --locked ruff check .
python3 a2f-service/check.py "$GOTHIC_A2F_URL" line.wav [emotion] [--csv a2f-weights.csv]
```

[`check.py`](check.py) checks the live service from any machine, it is enough standard library. What is he watching:
- health-care;
- number of personnel: duration × 30 ± 1;
- 52 form and length;
- failures: empty body, frequency, unknown emotion, strength greater than 1, 31 with sound.

With `--csv`, he compares the track with the output of `a2f-weights` on the same wav and with the same label ( `a2f-weights` label is spelled `name=strength`): every second line of CSV vs. track frames.

## Measurements (2026-11-12, RTX 3090)

Nearby worked Gemma, Strands, FRIDA and laughter detector. The requests came with Mac through Tailscale.

| | |
|---|---|
| Coincidence with `a2f-weights`, `orig_hero` 9 s, neutral / `anger:0.8,disgust:0.3` | average difference 0,00050 / 0,00052, maximum 0,0020 (half byte); more bytes - 0 scales from 14 040 |
| Cold start: `systemctl --user restart` → answer `/health` | 1,5 s (loading the model with warming up - 0,9–1,0 s) |
| Remark 3 s, account / request c Mac | 0,29–0,34 s/ 0,31–0,33 s |
| Remark 9 s, account / request c Mac | 0,85 s/ 0,90–0,94 s (24 kHz with frequency translation – 0,84 s/ 0,88–0,90 s) |
| Two 9 queries simultaneously | first 0,91–0,94 s, second is waiting for it and ready for 1,75–1,78 s; score 0,85–0,87 with |
| Video Memory of the service (`nvidia-smi` times in 0,2 s) |  1586 MB peak (1,66 GB), does not grow under two requests; just on a 17,6 Gib map from 24 |
|  GPU (`--solver gpu`), 9 s |  0,15 s, average difference with `a2f-weights` 0,028 |

First Mac request after long 1,5 downtime longer with normal count: This is how the Tailscale connection gets out of idle.

## Plan and log

- 2026-11-12:  `gothic-a2f` service deployed on dev-ubuntu (`scripts/deploy-gpu.sh a2f`, port 47839).  CPU: SDK solver on GPU does not match `a2f-weights`. The first check went up to 0,055 three-shot 540Because PCM split 32768eh `AudioFile` divide 32767. After the editing, only the differences in quantization remained.
