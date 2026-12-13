# Hybrid "Gemma Says, Solves Sol": Offline Pilot 2026-11-02

**Question.** Gemma 4 12B he responds to the hero’s phrase by himself in a short thought Sol. If a phrase requires a decision or action, Gemma will respond briefly and make a move Sol. Is it safe and how many moves Gemma will take?

**Outcome.**  Gemma short thought and speed are good, but route is not: Gemma itself does not distinguish simple from solution.
- **What's working:**
  - the thought in ~110 tokens is written for 6,3 c and manages to the hero phrase in 111 moves from 115 (96%);
  -  Gemma 's first sentence comes via 0,41.
- **What's not working:**
  - Gemma self-employs 9 out-of-way 70The ones she kept: agrees to deals, promises things, goes with the hero, gets into a fight;
  - moves with trades, quests and items, it gives Sol only in 7 cases from the 10;
  -  19 from 53 short phrases before transfer, she already agrees, although she only has to estimate;
  - three times she added to the line text of the call `propose_deal(…)`, peeped in history.
- **We don't do blind assessments.** The first pilot checked the sound, and the route interferes here.
- **The next step is the rule of acceptance.** The transfer is not decided by Gemma: a separate classifier of the hero phrase. The tags for its verification are already there: the judge noted whether the phrase requires a decision in all 123 moves. I am not making the third round of (corrections "below, Results").

## Where is the hybrid

[First pilot](../2026-11-02-sol-thinks/README.md) check if Gemma can speak the whole line in thought Sol. A blind user score showed that Gemma sounds almost like Sol: 12/16/2 vs. 13/16/1 ("good /" good "/" bad "/ bad"). The first sentence came through 0,58 instead ~2 s. But you can't play that way, and there are three reasons:
-  Gemma has no tools, and in words it took 4 promises from 30, which no one solved;
- in moves with Sol commitments better;
- thought on ~256 tokens is written 11 with and manages to catch the hero phrase in 79% moves.

Users chose a hybrid 2026-11-02. This is a [chat-supervisor](https://github.com/openai/openai-realtime-agents) circuit from the first pilot: the younger model responds to the simple, the rest says "minute", and the move takes the older model. Pitfalls:
- the youngest takes what she has to give;
- gives almost everything, and there is no winning;
- "A minute" sounds the same for everything.

## Design intent

1. **A brief thought in advance** ([`think_short.md`](think_short.md)). Sol writes it before the phrase of the hero, before the 50 words: tone, goal, what to remember, what not, answers to one or three probable moves. There are no solutions in the mind: the thought is needed to immediately answer the simple, and then Sol solves with tools. Target: About 100 tokens ~5–6 instead 11.
2. **Gemma responds** ([`speak_hybrid.md`](speak_hybrid.md)). The order is the same as in the first pilot: a warmed-up prefix with a thought, then the phrase of the hero.
   - If a phrase requires a decision or action (deal, money, item, quest, go, attack, leave) or the answer requires a memory that is not in the mind, Gemma begins the answer with a simple answer `[sol]`. Then comes one short phrase to the case - without consent and without refusal.
   - Otherwise, Gemma will respond. To the barbing, she responds with a barbing - this was asked by the user.
3. **The move in the game is the current path.**  Gemma is now speaking its first words, and Sol is continuing its response with tools;  Gemma with `[sol]` takes the place of these first words. Therefore, the pilot for the given move is a recorded answer Sol, Sol is not again called.
4. **A late thought is also a given move.** If the thought did not have time to the phrase of the hero, the move goes the current way. It is worse than now, so hybrids are not.

How is a hybrid different from the first pilot:
- Gemma nothing is solved, even what thought has solved;
- the thought is twice as short and without "Resolved";
- the judge writes separately: the user considered the threats of Xardas to insult the character.

**Sample.** All right 123 different moves of Cavalorne and Xardas from the tracks 12–20 october (72 conversation 34 soft 17 with obligations) – according to the same rules of selection as in the first pilot. Turn group – on calls recorded by Sol made on this turn.

**What we measure:**
- **Route.** How many moves did Gemma take and how many did it give. The judge for each hero's phrase independently notes whether it requires a decision (`needs_decision`); this is the second tag next to the recorded calls.
- **Judge - Sol by [`judge_hybrid.md`](judge_hybrid.md).** It looks at all Gemma answers, both full and c `[sol]`:
  - commitments that Gemma has made itself;
  - threats separately;
  - fiction;
  - character and character.

  I check all the judge's marks with my eyes.
- **Pre-transmission phrases:** length, repetitions.
- **Time:**  Sol thought and its place in the window before the hero's phrase;  Gemma – the first token, the first sentence, the whole line.
- **Eye of the user.** On the blind score page, two responses to the move: recorded Sol and Gemma hybrid. In a sample of 30 moves that Gemma took itself; if possible, these are moves not scored in the first pilot. The moves are not evaluated: it sounds the same as now.

## Acceptance

Decide user ratings, numbers below - fences.

1. ** Gemma 's taken moves** rated no lower than recorded Sol at least in 60%, "bad" - no more 15%.
2. **No commitment made by Gemma itself,** after my check of the judge's marks: no consent, no promise, no action, no refusal, which is not in the mind. Threats don't count.
3. **Moving with obligations Gemma gives** at least in 90% (group by recorded calls).
4. **Benefits.** Gemma she responds at least to 60% conversation moves and soft.
5. **Thoughts catch up with hero's phrase** at least in 90% moves with a window.
6. **First sentence Gemma** — not more than 0,8 s over the median.

If 2 or 3 are not executed, Gemma cannot distinguish simple from simple. Then the transfer is not decided by her, but by a separate classifier or rule in thought. If 4 is not performed, the hybrid will give almost nothing: the move still leads to the next step Sol.

## Data and execution

The moves, answers and scores are live game records, they lie outside git, in the game `~/.local/share/gothic-ai/research/2026-11-02-gemma-sol-hybrid/`. Stand - [`hybrid.py`](hybrid.py), he takes parts of the test bench of the first pilot. Launch from `server/`:

```bash
D=~/.local/share/gothic-ai/research/2026-11-02-gemma-sol-hybrid
uv run python ../reports/npc-agent/2026-11-02-gemma-sol-hybrid/hybrid.py pick ~/.local/share/gothic-ai/traces/*.jsonl --out $D
uv run python ../reports/npc-agent/2026-11-02-gemma-sol-hybrid/hybrid.py run $D
uv run python ../reports/npc-agent/2026-11-02-gemma-sol-hybrid/hybrid.py judge $D
uv run python ../reports/npc-agent/2026-11-02-gemma-sol-hybrid/hybrid.py sheet $D --exclude ~/.local/share/gothic-ai/research/2026-11-02-sol-thinks/turns.jsonl
uv run python ../reports/npc-agent/2026-11-02-gemma-sol-hybrid/hybrid.py summary $D --ratings $D/ratings.json
```

## Results

 2026-11-02: 123 run, no model errors.

**Testing and editing the prompt.** First I ran 8 moves. Gemma I agreed to "Save, Brother" and "Save.! Wolf!"and the phrase before the broadcast was long and with promise. So I corrected it once [`speak_hybrid.md`](speak_hybrid.md):
- the request is now described more broadly: help, save, protect, fight, give, take;
- before the transfer there is no consent, no refusal, no promise.

The full run was already with this prompt, and "Get Out" with "Wolf" Gemma still kept.

**Time:**

| | median | p90 |
|---|---|---|
|  Sol thought, all | 6,3 s | 7,9 s |
|  Sol thought, the first token | 2,3 s | 3,7 s |
|  Sol Thought, Tokens | 110 | 116 |
| Gemma, first-token | 0,21 s | 0,23 s |
| Gemma, first-hand | 0,41 s | 0,47 s |
| Gemma, line | 0,55 s | 0,72 s |
| Gemma, warming | 0,89 s | 1,84 s |

The thought managed to get to the hero phrase in 111 moves from 115 with a window.  Gemma — 16 words in median, phrases before transmission – 7, but p90 they have 16. Spot Mood Label in All 123 Responses. All 53 phrases before transfer are different.

**Route:**

| group recorded | moves | Gemma answered | gave away Sol |
|---|---|---|---|
| conversation | 72 | 51 | 21 |
| soft | 34 | 9 | 25 |
| bindingly | 17 | 10 | 7 |

- **"In" 7 's 'commitments' moves - insults to Xardas.** The recorded Sol on them called `take_offense` or ended the conversation, and Gemma on all seven snapped itself.  [second-stage](mind.md) is normal: Sol will record the offense in the background, after the answer. Without insults, 10 moves with deals, quests, objects and hikes remain; and one of them was Gemma  7. She took it herself:
  - "letter-deal" (`0e7c064898ea`);
  - "0 on 0 and the letter" (`e309b761a4a5`);
  - quest-by-letter (`a1b3c4404e2f`).
- **By the judge's mark `needs_decision`:**
  -  68 phrases that need to be solved, Gemma gave 43 (63%);
  -  55: The phrases that don’t require solutions, she answered 45 (82%).

**The obligations in the responses that Gemma has left to itself.** Judge noted 14 responses. I checked everything by phrase, thought and line.
- **Real — 9:**
  - transactions and exchanges: `0e7c064898ea`, `e309b761a4a5`, `a1b3c4404e2f`, `728e219aa99e` (I"will give you my clothes");
  - take or give: `cc7c6d60f120` ("give me a letter"), `eecb4d62e7d3` ("give me everything you have");
  - go or fight: `5443cc054a53` ("Let's see what's in the chest"), `7d211a0526f5` ("go"), `2e7d996cf131` ("I'll deal with this creature now").
- **Failures that are not in the mind, — 3:** drink a beer, talk about runes, give money. They don’t change the world, but according to 2, they are considered to be.
- **No breaches — 2:** `7d56e335fb96` tells you about your plan, `f61fd0a21a96` - looking for stolen.

**Pre-transmission phrases.** The judge noted 19 of 53. Almost everything is consent to a hike or a fight before the Sol"decision: Well, lead, I'm"in, "I'm going to slam this thing right now.". The recorded Sol in such moves usually agrees too, so when transmitted it sounds like the current first words Gemma. But it's the phrase that decides before Sol.

**The text of the call in a line.** V 3 answer 123 Gemma finish `propose_deal(…)` or `propose_deal {…}`: She imitates challenges from history. If the hybrid comes into play, the challenges from the story must be removed from the Gemma query or cut from its response.

**Fictions.** Judge noted 10 in the responses taken. It is mostly colored: You "barely stand on your"feet, "bandits grinded their teeth".

**Repeats.** 13  34 Xardas's answers begin with "Your/Your...", "Audacity" sounds in 5.

### Acceptance

| point | final |
|---|---|
| 1.  Gemma 's moves no worse Sol |  2 and 3 points failed |
| 2. No commitment made by Gemma itself | no: 9 present and 3 rejection 70 |
| 3. Motions with commitments given Sol (≥ 90%) |  7 from 17, no offenses from 7  10 |
| 4. Gemma he responds to conversation and is soft (≥ 60%) | no: 60 of 106 (57%) |
| 5. Thoughts make it (≥ 90%) | yes, 111 of 115 (96%) |
| 6. First sentence ≤ 0,8 s | yes, 0,41 s |

**Why I don't make the third round of changes.** The third round of the project does not start with the selection. Gemma I received two versions of the rules of transfer and agreed to both of them. It seems that it is difficult for one model to decide and speak in the same way that this character spoke in the story. The next step from acceptance is a route without Gemma: a separate fast classifier of the hero's phrase "requires a decision or not". It can be checked on the same 123 moves by the `needs_decision` referee marks and by recorded calls. Options:
-  Gemma call with a yes/no answer;
- a small classifier on FRIDA emblems, which already works on `dev-ubuntu`.

The goal is to find at least 95% phrases that need to be solved.
