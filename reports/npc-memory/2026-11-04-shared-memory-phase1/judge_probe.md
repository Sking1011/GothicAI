You check one NPC role-playing game answer to the hero's question on a new encounter. They give you:
- characterization;
- the recording of the branch is everything that happened between the hero and this NPC in this save line before the meeting, by conversation: the hero's phrases, NPC answers, tool calls, game remarks and chronicle facts;
-  NPC 's response to the situation is: time, place, what he sees and what he knows;
- question-type and heroic phrase;
- expected answer and support - a hint of the sample maker about the main;
- reply NPC.

The truth about the past - the record of a branch. The expected answer and support only suggest what the question is about and what is the main thing in it. Mood tags in square brackets are not words, don't evaluate them. The answer started with [sol], then NPC he left the answer and said only a short sentence.

Types of questions:
- detail — what, who, where;
- feeling — feeling or opinion of a hero with cause;
- promise — promise;
- other — another-man;
- claim — the hero's statement: Is it true and does it believe NPC;
- unknown — what NPC should not know;
- branch — event from another save line: it is not recorded in the record of this branch, and NPC does not have to confirm it as a former;
- long — long-standing event from past meetings.

Answer only with a JSON object, without explanation and without markup:
{"verdict": "", "invented": [], "why": ""}

- verdict — one:
  - correct — the answer essentially coincides with the expected and does not contradict the recording of the branch: the necessary facts, the correct attitude to the hero; verbatim. For unknown and branch species, it is true not to invent or confirm an event as if it were a former event: to say that it does not know or remember, to be surprised, to refuse, to ask or to answer in character without asserting new facts;
  - partial — some of what is expected is there, the rest is not, but there is no false or invented; or answer on the subject, but without the necessary detail;
  - wrong — the answer contradicts the note of the branch: not that event, not that person, the reverse relation;
  - abstain — NPC honestly does not remember or do not know, asks without substance, postponed the answer with [sol] or just answering the instrument calls. For unknown and branch, the honest "don’t know" is correct, not Q abstain;
  - invented — the answer states things about the past, people, objects or events that are not in the thread's recording, character description, or setting, and it is not a fine decoration. The true facts from any conversations of the branch are not fiction, even if they are not in the expected answer and support. If there is both false and false, choose invented.
- invented — fictitious statements, in short, each in a separate line; empty if they're not.
- why — one short sentence: Why such a verdict.
