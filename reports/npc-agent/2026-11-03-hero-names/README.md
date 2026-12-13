# Hero Names to Models 2026-11-03

**Question.** Speech recognition spells names with error: "Covalorn, "Sardas,"Braga". The user pronounces them correctly (decision 2026-11-02). Rule in `RULES` (#776) prohibits NPC pronounce. But the distorted name still reaches the models and records:
- up to Sol, Gemma and mind;
-  NPC, witnesses and journal;
- before seeking knowledge about people (`lore.py`): "Lord Hagin" fails to find Hagen.

Recorded Sol up to #776 corrected the name, and the mind v2 he wrote it down as "a hero confused his name." 16 once. Can you replace a distorted name with the correct one in the text of the phrase without spoiling anything?

## Study

**What's the matter.** 447 different phrases of the hero from 7 live tracks (the same as the one in the [route-classifier](../2026-11-02-route-classifier/README.md)). I marked them myself and found 23 distorted names (two of them I found a metering test bench, I missed them on the first pass):
- **16 circulating** — a separate word between commas or at the edge of the "phrase: Kovalorn,"hit "him,"Sardas., "Braga,"what "..., Cavalor,"...,"Qualorn., "Cavalor,"..., "Kovalorn?";
- **7 phrase:**
  - "I will say"Braga, ask Braga,"Lord Hagin," one consonant letter;
  - "my friend Kavaloren,"This is"Cavaloren, "Noble Cavalor" is an extra or lost letter;
  - "axardos released me -" two mistakes.

**How other projects handle this.**
- Voice assistants correct names after recognition: compare a word with a list of names by sound or letters.
- The main problem is false corrections, and there are more of them the longer the list ([DANCER, 2024](https://arxiv.org/pdf/2403.17645.pdf)). This list is taken from context, such as user contacts ([EMNLP 2019](https://preview.aclanthology.org/author-url/D19-3011.pdf)).
- DANCER adds a Failure Step: A correction is not made if it is not well consistent with the recognized.
- We already have the clues to the names (`_asr_name_hints`), but the errors remain.

**What does our code do.** `talk.py` already recognizes the distorted name (`named`, `name_edits`), but only to select the addressee:
- **The usual admission - inside the phrase.** One consonant letter (a/o, e/i, d/s, d/t...) in the name from 5 letters, any case.
- **Admission "as could be heard" – only in the appeal:**
  - in the name of 4 letters - a consonant letter;
  -  5–7 letters in the name - one error;
  - longer-term.

The text of the phrase code does not change, so then everything sees the distorted name.

**Measurement of false corrections.** Both tolerances are validated on all original dialog texts (`story.json`, 207 thousand words) vs. 168 parts of character names. Words that exactly matched a name were not considered:
- **routine**  69 is wrong for 207 thousand words, and almost all are the same name in another spelling: "Andre" → Andre, "Caragon" → Coragon, "Khalid" → Khaled. There are two true misses: "hip" → Pedro (1 times) and "Wolf" → Woolf (12 times, Wolf is another person without a card);
- **allowance of "How You Could Hear" Outside of the Room** wrong 2661 word-- 1,3% all words: "city →" Garad, orcs "→" Bork, master → "Buster," magic → "Maria," hands → Ruga, "except" for Thunder "→" Thunder →. This confirms the `named` rule: inside a phrase, a similar word is a common word.

## Design intent

Immediately after selecting the addressee (`hear`), the code replaces the distorted name with the correct one. The corrected text is seen by all:
- echo player-screen;
- journal, memory and witnesses;
- planner;
- Sol, Gemma mind.

The recognized text remains in the `heard` field of the log entry and in the server log.

The word is replaced in two cases:
1. **Address** to the one who is near and hears the name (as the addressee, up to 40)m: admission "how could I hear".
2. **Mention** any known code person - character cards, names from `lore.json`, people nearby: only normal admission.

Words are not replaced:
- if it is already someone's name, at least in case form;
- if the name is common: "Guardian", "Guardian", names from `lore.COMMON_NAMES` and names that carry multiple cards;
- if it is an appeal without a "name:"master, "brother,"friend".  `_ADDRESS` list is replenished with spoken words from live phrases.

**How to replace.** The basis of the name is from the card, the case ending is from the "said" word: "Haghina"→ Hagenu," "Sardas →"Xardas, Cavalor" "→ Cavalorne". Register of the first letter - as in the name.

**What won't happen.** Error like "Kavaloren" inside the phrase and "Axardos" this rule will not fix: they need a security clearance, which in ordinary words is wrong in 1,3% cases. 4  23 stays as is.

**Famous miss.** Some people in the world don't have a card. If such a person is not around, his name may go to a similar name with a card: "Wolf" becomes "Wulf". In the game's lyrics, it's 12 words from 207 thousand. There is no such thing next to Wolff: then his name is known from the list of people around him.

Disable switch — `--no-name-fix`.

## Acceptance

1. **On 447 the living phrases have been corrected 19 there are distorted names that the rule should correct, and there is no wrong replacement.** The people next to you in this measurement are the people you spoke to on the same track within 10 minutes.
2. **On the texts of the original dialogues** no more than 1 is replaced by 1000.
3. **Tests `test_talk.py`.**
   - Must be corrected: "Kovalorn, hit him,"Sardas.,"I "will tell"Braga, "Lord Hagin,"Cavalorom, …".
   - Must remain as is: "Hi, bro", "Hello, bandits!", "in the city", "Yes, master.", "except for him", exact names in any case, input from the keyboard without errors; "Wolf,"with Wolf near.
4. **One scenario e2e** the name of the application (`m5e`) is.

## Results

Code: `fix_names` and `TalkDesk.hear` ([talk.py](../../../server/src/gothic_ai/talk.py)) call, `--no-name-fix` switch to `cli.py`; wrote Codex on brief. Stand - [`names.py`](names.py), markup — [`labels.json`](labels.json). Launch from `server/`:

```bash
uv run python ../reports/npc-agent/2026-11-03-hero-names/names.py live ~/.local/share/gothic-ai/research/2026-11-02-route-classifier/turns.jsonl ../reports/npc-agent/2026-11-03-hero-names/labels.json
uv run python ../reports/npc-agent/2026-11-03-hero-names/names.py corpus ~/.local/share/gothic-ai/story.json
```

| point | final |
|---|---|
| 1. Live phrases: corrected/incorrect substitutions | 19 from 19 / 0; expected 4 misses ("Cavaloren" ×2, "noble cavalier", "Axardos") untouched |
| 2. Game lyrics: 1000 word substitution | 0,33 (69  207 thousand). 55 — the same name in another ("spelling" Andre "→"Andre, "Caragon,"Khalid,")infidels 14: "Wolf" → "Wolf" × 13, "thigh" → "Pedro" |
| 3. Tests `test_talk.py` | pass, all choices `check.py` — 2657 passed |
| 4. e2e `m5e` | passed on Ryzen: all 9 points of `done`, addressee by name and response on the move - as before |

**Time.** `fix_names`  6 ms per phrase on the median, 17 ms in 90% and 51 ms in the worst of 447 – once per hero phrase.

**Famous revue miss.** The word-conversion "Orki, ..." will become "Borki, ...", if near Bork: the address is valid recognition tolerance. The same admission had previously chosen Borka as the addressee of such a phrase. Bork is in the port quarter of Khorinis, there are no orcs there.
