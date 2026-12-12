# MTP for Gemma 4 12B: Should we accelerate the fast model

Research and measurement 2026-11-09. Nothing's deployed in the job.

## Measurement result

** MTP doesn’t pay off on our lines: the first words and the full line were slower at 30–80 ms.** The drafter guesses only 24–40 % of the tokens of the Russian text at our temperature 0,6–0,7. In other people's measurements 60–80 %. Generation accelerated at a maximum of 13 %, and the breakdown of the prompt slowed down by 12–14 %, and for our short lines this outweighs.

| | No MTP | MTP, N=2 | MTP, N=3 | MTP, N=4 |
|---|---|---|---|---|
| Draft tokens accepted | — | 39 % | 30 % | 24 % |
| Generation, current/s | 80,5 (80,9 repeat) | 91,1 (+13 %) | 85,5 (+6 %) | 80,1 (0 %) |
| Warming up history, current/s | 2555 (2520 repeat) | 2205 (−14 %) | 2248 (−12 %) | 2210 (−14 %) |
| First words before the first sentence, p50 / p90 | 894 / 1142 ms | 955 / 1236 | 936 / 1234 | 973 / 1261 |
| Full line (~46 tokens), p50 | 864 ms | 891 | 904 | 923 |
| 4 stream at once, five rounds | 5,2 s, 0 errors | 5,7 s, 0 errors | 5,6 s, 0 errors | 5,7 s, 0 errors |
| Video memory | 16,0 GB | 16,6 GB (+0,63) | 16,6 | 16,6 |

Measurement method:
- **Location:** `gothic-gemma` stopped with 11:56 to 12:10 UTC. In its place, the test server was raised on 127.0.0.1:47833 with the `run.sh` (`-np 4`, q8_0 KV, 64k), drafter and non-drafter. The requests came from the same machine, without a network.
- **Requests:** 40 hero moves from the recorded 2026-10-21 (133 move, 11 NPC), are selected uniformly. For everyone: warming up the story on the slot `i % 3`Then the first words with the hint (t=0,6) and a complete remark on the same phrase without prompting (t=0,7before 120 token). At the end – five rounds of 4 stream on slots 0–3.
- **draft:** `google/gemma-4-12B-it-qat-q4_0-unquantized-assistant`, 4 layer, translated by our assembly to Q8_0, 465 MB.
- **Repeat:** run without MTP repeated at the end (`base2`, 7 moves to the end of the window), the numbers coincided with the first within the 1–4 %.
- Scripts and summary lie next to: `extract.py` (requests from the track), `bench.py`, `driver.sh`, `analyze.py`, `summary.txt`.

The warm-up in the test bench is longer than in the game. Here the first words are analyzed ~1660 of new tokens, and in the game the average 166: the game warms up and the situation. Therefore, on live requests, the loss from slow parsing of the prompt is less, but the generation that can be accelerated, on ~15 tokens of the first words is a little bit less. At 40 % acceptance even in the game, the winnings are within ±30 ms, and the video memory goes +0,6 GB.

Why acceptance is low, not clear. Possible causes:
- russian text: drafting, apparently, was taught mainly in English;
- temperature sampling instead of greedy choice;
- q8_0 KV-cache of the main model (in May it was 0 %, we have 24–40 %, so there is no breakdown, but a small impact is possible).

You can separate them with a short run f16 KV, t=0 and the English phrase to check that the ligament is working at all. He did not change the game; he did not change the game.

**User decision 2026-11-09:** MTP no, we're not, we're closing the topic. It is worth returning if Gemma has long answers to hundreds of tokens or a drafter that better guesses the Russian one comes out.

On dev-ubuntu after the measurement nothing remains: folder `~/gothic-ai/gemma/mtp-test/` (drafter, conversion environment, logs) is deleted, `gothic-gemma` works as before. To repeat the measurement, the drafter must be downloaded and converted again (`convert_hf_to_gguf.py … --outtype q8_0`need transformers 5.x) and requests to re-extract from the route by script `extract.py`.

## Pre-measurement study

- **It's not another model.** MTP  Gemma 4 is a small "drafter" on 0,4 billion parameters  Google released to every Gemma 4 (5 May 2026). He guesses the following 2–4 token, and ours 12B check them out in one pass. The answers remain the same 12B: speculative decoding without loss, the distribution is the same.
- **It speeds up only generation, not analysis of the prompt.** In the reports for 12B one graphics card generates faster in 1,3–2,5 once. The analysis of the prompt at the same time in terms of reports is slower on the 22–30 %.
- **We almost have everything.** Our llama.cpp (0.6.0, `d812350`, 2026-10-05) is already able to do so `--spec-type draft-mtp`. The conversion script knows `Gemma4UnifiedAssistantForCausalLM` (the so-called class of drafter 12B QAT). Google we have a slew of sleeves trained for our QAT Q4_0. Conversions are needed transformers 5.x: 4.57 read `tokenizer_config.json` drafter.
- **We expected a moderate gain:** −30…−170 s to the full line and about zero for the first words. The measurement showed that this was optimistic (section above).

## What architecture is it

- Drafter - 4 of the transformer layer. It reads the KV cache and activation of the main model, meaning it doesn’t hold its copy of the context or recalculate it ([blog Google](https://blog.google/innovation-and-ai/technology/developers-tools/multi-token-prediction-gemma-4/), [check-out Gemma 4](https://arxiv.org/pdf/2607.02770)).
- Cycle: drafter offers N tokens 12B checks them with one pass → the longest matched prefix is taken plus one of its tokens. Generation rests on reading scales from memory, so checking multiple tokens is almost like a single step.
- The winning depends on the share of accepted tokens. In reports it is 45–90 %: in free text below, on template above.
- For 12B QAT there's a separate drafter `google/gemma-4-12B-it-qat-q4_0-unquantized-assistant` (bf16, 846 MB, Apache 2.0). The Google card requires the drafter to be QAT of the same precision as the main model. On Strix Halo QAT drafter lifted acceptance 12B with 71 up to 78 % ([boxwrench](https://huggingface.co/boxwrench/gemma-4-qat-mtp-assistant-heads)).

## What do other people say about the (12Bone-stream)

| Location | No MTP, current/s | S MTP | Source |
|---|---|---|---|
| RTX 4070 Super, Q4 | ~55 | ~140 (×2,5) | [dev.to](https://dev.to/everylocalai/how-to-get-2x-speed-on-gemma-4-with-multi-token-prediction-in-llamacpp-1b8e) |
| RTX 3060, QAT Q4, q8_0 KV | 34–39 | 63–67 (×1,6–1,95), acceptance 75–88 %; regular 45 % | [highreso](https://lp-soroban.highreso.jp/compute-cluster/blog/mtp-faster-generation.html) |
| RTX 5060 Laptop, 8 GB | 27,4 | 40,4 (×1,47), best N=2 | [llama.cpp #25357](https://github.com/ggml-org/llama.cpp/discussions/25357) |
| Strix Halo, Vulkan, QAT-drafter | 25,7 | 45,6 (×1,77) | [boxwrench](https://huggingface.co/boxwrench/gemma-4-qat-mtp-assistant-heads) |

Traps from the same sources:
- **Slowly parsing the prompt:**  RTX 3060 1000 → 730 current / s.  Qwen 3840 → 2978 current / s, −22 %: copying activations from GPU to each ubatch ([comparison HF](https://victor-mtp-on-hf-endpoints.static.hf.space/index.html)).
- **q8_0 KV  0 percent acceptance.** Corrected by 23 Commite May in [PR #23398](https://github.com/ggml-org/llama.cpp/pull/23398), our build is newer. But we have q8_0, so the first thing we look at is acceptance.
- **A few slots.** There have been falls with `--parallel 2/8` ([#25522](https://github.com/ggml-org/llama.cpp/issues/25522), fork Atomic). Almost all measurements are above - c `-np 1`. In our assembly, the state of MTP is set for each sequence (`n_seq = n_parallel`), but work with `-np 4` must be checked by yourself.
- `--cache-reuse`  MTP silently shuts down. We don't use it.
- U MoE (26B-A4B) winning ×1,2–1,3. It doesn’t matter to us: we have a tight 12B.

## Our load ( `gothic-gemma` magazine in 14 days)

3226 answers where generated from 4 tokens (classifier samples and warming up discarded):
- generation: average 35 tokens (p50 35, p90 50), **447 ms**, ~80 current/s (12,4 ms per token) RTX 3090;
- prompt analysis: on average 166 of new tokens the (rest is already in the cache after warming up), **234 ms** (p50 181, p90 342).

Generation is two-thirds of the model’s time per line, so MTP has something to accelerate.

## Pre-measurement winnings

Assumptions:
- generation is faster 1,3–2,0 times (3090 is closer to 3060/4070 in memory width, but we have Russian free text and a free text temperature 0,6);
- slow-down 0–30 %.

| | Current | S MTP |
|---|---|---|
| Full line (35 tokens) | 234 + 447 ≈ 680 ms | ≈ 510–650 ms (−30…−170) |
| First words, before the first phrase (~15 tokens) | 234 + ~190 ≈ 420 ms | ≈ 330–480 ms ( −95 to +60) |
| Warming up of the slot (2–5 thousand tokens, background) | ~0,7–1,7 s |  +30 %: Warm-up may not be in time for the end of the hero's sentence |

VRAM:  Q8_0 ~0,45 GB drafter and ~0,5 GB buffer computation, only about +1 GB.  dev-ubuntu Free ~8,5 GB (16,0 from 24,6 GB is occupied, 2026-11-09).

Most of all, the long outputs of Gemma will win: Gemma voice on the moves of Sol, SVM retelling, memory summaries. The first words will win the least.

## How do you do it

1. Download `google/gemma-4-12B-it-qat-q4_0-unquantized-assistant` to dev-ubuntu and convert your build: `convert_hf_to_gguf.py` → Q8_0 (Q6_K is not worse in acceptance, according to the assemblage #25357). Ready GGUF from the community (`Janvitos/gemma-4-12B-it-qat-assistant-MTP-Q8_0-GGUF`) do not take: convert your own.
2. In `server/deploy/gemma/run.sh` add `-md models/<драфтер>.gguf --spec-type draft-mtp --spec-draft-n-max 3` (to be added 2/3/4). Leave the rest as is `-np 4`, q8_0 KV, 16k slot.
3. The code of the AI server does not change: API is the same.

## Receipt (by it and by it)

Measuring A/B on the same recorded requests, server with and without MTP, everything else is the same:
- **request:** `gothic-ai replay-first-words … --quick-url <тестовый адрес> --runs 3` and a set of full lines from the tracks;
- **number:** time to first phrase (p50/p90), full line time, `prompt eval` and `eval` from `print_timing`, draft acceptance from server log, long prompt warming time, VRAM;
- **stability:** 4 slot at once + change classifier on the 3 slot, without falls and without 0 % acceptance;
- **accept if:** p50 time to the first phrase is not worse, the full line is faster at least at 100 ms, warming up slower than at least one time 15 %. Quality is not separately assessed: the method without losses. We only look at the texts with our eyes for breakdowns (repeats, cliffs).

Where to measure: second 12B not placed near the worker with a stock (~8,5 GB is free). Options 10–15 minute stop `gothic-gemma` and measure in its place when no one is playing, or measure in its place Ryzen (RTX 3080), knowing that the numbers will not be the same as 3090.

## Sources

- [Google: MTP-drafters Gemma 4](https://blog.google/innovation-and-ai/technology/developers-tools/multi-token-prediction-gemma-4/)
- [Gemma 4 MTP in Transformers](https://ai.google.dev/gemma/docs/mtp/mtp)
- [InfoQ](https://www.infoq.com/news/2026/05/gemma4-multi-token-prediction/)
- [llama.cpp PR #23398: Gemma4 MTP](https://github.com/ggml-org/llama.cpp/pull/23398)
- [llama.cpp #25357: 12B  8 GB](https://github.com/ggml-org/llama.cpp/discussions/25357)
- [llama.cpp #25522: slot-fall](https://github.com/ggml-org/llama.cpp/issues/25522)
- [MTP on RTX 3060](https://lp-soroban.highreso.jp/compute-cluster/blog/mtp-faster-generation.html)
- [MTP against other means in llama.cpp](https://victor-mtp-on-hf-endpoints.static.hf.space/index.html)
- [QAT-drafter GGUF](https://huggingface.co/boxwrench/gemma-4-qat-mtp-assistant-heads)
- [ QAT Drafter Card 12B](https://huggingface.co/google/gemma-4-12B-it-qat-q4_0-unquantized-assistant)
