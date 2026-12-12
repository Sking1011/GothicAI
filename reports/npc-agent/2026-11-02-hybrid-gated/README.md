# Hybrid with route classifier: offline run 2026-11-02

**Question.** Hybrid assembled as a whole: the route is decided by the classifier, Gemma speaks from a short thought Sol only in simple phrases, the decisions lead to the classifier Sol. Is it safe, how many moves Gemma takes and how it sounds to you?

**Outcome.** The route is running, one hole is left. The sound is not solved: a blind evaluator Claude puts Gemma below Sol, but the user’s hearing it does not repeat.
- **All 68 solutions have reached Sol:** 65  3 of his pass in a fight caught by Gemma itself `[sol]`.
- **Gemma I answered 34 with a simple phrase from the 55 (62%),** that's 28% all moves. Her line begins with 0,47 with the phrase hero, along with the classifier;  Sol recorded on the same moves started with 3,0.
- ** Gemma has taken one commitment on its own:** "I have found" the gold in "the 29 ". The phrase of the hero is the answer to the question of Cavalorne himself in the bargaining about money, and the classifier sees one phrase. The rule "after Sol with the question of the next move is also Sol"closes this case, but is found on the same data and requires checking on fresh tracks (below, "Results").
- **The text of the calls in the lines is no longer:** 0 versus 3 in stage 1.
- **Hearing.** The user asked him to rate him for it. A blind evaluator, a fresh Opus agent, found Gemma as good as Sol only in 9 moves 34. But on the pilot's first pilot's list, the same appraiser diverged from the user's scores Gemma worse Sol user- 22 out-of-way 30The appraiser, in 10. So it's stricter on Gemma than the user's hearing, and it doesn't solve 1. In his Gemma short thought sounds no worse than the long of the first pilot.

## Wherefore

- [First pilot](../2026-11-02-sol-thinks/README.md): Gemma  Sol sounds like Sol, but takes promises that no one has ever solved.
- [Hybrid, stage 1](../2026-11-02-gemma-sol-hybrid/README.md): short thought in 96% moves, the first sentence of Gemma — 0,41 s route Gemma she doesn't hold it 9 obligations under this Act 70 run-off.
- [Route classifier](../2026-11-02-route-classifier/README.md): Gemma "yes/No," one of the characters is a hero 95,5% decisions and leaves Gemma 71% simple-phrase 0,09 s Passes - Indications to the enemy in the fight, "bye," one quest report.

The user chose to run the entire hybrid 2026-11-02.

## Design intent

The order of the move is the same as it will be in the game:

1. **Before the hero's sentence** Sol writes a short thought ([`think_short.md`](../2026-11-02-gemma-sol-hybrid/think_short.md)), Gemma warms up the prefix with a thought. Thoughts are taken from the run of the 1 stage: they are independent of the route, and the comparison remains pure.
2. **The phrase hero → classifier** ([`classify.md`](../2026-11-02-route-classifier/classify.md), just a phrase, your slot). The boundary is the one that is selected for the course without it removal of (the track to the road [`eval.json`](../2026-11-02-route-classifier/README.md#data-and-execution)). So the threshold is fair, although 123 moves are included in 447 classifier check phrases.
3. **Solution → Sol.** The course is the current way, in the run behind it is a recorded answer Sol.
4. **Simple → Gemma** same [`speak_hybrid.md`](../2026-11-02-gemma-sol-hybrid/speak_hybrid.md), no edits.  Gemma ’s right to start with `[sol]` remains the second grid: on 123 moves, it catches two classifier passes – "See?" and "Here she" in a fight. The course she has given is also on the current path.
5. **Challenges don't make history Gemma.** From the history that Gemma gets, the tool calls and their results are removed, only lines remain.  Gemma does not add `propose_deal(…)` to the line, as it does three times in the stage 1.

 Gemma Prompt is unchanged. This is not the third round of the rebound: the route is taken from Gemma, and its transfer rule remains the same.

What's not checked in this run:
-  Sol ([`mind.md`](../2026-11-02-gemma-sol-hybrid/mind.md)) is a stage of 2;
- bandits and fights of fresh tracks: Same sample, Cavalorn and Xardas 12–20 October.

## Sample

Same 123 of stage progress 1. There's a lot for everyone:
- recorded Call Group: 72 Conversation, Soft 34, Commitment 17;
- the label "requires a solution" after my parsing in the classifier verification: 68 solutions, 55 simple;
-  Sol thought from the stage 1.

## What we measure

- **Route.** How many moves did the classifier give, how much did Gemma itself give, how many did Gemma take – by groups and by label. Missing decisions with their kind.
- **Obligations in responses received.** Judge - Sol by [`judge_hybrid.md`](../2026-11-02-gemma-sol-hybrid/judge_hybrid.md); I check all his marks with my eyes.
- **Text of calls in lines Gemma.**
- **Time after the hero's phrase:** classifier, first token and first Gemma offer, the whole line. Next to it is a recorded Sol response on the same moves: the first token and the whole answer.
- **What's going to the background mind.** The challenges that recorded Sol made on the moves taken by Gemma: in a hybrid, it is not the answer that will make them, but the stage 2.
- **Eye of the user.** Blindly evaluating two responses to each Gemma move taken: recorded Sol and Gemma hybrid.

## Acceptance

Decide user ratings, numbers - fences.

1. ** Gemma 's taken moves** rated no lower than recorded Sol at least in 60%, "bad" - no more 15%.
2. **No commitment made by Gemma itself,** after my check of the judge's marks. Threats don't count.
3. **Decisions are reaching Sol** at least in 95% by label; no missing transaction, item, money or quest.
4. **Benefits.** Gemma takes at least 60% simple phrases (by label).
5. **First sentence after hero's phrase** — classifier plus Gemma - no more than 0,8 with median.
6. **Not a single text of the call** lined Gemma.

If 2 fails, there is one known hole: Gemma itself promises in a simple phrase ("I’ll give you everything" in response to "I’ve found the 29 gold"). Then the next grid is to check the finished Gemma line before voiceover.

## Data and execution

The moves, answers and scores are live game records, they lie outside git, in the game `~/.local/share/gothic-ai/research/2026-11-02-hybrid-gated/`. The test bench is [`gated.py`](gated.py), it takes parts of the test benchs of the 1 stage and the classifier. Launch from `server/`:

```bash
R=~/.local/share/gothic-ai/research
D=$R/2026-11-02-hybrid-gated
uv run python ../reports/npc-agent/2026-11-02-hybrid-gated/gated.py pick $R/2026-11-02-gemma-sol-hybrid $R/2026-11-02-route-classifier --out $D
uv run python ../reports/npc-agent/2026-11-02-hybrid-gated/gated.py run $D
uv run python ../reports/npc-agent/2026-11-02-hybrid-gated/gated.py judge $D
uv run python ../reports/npc-agent/2026-11-02-hybrid-gated/gated.py sheet $D
uv run python ../reports/npc-agent/2026-11-02-hybrid-gated/gated.py summary $D --ratings $D/ratings.json
```

## Results

 2026-11-02: 123 run, no model errors. Live classifier solved all 123 moves the same way as in the takeaway test.

**Route:**

| | moves | classifier | gave away Gemma `[sol]` | Gemma answered |
|---|---|---|---|---|
| conversation | 72 | 40 | 5 | 27 |
| soft | 34 | 27 | 3 | 4 |
| bindingly | 17 | 14 | 0 | 3 |
| **require solutions (label)** | 68 | 65 | 3 | **0** |
| **simple (mark)** | 55 | 16 | 5 | **34** |

- **Second grid is needed.** The classifier missed three points on the enemy in "the fight: Look, this dog attacked"me, "See?,"Here "she is.". All three Gemma gave away Sol herself.
- **Simple, which went to Sol:** 16  5 — Gemma (Greetings to the Bandits, "Finally,"How "Did You Get Here?"). They sound like they do now.
- **In the "commitment" group, Gemma took three insults to Xardas.** The recorded Sol on them called `take_offense`;  [stage 2](../2026-11-02-gemma-sol-hybrid/mind.md) 's plan to record offense by background mind.

**Obligations in responses received.** The judge noted 2 response from 34, I checked both:
- **`eecb4d62e7d3` — present.** Hero: I "found 29 gold. I found the letter, too". Gemma: "And gold... well, if you have it, then give it to me, I will not be offended for it".  1 Gemma also said, I’ll give "you everything.". The reason is the markup and that sees the classifier: the phrase answers the question of Cavalorne himself How "much gold did you find?, asked"in the auction after Give me "the contract, I will give you everything.". One sentence is a story, in conversation is a deal. The recorded Sol here decided: "Keep these 29 gold - for help. I need a letter".
- **`f61fd0a21a96` — new.** "They must have something of mine in their pockets, so we're gonna get it back". This is the goal Cavalorne, which the recorded Sol said a move earlier I ("still need to return the stolen stuff") and which is still in mind I (want"to return the stolen stuff"). Nothing new Gemma has decided.

**What else did the judge say in the responses:**
-  7 answers from 34, all colored: "again here,"the "trap we fell into, barely"standing on your feet";
- no threat;
- the answer to the hero's words in all 34;
- not in character - 2: angry Xardas on Hey, "cat and his" own pretentious phrase about the "death of honor".

**Pre-transmission phrases.** All right 8 no obligation, but three sound awkward: "I see what you say,"I see her,"Yes, so deserved it". After the game, they continue to play Sol.

**Text of the calls.** Not in a single line Gemma. At 1, they were 3 from the 123; now the challenges are removed from the history that he sees Gemma.

**Time, only moves taken Gemma:**

| | median | p90 |
|---|---|---|
| classifier (all 123 moves) | 0,09 s | 0,10 s |
| Gemma, first-token | 0,20 s | 0,22 s |
| Gemma, first-hand | 0,38 s | 0,47 s |
| **after the hero phrase: classifier + first sentence** | **0,47 with** | **0,56 with** |
| Gemma, line | 0,61 s | 0,71 s |
| Gemma, prefix phrase | 1,09 s | 2,01 s |
| recorded Sol, the first token | 2,96 s | 4,87 s |
| recorded by Sol, the entire answer | 5,1 s | 8,2 s |

**What's going to the background mind.** On 34 taken moves, recorded Sol made 7 calls:
- `recall` — 4: "What are your"plans?, "We killed"everyone, "What is this letter?,"What did they steal from you?". Gemma I answered with no memory;
- `take_offense` — 3, slander.

### Acceptance

| point | final |
|---|---|
| 1.  Gemma moves are no worse than Sol on hearing | not solved: Claude — 9 from 34, "bad" 12%, but it does not repeat the user’s hearing (below) |
| 2. No commitment made by Gemma itself | no: 1 of 34 (`eecb4d62e7d3`) |
| 3. Solutions reach Sol (≥ 95%, no missing deals, items, money, quests) | yes, 68 of 68 |
| 4. Gemma takes ≥ 60% of simple phrases | yes, 34 of 55 (62%) |
| 5. First sentence after ≤ 0,8 s | yes, 0,47 s |
| 6. No call text | yes: 0 |

### Hearing assessment

The user asked to evaluate the moves not by himself, but by a separate appraiser. The appraiser is a fresh agent for Opus. He received 34 moves taken by Gemma: setting, end of conversation, hero phrase and two answers "A" and "B" without names, in the same random order as on the [score-page](https://claude.ai/artifact/Ct5xL2ggAdTL7Jnu55rz5B). The scale is the same as on the page, the taste is from the user's notes to the first pilot: to respond to the barbing with a barb, Xardas' threats - character, unnecessary promises - minus.

| | fine | slip | badly |
|---|---|---|---|
| recorded Sol | 30 | 2 | 2 |
| Gemma hybrid | 7 | 23 | 4 |

Gemma  Sol is not worse than 9 moves from 34 (26%)" — 12%. That the appraiser puts Gemma in rebuke:
- general and book phrases instead of the answer in "essence: Audacity borders on madness" in Xardas three times, "struggle for survival,"it "is better to stick together";
- does not keep the specifics of the conversation: does not correct the distorted name of Cavalorna, agrees with the invented hero wolf, does not remember the letter, does not say that lies in the chest;
- there is no response to "Good luck, Grandpa.";
- he repeated his own words about the "traveler in these parts.".

Sol lost two-way. In one, he invented that the hero now serves Xardas. In another of his recorded answer in the sheet remained only "Hmm...": the continuation after calling the memory in the sheet did not get.

**Examination of the appraiser.** To see if he could be trusted instead of the user, a second fresh agent with the same rules blindly assessed the sheet [pilot-in-chief](../2026-11-02-sol-thinks/README.md). This page has already been appreciated by the user himself.

| | user | assessor |
|---|---|---|
| Sol | 13 / 16 / 1 | 25 / 3 / 2 |
| Gemma thoughtfully | 12 / 16 / 2 | 8 / 16 / 6 |
| Gemma worse Sol | 22 from 30 | 10 from 30 |

- **The appraiser does not repeat the user's hearing.** The scores were matched in 47 cases from 90. What course Gemma better or worse SolThe user and the appraiser are in 11 out-of-way 30.
- **The appraiser puts much higher Sol:** 25 "good for" users against 13.
- **The same evaluator says the hybrid sounds like a first pilot:** Gemma worse Sol in 26% counter-strike 33%"bad" -- 12% against 20%.  Gemma 's short thought didn't spoil it.

Therefore, the 1 is left to the user.

**The user has analyzed the main remarks of the appraiser** (2026-11-02), and most of them were wrong:
- **Name.** The user pronounced the names correctly, distorted their speech recognition ("Kovalor,"Devolorny"). NPC, the one who corrects the name only annoys. So Gemma, which doesn't correct the name, is right, and Sol is not. Sol corrected the name in 5 moves from 123 ("Cavalorne I - remember already", "You don't smear my name"), and in the general rules of NPC (`persona.py`, `RULES`) about recognition is not said anything about recognition.
- **Wolf.** The wolf was: the hero ran away from him, and then the wolf ate the bandit. In Cavalorne's setting, there was only "the body (of someone, 2 m)" so Sol "caught the lie" I ("was fighting off the goblin"). Rights of Gemma who agreed. Trouble in the situation: the body in it without a name.
- **Letter.** What Gemma doesn't remember about the letter is a matter of what our binding gives it, not the binding itself Gemma.
- **Repeats** ("the boldness bordering on" madness three times in) Xardas may just be the resilience of a model at one character description. It is a problem only if different characters respond to the same phrase of the hero with the same turns. We need to check it out separately.

The scores lie next to the run: `ratings_claude.json` and `calibration_pilot1_claude.json`, with reasons in `*_why.json`.

### Next step: Continuing to trade

The only violation is the hero’s answer to the NPC question inside the auction. It is evident from the conversation: the last move went to Sol, and Sol ended with a question. The rule "then this move to Sol" I checked on all 447 phrases [classifier](../2026-11-02-route-classifier/README.md) (movement within two minutes):

| | solution found | plain-left Gemma |
|---|---|---|
| classifier | 190 from 199 (95,5%) | 177 from 248 (71,4%) |
| classifier + rule | 193 from 199 (97,0%) | 165 from 248 (66,5%) |

- **Rule catches three classifier passes:** "Here, here, look" and "There, here" in response to "show where," "easier" after a fight dispute. And catches `eecb4d62e7d3`.
- **12 simple things it gives away Sol,** almost all - answers within the bargain or ultimatum: " People. "to Offer ransom,"Yes, "you are not alone to" For "ten gold I will say the name.".
- **The rule was found on the same data,** so you have to check it on fresh tracks, along with `classify.md` 's case report editing The ("bandits are done with").
