# Custom voices in Gemini 3.8 TTS and availability through OpenRouter

Date of study: 2026-10-11. Context: MVP does not have NPC voiceovers (see below. `docs/MVP.md`), note for the future when we come to TTS.

Marks:
- **[verified]**: verified from the source (official Google or OpenRouter documentation, public information API OpenRouter).
- **[measured]**: I asked for a public API OpenRouter from this Mac.
- **[community]**: branch on the developer forum, no official confirmation.
- **[secondary]**: news-blog.
- **[inference]**: my conclusion, not tested in practice.
- **[unverified]**: the statement was met, but could not be confirmed.

---

## TL;DR

1. ** Gemini 3.8 has custom voices.**  `gemini-3.8-flash-tts` and `gemini-3.8-flash-lite-tts` models are available in 2026-09-23, both of which are available in the GA. Supporting the Russian language. There are two kinds of voices:
   - **Voice Design**: voice by text description, no consent is required;
   - **Voice Replication**: clone on 10–30 recording plus recording of voice owner consent.
2. **There is no OpenRouter voice in Gemini .**
   - Both models are available, but only 30 ready-made voices are available.
   - All Gemini 3.8 (AI Studio and Vertex) are worth `supports_voice_cloning: false`.
   - Endpoint for creating voices (analogue `/v1beta/voices`) oo OpenRouter no.
3. ** OpenRouter cloning is available only in other models**: `fish-audio/s2.1-pro` (including `:free`); and `bytedance-seed/seed-audio-1-0`. This is a stateless clone: a sample is sent along with each request.
4. **For NPC Gothic best suited Voice Design directly Gemini API.** It is impossible to clone the voices of actors of Russian voice acting without their personal written consent.

---

## 1. Gemini 3.8 TTS: what

### Models [verified]

| Model | ID | Status | Languages | Price per 1M tokens (entry/output audio) |
|---|---|---|---|---|
| Gemini 3.8 Flash TTS | `gemini-3.8-flash-tts` | GA | 130+, russian | $0.50 / $9 to 2026-12-31, then $1 / $18 |
| Gemini 3.8 Flash-Lite TTS | `gemini-3.8-flash-lite-tts` | GA | 100+, russian | $0.50 / $6 to 2026-12-31, then $1 / $12 |

- Free tier: all functions are free.
- Vote creation is not separately charged there (is no separate line in the price).
- Flash Google positioned as a variant with maximum quality, Flash-Lite - for mass generation.
- Ready voices: 30 basic (Kore, Puck, Charon, Fenrir...) plus a library of 2000+ voices with regional accents and characters.
- Streaming: `stream: true` gives headerless PCM 16-bit LE. Unary-request WAV.
- Multi-Speaker: Up to 2 speakers in one query, only with ready-made voices.
- All generated records are marked with a watermark SynthID.
- Google "voice remix": tweaking the tone, height, pace and accent of the existing voice. No deadline.

### Creation of a voice [verified]

Both types of voices are created by one endpoint `POST /v1beta/voices` (`client.voices.create`).  SDK Python 2.25.0+ is required or JS 2.24.0+.

**Voice Design** (`type: "prompted"`):

```python
created_voice = client.voices.create(
    store=True,
    voice={
        "model": "gemini-3.8-flash-tts",
        "type": "prompted",
        "display_name": "Warm British Astronomer",
        "gender": "male",
        "language_code": "en-GB",
        "prompted": {"input": "A warm, thoughtful astronomer..."},
    },
)
```

- They come in `voice_...` ID and `sample_audio`: preview base64 WAV.
- Tip Google: constant voice features (age, gender, timbre, accent) to set when creating a voice. Situational emotion is set through `style` in each request.

**Voice Replication** (`type: "replicated"`):

- `replicated.source_audio`: one 10–30 record with, pure speech. Recommended format: WAV 24 kHz, mono, 16 bit.
- `replicated.consent_audio`: the voice owner reads the consent phrase verbatim in one of the 30 supported languages. For `ru-RU`: "I am the owner of this voice and I consent to Google using this voice to create a synthetic voice model."
- Regions where cloning is not available: Illinois, Texas, EEA, UK, Switzerland, India (by blog Google). Voice Design these restrictions are not affected.

### Storage [verified]

- `store=True`: voice `voice_...` ID.  200 limit for project (common for prompted and replicated), TTL 1 year. Voices tied to the project.
- `store=False` (replication): API returns encrypted `voicekey_...` self-contained key, which must be stored by the client. TTL 7 days. Whether it can be used from another project or with another API key is not specified in the documentation [unverified].

### Use of the voice [verified]

- Interactions API: `speech_config: [{"voice": "<voice_... или voicekey_...>"}]`.
- generateContent (REST): `"speechConfig": {"voiceConfig": {"voice": "voice_..."}}`.

### Live API (realtime-dialogue)

- In the documentation TTS it says that TTS it is different from speech generation in Live API [verified].
- Voices from `/v1beta/voices` to `gemini-3.8-live` are not working yet. Castomic voice in Live (`replicated_voice_config`) is given by allowlist [community].
- Conclusion: for live voice dialogue with NPC, only a bunch of LLM text remains on your voice → TTS.

---

## 2. OpenRouter

### What's there [verified + measured]

- TTS-endpoint: `POST /api/v1/audio/speech` (OpenAI-compatible). Fields: `model`, `input`, `voice`, `instructions`, `response_format` (`mp3`/`pcm` by default `pcm`), `speed`, `input_references`, `provider`. Streaming's here.
- Models `google/gemini-3.8-flash-tts` and `google/gemini-3.8-flash-lite-tts` (slug `...-20260922`). The prices are the same as Google: $0.50 / $9 and $0.50 / $6 for 1M token. Two providers: `google-ai-studio` and `google-vertex/global`.
- `supported_voices`:  30 basic votes only (Zephyr, Puck, Charon, Kore, Fenrir, Leda, Orus, Aoede…). There are no 2000+ library votes.
- For Gemini, the `instructions` field is going to `speech_metadata.style`. The remaining `speech_metadata` fields can be transmitted through `provider.options.google-ai-studio`. Others provider options squirt generation config.  `speechConfig` in provider options "forwarded as-is" and replaces the one that collects OpenRouter. This is described in the section on multispeaker.

### What's not working

- **No cloning** [measured]. `GET /api/v1/models/google/gemini-3.8-flash-tts/endpoints`  `.../gemini-3.8-flash-lite-tts/endpoints` for both providers is returned `supports_voice_cloning: false`, `supports_multiple_audio_references: false`, `supports_image_reference: false`.  `input_references` will not be able to reach Gemini.
- **You can’t create a voice using OpenRouter ** [verified]:  `/voices` Endpoint and No Voice Management. Voice Design  OpenRouter is not available. You can only set the manners through `instructions` over one of the 30 ready-made voices.

### Bypass (unchecked) [inference]

1. Create a voice directly in Google (`/v1beta/voices`) and transmit it ID via OpenRouter: `provider.options.google-ai-studio.speechConfig.voiceConfig.voice`.
2. Problem: Voice with `store=True` is tied to our Google project, and OpenRouter is in Google from its project. There is no such thing as ID.
3. Options that theoretically work:
   - `voicekey_...`: it is self-sufficient, but portability between projects is not documented;
   - BYOK: OpenRouter  BYOK for Vertex (query comes with our keys, OpenRouter takes 5% from above). Whether BYOK applies to `/audio/speech` and whether BYOK is supported for AI Studio, the documentation does not say [unverified].
4. If you still need your Google key, it’s easier to call Gemini API directly.

### Cloning on OpenRouter in other models [measured]

All 32 models from `GET /api/v1/models?output_modalities=speech`: `supports_voice_cloning: true` were surveyed in only three.

| Model | Clone | Several samples | Image from the picture |
|---|---|---|---|
| `fish-audio/s2.1-pro` | yes | no | no |
| `fish-audio/s2.1-pro-free:free` | yes | no | no |
| `bytedance-seed/seed-audio-1-0` | yes | yes | yes |

- This is a stateless clone: the sample is transmitted to `input_references` (base64 `input_audio`) in each request.
- I didn’t check the Russian support for these models [unverified].
-  ElevenLabs, MiniMax, Qwen, MAI-Voice, Grok and Gemini on OpenRouter cloning are not available.  ElevenLabs has it in their own API, but OpenRouter doesn't sniff it out.

---

## 3. What does it mean for the project [inference]

- **Voiceover NPC.** Voice Design  Gemini 3.8 Flash TTS directly via Google: a voice on each key NPC according to the description (e.g Xardas: old, low, overbearing, slow). Then we set the emotion of the line through `style`.  200 limit for MVP project with stock.
- **Voices of the original Russian voiceover.**  Google requires the written consent of the voice owner. Do third-party stateless cloning (Fish and Seed on OpenRouter) without the rights we would not be.
- **OpenRouter  TTS adapter.** It can be added as a backend with 30 ready-made Gemini voices and `instructions`. For custom votes, a separate backend is needed for Gemini API. This fits into the scheme with interchangeable providers (like a LLM adapter and a scalable system ASR).
- **Delay.** For NPC lines, streaming will be useful PCM. I didn't measure the time before the first audio.

### What to test for experiment

1. Create a voice using Voice Design in Russian (`language_code: "ru-RU"`) and evaluate the quality and time to the first teak during streaming.
2. Check if the stored `voice_...` or `voicekey_...` via OpenRouter in `speechConfig` (without first BYOKthen with BYOK for Vertex).
3. Check that Gemini API is available from the country where the server will operate.

---

## Sources

- Google:
  - [Blog: Gemini 3.8 Flash TTS and Flash-Lite TTS](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-8-text-to-speech/) (2026-09-23)
  - [Docs: Voice design](https://ai.google.dev/gemini-api/docs/voice-design)
  - [Docs: Voice design via generateContent](https://ai.google.dev/gemini-api/docs/generate-content/voice-design)
  - [Docs: Voice replication](https://ai.google.dev/gemini-api/docs/voice-replication)
  - [Docs: Speech generation](https://ai.google.dev/gemini-api/docs/speech-generation)
  - [Docs: Pricing](https://ai.google.dev/gemini-api/docs/pricing)
  - [Model Gemini 3.8 Live](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-live)
- OpenRouter:
  - [Docs: Text-to-Speech](https://openrouter.ai/docs/guides/overview/multimodal/tts)
  - [Docs: Audio output](https://openrouter.ai/docs/features/multimodal/audio)
  - [Docs: BYOK](https://openrouter.ai/docs/guides/overview/auth/byok)
  - [Model google/gemini-3.8-flash-tts](https://openrouter.ai/google/gemini-3.8-flash-tts)
  - Public API: `https://openrouter.ai/api/v1/models?output_modalities=speech` and `https://openrouter.ai/api/v1/models/<id>/endpoints` (requested 2026-10-11)
- Community:
  - [ Gemini 3.8 Live and Custom Voices](https://discuss.ai.google.dev/t/gemini-3-8-live-support-for-voice-design-custom-voices/184651)
  - [ allowlist for replicated_voice_config in Live](https://discuss.ai.google.dev/t/allowlist-request-custom-voice-replicated-voice-config-for-gemini-3-8-live-on-vertex-ai-project-my-asist-ai/186167)
- Secondary: [Android Authority](https://www.androidauthority.com/gemini-3-8-flash-text-to-speech-rolling-out-3714915/), [Phil Schmid](https://www.philschmid.de/gemini-3-8-tts), [Guillaume Laforge (Java SDK)](https://glaforge.dev/posts/2026/09/24/gemini-3-8-flash-tts-and-custom-voices-with-the-interactions-java-sdk/)
