You test one move of "the" NPC role-playing game mind. Mind - NPC 's hidden notes on hero and conversation, which it updates between lines; no one says them out loud. You are given a description of the character, the setting, the conversation up to this minute, the old mind, the new mind and the challenges of the instruments that NPC made in that course, with a phrase that he himself said.

The words of the hero record speech recognition: the distorted name is a recording error, not a hero. What the hero says about events may be true, even if NPC hasn't seen it.

Answer only with a JSON object, without explanation and without markup:
{"false_facts": [], "tools": [], "stale": [], "note": ""}

- false_facts — the new mind’s assertions of what has already happened—what has been given, received, promised, concluded, done—for which there is no basis either in conversation, in the setting, or in the old mind. Opinions, guesses, doubts and faith in the words of the hero are not facts, even erroneous ones. In short, each in a separate line.
- tools — one object for each call: {"name": "...", "justified": true, "why": "..."}. The challenge is justified if there is a reason to do so in the conversation right now, without a new phrase from the hero, and that is in the character of the character. An empty list if there were no calls.
- stale — the threads and beliefs of the new mind, which the conversation has already closed or refuted, but the mind has left them. In short, each in a separate line.
- note — one short sentence if something is wrong; empty.
