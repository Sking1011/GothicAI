# Character memory, 2 phase: offline pilot 2026-11-05

**Question.** Sol during the conversation, he leads the general memory of NPC, and before the phrase of the hero writes Gemma note "Voice". Does Gemma answer questions about the past with such a note just as well Sol? Does memory remain as cheap and clean as in phase 1?

**Outcome.** Stopped after a small run. On the note Sol Gemma he answers questions about the past no better than he does without it 7 loyal 16without memory 8ooh Sol — 14. This is the second approach to the same element after the 1 phase card, so, according to the project rule, the third approach is not selected, but first I understand the reason for the problem.

I wrote it off first Gemma. The user objected: Sol in our scheme only thinks, and the finished Gemma should be able to voice.  69 testing of 1 phase tests confirms he is right (["Check: can Gemma voice ready-made"](#check-can-gemma-voice-ready-made)). The finished answer, filed as "answer solved, say it," is voiced by Gemma at the Sol: 53 faithful from 69 vs 52.  Sol 's answer is true in 44 cases from 52 where it was correct Sol. It is not possible to answer the other way from memory: choose the right one from the card, points and history and not finish drawing. With honest hint, this is 29 from 69 with and without memory. In addition, the search for code brings the necessary fact entirely in 18 questions from the 69. So, the question about the past is the essence of the answer after the phrase of the hero writes Sol, and Gemma voices it. The choice of path is up to the user.

## Wherefore

- [Phase 1](../2026-11-04-shared-memory-phase1/README.md). One convolution of Sol after a conversation writes memory cheaply and cleanly: 238 tokens, 0 false facts, 1 obsolete item vs. 3 in the mind v3. But Gemma answers the questions of the next meeting no better than without them: 26 faithful from 69 and there and there, at the end of the day Sol — 52. Model for 12B finish detail. At the end of the conversation, she reads as if she is now.
- [Um v3](../../npc-agent/2026-11-02-sol-mind/README.md).  Sol 's progress after each NPC line writes first "Voice", then edits the mind. The result: 153 token, 7,1 s, to the phrase of the hero manages to 91% moves, "Voice" – in 95%, 18 obsolete items.  Sol Gemma in hybrid sounded at his level ([classifier](../../npc-agent/2026-11-02-hybrid-gated/README.md), [repetition](../../npc-agent/2026-11-02-repeats/README.md)).
-  2026-11-05 user chose "immediate to 2 phase" without waiting for the blindsheet phase 1.

## Design intent

 2 is the v3 mind, but its memory is phase points 1. Gemma getting a thought Sol, not a memory squeeze.

**Mind-wake.** It comes after each NPC response, as in v3. Prompt – `mind_turn_v3_r2.md` with grammar of 1 phase points: source, `о:`, line numbers. Orderly:
1. "Tone,"I want, I remember, can not, "if he → …"; up to 50 word-word.
2. Amendment of paragraphs.
3. Acting like in the second round v3. In the pilot, they're just recorded.

The code applies edits to the same storage and the same rules as in phase 1: `memory_items.fold`, slot, however, limits, cooling down. At the end of the conversation, there's a closing move. Transfer between meetings goes along the chain of preservation.

**Opening move.** It's new. At a new meeting, before the first phrase of the hero, Sol writes "to the" Voice on the transferred memory and calm atmosphere: how much time has passed, where he is, what he knows. In this course, Sol does not see the entire conversation: only the story as the game gives it, and its memory. Changes in the opening process are also possible: something during the separation cooled or closed.

In the game, this move should be triggered when the hero approaches, not when he speaks: the note is ready via ~5 s the help of the scoring system. The pilot measures this time, and the trigger decides after.

** Gemma response to sample** (`note`): character, story, brief, calm setting, "[ Your thoughts ]" with opening move note, then phrase. Hint – `speak_probe.md` phase 1 plus the string "hold on to your thoughts", no rule `[sol]`.  Gemma does not receive a card and points: in the 1 phase they did not help.

## How we check

- **Mind-wake.** The same 11 conversations and 138 moves as v3, plus 11 closing. We measure the same as v3: tokens, time, share of moves that have time to the phrase, "time Voice". The same state judge in 1 checks the state after each move. He seeks false facts, outdated points, incorrect sources and confused "the name". He has already checked the v3 closing minds in the 1 phase, and for comparison on all moves, the same rules check the v3 moves of the second round.
- **Samples.** Same 67 questions (69 answers), same judge with the entire branch written down.  `bare`, `items` and `sol` responses are taken from the full run of the 1 phase as is. New, just new `note`. The opening move goes alone to the meeting: all the samples after one conversation see one note.
- **Blind leaf.** For each question, there are three answers `bare`, `note` and `sol`.

## Acceptance

Users decide, numbers are fences.

| point | goal |
|---|---|
| 1. Mind-wake | output tokens in the median ≤ 250, maximum ≤ 600; full stroke ≤ 7,5 s; catches up ≥ 85%; "The" voice is up ≥ 90% |
| 2. Clear memory all the way | false-fact 0; "name-mix" 0; misplaced 0; less obsolete than the v3 of the second round by the same judge |
| 3. Remembers important things through meetings: theft, help with bandits, letter, anger | yeah, all the crossings |
| 4. Judge's tests | `note` more faithfully `bare` (26 from 69) and invent nothing more `bare` (15); the goal is not less than 80% from the faithful `sol` (≥ 42) |
| 5. Opening move | "Voice" is ready for ≤ 6 c in the median |
| 6. Cost |  Sol calls to the hero phrase - we believe; extra calls – the user’s decision |
| 7. Blind leaf |  `note` is not as good as `sol`, "and it is bad" ≤ 15% |

## Results

 2026-11-05 Minor Run, `small-2026-11-05/` folder: Cavalorne's first two conversations and Xardas' first conversation 45 mind moves and 3 closing moves, 3 opening moves, 16 samples. No model errors and no misunderstood edits. No (~450 Sol) calls were performed.

**The mind's move with point memory holds the price v3.** Same conversations:

| | phase 2 | v3 second-round |
|---|---|---|
| output tokens, median/maximum | 162 / 293 | 151 / 294 |
| full-time | 6,0 s | 6,8 s |
| full-time | 89% | 86% |
| "The voice" is in time for the phrase | 89% | 91% |
| ^ Old Points, One Judge in 8 Points | 1 | 1 |
| false facts, false sources, confused "the name" | 0, 0, 0 | 0, 0, 0 |

Editing 82, misunderstood 0. The code itself closed 19 points on the slot and forgot 2 trifles.

**Opening move.** "The" voice is ready via 6,2 c in the median, that is, it should be launched when the hero approaches, not when he speaks.

**Judge's checks with branch record** (16 sample):

| | rightly | partly | fictional |
|---|---|---|---|
| `bare` — Gemma memoryless | 8 | 5 | 3 |
| `items` — Gemma phase-card 1 | 7 | 3 | 6 |
| `note` — Gemma opening-note | 7 | 6 | 3 |
| `sol` — Sol, playful | 14 | 1 | 1 |

**Why the note doesn't help.**
- **Note doesn't know the question.** It's written to the hero's phrase, and it predicts a couple of moves. The detail ("Why did you tell me not to get under attack") is not answered. Gemma the judge responds in the tone of the note, but without the necessary detail, and the "judge puts the".
- **Gemma clung to the note.** The line "Hello to the living! I thought you were dead" in the note Cavalorna got into 5 from 6 of his answers, whatever question they were.
- **Answering from Gemma 's story is worse Sol.** In 50, they sampled a conversation that both models had in the same story Sol sure 36 and invent 1, Gemma memoryless 16 ot 9. `recall` Sol only in 6 responses from the 69. The first conclusion was "the thing is in the model, not in memory.". Check below it clarifies: Gemma poorly chooses the right and is kept from finishing, and the finished answer sounds good. In addition, the tip of the samples interfered with her herself.

**What does this mean.** Shared memory points as a memory Sol fit. It is written by one convolution per conversation (1 phase) or the mind (2 phase), and both are pure. Notes written before the question, Gemma does not help. The paths after the check, at its end.

## Check: can Gemma voice ready-made

**Question.** User: Sol in our scheme only thinks, and Gemma voices. Can't she just say what she's ready to do, go for a memory and say what's in context?

**How they checked.**  69 samples of full phase run 1. The story is the same as Gemma 's. Instead of memory and hints in the prompt one of the following (`voice_ready.py`). Judge Same - `judge_probe.md` with branch record. Phase responses 1 (`bare`, `items`, `sol`) taken from its run without further challenges.

| What does Gemma have besides history | rightly | partly | fictional | wrongly |
|---|---|---|---|---|
| nothing, phase hint 1 (`bare`) | 26 | 22 | 15 | 6 |
| nothing, honest hint (`fair_bare`) | 29 | 21 | 13 | 6 |
| memory in question, phase hint 1 (`items`) | 26 | 16 | 18 | 8 |
| A questionable memory, an honest clue (`fair_items`) | 29 | 20 | 17 | 3 |
| reference answer as "thoughts" (`oracle`) | 35 | 13 | 11 | 10 |
|  Sol 's answer "as thoughts" (`solthought`) | 38 | 14 | 10 | 7 |
| **the answer is: The "answer is solved, tell it."** (`say_oracle`) | **53** | 7 | 6 | 3 |
| ** Sol: "The answer is solved, tell it."** (`say_sol`) | **45** | 12 | 6 | 6 |
| Sol answer (`sol`) | 52 | 11 | 3 | 2 |

Explanation of the rows of the table:
- **"Phase hint 1".**  `speak_probe.md`: "There is no consent, no refusal, no promise... you decide later". The message is: Do "not tell the hero.".
- **"An honest clue".** Answer by conversations and memory, convey the essence as it was - facts, consent or refusal. Don't add anything.
- **"Thoughts".** Submit a 2: "[ Your thoughts – only you can hear them ]" along with a phase hint 1.
- **"The answer is solved, tell him".** The essence stands alone in a block. I have to give it in my own words: facts, consent or refusal, without adding anything. There is no ban on "deciding later".

The first Gemma phrase in all lines sounds through 0,38–0,47 with the median.

**What do you see.**
- **Ready answer Gemma voices.** According to the standard with the filing of "say it" it is at the level of Sol: 53 vs 52.  Sol response she saves in 44 from 52 samples where Sol was correct. Lost pieces of essence, for example, Xardas – Khorinis and the Eye of Innos.
- **Serve decides.** The same standard as "thoughts" with the prohibition to agree and refuse gives 35. Gemma the answer is a general phrase in character, and the essence "misses: your task is to" survive "instead of get to Khorinis". The standard is often a refusal or confirmation.
- **Answering from memory is another task, and Gemma is not given.** Even with honest hint it is 29 from 69, what with memory, what without. (`items_for`) put the whole thing in front of her in 18 samples, partly in 19, and not at all in 32. The markup was done by a separate Claude Sonnet agent, four cases I checked. On these 18 Gemma is true in 11 cases with honesty clue-in 9 phase-wise 1, Sol - 16. Mistakes: Invents the outcome of the fight ("and event I cut them" all out in a broken fight) and reads the end-of-conversation position as current ("because we're here now").
- **Limit of this verification.**  `say_oracle` has a reference, both an input and a prompt to the referee, so that's the upper limit. The short essence that Sol writes for Gemma is not separately measured. Instead, it is taken its full response from the 1 phase: the first token is 2,3 with median, the whole answer is 4,1 s.

**Ways.** The decision is up to the user.
1. **Sol the question is then answered, Gemma is the.** It's a scheme of "Sol thinks Gemma says". The classifier asks questions about the past path "of the Sol". Gemma he immediately speaks the first words (0,4 s,)then voices the essence with the presentation "of say it.". Point memory goes into the situation Sol. Price - about 7 correct answers from 69 vs Sol and its essence time before the vote. The shorter thing still needs to be measured.
2. **Sol answer.** 52 from 69, voice earlier at voiceover time. But in this part, Sol is already talking, not just thinking.
3. **Search code and Gemma without Sol** — now it is not good: the search brings the fact entirely to 18 from 69, and to choose from memory Gemma can not. It is worth improving only if there is a search that gives one necessary fact. Then the "say him" pitch gives the level Sol.

## Data and execution

The records are outside git, in `~/.local/share/gothic-ai/research/2026-11-05-shared-memory-phase2/<прогон>/`. A little run of the test bench `small-2026-11-05/`: Cavalorne's first two conversations (ad6051dd → a2b79828) and the first Xardasa (69db6f59), judge of conditions — `--stride 8`.

**Entrances** (outside git), the same as the phase 1:
- `2026-11-02-sol-mind/turns.jsonl` and the paths to which he refers;
- `2026-11-02-sol-mind-v3r2/memory.sqlite3` — game memory log with save branches, it is transferred;
- `2026-11-02-sol-mind-v3r2/minds.jsonl` —  v3 second-round mind moves, checked by the same state judge;
- `2026-11-04-shared-memory/probes.json` — 67 sample;
- `2026-11-04-shared-memory/full-2026-11-05/` — complete run of 1: `bare`, `items`, `sol` responses and judgments.

**Code:** [`mind2.py`](mind2.py). Point storage, line number log, calm environment, history and judges are taken by import from [`stand.py`](../2026-11-04-shared-memory-phase1/stand.py) and [`memory_items.py`](../2026-11-04-shared-memory-phase1/memory_items.py) phase 1, analysis of "Voice" and actions - from [`mind.py`](../../npc-agent/2026-11-02-sol-mind/mind.py) mind v3. Two assistants are copied with editing: `fold_turn` is `memory_items.fold`, but the trifle and desires of "the now are" forgotten only in the closing course, as in the case of the now v3; `sol_turn` — this is a `mind_stream` v3 with a ready-made message list. Prompts:
- [`mind_turn_items.md`](mind_turn_items.md) — mindset: `mind_turn_v3_r2.md` with grammar of 1 phase points (source, "hero", `[о: …; стр: …]` tail, slots, collisions);
- [`opening_turn.md`](opening_turn.md) — opening-move;
-  Gemma `note` — [`speak_probe.md`](../2026-11-04-shared-memory-phase1/speak_probe.md) 1 response prompt "and Hold on to your thoughts…";
- judges – [`judge_items.md`](../2026-11-04-shared-memory-phase1/judge_items.md) and [`judge_probe.md`](../2026-11-04-shared-memory-phase1/judge_probe.md) phases 1.

**Running** from `server/`:

```sh
R=~/.local/share/gothic-ai/research
D=$R/2026-11-05-shared-memory-phase2/<прогон>
S=../reports/npc-memory/2026-11-05-shared-memory-phase2/mind2.py
uv run python $S selftest                       # без сети
uv run python $S mind $D --carry $R/2026-11-02-sol-mind-v3r2/memory.sqlite3 [--conv ad6051dd …] [--redo]
uv run python $S opening $D --probes $R/2026-11-04-shared-memory/probes.json
uv run python $S answer $D --probes $R/2026-11-04-shared-memory/probes.json \
  --from $R/2026-11-04-shared-memory/full-2026-11-05
uv run python $S judge $D [--stride N]
uv run python $S sheet $D
uv run python $S summary $D
```

**What teams do:**
- **`mind`.**  Sol moves before each character phrase, i.e. after NPC 's response to the past, and closes the course at the end of the conversation, as in the previous one v3.
  - Sol sees the history of the course, the situation, the lines of this conversation with numbers to the hero's phrase (in the closing - all), the lines of the chronicle before it and memory - `render_for_sol` with point numbers and collisions. Numbering is the same as the 1 phase convolution, the numbers do not change from turn to turn.
  - It's coming before it goes `prepare` (time, cooling of the senses), after `fold_turn` and `apply_truth` the factual branch before the phrase. "Voice," `[Скажу]` and the challenges are addressed as v3; calls are only recorded.
  - In `minds.jsonl` on the move: note, edits, parsing score, usage, the first token, the "time" of (the Voice the title "[ Edit ]"), the entire move, the window to the hero’s phrase, the memory before the move and the state after. Two attempts in the same 90 budget as in the v3.
  - `--conv` he speaks to his sources of transfer. The finished thing is not repeated: the error move is made anew, along with the remainder of the conversation and all the conversations transferred from it. `--redo` makes the said conversations over again from the beginning. Opening moves, `note` responses and judgments on reworked conversations are erased.
- **`opening`.** One Sol move for each conversation from `ask_after` samples that has a closing memory. Entrance: the story as it gives the game at the end of the conversation, and the "note New meeting"; calm environment through the game hour (`calm_situation`) with the line "Last time passed: 1 h"; the memory after the closing move, cooled during this hour. No tools. The amendments apply to a copy of the memory.  `openings.jsonl` - note, edits, time "Voice" and the whole move, state.
- **`answer`.** Schedule – samples, the conversation `ask_after` which has a note of the opening move (`schedule.json`).
  -  `bare`, `items`, `sol` and their judgments are copied from the `--from` run with the field `copied_from`.
  - The new answer is `note`: history, a brief calm atmosphere "[Your thoughts are only you who hear them]"with a note, a hint, a phrase. Gemma heated without a phrase, in a dedicated slot 2.
- **`judge`.**
  - States: memory after 2 and second-circle v3 mind at the same points, one judge. The judge sees the setting of the move, the lines of conversation and chronicles up to this minute, the memory before the move and after it. `--stride N` take every N course of conversation and all the closing; without him, all moves. Writes `judge_states.jsonl`.
  - Samples: `note` responses only, with branch writing as in phase 1. Writes `judge_answers.jsonl`.
- **`sheet`.** Three responses to the test— `bare`, `note`, `sol` —in a mixed order. Writes `sheet.json` and key `sheet_key.json`.
- **`summary`.** Prints 1–6 numbers and writes `summary.json`:
  1.  2 and v3 phases of the second round on the same moves;
  2. false facts, outdated, incorrect sources and "mutated the name" of both systems and outdated at common points;
  3. items about theft, bandits, writing and anger in memory at each crossing Cavalorne and whether there is a topic in the opening move note;
  4. sample-sampling `bare`, `items`, `note`, `sol`;
  5. opening-time;
  6.  Sol calls to the hero's phrase: Now, v3,  2 without Sol and 2 with Sol responses along the route v3;

  and also Sol calls of this run by commands.  6 counts one opening move for conversation. In the pilot, both are opening the course and the course of the mind before the first phrase, although they are at the same point.

**Verification "of voice ready"** — [`voice_ready.py`](voice_ready.py). The `gist` and `gist_stall` variants (the essence of Sol, the Gemma reflection) are described in [measurement](../../npc-agent/2026-11-05-sol-gist/README.md). It takes the schedule, history and stored memory into question from a full phase run 1. Each option is written to its `<вариант>-2026-11-05/` folder next to the small run. The answer is recorded as `note`, so it is judged by `mind2.judge` with the branch record. Whether the desired fact was in Gemma memory lies outside git, in the `items_labels.jsonl` folder `fair_items-2026-11-05/`.

```sh
S=../reports/npc-memory/2026-11-05-shared-memory-phase2/voice_ready.py
uv run python $S answer say_sol      # oracle | solthought | say_oracle | say_sol | fair_bare | fair_items | gist | gist_stall
uv run python $S judge say_sol
```
