# Reducing VRAM use in VoxCPM2

 2026-10-13 measurements on a GPU server (RTX 3090 24 GB). Test copies were run next to the work service on the same scales. Each copy voiced 24 cues with eight NPC voices: from "No." to phrases on 7 s, one in five with a serving `say angrily with force`. Medians in the table are considered without the first, cold line.

## Outcome

| Variant | VRAM | First sound | RTF, median | legibility (Voxtral) |
|---|---|---|---|---|
| It was: PyTorch, bf16, `torch.compile`, `max_length` 8192 | 7,3 GB (service per 33 h reached the level of 7,8) | 0,08 s | 0,575 | WER 9,0%, CER 3,2% |
| PyTorch, `max_length` 2048 | 6,7 GB | 0,07 s | 0,276 | same-sound |
| **audio.cpp, Q8_0, `prompt_cache_slots` 64** | **3,2 GB** | **0,31 with** | **0,35** | **WER 10,1%, CER 4,8%** |
| audio.cpp, Q8_0, `mem_saver=false` | 5,2 GB | 0,29 s | 0,34 | — |

- **Selected audio.cpp Q8_0** (decision-making, 2026-10-13). Memory in 2,3 times less, synthesis faster than the previous. The first sound comes on 0,23 with a later one, about as in Inworld (0,24 with a higher score). VoxCPM2 in the backup chain, so it's acceptable.
- **legibility** verified by reverse recognition via Voxtral, on the same 24 lines. The mistakes are almost everywhere the same: "Pirakara", "100 gold,"Innos"/"Beliar,"short "Stupay.".  Q8_0 has two worse lines: "Go." → "Fast to buy", "Innos sees... → And it" will "bring the two together.…".

## PyTorch: where did memory go

- **Libra bf16** — 4,7 GiB. No downward quantization without quantization.
- **KV-cache.** The `config.json` model stands `max_length: 8192`. Under this, a static cache of the base and residual is allocated in advance LM.
  - `forward_step` considers all 8192 positions with a mask. The length of the cache determines speed more than memory.
  -  1024 synthesis in 2,3 is times faster and the sound is the same: with the same seed, all 24 lines matched one-to-one (correlation 1,0).
  - Generation is limited to `retry_badcase` (6 × text tokens + 10), so that the cache on 2048 is enough lines to ~280 text tokens.

  | `max_length` | VRAM | RTF |
  |---|---|---|
  | 8192 | 7,26 GB | 0,575 |
  | 2048 | 6,71 GB | 0,276 |
  | 1024 | 6,63 GB | 0,255 |
  | 512 | 6,56 GB | 0,19 (long lines are not enough) |

- **Allocator's cache** it grows with each new voice because the samples have different lengths. `torch.cuda.empty_cache()` after the line returns ~0,9 GB, but the peak during the synthesis remains.
- **`torch.compile`** (CUDA graphs) it costs only ~0,1 GB. Without it, synthesis is slower: RTF 0,68, the first sound of 0,14 s

## audio.cpp

- **Build.** The Commit is the same as Voxtral (`73c5554`), it already has streaming improvements VoxCPM2 (`86a51ca`). Model: [audio-cpp/audio.cpp-gguf](https://huggingface.co/audio-cpp/audio.cpp-gguf), `VoxCPM2-GGUF/voxcpm2-q8_0.gguf`, 2,75 GiB. There's also bf16 (4,44 GiB).
- **Memory.** Weights 2,4 GB, AudioVAE 0,35 GiB. When booting, the process takes 4,2 GB, after the first line of 3,2 GB: `mem_saver` (on by default) releases graphs between requests.
- **First sound ~0,32 with** and does not depend on the length of text, voice and stream settings (`stream_frames_per_event`, `stream_left_context`, number of steps). Time is running out on prefill and CUDA graphs: `CUDA graph warmup reset` is visible in the log of each query, the graphs are being reassembled.  `mem_saver=false` first 0,29 sound with 5,2 GB.
- **New voice.** The sample is encoded with ~0,15 at the first call (`prompt_encode` + `prompt_audio_embedding`). `prompt_cache_slots` (by default 1) holds encoded samples; with 8 each of the voices and one slots paid for these 0,15 s.
- **API.** `POST /v1/audio/speech`:
  -  `stream_format: sse` is followed by `speech.audio.delta` with PCM16 to base64, then `speech.audio.done` `[DONE]`. The flow demands `retry_badcase: false`;
  - without `stream_format`, the same model gives the whole WAV, 48 kHz, 16 bit, mono. So, this is how you create a new voice. `retry_badcase: false` you need here, because the model is tuned to the flow, so the bridge itself remakes the sample of a strange length (outside 3–15 s) with the following seed;
  - `voice_ref: {"type": "path", "path": …}` — path to the sample on the server, `(style)текст` - feed;
  - `options.seed` deterministic: The same seed gives the same sound.

## Current design

`tts-service/deploy/voxcpm`: `run.sh` raises `audiocpp_server` to 127.0.0.1:47836 and `server.py`. It is a bridge that speaks to TTS service over the former WebSocket protocol on the port 47831.

The voices remain the same: the samples in `~/gothic-ai/voxcpm/voices` were created by the PyTorch version, and the bridge clones them. If one of the processes fails, `run.sh` is released and systemd restarts both.

Measurement of the deployed service with Mac (`gothic-tts say --provider voxcpm`, Xardas, the same lines as Inworld at the beginning):
- ready through 3 with after restart, takes 3,1 GB;
- first 0,31–0,32 sound with, first line after 0,6 start with;
- RTF 0,26–0,31 on 3–6 lines with;
- slapstick-slapping, too;
- A new voice is created for 1,5 s

## What else can I do

- **bf16 GGUF**, if Q8_0 sounds worse on hearing: +1,7 GB of scales.
- **One process with Voxtral.** It will save CUDA context (~0,3 GB), but will connect ASR and TTS: the fall of one will drop the other, and they will have to be deploited together.
