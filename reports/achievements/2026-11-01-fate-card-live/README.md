# Final map with a living chronicler, 2026-11-01

 [final](../../../docs/achievements.md#how-it-works-now) with the real model (`LLM=chatgpt`) – before that it was seen only with a backup result and a shell server ([staff](../2026-11-01-fate-card/README.md)).

## Live case `fate_card`

The case of `live_director` ([e2e.md](../../../docs/e2e.md#live_director)): the hero kills Brago, the chronicler decides on the feat, then the hero is killed by Xardas, and the chronicler writes the result.

```sh
SUITE=live_director RUNS=1 CASES=fate_card LLM=chatgpt scripts/e2e-live.sh
```

The result is `success`, 3 query to the model:

- the chronicler twice did not recognize the murder of Brago as a feat ("a normal fight with a bandit"), so there are no achievements;
- the card came via **3,9 with** after `fate_end` (play awaits 30 s), was written by the model (`fallback: false`) and was tested on the first attempt;
- "**Short way by the tower**. At the beginning of his journey, the hero killed Brago in a fair fight and visited the tower of Xardas. He died the first day."

The line is correct on the facts, except for "fair combat": there is nothing about the course of the battle in the facts, this is the conjecture of the model. The model did not mention the name of the killer (Xardas) - checking this does not require.

## Frame

[`live.jpg`](live.jpg) — map in the game from a live chronicler: "Breaked Beginning", a line in two lines in the center, "Chapter 1, day 0", a key prompt at the bottom. The same [`shot.sh`](../2026-11-01-fate-card/shot.sh) shot ( `ai fate death` test bench in the new game, window outside), but instead of a front server - a real one `gothic-ai serve --llm chatgpt`. There are no achievements in the new game, so there are no engravings on the frame.

To shoot a frame inside the live run did not come out: the game window in e2e is removed empty, and the game log gets to the disk only when you exit, so the moment of the card on it can not catch.

Not checked: a map with engravings from a living chronicler - for it you need a recognized feat to death.
