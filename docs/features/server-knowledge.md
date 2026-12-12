## Perception and knowledge

Part of the [feature registry](../features.md). See the [column guide](../features.md#reading-the-columns).

| Feature | How to disable | Module | Verification | Document |
|---|---|---|---|---|
|  NPC perception, names only familiar | no | `perception.py`; bridge — `ai_bridge/npcview*` | e2e `see` | [npc-tools.md](../npc-tools.md#done-m1i-see-now) |
| Memory of what you saw, evidence | no | `sightings.py` | e2e `seen`, `remembers`, `trace`, `broken` | [npc-tools.md](../npc-tools.md#done-m2i-saw-it-recently) |
| Hearing the voice of the hero bypassing the rocks | no | `talk.py`; bridge — `npc_roster.heard` | e2e `hearing` | [npc-agent.md](../npc-agent.md#hearing-and-protection-from-afar) |
| Objects on Earth: NPC sees and lifts | no | `npc_tools.py`; bridge | e2e `ground` | [protocol.md](../protocol.md#objects-on-the-ground-v22) |
| Book of places, answer "where" | no; bookless, just vapoints | `places.py`, `whereabouts.py`, `gamedata/places.json` | e2e `cave` (`places` just unloading dots) | [npc-tools.md](../npc-tools.md#done-m3-map) |
| Who knows what about the world through their dialogues | no | `lore.py`, `gamedata/lore.json` | e2e `knows` | [npc-tools.md](../npc-tools.md#done-m4i-know) |
| Knowledge of the world from scripts by chapter | `--no-knowledge` | `knowledge.py` | e2e `m6` | [npc-agent.md](../npc-agent.md#knowledge-of-world-m6) |
| Mode projection in the context of AI-NPC (v66) | `--no-mods` | `modkit.py`; bridge — `ai_bridge/modbridge.*` | `server/tests/test_modkit.py`, `gothic-modkit-phase3-contract` | [protocol.md](../protocol.md#modkit-v66) |
