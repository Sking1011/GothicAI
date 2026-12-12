# Route Classification: Does the hero's phrase decide something

**Question.** Can a quick classifier before a Gemma response distinguish a hero phrase that requires a NPC decision or action from a simple conversation? It is necessary that he does not miss such phrases and at the same time leaves Gemma most of the simple ones.

**Outcome.**  Gemma answering with one token "yes" or "no" is almost accepted, FRIDA is not.
- **What does Gemma give for one hero phrase:**
  - finds 95,5% phrases that need to be solved;
  - it makes 71% simple;
  - responsible for 0,09 s
- **What she's missing.** Deals, items and money – never. The passes are:
  - indications to the enemy in a ("fight Here it"is, See it?");
  - "Okay, bye";
  - "lighten up";
  - report: "The Bandits Are Over". In fact, this is the surrendering of the quest, and the marker marked it "not the solution".  1 is not strictly enforced here.
- **Hybrid reconciliation.** 8 of the 9 promises that Gemma made in the hybrid, the classifier would have made the Sol. The ninth Gemma gave a simple story to the hero, so the prohibition of promises in the speech prompt is needed with a classifier.

## Rationale

 [hybrid](../2026-11-02-gemma-sol-hybrid/README.md) Gemma decided whether to answer or give the move Sol, and failed:
-  9 from 70 left to herself answers she agreed to;
- transactions and quests were given only in 7 from the 10.

Two versions of the rules in the prompt did not help, so the route is taken in a separate step. The user chose this step 2026-11-02.

## How other projects solve this

- **[semantic-router](https://github.com/aurelio-labs/semantic-router).** The phrase is compared by embedding with examples of each route; it takes milliseconds, the model is not called.
- **[RouteLLM](https://arxiv.org/abs/2406.18665) (LMSYS).** A small trained classifier decides whether a strong model is needed. At nearly the same quality, a strong model receives about half as many requests as the same.
- **Understanding Intent in Dialogue** — classic. A small classifier over embeddings usually works no worse than a question to a large model without examples.
- **Pitfalls:**
  - **Short consents.** "Yes, come" on, without the previous NPC line, you can not understand, so the classifier sees it.
  - **Average accuracy threshold.** He misses rare but important phrases. We set the threshold in full on "the solutions".
  - **Leakage between training and verification.** Similar phrases of a conversation fall into both parts. The check is therefore going with the removal of the whole track.

## What our tools do

- **FRIDA on `dev-ubuntu`** (`gothic-embed`, client — `server/src/gothic_ai/embeddings.py`). The service only knows `query` and `document`I mean, prefixes `search_query:` and `search_document:`;  FRIDA is not an opener for classification. We take `query`, we don't change the service.
- **Gemma 4 12B on llama.cpp.** Same server as for quick lines. The answer "yes" or "no" is worth one token, and the probabilities of the first token can be set a threshold.
- **Sol** phrase-marker judge.

## Data

All moves of the hero from live games - about 450 phrases, all of them NPC:
- 200 five tracks on Mac, including the 123 hybrid;
- 249 two tracks of the user's Ryzen (21 October and 1 November). They're copied to a data folder.

Every move needs a "decision or action label". The decision or action here is a deal or bargain, an item or money, a quest, go, follow the hero or ahead, attack or help in a fight, leave. Insult and taunt are not the solution: Gemma answers them herself, and Sol records the offense in the background.

That's how it works:
- **judge Sol**  [`label.md`](label.md): sees the end of the conversation and the phrase, gives `needs_decision` and the kind of solution;
- **call-up.** There was a world-changing challenge on the move, meaning anything but `recall`, `look`, `where`, `take_offense`, `check_claim` and more `expose_lie`;
- **manual.** Where these two marks diverge, I decide with my eyes. My edits are a separate file.

## Classifiers

1. **Rules** — the words of requests and suggestions: come on, come on, give, take, help, hit, deal, gold.
2. **Gemma, yes or no** ([`classify.md`](classify.md)): at the entrance the last NPC line and the hero phrase. The probability of "yes" on the first token and the time of the request are considered. There's only a phrase option.
3. **FRIDA logistic regression.** At the entrance, the embedding of the lines "NPC: ... / Hero: ...", there is an option only with the phrase. Check with the takeaway of the track: training on six tracks, checking on the seventh.
4. **Combinations:** " at least one of the 2 classifiers and 3.

The threshold of each classifier is selected on the training tracks so that the completeness of the "solutions" is not less than 95%, and is checked on the route taken out.

## Acceptance

1. **Completeness.** The classifier finds at least 95% phrases that require a solution, on the routes taken out. There is no deal, no item, no money, no quest among the passes - I check every pass.
2. **Benefits.**  60% phrases without a decision he leaves Gemma.
3. **Time.** No more than 0,3 s over median. The classifier can be run together with GemmaAnd he won't delay her first sentence (0,41 s).

If no option passes, the route is Sol, and Gemma only speaks the first words as it does now.

## Data and execution

The data is outside git, in `~/.local/share/gothic-ai/research/2026-11-02-route-classifier/`. The test bench is [`route.py`](route.py), its code was written by Codex on the brief. Launch from `server/`:

```bash
D=~/.local/share/gothic-ai/research/2026-11-02-route-classifier
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py collect ~/.local/share/gothic-ai/traces/*.jsonl $D/traces-ryzen/*.jsonl --out $D
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py label $D
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py gold $D --overrides $D/overrides.json
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py gemma $D --variant ctx
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py gemma $D --variant phrase
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py frida $D --variant ctx --embed-url <адрес gothic-embed>
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py frida $D --variant phrase --embed-url <адрес gothic-embed>
uv run python ../reports/npc-agent/2026-11-02-route-classifier/route.py eval $D
```

## Results

Run 2026-11-02:
- **Data.** 447 different phrases of the hero in 11 NPC from 7 tracks: Cavalorn - 189, Xardas - 87, three bandits - 131, the rest — 40. The first words were taken from the first words Gemma. These are the freshest tracks, there are many requests for a fight.
- **Tags.** The Sol marker and recorded calls coincided in 286 phrases, diverged in the 161. I've sorted the discrepancies by hand:
  - **113 the caller saw the solution and there was no call.** Almost always the marker is right: Sol answered with words (refused, negotiated), or the companion was already following the hero or fighting. For the route, it's a solution. The exception is one: "Okay" – the agreement of the hero with the plan of the very NPC.
  - **48 the call was made and the caller did not see the decision.** Almost all of this is greetings, barbs and threats to bandits. On them, Sol on its own initiative changed intent, put an ultimatum or took the thing – according to the plan of [second-stage](../2026-11-02-gemma-sol-hybrid/mind.md) it is the work of the background mind. The real solutions here are 12: answers to the ultimatum, surrendering of the quest, "well, I'm listening" after the paid secret, "what do you have?", an indication of the enemy in the fight.
- **Outcome of markings:** 199 phrases with a solution, 248 without. The edits are in `overrides.json`.

**Classifiers.** All numbers below are on the routes taken: each track is checked by the threshold selected on the other six tracks.

| classifier | completeness | plain-left Gemma | precision | ROC AUC | time, median / p90 |
|---|---|---|---|---|---|
| rules | 59,8% | 91,9% | 85,6% | 0,76 | — |
| Gemma,  NPC and phrase | 95,0% | 68,5% | 70,8% | 0,94 | 0,10 / 0,12 s |
| **Gemma, just a phrase** | **95,5%** | **71,4%** | 72,8% | 0,94 | **0,09 / 0,12 with** |
| FRIDA,  NPC and phrase | 96,0% | 39,9% | 56,2% | 0,85 | 0,13 / 0,23 s |
| FRIDA, just a phrase | 93,5% | 44,0% | 57,2% | 0,89 | 0,04 / 0,09 s |
| Gemma or FRIDA | 99,0% | 32,3% | 54,0% | — | — |

- **Previous NPC Gemma replay doesn’t help.** With her, Gemma even skipped the offer to give the letter: "You don't need this letter.?".
- **FRIDA  450 examples are significantly worse Gemma:** at the same completeness, she leaves herself half as many simple phrases.

** Gemma omissions for one phrase – 9 from 199:**
-  5: "Here, here, look,"Here, "here, See?,"Here "it is,"Here "it is,"Here "it is, Here it is, this dog attacked me.";
- "easy, easy";
- "Okay, bye";
- "Here, look who's here";
- "The bandits are done".

No deals, items and money among the passes.  Gemma ’s case report considers it "not a solution" with complete certainty (probability of "yes" – 0), and this pass does not go away at any threshold.

**If you raise the threshold.** For Gemma, take the average probability of "yes" of the two variants; the threshold is selected from all data, so the estimate is optimistic.

| completeness | plain-left Gemma |
|---|---|
| 95% | 67% |
| 97% | 63% |
| 98% | 52% |
| 99% | 38% |

 97% only keeps enemy indications, "bye," "easier," and quest report.

**Hybrid reconciliation.** On 123 hybrid moves, a classifier of one phrase would give Sol 8 out of 9 promises that Gemma made. The ninth (`eecb4d62e7d3`) is a response to the story "I found a 29 gold letter too, and it is"correctly marked as not "a solution.". Gemma she promised to "give you everything", so the ban on promises in her Prompt is necessary to continue. The moves that the classifier leaves Gemmaamong these 123 — 42Cavalorne and Xardas' conversations are rich in solutions. For all 447 phrases, this is ~40% moves.

### Acceptance

| point | Gemma, just a phrase | FRIDA, phrase |
|---|---|---|
| 1. Completeness ≥ 95%, without missing deals, items, money and quests | nearly: 95,5%; deals, items and money not missed, missing report with "the bandits finished" | almost: 96,0%, but leaves little |
| 2. Simple left behind Gemma ≥ 60% | yes: 71% | no: 40% |
| 3. Time ≤ 0,3 s | yes, 0,09 s | yes, 0,13 s |

**Next steps.**
1. **Check the hybrid entirely on the same 123 moves.** The classifier decides who is responsible. Gemma he speaks in a short thought only where there is no solution; where it is, Sol responds as it is now. Checking the commitment in Gemma responses and the percentage of moves it took.
2. **Add to [`classify.md`](classify.md) a report on the case and the found** ("the bandits are finished,"the "letter found"). You need to check the editing on new tracks: on these 447 phrases it would be adjusted under the pass.
3. ** Gemma phrases before moving** in the hybrid, the 19 cases were agreed upon 53. This is the same problem as the current first words of Gemma, and it needs to be solved separately.
