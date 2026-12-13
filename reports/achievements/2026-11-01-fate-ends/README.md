# Ends of other destinies in the tab "Chronicle", 2026-11-01

Check the view of the results of other destinies ([achievements.md](../../../docs/achievements.md#how-it-works-now), v57 protocol) on Mac, frames of the game window. The user decided to show the end only in fate with exploits: naked deaths without deeds do not fall into the chronicle.

As filmed - as [tab](../2026-11-01-chronicle-page/README.md): [`chronicle_probe.py`](chronicle_probe.py) - a front server with the same fates, the forks added `ends`: death by a long-line thug chronicler (2) chapter and Xardas' anger with a back-up line (chapter 1). [`shot.sh`](shot.sh) and [`winid.swift`](winid.swift) is the same.  1600×1200 window, new game.

```
uv run --with websockets python chronicle_probe.py 47899 server/src/gothic_ai/assets/feats/categories ~/.local/share/gothic-ai/feats
swiftc winid.swift -o winid
GOTHIC_DIR=<Gothic II> ./shot.sh list "chronicle 5"
GOTHIC_DIR=<Gothic II> ./shot.sh open5 "chronicle 5 open"
GOTHIC_DIR=<Gothic II> ./shot.sh open7 "chronicle 7 open"
```

- [`list.jpg`](list.jpg) — list: under the exploits of the fork "Chapter 2, day 5"line Result: "Blood on the Mill Result:" ("dull,"the name of fate on the place of the name, without an icon); she's chosen.
- [`open5.jpg`](open5.jpg) — open result: name of fate, "Another fate: the head of 2, the day of 6", "Death of a hero. Murderer: Bandit,"a five-line chronicler's line.
- [`open7.jpg`](open7.jpg) — xardas' anger: "Eternal Service," "Xardas' Wrath," backup line.

The text of the final shot occupied three-quarters of the panel, and the " 2 chapter, 6 day" and the name of the killer were moved to the second line; it's full width now.
