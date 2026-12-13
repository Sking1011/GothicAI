# Fine-tuning the decider on Gothic scenes

Strands Decider v1-2610 we learn on `gpt-6.1-sol` answers on scenes from the life of NPC Khorinis. The goal is for the small model on 3090 to solve the same as the big model, especially where it failed: threats, crimes and moments when it is best to do nothing.

## Design

1. **Scenes** — [gen_cards.py](gen_cards.py). `gpt-6.1-sol` "card-writer":
   -  NPC (guild, character, desire to remember the hero), time, distance;
   - what the hero did was events of the same kind as the bridge;
   - scene text and menu from 4–7 options. The menu contains native voiced SVM-lines from `OU.BIN`.

   NPC there is no ([evals/npc-decisions](../../evals/npc-decisions/README.md)) in the cards, so the test remains honest. 40% quests - about quiet moments: the hero passes by, sits next to. The model always learns to react.
2. **Questions** — [build_rows.py](build_rows.py). From each card, two questions are obtained:
   - `prod`: the status and menu as the scheduler (`SituationBuilder`) builds them, plus `attitude`;
   - `rich`: scene text and your NPC menu with SVM lines – this is how the menu will look like NPC.
3. **Marking up** — [label.py](label.py), blind, the same as the reference run `gpt-6.1-sol` in eval. Two passes: second with options in reverse order. If the passages diverge, the answer is thrown away ([make_train.py](make_train.py)). Every tenth card goes into the entire check.
4. **Repeat** — [make_replay.py](make_replay.py). Take 1000 common tasks from open `tasksource/tasksource-jev-typed-decisions` (only strings allowed for commercial use). When learning, the model is pulled to the answers of the v1-2610 itself on them so that it does not forget the rest.  500 tasks from other sources are delayed, they show that lost.
5. **Training** — [finetune.py](finetune.py), on a GPU server in a venv decider service.  LoRA and the head of v1-2610 itself are being trained, not new ones. After training, the temperatures are adjusted again on the test scenes.  ~6,5 GB of video memory is required, the pilot learns 6 minutes.
6. **Verification**:
   - [score_val.py](score_val.py) — postcard;
   - `evals/npc-decisions/run_decider.py <имя> <путь к чекпоинту>` — test set of 76 scenes.

```bash
cd decider-service/tuning
uv run --project ../../server python gen_cards.py --calls 40 --quiet 0.4
uv run --project ../../server python build_rows.py
uv run --project ../../server python label.py A && uv run --project ../../server python label.py B
uv run --project ../../server python disputes.py export   # споры проходов -> судье (Claude), вслепую
uv run --project ../../server python disputes.py collect  # его ответы -> data/labels_C.jsonl
python3 make_train.py --judge C --out train_c
uv run make_replay.py --rows 1000      # нужен data/replay/validation.parquet, см. файл
rsync -a --exclude '*.parquet' ./ <gpu-host>:gothic-ai/tuning/
#  GPU server, decider service is better stopped at this time:
cd ~/gothic-ai/tuning && ~/gothic-ai/decider/.venv/bin/python finetune.py --data data --train train_c --out ckpt/g7 --epochs 2
```

Data (`data/`) in git they do not get into the text of the lines from the game.

## Pilot (2026-10-11)

- **Data.** 392  784 of the question. Two passes of `gpt-6.1-sol` matched:
  - food-menu 78%;
  - menu NPC 77%;
  - `attitude` 92%.

   864 response training went to 104 (39 card testing).
- **Cost.** ~70 calls for scene subscription and ~150 markup.

**Test kit** (76 scene, the hand-held standard; these NPC no training meeting):

| model | react ✓ en | ru | en_rev | threat | "nothing lay off" | ≥0,5: coverage/correct/outcome | ≥0,7: coverage/correct | attitude ±1 |
|---|---|---|---|---|---|---|---|---|
| v1-2610 | 86% | 80% | 89% | 6/11 | 8/11 | 68% / 96% / 75% | 42% / 97% | 91% |
| g1, 3 epoch | 97% | 96% | 99% | 11/11 | 11/11 | 72% / 100% / 76% | 51% / 100% | 96% |
| **g2, 2 epoch** | 95% | 93% | 96% | 9/11 | 11/11 | **88% / 99% / 88%** | **76% / 100%** | 95% |
| gpt-6.1-sol | 99% | — | — | 11/11 | 11/11 | — | — | 100% |

"The bottom" line is the proportion of scenes where NPC did right with the threshold: below the threshold, the scheduler does nothing, and this is considered the answer `continue`. The outcome is important for the game.

U g1 accuracy is higher, but by the third era it had retrained: loss on verification grew with the 0,99 up to 1,24. The fitting of the selection temperature gave 3,1 and confidence dropped. The model often knows the answer, but doesn’t reach the threshold.

 g2 's loss dropped to the end, temperature 1,5. At 0,5 it works correctly in 88% scenes against 75% at v1-2610. Threats in the game are still scripts.

**Deferred cards** (answers `gpt-6.1-sol`):

| model | react, food-menu | planner-stripped | menu NPC | attitude |
|---|---|---|---|---|
| v1-2610 | 26% | 21% | 45% | 56% |
| g1 | 74% | 71% | 65% | 92% |
| g2 | 71% | 71% | 61% | 92% |

**General objectives** (500 deferred): v1-2610 68,4%, g1 71,6%, g2 71,8% – Nothing is forgotten.

Latency and memory are the same: 88 ms per request, 3,9 GB.

## When to call a big model: `escalate` (2026-10-11)

New Question on Product Questions (`SituationBuilder.escalate`): 0–4 Scale, how far does the moment require NPC to speak in its own words and think about the way forward. Visibility for the hero and budget - the rules of the planner, not the model.

**Data:**
-  392 cards are added with 150 "incidents" (`gen_cards.py --emergency`): the monster runs or attacks, a fight is nearby, someone calls for help. [build_rows.py](build_rows.py) turns them into v6 events that the bridge sends: `monster_near`, `npc_attack`. New events have been launched for `fight_nearby` and `cry_for_help`, the bridge has not yet sent them. g5 the scenes were taught in the previous wording of these events ("A wolf is coming at you"), and the scenes were collected before the transition to the new version of the event v6;
- two-way `escalate` matched 78% and within the same level in 98%;
- **g3** — 2  v1-2610 on everything: 1599 examples, check on the 186.

**Deferred cards** (answers `gpt-6.1-sol`):

| model | escalate precisely / ±1 | AUROC "≥3" | react sed, with thresholds | menu | attitude |
|---|---|---|---|---|---|
| v1-2610 | 40% / 81% | 0,86 | 15% | 47% | 65% |
| g2 | 44% / 88% | 0,90 | 67% | 53% | 91% |
| **g3** | **70% / 98%** | **0,94** | **76%** | **60%** | 89% |

**Test set, 76 scenes, manual markup:**

| model | react ✓ en / ru / en_rev | ≥0,5: final | ≥0,7: coverage/correct | attitude | extra | escalate against `think` (AUROC) |
|---|---|---|---|---|---|---|
| g2 | 95 / 93 / 96% | 88% | 76% / 100% | 82% | 5/6 | 0,74 |
| g3 | 93 / 93 / 92% | 86% | 82% / 97% | 86% | 6/6 | 0,65 |

v1-2610  `escalate` is measured against `think`  0,76.

**The `think` is worse than the manual markup, and there are two reasons:**
- **It's different.** `think` in the test set, "yes" is almost only for a personal conversation, and the threat there is "no": a standard line is enough. `escalate` the design puts threats and incidents high: in 3,4 g3 rated "Lobart killed a sheep", in 2,7 – "at the gate there was an orc". These scenes should be called a big model.
- **The real gap is NPC 's personal affairs with the hero.** The model understates scenes where NPC has something to say to the hero when meeting: "friend" 0,8"back, overdue debt" 1,1, "promised reward" 1,6. There are few such scenes in the generated data, and the scale is silent about them.

### Second iteration: personal affairs, manual standard, free text

1. **Reference.** The scale is supplemented: the 3 level is also "a personal matter to the hero: news, duty, promise, offense, gratitude". I manually marked the 76 test scenes ([escalate_gold.yaml](../../evals/npc-decisions/escalate_gold.yaml)) before seeing the new model responses.
2. **Data:**
   - 77 " NPC has a personal case for the hero" (`gen_cards.py --personal`);
   - `escalate` remarked on a new scale on all 619 cards;
   -  g4 `escalate` was added to free text (`rich`): g4 only taught it on structured product lines and sorted it worse on text.
3. **g5** — 2 the Era on Everything: 2284 Example.

**Test, 76 scene, my benchmark `escalate`:**

| model | level | ±1 | AUROC "call" (≥3) | best Threshold: "Calling/Not Calling" |
|---|---|---|---|---|
| v1-2610 (uneducated) | 61% | 80% | **0,86** | **82%** |
| g4 (just the grocery lines) | 82% | 88% | 0,76 | 72% |
| **g5** | **86%** | **97%** | 0,79 | 76% |
| `gpt-6.1-sol` | 92% | 95% | 0,88 | 84% |

My benchmark and `gpt-6.1-sol` converge on "the call/not call scenes" in 64  76 (84%). This is the ceiling: a subjective question.

- **Where g5 diverges from me is where I am GPT.** Open threats (theft, weapons, "bandit recognized the hero") GPT and g5 put on 3–4, I am on the Internet 2. Regarding the GPT itself on these scenes, g5 sorts with the AUROC 0,88.
- **Your mistakes g5.** Understates "at night in the bedroom stranger,"impostor in the armor of the paladin,"the "friend returned". He says, "Gorn sees a friend being attacked.".
- **The reference model** well-formulated scale sorts already well. Difference from g5 (0,86 vs. 0,79) – about one and a half standard errors in 76 scenes, the conclusion about it is unreliable.
- **Continuing education** the levels are tightened: ±1 from 80% to 97%. So, a fixed threshold "level ≥3"ooh g5 it means the same thing in different scenes.

** g5 ’s response is the best of all:**
- `react` ✓ en / ru / en_rev — 97 / 95 / 97%;
- at 0,5 threshold coverage/correct/result — 89 / 99 / 89%;
- `attitude` 87%, `extra` 5/6;
-  69,8% versus 68,4%  v1-2610.

**Conclusion.** The model learns to ask "does the big model call" but the ceiling puts subjectivity, not the model. For the game, it works like this: g5 gives a level, the scheduler calls a large model at ≥3 and only by the rules - in the field of view of the hero, with a budget and a cooldown. The threshold is easier to adjust on the playtest, the further learn the model.

## Threats in the game format, dispute resolution, short questions: g6, g6c, g7 (2026-10-12)

**Rationale.** g5 in the game, there was hardly a large model. On the stage of "wolf goes to the shepherd Malet" she gave `escalate` 1,3–1,5 and `gpt-6.1-sol` in the same state — 4. The reason is not because of the scale, but because the scenes in the game look different than in the training:
-  NPC has no character description in the game;
- the name of the monster is Russian ("The wolf is coming at you");
-  M5c on the menu "is run" "and fight";
-  `monster_killed` in training was not at all;
- Mallet in the game is a settler (GIL_OUT), and in the data of the settlers there are almost no.

**Data:**
- 200  120 "rescue" (`gen_cards.py --rescue`: the monster went to NPC or attacked, then killed by the hero, another or NPC himself) and 80 "danger" (`--danger`).
- The new cards have a variant of `game`: the state is exactly like the game sends, without character, with Russian names from the game scripts. For commoners, townspeople and peasants, another `game_out` variant was added - the same NPC, but a settler.
- Threats that have changed menus (`build_rows.py --since`) are re-marked: only `react`, 102 lines.

**Dispute management (g6c).** When two GPT passes diverge, the string was previously thrown away. Now the third judge (Claude, blind, same promptom, [disputes.py](disputes.py)) resolves the dispute, but only if he takes the side of one of the aisles, and only for training: the test set for all variants is the same.
- Disassembled 793 lines;  690 answers returned to the training, this is +20%.
- The judge sided with one of the passes: `attitude` always, `react` always, 85% always, `escalate` always 80%. In other cases, `escalate` was usually placed below both passes.

**Brief questions (g7).** The wording of `react`, `attitude` and `escalate` in the scheduler is shortened, the meaning and answers of markup are the same:

| request | was | became |
|---|---|---|
| `react` (urgent) | 201 token, 23,4 ms | 184 token, 22,6 ms (−3%) |
| `attitude` + `escalate` (background) | 467 tokens, 41,6 ms | 384 token, 34,5 ms (−17%) |

The scheduler now sets `attitude` and `escalate` with one background request (formerly two), so that the background after the threat is about 28% less. The common prefix for (strands `_slot_probs_shared_prefix`) questions is checked and not taken: on short states it is slower, 61 ms vs 43 ms on three-question request.

**Results:**

| | g5 | g6 (GPT) | g6c (GPT + judge) | g7 (g6c + settlers, short questions) |
|---|---|---|---|---|
| delayed cards: `escalate` accurately / ±1 | 58% / 94% | 70% / 95% | 71% / 95% | 72% / 94%* |
| delayed: reaction, food menu | 69% | 71% | 73% | 77%* |
| play scenes: "Call / Not Call" (threshold 2,5) | 63% | 90% | 80% | 89%* |
| play scenes: reaction | 60% | 76% | 76% | 71%* |
| test set, 76 scenes: en reaction / result 0,5 | 97% / 89% | 93% / 84% | 96% / 93% | 96% / 86% |
| general tasks (500 of the postponed) | 69,8% | 69,2% | 69,4% | 68,8% |

\* In the new, short formulations that g7 was taught. Game scenes at g7 - with Malet the settler ([make_probes.py](make_probes.py) `--out data/probes_g7`). The test set asks questions in its own, long formulations, so g7 there slightly sags in the end and in relation to the question.

**Threshold `escalate`.** The planner compares the average level to the threshold, and the average level does not reach 3, even when the standard says "calm". At the threshold of 3, the model is called a large model in 3–4 times less than the desired one, accuracy is high 64–70%. At 2,5, 85–89% accuracy and call count close to benchmark. The threshold in the planner is reduced to 2,5.

**In game** (`SCENARIO=rescue`, Malet at Lobart Farm):
- **g5:** flees, silently.
- **g6c:**  `escalate` 2,1: Malet settler unknown to her.
- **g7:**
  - "call for help" via 31 ms, `escalate` 3,8;
  - via 6,2 with a large model shouting on the "go: Help me.! Wolf! Don’t let him get to me – I can’t do it! – and sets out to "seek help from the hero.";
  - malet killed the wolf himself (scripts fought back), and g7 hero does not thank: `escalate` 1,7, attitude "has not changed".

The g7 model cannot be put into service without a new scheduler code: it is learned from short wordings from the program `server/src/gothic_ai/brain/situation.py`. This code is in `main` from the commit "M5c: the end of a threat; a free npc's words and body agree". Conversely, g5 with new code gets odd questions, so server and service change together.

 g7 with this code passes `rescue` and `rescue_self` 8 from 8 (see below. [docs/npc-agent.md](../../docs/npc-agent.md)).

## First sound NPC to the hero's phrase: a question `voice`, g8 and g8b (2026-10-13)

> **Cut 2026-10-14.** The first words on the phrase of the hero now speaks fast language model (Gemma, [docs/npc-agent.md](../../docs/npc-agent.md#face)), and the behavioral model left only the body. The server does not ask `voice` anymore; `make_voice.py`, `score_voice.py`, `voice_phrases.yaml`  `evals/talk-reactions` is deleted and remains in history git. Models in the service (g9e) question know, the next one does not need it.

**Rationale.** While the big model is thinking about the answer, NPC immediately emits "the sound:"Hmm...,"That’s "it.,"What?!,"Ugh!, "Wow!?". Sound type selects decider, `voice` question in [reflex.py](../../server/src/gothic_ai/brain/reflex.py). On the [evals/talk-reactions](../../evals/talk-reactions/README.md) g7 test, it was guessed 76%. Worst of all are disturbing news (`surprise` 2/9, go into the "normal message") and insults (`displeasure` 5/10).

**Data.** No subscription calls.
- [voice_phrases.yaml](voice_phrases.yaml): 844 hero phrases in six types, from 107 to 163. I wrote and marked (Claude) according to the same rules as the test.
- There are no test phrases here, their close retellings and the same events too. Test NPC (Xardas, Lobart, guards at the gate) in the data is not.
- [make_voice.py](make_voice.py) gives each phrase a random NPC from character cards ([characters.json](../../server/src/gothic_ai/gamedata/characters.json)). The state builds server code (`Reflexes._state`) as in the game:
  - character line from the card, 10% does not have it;
  - time and distance;
  - sometimes a place, a stranger near and intention NPC.
- 12% phrases are written as speech recognition can give them: lowercase, without signs.
- Every tenth sentence of each type goes into the test.

**Training.**  g7 data plus `voice`, 2 lines from the era v1-2610.
- The service was not stopped at this time: it was a game of another session. Microbatche 4 × accumulation 8 - the same 32 one step. Training was enough ~6 GB next to the service.
- **g8** — each phrase of two NPC: 1516 strings, 26% game lines of learning. 21 minute.
- **g8b** —  NPC: 758 strings. 19 minute.

**Sound** ([score_voice.py](score_voice.py), server-threshold):

| | g7 | g8 | **g8b** |
|---|---|---|---|
| test 59 quote: Right | 76% | 98% | **98%** |
| — `surprise` / `displeasure` | 2/9 / 5/10 | 9/9 / 9/10 | **9/9 / 9/10** |
| — pitch out of place | 1 | 1 | 1 |
| postponed phrases, 172, other NPC: correct | 61% | 95% | **94%** |
| — pitch out of place | 16 | 1 | 6 |
| the same request coincided with the g7 | — | 43/59 | 47/59 |

- **Test miss one.** "Your tower will soon collapse, and you with" her, the model takes for alarming news, although it is a threat.
- **Strong g8b sounds out of place on delayed phrases - controversial:**
  - "I'm new to town" to a skeptical gatekeeper — `doubt`;
  - "Your product is a fake, you've been tricked!" — `displeasure`.
- **Gesture** sliding. On bragging, g8b shakes its head (g7 nods), on "Where's the forge here?" shrugs its shoulders. g7 (") 19 forget was used in 59, g8b forget 12.
- **Confidence is almost always higher 0,95.** Server Thresholds (0,25 and 0,2) now cut almost nothing off.
- **The test measures my markup, and the training phrases were written after the test.** Retelling removed, but the types are the same, so 98% is a top score. Fairer 94% on the pending phrases with other NPC, and finally show the game.

**The rest of it just didn't go down g8b:**

| | g7 | g8 | **g8b** |
|---|---|---|---|
| postponed cards: reaction, product menu / menu | 77% / 64% | 71% / 56% | **79% / 64%** |
| — attitude | 91% | 87% | 90% |
| — `escalate` precisely / ±1 | 72% / 94% | 68% / 90% | 68% / 92% |
| test kit, 76 scenes: reaction en / ru / en_rev | 96 / 96 / 96% | 97 / 93 / 96% | **99 / 97 / 97%** |
| — summation 0,5 | 86% | 93% | **96%** |
| — threat | 10/11 | 10/11 | **11/11** |
| — attitude ✓ / ±1 | 83% / 95% | 86% / 96% | 80% / 95% |
| — `extra` | 6/6 | 6/6 | 5/6 |
| — `escalate` according to my standard: let's say / ±1 / AUROC | 84% / 89% / 0,81 | 86% / 92% / 0,79 | 82% / 91% / 0,80 |
| general tasks (500 of the postponed) | 68,8% | 70,2% | 70,0% |

- ** g8 has twice as many `voice` strings and loses 4–8 pp.**  `gpt-6.1-sol` response cards: reaction, attitude, `escalate`. Sucked all the metrics at once, so it looks like a nuisance, not a scatter.  g8 test loss has increased since the second half of training.
- **g8b level g7** and it works better in the test kit. `escalate` exactly −4 pp (±1 −2) – on 134 lines, this is within the spread between launches  g6c and g7 differed in 4 pp.

**Through service.** Checked by the second, temporary instance on another port, the working service was not touched. The talk-reactions test did the same, 58/59 ([preds/gothic-g8b.jsonl](../../evals/talk-reactions/preds/gothic-g8b.jsonl)). Two-question (sound and gesture): p50 47 ms, p90 52 ms.

The wording of the questions has not changed, so g8b is put into the service without editing the server.

```bash
cd decider-service/tuning
uv run --project ../../server --with pyyaml python make_voice.py   # data/voice: проверка
uv run --project ../../server --with pyyaml python make_voice.py --per-phrase 1 --out voice1
rsync -a data/voice data/voice1 <gpu-host>:gothic-ai/tuning/data/
#  GPU server: g7 + voice1 data, training, comparison
cd ~/gothic-ai/tuning && mkdir -p data/train_g8b
cat data/train_g7/gothic_train.jsonl data/voice1/gothic_train.jsonl > data/train_g8b/gothic_train.jsonl
cat data/train_g7/gothic_val.jsonl data/voice1/gothic_val.jsonl > data/train_g8b/gothic_val.jsonl
~/gothic-ai/decider/.venv/bin/python finetune.py --data data --train train_g8b --out ckpt/g8b \
  --epochs 2 --micro-batch 4 --grad-accum 8
~/gothic-ai/decider/.venv/bin/python score_voice.py --data data --voice voice g7=ckpt/g7 g8b=ckpt/g8b
```

`score_voice.py` check out `data/voice`two-by-one NPC phrase-wise. The words are the same as those in the `voice1`: division into training and verification of the number NPC depends.

### In-game and g8c: Phrases How Speech Recognition Writes Them (2026-10-13)

**In game g8b** (Xardas, live answers):
- the sound is 0,17–0,33 with the hero's phrase, the answer is 4–7 s the;
- 5  6 phrases give you the sound you need;
- "Lester is dead" gave a calm "So...".

Speech recognition writes "Leicester is dead": without an "e" and with a dot. This is the record g8b is responding to `ack` 0,54. If you substitute the same phrase with "e", it will be `surprise` 0,83.

**g8c** —  g8b data, but `voice` phrases are almost half written as recognition says them: "no" (`make_voice.py`, `HEARD`). The test is now asked twice: how it is typed and how it is heard.

| | g8b | g8c |
|---|---|---|
| test: How Received/How Heard | 58/59 / 57/59 | 58/59 / 57/59 |
| "Leicester is dead." | `ack` 0,54 | `ack` 0,90 |
| postulate | 94% | 92% |
| postponed cards: reaction, product menu / menu | 79% / 64% | 71% / 61% |
| test set, 76 scenes: reaction en, result in 0,5 | 99%, 96% | 99%, 95% |

g8c I didn’t win anything, I stayed in the service g8b. It's not just an "e": a short death story with a dot on the end for a model is a common message. Almost all `surprise` phrases in learning end in "!!, and recognition often puts a stop ("You’re lying."). The next attempt is to replace the teaching phrases "!!" with "..." and add short news without exclamation.

**For g9** ( `do` session questions about day life) — `data/voice1d`:
- " `make_voice.py` recording as "heard" now without e and with a "dot"instead of !!: Orcs attack town.";
-  `surprise` added 40 calm news with a point: "Watras is dead.,"Mill burnt down.".

The "as heard" test is reassembled by the same rule. The point instead " of the! recognition puts in the game: "Sardas, orcs attacked the city.".

**Outcome** (the "as heard" test is reassembled, g8b now has disturbing news 4/9):

| | g8b | g9 (+ `do`) | g9b (+ half-heart `do`) | g8d (without `do`) |
|---|---|---|---|---|
| the sound of "as heard": disturbing news | 4/9 | 6/9 | 8/9 | 7/9 |
| phrasing | 93% | 95% | 92% | 93% |
| 76 scenes: summation 0,5 | **96%** | 88% | 91% | 89% |
| cards: your own menu NPC | **64%** | — | — | 56% |
| temperature | 1,33 | 1,40 | 1,33 | 1,56 |

All three models corrected the sound "as heard", and all three subsided in reactions to 5–8 p. g9 and g9b I was teaching a session about day life g8d same g8bonly with `voice1d` instead `voice1`. So `voice1d` itself gives a drawdown, not just the strings `do`.

 g8d temperature is not to blame. If you fit it only on the scheduler check, without the voice lines, it goes even higher, 1,65: the model is less calibrated on the scheduler questions themselves.

The service stays g8b. Her miss on the news, said with a dot, harmless: the sounds of `ack` ("That's how.", "So.") from the very beginning are chosen so as to approach the news.

**g9e — graduation g8b**  g9d Recipe for the Neighboring Session (section on `do`, branch `claude/wave2-g9`):
- all lines of Gothic (g7 + voice1) are repeated, the teacher is the teacher herself g8b;
- new lines: `do` (785) and `voice1d` (794);
- 27 minute.

| | g8b | g9d (new: `do`) | **g9e** (new: `do` + `voice1d`) |
|---|---|---|---|
| the sound of "as heard": right/troubling news | 92% / 4/9 | 92% / 4/9 | **97% / 7/9** |
| sound, test as typed | 98% | 97% | 98% |
| sound delayed: right/strong out of place | 93% / 5 | 93% / 4 | 92% / 7 |
| 76 scenes: reaction en / ru / en_rev | 99 / 97 / 97% | 99 / 96 / 99% | 99 / 97 / 97% |
| — summation 0,5 at 0,7 | **96%** / 79% | 91% / 86% | 92% / **87%** |
| — categories, attitude ✓ | smack-a-bang g8b, 80% | like g8b, 86% | like g8b, 86% |
| cards: reaction with thresholds / your menu / attitude / `escalate` | 74 / 64 / 90 / 68% | 77 / 61 / 88 / 76% | **79** / 61 / 90 / 72% |

- **The sound "as heard" corrected without loss of reaction.**  g9e has g9d or higher reactions: learning from a finished model with it as a teacher keeps the same, learning from scratch (g8d) does not.
- **" 0,5"scores are lower than g8b, both of which are (91–92%).** The reason is a few scenes where g8b itself is on edge (0,54–0,58);  0,7 is better for both.
- **Strong sounds are not appropriate for the postponed phrases in g9e 7 g8b 5.**
  - Three are the same as g8b, and they are controversial: "I slept in the woods" → `doubt`, twice "Your product is a fake" → `displeasure`.
  - Four new: twice bragging "Gangsters run away only when they hear my name" → `surprise`, "I just saw Watras at the temple" → `surprise`, "This is for you." → `displeasure` (0,43).
- ** g9e 's day measurements were not taken off:** it's being run by a neighbor session. The `do` menu is still in the shadows.

## Next Hour Class: Question `do`, g9–g9d (2026-10-13)

**Rationale.** The menu of the hour ([daylife.py](../../server/src/gothic_ai/daylife.py), step 6 second wave in [npc-tools.md](../../docs/npc-tools.md#done-household)) offers NPC to go for care: tell the news to a friend, pray after the death seen, drink down the loss. g8b the reason for the campaign in the text of the option does not read: on the measurement of the day ([day_probe.py](../../evals/npc-decisions/day_probe.py)) P(chat) with the news and without it the same, 0,29.

**Data** — [make_day.py](make_day.py). Requests build server code (measuring grid: `daylife.day_menu`, `SituationBuilder`) for dump people, except 31 NPC measurement by (measurement id).
- Every NPC two o'clock in the afternoon; by the hour - lines without care and with those worries for which his menu gives a hike:
  - the news of three types (lied, lured a reward, did not return the debt) about a random acquaintance;
  - same campaign without a reason (control);
  - death;
  - loss: reward (in a state of wishing for a lie, as in a game) or debt.
- 1055 line, 211 NPC. Markup `gpt-6.1-sol` in two passes, in the second menu addressed: matched 880 (83%), 132 call subscription.  785 training, 95 (testing every tenth NPC).
- Reference: News - Go Tell 200 vs 63 "as usual"; without cause - 18 vs 77; death: Praying 183 Against 54; loss - in the 68 tavern vs. 125 (decisive character).

**Options.** Everything – 2 era, microbatch 4 × accumulation 8, next to service, 23–25 minutes.
- **g9** —  v1-2610: g7 + voice1d (voice adjusted for speech recognition, adjacent session) + strings `do`;
- **g9b** — the `do` strings are half the size;
- **g9c** —  v1-2610: g8b (g7 + voice1) data + strings `do`;
- **g9d** — **from g8b**: line-learning `do`, and all lines of Gothic (g7 + voice1) repeat the answers themselves g8b as teachers, the same mechanism as the general tasks (`--parent ckpt/g8b`, data_g9d/replay).

| | g8b | g9 | g9b | g9c | **g9d** |
|---|---|---|---|---|---|
| **day-stopping:** P(chat) news - for no reason | −0,01 | +0,48 | +0,57 | — | **+0,49** |
| — `do` right at the threshold 0,5 | 52% | 84% | 86% | — | **88%** |
| — news / death / loss / without cause | 6 / 26 / 44 / 83% | 71 / 87 / 92 / 77% | 55 / 87 / 96 / 91% | — | 68 / 96 / 84 / 89% |
| — same choice with the reversed menu | 92% | 94% | 95% | — | 95% |
| **voice:** postponed / Test / As Heard | 93 / 98 / 92% | 95 / 97 / 93% | 92 / 98 / 97% | 88 / 98 / 90% | 93 / 97 / 92% |
| **postcard:** threshold-reaction | 76% | 76% | 71% | 76% | **77%** |
| — ratio / `escalate` is exactly | 86 / 64% | 87 / 71% | 89 / 67% | 87 / 60% | 88 / 71% |
| **76 scene:** reaction en / ru / en_rev | 99 / 97 / 97% | 97 / 99 / 97% | 97 / 97 / 96% | 97 / 97 / 99% | 99 / 96 / 99% |
| — summation 0,5 (at 0,4) | 96% (97%) | 88% (93%) | 91% (95%) | 91% | 91% (95%) |
| — summation 0,7 | 79% | 80% | 86% | 84% | 86% |
| general tasks (500 of the postponed) | 70,0% | 69,8% | 69,4% | 68,2% | 69,4% |

- **Measurement of the day**  g9, g9b and g9d: all rules pass "`do` is no worse than the old `plan` on the same lines" (−17,6, −5,9 and −9,4 para.). This rule compares the unequal: in the old menu there is no hike, and on the lines with care its standard "is as usual". On the lines without care `do` g9d is true in 100%.  g9b is still down on news 60%. Delayed two +3,8 ms;  g9b was running at someone else's load on GPU.
- **"The 0,5"Outcome on 76 Stages Walks From Launch to Launch:** g7 86%, g8 93%, g8b 96%, g8c 95%, g8d (data from g7 + voice1d, without `do`) 89%, g9c 91%. So 96% at g8b A successful run, not a level that gives learning from scratch.  g9d has a 4 scene, three of which g8b itself has (0,54–0,58); the real loss is one: "Lotar, the hero does not listen to warnings", 0,84 → 0,47. At the threshold 0,7 g9d better g8b (86% against 79%).
- **g9d — better:** the menu of the day reads, voice and cards at g8b level, common −0,6 tasks p. Retraining from a ready-made model with her as a teacher keeps the old answers better than learning from scratch.
- **On the service — g9e** (2026-10-13, 16:53 MSK:)Same recipe as g9d, plus `voice1d` voice strings (section on `voice` above). The day's freezing hasn't been filmed yet;  `do` menu still applies by default with 2026-10-13 (`--no-apply-day` returns shadow). Next PostNext Models to Teach Over g9e (`--parent ckpt/g9e`) With Herself as a Teacher.
- **There's no reason in the game:** the "tell" menu only gives with the news, so control is a measure of whether the model reads the reason.

```bash
cd decider-service/tuning
uv run --project ../../server python make_day.py rows
uv run --project ../../server python make_day.py label A && uv run --project ../../server python make_day.py label B
uv run --project ../../server python make_day.py build --out day1
rsync -a data/day1 <gpu-host>:gothic-ai/tuning/data/
# on GPU-server g9d - lines do top-up g8b, the lines of Gothic recapitulation with g8b teacher
cd ~/gothic-ai/tuning && mkdir -p data_g9d/replay data_g9d/train_g9d
cat data/replay/replay.jsonl data/train_g7/gothic_train.jsonl data/voice1/gothic_train.jsonl > data_g9d/replay/replay.jsonl
cp data/replay/replay_heldout.jsonl data_g9d/replay/
cp data/day1/gothic_train.jsonl data_g9d/train_g9d/
cat data/train_g8b/gothic_val.jsonl data/day1/gothic_val.jsonl > data_g9d/train_g9d/gothic_val.jsonl
~/gothic-ai/decider/.venv/bin/python finetune.py --data data_g9d --train train_g9d --out ckpt/g9d \
  --parent ckpt/g8b --epochs 2 --micro-batch 4 --grad-accum 8
# measurement of the day: second copy of the service on another port, the worker is not touching
systemd-run --user --unit=gothic-decider-g9d --setenv=GOTHIC_DECIDER_PORT=47833 \
  --setenv=GOTHIC_DECIDER_CHECKPOINT=$HOME/gothic-ai/tuning/ckpt/g9d $HOME/gothic-ai/decider/deploy/run.sh
```

## How to turn on the service

With 2026-10-13, the service on the GPU server runs on **g9e** (additional training from g8b, section on `voice` above). On the same day, g8b was used, and on 2026-10-12  g7.

- **g9e service** selects the same thing as without it, in 700 from 702 responses of the test set. The odds are no more than 0,025 ([preds/service-g9e.jsonl](../../evals/npc-decisions/preds/service-g9e.jsonl)).  talk-reactions — 58/59 test, p50 48 ms.
- **g8b service** selected the same thing as without it, in 701 from 702 responses of the test set. The odds are no more than 0,024 ([preds/service-g8b.jsonl](../../evals/npc-decisions/preds/service-g8b.jsonl)).
- **g7 service** selected the same thing as in the run without it, in 221 from 228 test set queries. The rest of 7 are almost draws: the difference between the first two variants is no more than 0,034, `p_true` is about 0,5, the probabilities differ no more than 0,025 (package processing). Video memory is as much as the g5.

Service takes checkpoint from `GOTHIC_DECIDER_CHECKPOINT`. On a GPU server:

```bash
rsync -a --exclude replay_teacher.jsonl ~/gothic-ai/tuning/ckpt/g9e/ ~/gothic-ai/decider/models/gothic-g9e/
mkdir -p ~/.config/systemd/user/gothic-decider.service.d
printf '[Service]\nEnvironment=GOTHIC_DECIDER_CHECKPOINT=%%h/gothic-ai/decider/models/gothic-g9e\n' \
  > ~/.config/systemd/user/gothic-decider.service.d/checkpoint.conf
systemctl --user daemon-reload && systemctl --user restart gothic-decider
```

Back to g8b, g7 or g5 same `checkpoint.conf` with `gothic-g8b`, `gothic-g7` or `gothic-g5`. g5 the same choice in all 228 queries of the test set, the probabilities differ no more than on 0,022, 4,65 GB. Return v1-2610: Remove `checkpoint.conf`, then `daemon-reload`, and `restart`.

## Next steps

- **More data.** The pilot's 392 cards. A thousand or two will give stability, and the production menu needs more scenes: two passes diverge most often.
- **Menu is like a type NPC.** When the real menus of the merchant, the guard and the blacksmith appear, they need to be generated as `rich` questions.
- **Planner thresholds** matched v1-2610.  g2, with confidence from 0,5, is almost correct, the thresholds can be revised.
