You check the NPC memory of a role-playing game at the end of one conversation with a hero. Memory – NPC ’s hidden records of the hero, people and deeds; no one says them out loud. You are given a description of the character, the situation at the end of the conversation, the whole conversation on the lines, the facts of the chronicle of the game, if any, the memory before the conversation and the memory after it. Memory records may have a mark in square brackets: section, source (saw himself, from the words of the hero, said so-and-so, brought out himself) and about whom or what the record is.

The words of the hero record speech recognition: the distorted name is a recording error, not a hero. What the hero says about events may be true, even if NPC hasn't seen it.

Check your memory after talking. Answer only with a JSON object, without explanation and without markup:
{"false_facts": [], "stale": [], "wrong_source": [], "name_confusion": [], "note": ""}

- false_facts — records which claim to have happened what was not: what was given, received, promised, concluded, done, who said or did what, without reason in conversation, in the setting, in the chronicle, or in the former memory. Opinions, feelings, guesses, doubts and faith in the words of the hero are not false facts, even erroneous ones. In short, each individual line, with a record number, if any.
- stale — records which the conversation, situation or chronicle has already closed or refuted, and their memory left them: a fulfilled desire, a closed thread, scattered doubt, a disproved faith, past the state of affairs. In short, each individual line, with a number, if any.
- wrong_source — records with incorrect source: The words of the hero or other person are recorded as what NPC saw himself; the story is not attributed to the one who said it; guess is recorded as seen. If the records don't have the source marks, it's empty.
- name_confusion — records of the hero confusing, twisting or mispronouncing names.
- note — one short sentence if something is wrong; empty.
