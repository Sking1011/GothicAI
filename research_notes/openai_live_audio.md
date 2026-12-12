#  OpenAI (Realtime, GPT-Live) live audio for NPC voices: is it suitable for us and is it possible to have custom voices

Date: 2026-10-11. Question: " is OpenAI live voice service suitable for Gothic AI and can you put your own votes.

Marks:
- **[measurement]** — verified by our token "Sign in with ChatGPT" 2026-10-11 (probe scripts, outside of repository);
- **[dock]** — official OpenAI or Microsoft Foundry documentation, page read;
- **[secondary]** — news, blogs, forum;
- **[conclusion]** — my reasoning.

## Summary

1. ** ChatGPT subscriptions cannot be used to get OpenAI voice.** Our token allows only recognition (`gpt-realtime-whisper`, already used). Realtime opens the session, but any response falls with `server_error` and zero token spending. GPT-Live, TTS and endpoints of custom voices respond 401. [measurement]
2. **There is a paid API key.** Landmark `gpt-realtime-2.1` near $0,10 in a minute `-mini` near $0,03, GPT-Live $0,05 minute of session plus back-end. [price-out]
3. ** OpenAI has castom voices, but we are not available.**
   - They are only for "eligible customers"through the sales department, up to 20 votes per organization. [dock]
   - Consent recording: the voice owner reads the phrase consent. Therefore, the voices of actors of the Russian dub Gothic so not get, even if access was. [dock] This is in line with our decision in MVP non-cloning.
4. **Built-in voices** — 10  Realtime and 13 in TTS. These are the voices of "assistants", in Russian they sound with a neutral, non-native accent. Style, tempo and emotion can be set with instructions, timbre can not be. [dock, secondary]
5. **Conclusion: We are not suitable, and we do not need a replacement.**  `main` already has NPC ( `b0284f6`): `tts-service` with VoxCPM2 on dev-ubuntu. The voice is created by text description from the persona, the first sound through 0,07 s – that is, we already have our own Russian voices, and without cloning people. OpenAI live-audio compared to this:
   - it would replace the brain with a NPC (`gpt-6.1-sol` with personas, memory and tools) voice model;
   - requires a paid key;
   - it only gives stock "assistant" voices.
   
   As a spare key provider in `tts-service` already exists `openai` (`/audio/speech`). [conclusion]

## What's OpenAI for October 2026

| Model | What it does | Cost (API) | Source |
|---|---|---|---|
| `gpt-realtime-2.1` | Speech → speech in "turn, GPT-5"class reasoning, tools, context 128K.  2026-07-06, p95 latency 25 % lower than `gpt-realtime-2` (May 2026) | $4 text $32 audio to the entrance $64 snoop 1M token | [secondary: DataNorth, forum OpenAI] |
| `gpt-realtime-2.1-mini` | Same thing, faster and cheaper, weaker | $0,60 / $10 / $20 | [secondary: DataNorth] |
| `gpt-live-1` | Full Duplex: Listening and speaking at the same time, deciding when to respond. Reasoning and tools **delegate** backend: Responses-model or our application. In API with 2026-09-10 | $0,05 minute of session (silence is also considered) + backend separately | [dock: model, Foundry] |
| `gpt-realtime-whisper` | Stream recognition we (already use it as a backup ASR) | $0,017/min | [secondary: forum] |
| `gpt-realtime-translate` | Simultaneous interpretation | $0,034/min | [secondary: forum] |
| `gpt-4o-mini-tts` (snapshot 2025-12-15) | Ordinary TTS with `instructions` (field accent, emotion, pace, whisper) | tokens, order $0,015min | [dock]; the price of memory, not checked |

Estimating the price of a minute of talk for Realtime [ output ]: audio tokens go approximately 10 per second to input and 20 per second to output. For `2.1` near $0,02 minute player $0,08 minute NPC, plus text persona and story at every turn (cache cheap).  `mini` is about three times cheaper.

Delay: OpenAI leads to 0,80 lines change from GPT-Live  1,41 vs `gpt-realtime-2.1` [ secondary: forum, according to the OpenAI]. The first words of the text appear in 2,6–2,8 with (`gpt-6.1-sol`).

## Access through our [ subscription is metered]

 `~/.config/gothic-ai/chatgpt.json` token, client `dynamic_agent_client`.

| What | Result |
|---|---|
| `GET /v1/models` | 200, but the list is blank; `GET /v1/models/<id>` → 403 `Missing scopes: api.model.read` |
| Realtime `wss://…/v1/realtime?model=gpt-realtime-2.1` (also `-2.1-mini`, `gpt-realtime-2`, `gpt-realtime`) | `session.created`  0,6–1,7 comes with `session.update` is accepted.  `response.create` gives you `response.done` status `failed`, `server_error`, usage = 0. So at any input: audio PTT or text, and at any output: audio or text only |
| Same thing with an ephemeral key (`POST /v1/realtime/client_secrets` → 200, `ek_…`) | Same one `server_error` |
| `wss://…/v1/live/sessions` (GPT-Live) | 401 `rejected_by_access_enforcement / no_matching_rule` |
| `POST /v1/audio/speech` (`gpt-4o-mini-tts`) | 401 `rejected_by_access_enforcement` |
| `GET /v1/audio/voices`, `/audio/consent_phrases`, `/audio/voice_consents` | 401 `rejected_by_access_enforcement` |

 status.openai.com did not have Realtime or Audio incidents at the time, so `server_error` is more likely to be a subscription route restriction than a crash. Similar to `missing_compute_residency_info` for `gpt-4o-*-transcribe` (see project memory). The forum wrote that the OAuth route "later received support" for new versions, but we have 2026-10-11 this was not confirmed. Sessions for appeals: `sess_EXilvl3Qc9dhH3EtHAsce`, `sess_EXimynGvYuSCPD5vZ6Wd8`.

## Voices

**Built-in:**
- Realtime: `alloy`, `ash`, `ballad`, `coral`, `echo`, `sage`, `shimmer`, `verse`, `marin`, `cedar`. The best quality of `marin` and `cedar`. [dock]
- TTS: the same plus `fable`, `nova`, `onyx`, all in all 13. [dock]
- GPT-Live-1: his set 12 — Quartz, Ripple, Vesper, Willow, Stone, Gleam, Meridian, Bossa, Tempo, Beacon, Delta, Cinder. [dock]

**Limitations:**
- In Realtime, the voice cannot be changed after the first sound in the session. So, one session per session NPC. [dock]
- In GPT-Live, voice and instructions are set at start and do not change. [dock: Foundry]
- Languages: "Voices optimized for English". Russian is supported, but the accent "is neutralized,"there is no separate Russian pronunciation. [dock TTS, secondary]
-  GPT-Live language help lists English, Brazilian Portuguese and Filipino variants; russian. Microsoft the quality of the language is not guaranteed. [dock]
-  OpenAI rules require you to explicitly tell the listener that the voice is generated by AI. [dock TTS]

**Custom voices** ([guide](https://developers.openai.com/api/docs/guides/custom-voices)) [dock]:
- Access: "limited to eligible customers", included for organization through sales. After inclusion in the console, a tab appears Voices.
- Creation:
  1. Recording consent: the voice owner reads one of the ready-made phrases. Phrases are available in 16 languages, **including ru**. Any deviation from the text - rejection.
  2. Voice sample up to 30 s: wav, mp3, ogg, flac, etc.; recommended studio microphone and quiet room.
  - The model copies everything: timbre, tempo, energy, pauses, manner.
- API: `POST /v1/audio/voice_consents`, `POST /v1/audio/voices`, `GET /v1/audio/consent_phrases`. Voice connects as `"voice": {"id": "voice_…"}` in TTS, Realtime, Chat Completions with audio and audio GPT-Live.
- Limit: **no more than 20 votes for the organization**.
- In GPT-Live, the custom voice is supported only by English accents; sample - minimum 5 from speech.

What does [ mean for us]:
- Subscription does not allow access, and "eligible customers"is corporate customers through sales. For a personal project, chances are few.
- Cloning the voices of actors of dubbing without their consent is not possible either according to the rules of OpenAI, or by our decision in the film MVP. Their voices are only possible with living people who will record consent.
- The 20 limit would be a good match, by the way. In Gothic 2, NPC has a voice number (`DIA_<Npc>_<Info>_<voice>_<n>`, Xardas has 14,  15)hero, and the game has about two dozen voices.

## Is [ a good fit for us]

| Variant | Pluses | Cons for Gothic AI |
|---|---|---|
| **Realtime S2S** (`gpt-realtime-2.1`)  ASR → LLM chain | One model, voice response approximately through 1,4 s, tools work, Russian understands | I need a paid key.  NPC brain is a voice model, not `gpt-6.1-sol`: personas, memory and summaries will have to be transferred to the instructions of the session. Voices "assistant", with a non-native accent. You need to play the sound in the game (now the line - subtitles via `AI_Output` with lip animation). There is no control over the text before it is spoken |
| **GPT-Live-1** + our server is backend (client delegation) | Architecturally closest to us: the voice layer is separate, the brain is ours. Natural interruptions | I need a paid key. Russian is not on the list of languages. Our text is a **retell** model, not a literal (`session.commentary.append`)text, meaning NPC is not saying what the brain wrote. Full duplex with VAD vs. our push-to-talk (only available `input_audio.mute`). Pay for every minute of an open session, including silence |
| **Chain + Separate TTS Provider** ( `gpt-6.1-sol` text - voice) | We do not break anything: personas, memory, tools, subtitles remain. TTS — another provider with interchangeable implementations, such as ASR and LLM. You can choose a service with good Russian and your own voices | Added synthesis delay (in streaming TTS 0,1–0,3 from the first sound, according to the proposals). The voice must still be lost in the game |

**Recommendation:** OpenAI live-undress. The third option is already implemented in `main` (`tts-service`, VoxCPM2 with voices according to the description). It also revealed that the Codex voice via `codex app-server` on the subscription works only on WebRTC and retells the text  TTS is not good, it is the same as GPT-Live (`commentary` is retold).

If VoxCPM2 does not suit the quality of Russian, there are other versions of their voices without cloning people:
- **Qwen3-TTS** (Alibaba, Apache 2.0, january 2026). There's VoiceDesign -- voice by text description -- and 3 cloning from the sample. Russian supported, stream synthesis from 97 ms, 1,7B parameters. [dock HF]
- **ElevenLabs**: Voice Design, v3, Flash  75 ms, 70+ languages. Cloud and pay; there are country restrictions on the service. [secondary]
- **OpenAI `gpt-4o-mini-tts`** ( `openai` provider in `tts-service`): Cheap, instruction-driven, but only 13 stock voices and need a API key. [dock]

## What can we do next

- If you want to hear Russian in `marin`/`cedar`/`ash` or measure S2S in our phrases need APIkey OpenAI balance-bearing. Probe ready and requires a penny: 3 response on 5 s
- The key is placed outside the repository, in `~/.config/gothic-ai/openai.env` (`OPENAI_API_KEY=…`, 600 rights), next to the subscription tokens. Server, `asr-service` and `tts-service` are read by the server `OPENAI_API_KEY`.

## Sources

- [OpenAI: Custom voices (guide)](https://developers.openai.com/api/docs/guides/custom-voices)
- [OpenAI: Text to speech (guide)](https://developers.openai.com/api/docs/guides/text-to-speech)
- [OpenAI: Realtime conversations (guide)](https://developers.openai.com/api/docs/guides/realtime-conversations)
- [OpenAI: GPT-Live 1 model](https://developers.openai.com/api/docs/models/gpt-live-1), [Live conversations](https://developers.openai.com/api/docs/guides/live-conversations), [Live delegation](https://developers.openai.com/api/docs/guides/live-delegation)
- [Microsoft Foundry: What is GPT-Live?](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/gpt-live), [Use GPT-Live for real-time voice](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/gpt-live)
- [OpenAI Community: New Realtime Voice Models in the API](https://community.openai.com/t/new-realtime-voice-models-in-the-api/1380471), [Introducing GPT-Live-1 in the API](https://community.openai.com/t/introducing-gpt-live-1-in-the-api/1396471)
- [OpenAI: Updates for developers building with voice](https://developers.openai.com/blog/updates-audio-models)
- [DataNorth: gpt-realtime-2.1](https://datanorth.ai/news/openai-releases-gpt-realtime-2-1-voice-models)
- [TechCrunch 2026-05-07](https://techcrunch.com/2026/05/07/openai-launches-new-voice-intelligence-features-in-its-api/)
- [Rime: GPT-Live API capabilities and limits](https://www.rime.ai/resources/openai-gpt-live-api-capabilities-limits-and-alternatives) (rival OpenAI)
- [Hugging Face: Qwen3-TTS-12Hz-1.7B-VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign)
- [Fora Soft: ElevenLabs alternatives 2026](https://www.forasoft.com/blog/article/elevenlabs-alternatives)
- [OpenAI Status](https://status.openai.com/)
