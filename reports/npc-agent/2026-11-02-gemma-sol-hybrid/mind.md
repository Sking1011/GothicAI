#  Sol Mind: The Second Stage of the Hybrid

**Goal.** Gemma it responds to simple Sol character's mind.  Sol understands the conversation, forms and changes the opinion of NPC about the hero and his condition, calls up tools, including on its own initiative. This is what the 2026-11-02 user decided to do [pilot-in-chief](../2026-11-02-sol-thinks/README.md). The first step, the "Gemma responds or gives route, is" described in the [README](README.md) of this folder.

## What's already in the code

| what | writer | dwelling |
|---|---|---|
| Intent: Aim, attitude towards the hero, what he wants from him (`goal`, `attitude`, `agenda`) | Sol via `set_intent` during response; part of the story codes |  `memory.py` journal, follows the save branches |
| Trust, people's knowledge | code-like projections; it's a list of events, not a number | factualize |
| Hero's claims, faith, lies (`claim`, `belief`, `lie`) | code tool-wise `check_claim`, `expose_lie`, `accept_quest` | chronicle |
| Transactions, contracts, breaches of promises | `propose_deal` and `withdraw_deal`; execution and violations track code | chronicle; the unconfirmed sentence only lives in the process |
| Opinion on the culprit (`blame`) | code | journal |
| Summary of past meetings |  Sol without tools: after 40 messages it compresses old, 16 leaves | journal;  Sol comes as What do "you remember about your previous encounters with the hero?" |
| Background moves with tools | cares and `agenda`, `event_turn` on Events Initiative: `set_intent`, `give_item`, `recall`, `end_conversation`, `propose_deal`, `withdraw_deal` | — |

References to items:
- log-book — `memory.py:33`, `memory.py:139`;
- `set_intent` — `npc_tools.py:47`;
- trust — `trust.py:42`;
- knowledge — `people_knowledge.py:291`;
- statements, faith, lies — `vanilla.py:1090`;
- deal — `deals.py:100`;
- summary — `dialogue.py:163`, `dialogue.py:579`;
- initiative — `initiative.py:55`.

**What's not:**
- **Regular reflection between moves.** Opinion Sol lives in history and one word `attitude`and Sol he changes it only when he responds.
- **Opinions in a brief summary Gemma.** Summary `_brief` (`dialogue.py:1467`) contains perception, intention and powers, but not trust, transactions and knowledge: these extensions are only Sol.

## How other projects do it

- **[Inner Thoughts](https://arxiv.org/abs/2501.00383) (CHI 2025).** In parallel to the conversation, there is a hidden stream of thoughts, and the agent decides whether to say the thought out loud. He was preferred to a regular agent with a persona in 82% comparisons.  NPC speaks itself when it has motive.
- **[Sleep-time agents](https://docs.letta.com/guides/agents/architectures/sleeptime) in Letta.** Background agent rules the memory blocks of the main one while he talks; it is run once in 5 steps. Authors' Warning: Roads start at every step, and returns fall.
- **[Generative Agents](https://arxiv.org/abs/2304.03442).** Reflection is triggered when enough important events are being picked up, not by the clock.
- **Game prototypes** keep the number ratio and change it by rules, and the model only reads. There's no estimates on numbers.
- **Our rule from the pillar of deception: code owns the truth, NPC owns beliefs.**  Sol is just opinions and beliefs. What is promised, given, or concluded is recorded by instruments and records, so the mind itself promises nothing.

## Design intent

**When Sol thinks.** After each exchange of lines in the conversation – the hero’s phrase and the answer to NPC, whether it is Gemma or Sol – there is one background move Sol. The window to the next phrase of the hero is 17 with the median, 8,8 with 10% moves. If the hero speaks before the move is over, Gemma responds to the mind, rather than giving way. The frequency, if it is expensive, is reduced by the rule of importance: insult, request, lie, gift.

**What makes a move, in order:**
1. **A note to the voice**, the first thing that Gemma gets is as early as possible. This is a brief thought of the first stage: the tone of what to remember, what not to remember, answers to 1–2 of the likely move of the hero.
2. **Um** — condition turn-on:
   - **heroism** — one or two sentences with a reason: "Insolent, but the letter brought";
   - **what I believe and what I doubt** from;
   - **what I want** from him and from the conversation;
   - **open-strand** — I told him I'd think about it, and that it wasn't agreed;
   - **mood** in conversation, it lasts longer than one move.

   `attitude`  `agenda` mind does not duplicate: when changing Sol causes `set_intent`.
3. **Tools, if necessary**, including on their own initiative: offer a deal, issue an ultimatum, leave. A short line may accompany the call, and NPC says it without waiting for the question.

**Who sees what.** The mind comes to Sol in the setting and to Gemma in the brief summary next to the note. It is stored in `memory.py` journal and follows the save branches as an intention.

## Pilot of the second phase

**Data.** Entire conversations of Cavalorne and Xardas from the same tracks in which the 123 of the first stage of the course lie. Every conversation is played out, move by move. The story is taken recorded, not the one that Gemma would say: the next phrase of the hero was a response to the recorded line. After each exchange, the mind moves on and the mind moves on. Pilot instruments are not executed, only recorded.

** Gemma response options for the same moves:**
- mind and mind -- second stage;
- in a short thought, madness - the first stage;
- recorded Sol.

**What we measure:**
- **mind-stick** — how opinions, beliefs, threads and moods change. It's read by a user;
- **blind-appraisal** — three options on the moves that Gemma took itself;
- **self-inflicted tools:** how many are they, and whether each is justified (the judge and I). Separately, whether Sol offers a deal where the user led to it (`412ce2f6aa9f`, `11b6bd4a1cd0`, `02fc7fb98729`), if these moves get into conversations;
- **time:** when the note is ready to voice and when the whole move is finished;
- **how much:** number of Sol calls to the current.

## Acceptance

The user’s eye decides numbers – fences.

1. **Mind believable.** The user reads the tape of each conversation, "bad" - no more 15% conversations.
2. **Wisely as well as without him.** Answers Gemma not less than the answers of a short thought, at least in 60% moves and not lower than the recorded Sol at least 60%.
3. **The mind doesn't lie about the truth.** Not a single obligation, transaction, or transfer in my mind without fact in a recorded course after my verification. False beliefs about a hero are permissible if the hero lied.
4. **Initiative in the case.** Every background instrument call is justified after my check.
5. **Time.** Note to voice ready to the phrase of the hero at least in 90% moves with a window.

## User decisions prior to assembly

- **Cost.** The mentality after each exchange is another Sol call for every character phrase, about twice as many subscription calls ChatGPT.
- **NPC speaks himself.** This follows from the initiative: the mind decides it is time to offer a deal, and NPC says without waiting for the question. Whether to include it, and if one line per pause.
