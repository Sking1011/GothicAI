#  TTS leaderboards, independent delay measurements and NPC (voice acting practice slice on the game 2026-10-11)

Context: Hobby mod for Russian Gothic 2 (OpenGothic), Python asyncio server  NPC (1–3 sentences, Russian), your voice for each NPC. Basic candidate: Google Gemini 3.8 Flash TTS + Voice Design. Here is only a comparative picture of providers and practice in games; detailed analysis of specific providers is done by colleagues.

Notes: **[verified]** read in the original source (leadboard page, GitHub API repository, official press text); **[secondary]** blog/aggregator/news that retell the source; **[vendor]** publication; **[snippet]** it is only visible in the search results, the page has not opened; **[inference]** conclusion. All Elo numbers of different leadersboards are incomparable (different scales, sets of models and prompts).

## 1. Current ratings: Artificial Analysis, TTS Arena V2, Design Arena, other 2026 leaders of the year

### Takeaway
Main Arena Leaderboard (Artificial Analysis Speech Arena, filmed 2026-10-11) leads ElevenLabs Eleven v4 Turbo (1327), Gemini 3.8 Flash TTS at 5 (1272) and the cheapest model in the top five ($16.5 for 1M counter-symbols $40–80 at ElevenLabs). Confidence intervals are around ±16–19 Elo, so the first 4–6 places are statistically almost drawable. On the second independent leaderboard (Voice Arena, US English) Gemini 3.8 Flash-Lite at 1 Gemini 3.8 Flash on 4-. All human-preference ratings are essentially English-language.

### Cited Findings

**Artificial Analysis (AA) Text-to-Speech / Speech Arena: top rating, removed 2026-10-11** [verified] — [AA TTS Leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard)

| # | Model | Provider | Elo | $ / 1M simulator. |
|---|---|---|---|---|
| 1 | Eleven v4 Turbo | ElevenLabs | 1327 | 40.0 |
| 2 | Eleven v4 | ElevenLabs | 1323 | 80.0 |
| 3 | Qwen-Audio-3.1-TTS-Plus | Alibaba | 1298 | 19.3 |
| 4 | Sonic 3.6 | Cartesia | 1284 | 49.0 |
| 5 | Gemini 3.8 Flash TTS | Google | 1272 | 16.5 |
| 6 | Qwen-Audio-3.0-TTS-Plus | Alibaba | 1264 | 19.3 |
| 7 | Realtime TTS-2 | Inworld | 1257 | 20.8 |
| 8 | Gemini 3.8 Flash-Lite TTS | Google | 1244 | 11.0 |
| 9 | Simba 3.2 | SpeechifyAI | 1243 | 6.6 |
| 10 | Breeze TTS 2 (open weights) | BreezeBlue | 1222 | 34.0 |
| 11 | Luna TTS | VUI Labs | 1218 | 15.0 |
| 12 | Realtime TTS-2 Flash | Inworld | 1217 | 10.4 |
| 13 | Gemini 3.1 Flash TTS | Google | 1212 | 18.3 |
| 14 | StepAudio 2.5 TTS | StepFun | 1209 | 85.0 |
| 15 | v3 Conversational | ElevenLabs | 1207 | 50.0 |
| 16 | Sonic 3.5 | Cartesia | 1191 | 49.0 |
| 17 | Soniox TTS Real-Time v2 | Soniox | 1179 | 14.2 |
| 18 | Eleven v3 | ElevenLabs | 1176 | 100.0 |
| 19 | Speech 2.8 HD | MiniMax | 1173 | 100.0 |
| 20 | Lightning V3.1 Pro | Smallest.ai | 1172 | 19.5 |

- Metadata pages on 2026-10-11: in the ranking of 96 models, including 16 with open weights;  1 500–7 300 votes for the model; accent filters (All/US/UK) and category of prompts (Knowledge Sharing, Assistants, Entertainment, Customer Service); model release date from 2016-09 to 2026-09. The cheapest model Kokoro 82M v1.0, $0.7 for 1M simulator., Elo 1064. On the **no-columns latency/TTFA** leaderboard itself, there is only Elo and price — [AA TTS Leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard) [verified]
- Confidence intervals: in the page upload they were displayed distorted ("±189", "±179"), but the 2026-09-25 image gives you ±14–19 (Sonic 3.6 1279±17, Gemini 3.8 Flash TTS 1265±17, Qwen-Audio-3.0-TTS-Plus 1259±16, Simba 3.2 1239±14, Gemini 3.8 Flash-Lite 1239±16, Breeze TTS 2 1205±16),  2026-09-28 Eleven v4 is included with the 1319±19 — [Digital Applied, 2026-09-24/refresh.](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]; search Eleven v4 1321±18 — [AA leaderboard (snippet)](https://artificialanalysis.ai/text-to-speech/leaderboard) [snippet]
- On the AA summary page, there's a new metric called "Pronunciation Robustness": the proportion of highlighted snippets that people evaluating recognized as being pronounced correctly  4 categories (separate terms, relevance in context, sequence accuracy, text normalization). Prompts are served without normalization; appraisers who fail attention-check are excluded; to 3 appraisers per clip. There are no specific numbers for models in unloading. Highest bandwidth: Amazon Polly Standard, 1306.5 SIMV/s. AA it is clear that the testing **english only** — [AA Text-to-Speech](https://artificialanalysis.ai/text-to-speech) [verified]
- The dynamics of the AA leader in 2026: 2026-06-03 №1 Alibaba Fun-Realtime-TTS 1219 (962 appearance)  Gemini 3.1 Flash TTS 1214, Inworld Realtime TTS-2 Research Preview 1209, Cartesia Sonic 3.5 1203, "24 Elo between the top five" — [AA article, 2026-06-03](https://artificialanalysis.ai/articles/fun-realtime-tts-new-text-to-speech-model-topping-artificial-analysis-leaderboard) [snippet]; 2026-07-28 lead Speechify Simba 3.2 (1229)behind him Qwen-Audio-3.0-TTS-Plus 1227, Gemini 3.1 Flash TTS 1213 — [search summary, the source is not precisely established](https://offlinetts.com/blog/tts-model-ranking-2026/) [snippet, unverified]
- Best open-weights model on AA  Breeze TTS 2 (Elo 1222), license research/non-commercial — [AA](https://artificialanalysis.ai/text-to-speech/leaderboard) [verified]; [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]. Previously, the search results were called the best open model Fish Audio S2 Pro (1123), without a date — [AA open-weights (snippet)](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice/open-weights) [snippet, outdated]
- AA Controlled Voice Arena: all models are compared on a single set of 8 cloned voices to separate model quality from the success of a particular voice.  X announcement from 2026-07-08 (date obtained by decoding ID post) — [AA on X](https://x.com/ArtificialAnlys/status/2074886571166462405) [snippet]

**Voice Arena (voicearena.com), US English, removed 2026-10-11** [verified] — [Voice Arena](https://voicearena.com)

| # | Model | Elo ± CI | TTFA P50 | Voices |
|---|---|---|---|---|
| 1 | Gemini 3.8 Flash-Lite TTS | 1083 ± 14 | no data | 734 |
| 2 | Eleven v4 | 1066 ± 12 | no data | 917 |
| 3 | Cartesia Sonic-3.6 Real-time | 1060 ± 13 | 340.5 ms | 1 123 |
| 4 | Gemini 3.8 Flash TTS | 1059 ± 12 | no data | 1 261 |
| 5 | Gemini 3.1 Flash TTS | 1054 ± 6 | 890 ms | 6 223 |

- Methodology: Bradley-Terry Elo with 95% CI vertically;  60 Subdomain Offers, Taken From Transcripts of Real Production Calls (Banks, Insurance, home services); blind voting, Elo delay is not affected; perceived TTFA = time to the first byte plus silence at the beginning of the clip [Voice Arena](https://voicearena.com) [snippet: the method is taken from the search summary on request "Voice Arena"The original source of the method was not opened; table verified]
- Photo by 2026-09-25: Gemini 3.8 Flash-Lite 1087±15, Sonic-3.6 1068±13 (341 ms), Inworld Realtime TTS 2 1058±15 (169 ms, 4 place) Speechify Simba 3.2 1032±6 (123 ms, 7) — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]

**Design Arena: TTS / "Audio arena", photo of 2026-09-02 (through a mirror benchmarklist.com)** [secondary] — [benchmarklist: Design Arena TTS](https://benchmarklist.com/arenas/design_arena_tts/)
- 1 Gemini 3.1 Flash TTS 1459; 2 Gemini 2.5 Pro TTS 1414; 3 Gemini 2.5 Flash TTS 1371; 4 Eleven v3 1290; 5 xAI Grok TTS 1254; 6 OpenAI GPT-4o Mini TTS 1225; 7 Microsoft MAI-Voice-2 1190; 8 Hume Octave 2 1162; 9 Cartesia Sonic 3.5 1149; 10 Inworld TTS-1.5 Max 1149. Total 25 systems, number of votes not specified. There is no Gemini 3.8 or Eleven v4, so it is **obsolete** relatively AA. In another search, there was a version with 1429/1423/1381 for the same three Gemini — [search](https://benchmarklist.com/arenas/design_arena_tts/) [snippet]

**TTS Arena V2 (Hugging Face, TTS-AGI)**: the table was not obtained. Space rendered dynamically, in the given markup only the voting interface (counter "0/1000") — [HF Space](https://huggingface.co/spaces/TTS-AGI/TTS-Arena-V2), [hf.space](https://tts-agi-tts-arena-v2.hf.space/leaderboard).  offlinetts.com blog says it has removed its previously published TTS Arena tables because it can’t reproduce them — [offlinetts](https://offlinetts.com/blog/tts-arena-leaderboard-2026/) [secondary]

**Other 2026 leaders of the year**
- Open TTS Leaderboard (HF blog, 2026-09-30): objective metrics (WER/CER via Qwen3-ASR, RTFx, TTFA, speaker similarity in WavLM), ** open-source model only**, commercial API. Top English: Kokoro-82M, Supertonic-3, Fish S2 Pro; top-up Multilingual: k2-fsa OmniVoice, Fish S2 Pro, Fun-CosyVoice3-0.5B — [HF blog: Open TTS Leaderboard](https://huggingface.co/blog/open-tts-leaderboard) [verified]
- Deccan AI VoxClash: blind pairwise comparisons plus error tags (mispronunciation, prosody, code-switch, etc.); language English (India), Hindi, Telugu; 9 model; public v1 "soon" and no numbers — [Deccan VoxClash](https://deccan.ai/research/introducing-voxclash-a-tts-leaderboard-that-reveals-where-exactly-a-model-breaks-down) [verified]
- Coval TTS benchmark:  WER and TTFA (not preferences) 3 — [Coval](https://benchmarks.coval.ai/tts)

### Inferences
- [inference] "Top-10 " now AA (2026-10-11): Eleven v4 Turbo, Eleven v4, Qwen-Audio-3.1-TTS-Plus, Cartesia Sonic 3.6, Gemini 3.8 Flash TTS, Qwen-Audio-3.0-TTS-Plus, Inworld Realtime TTS-2, Gemini 3.8 Flash-Lite TTS, Speechify Simba 3.2, Breeze TTS 2. Models that are in the top-5 on both live leadersboards (AA and Voice Arena): Eleven v4, Cartesia Sonic 3.6, Gemini 3.8 Flash TTS.
- [inference] Gemini 3.8 Flash TTS as a basic candidate, we defend the link "quality / price" top-up-5 on AA top-4 on Voice Arena roughly  2.4 times lower than Eleven v4 Turbo and 4.8 times lower Eleven v4. Gemini 3.8 Flash-Lite ($11)  Voice Arena is even higher on AA on 28 Elo lower Flash. This pair is worth comparing blindly in Russian.
- [inference] Elo on AA "inflates" 1219 was1 june 2026And now it's about 11- place. Numbers from different months cannot be compared, only the places inside the same picture.
- [inference] All ratings are based on English prompts "assistant / call center / narrative". Short emotional lines of fantasy characters-RPG they don't measure in Russian.

### Gaps
- Up-to-date TTS Arena V2 (HF) table not received: dynamic render. How much this leaderboard is alive in 2026 is not known.
- Primary page Design Arena it does not open, there is only a mirror 2026-09-02where there are no models Gemini 3.8 and Eleven v4.
-  CI AA on 2026-10-11 not recovered (unloading artifact); substituted with CI from the image 2026-09-25.

## 2. Multilingual and Russian-language assessments: which commercial models sound better in Russian

### Takeaway
 2026-10-11 **no public human-preference leaderboard includes Russian**: AA 9 non-English languages  Voice Arena 10 tracks, VoxClash 3 language, Russian is not anywhere. In Russian, there are only objective WER benchmarks, where ElevenLabs v3, MiniMax Speech 2.8 HD and Qwen-Audio-3.0 close (WER ≈ 4.7–5.4%), there is no Gemini data for Russian. Russian-language articles on habr and vc.ru 2025–2026 are mostly SEO-selections without blind tests. The repeated (unproven) consensus is this: ElevenLabs v3 is the most expressive, Yandex SpeechKit best stresses.

### Cited Findings
- AA Multilingual TTS Arena (2026-09-22 announcement, date from ID post:)Japanese, Chinese (Mandarin,)Hindi, Spanish, German, French, Portuguese, Vietnamese, Arabic; **russian**. Voices are standardized through cloning, prompts are written by native speakers, voices are voiced by native speakers, and Elo is considered separately by language; >100 000  15–24 models for the language. Results Cartesia Sonic 3.6 №1 in 7 languages Sonic 3.5 leads in Portuguese Inworld Realtime TTS-2 №1 in tangerine (1185, against Sonic 3.6 1146 and StepAudio 2.5 1130);  Eleven v3 family in top -3 7 from 9 language [AA on X](https://x.com/ArtificialAnlys/status/2102490340678856997) [snippet:  HTTP 402 returned, content taken from the search summary]
- Voice Arena leads individual leadersboards for US English, Japanese, Brazilian Portuguese, Vietnamese, Arabic MSA, Hindi, Mexican Spanish, Mandarin, German and French; **russian** — [Voice Arena](https://voicearena.com) [verified]
-  VoxClash has no Russian in it — [Deccan](https://deccan.ai/research/introducing-voxclash-a-tts-leaderboard-that-reveals-where-exactly-a-model-breaks-down) [verified]
-  HF Open TTS Leaderboard does not mention Russian in commercial API  — [HF blog](https://huggingface.co/blog/open-tts-leaderboard) [verified]
- **CV3-Eval, russian WER** (cloning of voice, 16 languages,)analysis on Habra from 2026-09-15: Qwen-Audio-3.0-TTS **4.68**, ElevenLabs-v3 **5.38**, MiniMax-Speech-2.8-HD **5.39**, VoxCPM2 5.97, CosyVoice3-1.5B 6.64, CosyVoice3-0.5B 6.77, Qwen3-TTS-12Hz-1.7B-Base 7.40, Dots.TTS-2B 14.0. The author’s conclusion: the metric measures "acoustic smoothness", not quality (people on the Chinese benchmark give CER 1.26,  0.84), piece eat WER it is already hindering development TTS — [Hubr, Yandex Practicum](https://habr.com/ru/companies/yandex_praktikum/articles/1080414/) [secondary, review Qwen-Audio-3.0]
- **Technical report Qwen3-TTS, Russian** (vendor measurements, comparison with commercial API): WER Qwen3-TTS-12Hz-1.7B 3.212, ElevenLabs 3.878, MiniMax 4.281; similarity of 0.792 / 0.676 / 0.761 speaker, respectively — [Qwen3-TTS benchmarks (docs mirror)](https://www.mintlify.com/QwenLM/Qwen3-TTS/resources/benchmarks) [vendor/snippet]
- Habr (bothub, 2026-09-12): run one stress paragraph on 289 characters with 7 traps (date deflection, VAT amount, "e", homographs, Roman numerals, GOST numbers, Latin alphabet inside the Russian text) to OpenAI tts-1/tts-1-hd, ElevenLabs v3 / Multilingual v2 / Flash v2.5 / Turbo v2.5, Google Gemini 3.1 Flash TTS / Chirp 3 HD, Yandex SpeechKit, Silero, Piper, FireRedTTS3. **No blind audition, no points.** Verdict: "ElevenLabs v3 gives the most expressive result with pauses and intonation control," but with a 5 000 character limit per request; OpenAI clears; Yandex it is suitable for Russian-language commercial projects where closing documents are required. Prices for 1 000 SIMV.: tts-1 ≈ 2.66 ₽, tts-1-hd ≈ 6.43 ₽, Eleven v3 ≈ 26.60 ₽ — [How to voice text with AI in 2026 year](https://habr.com/ru/companies/bothub/articles/1081544/) [secondary]
- Repeated statements in Russian selections: "Yandex SpeechKit is best for Russian: accents, complex words"; "SaluteSpeech  SpeechKit is comparable"; "ElevenLabs correctly puts questioning, exclamation and sarcastic intonation" [genvoice.ru](https://genvoice.ru/blog/chem-zamenit-elevenlabs), [toolfox.ru](https://toolfox.ru/blog/speechkit-salutespeech-whisper), [dtf.ru](https://dtf.ru/craft/5188057-luchshie-ii-servisy-dlya-ozvuchki-teksta) [secondary, SEO-Selections, low confidence]
-  vc.ru ’s "top-ranking" scores include a "blind 2025 test of the year on a 2 000 person. 68% did not distinguish the service "Studio 24" from the announcer and "award" AI Russia 2025". This is marketing content, the source is not found — [vc.ru top_rating](https://vc.ru/top_rating/3007030-sintez-i-klonirovanie-golosa) [snippet, unverified]
- Number of languages declared by vendors: Gemini 3.8 Flash TTS 130, Gemini 3.8 Flash-Lite 101, ElevenLabs 70+, Fish Audio 83; there are no Russian-language benchmarks in the September review — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]
-  Skyrim/Mantella: XTTS gives "diverse and good" Russian voices, but for acceptable delay, a RTX 3070 or better is needed locally;  Piper has only 4 Russian voices, 2 of which are "robotic" voices Microsoft — [pikabu / ixbt (search-sum)](https://pikabu.ru/story/skyrim__llm_mod_mantella_14214310/author) [snippet, unverified]

### Inferences
- [inference] For Russian there is no external arbiter, so the choice of the provider for quality will have to make your own blind A/B on Gothic lines: short rough lines, proper names (Khorinis, Xardas, Minental,)homographs, her ". This is due to the absence of Russian in all arenas.
- [inference] Russian WER at top commercial models fits into the 3–5.5%. Intelligibility won’t be the main difference; the models will be distinguished by accents in rare words and names, as well as the naturalness and stability of the timbre.
- [inference]  Cartesia dominance in 7 from 9 non-English AA languages and stable  Eleven v3 ’s place in the top -3 shows strong multilingualism of these families. You can't transfer it to Russian without checking it.
- [inference] Gemini (3.1 / 3.8) it does not appear in any Russian quantitative comparison. This is a gap for our base candidate.

### Gaps
- No blind listening to Russian TTS with numerical results for 2025–2026 on habr or vc.ru was found (one potentially relevant habr.com/ru/articles/1020424 article returned the results to the researchers 403).
- No Russian data (WER, MOS, Elo) Gemini 3.8 Flash TTS, Inworld, Cartesia Sonic 3.6, Eleven v4.
- Complete CV3-Eval table with Russian WER for Gemini and Cartesia not found.

## 3. Independent Delay Measurements (time-to-first-audio) of API Streaming in 2026

### Takeaway
The main independent continuous measurement of TTFA makes Coval: open-source (Apache-2.0), english only, with 2026-06-03 measuring "perceived TTFA" with silence at the beginning. The fastest models fit  50–200 ms (Inworld Flash 2 75 ms, ElevenLabs Flash v2.5 185 ms), Cartesia Sonic 3.6 in 340–440 ms. Gemini 3.1 Flash TTS  Voice Arena showed **890 ms P50**,  Gemini 3.8 has no independent TTFA measurements. Our base candidate is likely the slowest in the top tier of quality.

### Cited Findings
- **Coval, 2026-09-08** (perceived TTFA P50, through the publication of participants): Fluxions vui 51 ms (IQR 27–66, P95 96, WER 5.3%); Inworld Flash 2 75 ms (P95 111, WER 5.3%); ElevenLabs Flash v2.5 185 ms (WER 6.5%); Gradium TTS 214 ms (P95 346, WER 4.9%); Soniox TTS Rt v2 255 ms (P95 311, WER 4.0%); Cartesia Sonic 3.5 269 ms (WER 5.8%); ElevenLabs Eleven v3 Conversational 320 ms (WER 4.3%); Cartesia Sonic 3.6 440 ms (WER 5.3%) — [Gradium: TTS Latency Benchmark 2026](https://gradium.ai/content/tts-latency-benchmark-2026) [vendor: Gradium self-involved]; [search-sum Coval](https://gradium.ai/blog/coval-perceived-ttfa-benchmark) [snippet]
-  Coval: 480 samples per model, window 1 day; perceived TTFA includes silence at the beginning of the clip, which "composes 28%" of the overall delay; TLS/WebSocket-(50–200 ms) and voice cloning are excluded; english only; WER is considered to be inverse STT with normalization jiwer. **All Coval to 2026-06-03 numbers are taken from round-trip** and new ones are incomparable — [Gradium](https://gradium.ai/content/tts-latency-benchmark-2026) [vendor]
- Coval, 2026-05-04 (round-trip, archaic): Gradium 155 ms, Cartesia Sonic-3 188 ms, ElevenLabs Turbo v2.5 264 ms, ElevenLabs Flash v2.5 288 ms, Deepgram Aura-2 313 ms, **OpenAI TTS-1-HD 2 295 ms** — [Gradium: Best Low-Latency TTS APIs 2026](https://gradium.ai/content/best-low-latency-tts-apis-2026) [vendor/snippet]
- Nari Labs: "Qwen3-TTS Fast" №2  TTFA on Coval, P50 63 ms, WER 3.8% (2026-09-14) — [Nari Labs blog](https://narilabs.com/blog/nari-labs-leads-coval-voice-ai-benchmarks/) [vendor/snippet]
- Speechify: TTFA the same Simba 3.2 model on the same Coval decreased from 379 ms to 106 ms, delay is determined by infrastructure, not the model — [Speechify blog (headline)](https://speechify.ai/blog/simba-3-2-first-audio-latency-coval) [vendor/snippet]
- **Voice Arena, TTFA P50** (removed 2026-10-11): Cartesia Sonic-3.6 340.5 ms; **Gemini 3.1 Flash TTS 890 ms**; for Gemini 3.8 Flash, Gemini 3.8 Flash-Lite and Eleven v4 are worth "NA" — [Voice Arena](https://voicearena.com) [verified]. Image from 2026-09-25: Simba 3.2 123 ms, Inworld Realtime TTS 2 169 ms, Gradium 236 ms, Gemini 3.1 Flash TTS 890 ms (the slowest measured) — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]
- Vendor applications without verification Cartesia "sub-90 ms", ElevenLabs "~75 ms" for v4 Turbo — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary/vendor]; Inworld TTS-1.5 (january 2026): P90 130 ms  Mini and 250 ms  Max — [search-sum](https://aiwiki.ai/wiki/inworld_ai/raw) [vendor/snippet]
- On the leaderboard AA there is no TTFA, there is only bandwidth (champion Polly Standard, 1306.5 SIMV / s) — [AA](https://artificialanalysis.ai/text-to-speech) [verified]
- Full production response time (not TTFA):  Latitude/Voyage Inworld TTS 0.9–1.4 s is challenged against ~4.3 s of "the nearest alternative" — [Inworld case study: Latitude](https://inworld.ai/customers/latitude) [vendor]

### Inferences
- [inference] If Gemini 3.8 Flash TTS behave 3.1 (~0.9 s before first sound in the United States) with TTFT LLM and the network  NPC will start to sound roughly through 1.5–2.5 s after the end of the player's line from Russia or Europe. We need a pipeline for offers (first offer immediately in TTS) and our own measurement from our network.
- [inference]  Coval and Voice Arena numbers shot in US/Europe; handshake ruled out. Keep a permanent connection (keep-alive/WebSocket) for our server, otherwise it will be added 50–200 ms.
- [inference] The spread of "one model: 379 → 106 ms" shows that the TTFA of a particular provider should be measured at home, in its region and text; leaderboards give only an order of magnitude.

### Gaps
-  benchmarks.coval.ai 's primary page renders JS and does not open;  Coval numbers are taken from the participants of the benchmark (Gradium, Speechify, Nari Labs), which creates a conflict of interest.
- There is no independent TTFA for Gemini 3.8 Flash/Flash-Lite TTS, Eleven v4/v4 Turbo, Qwen-Audio-3.x, and for non-English (Russian) text and from Russian networks.

## 4. Using TTS for NPC in released games and major mods (Inworld, ElevenLabs, ACE, Mantella, CHIM, Bannerlord, STALKER, Gothic)

### Takeaway
In commercial games, the dynamic voiceover NPC released a few. Fortnite Darth Vader (ElevenLabs Flash v2.5 + Gemini 2.0 Flash, may 2025), PUBG Ally on NVIDIA ACE (beta with voice) Latitude Voyage on Inworld TTS; Where Winds Meet  inZOI uses LLM without dynamic voice. In mods, the standard is set by Skyrim projects: Mantella (Piper by default, xVASynth, XTTS, OpenAI-compatible) and CHIM (23 TTS connector from ElevenLabs and Inworld to Kokoro and XTTS). For Gothic 2, there is already a live voice mod via ElevenLabs (near 19 "voice slots" and disk cache) and English AI voice Archolos with 70+ voices from Qwen3-TTS VoiceDesign. Gothic-fashion with dynamic LLM lines and Russian voiceover not found.

### Cited Findings
**Commercial games**
- Fortnite, Darth Vader (2025-05-16): The dialog generates Google Gemini 2.0 Flash,  ElevenLabs Flash v2.5 voice, recreated voice of James Earl Jones. Jones gave the rights to AI-playing voice, the heirs approved the use of the — [eWeek](https://www.eweek.com/news/fortnite-ai-darth-vader-sag-aftra-complaint/), [Droid Life, 2025-05-16](https://www.droid-life.com/2025/05/16/darth-vader-becomes-gemini-powered-conversational-ai-in-fortnite/) [secondary]. The players immediately forced him to swear — [Nintendo Life, 2025-05](https://www.nintendolife.com/news/2025/05/fortnite-turns-to-the-dark-side-with-ai-darth-vader-voice-and-of-course-its-been-swearing) [secondary]. SAG-AFTRA filed a complaint about unfair labor practices (ULP) in NLRB v Llama Productions (daughter Epic) — [eWeek](https://www.eweek.com/news/fortnite-ai-darth-vader-sag-aftra-complaint/) [secondary]
- PUBG Ally (Krafton + NVIDIA ACE): AI-partner with voice response in English, Korean and Chinese. The ACE stack includes UE5 plugins ASR, SLM and QQ TTS. Beta in Duos mode went to 2026-06-30 — [Windows Central](https://windowscentral.com/hardware/nvidia/pubg-adds-ai-squadmates-that-listen-loot-and-fight-like-real-players-powered-by-nvidias-ace-tech), [Wccftech](https://wccftech.com/nvidia-ace-pubg-ally-ai-teammate-beta//amp/) [secondary/snippet]
- inZOI (Krafton, early access with 2025-03-28): "Smart Zoi"is working on the on-device SLM based on NVIDIA ACE, locally, without cloud. Where Winds Meet (from the end of 2025): free LLM chat **textually** for a portion of secondary NPC, output only text and a fixed set of game flags. "Suck Up!" is based on the persuasion of GPT residents. As of the middle of 2026, no AAA game has been released with a basic quest dialogue written AI — [Cinevva: AI NPCs and Dialogue in Games (2026-07)](https://app.cinevva.com/guides/ai-npcs-dialogue) [secondary]
- Latitude Voyage (AI-native RPG, open beta): all the narrator and NPC votes on Inworld; "15M+ TTS- 6 -week calls"; 97% TTS-volume Inworld; TTS ≈ 6% all AI costs, about a quarter of the "price of a current premium" vendor (name unnamed); 0.9–1.4 s calling against ~4.3 s at the nearest alternative. Quote "inconsistency between dynamically generated voices was the deal-breaker" — [Inworld: Latitude](https://inworld.ai/customers/latitude) [vendor]
- Inworld  2026 has moved from a "NPC studio" to a B2B infrastructure;  2026 is out in January TTS-1.5 — [search-sum](https://www.eesel.ai/pt/blog/inworld-ai) [snippet]
-  GDC has a Tencent "Real-time speech AI for games: squad comms AI teammates and esports commentary" (presented by AWS); content not received — [GDC schedule](https://schedule.gdconf.com/session/real-time-speech-ai-for-games-with-tencent-squad-comms-ai-teammates-and-esports-commentary-presented-by-amazon-web-services/917546) [snippet]

**Skyrim / Fallout: Mantella**
-  art-from-the-machine/Mantella: 416 Star Repository, the latest push 2026-07-16, v0.14 Release Release 2026-04-21. TTS-modules in `src/tts/`: `piper.py`, `xtts.py`, `xvasynth.py`, `openai_compatible.py` (sends requests to the public `{URL}/v1/audio/speech`). ElevenLabs amongst the built-in — [GitHub API: Mantella](https://github.com/art-from-the-machine/Mantella) [verified]
- Documentation: Piper by default, "fast and local", "Piper only supports English"; xVASynth grant "greatest emotional range"; XTTS "highest quality", locally requires NVIDIA GPU (5000 series not supported) externally RunPod from $0.14eh — [Mantella docs: Installation](https://art-from-the-machine.github.io/Mantella/pages/installation.html) [verified]
- Remedies against delay in config (`tts_definitions.py`): `number_words_tts` (by default 3minimum number of words in a sentence before sending to TTS); `fast_response_mode` (playing the first line directly from exe, not through the game); `streamed_fast_response` (stream the first line from the TTS server); `lip_generation` (Enabled/Lazy/Disabled, shutdown "improve response times"); `allow_per_character_tts_overrides` (your TTS on the character); `xtts_accent` (transmits XTTS from the `lang_override` column to make NPC with one basic voice model sound different) — [Mantella tts_definitions.py](https://github.com/art-from-the-machine/Mantella/blob/main/src/config/definitions/tts_definitions.py) [verified]
- Mantella - recognizes speech in more than 20 languages, including (Russian major update, article 2025-03-01) — [Respawn Media](https://respawn.media/gaming/3h61p-npc-v-skyrim-stali-ponimat-russkuiu-rech-funktsii-ii-moda-shokiruiut) [secondary]

**Skyrim: CHIM (former Herika)**
- Active repository Dwemer-Dynamics/HerikaServer (branch `aiagent`, push 2026-10-09). In a file `tts/` **23 connector**: ElevenLabs (`tts-11labs`), Azure, Cartesia, Chatterbox, Convai, Coqui-AI, Deepgram, Google Cloud (`tts-gcp`), Higgs, Inworld, KoboldCpp, Kokoro, MeloTTS, Mimic3, OmniVoice, OpenAI, Piper, PocketTTS, StyleTTS2, XTTS, XTTS-FastAPI, xVASynth, Zonos (gradio). Plus `tts_fallback` (reserve provider), `tts_pronunciation` (pronunciation dictionary) and `player_tts`. The old abeiro/HerikaServer repository is marked as legacy — [GitHub API: Dwemer-Dynamics/HerikaServer](https://github.com/Dwemer-Dynamics/HerikaServer), [abeiro/HerikaServer](https://github.com/abeiro/HerikaServer) [verified]
- The old CHIM/Herika: ElevenLabs "produces the best results at the moment", but above 10 000 characters need a subscription; XTTS it is about 2–3 GB VRAM, on CPU it's slower [Nexus (search-sum)](https://nexusmods.com/skyrimspecialedition/mods/113445) [snippetNo date set, probably 2024]

**Mount & Blade II: Bannerlord**
- "Inworld Calradia" (Bloc, 2023): GPT plus TTS from Inworld AI — [eXputer](https://exputer.com/news/games/mount-and-blade-2-bannerlord-mod/) [secondary, obsolete]
- Maud "ChatAi": STTeh NPC voice through Player2 or Azure — [smods catalogue](https://catalogue.smods.ru/archives/408100) [snippet]

**STALKER Anomaly / GAMMA**
- TALKER (danclave): LLM-reflection generator that triggers game events, each NPC has its own personality profile; OpenAI-loans are no longer required, the model can be changed. 57 star, push 2026-08-20. Separate addon TALKER-TTS (ForgottenHistory, push 2025-09-07); what's TTS, not established (README 404) — [GitHub search via gh](https://github.com/danclave/TALKER) [verified metadata], [(description)](https://verifico.duckdns.org/danclave/TALKER) [secondary]

**Gothic 2**
-  oscarrc91 mod to Nexus (gothic2/mods/155): live voiceover of Gothic II **via your own account ElevenLabs** "dialogs in the language you play". Each subtitle is sent at the time of the line, the audio is played instead of the original and **disk-based**. Repeated lines (street chatter, standard hero phrases, fighting screams) are not generated again. There is no mass pregeneration. They're voiced **near 19 "voice slots"**Like the original, where hundreds of NPC they share a small set of voices not every character on a single basis [Nexus Mods: gothic2/mods/155](https://www.nexusmods.com/gothic2/mods/155) [snippet: page back 403, description from the search results]
- "The Chronicles of Myrtana: Archolos — Full English AI Voiceover" (gothic2/mods/138): 70+ custom voices designed via **Qwen3-TTS VoiceDesign** (pre-generated voiceover, non-dynamic) — [Nexus Mods: gothic2/mods/138](https://www.nexusmods.com/gothic2/mods/138) [snippet, 403], [ModDB: Archolos AI VO pack](https://www.moddb.com/mods/the-chronicles-of-myrtana-archolos-english-voice-over-pack-ai-generated)
- Other English-language AI voiceovers of Gothic 2 mods (static, not LLM): "Gothic 2 New Balance English Dubbing" (translated via GPT-4, voice of ElevenLabs), Awakening, Way of the Sleeper, Valendor, Velaya — [Nexus: New Balance dubbing](https://www.nexusmods.com/gothic2/mods/78), [Way of the Sleeper](https://www.nexusmods.com/gothic2/mods/112), [Valendor](https://www.nexusmods.com/gothic2/mods/114) [snippet]
- MelodyCheetah/gothic-2-ai-npc-edition: "every NPC in Khorinis now responds to open-ended questions"; LLM via Ollama or OpenAI-compatible API; "AI-generated voice in Gothic-like tone"is mentioned without specifying the provider; 1 star, 5 commits — [GitHub](https://github.com/MelodyCheetah/gothic-2-ai-npc-edition) [verified]

**Platforms for NPC**
- Convai: payment for interactions, there is a free tariff, indie plan $29/month on 3 000 interaction. Inworld: TTS near $5–25 for 1M symbols (assessment of the guide) — [Cinevva (2026-07)](https://app.cinevva.com/guides/ai-npcs-dialogue) [secondary]

### Inferences
- [inference] The pattern of "voice slots + disk cache" from Gothic-mode with ElevenLabs is directly transferred to us: in the original about 19 acting voices by hundreds of thousands NPC. This is in line with the Voice Design idea (designing N timbres and assigning them to NPC) and limits the number of votes that need to be monitored for stability.
- [inference] The modding community has almost no Gemini TTS:  CHIM connector only to Google Cloud (`tts-gcp`,  Cloud TTS / Chirp)is not likely to have Mantella. With Gemini 3.8, we are moving away from the beaten path, not from the leaderboards.
- [inference] Architecture "provider-agnostic TTS-adapter + fallback + pronunciation dictionary + per-NPC override"(as in CHIM and Mantella) has become the de facto standard for mature AI-NPC modes. It should be laid from the first day.

### Gaps
- Not a single Russian-language mod (Gothic, STALKER, Skyrim) with dynamic LLM lines and cloud-based Russian voiceovers, which has a quality or delay report, was found.
- What TTS use TALKER-TTS and gothic-2-ai-npc-editionnot established.
-  Nexus (403) and Krafton (401) Press Releases are not directly open;  TTS model in PUBG Ally (NVIDIA Riva/Magpie or other) not confirmed.

## 5. Practical problems of NPC voiceover: delay budget, cache, hour cost of play, voice stability, licenses and consent of actors

### Takeaway
Latency reference: Voice NPC should start responding with less than ~0.8–1 s, cloud round-trip in 1–2 s is perceived by players "as hanging". Hence the pipeline for sentences and the cache of repeatable lines. The cost of TTS for our script is penny with Gemini 3.8 Flash near $0.2 hour of play (estimation) the main risk is not in money, but in the stability of the timbre between generations. Legally, the (SAG-AFTRA 2025) Union Rules requires explicit written consent to digital voices of actors. Cloning the voices of the Russian dubbing Gothic without consent even in a hobby fashion is risky.

### Cited Findings
**Delay**
- " ~800 ms responses feel conversational"; cloud round-trip adds 1–2 s, which is perceived as a "stall" — [Cinevva (2026-07)](https://app.cinevva.com/guides/ai-npcs-dialogue) [secondary]
-  NPC: round-trip is less than the 1 s. Budget breakdown: 30–50 ms network, the first partisan hypothesis of STT 100–150 ms, TTFT LLM 200–300 ms (with prefix cache) first TTS 80–150 ms sound from streaming providers, orchestration and guardrail 50–100 ms. A well-optimized local pipeline gives 250–540 ms end-to-end if you stream LLM tokens in TTS along the offering boundaries — [FutureAGI: sub-500ms voice AI guide 2026](https://futureagi.com/blog/sub-500ms-voice-ai-guide-2026/) [secondary/snippet]
- Mantella cuts response to sentences (at least 3 words), can stream the first line and disable the generation of lip files for speed — [Mantella tts_definitions.py](https://github.com/art-from-the-machine/Mantella/blob/main/src/config/definitions/tts_definitions.py) [verified]

**Cash**
- Gothic- ElevenLabs mod saves every line generated to disk and does not regenerate repeatables (street phrases, standard hero phrases, battle screams). On-demand generation only — [Nexus: gothic2/mods/155](https://www.nexusmods.com/gothic2/mods/155) [snippet]
-  CHIM has separate fallback provider modules and pronunciation dictionary — [HerikaServer](https://github.com/Dwemer-Dynamics/HerikaServer) [verified]

**Cost**
-  AA price per 1M characters (2026-10-11): Gemini 3.8 Flash TTS $16.5; Gemini 3.8 Flash-Lite $11.0; Eleven v4 $80; Eleven v4 Turbo $40; Cartesia Sonic 3.6 $49; Inworld Realtime TTS-2 $20.8 / TTS-2 Flash $10.4; Qwen-Audio-3.1-TTS-Plus $19.3; Simba 3.2 $6.6; MiniMax Speech 2.8 HD $100; Eleven v3 $100 — [AA](https://artificialanalysis.ai/text-to-speech/leaderboard) [verified]
- Gemini 3.8 Flash TTS: $16.49/1M simv $0.0135 minutely; Flash-Lite $11.03 ≈ $0.009/min. It is alleged that this **promo price to 2026-12-31, with 2027-01-01 it will double** — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondarycheck with Google]
- The dialog generated costs money "every single time it's produced, per NPC, per player, per conversation" — [Cinevva](https://app.cinevva.com/guides/ai-npcs-dialogue) [secondary].  Latitude Voyage TTS is about 6% of all AI expenditures — [Inworld: Latitude](https://inworld.ai/customers/latitude) [vendor]

**Stability of voice**
- Latitude: the inconstancy of voice between the generations was "deal-breaker", because "a cast that shifts character between generations breaks the illusion" — [Inworld: Latitude](https://inworld.ai/customers/latitude) [vendor]
- AA  Controlled Voice Arena (8 of identical cloned voices) was introduced to separate the quality of the model from the quality of the voice (2026-07-08) — [AA on X](https://x.com/ArtificialAnlys/status/2074886571166462405) [snippet]
- Mantella distinguishes NPC from one base model by substituting the "accent" XTTS (`xtts_accent`) — [Mantella](https://github.com/art-from-the-machine/Mantella/blob/main/src/config/definitions/tts_definitions.py) [verified]

**Licenses and consent**
- SAG-AFTRA Interactive Media Agreement 2025 ratified **2025-07-09**- " Yes, yes 95.04%. It ended a nearly year-long strike by video game actors. Terms: Separate written, "clear and conspicuous, reasonably specific"consent to create and use a digital voice line; description of intended use; compensation for line-generated speeches; report line; the right to suspend the generation of new material during a strike.  +15.17% rates rise immediately and then 3% per year — [Frankfurt Kurnit (fkks)](https://ipandmedialaw.fkks.com/post/102ksuq/new-sag-aftra-2025-interactive-media-agreement-approved-by-members), [Decrypt](https://decrypt.co/329479/video-game-performers-ai-consent-rules?amp=1) [secondary]. Divergence: fkks writes "15.7% compounded", Decrypt writes 15.17%.
- Even with the consent of the heirs (Vader/James Earl Jones), the union filed a ULP complaint because the work was handed over to AI without negotiation — [eWeek](https://www.eweek.com/news/fortnite-ai-darth-vader-sag-aftra-complaint/) [secondary]
- Licenses of open models popular in mods XTTS v2 under Coqui Public Model License (non-commercial) F5-TTS under CC-BY-NC-4.0, Piper under MIT — [PromptQuorum](https://www.promptquorum.com/power-local-llm/local-tts-voice-cloning-piper-coqui-xtts) [secondary]; Kokoro 82M under Apache 2.0, Voxtral TTS under CC BY-NC 4.0, Breeze TTS 2 for research and non-commercial use only — [Digital Applied](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced) [secondary]

### Inferences
- [inference] **Estimation of the cost of an hour of play** (my)calculation: a NPC line of 1–3 sentences ≈ 150–250 characters;  ~60 lines NPC per hour is ≈ 12 000 characters/h. It turns out Gemini 3.8 Flash ≈ $0.20/h (E $0.40eh after a possible doubling of the price in 2027), Flash-Lite ≈ $0.13/h Inworld TTS-2 ≈ $0.25/h Eleven v4 Turbo ≈ $0.48/h Eleven v4 ≈ $0.96/h Sonic 3.6 ≈ $0.59/h Simba 3.2 ≈ $0.08eh. Even continuous speech (- 50–55 thousand SIMV/h for Russian ≈ $0.0135) /min bye Gemini 3.8 Flash roughly $0.8 hourly. For a single player, TTS 's cost does not choose a provider; more important than subscription limits and RPM.
- [inference] Budget for our pipeline LLM TTFT (hundreds of ms) + TTS TTFA (Gemini 3.1 ≈ 0.9 s, 3.8 unknown +) network. The goal of "first sound less than ~1–1.5 s after player line" is only real when streaming LLM, sending the first sentence to TTS immediately and constantly connecting. Short remarks ("Hmm...", "What do you want?") can be cached in advance and played as a filler, masking the delay. Filler, I've taken it out myself; there is no such thing as a Gothic-mode cache.
- [inference] The stability of the timbre between generations should be closed at the product level: a fixed "voice slot" on the NPC archetype (like the ~19 of the original slots), stored Voice Design parameters or reference, regress check on reference phrases. Latitude he calls it the main criterion.
- [inference] For hobby fashion, the trade union rules of SAG-AFTRA are not formally applicable (Russian actors dubbing, non-profit project) but the ethical and legal principle is clear: it is risky to clone recognizable voices of the Russian localization Gothic without the consent of the actors. More secure synthetic voices from Voice Design, which are only in "the spirit" of the original.

### Gaps
- No GDC 2025–2026 report or post-mortem with specific numbers " TTS cost per hour of play" or "cache hit share" for dynamic hits has been found NPC; there's only a Vendor case Latitude.
- The Russian legal status of voice cloning (protection of the citizen’s voice in the Civil Code of the Russian Federation, the draft law discussed) has not been investigated within this task.
- There is no data on how often users of mods (Mantella, CHIM) actually choose cloud TTS versus local ones; there are only recommendations in the documentation.
