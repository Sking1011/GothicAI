"""M8e contract tests: data-driven PatronWrath (`ai/wraths.json`) and active ModDesk v2 (`ai/tools.json`)."""

from __future__ import annotations

import json
import sys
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
from gothic_ai.wrath import TAKE_OFFENSE, PatronWrathService, Wrath, parse_tempers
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


def test_wrath_card_image_security_confinement(tmp_path: Path) -> None:
    pack_root = tmp_path / "mod_pack"
    ai_dir = pack_root / "ai"
    assets_dir = pack_root / "assets"
    assets_dir.mkdir(parents=True)
    ai_dir.mkdir(parents=True)
    good_img = assets_dir / "card.png"
    good_img.write_bytes(b"\x89PNG\r\n\x1a\n")

    outside = tmp_path / "external" / "secret.png"
    outside.parent.mkdir()
    outside.write_bytes(b"SECRET")
    if sys.platform == "win32":
        # A directory junction exercises real path resolution without the symlink privilege.
        import _winapi

        _winapi.CreateJunction(str(outside.parent), str(assets_dir / "linked"))
        escape = "linked/secret.png"
    else:
        (assets_dir / "escape.png").symlink_to(outside)
        escape = "escape.png"
    assert (assets_dir / escape).resolve(strict=True) == outside.resolve()

    tempers = parse_tempers(
        {
            "OK_NPC": {"patience": 2, "card": {"image": "card.png", "title": "OK"}},
            "ABS_NPC": {"patience": 2, "card": {"image": str(outside), "title": "ABS"}},
            "TRAV_NPC": {"patience": 2, "card": {"image": "../../external/secret.png", "title": "TRAV"}},
            "UNC_NPC": {"patience": 2, "card": {"image": r"\\evil.host\share\x.png", "title": "UNC"}},
            "DRV_NPC": {"patience": 2, "card": {"image": r"C:\Windows\win.ini", "title": "DRV"}},
            "SYM_NPC": {"patience": 2, "card": {"image": escape, "title": "SYM"}},
            "MISS_NPC": {"patience": 2, "card": {"image": "missing.png", "title": "MISS"}},
        },
        asset_root=ai_dir,
    )
    assert tempers["OK_NPC"].card.image == str(good_img.resolve())
    assert tempers["ABS_NPC"].card.image == ""
    assert tempers["TRAV_NPC"].card.image == ""
    assert tempers["UNC_NPC"].card.image == ""
    assert tempers["DRV_NPC"].card.image == ""
    assert tempers["SYM_NPC"].card.image == ""
    assert tempers["MISS_NPC"].card.image == ""


async def test_moddesk_v2_persists_once_and_effects_across_server_restart(tmp_path: Path) -> None:
    from gothic_ai.chronicle import Chronicle
    from gothic_ai.memory import MemoryStore

    db_path = tmp_path / "memory.sqlite3"
    tools_cfg = [
        {
            "name": "swear_oath",
            "description": "Swear an oath once.",
            "npcs": ["ASH_SMITH"],
            "once": True,
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            "effects": [
                {"do": "fact", "fact_id": "ash:oath", "text": "Oath sworn."},
                {"do": "quest", "id": "ash:q_oath", "title": "Oath", "status": "running", "entry": "Sworn."},
            ],
            "response": "Oath accepted.",
        }
    ]

    async def _noop_send(_cmd: object) -> None:
        return None

    # Server instance #1
    mem1 = MemoryStore(db_path)
    link1 = SimpleNamespace(listeners=[], snapshots={}, session=None, send=_noop_send)
    chron1 = Chronicle(link1, mem1)  # type: ignore[arg-type]
    desk1 = ModDesk(link1, tools=tools_cfg, chronicle=chron1)  # type: ignore[arg-type]
    sess_new = Session(type="session", branch="b1", reason="new_game")
    for fn in list(link1.listeners):
        fn(sess_new)

    conv = SimpleNamespace(npc="ASH_SMITH", persona=SimpleNamespace(name="Bram"))
    dialogue = SimpleNamespace(change_intent=lambda *a, **k: None, remember=lambda *a, **k: None)
    out = await desk1.handle(dialogue, conv, ToolCall("swear_oath", {}, "c1"), None)  # type: ignore[arg-type]
    assert out is not None and out.status == "accepted"
    saved_seq = mem1.head("b1")
    assert desk1.tools("ASH_SMITH") == []
    mem1.close()

    # Server instance #2 (fresh process loading the saved branch)
    mem2 = MemoryStore(db_path)
    link2 = SimpleNamespace(listeners=[], snapshots={}, session=None, send=_noop_send)
    chron2 = Chronicle(link2, mem2)  # type: ignore[arg-type]
    desk2 = ModDesk(link2, tools=tools_cfg, chronicle=chron2)  # type: ignore[arg-type]
    sess_load = Session(type="session", branch="b2", parent="b1", parent_seq=saved_seq, reason="load")
    for fn in list(link2.listeners):
        fn(sess_load)
    assert desk2.tools("ASH_SMITH") == []
    assert any(f.fact_id == "ash:oath" for f in desk2.facts)
    assert "ash:q_oath" in desk2.quests

    # Rewind to before the tool call (seq 0) restores `once` availability!
    sess_rewind = Session(type="session", branch="b3", parent="b1", parent_seq=0, reason="load")
    for fn in list(link2.listeners):
        fn(sess_rewind)
    assert [t.name for t in desk2.tools("ASH_SMITH")] == ["swear_oath"]
    assert desk2.facts == []
    mem2.close()


async def test_moddesk_v2_give_item_uses_story_effect_and_propagates_failure() -> None:
    from gothic_ai.game import GameError
    from gothic_ai.modkit import make_engine_tool_dispatcher

    calls: list[tuple[str, list[dict[str, object]]]] = []
    fail_flag = {"fail": True}

    async def fake_story_effect(npc: str, effects: list[dict[str, object]]) -> None:
        calls.append((npc, effects))
        if fail_flag["fail"]:
            raise GameError("create: no item MISSING_ITEM")

    tools_cfg = [
        {
            "name": "gift_ingot",
            "description": "Give an ingot.",
            "once": True,
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            "effects": [{"do": "give_item", "item": "ashvale_demo:iron_ingot", "count": 2}],
            "response": "Take these ingots.",
        }
    ]
    link = SimpleNamespace(listeners=[], snapshots={}, story_effect=fake_story_effect)
    desk = ModDesk(link, tools=tools_cfg)  # type: ignore[arg-type]
    conv = SimpleNamespace(npc="ASH_SMITH", persona=SimpleNamespace(name="Bram"))
    dialogue = SimpleNamespace(change_intent=lambda *a, **k: None, remember=lambda *a, **k: None)

    # First call fails -> rejected and `once` NOT consumed
    res1 = await desk.handle(dialogue, conv, ToolCall("gift_ingot", {}, "c1"), None)  # type: ignore[arg-type]
    assert res1 is not None and res1.status == "rejected"
    assert [t.name for t in desk.tools("ASH_SMITH")] == ["gift_ingot"]
    assert calls[0][1] == [
        {"do": "create", "item": "ashvale_demo:iron_ingot", "count": 2},
        {"do": "give", "item": "ashvale_demo:iron_ingot", "count": 2, "to": "hero"},
    ]

    # Second call succeeds -> accepted and `once` consumed
    fail_flag["fail"] = False
    res2 = await desk.handle(dialogue, conv, ToolCall("gift_ingot", {}, "c2"), None)  # type: ignore[arg-type]
    assert res2 is not None and res2.status == "accepted"
    assert desk.tools("ASH_SMITH") == []

    # Engine ai.tool_call dispatcher delegates through link.mod_tool_call
    async def fake_mod_tool_call(npc: str, tool: str, args: dict[str, object]) -> dict[str, object]:
        return {"handled": True, "ok": True, "response": f"Luau handled {tool} for {npc}"}

    link2 = SimpleNamespace(listeners=[], snapshots={}, mod_tool_call=fake_mod_tool_call)
    desk2 = ModDesk(link2, tools=tools_cfg, on_tool_call=make_engine_tool_dispatcher(link2))  # type: ignore[arg-type]
    res3 = await desk2.handle(dialogue, conv, ToolCall("gift_ingot", {}, "c3"), None)  # type: ignore[arg-type]
    assert res3 is not None and res3.status == "accepted"
    assert res3.output == "Luau handled gift_ingot for ASH_SMITH"


def test_active_worldpack_story_policy_overrides_gothic_defaults(tmp_path: Path) -> None:
    from gothic_ai import contracts, deal_text, deals
    from gothic_ai.worldpack import GAMEDATA_DIR, reset_active_story_policy, set_active_story_policy

    ai_dir = tmp_path / "ash_ai"
    _write_json(ai_dir / "world.json", {"game_id": "ashvale", "title": "Ashvale"})
    _write_json(
        ai_dir / "story_policy.json",
        {
            "currency_item": "ASH_SILVER",
            "guild_labels": {"GIL_ASH_WRAITH": ["wraith", "призрак", "upiór"]},
        },
    )
    pack = WorldPack.from_dir(ai_dir, game_id="ashvale")
    tok = set_active_story_policy(pack)
    try:
        assert contracts.Give("ASH_SILVER", 10, "silver").text("en") == "10 gold"
        assert deal_text.term("GIL_ASH_WRAITH", "en") == "wraith"
        tool = deals._tool_for_currency(deals.PROPOSE_TOOL, "ASH_SILVER")
        assert "using ASH_SILVER for gold" in tool.description
    finally:
        reset_active_story_policy(tok)

    # Exported base-game AI pack includes wraths.json + story_policy.json and preserves Xardas wrath
    exported_ai = tmp_path / "exported_base_ai"
    exported_ai.mkdir()
    for name in ("world.json", "wraths.json", "story_policy.json"):
        (exported_ai / name).write_bytes((GAMEDATA_DIR / name).read_bytes())
    exported_pack = WorldPack.from_dir(exported_ai, game_id="base_gothic")
    assert "NONE_100_XARDAS" in exported_pack.wraths
    assert exported_pack.story_policy.get("currency_item") == "ITMI_GOLD"
