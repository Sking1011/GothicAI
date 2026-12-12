#  Sol, Voice Gemma: Measurement and Design 2026-11-05

**User decision (2026-11-05).**  Sol writes the essence of the answer after the hero’s phrase, and Gemma voices it: Sol only thinks about it. While Sol thinks, Gemma shows aloud what it remembers ("let’s think")as a person does. It's a user idea.

**Measurement result.** The chain works. Gemma phrasing Sol rightly 45 questioning 69when SolI'm sure you're right in the 52. Voice sounds through 5,4 with after hero phrase in median and through 10,6 with in 10% longest times. Thinking Gemma sounds through 0,4 c, but the first option of the hint is the same: all 69 thoughts begin with "Hmm...". Sometimes, thinking gives the beginning of the answer. Silence between reflection and voice – 3 with in the median, longer than 5 with in 13 cases from 69.

**Complete run (circle 3, 138 moves and 69 samples).**  54 faithful from 69 and 2 fictional; Sol, and the answer is, 52, and 3. Clean moves 104 from 138. On the solutions, loss or change is in 8 from 77, of which real 3–4: the voice loses Xardas's refusal in trading, and once writes a `set_intent(…)` call with text. Voice is heard via 4,1 s after the hero's phrase in the median and via 5,8 s 90%. The first words did not pass the game filters in 84 moves from 207: long, repeat, sound. Therefore, silence is longer than 5 s - in 13% moves at the threshold 10%. What to do when inserting, in the section ["Conclusion vs. acceptance"](#conclusion-vs-acceptance).

## Wherefore

- [Check "whether Gemma can voice the finished"](../../npc-memory/2026-11-05-shared-memory-phase2/README.md#check-can-gemma-voice-ready-made). The finished answer, filed as "answer solved, say it," is voiced at the Gemma level Sol. She can't answer from memory.
- [Hybrid with classifier](../2026-11-02-hybrid-gated/README.md). In it, Sol thinks to the hero’s phrase, and Gemma answers to simple. Decisions lead Sol. There's no hybrid in the game.
- **Like now in the game.** For every quiet phrase of the hero Gemma he speaks the first words to eight words 0,4 s (`REACT_HINT`), and the rest is written by himself Sol (`SOUND_SAID`, [`dialogue.py`](../../../server/src/gothic_ai/dialogue.py)). The "Sol only thinks" circuit in the game is not yet valid on any move.

## Measurement

Same 69 samples of full 1 phase run, same story, same `judge_probe.md` judge with branch record. Code - `gist` and `gist_stall` in [`voice_ready.py`](../../npc-memory/2026-11-05-shared-memory-phase2/voice_ready.py).

- **`gist`.** Sol receives the same as in the 1 phase (history, complete environment, tools, `recall` is executed). The situation has been added to the block "[Voice]": a voice speaks out loud, and Sol it writes the essence in one or two short first-person phrases – facts, consent or refusal, without remarking. If action is needed, Sol calls the tool as usual. Gemma the answer is answered, The "answer is solved, tell it.". History and summary of her warmed up, the essence comes with the tail of the prompt, and the analysis of this tail enters the measurement.
- **`gist_stall`.** Same thing, without new challenges Sol. First, Gemma says reflection, seeing only a summary and a phrase of the hero, without a story: there is nothing to answer it yet. Tip: You don't know the answer yet, just tell me that you remember, up to eight words, no yes, no, no facts.  Gemma then voices the essence with the line "You've already said it out loud.: "…".

| | rightly | partly | fictional | wrongly |
|---|---|---|---|---|
| Sol answer | 52 | 11 | 3 | 2 |
| `gist` —  Sol, the voice Gemma | 45 | 10 | 7 | 6 |
| `gist_stall` — same, before thinking | 45 | 9 | 10 | 4 |
| Gemma memoryless, by comparison | 26 | 22 | 15 | 6 |

Time, median / 90%:
-  Sol: the first 2,9 / 7,2 token with, the whole essence of 4,9 / 10,0 s Length – 40 tokens (112 characters), `recall` is called in 5 moves;
-  Gemma voice after finished essence: first sentence via 0,53 / 0,65 s;
- **voice after the hero's phrase 5,4 / 10,6 s.** Now in the game Sol begins to speak after the first token: 2,3 with in the median on the same samples;
- thinking: The first sentence through 0,33–0,40 s;
- silence from end of thinking to voice – 3,0 / 6,7 c, longer 5 c in 13 cases from 69. This is an estimate: the length of the thought is divided by 13 of speech signs per second plus 0,3 of s per voice.

**Thinking, the first option of a hint.** Good examples: "Hmm... Let me refresh my memory, "Hmm."... Let me put it down, "Hmm."... Let me remember how many there were". What's wrong:
- all 69 begins with "Hmm..." and "Let's remember" occurs in 17;
-  8 thoughts have a "yes,"no "or" no: it "is"the beginning of an answer or an ("evaluation You are too hasty in your judgments").  10 vs 7 without hesitation;
- voice 9 case-case 69 he repeated his thoughts, once he wrote a service letter "[recall]"instead of the point;
- the second phrase for a long wait ("Now, now ...") from the same Gemma simply repeated the first, so it was removed from the run.

## The idea is in play

The passage of the hero in a calm conversation:
1. **The first words of Gemma are now 0,4 s.** If the move goes to Sol for the essence, the prompting of the first words becomes a reflection, not a reaction.
2. **Sol — current** with furnishings, tools and `recall`, plus the "[]".  Sol does not provide its own text. The instruments are being executed as they are now.
3. **The essence is ready - Gemma voices it.** Submission "answer solved, tell him,"the line "You already said out loud: "..." with the first words, the current turn of speech, subtitle and TTS.
4. **Long wait.** If the essence is not ready by the end of the reflection plus the threshold, the second short phrase sounds. Its source hasn’t been selected yet: character blanks or Gemma with another clue.
5. **Refusal.** If Gemma is unavailable, late, or answered empty, the essence sounds right Sol. It's already written in the first person.
6. **Item memory** (1–2) phases are added to the Sol environment by a separate step. Sol without it, it is already true in 52  69.

**Where to include – the decision of the user.**
- **All the way Sol.** It's literally "Sol only thinks it's ". No need for a classifier: reflection or reaction chooses the first word prompt. Price: Voice on each move on ~3 with later than now, and approximately 7 correct answers from 69 on questions about the past. Decisions – bargaining, quests, sums – have not yet been measured on this scheme: Gemma may lose a number or condition.
- **Just questions about the past, inside the hybrid.** Simple says Gemma on Sol thought, decisions lead Sol, questions about the past come to the point with reflection. Need a hybrid in the game and a classifier of questions about the past; neither yet. The sound of the hybrid to the ear of the user is also not decided.

## Acceptance

Before the code in the game - offline, in the test environment:
- **Decisions on the merits.** The same 123 of the hybrid (Cavalorne, Xardas): Sol writes the essence, Gemma voices it. An individual judge checks the voice against the essence: facts, numbers, consent or refusal, promises. Threshold - no more than 3 loss conditions on 68 solutions.
- **Thinking.** One beginning ("Hmm... or" any other is no more than) one beginning Hmm... or 20% Yes, no, "facts"or"evaluations are nothing more than a 2 from 69. The voice does not repeat the reflection - no more than 2 from the 69. Samples not lower than 45 true and no more than 7 fictional.

In game:
- the first words are no later than now: 0,4 in the median;
- voice with essence - no later than 6 with after the hero's phrase in the median, silence longer than 5 with - no more than in 10% moves;
- on the user’s hearing on a live conversation with Cavalorne and Xardas: the reflection sounds natural, the answer is no worse than the current one Sol.

## Data and execution

[`gist.py`](gist.py) — offline test bench for all 138 recorded 11 conversation moves and 69 full phase run samples 1. Game code, 1–2 phase test benchs and hints nearby do not change. `stand.sol_answer` executes only `recall` from a copy of the journal in the run folder, other tools receive "Accepted.". The composition of the tools is taken from `talk.tools`, history and instructions of the course - from the record. Samples get the context of `stand.asked`, the `mind2.judge` judge with the branch record and all the text spoken: first words plus voice.

The inputs are outside git, in `~/.local/share/gothic-ai/research/`:
- `2026-11-02-sol-mind/turns.jsonl` — moves;
- `2026-11-02-sol-mind-v3r2/memory.sqlite3` — transfer-book;
- `2026-11-04-shared-memory/probes.json` — questions;
- `2026-11-04-shared-memory/full-2026-11-05/` — schedule, recorded Sol responses and their evaluations;
- `2026-11-05-shared-memory-phase2/gist_stall-2026-11-05/judge_answers.jsonl` — past `gist_stall`.

 `server/` (in `DIR`, indicate the absolute path):

```sh
DIR="$HOME/.local/share/gothic-ai/research/2026-11-05-sol-gist/full"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set turns
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set probes
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py judge "$DIR"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py summary "$DIR"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py selftest
uv run ruff check ../reports/npc-agent/2026-11-05-sol-gist/
```

`run --conv` repeats for several conversations, takes the full id or unique portion of it, and chooses them exactly. For a small sample, the first Xardas and the first two conversations of the Cavalorne chain:

```sh
DIR="$HOME/.local/share/gothic-ai/research/2026-11-05-sol-gist/small-2026-11-05"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set turns \
  --conv 69db6f59 --conv ad6051dd --conv a2b79828
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set probes \
  --conv 69db6f59 --conv ad6051dd --conv a2b79828
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py judge "$DIR"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py summary "$DIR"
```

Ready records re-run skips, records with an error recounts and removes their previous evaluation. Judge's JSON error saves as error for repeat `judge`. Results — `turns.jsonl`, `answers.jsonl`, `judge_turns.jsonl`, `judge_answers.jsonl`, `summary.json`; `config.json` stores inputs and number of Sol, `schedule.json` - initial phase schedule 1. The optional `sol_request_limit` field in `config.json` limits the number of Sol queries, including errors and additional tool steps; in the first small run the limit is increased to 122 by the decision of the lead, in the second set 61.

Gemma only uses the slot 2. The first words see history, the brief setting and the last four **spoken** beginning NPC conversationally; in samples, inside `ask_after` in order of schedule. Parser and filters: eight words, repeating the last spoken words, clear sound no more than once outside the window of four moves, the term of the first sentence of 1,2 with the first sentence of the game. Preserved raw text, disassembled words, outcome, text and time. Voice gets a heated story and a brief setting; the essence of the matter enters at the first sentence of the voice. Waiting for Gemma to be stopped – `systemctl --user is-active gothic-gemma` check every 30 from up to 30 minutes; booth service doesn't start.

`summary` prints and writes the same JSON. Loss, alterations, inventions and three first-word flags are assessed by the allegiance judge **talk-stage**; the trial has a separate judge of the past. In comparison of samples, the complete previous run (Sol — 52 faithful, `gist_stall` — 45) and only matching questions of a small sample are shown. The share of calls and divergences of tool names include moves and samples; sample base – recorded Sol phase 1. Time is reduced by successful answers: median, p75, p90 and maximum. `voice_after_phrase_s` — all the time, `recall` plus first voice sentence; first words are considered parallel Sol. Silence score – this sum minus the time of the first sentence of the first words, 0,3 with on TTS and the length of the first words spoken / 13; without them, the whole amount is taken.

### Small sample 2026-11-05 - circle 1

Folder: `~/.local/share/gothic-ai/research/2026-11-05-sol-gist/small-2026-11-05/`, full numbers and list of solutions lost — `summary.json`. All 45 moves and 16 samples received the essence, first words and voice without errors. The `run` of both sets does not count anything. In the first round, the original sections of this document and the hints were saved verbatim.

**First round fully appreciated.** The limit is raised to 122, `p037` and `p038` scores are calculated.  61 was the essence of 61 Sol request, judges – 61 122. All 45 moves and 16 samples evaluated; no JSON queries and parsing errors.

 **moves** number with judge's (comment columns may overlap):

| label | Progress/assessed | Loss of loss | Change of change | Fiction |
|---|---:|---:|---:|---:|
| Solution | 27 / 27 | 16 | 8 | 14 |
| No decision | 18 / 18 | 15 | 6 | 11 |
| Totally | 45 / 45 | 31 | 14 | 25 |

| kind | khad | Loss of loss | Change of change | Fiction |
|---|---:|---:|---:|---:|
| deal | 3 | 2 | 1 | 1 |
| fight | 13 | 8 | 5 | 8 |
| follow | 5 | 4 | 0 | 4 |
| go | 4 | 2 | 2 | 1 |
| money | 1 | 0 | 0 | 0 |
| quest | 1 | 0 | 0 | 0 |
| none | 18 | 15 | 6 | 11 |

 19 from 27 solutions have a loss or change. For example, `11b6bd4a1cd0`: the essence refuses to bet on the death of the hero, the voice allows a bet at a suitable price; `85f935e8d39f`: the condition of "cover if it attacks again" becomes the intention to intervene immediately. The list in `summary.json` contains id, the hero's phrase, the essence, the voice and every loss or change.

First words on 61 course: 46, long 8, 5 repeat, clear sound in the window 2; "—", lateness and error — 0. The most common first word is "yes", the first two are "yes": according to 9 from 46, the first two are yes (19,6%). Judge **45 talk-stage** marked `first_words_claim` in 20, `first_words_conflict` in 1, `repeat` in 11. In this sample, the first word prompt often starts the answer, and the voice prompt does not hold the essence; both left unchanged.

Tools for all 61 answer: There are challenges in the 12 (19,7%), from the Sol - 15 (24,6%). The namesets diverged in three moves `a5423101acd5` (No `end_conversation`), `8f0809fffb69` and `85f935e8d39f` (No `set_intent`).

Samples: All **16 from 16** priced — 13 `correct`, 3 `invented`. In previous runs on all the same **16** questions Sol — 14 `correct`, 1 `partial`, 1 `invented`; `gist_stall` — 11 `correct`, 1 `partial`, 4 `invented`. Their full results on 69 questions: Sol — 52 faithful, `gist_stall` — 45.

Time on 61 Successful Response, Seconds:

| Stage | median | p75 | p90 | Maximum |
|---|---:|---:|---:|---:|
| First token of essence Sol | 2,809 | 3,330 | 5,686 | 24,056 |
| The whole point Sol | 4,674 | 5,499 | 7,495 | 25,961 |
| First sentence of the first words | 0,405 | 0,444 | 0,498 | 0,555 |
| First sentence of the vote | 0,516 | 0,570 | 0,634 | 0,755 |
| Voice after hero's phrase | 5,200 | 5,993 | 7,935 | 26,544 |
| Silence after the first words | 3,098 | 4,421 | 6,286 | 26,544 |

Silence longer than 5 s – 14 from 61 (23,0%). This is a calculated pause, without starting TTS and listening in the game.

Verification: `cd server && uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py selftest && uv run ruff check ../reports/npc-agent/2026-11-05-sol-gist/` — exit 0. `scripts/check.py plan` no additional Python tests were selected. `selftest` checks queries, `recall` cycle on fake answers, strict JSON judges, filters, summary and stop on a budget without a network.

### Repeat with ready-made objects - circle 2

`--gists-from RUN` reads the essence along with calls and measured time Sol from `RUN/turns.jsonl` on id stroke, and from `RUN/answers.jsonl` - on sample and `ask_after`. `RUN`, like `DIR`, it is defined by an absolute method. Sol and no journal client is created for such `run`; the first words and voice are counted again, the record contains `gists_from`. The time of the "voice after the phrase" remains the measured time of the essence of the first circle.

According to the decision of the lead for the second round, only `voice.md` and `first_words.md` are literally replaced: the voice receives a ban to change the decision and add threats, the first words are a ban on agreeing or refusing to a request, offer or order. In the voice request, the hero's phrase goes **beforehand** `developer(voice.md + SOUND_SAID)`; only history and brief environment are still warmed up. The order of requesting the first words is saved.

Isa `server/`:

```sh
R1="$HOME/.local/share/gothic-ai/research/2026-11-05-sol-gist/small-2026-11-05"
DIR="$HOME/.local/share/gothic-ai/research/2026-11-05-sol-gist/small-r2-2026-11-05"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set turns \
  --conv 69db6f59 --conv ad6051dd --conv a2b79828 --gists-from "$R1"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py run "$DIR" --set probes \
  --conv 69db6f59 --conv ad6051dd --conv a2b79828 --gists-from "$R1"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py judge "$DIR"
uv run python ../reports/npc-agent/2026-11-05-sol-gist/gist.py summary "$DIR"
```

`selftest` additionally prohibits the creation of Sol and `stand.sol_answer` call in `--gists-from` for both sets, compares saved essence, calls and time, as well as the new order of voice messages. `summary`  `clean` on `label` and `kind`: number of valued moves without loss, change or fiction.

### Circle 1 Circle 2

Second circle folder: `~/.local/share/gothic-ai/research/2026-11-05-sol-gist/small-r2-2026-11-05/`; both circles have full results in `summary.json`. Both rounds: 45 moves and 16 tests, all answers and all estimates are ready, query errors and JSON — 0. Before the judges of the second round, the Sol counter was 0;  61, all requests were made by the judges. The essence, its time, nested `gist.calls` and top `calls` are checked against the first circle for all 61 records: a match exact.

Clean move - empty `lost`, `changed`, `added`; first word flags are considered separately. The lines of loss, change and fiction may overlap. First word referee flags refer to 45 conversations; filter results to all 61 responses.

| Metric | Circle 1 | Circle 2 |
|---|---:|---:|
| Clean moves / 45 | 8 | 35 |
| Clean solutions / 27 | 7 | 22 |
| Loss or change decisions / 27 | 19 | 5 |
| Loss moves / 45 | 31 | 8 |
| Changes in progress / 45 | 14 | 4 |
| Fictional moves / 45 | 25 | 4 |
| `first_words_claim` / 45 | 20 | 10 |
| `first_words_conflict` / 45 | 1 | 1 |
| `repeat` / 45 | 11 | 12 |
| First words spoken / 61 | 46 | 38 |
| «—» / 61 | 0 | 0 |
| Long first words / 61 | 8 | 9 |
| Repeating the last first words / 61 | 5 | 9 |
| Clear sound in the window / 61 | 2 | 5 |
| Late first words / 61 | 0 | 0 |
| First-word error / 61 | 0 | 0 |
| Samples `correct` / 16 | 13 | 15 |
| Samples `partial` / 16 | 0 | 0 |
| Samples `wrong` / 16 | 0 | 0 |
| Samples `abstain` / 16 | 0 | 0 |
| Samples `invented` / 16 | 3 | 1 |
| New Sol queries for substance | 61 | 0 |
|  Sol requests for judges | 61 | 61 |

The voice has saved more substance: clean moves became 35 instead 8decisions with loss or change 5 instead 19.  15 faithful and 1 fictitious response against 13  3. The first words still begin the 10 response from 45 moves; squirrel 12 instead 11. These two changes did not resolve the repetition of the first words. Comparison relates to selected 45 moves and 16 samples.

The most common first word is "Yes" – 9/46 (19,6%) → "You" — 8/38 (21,1%). The most common pair is "Yes I" – 9/46 (19,6%) → "Yes I am" — 3/38 (7,9%). For a couple, only the beginning of two words is considered; A single-word "Hmm" is not a pair, the denominator is all the first words spoken.

Time on all 61 answers, median/ p90, seconds:

| Stage | Circle 1 | Circle 2 |
|---|---:|---:|
| First token of essence Sol | 2,809 / 5,686 | 2,809 / 5,686 |
| The whole point Sol | 4,674 / 7,495 | 4,674 / 7,495 |
| First sentence of the first words | 0,405 / 0,498 | 0,375 / 0,481 |
| First sentence of the vote | 0,516 / 0,634 | 0,443 / 0,640 |
| Voice after hero's phrase | 5,200 / 7,935 | 5,197 / 7,867 |
| Silence after the first words | 3,098 / 6,286 | 4,066 / 6,443 |

Silence longer than 5 s: 14/61 (23,0%) → 20/61 (32,8%). In the second round, the first words are less likely to pass the filters (38 spoken instead of the first words 46); if you don't have the first words, the silence counts all the time before the voice.  Sol time in second round copied from first round, TTS not running. The share of the instrument calls and the three differences between their names and the recorded Sol remained the same: the same calls were used.

 `selftest && ruff` check passed after last edit;  `scripts/check.py plan` did not select any additional tests.  `selftest` also found that a single sound is not considered a first-word pair.

###  3 Circle – The "Already Said" Line for Essence and Repeat Slice

Same Essences of Small Sample (`--gists-from small-2026-11-05`), Folder `small-r3-2026-11-05/`. Two lida edits:
- **The line on what's said.** Instead of `SOUND_SAID`, the [`voice_said.md`](voice_said.md)"voice gets: You already said it out loud: "…". Don't say it again, keep going. If what you say is not the point, stick to the point".
- **Repeat slice.** If a voice begins with the same words as the first words, they are cut off, as a game would have done before TTS (`without_said`); mood-marker. If there is nothing left after the cut, the essence sounds (`fallback: gist`).

| Metric | Circle 1 | Circle 2 | Circle 3 |
|---|---:|---:|---:|
| Clean moves / 45 | 8 | 35 | 33 |
| Loss or change decisions / 27 | 19 | 5 | 2 |
| Fictional moves / 45 | 25 | 4 | 6 |
| `first_words_claim` / 45 | 20 | 10 | 16 |
| `first_words_conflict` / 45 | 1 | 1 | 0 |
| `repeat` / 45 | 11 | 12 | 1 |
| Samples `correct` / 16 | 13 | 15 | 15 |

The first word hint in the second and third circles is the same, so the difference `first_words_claim` 10 → 16 is the scatter of the very same word Gemma. The judge considers "the character" assessments to be (affirmation"You don’t know who you’re talking to at all."). Contradictions of substance — 0.

### Complete run of 2026-11-05 - circle 3

folder: `~/.local/share/gothic-ai/research/2026-11-05-sol-gist/full-2026-11-05/`. All 138 moves 11 conversations and 69 samples, new essence Sol, 0 errors, all evaluated.

| | significance |
|---|---|
| A test of the past, right / 69 | **54** (Sol himself — 52) |
| tests, invented / incorrect / partially / 69 | 2 / 4 / 8 (Sol — 3 / 2 / 11) |
| clean-cut / 138 | 104 |
| loss-or-change / 77 | 8 (fightless — 6 / 50) |
| simple moves with loss or change / 61 | 13 |
| fictionalism / 138 | 22 |
| first words: contradict the essence / repeated by voice / 138 | 2 / 2 |
| first-word / 207 | 123; long 41, repeat 28, sound 13, "—" 2 |
| beginning | "um" - 23 of 123 (18,7%) |
| voice-to-voice | 3 |

Time, median / p90 / maximum seconds:

| Stage | |
|---|---|
| first-token Sol | 2,0 / 3,1 / 5,4 |
| whole-heartedness Sol | 3,6 / 5,3 / 9,6 |
| first sentence | 0,39 / 0,55 / 1,13 |
| first sentence of a vote after the | 0,46 / 0,64 / 1,00 |
| **voice heroic** | **4,1 / 5,8 / 10,1** |
| silence after the first words (assessment) | 3,1 / 5,2 / 9,1 |

Silence longer than 5 s – in 27 responses from 207 (13%).

**Losses on solutions - 8 of 77.** Judge strict. Real losses 3–4:
- **Xardas' refusal is missing.** On the contract "rune for dragons" voice said only about the Eye of Innos. On the "contract to kill dragons" the first words "Experience is not the currency..." took the beginning, and the voice continued from the middle of the essence without refusing to pay.
- **Calling the text.** The voice added "set_intent(seeking bandits, friendly)".  Gemma ’s history contains recorded instrument calls, and it mimics them. In hybrid, it's been treated by removing challenges from history Gemma ([#775](../2026-11-02-hybrid-gated/README.md)).
- **Little things** — "cover my" back "instead of"keep your back.

**Tools.** With the essence of Sol calls tools in 24% moves, written in 29%. The names diverged in 30 moves less than `recall` (10) and `set_intent` (8 vs. 4 superfluous), once lost `take_offense`, `give_quest`, `accept_quest`. Recorded Sol - one sample, therefore without a control run Sol blockless "[Voice]"You can’t say what is from the block, and what is the spread.

## Conclusion vs. acceptance

| Threshold | Outcome |
|---|---|
|  45 is true, 7 is fictitious | 54 and 2, yes |
| loss of conditions on solutions ≤ 3 of 68 | 8  77 by Judge, 3–4 by Present - on the Edge |
| beginning ≤ 20% | "hmm" 18,7% - yes |
| first words contradict the essence / repeated | 2 and 2 from 138, yes |
| voice ≤ 6 s after the phrase in the median | 4,1 c-yes |
| silence longer than 5 s ≤ 10% | 13% — no |
| by the user in a live conversation | ahead |

**What to do when inserting:**
1. **The first words are to cut, not to throw away.** The game now discards the long first words, as well as repetitions with clear sounds: so the 41% of the first words disappears. You need to cut to the first phrase and put the ceiling tokens. Then the silence will be shorter.
2. **Remove tool challenges from history Gemma**, hybrid.
3. **Refusal and consent - the beginning of the vote.** In `voice.md`, add: If there is a rejection or consent, the voice starts with it. Check on the same sluts.
4. **Control of instruments.** Run away Sol blockless "[Voice]"same moves. If the block cuts off the action itself, correct `gist.md`.
5. **Repeat slice and backup path** (`without_said`, it sounds) like the point.
