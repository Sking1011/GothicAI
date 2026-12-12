# Reducing VRAM use and latency in Voxtral

 2026-10-11 measurements and measurements on a GPU server (RTX 3090 24 GB).

## Outcome

| Variant | VRAM | Delay after end of speech, p50 | WER (16 phrase) |
|---|---|---|---|
| Current: vLLM 0.31, bf16, `--gpu-memory-utilization 0.55`, `--max-model-len 2048` | 13,2 GB | 0,33–0,38 s | 8,3% |
| vLLM, -FP8 (`fp8_per_tensor`), `--max-model-len 768`, KV cache 1 GiB | 7,3 GB | 0,23 s | 8,3% |
| **audio.cpp, Q4_K, server, streaming mode** | **3,4–3,7 GB** | **0,14 with** | **8,3%** |
| audio.cpp, Q8_0, CLI, flow-mode | 5,6 GB | non-measured | 8,3% |

- **Quality hasn't changed.** No quantization has corrupted recognition. All the same mistakes, word for word.
  - Mistakes are mostly in names: "Lee" Beitarg "→ Libeterk,"Adanos" → "Adonos,"guardians" → "guardians".
  -  ru_16 is not a recognition error, but a synthesis error: Milena reads quotes " as "beck hear.".
- **Delay.** Time from the last audio to the finished text. Audio went with Mac at the pace of speech, chunks on 100 ms.
  - For vLLM, the yardstick `gothic-asr transcribe --realtime`.
  -  audio.cpp is a separate HTTP client at the same pace.
  - Customers are different, so the difference within ~0,05 is not indicative.
- **Recommendation: audio.cpp Q4_K.** Memory is four times smaller and 2–2,5 response is faster. Released ~9,5 GB: Enough decision- model for NPC and in reserve TTS.

## audio.cpp

- **Purpose.** [github.com/0xShug0/audio.cpp](https://github.com/0xShug0/audio.cpp):  C++/ggml engine for audio models, ~3,5 thousand stars, actively developing. Supports Voxtral Realtime in normal and streaming mode, and VoxCPM2.
- **Libra.** Official GGUF from Mistral: [mistral-experimental/AudioCPP-Voxtral-Mini-4B-Realtime-2602-GGUF](https://huggingface.co/mistral-experimental/AudioCPP-Voxtral-Mini-4B-Realtime-2602-GGUF). Q4_K weighs 2,9 GiB, Q8_0 — 4,75 GiB.
- **Build on a GPU server** (~7 minute):

  ```bash
  scripts/build_linux.sh --backend cuda --cuda-arch 86 --model-set custom --models voxtral_realtime,voxcpm2 --target audiocpp_cli --target audiocpp_server -j 8
  ```

  Service is put in script `asr-service/deploy/voxtral/install.sh`.
- **Server.** `audiocpp_server --config server.json`, model `"mode": "streaming"`. Flow input goes through `POST /v1/audio/transcriptions/live?model=…&sample_rate=16000&channels=1&sample_format=s16le`:
  - query body - raw PCM16 s `Transfer-Encoding: chunked`;
  - answer SSE on the same connection `transcript.text.delta`then `transcript.text.done`then `[DONE]`.
  - WebSocket no, you need a new provider in `asr-service`, the vLLM Realtime protocol is not suitable here.
- **Tail of a phrase.** The model is behind the sound on 480 ms `finish_stream()` the streaming mode does not fall silent at the end, unlike the vLLM. Therefore, the client after releasing the key himself sends 0,96 from silence with one chunk. GPU it processes it instantly, and it's already in 0,14 s. With 0,64, silence is sometimes cut off the last word.
- **Memory.**
  - CLI Q4_K: peak 3,7 GB.  Q4_K: 3,4 GB in Simple, 3,7 GB under Load.
  -  3,9 GB next to vLLM and VoxCPM Q4_K did not fit even with the stripped-down arenas: `stream_decode_cache_steps`, `*_graph_arena_mb`. Need to ~4 GBV free.
- **Parameters worth knowing:**
  - `voxtral_realtime.stream_decode_cache_steps` — the default 1024 step over 80 ms is ~82 with context;
  - `stream_batch_tokens` — it is only needed on a weak gland, 3090 is not needed.
- **Risks.**
  - Project young: API server can change, so the assembled version should be fixed by commit (now `73c5554`).
  - One model serves one request at a time. For a single player with push-to-talk, that's enough.

## vLLM: what can be done without changing the customer

From the service log, the current 13 GBs are folded like this:
- weight - 8,43 GiB;
- KV-cache - 3,15 GiB;
- peak activation - 1,02 GiB;
- CUDA-graphs - 0,17 GiB.

What can I do:
- **KV-cache.** One token Voxtral — 80 ms of sound and ~1,1 MiB KV. Now `--max-model-len 2048` is ~164 with sound, and our phrases are no longer than 30 with a sound. `--max-model-len 768` (~61 c) and `--kv-cache-memory 1073741824` save ~2 GiB.
- **FP8.** `--quantization fp8_per_tensor` (the old name `fp8` is obsolete).  3090 does not have FP8 computations, so vLLM includes Marlin W8A16: only the weights of the text decoder are quantized. Weights decrease from 8,43 to 4,66 GB, decoding accelerates.
- **Recycling.**  vLLM tests `--gpu-memory-utilization` against free memory. With `--kv-cache-memory`, it should be explicitly stated, for example `0.4`.
- **What's not.** AWQ  GPTQ for Voxtral Realtime is not going to vLLM: calibration falls on the audio encoder ([analysis](https://huggingface.co/ltl1605/voxtral-fp8-round2)). FP8 KV-cache is blocked FlashInfer.

## Other ports (not checked)

- [voxtral.cpp](https://github.com/andrijdavid/voxtral.cpp) — ggml, Q2–Q8, serverless, 36 stars.
- [CrispASR GGUF](https://huggingface.co/cstr/voxtral-mini-4b-realtime-GGUF).
- [voxtral-mini-realtime-rs](https://github.com/TrevorS/voxtral-mini-realtime-rs) — Rust/Burn, Q4 browser-wise WebGPU.

For the server on CUDA at audio.cpp better-mature.

## Done (2026-10-11)

- **Provider.** `voxtral`  `asr-service` now runs in audio.cpp: chunked POST,  SSE parsing, at the end of 0,96 with silence. Address is given in `GOTHIC_VOXTRAL_URL=http://<GPU-сервер>:47830`.
- **Service.** `gothic-voxtral`  GPU server is now `audiocpp_server` with Q4_K.
  - Set by `asr-service/deploy/voxtral/install.sh` script: it collects audio.cpp from a fixed commit and pumps GGUF.
  - The address for listening is taken from `~/gothic-ai/gothic-ai.env` (`VOXTRAL_HOST`).
- **vLLM for ASR removed:** venv,  bf16 weight from HF cache and unit. The backup provider is still `chatgpt`.
- **VoxCPM2 via audio.cpp** tested and deployed 2026-10-13: [voxcpm_memory.md](voxcpm_memory.md).

## Language (2026-10-14)

 Voxtral Realtime has no input for the language: the prompt is `<s>` and the paddings of `[STREAMING_PAD]`, the language model guesses itself. Sometimes she writes Russian in Latin: in the game logs were "Amost, samas osiasz mnie.", "Não dá, não dá", "Oh.".

Solution - patch to audio.cpp `asr-service/deploy/voxtral/audiocpp-language.patch`, `install.sh` imposes it after checkout:
- **How it works.** Request accepts `language=ru`. When choosing the next token, the decoder does not take tokens with letters of someone else’s writing. Logitations are still readable in CPU, so the mask costs ~0 ms.
- **What letters.** For `ru` permitted 33 russian letters, numbers and punctuation marks; latin alphabet, other Cyrillic alphabet banned (і, ї, ў) and quotation marks. Without the prohibition of quotation marks, the model in a difficult place enclosed the phrase in quotation ("marks Hee, bro!"). For en, fr, es, de, it pt and nl allowed in Latin. zh, ja, ko, ar and hi is not limited to.
- **Client.**  `voxtral` always translates the language of the phrase. Server without patch this parameter silently ignores.

Measured on synthetics (macOS, voice Milena; 30 short orders and lines, each at two speeds, 60 phrases):

| | `auto` | `ru` |
|---|---|---|
| The answer is Latin | 3 from 60 (`Vivo.`, `EIT.`, `E.T.`) | 0 |
| The rest of 57 phrases | — | word-for-word `auto` |
| Delay after end of speech | ~15 ms | ~15 ms |

In long phrases (`tests/audio`) the text is word for word. The mask corrects only the alphabet, but not the hearing: "Kill him!" with `ru` became "Beevo."and "Hey, you!" - "E.T.". But the "Hey" instead of `Ei,` is correct.

## Operational comment

`pkill` by PIDfile `vllm serve` kill API-process `VLLM::EngineCore` he is an orphan and keeps his memory.  `gothic-voxtral` did not start until EngineCore was killed by hand. Stop vLLM test by process group or by process group systemd.
