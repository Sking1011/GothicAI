# Measuring search in memory NPC (`recall`) and choosing embedding model, 2026-11-01

**Question.** How well `MemoryStore.search` finds old NPC lines on request `recall{query}`. Is it enough to correct the search for words or need embedding, and what – for Russian. The reason is the external analysis of the repository: "search for the coincidence of words does not catch semantic connections well".

**Outcome.**
- **Words search works:** in the same words, the current search is almost not wrong.
- **A retelling without common roots it finds in 22 from 50 cases,** usually in a 4–6 location, that is, by accident. BM25 with a Snowball stemmer adds one hit.
- **Embeddings find 36–47 from 50.** The best model on our lines is **FRIDA** (ai-forever, 823 million parameters, MIT): 47 from 50 on the history of one NPC and 45 from 50 on the long mixed.
- **Where to count:** FRIDA — on `dev-ubuntu`, on a video card in bf16, about 1,5 GB of video memory. BM25 stays bypass.
- **If video memory is pathetic:** multilingual-e5-large (1 GB) or USER2-base (0,3 GB, fast and on CPU).

## How Search Works Now

`DialogueManager._recall` ([dialogue.py](../../../server/src/gothic_ai/dialogue.py))  `MemoryStore.search` ([memory.py](../../../server/src/gothic_ai/memory.py)) is called by the lines older than the ones the model already sees. In the hint - to 40 last lines, when overflowing, the older ones fold into a summary, 16 remain verbatim. Search is like this:
- views the last 2000 lines of this NPC in the branch;
- root of the word - the first four letters of a word from three letters (`STEM = 4`);
- line weight – how many query roots are found in its text as a substring;
- he gives the best six and finishes up to six the freshest.

No stop words, weight of rare words not taken into account. (`developer`: "[ New encounter with a hero day-day 1, 08:21]", "[The hero interrupted you; you have said, ...]") and you are looking for a speech. In unloading their 466 from 959 strings.

## Data and set of questions

- **Stories.**  `~/.local/share/gothic-ai/memory.sqlite3` to Mac: 959 unique strings, 806 different texts, five NPC. In git they are not – there is a player’s speech – the unloading lies in `~/.local/share/gothic-ai/evals/recall/messages.json`, the team is in the cap [`recall_eval.py`](../../../scripts/recall_eval.py).
  - **own** — all lines of one NPC from all branches in a row: Cavalorne 435 lines, Xardas 170. This is what a long game would look like, in which the hero talked to him many times.
  - **mixed** — the same questions, but the story added lines of the remaining NPC (959 lines): the replacement of a long game with extraneous material.
- **Questions** — [queries.json](queries.json): 25  83 questions in four different ways:
  - `same` (25) — the words of the lines "themselves: a dagger for five"gold, "a robe";
  - `form` (8) — other forms and neighboring words: "dagger from the chest,"after "the fall of the barrier";
  - `para` (25) — the story without common "roots: the knife you sold"me, "your hoodie,"drinking, drinking";
  - `para2` (25) — the second retelling on each topic, added to select a model so that the difference between models does not drown in noise: "the blade that you gave in for a handful of"coins, "offered to get drunk together".
- **Marking up.** Each topic has a regular expression on the text of the lines written on the reading of history regardless of the questions. Getting hit is at least one suitable line among the six that the method has returned. MRR — middle inverse position of the first suitable.

## Results

Hitting in Six (MRR) "Tale" - `para` and `para2` together, 50 questions:

| method | own: same | own: form | own: storytelling | mixed: same | mixed: form | mixed: storytelling |
|---|---|---|---|---|---|---|
| search | 24/25 (0,94) | 8/8 (0,82) | 22/50 (0,25) | 24/25 (0,94) | 7/8 (0,78) | 12/50 (0,14) |
| BM25 + Snowball | 25/25 (1,00) | 8/8 (0,90) | 23/50 (0,24) | 25/25 (1,00) | 7/8 (0,79) | 14/50 (0,17) |
| BM25 + Snowball + stop-word | 25/25 (1,00) | 8/8 (0,83) | 15/50 (0,16) | 25/25 (1,00) | 8/8 (0,75) | 10/50 (0,12) |
| **FRIDA** | 25/25 (0,98) | 8/8 (0,94) | **47/50 (0,82)** | 25/25 (0,98) | 8/8 (0,94) | **45/50 (0,73)** |
| multilingual-e5-large | 25/25 (0,98) | 8/8 (1,00) | 45/50 (0,71) | 25/25 (0,98) | 8/8 (1,00) | 39/50 (0,64) |
| multilingual-e5-large-instruct | 25/25 (0,98) | 8/8 (1,00) | 42/50 (0,62) | 25/25 (0,98) | 8/8 (1,00) | 35/50 (0,48) |
| USER2-base | 25/25 (1,00) | 8/8 (0,94) | 41/50 (0,66) | 25/25 (0,98) | 8/8 (0,94) | 38/50 (0,57) |
| multilingual-e5-base | 25/25 (0,95) | 8/8 (0,91) | 41/50 (0,62) | 25/25 (0,95) | 8/8 (0,91) | 33/50 (0,51) |
| Qwen3-Embedding-0.6B | 25/25 (0,95) | 8/8 (0,92) | 41/50 (0,60) | 25/25 (0,95) | 8/8 (0,92) | 35/50 (0,57) |
| USER2-small | 25/25 (1,00) | 7/8 (0,79) | 36/50 (0,53) | 25/25 (1,00) | 7/8 (0,79) | 33/50 (0,40) |
| bge-m3 | 25/25 (0,92) | 8/8 (1,00) | 36/50 (0,53) | 24/25 (0,91) | 8/8 (1,00) | 29/50 (0,44) |
| USER-bge-m3 | 24/25 (0,93) | 8/8 (1,00) | 36/50 (0,52) | 24/25 (0,91) | 8/8 (1,00) | 31/50 (0,44) |

Finishing with fresh lines did not give a single hit: in a long story, the right line among the fresh ones is not. In the first round, where there was only 25 retelling multilingual-e5-small found 14 from 25 in own and 10 from 25 in mixed.  BM25 's merging with bge-m3 via RRF on retelling was no better than pure bge-m3. The `--hybrid` flag repeats this merger for all models. Full table for each issue - conclusion `recall_eval.py`.

**Why the current search misses - two examples from Xardas's story:**
- "the" root of `день` is all six answers of the type "[ New meeting with the hero, day 1, 08:21]". The phrase "I don’t have gold with me either" is not there.
- " `твои` root coincides more often than `иссл`, and with equal weight, fresh lines win. The answer is "I don’t intend to listen to your vulgarities," and "my research can give you more" – no.

**What you can see from the table:**
- **Words are almost done.** On `same` and `form` all methods 24–25 from 25 and 7–8 from 8.
- **A gap that the vocabulary does not close.** BM25  Snowball adds one or two hits from the 50. Stop words reduce the score: part "of the" hit vocabulary is random and is based on official words like "who" and "your".
- **On our lines, the order of the models is not the same as in public ratings.**  ruMTEB is ahead of bge-m3 and USER-bge-m3: 74,8 and 73,6 vs. 67,1  e5-base. We both got a tail. Ratings are collected on formal texts, and we have short conversational lines with recognition "errors:"kishach, "pivasik". So, he decides on his set.
- **In a long history, retelling is lost in everyone, FRIDA has the least:** 47 → 45 from 50, e5-large 45 → 39, y e5-base 41 → 33.

**How reliable is the breakaway FRIDA** — couple landmark test on 50 retelling: are considered questions where found one model and the other is not.

| pair | own | mixed |
|---|---|---|
| FRIDA — e5-large | 3 : 1, p = 0,63 | 8 : 2, p = 0,11 |
| FRIDA — USER2-base | 7 : 1, p = 0,07 | 8 : 1, p = 0,04 |
| FRIDA — e5-base | 8 : 2, p = 0,11 | 14 : 2, p = 0,004 |

FRIDA better e5-base and almost reliably better USER2-base. It is ahead of e5-large in all numbers, but this has not yet been proven on such a set.

## Choice of model

 `dev-ubuntu` measurements: query - average of 20, CPU - two cores (`taskset -c 0,1`, `OMP_NUM_THREADS=2`), lines - in packs on 32.

| model | vector | videomemory (weights) | RTX 3090 | CPU: request | CPU: line | license |
|---|---|---|---|---|---|---|
| FRIDA | 823 million, 1536 | 1,53 GB, bf16 | 12,8 ms | 473 ms | 325 ms | MIT |
| multilingual-e5-large | 560 million, 1024 | 1,04 GB, fp16 | 7,2 ms | 170 ms | 136 ms | MIT |
| USER2-base | 149 million, 768 | 0,28 GB, fp16 | 9,7 ms, bf16 | 82 ms | 61 ms | Apache 2.0 |
| multilingual-e5-base | 278 million, 768 | ~0,6 GB, fp16 | 3,2 ms | 37 ms | — | MIT |

- **FRIDA slack-out fp16:** vector is different from fp32 (cosine 0,958; model T5). In bf16, the cosine 0,998 is possible. The set counted in fp32.
- **Prefixes are mandatory** and are in the `PREFIXES` script: FRIDA and USER2 — `search_query: ` / `search_document: `, e5 — `query: ` / `passage: `.
- **Place in the database:** vector FRIDA — 6 KB on line in float32, 3 KB in float16. 10 thousands of lines - 30–60 MB; brute force in numpy - milliseconds.
- **Video memory on `dev-ubuntu`:**  13,4 is currently occupied from 24 GB (Gemma and Strands), so FRIDA fits in. The goal of "all on one PC from 16 GB" is the same: Gemma and Strands already take about 14 GB. There FRIDA I'll have to count CPU — 0,5 c to the request next to the step of the model in 4 c Tolerably, or to take e5-large either USER2-base.

**Not checked:**
- EmbeddingGemma-300m —  Hugging Face is closed, Gemma license must be accepted manually;
- GigaEmbeddings (3) Qwen3-Embedding 4B/8B is big for our video budget;
- jina-embeddings-v3 — non-licensing.

## Measurement limitations

- **I wrote questions and markup, knowing the search engine.** The second retelling I wrote before running models.
- **There are no real `recall` queries in the logs** — neither Mac (`~/Library/Logs/GothicAI`) nor e2e logs Ryzen. As the model formulates the query, I assumed: a short topic or hero question.
- **The real game search is not working yet.** Each branch in the database is a new game from the first day, in it 5–20 line with one NPC, it does not come to the convolution in the summary.  own and mixed stories are glued together from many branches and model the future, not today’s game.
- **Unmeasured:**
  -  `knowledge.recall` searches for its roots (a word without one or two last letters) by subtitling the text with the same weaknesses;
  - quality of summary, which the model rewrites in a circle in 1200 characters.

## What to do next

1. **Embiting service on `dev-ubuntu` with FRIDA in bf16,** user unit, like other models.  [AGENTS.md](../../../AGENTS.md): The game models live there, and none live on Mac.
   - Vectors are stored in the same SQLite, in a separate hash table: branches copy events when loading, and the vector of the same line does not need to be copied.
   - The line is encoded when recorded, in the background.
   - The model is a setup, not a constant: it can be changed to e5-large or USER2-base if there is not enough video memory.
2. **Backup — BM25 + Snowball,** when the service is unavailable. It is no worse than the current one on all kinds of issues.
3. **Office notes** "[ New meeting...]", "[ Hero interrupts you...]", "[ You've Ended the ]"Conversation search or Search Separately: This is half the lines and the main source of false matches.
4. **Acceptance on this set:**
   -  FRIDA — own "retelling" ≥ 45/50, mixed ≥ 43/50 (measuring minus two);
   - `same` 25/25, `form` 8/8;
   - without service, no worse than a line BM25;
   - clap-on `recall` ≤ 50 ms.
5. **Separately** — summary: stable facts about the hero (name, promises, given, debts) the code takes from the chronicle of the branch, and the model leaves an attitude and impressions.

Repeat the freeze:

```bash
cd server && uv run --with snowballstemmer python ../scripts/recall_eval.py \
  --messages ~/.local/share/gothic-ai/evals/recall/messages.json \
  --queries ../reports/npc-memory/2026-11-01-recall-eval/queries.json \
  [--vectors <файлы .npz из recall_eval.py embed>] [--hybrid]
```

Vectors were counted on `dev-ubuntu` in a temporal environment `~/gothic-ai/recall-eval/` (sentence-transformers 6.2, torch 2.15). Environment, line copy and downloaded models after measurement removed.

Sources of ratings: [ruMTEB, NAACL 2025](https://aclanthology.org/2025.naacl-long.12/), [table MTEB-rus card-board USER2-base](https://huggingface.co/deepvk/USER2-base), [card FRIDA](https://huggingface.co/ai-forever/FRIDA).

**Checking the present path, 2026-11-01.** `recall_eval.py --embed-url` via `MemoryStore.semantic_search` and live `gothic-embed`: retelling own 47/50, mixed 45/50, same 25/25, form 8/8 - Acceptance passed. MRR this path is not compared with the table above: the server gives the found lines in the order of `seq`, and not in proximity.
