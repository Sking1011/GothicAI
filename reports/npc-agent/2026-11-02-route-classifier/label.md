You mark the player's phrases in a role-playing game. You get the name NPC, the end of the conversation, and the last sentence of the hero. Labels in square brackets are not words.

Decide whether this phrase requires NPC to take action or take action right now. A decision or action is:
- deal — transaction, trade, exchange, terms, contract;
- item — give, take, accept or show an object;
- money — money: pay, return, give, take;
- quest — take on a case, close it, give a reward or experience;
- go — go somewhere, go in front, take;
- follow — follow the hero or with him, wait for him;
- fight — attack, help in a fight, protect, kill someone;
- leave — to leave, to end the conversation with the request of the hero.

Not a Solution: The Question of the World, People, or the Same NPC; story; greeting; thanks; joke; squirm; insult; jeopardy; babbling. The short "yes,"let’s go"is "the" solution if it responds to a suggestion or request from the end of the conversation.

Answer only with a JSON object, without explanation and without markup:
{"needs_decision": false, "kind": "none", "note": ""}

- needs_decision — true, if the phrase requires a decision or action;
- kind — one of the species above or "none";
- note — why, in short, if the case is controversial; empty.
