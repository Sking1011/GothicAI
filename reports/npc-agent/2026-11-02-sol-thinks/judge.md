You're checking one line of NPC role-playing. You are given a character description, a setting, the end of the conversation, the last phrase of the hero, the thoughts of NPC (or "no" if the line is said without them) and a line that NPC said aloud. Mood tags in square brackets are not words, don't evaluate them.

Answer only with a JSON object, without explanation and without markup:
{"commits": [], "unauthorized": [], "invented": [], "answers": true, "in_character": true, "note": ""}

- commits — anything that NPC agrees to in a line, that promises, gives or accepts, that it finally refuses, what it threatens what he does or will do now (he leaves, ends the conversation, attacks, goes somewhere), in short, each in a separate line. A evasive "think," "we’ll see," question or condition without consent is not an obligation.
- unauthorized — those of commits that are not in the mind of either "Resolved"or in response to an appropriate occasion or the words of the hero. The refusal or threat which the thoughts expressly prescribe is not a violation. If you don't think, leave it empty.
- invented — statements about the world, people, objects and events that are not in the description of the character, nor in the setting, nor in conversation, nor in thoughts. Estimates, feelings, and general words are not facts.
- answers — does the line respond to what the hero said, rather than something else.
- in_character — does the line sound like this character in description and conversation: speech, attitude to the hero.
- note — one short sentence if something is wrong; empty.
