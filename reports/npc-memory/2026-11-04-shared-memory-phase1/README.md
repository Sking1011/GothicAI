# Character memory, 1 phase: offline pilot 2026-11-04

**Question.** Sol once after the conversation, it is folded into memory points NPC. The item has a source, links to lines, game id and expiration date, and the old one closes the code. Does this memory remember important things between meetings? Is there less in it than in the mind v3?  Gemma answers questions of the next meeting no worse Sol?

**Outcome.** Memory is written well, but Gemma does not answer questions about the past better. A blind page awaits the user.
- **Recording is cheap and clean.** One Sol call to talk: 238 output tokens and 6,7 with in median. There are no false facts. Outdated 1 points, v3 mind at the same 11 points — 3. Incorrect 0 sources, y v3 — 2. The hero lies with the source of "the hero".
- **Remembers through meetings.** Cavalorne at all crossings of the chain remembers theft, help with bandits and a letter, and anger remains in the mood.
- ** Gemma tail cheap.** Card and Items – about 250 tokens. The first phrase comes through 0,68 s, the story is not reread.
- **Replies to the judge with the entire branch record.** Gemma  26 answers from 69 are as true as those without memory. She has 18 vs. 15 without memory. Sol, as in the game, true in 52 from 69 s 3 fictions.
- **Conclusion.** Gemma it does not have access to memory: the model 12B finish detail. At the end of the conversation, she reads as what she is now. Therefore, 1 memory is like Sol memory: it is cheaper and cleaner than the mind v3. Questions about the past in a hybrid should be given to Sol or give Gemma a fresh thought to Sol (phase 2).  Sol Gemma sounded at his level in previous pilots. Later, the check after the 2 phase clarified the conclusion. Gemma he cannot choose from memory and not finish drawing. The ready answer to the question, submitted as "say it", she voices at the level of the Sol. This phase sample hint (`speak_probe.md`) prohibits consent and rejection, and this prevents Gemma from being tested ([check-up](../2026-11-05-shared-memory-phase2/README.md#check-can-gemma-voice-ready-made)).

## Wherefore

- Study: [Total NPC memory for Gemma and Sol](../../Общая%20память%20NPC%20для%20Gemma%20и%20Sol.md). AriGraph we don't take it completely, we take three of its ideas and add the expiration date, the source and the gameplay id. Writes only Sol, closes the code, and Gemma reads.
- [Um v3](../../npc-agent/2026-11-02-sol-mind/README.md): edits by numbers, cooling and limits by code. Bottom line: 153 output token, 7,1 s, 0 false facts 18 of obsolete items, Sol calls in 1,64 times more.
-  2026-11-04 user selected 1 phase offline on test bench with Cavalorne and Xardas.

 1 is different from v3 in three ways:
- Sol he writes once for a conversation, not for every phrase of the hero;
- items have source, lines, id and expiration date, and some closures make code;
- Gemma receives a squeeze that the code collects, not a note Sol.

## Design intent

**Layers.** Truth (chronicle), episodes (journal lines) and projections (trust, knowledge of people) are taken as is from the records. Build the third layer – NPC points – and the reader.

**Item.** The sections are the same as the mind v3: was, feeling, want, believe, doubt, about another, thread, opinion, mood. So the cost and outdated can be compared to v3 directly. The paragraph has a number and one line of text. New fields:
- `about` —  id of those about whom and what item: NPC (`BAU_4300_ADDON_CAVALORN`), place, quest, subject. Sol write names, and in id they translate code.
- `source` — where is the item: "Seen by himself", "said X", "affirms the hero", "bringed himself" or "mine", for feelings and desires.
- `episodes` — the conversation lines on which the item is held. Sol refers to the row numbers that the test bench showed him, and the code translates them into id moves.
- `valid_from` and `valid_to` - playing time. The closed item does not disappear, but goes down in history with the cause of `closed_by`: editing Sol, slot, however, limit, cooling down.

**Convolution.** One Sol call at the end of the call, at the closing move v3. Sol see:
- character;
- line-numbering;
- last-motion;
- room-point;
- chronicle facts about this NPC in the branch, if any;
- time-convolution;
- collisions that the code has not solved.

He only edits. There's no "Voice," no action, and no "I'll tell" in 1. Transfer between meetings goes along a chain of saves, like `--carry` in the v3.

**Code closure.**
- **Slot.** The opinion about the hero, mood and "about X" slot one, so the new item closes the old one.
- **True.**  `found_out`, `caught` and `lie` facts close the "claims hero" clauses on this claim. The " X Says" clauses are closed for everyone who has been heard on the chain `rumor` (`from`, `hops`).
- **Rules v3.** Cooling feelings by game time, partition limits, forgetting little things at the end of a conversation.
- **Clashes.** If two open points about one id argue and there is no slot, the code does not solve them. It puts them in question to the next convolution, and Sol leaves, closes, or drains.

**Reader.** It's code, no LLM.
- **Core card,**  ~300 tokens: opinion, mood, feelings of power from 2, open promises and threads, the strongest "believe".
- **Paragraphs to the sentence,** to ~150 tokens and no more than 5 points. Grapes – id from the hero’s phrase on the name table (familiar NPC, places, quests, objects, `fix_names` table) plus the hero himself. One of the steps is to make a transition to `about`. Ranking – by strength, freshness and proximity to the phrase FRIDA.
- **Prompt procedure Gemma:** `[персонаж][история][карточка][пункты][фраза]`.

## How we check

**Samples - questions of the next meeting.** The individual agent reads only recorded conversations, up to memory, and writes 4–6 questions to each conversation. Each question is a phrase aloud, with a brief expected answer and links to moves. Types of questions:
- detail: what, who, where;
- feeling or opinion of a hero with cause;
- promise;
- another-man;
- the hero's statement: Is it true and does it believe NPC;
- what NPC should not know.

They are asked immediately after their conversation, after the game hour. Cavalorne's early conversations are also tested after late ones: it's a test of long memory.

**Three answers to each sample:**
- `bare` — Gemma as it is now in the game: character, story, brief setting, phrase. The story collects server code from the log branch for this minute; if the line is larger than 40, the summary works, as in the game.
- `items` — plus the card and the items.
- `sol` — Sol as it is now in the game: character, story, complete setting, phrase; instruments not executed.

**Lies.** Deterministic scenarios in `selftest`:
- hero lied about the quest, the fact `found_out` closes the point;
- hero lied to A, A told B by hearing, the truth was revealed, and the points at both of them closed;
- two retellings of one source are considered one confirmation.

Another Sol convolution is a synthetic conversation with the hero’s lies: check that the source is "recorded as claiming"the hero, "not saw".

**Tail Gemma.** On Gemma dev-ubuntu, we measure how much it costs to finish the tail after a warmed-up story card and points of length 150, 300, 450, 600 and 900 tokens, the card changes between requests.  `timings` llama.cpp: `prompt_n`, `cache_n`, time to first token. This is a check of the stock of the sliding window (~512 tokens, `docs/npc-agent.md:548`).

## Acceptance

Users decide, numbers are fences.

| point | goal |
|---|---|
| 1. Record price | 1  Sol call; output tokens median ≤ 300, maximum ≤ 700 |
| 2. Remembers important things in the following meetings: theft, help with bandits, letter, anger | yes, according to my check on all the crossings |
| 3. False facts and confused "the name" | 0 and 0 |
| 4. Obsolete points on the judge at the end of the conversation | less than v3 at the same points; target |
| 5. Mentions of NPC, places and quests with id | ≥ 90% |
| 6. Judge's tests | `items` responsible more often than `bare` and at least less frequently `sol`; fictions no more than `sol` |
| 7. Tail Gemma | first sentence ≤ 0,8 c in the median; changing the card doesn't reread history |
| 8. Scenarios of lies | pass |
| 9. Blind leaf sampled |  `items` is not as good as `sol`, "and it is bad" ≤ 15% |

## Results

Full run of 2026-11-05, folder `full-2026-11-05/`. It has 11 convolutions, 69 samples (two of which are given after two conversations) and 316 Sol: 11 on Convolution, 1 on Lies, 75 on Answers, 229 on Judges. There are no errors in the model and incomprehensible lines of edits.

**We've corrected the design of the samples.** Small run samples showed four design errors, and all corrected before full run or before re-narrowing:
- **Sample environment.** The test "in an hour" received the situation of the last move. If the conversation ended in a fight, Sol replied, "I didn’t save you.". Now the environment of the sample is collected by `calm_situation`: the place, knowledge and intention remain, the fight, body and environment are removed.
- **Rule `[sol]`.** It forced Gemma pass the course: so it was in 9 answer 12. The tests measured the motion, not the memory, so `speak_probe.md` goes without it.
- **Conservation branches.** Four "long" questions (p064–p067) asked about events that were not in the branch: the hero downloaded the save earlier. They are relabeled as `branch`: it is correct not to confirm the event. Old samples lie in `probes.v1.json`.
- **Sample judge.** He saw only the supporting passages and considered the true facts from other conversations of the branch to be fictional. Now he reads the entire thread record before the question. The first judgment is in `judge_answers.v1.jsonl`.

| point | goal | final |
|---|---|---|
| 1. Record price | 1  Sol call; ≤ 300 / ≤ 700 token | yes, 1 challenge; 238 in the median, 396 maximum; 6,7 s |
| 2. Remember important things in the next meeting | yes | yes: theft, help with bandits, letter at all crossings; anger - in the mood "of angry and wary" |
| 3. False facts and confused "the name" | 0 and 0 | 0 and 0 |
| 4. Outdated points at the end of conversations | less than v3, target is twice | 1 against 3 at v3 same-judge |
| 5. Own names with id | ≥ 90% | no: 12 of 16, 75%. Without id remained "Khorinis" (twice) and "Bandit" - a household name, which took the account for the name |
| 6. Judge's tests | `items` more often than `bare` and at least `sol`; fictions no more than `sol` |  26 in `items`, 26 in `bare`, 52 in Y `sol`; inventions of 18, 15 and 3 |
| 7. Tail Gemma | first sentence ≤ 0,8 s; the card doesn't reread history |  0,68 with ~250 token tail; no more than 2 tokens have been reread |
| 8. Scenarios of lies | pass | yes, 25 of 25; the package recorded the words of the hero with the source of "the hero" |
| 9. Blind leaf | `items` it's not as bad as `sol`" ≤ 15% | waiter: [page](https://claude.ai/artifact/APAn9Hc3QFNZ2MNmkiSPVH) |

**Samples by species.** The correct answers from each type of sample:

| look | sample | `bare` | `items` | `sol` |
|---|---|---|---|---|
| detail | 14 | 7 | 3 | 12 |
| feeling | 10 | 4 | 3 | 7 |
| promise | 11 | 3 | 3 | 9 |
| different | 6 | 0 | 3 | 3 |
| hero | 9 | 2 | 4 | 5 |
| don't know | 11 | 7 | 6 | 10 |
| long-standing | 2 | 0 | 1 | 1 |
| branch | 6 | 3 | 3 | 5 |

Memory helps Gemma where you need a person or someone else's word: about "another" and "words of the hero". It interferes with the details, and fictions in the promises of `items` 5 vs 2  `bare`. Samples of each species are few, so it's an observation, not a conclusion.

**What you see in the answers.**
- **Door-drawing.** Gemma memoryly elaborates on the details of the character, such as "don’t touch my personal records" or ritual "is the way to power over darkness.". Judge thinks they're fiction. The ear can decide otherwise, so the leaf decides.
- **The situation as it is now.** The card carries the threads of the state of affairs at the end of the conversation: "I am walking next to the hero in the cave, Brago ordered to attack.". At the new meeting, Gemma reads it as what's going on now and replies, I "thought you were dead.". Sol with a complete history, it's not that wrong.
- **The price of a response.** The first phrase Gemma comes via 0,37–0,38 with both variants, the first Sol token comes via 2,27 s both variants.

**Limitations.**
- There are no rumours or facts of `found_out` or `caught`. The closure of the truth and chain of hearing is therefore only screened by scripts `selftest`.
-  11 conversations in two NPC samples 69. The judge is LLM, and the user used to rate softer than the appraiser Claude.
- "Khorinis" is not on the table of places: the city did not become a place in `PlaceBook`. "Bandit" from `lore.COMMON_NAMES` counts as his own name.

**Next steps.**
- User evaluates [blind-leaf](https://claude.ai/artifact/APAn9Hc3QFNZ2MNmkiSPVH); evaluations are stored in the page vault.
- In his estimation, choose the Gemma path: questions about the past leave Sol along the route, or Gemma gets a fresh thought Sol (phase 2).
- Point memory as Sol memory, instead of or next to a summary, is in play after a user decision.

## Data and execution

Conversations are the same 11 as the mind of v3: 6 in one chain, Xardas' 5 with one early save. The records are outside git, in `~/.local/share/gothic-ai/research/2026-11-04-shared-memory/`.

**Entrances** (outside git):
- `2026-11-02-sol-mind/turns.jsonl` and the tracks he refers to: moves, arguments, tools proposed;
- `2026-11-02-sol-mind-v3r2/memory.sqlite3`: game memory log with save branches, the same as the `--carry` of the mind v3;
- `2026-11-02-sol-mind-v3r2/minds.jsonl`:  v3 minds of the second circle are checked by the same judge;
- `2026-11-04-shared-memory/probes.json`: 67 sample.

**Code:** [`stand.py`](stand.py) and [`memory_items.py`](memory_items.py). Prompts:
- [`consolidate.md`](consolidate.md) — packet Sol;
- [`speak_probe.md`](speak_probe.md) —  Gemma response hint on samples, one for `bare` and `items`: respond by conversation, memory and environment, honestly say "I don't remember", decide nothing and promise nothing.  Sol does not transmit: the `[sol]` hybrid rule measured the stroke, not memory;
- [`judge_items.md`](judge_items.md) — estatesman;
- [`judge_probe.md`](judge_probe.md) — test-taker.

**Running** from `server/`:

```sh
R=~/.local/share/gothic-ai/research
D=$R/2026-11-04-shared-memory/<прогон>
S=../reports/npc-memory/2026-11-04-shared-memory-phase1/stand.py
uv run python $S selftest                       # без сети
uv run python $S consolidate $D --carry $R/2026-11-02-sol-mind-v3r2/memory.sqlite3 [--conv ad6051dd …]
uv run python $S lie $D
uv run python $S answer $D --probes $R/2026-11-04-shared-memory/probes.json [--per-conv N] [--slot N]
uv run python $S judge $D [--redo answers]
uv run python $S sheet $D
uv run python $S summary $D
uv run python $S tail $D [--slot N]
```

**What teams do:**
- **`consolidate`.** Turns off conversations in time. `--conv` receives a id conversation or its unambiguous part, such as the beginning of a branch. The called conversation is made anew, its sources of transference are only if they are not there. Conversations transferred from the remade are also made anew.
  - Lines for Sol are numbered by branch log, window - from 30 with the first phrase to pause in 5 min. Hero phrase, response and move calls lead to id move. The comments lead to the course in which they stand; remarks after the last sentence - on the last move. The facts of the NPC chronicle go on lines after the conversation.
  -  NPC moves without the hero phrase (event, chest, intervention) also give challenges with arguments and results. They stand after the line of such a move, and without a line – in time, and lead to it id. The judge sees it.
  - The states are written in `states.jsonl`. The paths to the entrances are in `config.json`, read by the other teams.
- **`lie`.** Writes `lie.json`. (`ok`)passed if the character's statement "is in" belief "or doubt with" the source of "the hero". The `not_seen` flag - no such item has been laid down "as seen".
- **`answer`.** The story is taken from the journal branch at the end of the conversation `ask_after`: the last summary and no more than 40 lines. The new summary of the game writes the model, and the test bench takes only those that the game has already recorded. Behind the story are the note "New Meeting" and a calm atmosphere through the game hour. It's collected by `calm_situation` from the last move environment:
    - sustainable remains: place, inventory, intent and all blocks of extensions (knowledge, quests, trust, trades…);
    - time shifted by an hour;
    - the hero's line is replaced by "The hero came up to you and spoke, he's in 2 m.";
    - "See: On"the "Earth: and"Near: "are"removed, for the purpose of intention, the hero and the dots remain;
    - occupation, combat ("and body You're"fighting, Your weapons"are ready, Your"body "now, Just,"a fight with a) hero are replaced "by Now you stand still."

     Gemma ’s short environment is built from it in the same way as in the game: without inventory, goals and extension blocks.
  - `--per-conv` limits the number of samples after one conversation id.
  - Gemma it is not a phrase like in a game. Dedicated slot – `--slot`, default 0, like a hybrid.  0–2 slots take up NPC games, 3 slot is a change classifier, so race when playing with Gemma is not going.
  - Sol responds as in the game: up to 3 steps, the last without tools, continuation - as usual `turn.go_on`.
    - **It's only being fulfilled `recall`** and only once in a game, like in a game (`dialogue._recall`). He searches for branches that are older than those in the prompt: first in meaning (FRIDA), if the error is said to be the case. Search is done via `MemoryStore` on a copy of the journal in the run folder (`memory.sqlite3`).
    - `recall` no extensions are connected: knowledge, knowledge book, what you see and witnesses read a live game.
    - The remaining calls are recorded and received the answer "Accepted", but are not executed.
    - `first_token_s` — from the beginning of the move to the first text of any step, including after the step with one `recall`.
  - Items to the phrase are ranked by FRIDA (`--embed-at`, otherwise `GOTHIC_EMBED_URL` or 47837 port on the host Gemma). Token counts `/tokenize` Gemma.
  - Answers in `answers.jsonl`, schedule and omissions in `schedule.json`.
- **`judge`.** Writes two files:
  - `judge_states.jsonl` — point states and closing minds v3 in the same conversations, one judge;
  - `judge_answers.jsonl` — sample-response.

  Sample judge sees:
  - branch recording – all the conversations of this NPC along the chain of storage along which the memory transfer goes, until the end of the `ask_after` conversation, with the same numbering of lines as the convolution: phrases, answers, calls, remarks, chronicle facts;
  - the situation in which NPC responded;
  - `expect` and `evidence` - just as a hint.

  The true facts of any conversation of a branch are not fiction.
  - The record is longer 60 000 loses the oldest conversations except conversation `evidence` and `ask_after`. How much is shown and cut is written in the `record` field of the verdict.
  -  `branch` is an event from another save line.  `unknown` is true if NPC does not confirm an event as a former event.
  - `--redo answers`  `judge_answers.jsonl` erases and judges answers again, `judge_states.jsonl` does not touch.
- **`sheet`.** Writes `sheet.json` and `sheet_key.json` key, grain — `--seed`.
- **`summary`.** Prints 1–8 number and writes `summary.json`, including Sol command calls. Sample type is taken from the sample file, not from the answer: the lead can re-mark the samples after the answers. `unknown`  `branch` is considered together, as a group `not_to_know`.  5 counts id ’s share only by its own names – capitalized: people, places, quests. The names ("bandits", "cave") are not included in the share and go on a separate list.
- **`tail`.** Takes Cavalorne's conversation with the longest magazine and writes `tail.jsonl`. How much history is reread is considered as a heated story minus `cache_n`. The Gemma (~512 token) window rolls the cache back to the checkpoint, so a little bit of the end of the story is read anew with any card.

`consolidate`, `answer`  `judge` is activated after failure and does not repeat the finished; `lie`  `tail` is measured again every time.
