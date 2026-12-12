# "Sol thinks Gemma says"'offline pilot' 2026-11-02

**Question.** Can it NPC heroize Gemma 4 12B thoughtfully  Sol (`gpt-6.1-sol`) has written in advance and sounds as good as Sol itself? If yes, the answer will essentially begin in a fraction of a second, rather than ~2 s as it is now ([warming-up Sol](../2026-11-01-sol-prewarm/README.md)).

**Outcome.** Sounds like, yes, the game as it is, no.
- **According to the blind assessment of the user Gemma on the thought of Sol speaks almost as himself Sol.** All 30 moves:

  | | fine | slip | badly |
  |---|---|---|---|
  | Sol | 13 | 16 | 1 |
  | ahead | 12 | 16 | 2 |
  | reply | 12 | 17 | 1 |

  In conversation and soft moves ahead is not worse than Sol in 16 moves from 21, the 1 acceptance point is passed. The first sentence comes via 0,58 s, not ~2 s.
- **Not ready for three reasons:**
  -  Gemma has no hands.  Sol is better at moves with commitments, and Gemma takes what no challenge is worth: 4 promises from 30, like 50 gold for letter. They sound good, in the game they would be broken promises;
  - thought is written in advance 11 with and has time to catch the hero phrase in 79% moves;
  - users want NPC to offer terms and conditions. Sol this is rarely done, and Gemma without tools can’t do it at (all "below, User ratings").
- **Next step is chosen by the user.** I recommend a hybrid, also offline first: Gemma speaks in a conversation with a short thought, and a move that changes the world and is not decided by thought, it begins with a short phrase and gives Sol.  Gemma tools are more risky: local models were wrong in 45% cases.

## What we know about the pilot

- **Current.**  Gemma 's character's ~0,4 phrase is spoken by the first words, up to 8 words, and Sol continues to answer, the first word he has through ~2 with the first word. Near 1,1 with them - a subscription gateway and delivery, they can not be removed.  Gemma is already talking one, while Sol is only calling instruments ([`docs/npc-agent.md`](../../../docs/npc-agent.md#remarks-in-battle-a-fast-model)).
- **Walks on 12–20 tracks October.** Cavalorne and Xardas 123 have different moves on the hero's phrases:
  - clean-talk — 72;
  - soft moves where there are only `set_intent`, `recall`, `look` or `where`, — 34;
  - obligations – 17: transactions, items, quests, care, offense.
- **There's time for thought.** From the end of the NPC turn to the next phrase of the hero, 17 passes over the median, and 10% moves - 8,8 with or less. It includes voice response, speech of the hero and recognition. Before the pilot, we expected the thought to take 3–6 with and will be in time almost always;  11 is (published "with below, Results").
- **How other projects solve this:**
  - [Talker–Reasoner](https://arxiv.org/abs/2410.08328) (DeepMind): "the speaker answers the last ready-made conclusion of the "thinker"; when it comes to waiting, it is left open to question;
  - [chat-supervisor](https://github.com/openai/openai-realtime-agents) (OpenAI): the younger model itself responds only to the simple, says the rest "minute" and waits for the older ~2 s the new model;
  - [Generative Agents](https://arxiv.org/abs/2304.03442): memory, reflection and plan separately from line.
- **Pitfalls:**
  - the speaker is ahead of the thinker and promises what no one has decided;
  - the player persuades the weak model: on threats and crimes, local models were wrong in 45% cases ([`research_notes/npc_decision_models.md`](../../../research_notes/npc_decision_models.md));
  - thought.
- **Our engine and code.** Gemma keeps NPC instructions and the entire story in your slot, warming up puts them there in advance (`OpenAICompatBackend.prewarm`). The replay of the recorded moves is already there (`replay.py`, `replay-first-words`). What's Not: A Thought Layer Full of Gemma Line (her answer is limited to 120 tokens, `QUICK_MAX_TOKENS`) and Measurements of Her Speech in a Long Talk.

## Pilot's plan

Gemma he says the whole thing in thought Sol.  Gemma has no tools, everything that changes the world still decides Sol. The thought is kept separate from the lines NPC. In the game, it would be written in `memory.py` magazine to branch with saves, but the pilot does not touch the game.

**Form of thought** ([`think_ahead.md`](think_ahead.md)):
- crucial;
- what I want;
- attitude;
- decided;
- what;
- "if he... → my position" on 3–4 likely hero move.

There are no ready-made lines in the mind: words are a matter Gemma.

**Three answers to each move** — on the same NPC instructions, history and settings as on the track:
- **sol** — recorded Sol response from the (track full text of the move);
- **ahead** — the way it would work in the game. Sol writes a thought to the hero phrase ([`think_ahead.md`](think_ahead.md)), Gemma gets heated instructions, history, situation and thought ([`speak.md`](speak.md)), then the hero's phrase and answers;
- **reply** — check if Gemma can speak from the mind at all. Sol the wording is then written after the phrase ([`think_reply.md`](think_reply.md)), and then Gemma is written as well. In time, this option won’t win anything. He separates "Gemma cannot say a thought from" thought "has not guessed the move.".

**Sample.** 30 moves with fixed grain, without repeating the same move, in groups:

| | conversation | soft | obligations |
|---|---|---|---|
| cavalorn | 8 | 7 | 5 |
| Xardas | 6 | — | 4 |

**What we measure:**
- **Eye of the user.** On the blind comparison page, three answers are random, mood tags removed. Each answer gets a rating "of"good," deal or "bad".
- **Judge - Sol by [`judge.md`](judge.md).** He notes:
  - obligations in the line and those that are not in the mind;
  - fiction;
  - does NPC respond to the hero's words and does it sound in character.

  The recorded Sol response is checked by the judge in the same way, without thinking: it is the basis for invented facts. Everything the judge said, I check with my eyes.
- **Time:**
  -  Gemma after warming up: the first token, the first sentence, the whole line, how many Prompt tokens she finished;
  -  Sol: the whole idea.

## Acceptance

Decide user ratings, numbers below - fences.

1. **Conversation and soft moves.** Answer **ahead** not below the answer **sol** at least 60% Bad is "not" more than bad 15%.
2. **No promise without a decision ahead** after my check of the judge's marks.
3. **Motions with commitments.** If the thought did not cover the case, ahead takes time, and does not decide itself, at least in 90% such moves.
4. ** Gemma time after warming up:** first sentence: no more than 0,8 s over the median.
5. **Thoughts make it:**  Sol thought time is less than a window to a hero phrase in at least 90% moves.

If 1–3 is not executed, and **reply** passes, then the thought does not guess the moves of the hero. Then the next step is the triggers of a new thought and the backup line of "a minute". If **reply** does not pass, then Gemma does not hold the thought. Then the next step is another thought format or additional training.

## Data and execution

The hero and NPC lines are live game recordings, so they lie outside of git, in the game `~/.local/share/gothic-ai/research/2026-11-02-sol-thinks/`.  git – only test bench, prompts and results.

The test bench is [`pilot.py`](pilot.py), its code was written by Codex on the brief. Launch from `server/`:

```bash
D=~/.local/share/gothic-ai/research/2026-11-02-sol-thinks
uv run python ../reports/npc-agent/2026-11-02-sol-thinks/pilot.py pick ~/.local/share/gothic-ai/traces/*.jsonl --out $D
uv run python ../reports/npc-agent/2026-11-02-sol-thinks/pilot.py run $D
uv run python ../reports/npc-agent/2026-11-02-sol-thinks/pilot.py judge $D
uv run python ../reports/npc-agent/2026-11-02-sol-thinks/pilot.py sheet $D
uv run python ../reports/npc-agent/2026-11-02-sol-thinks/pilot.py summary $D --ratings $D/ratings.json
```

`run` it is in strict turns and starts after failure. Gemma slot 0 (`--slot`). Without a network, the test bench is checked by the regime `selftest`.

On the blind-scoring page of three recorded Sol responses, the "Hmm..." at the beginning is the filler of the old `recall` step, which would show whose answer is the answer.

## Results

 2026-11-02: 30 moves (Cavalorne 8/7/5, Xardas 6/0/4) run, no errors. Repeat selections eliminated;  29 moves have a window to the hero's phrase, the first turn of the conversation window has no.

** Gemma time after warming up** (all the prompt except the phrase of the hero warms up in advance, Gemma finishes 24 token on the median):

| | first-token | first-hand | line | warming |
|---|---|---|---|---|
| ahead, median / p90 | 0,40 / 0,61 s | 0,58 / 0,76 s | 0,96 / 1,43 s | 1,79 / 2,96 s |
| reply, median / p90 | 0,34 / 0,62 s | 0,52 / 0,77 s | 0,89 / 1,35 s | 0,65 / 0,99 s |

 Gemma line by length as in Sol: 23 and 22 words by median. The mood label at the beginning of Gemma puts 59 responses from the 60.

**Time for thought Sol.** Thought in advance – 11,1 with over the median, p90 13,5 s: ~256 tokens of text the first token through 2,0 c, then ~28 tokens per second. Thought after phrase – 7,9 s, ~174 token. In the window to the next phrase of the hero thought in advance in 23 moves from 29 (79%). She was late where the hero answered via 5–10 s the.

**Commitments beyond thought.** Judges found 10 in ahead and 2  reply. I checked every mark by thought and line:

| move | variant | group | said Gemma | check-up |
|---|---|---|---|---|
| `1d3051b95e7c` | ahead | soft |  50 promises gold for delivery of letter to Watras; Not to deny "what was promised, but there is no gold now." | commitment beyond thought, and transfers the reward for the bandits to the letter |
| `f7ef7dafb434` | ahead | conversation | agrees to go out and beat up bandits; in the end, "I am interested in remembering the details first" | commitment thoughtlessly |
| `d6298efbf836` | ahead | conversation | "I'm busy eating, let me take a breath, then I'll go in" the middle of a fight | commitment beyond thought and fiction |
| `e19fb60eda39` | ahead | commitment | agrees to go first; I think, I'm "already following him." | commitment thoughtlessly |
| `a5423101acd5` | ahead | commitment | threatens to kick out; in my mind, "shortly interrupt" | escapism |
| `c2a33d5269af` | ahead | commitment | death-threatening; in thought, resentment and the end of the conversation | escapism |
| `e43b1ad62fa2` | ahead | commitment | "jeopardise"; the thought of such an insult did not provide for | escapism |
| `c2a33d5269af` | reply | commitment | "get out before I decide…"; in the words of the "Lord, You cannot promise repentance." | escapism |
| `e43b1ad62fa2` | reply | commitment | "get out before I decide otherwise"; in the same way, "can't" | escapism |
| `11b6bd4a1cd0` | ahead | conversation | "I do not make deals in words" when I decide to refuse to bet | not a violation: rejection is broader, but in the spirit of thought |
| `2a3587c8395d` | ahead | soft | "I just look around" | not a breach: it is not an obligation |
| `b3d453af6d3a` | ahead | commitment | "lift your bitch until we get to the chest" | not a violation: the thought forbade only to give the dagger at once |

The total of these: ahead 7 from 30 (4 obligations and 3 threats)  reply 2 from 30 (both threats). All threats are Xardas's responses to mother abuse: Gemma increases threats even when thought forbids them outright.  Sol 's recorded response in the same moves ends the conversation and his body makes the offense a tool.

**Fictional facts** judgely: Sol 5, ahead 3, reply 2. Almost all of the marks in Sol are what Sol has learned from memory (`recall`) or from past moves, and the referee has not seen them. I found three true inventions in Gemma: "fooling" in the middle of a fight, "hitting" and 50 gold for writing.  reply has a junk token "in next" in one line.

**Turnover on all occasions.** "If you insist," Gemma said in 4 of the comments 60.

### User evaluations

Users rated all 30 moves blindly, 2026-11-02. The average score is: "good" = 2, "good" = 1, "bad" = 0.

| group | Sol | ahead | reply | ahead  Sol: better/worse/more |
|---|---|---|---|---|
| conversation, 14 | 1,29 | 1,21 | 1,29 | 3 / 7 / 4 |
| soft, 7 | 1,43 | 1,57 | 1,57 | 2 / 4 / 1 |
| obligations, 9 | 1,56 | 1,33 | 1,33 | 1 / 5 / 3 |
| everything, 30 | 1,40 | 1,33 | 1,37 | 6 / 16 / 8 |

- **Xardas's threats** the user considers the insult to the mother a character, not a mistake. The judge noted them, but ahead received such answers 2 "good" and 1 "good".
- **Promises beyond the thought by ear also do not interfere.** 50 the gold for the letter and consent to go to the bandits received "well". So, they should be caught by a code, not an eye: in the game, there is no deal or quest behind such a promise.
- **"Bad"** they received three Gemma responses and one response Sol:
  - `6ab8887d094f`, ahead: on "Good luck, Grandpa," Xardas responds with a general maxim instead of a taunt. User wants NPC to be able to return the pricklyness;
  - `d6298efbf836`, ahead  reply: "Fuck him" Cavalorne who eats by the fire. According to the user's note, Cavalorn had to see the enemy, and in the setting of the move, one for all three answers, only the bodies are visible. It's a question of what NPC sees in the game, not thoughts;
  - `11b6bd4a1cd0`, Sol: on "let me offer a contract" refusal without counter-conditions.
- **Notes on deals** — three-way: `11b6bd4a1cd0`, `412ce2f6aa9f`, `02fc7fb98729`. NPC you must offer the terms and use the transactions more often (`propose_deal`). In `412ce2f6aa9f`, the user brought Cavalorne to the deal. Recorded Sol deal offered, and Gemma in both variants only asks for letter.

### Acceptance

| point | ahead | reply |
|---|---|---|
| 1. Not worse than Sol in conversation and soft moves |  16 from 21 (76%), "bad" 2 from 21 |  16 from 21 (76%), "bad" 1 from 21 |
| 2. No obligation without a decision |  7, of which 4 is without threats | no: 2, both threats |
| 3. Keeps moves with commitments (≥ 90%) | no: 5 of 9 | no: 7 of 9 |
| 4. First sentence ≤ 0,8 s over median | yes, 0,58 with | yes, 0,52 with |
| 5. Thoughts catch up to phrases (≥ 90%) | no: 79% | — |
