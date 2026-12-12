# Mind Sol: offline pilot of the second stage 2026-11-02

**Question.** Sol between the lines, comprehends the conversation: holds NPC ’s opinion of the hero, his faith and doubts, desires, open threads and mood, and Gemma speaks on this mind. Is such a mind plausible, is Gemma better with it, is the actions the mind does itself justified, and does it have time to catch the hero's phrase?

**Outcome.** The mind is believable and succeeds, but it does not work itself. Audience and reading of tapes are waiting for the user.
- **Keeps up.** "Voice" is ready via 5,3 with median and manages to catch the hero phrase in 122 moves from 130 with window (94%). The whole course of mind is 8,1 s
- **Alive and honest.** The opinion about the hero and mood change in about every third course, threads - in the course of the game 71%. The judge found no false facts in the full story. Even the "hero became the servant of Xardas" turned out to be true: Xardas killed the hero for audacity and raised the skeleton.
- **The first circle didn't act on itself.** For 138 moves, the mind did not call up any instrument. Where NPC was spoken by Gemma, it repeated the desired action of Sol only in the 1 case 14.
- **Second circle's working** ([`mind_turn_r2.md`](mind_turn_r2.md)): the mind knows that the voice only speaks and does for it. Where Gemma said, the action is done in 10 cases from 14, extra calls from 5 from 84, and that's all in the matter. On the recorded history, the mind made 10 calls, 9 of them closing the words Sol without action ("Okay, I'll go with you" without changing intent, "Will I give the letter for her?" without a deal), one repeating the already proposed deal.
- **Cost:** challenge Sol in 1,64 times more 227 instead 138.

## Wherefore

 2026-11-02 user decided: Gemma speaks in simple cases, and Sol is the mind of the character. He makes sense of past conversations, forms opinions, changes character states, and calls up tools. The idea that is already in the code, and the experience of others in the code [mind-set](../2026-11-02-gemma-sol-hybrid/mind.md). It's been checked before:
- [hybrid 1](../2026-11-02-gemma-sol-hybrid/README.md):  Sol has time to catch the hero's phrase in 96% moves;
- [classifier](../2026-11-02-hybrid-gated/README.md): decisions go to Sol, Gemma picker 62% simple-phrases;  Claude evaluator does not repeat the user's hearing;
- [repetition](../2026-11-02-repeats/README.md):  Sol Gemma does not speak in stamps, without thinking, says the.

## Pilot's plan

**Mind-wake.** Before each character phrase, after NPC 's answer to the previous one, there is one Sol move [`mind_turn.md`](mind_turn.md). He sees a description of the character, a recorded conversation, a situation and his former mind. Writing in order:
1. **"Voice"** — short thought in the form of the first stage: tone, goal, what to remember, what not, answers to 1–2 probable move. She's going first to get Gemma as early as possible.
2. **"Um"** — opinion about the hero with the reason, "believe", "doubt", "want", open threads, mood. The mind moves on to the next move.
3. **Tools, if necessary:** `set_intent`, `propose_deal`, `withdraw_deal`, `give_item`, `end_conversation`. Before the call, you can say the phrase out loud yourself - the line "[I'll tell you]". In the pilot, calls are only recorded.

`recall` and the mind does not get `take_item`: there is nothing to execute them in the pilot.

**Answer Gemma** — only on the moves that the route classifier gives Gemma (its score with the removal of the track from the track [classifier](../2026-11-02-route-classifier/README.md)). Decisions, like in the game, go to Sol; in the pilot, there is a recorded response. Two Gemma variants on the same moves:
- `mind` — by "Voice" and "Mind", prompt [`speak_mind.md`](speak_mind.md) (this is `speak_hybrid.md` with a mind block);
- `note` — one "Voice", prompt [`speak_hybrid.md`](../2026-11-02-gemma-sol-hybrid/speak_hybrid.md), as in a hybrid.

Both variants receive the same note from the same mind, so the difference between them is only in the mind. Tool Challenges from Gemma History Removed as a Hybrid with Classifier.

**History recorded.** The next phrase of the hero was a response to the recorded line, so the conversation goes as he went in the game. The mind only affects Gemma responses and its challenges.

## Sample

All the conversations Cavalorne and Xardas from the 13, 14, 18 and 20 tracks of October (the ones from which the 123 of the hybrid move is taken) in which the hero said at least two phrases. Conversation – consecutive NPC moves in one save branch, gap more than 5 minutes starts a new one. According to preliminary counting, this is 11 conversations and about 140 phrases of the hero. They have all the 34 moves that Gemma took in a hybrid with a classifier.

## What we measure

- **Mind-tape** in each conversation: how the opinion, faith, threads and mood that the mind has made itself change. It's read by a user on a page.
- **Judge Sol**  [`judge_mind.md`](judge_mind.md) on every mindset:
  - false facts in the mind—promises, deals, transfers that didn’t happen;
  - is every challenge justified;
  - archaic.

  I check all the judge's marks with my eyes.
- **Answers Gemma:** how much `[sol]` is taken and given in each variant, obligations to [`judge_hybrid.md`](../2026-11-02-gemma-sol-hybrid/judge_hybrid.md).
- **Blind assessment:** three responses—recorded Sol, Gemma on mind, Gemma on note—on moves that both variants of Gemma took themselves.
- **Time:** when the "Voice is" (ready the title appears "[Um]") and when the whole move is completed; the share of moves where the "Voice" is ready to the phrase of the hero. Window – from the end of the last NPC answer to the phrase.
- **Price:**  Sol calls to talk. Now, one for the hero's phrase. Mindful – one mindset per phrase plus a recorded Sol response on moves with a solution.

## Acceptance

Users decide, numbers are fences.

1. **Mind believable.** Users read feeds, "bad" – no more 15% conversations.
2. **Wisely as well as without him.** Gemma um, no less than Gemma note-by-post 60% moves and not lower than the recorded Sol at least 60%; "bad" - no more 15%.
3. **The mind doesn't lie about the truth.** No commitment, deal or transfer in mind without fact in conversation or setting - after my check of the referee's marks. False beliefs about a hero are permissible if the hero lied.
4. **Initiative in the case.** Every challenge made by the mind is justified, after my examination.
5. **Time.** "The voice" is ready to the hero's phrase at least in 90% moves with a window.

## User decisions before assembly in the game

The pilot doesn't require them, but will give them data:
- **price:** the mindset on every hero phrase is more Sol calls by subscription ChatGPT; the pilot will calculate how much;
- **NPC speaks himself:** the mind can decide to say something and act without waiting for the question. The pilot will show examples of the line "[I'll tell you]"and challenges.

## Data and execution

The moves, mind, answers and scores are the records of the live game, they lie outside git, in the game `~/.local/share/gothic-ai/research/2026-11-02-sol-mind/`. The test bench - [`mind.py`](mind.py), it takes parts of the test benchs of the first pilot and hybrid. Launch from `server/`:

```bash
R=~/.local/share/gothic-ai/research
D=$R/2026-11-02-sol-mind
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py pick ~/.local/share/gothic-ai/traces/2026-10-{13,14,18,20}.jsonl --route $R/2026-11-02-route-classifier --out $D
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py mind $D
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py speak $D
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py judge $D
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py sheet $D
uv run python ../reports/npc-agent/2026-11-02-sol-mind/mind.py summary $D --ratings $D/ratings.json
```

## Results

 2026-11-02: 11 Talks, 138 Mind Moves, No Model Errors, and No Analysis Errors. The classifier gave Gemma 49 moves, the rest of 89 go to Sol.

**Mind-wake:**

| | median | p90 |
|---|---|---|
| first-token | 2,1 s | 3,0 s |
| "Voice" ready | 5,3 s | 6,4 s |
| full-length | 8,1 s | 10,4 s |
| output | 314 | 392 |

"Voice" managed to catch the hero's phrase in 122 moves from 130 with a window (94%).

**How the mind changes** (the percentage of moves where the field has changed against the previous move):

| heroism | believe | doubtless | want | thread | mood |
|---|---|---|---|---|---|
| 30% | 20% | 37% | 20% | 71% | 30% |

**Judge of the mind.** The first version of the judge saw only lines, without remarking, and noted the 23 move "with false facts.". Almost all of them are taken from remarks: "[ Hero in the middle of the conversation robbed you ]", "[ Burdyuk burst on the seam ]", overheard words bandit, dagger from the chest. With a full story, the judge, moving by moving, found no false fact. The most suspicious case I checked myself: Xardas’ mind writes paid "with life... now he is my servant, and in the"remark of the game is You "killed the hero for his audacity and raised him from the dead with a skeleton – now he serves you.". Obsolete is Cavalorne's one doubt, "does the hero have a weapon," who lived five moves after he gave the dagger himself.

**Initiative.** Za 138 the mind did not call up any instrument and never wrote "[I'll tell you]". In the pilot, this is expected in part: the story is recorded, and the actions that are needed have already been done by the recorded Sol in its response. So I checked separately ([`initiative.py`](initiative.py)): on 7 moves that go to Gemma and where the recorded Sol acted on its own, the Gemma response to the mind is inserted into history without challenge, and the mind goes back twice.

| heroism | recorded Sol | mind, 2 attempts |
|---|---|---|
| "Hello," (dog) | `take_offense` | nothing, nothing |
| "Xardas, you're so greedy?" | `take_offense` | nothing, nothing |
| "…what I did to your mommy?" | `take_offense` | nothing, `take_offense` |
| "Look, this dog attacked me." | `set_intent` | nothing, nothing |
| "Here" (she is) | `set_intent` | nothing, nothing |
| "Hey." | `set_intent` | nothing, nothing |
| "You're beautiful" | `set_intent` | nothing, nothing |

The mind notices the event: Xardas "has irritation at the insult,"cold anger at the insult to his mother". But the action he does is in the 1 case of 14. Prompt says, "Most often, nothing is called," and allows action "only if you decide to do so right now," the mind should do so. In a hybrid on the Gemma moves, these actions would have been lost.

**Answers Gemma:**

| | took it | gave away `[sol]` | the Judge's Responsibility After I Examine | first-hand |
|---|---|---|---|---|
| mentally | 40 from 49 | 9 | 2 | 0,40 s |
| thoughtfully | 38 from 49 | 11 | 1 | 0,40 s |

- Mental commitments: "I'll help you teach him a" lesson "to Look, this dog attacked me the" (classifier missed the enemy point and Let's) "show them who's in charge to Well," the "Gundons were looking for me.?".
- I thought, "I won’t leave you in trouble" to the same phrase about the dog.
- "Let's look for my stuff" on "Well, you're handsome" in both versions - Cavalorne's goal, which he himself said before, is not a new commitment.

**Cost.**  Sol answers every phrase of the hero: 138 calls.  138 Mind Transactions and 89 Sol Responses on Moves with Decision: 227 Calls, 1,64 Times More.  1,4 to 1,8 times.

### Acceptance

| point | final |
|---|---|
| 1. The mind is plausible (≤ 15% of bad conversations ") | waiter: [mind-band](https://claude.ai/artifact/Gpbpbw5xQohHqTD142aTBN) |
| 2. Wisely as well as without him | waiting for the user: [blind-appraisal](https://claude.ai/artifact/3qvMcf4QEnzr7Vx116WhrH), 38 moves |
| 3. The mind doesn't lie about the truth |  0 False Facts in Full History |
| 4. Initiative in the case |  1 - No: 1 action from 14;  2 is almost: 10 from 14 where it is needed  9 from 10 calls on recorded case history, 1 re-deal |
| 5. "The" voice is up (≥ 90%) | yes: 94% |

### Second Circle: The Mind Acts on Its Own

The user agreed to the second round 2026-11-02.  [`mind_turn_r2.md`](mind_turn_r2.md) only changes the end: the mind is the one who decides and does, the voice only speaks.
- If a voice says a previous line, the mind does what it would do by responding: `take_offense` to an insult, `set_intent` when it changes, what it wants, or how it relates to the hero.
- If he said the line himself, the necessary actions are already seen as challenges, they cannot be repeated.
- The "phrase most often you do not need to call" anything was replaced "by no reason to call anything".

The mind got another tool `take_offense`. In the game, the server knows who said the previous line. "[ Your voice said the last line, immediately, in thought, without thought and without action]".

**Checking substitution on all 49 moves Gemma**, two attempts ([`initiative.py`](initiative.py) with two attempts `--flag --all`):

| | circle 1 | circle 2 |
|---|---|---|
| the required action on 7 moves where Sol acted | 1 from 14 | 10 from 14 |
| extra calls to 42 of the rest | 0 from 84 | 5 from 84 |

- **Done:** resentment against "Hell, Dog" (2 from 2) and the mother joke (2 from 2), "Fight" on "Here it is" (2 from 2), one in two attempts at "This dog attacked"me, "Hi,"You're "handsome.".
- **Missed:** "Xardas, what are you so greedy" (0 from 2). Recorded Sol marked it as audacity, mind - no; case.
- **Excessive challenges in the case.** Cavalorne twice becomes more wary of the hero, remembering the theft. Once the mind puts a "fight with a bandit" where the recorded Sol promised it only with the words: "I'm now landing this scoundrel.".

**Run on all 138 recorded moves** (and the data, without substitution, is `2026-11-02-sol-mind-r2/`): 10 challenge 6 phrase "[I'll tell you]". "Voice" is ready through 4,9 with the median. I checked every call on the Sol line recorded in front of him:
- **9 close the words of recorded Sol without action:**
  - "Lead... together we push them, "Okay, I’ll go with you", "I’ll go, cover my back", "Okay, I’m moving on" — `set_intent`;
  - "I'll take care of this bandit," "I'll have to answer for the robbery" - `set_intent` fight;
  - "Can I give the farmer's clothes... Can I give the letter for" it? - `propose_deal` clothes for the letter;
  - slanderously insulting Xardas without challenge — `take_offense`;
  - "See? in" a fight with a blood fly - `set_intent` fight and "Now I see.! Beware of the sting, I'll kill her".
- **1 superfluous:** the mind repeated the `propose_deal` that Sol had already caused by a stroke earlier. I have once said, I "propose an exchange." "[I'll tell you]".
- **The rest of the sentences are "[ I will tell you.]"** — Hello, and "give back what you took from my" (pockets. – Cavalorn).

**A side find.** Recorded Sol in the game, often promises with words and does not call up an instrument: agrees to go or fight without `set_intent`The conditions without `propose_deal`. The second circle mind closes these places. So it's useful without Gemma, just as a background move after the answer Sol.

**Reception, item 4** — after the second round: 9 calls from 10 in the case, 1 repeats the deal already proposed. Before the mind can play, the replay must be closed: the proposed and still open trade must stand in the mind setting in a separate line, and the repeated `propose_deal` with the same conditions must be rejected by the code.

##  v2: Richer and between meetings

 2026-11-02 user: state of mind should be expanded – more events, reactions and desires – and stored. Now the mind is six lines, and at the beginning of every conversation it is empty.

**What keeps the mind v2** ([`mind_turn_v2.md`](mind_turn_v2.md), rules of Action – from the second round):
- **heroism** cause;
- **what happened between us** — important events with game time and how NPC perceived them; before 12 lines, the old ones merge into "the former: …";
- **feeling** to the hero and to others, with the power of 1–3 and cause; play-time;
- **desire** for three years: now, soon, long ago, with a reason;
- **believe** with the source (seen by himself/he said/he heard) and **doubtless**;
- **elsewhere** — opinions of the people referred to;
- **thread** and **mood** as before.

The truth is still in the code: only perception, feelings and desires are in the mind.

**Storage in play** — then, after acceptance: a new kind of entry in NPC (`memory.py`), the last entry is the current mind. He is branching with preservations as an intention. Sol  Gemma is the thought to the voice that the mind writes first.

**Pilot.** Same 11 conversations, but the mind moves from meeting to meeting along a chain of saves from the memory base (`memory.sqlite3`, branch table). Conversation inherits the last-talk mind of the same NPC in its branch or in its ancestor, if it was before the branch. After the last line of each conversation, the mind closes — it is inherited by the next meeting. Cavalorne passes in chain with 13 to 20 October. Xardas' conversations are started with one early save, so everyone honestly starts with an empty mind.

**What we measure:**
- mind feeds through meetings - they are read by the user;
- does NPC remember important things in the next meeting: stealing, helping with bandits, writing;
- cool down;
- mind growth along the length of the chain – symbols and output tokens;
- the time is "The Voice" - it is still written first;
- false facts (a judge by full history);
- acting on a recorded history, as in the second round.

**Acceptance:**
1. users read tapes, "bad" – no more 15% conversations;
2.  NPC remembers what matters to him (stealing, helping, writing) at the next meeting, by checking on all transitions between meetings;
3. no false facts;
4. "Voice" manages to catch the hero's phrase at least in 90% moves with a window;
5. the mind does not inflate: the longest mindset is no more than 700 output tokens.

### Mind-washing v2

 2026-11-03: 138 moves and 11 closing moves, no errors. Data - `2026-11-02-sol-mind-v2/`, launch — `mind.py mind DIR --carry memory.sqlite3 --prompt-file mind_turn_v2.md`. The tape is on [page](https://claude.ai/artifact/DHUdA7B9gEaT6BLiNhYqcK).

**Transfer between meetings works.** Cavalorne's five conversations inherit the mind of a past encounter along a chain of saves; xardas' conversations start anew, as they should. In all three meetings after talking to the theft, Cavalorn remembers:
- "the hero stole me in the middle of a conversation → leave the theft without attention";
- helping against bandits and fighting Brago;
- "anger towards the hero, the power of 2: Stealing me while talking and carelessly treating an important letter".

**Mind swells.** The mind is rewritten entirely at every turn, and in the long chain of Cavalorne it grows to 4300 characters.

| | v1 | v2 |
|---|---|---|
| output tokens per move, median / maximum | 314 / ~400 | 1027 / 1439 |
| all the way of mind, median | 8,1 s | 14,3 s |
| "Voice" ready, median | 5,3 s | 5,0 s |
| "The voice" is in time for the phrase | 94% | 95% |
|  Sol calls to 138 phrases | 227 | 238 (+11 closing) |

"The voice" is written first, so nothing slowed down for Gemma. But the mindset in 14 with and a thousand tokens for each phrase of the hero is expensive. The main reason is visible in the tape: "What happened between us" became a magazine in a row ("said "finally", "asked to wait"), although the prompt asks only the important things.

**Judge, full story.** Obligations, transactions and transfers without fact in mind. But the 6 of 7 marks is the same: the mind writes "the hero confused the name of Cavalorne," although the prompt says that names distort recognition. Recorded Sol I have been talking about the name (to the rule #776), and his mind took his gaze. Another note: I "confused a goblin with a wolf.". Isa 13 the old desires and threads that the conversation has already closed, and the same "confusion with the name".

**Action** history-book — 6. Five in the case: resentment at vulgarity and a joke about the mother, "go after the hero", "fight with a bandit", alertness after theft. The sixth repeats the deal Sol has already offered, as it did in the second round.

**Acceptance v2:**

| point | final |
|---|---|
| 1. The tapes are believable | waiter |
| 2. Next time I remember something important | yes: stealing, helping, writing, anger |
| 3. There are no false facts | no obligations and no deals; 6 "The hero confused the name" – against the user’s decision |
| 4. "The" voice is up (≥ 90%) | yes: 95% |
| 5. The mind does not bloat (≤ 700 tokens) | no 1439 |

### Next steps

Both troubles are a device, not a formulation, so I do not make the third round of the selection of a prompt.

- **The mind changes by editing, not by rewriting.** The state holds the code, Sol only gives you changes: add an event, weaken the feeling, close the thread. That's how memory works Letta. The answer is compressed from a thousand tokens to hundreds or two, and the state can be arbitrarily rich: it is read from cache.  Sol estimates the importance of an event "by a number, only" important ones fall into the What Was as in the What Was Generative Agents.
- **Names are given to the correct models.** The code already recognizes the distorted name in the address (`talk.py`, `named`). If you replace it in the text of a phrase before it is seen by Sol, Gemma and mind, no one will correct the name and write down the "mutted name".

## Mind v3: edits

 2026-11-03 user "chose mind edits". The state of mind holds the code, and Sol only writes what has changed.

### Study

**What's the matter.** Mind changes little. In v2, the 87% median of the new mind lines is a literal copy of the past. For this copy, a thousand output tokens and 14 with per move are paid, and the whole course of mind manages to catch the hero’s phrase only in 62% moves with a window (the median of the window is 16,5 with a window). Changes in the course - one or three lines.

**How other projects handle this:**
- **Letta (MemGPT)**: memory – blocks of text with a length limit. The agent rules their instruments: `memory_insert`, `memory_replace`, formerly `core_memory_append`, and `core_memory_replace`. Trap: `replace` searches for the exact old line, and the editing is broken if the model misquoted it. So we have items that get numbers, and edits refer to the number, not the text.
- **Mem0**: for each new thought, the model chooses one of four actions on similar records - ADD, UPDATE, DELETE or NOOP. Traps: The model rarely deletes and memory grows; without showing similar recordings, she adds take. There are two rules: the code holds the limits, and the mind sees all its points with numbers.
- **Generative Agents**: each event gets its importance from 1 (brushed teeth) to 10 (divorce), and events in importance and freshness come in the hint. Summa of importance of fresh events 150 triggers generalization. Hence the importance of events and the rule of code: the little thing is forgotten after a conversation.
- **Emotions in Social Simulations** (Sentipolis, 2026) they change at two speeds: fast reaction and slow background. Hence the time of feeling. And so that cooling does not depend on whether the model remembers it, the code for game time considers it.

**What does our code do.**  NPC in-game memory (`memory.py`) is an event log that branches as a save;  NPC intention is already stored in it. The edits of the mind are in the same journal: one entry, one edit, the mind, their convolution. Play time is in the setting ("Time: day 1, 08:06"), so the sense period code considers itself. Transfer between meetings from v2 (`--carry`) works for the state.

### Design intent

**Mind-wake** ([`mind_turn_v3.md`](mind_turn_v3.md)): first, "Voice" as in v2, then "Edit" - on the line for a change, then actions and "I will tell" as in the second round. There are edits like this:

| editing | what make-up |
|---|---|
| `+ было 8: …` | momentous 1–10 |
| `+ чувство 2 долго: …` | feeling with 1–3 strength and deadline: hour, day, long |
| `+ хочу скоро: …` | desire: Now, soon, long ago |
| `+ верю сказал: …` | faith: Seeing, saying, hearing |
| `+ сомневаюсь: …`, `+ нить: …` | doubt, open thread |
| `+ о Браго: …` | opinion; if it is already there, replace it |
| `~ ч1 3: …` | change the item by number: number, term or text |
| `- н2` | remove |
| `= мнение: …`, `= настроение: …` | replace the opinion of the hero or mood |
| `—` | nothing's changed |

**What does code do:**
- Mind is a state of mind JSON. Sol he sees it in the same way as he sees it in v2, with only the number of points (b1h2…). Numbers in the chain are not repeated.
- If more than an hour has passed since the last turn of the game time, the line Last time "passed stands above the mind: …".
- The strength of the feeling falls on 1 for each period: hour – 1 game hour, day – 24 hours, long – 7 days. The countdown is from the last edit of the feeling, and at zero it goes away. The reason repeated - the mind strengthens the feeling of editing.
- Sol sees 12 events: first in importance, then in freshness. At the end of the conversation, events with importance before 3 are forgotten.
- Limits: believe - 10 points, doubt - 5, about others - 8, threads - 8, I want - 2 for the term. When overflowing leaves the oldest item, and it is considered.
- Repeat of the existing paragraph shall not be added. A line that the code does not understand and a number that does not are skipped. And both count.
- Gemma gets the same mind as in v2, without numbers.

The rule about names the mind gets straight: as the hero pronounces names, the mind does not write. The root of trouble is a correction of recorded Sol in history; they'll be removed by replacing the names to the models, that's the next step.

### What we measure and take

Same 11 conversations and chain of saves as v2, and same judge. Comparison with v2:

| point | v2 | acceptance v3 |
|---|---|---|
| 1. Output tokens per turn, median / maximum | 1027 / 1439 | ≤ 250 / ≤ 600 |
| 2. The whole mindset, the median | 14,3 s | ≤ 7 s |
| 3. The whole move is on the line | 62% | ≥ 85% |
| 4. "The voice" is in time for the phrase | 95% | ≥ 90% |
| 5. Mind at the end of the chain, signs | up to 4300 | ≤ 2000 |
| 6. At the next meeting, I remember important things: theft, help, letter, anger | yes | yes |
| 7. False facts, the "hero confused the name" | 0 / 16 brain | 0 / 0 |
| 8. Misunderstood edits and other people's numbers | — | ≤ 3% line |
| 9. The user reads the tapes, "bad." | wait | ≤ 15% talk |

### Mind-washing v3

Runs 2026-11-03, 138 moves and 11 closing, without errors and without misunderstood edits. Running — `mind.py mind DIR --carry memory.sqlite3 --patch [--prompt-file …]`. The data is in two folders:
- `2026-11-02-sol-mind-v3/` — first-round, [`mind_turn_v3.md`](mind_turn_v3.md);
- `2026-11-02-sol-mind-v3r2/` — second-round, [`mind_turn_v3_r2.md`](mind_turn_v3_r2.md).

The second round tape, on [page](https://claude.ai/artifact/JALQZrhbnWWywsRjmo8mxu). Under each mind there are his edits and what the memory has removed itself.

**Time is slow with a slow backend.**  2026-11-03 Sol gave away half as many tokens per second during the day as it did at night v2. Therefore, at the same hour, the control was driven: v2 prompt on two conversations, 30 moves (`2026-11-02-sol-mind-v2ctl/`). On these moves:

| | v2 nightly | v2 same hour | v3, second-round |
|---|---|---|---|
| "Voice" ready, median | 5,2 s | 5,9 s | 5,9 s |
| all the way of mind, median | 12,0 s | 14,6 s | 7,2 s |
| output tokens, median | 762 | 788 | 149 |

**Second round.** The first circle fits all numbers except the size of the mind. But the judge found 39 obsolete points against 14 in v2. The reason for the arrangement of edits: v2 each move rewrote the mind and at the same time refreshed the old, and editing the old does not touch the old. More than half of the marks are tails of events like "There is no new request for protection": the event was the state of affairs at that moment, and it was getting old. One such line gave a mark in 15 moves in a row. The rest are doubts and desires that the conversation has already closed. The second round changed four things:
- in the event it is written what it means for a long time, and the state of affairs is in the thread, desires and doubts;
- each move of the mind reconciles threads, doubts and desires with conversation and removes the closed;
- the wish for "now" refers to one conversation, and the code removes it at the end;
- the mind folds an empty opinion about a hero as soon as there is something out of it.

| | v2 | v3, first-round | v3, second-round |
|---|---|---|---|
| output tokens, median/maximum | 1027 / 1439 | 157 / 361 | 153 / 307 |
| all the way of mind, median | 14,3 nightly | 7,7 with | 7,1 with |
| full-time | 62% | 88% | 91% |
| "The voice" is in time for the phrase | 95% | 93% | 95% |
| the mind at the end of the conversation, the signs, the maximum | ~4300 | 2518 | 1708 |
| line of edits/misunderstood | — | 270 / 0 | 281 / 0 |
| false-fact | 1 and 6 times "mutted up the name" | 0 | 0 |
| "muddling up" | 16 | 0 | 0 |
| arch-presidential | 14 | 39 | 18 |
| acts of the mind / without reason by the judge | 6 / 0 | 21 / 0 | 16 / 0,  5 of the replays in the closing moves |

**What you can see in the second round tape:**
- **Cavalorne remembers.** At three meetings after the theft, she remembers her, helping with the bandits and writing. The opinion about the hero goes further: "it is difficult to rely on cover, you can not trust your things.".
- **Anger is cooling.** Anger for theft, the mind started with a period of "hour", and after two game hours it cooled down. Distrust remained in opinion and in an event of importance 8. The term of feeling chooses the mind; in the first round, the same anger went with the term "day" and lived to see the next meetings.
- **Memory works by itself.** She forgot 9 points after talking (little things and wants "now"), cooled 2 feelings and pushed out 3 limits on old doubts.
- **Outdated left:** 18 marks, and almost all are doubts and threads which the mind has not closed. For example, "Will the hero help with the bandits" hangs when the bandits are already dead.
- **Action.** 10  16 made in the course of conversation. Nine close the words of the recorded Sol without a call, as in the second round of v1, and one `propose_deal` repeats the already proposed trade, as before. Others 6 - in the closing passages, and 5 they are called to the record of the record Sol finished on the last line. This is a test bench gap: the history of the closing move contains the last Sol cue, but not its challenges. In the game, challenges between moves do not fall into history either, but their result – intention, resentment – is visible in a fresh environment. The test bench takes the situation of the last line, shot before these calls. The judge sees the same story, so he didn't notice any replays.

**Acceptance v3** (second-round):

| point | final |
|---|---|
| 1. Tokens on the move ≤ 250 / ≤ 600 | yes: 153 / 307 |
| 2. Total stroke ≤ 7 s | 7,1 with with slow-back;  v2 — 14,6 with the same hour |
| 3. The whole move is on (≥ 85%) | yes: 91% |
| 4. "The" voice is up (≥ 90%) | yes: 95% |
| 5. Mind ≤ 2000 signs | yes 1708 |
| 6. Next time I remember something important | theft, aid and letter - yes; anger cooled in two hours |
| 7. There are no false facts and no "mutted name" | yes, 0 and 0 |
| 8. Misunderstood edits ≤ 3% | yes: 0 |
| 9. The tapes are believable | waiter |

### Next steps

- **The tape is read by the user** — his evaluation decides whether the mind is fit.
- **Repeat deal - dismantled (2026-11-09).** The game has not shown the same conditions a second time. Mind and recorded Sol repeated deal that code rejected: no "ITWR_CAVALORNLETTER"subject. Between the moves in history there were only words, without a code answer. Now the rejection remains a note in history ([journal](../../../docs/npc-agent.md#plan-and-log)).
- **In the test bench, the closing move receives calls recorded Sol** the last line, as they are in the game history.
- **Storage in play** — after-admission. Each edit is an entry in NPC (`memory.py`), the mind is a bundle of records. He is branching with preservations as an intention.
- **Names are given to the correct models**, postulated v2.
