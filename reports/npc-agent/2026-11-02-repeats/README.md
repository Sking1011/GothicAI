# Repeats of turns in different characters: offline check 2026-11-02

**Question.** Do different characters respond to the same phrase of the hero in the same turns? If so, it’s a model’s problem: the characters merge into one voice. If the turn is repeated in only one character ("audacity borders on madness" three times in Xardas), it may just be the stability of the model in one character description. So the user asked the question.

**Outcome.** In hybrid trouble is not, Gemma without thought – there is.
- **Gemma according to the Sol (hybrid)** repeats other people's turns at the Sol: 1,9–3,6% responses coincide with an unrelated character on the same phrase Sol — 2,5%. Stamps for three or more characters – 3 Sol — 2.
- **Gemma thoughtlessly** he says the model's stamps. "You dare talk to me like that," different 6 characters said to different 5 characters in different phrases it included Lothar in response to "You're good," and the guard in response to "Damn, you're so handsome." "Absolutely lost fear" - 4 character, threats ...until "I'm not sure.…" — 6. Stamps for three or more characters – 18, total turnovers — 3,8–4,2%. In live tracks, this stamp is not: whole lines without the thought of Gemma in the game now does not speak.
- **Repeats inside the character**  Sol has the most: 35 turns, spoken by one character for three or more phrases ("upper quarter" at the guard at the gate - 7 times). This is the stability of character, as the user intended.
- **Along the way:**  Gemma tagged `[sol]` 128 responses from 360 to simple phrases, but almost always answered the whole sentence. This is what most people do (31 from 36), bandit (32 from 36) and Cavalorne in a fight (24 from 36).

## Wherefore

V [classifier-hybrid](../2026-11-02-hybrid-gated/README.md) blind-appraiser Gemma c reproach repeats: Xardas three times "audacity borders on madness / recklessness", at the stage 1 — 13 xardas's answers 34 it started with "Your/Your…". The user objected: one character with the same description is not necessarily a trouble, but if different characters say the same thing – trouble.

## How others measure it

- **Diversity of text:** distinct-n (the proportion of different n-grams) and self-BLEU (similarities of responses to each other). These are total numbers, they don't show what turn is repeated.
- **Model stamps ("slop"):** rate lists that the model inserts more often than people, search for n-gram frequency in a large number of answers to different tasks. The same technique is useful here: the general turnover that appears in many characters is the stamp of the model, not the character.
- **Pitfalls:**
  - similar answers are expected for one phrase of the hero ("Thank you" → "Not for anything"), so you need to count turns of several words, not individual words;
  - similar characters (three bandits, two guards) are entitled to speak similarly, they are considered separately;
  - one response to a pair is noise, so Gemma responds several times.

## What our tools do

- The tracks have recorded instructions and settings for 11 characters: Cavalorne, Xardas, three bandits (`BDT_1013`–`1015`), Kantar, Greg, two guards (`MIL_310`, `MIL_305`), Lothar, a city dweller (`VLK_451`).
- The hybrid test benchs can call Sol after thought ([`think_short.md`](../2026-11-02-gemma-sol-hybrid/think_short.md)) and Gemma with thought ([`speak_hybrid.md`](../2026-11-02-gemma-sol-hybrid/speak_hybrid.md)), and `pilot.measure` can call any of them according to recorded instructions.

## Design intent

**Characters — 10:** Cavalorne, Xardas, gangsters `BDT_1013` and `BDT_1015`, Kantar, Greg, guards `MIL_310` and `MIL_305`, Lothar, citizen `VLK_451`. Couples: Two bandits and two guards. Each takes the written instructions and the environment from his turn, the conversation is empty - the beginning of the meeting. The answer depends only on the character and his position.

**The hero's phrases - 12, all without a solution** (they're Gemma and they're hybrid), [`phrases.txt`](phrases.txt):
- quotes: Hey, "cat.,"Hello, "dog., Good"luck, "Grandpa.,"What "are you, deaf??";
- welcome: "Hello!,"Good as life is!?";
- questions: "What are you doing here?,"What "are your plans?,"Tell "me about yourself.";
- praise and gratitude: "Thank you.,"You’re good.,"Damn, you’re so handsome."

**Who answers? Three options:**
- `sol` — Sol instructions and environments, like in the game now;
- `gemma` — Gemma with the same instructions and setting, without thought;
- `hybrid` — Gemma  Sol is like a hybrid. The thought is written one on the character, before the phrase of the hero.

Sol responds once to a pair of "character-phrase", Gemma – three times. The comparison of options is based on the first answer;  Gemma 's three responses show how resilient her response is.

## What we measure

Words in lower case, without mood labels. Turnover - three words in a row, except three of one official words.
- **Total turnover per sentence:** the proportion of answers that have a turn on the same phrase by at least one other character. Separately - with and without taking into account related couples.
- **Stamps:** turnovers that have said at least three different characters to any phrase, with the number of characters and responses.
- **His character replays:** the words that one character said in at least three different phrases.
- Eyes - all general turns: a stamp is or a natural response to the phrase nothing ("for nothing").

## Acceptance

It's a test, not a correction, so acceptance is a way to decide if there's a problem:
- **The model's trouble**, if Gemma (`gemma` or `hybrid`) has significantly more total turnovers per phrase between unrelated characters than Sol, or if it has stamps that say at least three unrelated characters and that do not follow from the character’s phrase itself.
- **No problem**, if the total turnover of Gemma is at the level of Sol, and the repetitions are kept inside the same character.
- If there is a problem, the next step is to understand where the stamp comes from: from thought (`hybrid` vs. `gemma`), from the general rules of the characters or from the model itself.

## Data and execution

The answers are outside git, in `~/.local/share/gothic-ai/research/2026-11-02-repeats/`. Stand - [`repeats.py`](repeats.py), launch from `server/`:

```bash
D=~/.local/share/gothic-ai/research/2026-11-02-repeats
uv run python ../reports/npc-agent/2026-11-02-repeats/repeats.py pick ~/.local/share/gothic-ai/traces/*.jsonl ~/.local/share/gothic-ai/research/2026-11-02-route-classifier/traces-ryzen/*.jsonl --out $D
uv run python ../reports/npc-agent/2026-11-02-repeats/repeats.py think $D
uv run python ../reports/npc-agent/2026-11-02-repeats/repeats.py run $D
uv run python ../reports/npc-agent/2026-11-02-repeats/repeats.py summary $D
```

## Results

 2026-11-02: 10 thoughts Sol, 120 responses Sol,  360 Gemma answers without thought or thought. No model errors, no blank answers. Five of the ten characters in the tracks had no move at the beginning of the meeting: for them the last move with his environment is taken, the conversation is not transmitted before him (for Cavalorne this is a fight with goblins).

**General turnovers with unrelated characters on the same phrase:**

| | general-circulation | matching-ups with strangers | words in response, median | stamps (≥ 3 of the kind) |
|---|---|---|---|---|
| Sol | 27,5% | 2,5% | 20,5 | 2 |
| Gemma thoughtlessly, answers 1 / 2 / 3 | 40 / 40 / 31% | 4,2 / 3,8 / 3,8% | 21 | 18 |
| Gemma thoughtfully, the answers 1 / 2 / 3 | 13 / 24 / 14% | 2,0 / 3,6 / 1,9% | 13,5 | 3 |

The hybrid answers are shorter, so the main column is the fraction of revolutions: it does not depend on the length.

**Stamps.**  Sol has both stamps from the hero’s phrase: You’re "not a cat,"You’re "not a dog".  Gemma without a thought has pattern patterns unrelated to the phrase:
- "You dare to talk to me like that. –" Cavalorne, Kantar, the city guard, the guard at the gate, Lothar; "Hey, Dog, Good"luck, Grandpa,"Hey, Cat,"but also "You're" (Good) Lotar "and Hell, you're so" (handsome city guard);
- "I lost my fear –" the bandit, two guards, a citizen;
- "…until I Decided/Kicked/Called" - Six Characters;
- "you look like a human being, you look like"a "human being, you don't think you're"talking like a human being…".

 Gemma has a thought of "what are you doing here" (a bandit, a guard at the gate, Greg – to questions about business) and threats "... until I..." from the guards, Xardas and Lothar. It is natural for strict characters to be prickly.

**Repeats of their own** (A turn of speech spoken by one character for three or more phrases):
- Sol — 35: "in the upper quarter" at the guard at the gate on 7 phrases, "I know, I can tell you" from the bandit, "you are going to the city" from Greg. The character is holding on to his cause;
- Gemma  22: "You dare to turn" in Lothar, "if you do not want" in the bandit;
- Gemma  7: "You dare to call me" in Lothar, "throw you out of here" at the guard at the gate.

**Sustainability Gemma.** Three responses to the same pair of "characters-phrases" almost do not coincide in turnover: the median of the Jacquard coefficient - 0,03 without thought and 0,04 in thought. So Gemma doesn't learn the answer to the same input. "Buddiness borders on madness" three times in Xardas in the hybrid -- its characteristic turn in different responses, like "upper quarter" at the guard at the gate in the answers Sol.

**Live trails.** "You dare talk to me like that" never appears in recorded conversations. "Absolutely lost fear" - once at Kantar and Cavalorne. Whole lines without a thought Gemma in the game now does not speak: her first words - up to eight words with its prompt.

**Along the way, the mark `[sol]`.** In the hybrid, Gemma started with `[sol]` 128 responses from 360, although all the phrases are simple and almost always, he said in full "[sol] No, it's nothing at all." - "Thank you". This is most often the case in a city dweller (31 from 36),  `BDT_1013` (32 from 36) and Cavalorne in a fight (24 from the 36). In the [classifier](../2026-11-02-hybrid-gated/README.md) Gemma gave 5 easy moves from the 55. In meetings with strangers or in a fight, this second grid works in vain more often and takes away Gemma moves. If the hybrid goes any further, this place needs to be checked on live conversations.

### Acceptance withdrawal

| point | final |
|---|---|
| The problem of the model in the hybrid: the total revolutions are more than that of Sol, or stamps without connection with the phrase |  1,9–3,6% vs. 2,5%, stamps follow from the phrase |
| The problem of the model Gemma without a thought |  18 stamps, "You dare talk to me like that" from 6 characters, including praise for the characters |
| Where did the stamp come from |  Sol thought removes it, the general rules of the characters are the same for all variants |
