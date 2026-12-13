# Evaluating decision models for NPC reactions

Check if a small local area can be decision-model (as Jev) instead `gpt-6.1-sol` decide NPC react event. Context and selection of candidates: [research_notes/npc_decision_models.md](../../research_notes/npc_decision_models.md).

## Set

[situations.yaml](situations.yaml) — 76 scenes from Gothic 2: guards, traders, thefts, memory of past meetings, hero's lines in Russian, choice of subject, NPC or place, situations it "is better not to do anything".  `svm_*` variants are native voiced phrases from `OU.BIN`.

We ask each scene three questions, and there's a fourth one:
- `react` (choice) — what NPC is doing now, 3–5 variants;
- `think` (noul) — do you need a well-thought-out response from a large model;
- `attitude` (score) — how the attitude to the hero changed, 5 levels;
- `extra` (choice, 6 scenes) – parameter of action: the subject, who to call, where to go.

The standard is placed manually (Claude) according to the meaning of the scene, for controversial cases there is a list of acceptable answers.  `gpt-6.1-sol` answers matched the 99% benchmark for `react`, so the benchmark is consistent with a strong model. But it's also shifted in her direction.

Conditions:
- `en` — state in English, lines of the hero in Russian;
- `ru` — russian-style;
- `en_rev` — as `en`, but the options are in reverse order.

Questions and options are always in English.

## How to launch

```bash
uv run build.py                                                   # situations.yaml -> requests.jsonl, gold.json
scp run_decider.py requests.jsonl dev-ubuntu:gothic-ai/decider-eval/
ssh dev-ubuntu 'cd ~/gothic-ai/decider-eval && .venv-strands/bin/python run_decider.py strands'
uv run --project ../../server python run_gpt.py --cond en         # эталонная модель, ~19 вызовов подписки
python3 score.py                                                  # preds/ -> results.md
```

On dev-ubuntu, each model has its own venv (`~/gothic-ai/decider-eval/setup.sh`), the weight of OpenJev lies in the `~/gothic-ai/decider-eval/openjev/`.

## Results (2026-10-11, RTX 3090)

Full tables: [results.md](results.md).

| model | react ✓ en | react ✓ ru | confidence ≥ 0,7: coverage/correct | attitude ±1 | extra | request p50 | memory |
|---|---|---|---|---|---|---|---|
| `gpt-6.1-sol` (low, subscription) | 99% | — | — | 100% | 6/6 | ~1,8 c per situation (7,2 s 4) | — |
| **Strands Decider 2B** | **86%** | 71% | 42% / 97% | 92% | 5/6 | **98 ms** | 3,8 GB |
| OpenJev 4B v5 | 83% | 79% | 32% / 100% | 95% | 5/6 | 271 ms | 9,1 GB |
| OpenJev 2B v5 | 80% | 72% | 17% / 100% | 87% | 3/6 | 120 ms | 4,4 GB |
| Laya (Router) | 58% | 45% | 25% / 63% | 82% | 3/6 | 11 ms | 4,4 GB |

Delay – one 3–4 request without optimized `flash-linear-attention` cores and `causal_conv1d`.

**Conclusions:**
- **Best candidate — Strands Decider 2B.** Highest accuracy, 0,1 with per request, less than 4 GB of video memory.
- **The state should be written in English.** In Russian, Strands loses 15 p. OpenJev 4B language is more stable (−4 p.p.), but three times slower and twice as heavy.
- **Strengths.** Initiative, memory, choice of parameter, answers to the hero's questions Strands 87–100%.
- **Failure – threats and crimes: 45% in all local models.** Systemic errors:
  -  **yield to the hero's demand** models: give money under threat, miss the "messenger of the paladins", sell potion for 5 gold;
  - **squirt** after two warnings;
  - **ignore**: cowardly Valentino and Sekob are "'attacking'".

  Exactly these situations are already processed by the game (scripts reaction to weapons, theft, magic). A layer of "reflexes" should not be given to them.
- **The confidence threshold is working.** With certainty ≥ 0,7 Strands responds 42% cases and rights 97% among.  0,9 is always correct, but only responds in 12% cases.
- ** `think` model is not a problem.** Strands the answer is almost always " yes (35 false 52), AUROC 0,77. Calling a big model better by the rule: the hero turned to NPC - so it's a conversation.
- **Order of options.** Strands the answer changes in reverse order in 12% scenes, although the authors promise independence.  OpenJev does not have an order response.

**Limitations.** Scenes of all 76, spread about ±8 p. The standard was placed by one marker.

## New versions Strands (2026-10-11)

All three versions based on the same Qwen3.5-2B, run with cores (`.venv-strands-fast`):

| version | react ✓ en / ru / en_rev | ≥ 0,5: coverage/correct/outcome | ≥ 0,9: coverage | threat | silence (noop) | extra | request p50 |
|---|---|---|---|---|---|---|---|
| `hobson-v19` (was) | 86 / 70 / 83% | 61 / 91 / 64% | 12% | 45% | 91% | 5/6 | 84 ms |
| **`qwen3.5-v1-2610`** | **86 / 80 / 89%** | **68 / 96 / 75%** | **21%** | **55%** | 73% | 4/6 | 86 ms |
| `hobson-v21` | 83 / 70 / 82% | 55 / 90 / 59% | 5% | 45% | 82% | 5/6 | 84 ms |

**Take it `v1-2610`.** Than she's better v19:
- in Russian state +10 p. p.;
- confidence is more honest: more scenes pass the threshold and they are true;
- less depends on the order of the options (92% vs 88%);
- better on threats.

Where it's worse:
- once again acts where you need to do nothing: "wakes up" the sleepers, in one scene with confidence 0,73;
- Milten goes to the gate instead of the Garonda Hall.

LoRA  rank 48 vs 16 vs v19, but the speed is the same.

## Retraining on Gothic Stages (2026-10-11)

`v1-2610`  864 responses were updated with `gpt-6.1-sol` responses for 392 generated scenes ([decider-service/tuning](../../decider-service/tuning/README.md)). NPC there was no training in this set.

| model | react ✓ en / ru / en_rev | ≥ 0,5: coverage/correct/outcome | ≥ 0,7: coverage/correct | threat | silence (noop) |
|---|---|---|---|---|---|
| `qwen3.5-v1-2610` | 86 / 80 / 89% | 68 / 96 / 75% | 42 / 97% | 6/11 | 8/11 |
| `tuned-g1`, 3 epoch | 97 / 96 / 99% | 72 / 100 / 76% | 51 / 100% | 11/11 | 11/11 |
| **`tuned-g2`, 2 epoch** | 95 / 93 / 96% | **88 / 99 / 88%** | **76 / 100%** | 9/11 | 11/11 |

 g2 is better for the scheduler: at the threshold of 0,5, it works correctly in 88% scenes.  g1 has a slightly higher accuracy, but after retraining, calibration lowers confidence. Speed and memory have not changed.

Then added 227 cards about the incident and personal affairs NPC with the hero, as well as the question `escalate` — whether to call a big model.  **`tuned-g5`**, the best response to the problem:
- react ✓ en / ru / en_rev — 97 / 95 / 97%;
- at 0,5 threshold coverage/correct/result — 89 / 99 / 89%.

For `escalate`, the manual reference for these scenes is in [escalate_gold.yaml](escalate_gold.yaml).  g5 levels fall into ±1 in 97% scenes, AUROC "is called" — 0,79. My benchmark and `gpt-6.1-sol` themselves converge on the "call/not call" in 84% scenes. Details — [decider-service/tuning](../../decider-service/tuning/README.md).

## Load: How much NPC pulls one 3090 (2026-10-11)

Scripts:
- [load_test.py](load_test.py) — packs, live load, splashes;
- [island_test.py](island_test.py) — power for different number of issues and levels for the whole island.

The raw results lie in the [load/](load/).

**How the test works.** Many NPC queries go for one pass of the model: each state "+ question pair is" a string of a pack, no more than 8192 tokens per pass, memory no more than 9 GB. The answers are consistent with the usual regime in 76 from 76 the probabilities are no more than 0,011. State is short (~50 tokens as in set) or long (~200 tokens: plus 10 memory facts).

**The nuclei are mandatory.** Without `flash-linear-attention` and `causal-conv1d`, Gated DeltaNet layers in Qwen3.5 are considered a backup implementation. With cores ( `.venv-strands-fast`, `causal-conv1d` is assembled from ~7 minutes) power increases 1,3 times.

**Limit to packs, requests per second:**

| question-question | short-term | long-state | one request (short/long) |
|---|---|---|---|
| 3–4 (whole set), no kernels | 17,6 | 9,6 | 85 / 134 ms |
| 3–4 (whole) | 23,7 | 12,8 | 64 / 102 ms |
| 2 (`react` + `attitude`) | 36 | 20 | 49 / 74 ms |
| **1 (`react`)** | **82** | **42** | **33 / 38 ms** |

The cost is almost proportional to the number of lines: each question reruns the state along with its text and options. The packs only raise the power by 2–2,5 times compared to the requests for one.

**Live load** (whole-body; each NPC has random interval requests, the average is shown in the table; the line packs everything in a pack that is waiting for):

| NPC | once-in | short: median / p95 | long: median / p95 |
|---|---|---|---|
| 10 | 5 s | 61 / 108 ms | 98 / 187 ms |
| 25 | 5 s | 61 / 138 ms | 102 / 372 ms |
| 50 | 5 s | 104 / 498 ms | 359 ms/ 1,35 s |
| 100 | 5 s | 1,3 / 2,8 s | 3,6 / 5,7 s |
| 50 | 2 s | 0,65 / 1,5 s | 2,3 / 3,3 s |
| 100 | 2 s | 2,7 / 3,7 s | 6,0 / 7,2 s |

**Splash:** all NPC questions are asked simultaneously. 50 NPC receive a response for 2,2 s (short state) or 3,9 s (long state).

**The whole island by level** ([island_test.py](island_test.py), 60 c on the script, near first in line, in a pack no more 32 requests):

| scripture | load | near: median / p95 | middle-class | distant |
|---|---|---|---|---|
| "in the forehead": 6 close times in 0,5 s 20 averages times in 5 s, 125 long-range times in 20 s; a whole set of questions, long states | 12 request/s, limit | 1,6 / 4,1 s | 1,7 / 3,9 s | 2,0 / 4,7 s |
| **island: 8 closest times in 2 s (`react` + `attitude`), 30 averages times in 10 s (`react`), 250 long-range times in 60 s (`react`)** | **13,6 request/s** | **76 / 186 ms** | **55 / 148 ms** | **49 / 158 ms** |
| island, near times in 0,5 s, medium times in 5 s, far times in 20 s | 27,8 request/s | 530 ms/ 1,0 s | 567 ms/ 1,0 s | 590 ms/ 1,1 s |

**Conclusions:**
- **The island is pulling.** 288 NPC it is one-third of the power with a delay of less than 0,2 s, if you follow the three rules:
  - in the planning checks, ask one question;
  - interview your neighbors by events, not every 0,5 s;
  - ask the "what to do" level once a minute.
- **Priority without pack limit doesn't help.** The urgent request waits until the large pack that has already been launched finalizes: 32 of long queries with a full set is ~2,5 s a full set of queries. The pack should be limited by runtime, for example 100–150 ms, and not by the number of requests.
- **Single emissions up to 0,7–1,4 s** — compilation of Triton cores to a new data form. Need to warm up on typical sizes at the start.
- **Voxtral (ASR) same graphics card** they didn't test.  decider load is better kept below ~50% power.

## Read: Menu of the hour (wave 2, step 6)

[day_probe.py](day_probe.py) measures how fast model chooses to take a class for the next game hour on the new `do` (menu occupation, where, how much; caregiving) near the old `plan`. Requests are generated by server code (`daylife.day_menu`, `SituationBuilder.plan_state`), wording is not copied.

**Set.** People and routines - [day_people.json](day_people.json), dump of the world (`SCENARIO=places`, 370 person). NPC the list is selected by the rules with grain, the list is written in the report:
-  8 with a companion in reach, with a free place for prayer, with a free place in the tavern;
- 2 in the post: they are not asked a question;
- Xardas: Only "as usual" and his habit;
- Wine, Malet, Lobart, Hilda - always.

The clock 09:00, 14:00, 19:00. Conditions: No care; news (the rumor of the hero lying to a friend, NPC through one retelling) and its control the (same campaign without a reason); face-death; loss (the hero lured the reward in 50 gold, in a state of desire NPC, as in the game). Each line goes away as in the game (both questions with one request,)again with the menu addressed and separately with the old question (latency).

```bash
uv run --project ../../server python day_probe.py menus                    # сетка и проверка меню, без модели
GOTHIC_DECIDER_URL=ws://<dev-ubuntu>:47832 uv run --project ../../server python day_probe.py run g8b
uv run --project ../../server python day_probe.py label A                  # gpt-6.1-sol, ~11 вызовов подписки
uv run --project ../../server python day_probe.py label B                  # меню обращены, строки перемешаны
scp day_tokens.py preds/day-g8b.jsonl dev-ubuntu:gothic-ai/decider-eval/
ssh dev-ubuntu 'cd ~/gothic-ai/decider-eval && .venv-strands/bin/python day_tokens.py day-g8b.jsonl'
scp dev-ubuntu:gothic-ai/decider-eval/day-g8b.tokens.json preds/
uv run --project ../../server python day_probe.py score g8b                # -> preds/day-g8b.md
uv run --project ../../server python day_probe.py traces <каталог трасс>   # строки plan/do из игры, без модели
```

Token counts [day_tokens.py](day_tokens.py) on dev-ubuntu: renderer and tokenizer of himself decider, without weights. On the poppy, the tokenizer is not loaded.

**Rule of passage** (pre-run):
1. Menu – 100%: No dead variants (`pick_up`, `give_back`, `rest`, `socialize`), no raw state names, sleep, crowded dots, and current state; post-question; xardas has only "as usual" and the habit, the plot has no hikes; no more than 8 options; there is a hike wherever the goal or place is reachable and free.
2. Length: the same state (except for lines with loss: they have a desire), the `do` question in the rendering decider — p95 is no more than 700 characters; tokens next to the old `plan`.
3. Delay: `infer_ms` p50 query of two questions no more than one question + 15 ms.
4. Sensitivity to care P(chat | news) − P(chat | control) ≥ 0,15; for death and loss, in the report.
5. Accuracy on the lines where the passes A and B coincide, at the threshold of the scheduler (`PlannerConfig().plan_threshold`; below the threshold "of as"usual:) `do` ≥ 75%, no care below 60%, `do` is no worse than the old `plan` on the same lines than on 2 p.
6. Sustainability: Same choice with the menu in ≥ 85% lines.

If all six pass, we include `apply_day` and remove the old question. Otherwise, the menu stays in the shadows, and the lines and tracks go to the next model (step 7). NPC we do not take measurement (id) into training.

**Result g8b** (2026-10-13, [preds/day-g8b.md](preds/day-g8b.md)): rules 1, 2, 3 and 6 pass, 4 and 5 do not pass. The model does not notice the reason for the campaign in the text of the variant: P(chat) with and without news are the same, 0,29.  `do` 52% accuracy: 82% no concern, 6% news, 26% death, loss 44%. The menus remain in the shadows.
