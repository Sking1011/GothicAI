"""M8e contract tests: data-driven PatronWrath (`ai/wraths.json`) and active ModDesk v2 (`ai/tools.json`)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from gothic_ai.dialogue import DialogueManager
from gothic_ai.llm import ToolCall
from gothic_ai.llm.fake import FakeBackend, FakeStep
from gothic_ai.memory import MemoryStore
from gothic_ai.modkit import ModDesk
from gothic_ai.persona import PersonaProvider
from gothic_ai.protocol import Saved, Session
from gothic_ai.worldpack import WorldPack
from gothic_ai.wrath import TAKE_OFFENSE, PatronWrathService, Wrath
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import _until


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


async def test_standalone_pack_without_wraths_has_zero_xardas_fallback(tmp_path: Path) -> None:
    ai_dir = tmp_path / "ashvale" / "ai"
    _write_json(ai_dir / "world.json", {"id": "ashvale", "game_id": "ashvale", "title": "Ashvale"})
    pack = WorldPack.from_dir(ai_dir, game_id="ashvale")
    assert pack.wraths == {}

    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        dialogue = DialogueManager(
            link,
            FakeBackend(script=[], delay=0),
            PersonaProvider(None, world_pack=pack),
            memory=MemoryStore(":memory:"),
        )
        wrath = PatronWrathService(link, dialogue, world_pack=pack)
        assert wrath.tempers == {}
        assert wrath.tools("NONE_100_XARDAS") == []
        assert wrath.situation("NONE_100_XARDAS") is None


async def test_custom_worldpack_wraths_triggers_raise_dead(tmp_path: Path) -> None:
    ai_dir = tmp_path / "ashvale" / "ai"
    card_img = ai_dir / "ash_end.jpg"
    card_img.parent.mkdir(parents=True, exist_ok=True)
    card_img.write_bytes(b"jpg")
    _write_json(ai_dir / "world.json", {"id": "ashvale", "game_id": "ashvale", "title": "Ashvale"})
    _write_json(
        ai_dir / "wraths.json",
        {
            "ASH_ARCHMAGE": {
                "patience": 2,
                "unforgivable": "насмешка над пеплом",
                "spell": "SPL_ASH_CURSE",
                "card": {
                    "image": "ash_end.jpg",
                    "title": "Пепел",
                    "text": "Архимаг обратил тебя в пепел.",
                },
                "last_word": "Последнее слово перед пеплом.",
            }
        },
    )
    pack = WorldPack.from_dir(ai_dir, game_id="ashvale")
    assert "ASH_ARCHMAGE" in pack.wraths

    fake = FakeGame(branch="A")
    llm = FakeBackend(
        script=[
            FakeStep(
                "",
                [ToolCall(TAKE_OFFENSE, {"severity": 2, "unforgivable": False, "what": "нахамил"}, "c1")],
            ),
            FakeStep("В прах!"),
        ],
        delay=0,
    )
    async with connected(fake) as link:
        dialogue = DialogueManager(
            link, llm, PersonaProvider(None, world_pack=pack), memory=MemoryStore(":memory:")
        )
        wrath = Wrath(link, dialogue, world_pack=pack)
        dialogue.extensions.append(wrath)
        await link.attach("ASH_ARCHMAGE")
        await link.snapshot("ASH_ARCHMAGE")

        assert "осталось 2 из 2" in (wrath.situation("ASH_ARCHMAGE") or "")
        assert TAKE_OFFENSE in [t.name for t in wrath.tools("ASH_ARCHMAGE")]
        assert wrath.tools("NONE_100_XARDAS") == []

        dialogue.open("ASH_ARCHMAGE", "Архимаг")
        await dialogue.say_as_player("ASH_ARCHMAGE", "Ты слабак!")
        await _until(lambda: any(m["type"] == "raise_dead" for m in fake.story))
        msg = [m for m in fake.story if m["type"] == "raise_dead"][0]
        assert msg["npc"] == "ASH_ARCHMAGE"
        assert msg["spell"] == "SPL_ASH_CURSE"
        assert msg["card"]["image"] == str(card_img)
        assert "Последнее слово перед пеплом." in llm.calls[1][1][-1].output


async def test_mod_desk_v2_loads_tools_executes_effects_and_rewinds_on_load(tmp_path: Path) -> None:
    ai_dir = tmp_path / "ashvale" / "ai"
    _write_json(ai_dir / "world.json", {"id": "ashvale", "game_id": "ashvale", "title": "Ashvale"})
    _write_json(
        ai_dir / "tools.json",
        {
            "tools": [
                {
                    "name": "bless_blade",
                    "description": "Bless the hero's weapon with ash fire.",
                    "npcs": ["ASH_SMITH"],
                    "once": True,
                    "mod": "ashvale",
                    "parameters": {
                        "type": "object",
                        "properties": {"weapon": {"type": "string"}},
                        "required": ["weapon"],
                        "additionalProperties": False,
                    },
                    "effects": [
                        {
                            "do": "fact",
                            "fact_id": "ashvale:blessed",
                            "scope": "global",
                            "text": "{name} blessed {weapon} for the hero.",
                            "tags": ["smithing", "blessing"],
                        },
                        {
                            "do": "quest",
                            "id": "ashvale:ember_rite",
                            "title": "Ember Rite",
                            "status": "success",
                            "entry": "Blessed {weapon}.",
                        },
                        {
                            "do": "reputation",
                            "faction": "ashvale:forge",
                            "name": "Ash Forge",
                            "delta": 15,
                        },
                    ],
                    "response": "Your {weapon} now glows with ash fire.",
                }
            ]
        },
    )
    pack = WorldPack.from_dir(ai_dir, game_id="ashvale")
    assert len(pack.mod_tools) == 1

    fake_link = SimpleNamespace(listeners=[], snapshots={})
    desk = ModDesk(fake_link, world_pack=pack)  # type: ignore[arg-type]
    desk.on_message(Session(type="session", branch="b1", reason="new_game"))
    desk.on_message(Saved(type="saved", branch="b1", seq=1))

    # NPC filtering
    assert [t.name for t in desk.tools("ASH_SMITH")] == ["bless_blade"]
    assert desk.tools("ASH_GUARD") == []

    # Execute declarative tool call
    conv = SimpleNamespace(npc="ASH_SMITH", persona=SimpleNamespace(name="Bram"))
    dialogue = SimpleNamespace(change_intent=lambda *a, **k: None, remember=lambda *a, **k: None)
    call = ToolCall("bless_blade", {"weapon": "Iron Sword"}, "c1")
    outcome = await desk.handle(dialogue, conv, call, None)  # type: ignore[arg-type]
    assert outcome is not None
    assert outcome.status == "accepted"
    assert outcome.output == "Your Iron Sword now glows with ash fire."

    # Effects materialized in situation + once tool no longer offered
    ctx = desk.situation("ASH_SMITH") or ""
    assert "Bram blessed Iron Sword for the hero." in ctx
    assert "Ember Rite" in ctx
    assert "Ash Forge: +15" in ctx
    assert desk.tools("ASH_SMITH") == []

    # Save-branch rewind restores facts, quests, reputation, and `once` availability!
    desk.on_message(Session(type="session", branch="b2", parent="b1", parent_seq=1, reason="load"))
    assert desk.facts == []
    assert desk.quests == {}
    assert desk.factions == {}
    assert [t.name for t in desk.tools("ASH_SMITH")] == ["bless_blade"]
