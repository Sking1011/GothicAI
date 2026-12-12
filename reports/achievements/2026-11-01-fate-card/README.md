# Final map of passage - personnel

2026-11-01, stage 4 [achievement](../../../docs/achievements.md). At any end of the game - the death of the hero, the anger of Xardas, the final - the screen goes black, and the result of the chronicler appears ([protocol v56](../../../docs/protocol.md#final-map-v56)).

| Frame | What do you see |
|---|---|
| [`card3.jpg`](card3.jpg) | Map with three achievements: the name of fate, engravings in a row with names, the line of the chronicler, chapter and day, the number of records in the chronicle, the key |
| [`card0.jpg`](card0.jpg) | Map without achievements (final): only the name of fate, line and chapter with the day |
| [`waiting.jpg`](waiting.jpg) | Waiting for an answer: black screen and dim pulsating "line Checkman sums up..." |

## How it's taken

The game window is not open to me, so the `ai fate <kind>` team called the map, and the window was filmed outside (`screencapture -l`). Server – a fake [`fate_probe.py`](fate_probe.py): responds to `fate_end` with a finished card (`FATE_FEATS` – how many achievements, `FATE_DELAY` – delay response). Engravings – real pictures of the chronicler from `~/.local/share/gothic-ai/feats/` and emblems of categories.

```sh
uv run --with websockets python fate_probe.py 47898 server/src/gothic_ai/assets/feats/categories ~/.local/share/gothic-ai/feats
./shot.sh card3 death 34    # имя кадра, вид конца, секунд после загрузки мира до снимка
```

`winid.swift` — helper `shot.sh`: id play-box pid (gathering `swiftc winid.swift -o winid`).

With the 40 response delayed, the finale went to the main menu without a map: the map waits until 30 with as planned.
