# NPC actions using decision models in place of per-character LLMs

Study 2026-10-11. The question is how to manage the actions of many NPCThey are not to be seen as living and stupid without being driven `gpt-6.1-sol` each. Candidates: Jev and its local counterparts, including Strands Decider ("stands").

## Summary

- **Jev** (TypeSafe AI, 15.09.2026) — closed model, access only via API, previously restricted. She doesn't write the text. At the entrance receives a state and a set of questions, the output gives probabilities for each option. Question types: `choice`, `score`, `noul` (yes/no). He's in charge 70–500 ms $0,042 for 1 million. No scale, not locally run.
- **"stands" — it Strands Decider 2B** from AWS Strands Labs (01.10.2026), the open analogue of Jev under Apache-2.0. Device: Qwen3.5-2B-Base, LoRA rank 16, instead of the LM head "pointer head" at about 1 million parameters.  RTX 3090 median 115 ms on question, p95 — 299 ms. JevBench: 72–78% depending on the version, Jev itself has more on difficult tasks.
- **Conclusion.** This model is well suited to "the role of" NPC reflexes: choose a reaction from acceptable options, decide whether to call a large model, assess the attitude to the hero. She can’t talk or reason, so `gpt-6.1-sol` is left to talk to the player and rare difficult situations.
- **First freeze, then decide.** All such models are trained in English. You need to run a set of situations from Gothic to 3090 and compare it with the `gpt-6.1-sol`.

## Local options

| Model | Basis and size | What's interesting | Cons |
|---|---|---|---|
| **Strands Decider 2B** ([GitHub](https://github.com/strands-labs/strands-decider), HF `StrandsAgents/strands-decider-2B-hobson-v19`) | Qwen3.5-2B + LoRA + pointer head | Best accuracy in the class 2B. Published the full recipe for further training (≈11 h per one 3090).  HTTP Server with `/v1/systemone` Protocol Jev. The number of options in the question is not limited, their order does not affect the answer.  0,9 gives about 95% correct answers on short tasks | Trained on English data. Quantization out of the box is no. Long states (2,5–5 thousand tokens) are processed in seconds. It is worse to deal with denials in matters |
| **Laya** ([GitHub](https://github.com/NandhaKishorM/laya)) | ModernBERT-large 421M / mmBERT-base 322M | The only language with explicit support for 100+. All three checkpoints occupy ~2,3 GB VRAM, ~30–40 ms on question T4. There is ONNX | Weaker at difficult tasks (JevBench ~58%). The Context of 512–1024 Tokens. Probability overestimated, calibration required |
| **OpenJev** ([HF](https://huggingface.co/AlexWortega/openjev)) | Qwen3.5 0.8B / 2B / 4B / 35B-A3B, NLI cross-encoder | MIT, there are examples of Doom and Minecraft. 4B v5 typing 0,866 on a public JevBench | Documentation in English only. 4B it will take up more memory than we have free |
| **Kev** (Jared Palmer) | Qwen + LoRA + pointer head, 0.8B–9B | Compatible with API Jev | 9B not fitting near Voxtral |
| **SemIf / simple-jev** | Any open LLM reads the options logs | No training is needed, you can take an already deployed model | Calibration is worse, accuracy is lower than specialized models |

Cloud options (not the main path, by comparison)  Jev on API and OpenAI Decisions API (announcement on DevDay 2026, closed-end). Availability through our ChatGPT subscription has not been verified.

## Why the decision model is not a small LLM model JSON

- **One pass instead of generation.** Answer for ~100 ms, not seconds. There is no invalid answer: the model chooses only from the submitted options.
- **Probability for each option.** Low confidence – an honest signal "don’t touch NPC, let the schedule work".
- **Cheap questions.** The state is read once, each question adds only its tokens. Therefore, for one event, you can ask immediately "what to do,"whether to call a large model" and "how the attitude has changed".
- **Limitation.** An arbitrary argument model will not come up with. The server itself lists candidates: items from inventory, NPC near, vapoints, lines. For the game, it’s more of a plus, because outside the whitelist NPC won’t do anything.

## Proposed scheme: three layers

```
layer 0  genial Gothic   routine, fight, scripting   — all NPC, free-for-free
layer 1  reflexes           decider on 3090, eventual, only NPC hero
layer 2  reflection        gpt-6.1-sol: conversation hero + sporadic escalation, limit-bound
```

**The 0 layer remains as it is.** The routines and reactions from scripts are already making the world alive. The 1 layer does not replace them, but adds what scripts do not have:
- character (the same act of the hero different NPC meet differently);
- memories ("This guy stole from me yesterday");
- initiative (NPC is the one who makes a request or comment);
- reaction to the words of the hero said to others NPC.

**The 1 layer - reflexes.**
- **When we ask.** Only by the event: perception, the hero came, exposed the weapon, said something nearby, changed the time of day. Plus a rare "tick of boredom" for NPC within a radius of 15–20 m from the hero. Faraway NPC they live only on the layer 0.
- **State.** Short text to ~600 tokens, the server collects it from the snapshot: who am I and my character one line, where am I, what time is the hero, the attitude to the hero, 3–5 last facts from memory, plan from layer 2.
- **Language.** The state is written in English, it is generated by the server from structured data. In Russian, only quotes of the hero remain. The basic Qwen3.5 Russian understands, but the head model is trained in English, so it is necessary to check.
- **Threshold.** If the confidence is below 0,6–0,7, we do nothing, NPC continues its routine.
- **Voice free.** The options include SVM lines, the standard voiced phrases of the original actors: "Get your guns"away, "What do you"want?, "Not now.", smalltalk. Decider the engine chooses a line, the engine loses the native voiceover through `AI_OutputSVM`. Receive live voiced reactions without TTS and without LLM.

**Example of request** (the guard sees the hero draw his sword):

```json
{
  "state": "You are Lothar, paladin, guarding the upper quarter gate. Stern, loyal to the king. 22:10, night. The hero (no guild, ragged clothes) is 3 m away and just drew a sword. Your attitude to him: slightly negative (he was caught near the warehouse yesterday). Two other guards are nearby.",
  "questions": {
    "react": {"type": "choice", "instructions": "What do you do right now?",
              "criteria": {"ignore": "...", "svm_weapon_down": "say 'Put your weapon away!'",
                           "step_back": "...", "call_guards": "...", "attack": "..."}},
    "think": {"type": "noul", "instructions": "Does this situation need a thoughtful, unscripted spoken reaction?"},
    "attitude": {"type": "score", "instructions": "How does your attitude to the hero change?",
                 "criteria": {"-2": "...", "-1": "...", "0": "...", "+1": "...", "+2": "..."}}
  }
}
```

**The 2 layer - reflection** (`gpt-6.1-sol`):
- **conversation hero**, like;
- **escalation**:  1 responds with high confidence to `think = да`. Calls go through a queue with a limit, for example, no more than one in 30 with the whole world and no more than once every few minutes on the Internet NPC;
- **day-plan** for key NPC, once in a game day: goals, relationships, what to discuss with the hero. The result is 2–3 strings, they fall into the layer state 1. So the big model sets the direction, and the cheap model executes it in the moment.

## What to change on the bridge

- ** NPC perceptions that are not under control.**  `perception` is now available only for NPC after `attach`, and `attach` is pausing the schedule. Watch Mode: Events from NPC within Hero Radius Come Without `attach`.
- **Soft intervention.** One action or short chain over the schedule, after which NPC returns to its business. Without a long grip, like in conversation.
- **New actions:**
  - `say_svm{npc, svm}` — eulogist;
  - `attack`, `flee`;
  - `look_at`;
  -  `warn` is probably a regular chain of scripts with a warning.

## Video memory on dev-ubuntu (freeze 2026-10-11)

RTX 3090: occupied by 20,6 from 24 GB.
- Voxtral (vLLM, `--gpu-memory-utilization 0.55`) — 13,2 GB.
- VoxCPM (`~/gothic-ai/voxcpm`, port 47831) — 7,4 GB.
- Free ~3,9 GB.

Strands Decider 2B  bf16 will be rated 4–5 GB: ~3,8 GB of weights plus activation. It's not coming in now. Options:
1. **Reduce Voxtral to ~0,45.**  `--max-model-len 2048` KV cache does not require much.  ~2,5 GB free, check the delay ASR.
2. **Unload VoxCPM**, when not in use. If the TTS experiment is over, the place will be freed up.
3. **Take it Laya.** She has ~2,3 GB, but she is weaker on difficult cases.

**Update (later 2026-10-11).** Voxtral moving from vLLM to `audiocpp_server` and taking 3,6 GB. VoxCPM it's 7,2 GB. Free 12,7 GB, so decider fits in unchanged.

**The load.** 10 NPC next to the hero, the event once in ~5 with on NPC is a ~2 query per second over 3 question. According to the published ~115 ms on the question one 3090 will cope, but consecutive queries should be collected in batch.

## How to Check (Next Step)

1. **Set of situations.** 60–100  Gothic: Guards, merchants, Xardas, bandits, night and day, theft, weapons, rudeness, request. State in the format above and 2–3 question.
2. **Reference.** Manual markup or `gpt-6.1-sol` responses with manual check of disputed cases.
3. **Run on 3090:**
   - model: Strands Decider 2B, Laya-multilingual, OpenJev 2B;
   - condition: English and Russian;
   - metrics: accuracy, confidence rate ≥ 0,9, "abstinence rate," p50 and p95 delay.
4. **If accuracy is lacking:**
   - first, reframe the questions because these models are sensitive to wording;
   - then train Strands Decider on a synthetic from `gpt-6.1-sol`. The recipe is open, but on 3090 it is a ~11 watch, and GPU will have to be released for that time.

## Measurement results (2026-10-11)

Set, scripts and tables: [evals/npc-decisions/](../evals/npc-decisions/README.md). 76 scene, RTX 3090.

| model | react ✓ en / ru | request p50 | memory |
|---|---|---|---|
| `gpt-6.1-sol` (standard) | 99% / — | ~1,8 situationally | — |
| **Strands Decider 2B** | **86% / 71%** | **98 ms** | 3,8 GB |
| OpenJev 4B | 83% / 79% | 271 ms | 9,1 GB |
| OpenJev 2B | 80% / 72% | 120 ms | 4,4 GB |
| Laya | 58% / 45% | 11 ms | 4,4 GB |

**What to change in the scheme:**
- **Model.** Take it Strands Decider 2B. State of writing in English: in Russian accuracy falls on 15 p. p.
- **Threats and Crimes Leave to Native Scripts.** All local models are wrong on them (45%): they yield to the hero’s requirements, do not attack after warnings, ignore the cowardice of the character. The 1 layer deals with initiative, memory, line responses and parameter selection. There Strands 87–100%.
- **Escalation is decided by the rule, not the model.**  `think` models are not pulling: Strands almost always answers "yes". We call a big model when the hero addresses the NPC.
- **The threshold of confidence 0,5–0,7.** When ≥ 0,7 Strands responds to 42% cases and rights in 97% of them. Below the threshold, NPC continues its routine.

## Risks

- **Language.** Models trained in English. Russian Hero Lines Inside State May Decrease Accuracy.
- **Sizing.** Thresholds of confidence do not carry over between tasks, they need to be selected on our set.
- **Uniformity.** If there are few options, NPC will react the same way. We need options by nature and the share of chance: choose by probabilities, not always the best option.
- **Young area.** All the projects have appeared in the last month. API and checkpoints will change, so keep them at your interface `DecisionBackend`as done for LLM and ASR.

## Sources

- [Jev (Wikipedia)](https://en.wikipedia.org/wiki/Jev_(AI_model))
- [Strands Decider — GitHub](https://github.com/strands-labs/strands-decider), [model HF](https://huggingface.co/StrandsAgents/strands-decider-2B-hobson-v19), [analysis xenospectrum](https://xenospectrum.com/en/aws-strands-decider-local-decision-model/), [ai-tldr](https://ai-tldr.dev/models/strands-decider-2b/)
- [Laya](https://github.com/NandhaKishorM/laya)
- [OpenJev](https://huggingface.co/AlexWortega/openjev)
- [Review of 16 analogues (E. Solovyov)](https://suenot.github.io/blog/jev-open-source-alternatives/), [DataCamp: 7 analogue](https://www.datacamp.com/blog/top-open-source-jev-alternatives), [GitHub topic jev-alternative](https://github.com/topics/jev-alternative)
