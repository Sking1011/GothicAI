import asyncio
import copy
import gc
import json
import logging
import time
import warnings
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from gothic_ai.amends import Amends, Brief, Proposal
from gothic_ai.chronicle import Chronicle
from gothic_ai.crime_law import CrimeLaw
from gothic_ai.crimes import Crimes
from gothic_ai.director import Director, Pacing
from gothic_ai.gamedata import script_symbol
from gothic_ai.gamedata.storygraph import StoryGraph, load
from gothic_ai.journal import Journal
from gothic_ai.llm import ToolCall
from gothic_ai.llm.fake import FakeBackend, FakeStep
from gothic_ai.llm.off import OffBackend
from gothic_ai.memory import MemoryStore
from gothic_ai.protocol import DialogChosen, Hello, Loading, Session, WorldLoaded
from gothic_ai.story import StoryPatches
from gothic_ai.trust import Trust
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import _until
from tests.test_director import GRAPH, HILDA, LOBART, NAMES, QUEST, SYMBOLS, _node

ANDRE, PECK = "MIL_311_ANDRE", "MIS_ANDRE_PECK"
JOIN, MISSION = "DIA_ANDRE_JOIN", "DIA_ANDRE_FIRSTMISSION"
LIE = f"caught:{LOBART}:{QUEST}"


@pytest.fixture
def graph(tmp_path: Path) -> StoryGraph:
    """Lobart's turnips, and Andre: joining the militia, a first mission."""
    g = copy.deepcopy(GRAPH)
    g["nodes"] += [
        _node(
            JOIN,
            ANDRE,
            [{"do": "set_guild", "npc": ["inst", "OTHER"], "guild": ["int", 2]}],
            description="Я готов вступить в ополчение!",
            permanent=True,
        ),
        _node(MISSION, ANDRE, [{"do": "set", "var": PECK, "value": ["int", 1]}], description="Есть задание?"),
    ]
    g["vars"][PECK] = {"readers": [], "writers": [MISSION], "others": []}
    path = tmp_path / "story.json"
    path.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    return load(path)


def _proposal(**change: Any) -> ToolCall:
    args = {
        "kind": "amends",
        "close": [JOIN],
        "lines": [
            {"speaker": "npc", "text": "Слыхал я, ты Лобарту про репу наврал."},
            {
                "speaker": "npc",
                "text": "Лжецов в ополчение не берём. Пятьдесят золотых штрафа — тогда поговорим.",
            },
        ],
        "to": "self",
        "gold": 50,
        "description": "Вот штраф — 50 золотых.",
        "amends_lines": [{"speaker": "npc", "text": "Ладно. Считай, забыли."}],
        "title": "Штраф за враньё",
        "journal_now": "Андре прослышал про репу Лобарта. Пока не заплачу 50 золотых, в ополчение не берёт.",
        "journal_done": "Я заплатил Андре штраф.",
        "reason": "Андре знает о лжи от Лобарта, ополчению лжецы не нужны",
    }
    return ToolCall("propose_amends", {**args, **change}, "c1")


async def _amends(
    fake: FakeGame, llm: FakeBackend, graph: StoryGraph, store: MemoryStore, *, crimes: bool = False
):
    fake.vars = {QUEST: 1, "KAPITEL": 1, PECK: 0}
    fake.npc_states = {n: {"state": "alive", "name": name} for n, name in {**NAMES, ANDRE: "Андре"}.items()}
    fake.symbols = {**SYMBOLS, ANDRE: "npc", PECK: "var"}
    link_cm = connected(fake)
    link = await link_cm.__aenter__()
    patches = StoryPatches(link, store)
    chronicle = Chronicle(link, store)
    director = Director(link, graph, patches, chronicle, llm, pacing=Pacing(cooldown_s=0), settle_s=0)
    deeds = Crimes(link, chronicle, names=lambda npc: NAMES.get(npc, npc)) if crimes else None
    amends = Amends(link, graph, patches, chronicle, director, llm, crimes=deeds)
    await _until(lambda: patches.branch is not None and chronicle.branch is not None)
    caught = {"fact": "caught", "quest": QUEST, "npc": LOBART, "name": "Лобарт", "title": "Убрать поле репы"}
    chronicle.record({**caught, "how": "видел сам", "day": 1})
    return link_cm, amends, chronicle


def _ops(fake: FakeGame) -> list[dict[str, Any]]:
    return [op for m in fake.graph for op in m["ops"]]


async def test_andre_hears_of_the_lie_and_asks_for_amends(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    try:
        assert {s.id for s in amends.stakes(ANDRE)} == {JOIN, MISSION} and amends.stakes(LOBART) == []
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None
        brief = llm.calls[0][1][0].content
        assert llm.cache_keys == ["amends"]  # its own connection (openai_responses.py)
        assert "Человек: Андре (MIL_311_ANDRE)" in brief and "Откуда: слух, рассказал Лобарт" in brief
        assert f"- {JOIN}: «Я готов вступить в ополчение!» — принимает в гильдию" in brief
        assert f"- {MISSION}: «Есть задание?» — даёт работу" in brief
        assert "уверял, что сделал «Убрать поле репы», а это неправда" in brief

        # the talk Andre starts, and joining closed until the hero pays
        ops = _ops(fake)
        talk = ops[0]["node"]
        assert (talk["id"], talk["npc"], talk["important"]) == (f"DIR_AMENDS_{ANDRE}_1_TALK", ANDRE, True)
        assert talk["lines"][0] == {"speaker": "self", "text": "Слыхал я, ты Лобарту про репу наврал."}
        assert ops[1] == {"op": "disable", "node": JOIN}
        assert "Пока не заплатит, для него закрыто: «Я готов вступить в ополчение!»" in amends.situation(
            ANDRE
        )

        # the hero has heard him out: the fine is offered
        await fake.send(type="dialog_chosen", npc=ANDRE, node=talk["id"], made=True)
        await _until(lambda: len(_ops(fake)) == 3)
        pay = _ops(fake)[2]["node"]
        assert pay["npc"] == ANDRE and pay["description"] == "Вот штраф — 50 золотых."
        assert pay["condition"] == [
            ">=",
            ["call", "NPC_HASITEMS", ["inst", "OTHER"], ["sym", "ITMI_GOLD"]],
            ["int", 50],
        ]
        assert {"do": "give", "item": "ITMI_GOLD", "count": 50, "to": "self"} in pay["effects"]

        # he pays: joining opens again, and Andre counts it
        await fake.send(type="dialog_chosen", npc=ANDRE, node=pay["id"], made=True)
        await _until(lambda: chronicle.facts("amends") != [])
        await _until(lambda: _ops(fake)[-1] == {"op": "enable", "node": JOIN})
        assert "He made amends for lying: «Убрать поле репы» — paid 50 gold" in Trust(
            chronicle
        ).situation(ANDRE)
        # Lobart was not paid: his word is still broken for him
        assert "He has lied to you before" in Trust(chronicle).situation(LOBART)
        # all of it is in the branch: a load brings back where it stands
        amends._load()
        assert amends.storylets[s.id].stage == "done"
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_a_rejected_storylet_and_one_who_does_not_care(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    wrong = _proposal(close=["DIA_LOBART_WORKNOW"], gold=500)
    none = ToolCall(
        "propose_amends", {**_proposal().arguments, "kind": "none", "reason": "не его дело"}, "c2"
    )
    llm = FakeBackend(script=[FakeStep("", [wrong]), FakeStep("", [none])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    try:
        assert await amends.consider(LIE, ANDRE, "Лобарт") is None
        why = chronicle.facts("amends_rejected")[0]["why"]
        assert any("close" in w for w in why) and any("gold: от 0 до 100" in w for w in why)
        assert "Отклонено" in llm.calls[1][1][-1].content
        assert chronicle.facts("amends_none")[0]["reason"] == "не его дело"
        assert _ops(fake) == []
        # asked once per lie
        assert await amends.consider(LIE, ANDRE, "Лобарт") is None and len(llm.calls) == 2
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_amends_to_the_one_lied_to(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[FakeStep("", [_proposal(to="victim", gold=20)])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    try:
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None and s.to == LOBART
        await fake.send(type="dialog_chosen", npc=ANDRE, node=s.talk, made=True)
        await _until(lambda: len(_ops(fake)) == 3)
        assert _ops(fake)[2]["node"]["npc"] == LOBART
        assert "требует, чтобы герой повинился перед тобой и заплатил тебе 20 золотых" in amends.situation(
            LOBART
        )
        await fake.send(type="dialog_chosen", npc=LOBART, node=s.pay, made=True)
        await _until(lambda: chronicle.facts("amends") != [])
        # Lobart was paid: the lie no longer breaks the hero's word with him
        line = Trust(chronicle).situation(LOBART) or ""
        assert "He has lied to you before" not in line and "He made amends for lying" in line
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_the_queue_skips_those_with_nothing_at_stake(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    import asyncio

    run = asyncio.create_task(amends.run())
    try:
        # the caught fact queued Lobart: nothing the hero comes to him for here, no model call
        chronicle.record(
            {
                "fact": "rumor",
                "quest": QUEST,
                "kind": "caught",
                "about": LOBART,
                "from": LOBART,
                "from_name": "Лобарт",
                "to": ANDRE,
                "hops": 1,
            }
        )
        await _until(lambda: chronicle.facts("amends_open") != [])
        assert len(llm.calls) == 1 and chronicle.facts("amends_open")[0]["npc"] == ANDRE
    finally:
        run.cancel()
        await link_cm.__aexit__(None, None, None)


async def test_one_confession_settles_both_who_asked_for_it(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    to_lobart = _proposal(to="victim", gold=0, description="Повиниться перед Лобартом")
    # joining is closed by the first: the second closes the mission
    also = _proposal(to="victim", gold=0, description="Повиниться перед Лобартом", close=[MISSION])
    llm = FakeBackend(script=[FakeStep("", [to_lobart]), FakeStep("", [also])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    try:
        first = await amends.consider(LIE, ANDRE, "Лобарт")
        assert first is not None
        # the next one asked about the same lie sees what is asked already
        amends.stakes = lambda npc: amends.__class__.stakes(amends, ANDRE)  # Hilda has the same dealings here
        second = await amends.consider(LIE, HILDA, "Лобарт")
        assert (
            second is not None
            and "тогда одна расплата закроет оба требования): Андре — повиниться — Лобарт"
            in llm.calls[1][1][0].content
        )
        for s in (first, second):
            await fake.send(type="dialog_chosen", npc=s.npc, node=s.talk, made=True)
        await _until(lambda: first.stage == "told" and second.stage == "told")
        # he confesses to Lobart once: both are settled, the other confession is gone from Lobart's menu
        await fake.send(type="dialog_chosen", npc=LOBART, node=first.pay, made=True)
        await _until(lambda: len(chronicle.facts("amends")) == 2)
        assert second.stage == "done"
        assert {"op": "remove_node", "node": second.pay} in _ops(fake)
        assert len(chronicle.facts("amends")) == 2
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_amends_made_in_a_deal(graph):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, store)
    try:
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None
        assert f"загладить вину за ложь ({LIE})" in (amends.situation(ANDRE) or "")
        # before the talk is even over Andre lets the hero off for 40 gold in a deal (deals.py)
        chronicle.record({"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 40, "silence": []})
        await _until(lambda: s.stage == "done")
        await _until(lambda: {"op": "enable", "node": JOIN} in _ops(fake))
        assert {"op": "remove_node", "node": s.talk} in _ops(fake)  # his talk leaves the menu
        fact = chronicle.facts("amends")[0]
        assert (fact["id"], fact["gold"], fact["lie"]) == (s.id, 40, LIE)
        assert "paid 40 gold" in (Trust(chronicle).situation(ANDRE) or "")
        amends._load()
        assert amends.storylets[s.id].stage == "done"
    finally:
        await link_cm.__aexit__(None, None, None)


CRIME = "theft-in-lobarts-house"
STOLEN = "ITMI_SILVERCUP"


def _crime(chronicle: Chronicle, *, kind: str = "theft") -> None:
    chronicle.record(
        {
            "fact": "crime",
            "id": CRIME,
            "kind": kind,
            "victim": LOBART,
            "owner": LOBART,
            "item": STOLEN if kind == "theft" else "",
            "count": 3 if kind == "theft" else 0,
            "witnesses": [HILDA],
            "community": "farm",
            "day": 1,
            "hour": 10,
            "minute": 0,
        }
    )


def _crime_proof(chronicle: Chronicle, how: str) -> None:
    if how == "seen":
        chronicle.record({"fact": "crime_seen", "crime": CRIME, "npc": LOBART})
    elif how == "rumor":
        chronicle.record({"fact": "rumor", "crime": CRIME, "from": HILDA, "to": LOBART, "hops": 1})
    else:
        chronicle.record({"fact": "testimony", "npc": LOBART, "witness": HILDA, "crime_told": [CRIME]})


def _crime_proposal(**change: Any) -> ToolCall:
    return _proposal(
        **{
            "close": [],
            "gold": 10,
            "lines": [
                {"speaker": "npc", "text": "Хильда видела, как ты взял мою чашу."},
                {"speaker": "npc", "text": "Плати за неё десять золотых."},
            ],
            "title": "Возместить Лобарту",
            "journal_now": "Лобарт требует десять золотых за чашу.",
            "journal_done": "Я возместил Лобарту ущерб.",
            **change,
        }
    )


@pytest.mark.parametrize("kind,how", [("theft", "seen"), ("theft", "rumor"), ("attack", "testimony")])
async def test_victim_gets_amends_only_after_learning_of_the_hero(graph, kind, how):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle, kind=kind)
        assert await amends.consider(f"crime:{CRIME}", LOBART, "") is None
        chronicle.record({"fact": "crime_suspected", "crime": CRIME, "npc": LOBART, "suspect": "PLAYER"})
        assert await amends.consider(f"crime:{CRIME}", LOBART, "") is None
        _crime_proof(chronicle, how)
        s = await amends.consider(
            f"crime:{CRIME}", LOBART, "видел сам" if how == "seen" else "слышал от Хильда"
        )
        assert s is not None and s.npc == LOBART and s.to == LOBART and s.close == []
        brief = llm.calls[0][1][0].content
        assert f"Дело: crime:{CRIME}" in brief and "Пострадавший: Лобарт" in brief
        assert (STOLEN in brief) == (kind == "theft")
        assert "подозревает" not in brief
        assert len(chronicle.facts("amends_open")) == 1
        assert await amends.consider(s.lie, LOBART, "снова слышал") is None
        assert await amends.consider(s.lie, HILDA, "видела сама") is None
        assert len(llm.calls) == 1
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("cover", [True, False])
async def test_old_covered_testimony_opens_amends_only_with_cover_disabled(graph, cover):
    fake = FakeGame(branch="A")
    link_cm, amends, chronicle = await _amends(
        fake, FakeBackend("…", delay=0), graph, MemoryStore(":memory:"), crimes=True
    )
    amends.crimes.cover = cover
    try:
        _crime(chronicle)
        chronicle.record({
            "fact": "testimony", "npc": LOBART, "witness": HILDA, "cover": "D1",
            "crime_saw": [CRIME], "crime_told": [],
        })
        assert (f"crime:{CRIME}" in amends.lies) is not cover
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_crime_payment_forgives_the_case_and_stops_its_news(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        chronicle.record({"fact": "crime_seen", "crime": CRIME, "npc": HILDA, "guild": 8, "npctype": 0})
        _crime_proof(chronicle, "rumor")
        law = CrimeLaw(amends.crimes)
        law.tick(1 * 1440 + 10 * 60)
        assert any(report.status == "pending" for report in law.deliveries())
        s = await amends.consider(f"crime:{CRIME}", LOBART, "слышал от Хильда")
        assert s is not None
        assert not chronicle.facts("forgiven")
        await fake.send(type="dialog_chosen", npc=LOBART, node=s.talk, made=True)
        await _until(lambda: s.stage == "told")
        await _until(lambda: any(op.get("node", {}).get("id") == s.pay for op in _ops(fake)))
        await fake.send(type="dialog_chosen", npc=LOBART, node=s.pay, made=True)
        await _until(lambda: bool(chronicle.facts("forgiven")))
        paid = chronicle.facts("forgiven")[0]
        assert (paid["npc"], paid["crime"], paid["paid"], paid["gold"]) == (LOBART, CRIME, True, 10)
        assert amends.crimes.known(LOBART)[0].forgiven
        law.tick(1 * 1440 + 11 * 60)
        assert all(report.status == "stopped" and report.reason == "repaid" for report in law.deliveries())
        # Crime compensation never creates a remembered lie or reopens a vanilla quest.
        fact = chronicle.facts("amends")[0]
        assert fact["crime"] == CRIME and "quest" not in fact and "about" not in fact
        assert "загладил вину за ложь" not in (Trust(chronicle, crimes=amends.crimes).situation(LOBART) or "")
        amends._load()
        assert amends.storylets[s.id].stage == "done"
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_crime_compensation_is_bounded_by_item_value(graph):
    fake = FakeGame(branch="A")
    fake.fields[STOLEN, "VALUE"] = 6
    llm = FakeBackend(
        script=[FakeStep("", [_crime_proposal(gold=19)]), FakeStep("", [_crime_proposal(gold=18)])], delay=0
    )
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "rumor")
        s = await amends.consider(f"crime:{CRIME}", LOBART, "слышал от Хильда")
        assert s is not None and s.gold == 18
        brief = llm.calls[0][1][0].content
        assert "Стоимость взятого: 18 золотых." in brief and "Предел расплаты: 18 золотых." in brief
        assert chronicle.facts("amends_rejected")[0]["why"] == ["gold: от 1 до 18"]
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_crime_repayment_in_a_deal_settles_amends(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "rumor")
        s = await amends.consider(f"crime:{CRIME}", LOBART, "слышал от Хильда")
        assert s is not None
        chronicle.record(
            {
                "fact": "forgiven",
                "crime": CRIME,
                "npc": LOBART,
                "paid": True,
                "hero_gives": [{"item": "ITMI_GOLD", "count": 12}],
            }
        )
        await _until(lambda: bool(chronicle.facts("amends")))
        assert s.stage == "done" and s.gold == 12
        assert len(chronicle.facts("forgiven")) == 1
        assert {"op": "remove_node", "node": s.talk} in _ops(fake)
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_no_crimes_does_not_start_amends_for_crime_facts(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"))
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        _crime_proof(chronicle, "rumor")
        _crime_proof(chronicle, "testimony")
        amends._load()
        assert await amends.consider(f"crime:{CRIME}", LOBART, "видел сам") is None
        assert not llm.calls and not chronicle.facts("amends_open")
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_saved_crime_amends_can_be_paid_with_crimes_disabled(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "rumor")
        created = await amends.consider(f"crime:{CRIME}", LOBART, "слышал от Хильда")
        assert created is not None
        amends.crimes = None
        amends._load()
        saved = amends.storylets[created.id]
        assert saved.lie not in amends.lies and amends._queue.empty()
        await fake.send(type="dialog_chosen", npc=LOBART, node=saved.talk, made=True)
        await _until(lambda: saved.stage == "told")
        await _until(lambda: any(op.get("node", {}).get("id") == saved.pay for op in _ops(fake)))
        await fake.send(type="dialog_chosen", npc=LOBART, node=saved.pay, made=True)
        await _until(lambda: bool(chronicle.facts("forgiven")))
        forgiven = chronicle.facts("forgiven")[0]
        assert (forgiven["crime"], forgiven["npc"], forgiven["paid"]) == (CRIME, LOBART, True)
        assert chronicle.facts("amends")[0]["crime"] == CRIME
        _crime_proof(chronicle, "seen")
        assert amends._queue.empty() and len(llm.calls) == 1
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_meeting_demand_reuses_existing_amends_and_its_payment(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        storylet = await amends.demand(LOBART, CRIME)
        assert storylet is not None
        assert await amends.demand(LOBART, CRIME) is storylet
        await fake.send(type="dialog_chosen", npc=LOBART, node=storylet.talk, made=True)
        await _until(lambda: storylet.stage == "told")
        assert await amends.demand(LOBART, CRIME) is storylet
        await fake.send(type="dialog_chosen", npc=LOBART, node=storylet.pay, made=True)
        await _until(lambda: bool(chronicle.facts("forgiven")))
        assert not amends.active_crime(LOBART, CRIME)
        assert await amends.demand(LOBART, CRIME) is None
        assert len(llm.calls) == 1 and chronicle.facts("forgiven")[0]["paid"]
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("proposal", ["none", "invalid"])
async def test_meeting_rule_requires_validated_amends_even_if_model_declines(graph, proposal):
    fake = FakeGame(branch="A")
    args = {"kind": "none"} if proposal == "none" else {"gold": 5000}
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal(**args)])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        storylet = await amends.demand(LOBART, CRIME)
        assert storylet is not None and 1 <= storylet.gold <= 50
        assert len(llm.calls) == 2 and not chronicle.facts("amends_none")
        assert "Правило встречи уже решило" in llm.calls[0][1][0].content
        talk = next(op["node"] for op in _ops(fake) if op.get("node", {}).get("id") == storylet.talk)
        assert talk["important"] and len(talk["lines"]) >= 2
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_meeting_demand_without_model_uses_the_rule_and_no_request(graph):
    fake = FakeGame(branch="A")
    llm = OffBackend()
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        storylet = await amends.demand(LOBART, CRIME)
        assert storylet is not None and 1 <= storylet.gold <= 50
        assert llm.attempts == [] and llm.used == []
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("resolution", ["silenced", "died"])
async def test_silence_and_death_withdraw_native_amends_and_survive_reload(graph, resolution):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        storylet = await amends.demand(LOBART, CRIME)
        assert storylet is not None
        chronicle.record({"fact": resolution, "npc": LOBART, "crime": CRIME})
        await _until(lambda: bool(chronicle.facts("amends_withdrawn")))
        assert {"op": "remove_node", "node": storylet.talk} in _ops(fake)
        assert not amends.active_crime(LOBART, CRIME)
        assert await amends.demand(LOBART, CRIME) is None
        amends._load()
        assert amends.storylets[storylet.id].stage == "done"
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("change", ["silenced", "forgiven", "died", "branch"])
async def test_inflight_meeting_demand_does_not_create_dialog_after_knowledge_or_load_changes(graph, change):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0, first=0.1)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        demand = asyncio.create_task(amends.demand(LOBART, CRIME))
        await _until(lambda: bool(llm.calls))
        if change == "branch":
            await fake.send(type="loading")
            await fake.send(type="session", branch="B", parent=None, parent_seq=0, reason="load")
            await _until(lambda: chronicle.branch == "B")
        else:
            chronicle.record({"fact": change, "npc": LOBART, "crime": CRIME})
        assert await demand is None
        assert not chronicle.facts("amends_open")
        assert not any(op.get("op") == "add_node" for op in _ops(fake))
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_meeting_demand_accepts_known_owner_when_victim_field_is_empty(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    try:
        _crime(chronicle)
        case = {**chronicle.facts("crime")[0], "id": "OWN", "victim": ""}
        chronicle.record(case)
        chronicle.record({"fact": "crime_seen", "crime": "OWN", "npc": LOBART})
        storylet = await amends.demand(LOBART, "OWN")
        assert storylet is not None and storylet.to == LOBART
    finally:
        await link_cm.__aexit__(None, None, None)


async def test_cancelled_demand_removes_talk_already_sent_without_storylet(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    original_apply = amends.patches.apply
    sent = asyncio.Event()

    async def waiting_for_ack(op: dict[str, Any]) -> None:
        if op.get("op") == "add_node":
            # The engine has applied TALK, while StoryPatches.apply still awaits its result.
            await amends.link.patch_graph([op])
            sent.set()
            await asyncio.Event().wait()
        else:
            await original_apply(op)

    amends.patches.apply = waiting_for_ack
    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        demand = asyncio.create_task(amends.demand(LOBART, CRIME))
        await sent.wait()
        demand.cancel()
        with pytest.raises(asyncio.CancelledError):
            await demand
        talk = next(op["node"]["id"] for op in _ops(fake) if op.get("op") == "add_node")
        assert {"op": "remove_node", "node": talk} in _ops(fake)
        assert not amends.storylets and not chronicle.facts("amends_open")
    finally:
        amends.patches.apply = original_apply
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("callback", ["talk", "paid", "forgiven"])
@pytest.mark.parametrize("loading", [False, True])
async def test_dialog_callback_does_not_write_loaded_branch_during_pending_patch_ack(
    graph, callback, loading
):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    link_cm, amends, chronicle = await _amends(fake, llm, graph, MemoryStore(":memory:"), crimes=True)
    original_patch = amends.link.patch_graph
    sent, acknowledge = asyncio.Event(), asyncio.Event()

    async def waiting_for_ack(ops, *, replace=False):
        await original_patch(ops, replace=replace)
        if not replace and not sent.is_set():
            # The native operation already ran; its delayed acknowledgement must not
            # let StoryPatches or the callback record that old operation in branch B.
            sent.set()
            await acknowledge.wait()

    try:
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        storylet = await amends.demand(LOBART, CRIME)
        assert storylet is not None
        # Restored Amends can also reopen native dialogs. Two entries prove that
        # loading during the first await cannot send the next mutation to the new world.
        storylet.close = [JOIN, MISSION]
        amends.link.patch_graph = waiting_for_ack
        if callback == "forgiven":
            chronicle.record({"fact": "forgiven", "npc": LOBART, "crime": CRIME})
        else:
            await fake.send(
                type="dialog_chosen", npc=LOBART,
                node=storylet.talk if callback == "talk" else storylet.pay, made=True,
            )
        await asyncio.wait_for(sent.wait(), 1)
        pending = tuple(amends._background)
        old_ops = len(_ops(fake))
        if loading:
            await fake.send(type="loading")
            await _until(lambda: amends._loading)
        await fake.send(type="session", branch="B", parent=None, parent_seq=0, reason="load")
        await _until(lambda: chronicle.branch == "B")
        acknowledge.set()
        await asyncio.gather(*pending, return_exceptions=True)
        assert not amends.storylets
        assert amends.patches.ops() == []
        assert chronicle.facts() == []
        assert _ops(fake)[old_ops:] == []
    finally:
        acknowledge.set()
        amends.link.patch_graph = original_patch
        await link_cm.__aexit__(None, None, None)


class _FakeDialogue:
    def __init__(self) -> None:
        self.extensions: list[Any] = []
        self.remembered: list[tuple[str, str, str]] = []

    def remember(self, npc: str, name: str, text: str) -> None:
        self.remembered.append((npc, name, text))


class _SlowAmendsGame(FakeGame):
    def __init__(
        self,
        *,
        hold_msg: str | None = None,
        hold_nth: int = 1,
        hold_graph_op: str | None = None,
        reject_disable: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.hold_msg = hold_msg
        self.hold_nth = hold_nth
        self.hold_graph_op = hold_graph_op
        self.reject_disable = reject_disable
        self.held_seen = asyncio.Event()
        self.release_held: asyncio.Future[None] | None = None

    async def handle(self, msg: dict[str, Any]) -> None:
        msg_type = msg["type"]
        if (
            self.reject_disable
            and msg_type == "graph_patch"
            and not msg.get("replace")
            and any(op.get("op") == "disable" for op in msg["ops"])
        ):
            self.graph.append(msg)
            if msg.get("req"):
                await self.send(type="result", req=msg["req"], ok=False, error="op 0: no dialog BAD")
            return

        matches_graph = (
            msg_type != "graph_patch"
            or (
                not msg.get("replace")
                and (
                    self.hold_graph_op is None
                    or any(op.get("op") == self.hold_graph_op for op in msg["ops"])
                )
            )
        )
        if self.hold_msg == msg_type and matches_graph:
            if self.hold_nth > 1:
                self.hold_nth -= 1
                await super().handle(msg)
                return
            self.hold_msg = None
            self.hold_graph_op = None
            if msg_type == "graph_patch":
                self.graph.append(msg)
            self.held_seen.set()
            release = self.release_held
            assert release is not None

            async def finish() -> None:
                await release
                if msg_type == "graph_patch":
                    if msg.get("req"):
                        await self.send(type="result", req=msg["req"], ok=True)
                    return
                await FakeGame.handle(self, msg)

            self._spawn(finish())
            return

        await super().handle(msg)


def _setup_fake_world(fake: FakeGame) -> None:
    fake.vars = {QUEST: 1, "KAPITEL": 1, PECK: 0}
    fake.npc_states = {n: {"state": "alive", "name": name} for n, name in {**NAMES, ANDRE: "Андре"}.items()}
    fake.symbols = {**SYMBOLS, ANDRE: "npc", PECK: "var"}


@asynccontextmanager
async def _amends_env(
    fake: FakeGame,
    graph: StoryGraph,
    *,
    llm: FakeBackend | OffBackend | None = None,
    store: MemoryStore | None = None,
    crimes: bool = False,
    record_caught: bool = True,
    with_dialogue: bool = False,
):
    _setup_fake_world(fake)
    mem = MemoryStore(":memory:") if store is None else store
    backend = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0) if llm is None else llm
    dialogue = _FakeDialogue() if with_dialogue else None
    journal_entries: list[dict[str, Any]] = []
    names = {**NAMES, ANDRE: "Андре"}
    async with connected(fake) as link:
        patches = StoryPatches(link, mem)
        chronicle = Chronicle(link, mem)
        director = Director(
            link, graph, patches, chronicle, backend, pacing=Pacing(cooldown_s=0), settle_s=0,
        )
        deeds = Crimes(link, chronicle, names=lambda npc: names.get(npc, npc)) if crimes else None
        amends = Amends(
            link,
            graph,
            patches,
            chronicle,
            director,
            backend,
            dialogue=dialogue,
            journal=Journal(journal_entries.append),
            crimes=deeds,
        )
        if fake.branch is not None:
            await _until(lambda: patches.branch == fake.branch and chronicle.branch == fake.branch)
            if record_caught:
                chronicle.record(
                    {"fact": "caught", "quest": QUEST, "npc": LOBART, "name": "Лобарт",
                     "title": "Убрать поле репы", "how": "видел сам", "day": 1}
                )
        try:
            yield SimpleNamespace(
                link=link,
                store=mem,
                patches=patches,
                chronicle=chronicle,
                director=director,
                amends=amends,
                dialogue=dialogue,
                journal=journal_entries,
            )
        finally:
            rel = getattr(fake, "release_held", None)
            if rel is not None and not rel.done():
                rel.set_result(None)
            await amends.close()
            if chronicle._background or patches._background:
                await asyncio.gather(*chronicle._background, *patches._background, return_exceptions=True)
            if store is None:
                mem.close()


async def _switch_branch(
    fake: FakeGame,
    patches: StoryPatches,
    chronicle: Chronicle,
    amends: Amends,
    *,
    branch: str,
    parent: str,
    parent_seq: int,
) -> int:
    prev_graph = len(fake.graph)
    await fake.send(type="loading")
    await _until(lambda: amends._loading)
    await fake.send(type="session", branch=branch, parent=parent, parent_seq=parent_seq, reason="load")
    await _until(
        lambda: (
            patches.branch == branch
            and chronicle.branch == branch
            and not amends._loading
            and not amends._background
            and len(fake.graph) > prev_graph
            and fake.graph[-1].get("replace") is True
        )
    )
    return len(fake.graph) - 1


def _record_andre_crime(chronicle: Chronicle) -> None:
    chronicle.record(
        {
            "fact": "crime",
            "id": CRIME,
            "kind": "theft",
            "victim": ANDRE,
            "owner": ANDRE,
            "item": STOLEN,
            "count": 3,
            "witnesses": [HILDA],
            "community": "city",
            "day": 1,
            "hour": 10,
            "minute": 0,
        }
    )
    chronicle.record({"fact": "crime_seen", "crime": CRIME, "npc": ANDRE})


async def test_loading_world_loaded_restores_operations_and_preserves_queued_and_interrupted_work(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(
        script=[
            FakeStep("", [_crime_proposal()]),
            FakeStep("", [_proposal()]),
            FakeStep("", [_proposal()]),
        ],
        delay=0,
    )
    async with _amends_env(fake, graph, llm=llm, crimes=True) as env:
        amends, chronicle, link = env.amends, env.chronicle, env.link
        gen0 = amends._seen_world_gen

        # 1) Item queued before Loading is preserved on same-branch WorldLoaded without duplicating looked.
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        assert not amends._queue.empty()
        await fake.send(type="loading")
        await _until(lambda: amends._loading)
        assert amends._queue.empty()
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: not amends._loading and link.world == "OLDWORLD.ZEN")
        assert amends._seen_world_gen == link.world_generation > gen0

        # 2) Item interrupted during pacing.wait by Loading is also re-considered after WorldLoaded.
        waiting = asyncio.Event()
        orig_wait = env.director.pacing.wait

        async def _signalling_wait(busy, *, wake=None):
            waiting.set()
            await orig_wait(busy, wake=wake)

        run_task = asyncio.create_task(amends.run())
        try:
            await _until(lambda: len(chronicle.facts("amends_open")) == 1)
            assert amends.looked[f"crime:{CRIME}"] == [LOBART]

            env.director.pacing.cooldown_s = 30.0
            env.director.pacing.last = time.monotonic()
            env.director.pacing.wait = _signalling_wait
            chronicle.record(
                {
                    "fact": "rumor", "quest": QUEST, "kind": "caught", "about": LOBART,
                    "from": LOBART, "from_name": "Лобарт", "to": ANDRE, "hops": 1,
                }
            )
            await waiting.wait()
            env.director.pacing.cooldown_s = 0.0
            await fake.send(type="loading")
            await _until(lambda: amends._loading)
            assert amends.looked.get(LIE, []) == []

            await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
            await _until(lambda: not amends._loading and link.world == "NEWWORLD.ZEN")
            await _until(lambda: len(chronicle.facts("amends_open")) == 2)

            assert amends._seen_world_gen == link.world_generation
            assert amends.looked[LIE] == [ANDRE]
            assert len(llm.calls) == 2

            # 3) consider() and demand() work normally after WorldLoaded.
            assert await amends.demand(LOBART, CRIME) is next(
                s for s in amends.storylets.values() if s.lie == f"crime:{CRIME}"
            )
            chronicle.record({"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 10, "silence": []})
            await _until(lambda: not amends._background)
            chronicle.record(
                {"fact": "caught", "quest": "Q2", "npc": LOBART, "name": "Лобарт", "title": "Q2"}
            )
            s2 = await amends.consider(f"caught:{LOBART}:Q2", ANDRE, "Лобарт")
            assert s2 is not None
            chronicle.record(
                {"fact": "deal", "npc": ANDRE, "forgive": [f"caught:{LOBART}:Q2"], "gold": 5, "silence": []}
            )
            await _until(lambda: not amends._background)

            # 4) Queued/paused work on A never leaks across a Session switch to branch B.
            seq_a = env.store.head("A")
            waiting.clear()
            env.director.pacing.cooldown_s = 30.0
            env.director.pacing.last = time.monotonic()
            calls_before = len(llm.calls)
            chronicle.record(
                {"fact": "caught", "quest": "Q3", "npc": LOBART, "name": "Лобарт", "title": "Q3"}
            )
            chronicle.record(
                {
                    "fact": "rumor", "quest": "Q3", "kind": "caught", "about": LOBART,
                    "from": LOBART, "from_name": "Лобарт", "to": ANDRE, "hops": 1,
                }
            )
            await waiting.wait()
            env.director.pacing.cooldown_s = 0.0
            await _switch_branch(
                fake, env.patches, chronicle, amends, branch="B", parent="A", parent_seq=seq_a
            )
            assert len(llm.calls) == calls_before
            assert len(chronicle.facts("amends_open")) == 3
            assert f"caught:{LOBART}:Q3" not in [f.get("lie") for f in chronicle.facts("amends_open")]
            assert not any(s.lie == f"caught:{LOBART}:Q3" for s in amends.storylets.values())
        finally:
            await amends.close()
            await asyncio.wait_for(run_task, timeout=1.0)


async def test_direct_world_loaded_preserves_queued_lies_without_duplicating_same_generation(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0)
    async with _amends_env(fake, graph, llm=llm) as env:
        amends, chronicle, link = env.amends, env.chronicle, env.link
        chronicle.record(
            {
                "fact": "rumor", "quest": QUEST, "kind": "caught", "about": LOBART,
                "from": LOBART, "from_name": "Лобарт", "to": ANDRE, "hops": 1,
            }
        )
        assert not amends._queue.empty()
        gen0, world0 = amends._seen_world_gen, amends._world

        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: link.world == "OLDWORLD.ZEN" and amends._seen_world_gen == link.world_generation)
        assert amends._seen_world_gen > gen0 and amends._world > world0

        # Duplicate WorldLoaded at the same world_generation must be ignored without duplicating items.
        world1 = amends._world
        amends._on_message(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
        assert amends._world == world1

        run_task = asyncio.create_task(amends.run())
        try:
            await _until(lambda: len(chronicle.facts("amends_open")) == 1)
            assert len(llm.calls) == 1
            assert amends.looked[LIE] == [ANDRE]
            assert amends._queue.empty()
        finally:
            await amends.close()
            await asyncio.wait_for(run_task, timeout=1.0)


@pytest.mark.parametrize("stage", ["story", "crime_price", "with_symbols", "patches_apply"])
@pytest.mark.parametrize("trigger", ["loading", "session", "world_loaded", "hello", "close", "link_closed"])
async def test_inflight_consider_and_try_world_or_session_invalidation_aborts_cleanly(
    graph, stage: str, trigger: str
):
    is_crime = stage == "crime_price"
    story_nth = 2 if stage == "story" else (3 if stage == "with_symbols" else 1)
    fake = _SlowAmendsGame(
        branch="A",
        hold_msg="story_eval" if is_crime else ("graph_patch" if stage == "patches_apply" else "story_state"),
        hold_nth=story_nth,
        hold_graph_op="disable" if stage == "patches_apply" else None,
    )
    fake.fields[STOLEN, "VALUE"] = 6
    proposal = _crime_proposal(close=[JOIN]) if is_crime else _proposal()
    llm = FakeBackend(script=[FakeStep("", [proposal])], delay=0)
    async with _amends_env(fake, graph, llm=llm, crimes=is_crime) as env:
        amends, chronicle, link = env.amends, env.chronicle, env.link
        if is_crime:
            _record_andre_crime(chronicle)
        key = f"crime:{CRIME}" if is_crime else LIE
        seq_before = env.store.head("A")

        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(
            amends.demand(ANDRE, CRIME) if is_crime else amends.consider(LIE, ANDRE, "Лобарт")
        )
        await fake.held_seen.wait()
        assert amends.looked.get(key, []) == []
        ops_at_hold = len(_ops(fake))

        replay_idx: int | None = None
        if trigger == "loading":
            await fake.send(type="loading")
            await _until(lambda: amends._loading)
        elif trigger == "session":
            replay_idx = await _switch_branch(
                fake, env.patches, chronicle, amends, branch="B", parent="A", parent_seq=seq_before
            )
        elif trigger == "world_loaded":
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: link.world == "OLDWORLD.ZEN")
        elif trigger == "hello":
            before_w = amends._world
            await fake.send(type="hello", protocol=fake.protocol, client="fake", codepage="utf-8")
            await _until(lambda: amends._world > before_w)
        elif trigger == "close":
            await amends.close()
        else:
            link.closed.set()

        fake.release_held.set_result(None)
        assert await task is None

        assert amends.looked.get(key, []) == []
        assert amends.storylets == {}
        assert chronicle.facts("amends_open") == []
        assert chronicle.facts("amends_rejected") == []
        assert env.director.pacing.last == float("-inf")
        if trigger == "session":
            assert replay_idx is not None
            assert fake.graph[replay_idx + 1 :] == []
            assert not any(
                json.loads(f)["fact"] in {"amends_open", "amends_rejected"} for f in env.store.facts("A")
            )
        elif stage == "patches_apply":
            # TALK was sent before disable was held; no rollback op may be sent to an invalid world.
            assert _ops(fake)[ops_at_hold:] == []


@pytest.mark.parametrize("stage", ["with_symbols", "patches_apply"])
@pytest.mark.parametrize("change", ["silenced", "forgiven"])
async def test_inflight_crime_knowledge_invalidation_aborts_and_rolls_back_talk(
    graph, stage: str, change: str
):
    fake = _SlowAmendsGame(
        branch="A",
        hold_msg="graph_patch" if stage == "patches_apply" else "story_state",
        hold_nth=3 if stage == "with_symbols" else 1,
        hold_graph_op="disable" if stage == "patches_apply" else None,
    )
    fake.fields[STOLEN, "VALUE"] = 6
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal(close=[JOIN])])], delay=0)
    async with _amends_env(fake, graph, llm=llm, crimes=True) as env:
        amends, chronicle = env.amends, env.chronicle
        _record_andre_crime(chronicle)
        key = f"crime:{CRIME}"

        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(amends.consider(key, ANDRE, "видел сам"))
        await fake.held_seen.wait()
        assert amends.looked.get(key, []) == []

        fact: dict[str, Any] = {"fact": change, "npc": ANDRE, "crime": CRIME}
        if change == "forgiven":
            fact["paid"] = True
        chronicle.record(fact)

        fake.release_held.set_result(None)
        assert await task is None

        assert amends.looked.get(key, []) == []
        assert amends.storylets == {}
        assert chronicle.facts("amends_open") == []
        assert chronicle.facts("amends_rejected") == []
        assert amends.patches_nodes() == set()
        if stage == "patches_apply":
            assert {"op": "remove_node", "node": f"DIR_AMENDS_{ANDRE}_1_TALK"} in _ops(fake)


async def test_disconnect_during_patches_apply_aborts_without_rollback_or_rejected(graph):
    fake = _SlowAmendsGame(branch="A", hold_msg="graph_patch", hold_graph_op="disable")
    async with _amends_env(fake, graph) as env:
        amends, chronicle, link = env.amends, env.chronicle, env.link
        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(amends.consider(LIE, ANDRE, "Лобарт"))
        await fake.held_seen.wait()
        ops_at_hold = len(_ops(fake))

        assert fake.ws is not None
        await fake.ws.close()
        await _until(lambda: link.closed.is_set())

        assert await task is None
        assert amends.looked.get(LIE, []) == []
        assert amends.storylets == {}
        assert chronicle.facts("amends_open") == []
        assert chronicle.facts("amends_rejected") == []
        assert env.director.pacing.last == float("-inf")
        assert _ops(fake)[ops_at_hold:] == []


@pytest.mark.parametrize("failure", ["game_error", "timeout"])
async def test_try_disable_failure_triggers_talk_rollback_without_storylet_or_fact(graph, failure: str):
    fake = _SlowAmendsGame(branch="A", reject_disable=failure == "game_error")
    async with _amends_env(fake, graph) as env:
        amends, chronicle = env.amends, env.chronicle
        if failure == "timeout":
            orig_apply = amends.patches.apply

            async def _timeout_disable(op: dict[str, Any]) -> None:
                if op.get("op") == "disable":
                    raise TimeoutError("timed out")
                await orig_apply(op)

            amends.patches.apply = _timeout_disable

        story = await env.director.story()
        brief = Brief(amends.lies[LIE], ANDRE, "Андре", "", "слух", amends.stakes(ANDRE), True)
        made, errors = await amends._try(Proposal.of(_proposal().arguments), brief, story)

        assert made is None and errors
        assert {"op": "remove_node", "node": f"DIR_AMENDS_{ANDRE}_1_TALK"} in _ops(fake)
        assert amends.patches_nodes() == set()
        assert amends.storylets == {}
        assert chronicle.facts("amends_open") == []
        assert chronicle.facts("amends_rejected") == []


@pytest.mark.parametrize("transition", ["session_b", "world_loaded"])
async def test_interrupted_told_guards_stage_and_reconciles_only_on_same_branch(graph, transition: str):
    fake = _SlowAmendsGame(branch="A")
    async with _amends_env(fake, graph) as env:
        amends, chronicle = env.amends, env.chronicle
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None and s.stage == "open"
        seq_after_open = env.store.head("A")

        fake.hold_msg = "graph_patch"
        fake.hold_graph_op = "add_node"
        fake.release_held = asyncio.get_running_loop().create_future()
        await fake.send(type="dialog_chosen", npc=ANDRE, node=s.talk, made=True)
        await fake.held_seen.wait()
        assert s.stage == "open"
        pending = tuple(amends._background)

        if transition == "session_b":
            await _switch_branch(
                fake, env.patches, chronicle, amends, branch="B", parent="A", parent_seq=seq_after_open
            )
            fake.release_held.set_result(None)
            await asyncio.gather(*pending, return_exceptions=True)

            assert s.stage == "open"
            assert amends.storylets[s.id].stage == "open"
            assert chronicle.facts("amends_told") == []
            assert not any(json.loads(f)["fact"] == "amends_told" for f in env.store.facts("A"))
            assert script_symbol(s.pay) not in amends.patches_nodes()
        else:
            await fake.send(type="loading")
            await _until(lambda: amends._loading)
            assert s.stage == "open"
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not amends._loading and env.link.world == "OLDWORLD.ZEN")
            await _until(lambda: not amends._background)
            fake.release_held.set_result(None)
            await asyncio.gather(*pending, return_exceptions=True)

            assert s.stage == "told"
            assert len(chronicle.facts("amends_told")) == 1
            assert script_symbol(s.pay) in amends.patches_nodes()


@pytest.mark.parametrize("flow", ["withdraw", "paid", "forgiven"])
@pytest.mark.parametrize("transition", ["session_b", "world_loaded"])
async def test_interrupted_withdraw_and_settle_guard_stage_and_gold_and_reconcile(
    graph, flow: str, transition: str
):
    is_crime = flow == "withdraw"
    proposal = _crime_proposal(close=[JOIN, MISSION]) if is_crime else _proposal(close=[JOIN, MISSION])
    fake = _SlowAmendsGame(branch="A")
    fake.fields[STOLEN, "VALUE"] = 6
    llm = FakeBackend(script=[FakeStep("", [proposal])], delay=0)
    async with _amends_env(fake, graph, llm=llm, crimes=is_crime) as env:
        amends, chronicle = env.amends, env.chronicle
        if is_crime:
            _record_andre_crime(chronicle)
            s = await amends.demand(ANDRE, CRIME)
        else:
            s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None and s.close == [JOIN, MISSION]
        orig_gold = s.gold
        seq_before_trigger = env.store.head("A")

        fake.hold_msg = "graph_patch"
        fake.hold_graph_op = "enable"
        fake.hold_nth = 2
        fake.release_held = asyncio.get_running_loop().create_future()
        if flow == "withdraw":
            chronicle.record({"fact": "silenced", "npc": ANDRE, "crime": CRIME})
        elif flow == "paid":
            await fake.send(type="dialog_chosen", npc=ANDRE, node=s.pay, made=True)
        else:
            chronicle.record({"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 40, "silence": []})
        await fake.held_seen.wait()
        assert s.stage != "done" and s.gold == orig_gold
        pending = tuple(amends._background)

        if transition == "session_b":
            replay_idx = await _switch_branch(
                fake, env.patches, chronicle, amends, branch="B", parent="A", parent_seq=seq_before_trigger
            )
            fake.release_held.set_result(None)
            await asyncio.gather(*pending, return_exceptions=True)

            assert s.stage != "done" and s.gold == orig_gold
            assert amends.storylets[s.id].stage == "open"
            assert chronicle.facts("amends") == []
            assert chronicle.facts("amends_withdrawn") == []
            assert fake.graph[replay_idx + 1 :] == []
        else:
            await fake.send(type="loading")
            await _until(lambda: amends._loading)
            assert s.stage != "done" and s.gold == orig_gold
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not amends._loading and env.link.world == "OLDWORLD.ZEN")
            await _until(lambda: not amends._background)
            fake.release_held.set_result(None)
            await asyncio.gather(*pending, return_exceptions=True)

            expected_fact = "amends_withdrawn" if flow == "withdraw" else "amends"
            assert s.stage == "done"
            assert s.gold == (40 if flow == "forgiven" else orig_gold)
            assert len(chronicle.facts(expected_fact)) == 1
            assert {"op": "enable", "node": MISSION} in _ops(fake)


async def test_withdraw_crimes_ignores_loading_and_enable_failure_aborts_settlement(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()]), FakeStep("", [_proposal()])], delay=0)
    async with _amends_env(fake, graph, llm=llm, crimes=True) as env:
        amends, chronicle = env.amends, env.chronicle
        _crime(chronicle)
        _crime_proof(chronicle, "seen")
        crime_s = await amends.demand(LOBART, CRIME)
        assert crime_s is not None

        # 1) _withdraw_crimes ignores work while self._loading is True.
        await fake.send(type="loading")
        await _until(lambda: amends._loading)
        ops_before = len(_ops(fake))
        chronicle.record({"fact": "silenced", "npc": LOBART, "crime": CRIME})
        await amends._withdraw_crimes(token=amends._token())
        assert crime_s.stage == "open"
        assert chronicle.facts("amends_withdrawn") == []
        assert _ops(fake)[ops_before:] == []

    # 2) enable failure in _withdraw_crimes and _settle aborts without marking done or recording facts.
    fake2 = FakeGame(branch="A")
    llm2 = FakeBackend(script=[FakeStep("", [_crime_proposal()]), FakeStep("", [_proposal()])], delay=0)
    async with _amends_env(fake2, graph, llm=llm2, crimes=True) as env2:
        amends2, chronicle2 = env2.amends, env2.chronicle
        _crime(chronicle2)
        _crime_proof(chronicle2, "seen")
        crime_s2 = await amends2.demand(LOBART, CRIME)
        assert crime_s2 is not None
        crime_s2.close = ["BAD"]
        chronicle2.record({"fact": "silenced", "npc": LOBART, "crime": CRIME})
        await _until(lambda: not amends2._background)
        assert crime_s2.stage != "done"
        assert chronicle2.facts("amends_withdrawn") == []

        lie_s = await amends2.consider(LIE, ANDRE, "Лобарт")
        assert lie_s is not None and lie_s.gold == 50
        lie_s.close = [JOIN, "BAD"]
        chronicle2.record({"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 40, "silence": []})
        await _until(lambda: not amends2._background)
        assert lie_s.stage != "done"
        assert lie_s.gold == 50
        assert chronicle2.facts("amends") == []


async def test_historical_deal_predating_amends_open_does_not_settle_during_reconcile(graph):
    fake = FakeGame(branch="A")
    async with _amends_env(fake, graph) as env:
        amends, chronicle = env.amends, env.chronicle
        deal_seq = chronicle.record(
            {"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 10, "silence": []}
        )
        assert deal_seq is not None
        await _until(lambda: not amends._background)

        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None and s.stage == "open" and s.gold == 50
        assert amends._opened_seq[s.id] > deal_seq

        await fake.send(type="loading")
        await _until(lambda: amends._loading)
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: not amends._loading and not amends._background)
        assert s.stage == "open" and s.gold == 50 and chronicle.facts("amends") == []

        await _switch_branch(
            fake, env.patches, chronicle, amends, branch="B", parent="A", parent_seq=env.store.head("A")
        )
        reloaded = amends.storylets[s.id]
        assert reloaded.stage == "open" and reloaded.gold == 50 and chronicle.facts("amends") == []


async def test_storylet_lock_serialization_and_case_normalization(graph):
    # 1) _forgiven (deal with lower-case npc) holds _storylet_lock while lower-case DialogChosen(_told) races.
    fake = _SlowAmendsGame(branch="A")
    async with _amends_env(fake, graph) as env:
        amends, chronicle = env.amends, env.chronicle
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None

        fake.hold_msg = "graph_patch"
        fake.hold_graph_op = "remove_node"
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record({"fact": "deal", "npc": ANDRE.lower(), "forgive": [LIE], "gold": 30, "silence": []})
        await fake.held_seen.wait()

        await fake.send(type="dialog_chosen", npc=ANDRE.lower(), node=s.talk.lower(), made=True)
        await _until(lambda: len(amends._background) >= 2)
        fake.release_held.set_result(None)
        await _until(lambda: not amends._background)

        assert s.stage == "done" and s.gold == 30
        assert chronicle.facts("amends_told") == []
        assert len(chronicle.facts("amends")) == 1
        assert script_symbol(s.pay) not in amends.patches_nodes()

    # 2) _told (lower-case DialogChosen) holds _storylet_lock while lower-case forgiven races on CrimeCase.
    fake2 = _SlowAmendsGame(branch="A")
    llm2 = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    async with _amends_env(fake2, graph, llm=llm2, crimes=True) as env2:
        amends2, chronicle2 = env2.amends, env2.chronicle
        _crime(chronicle2)
        _crime_proof(chronicle2, "seen")
        s2 = await amends2.demand(LOBART, CRIME)
        assert s2 is not None

        fake2.hold_msg = "graph_patch"
        fake2.hold_graph_op = "add_node"
        fake2.release_held = asyncio.get_running_loop().create_future()
        await fake2.send(type="dialog_chosen", npc=LOBART.lower(), node=s2.talk.lower(), made=True)
        await fake2.held_seen.wait()

        chronicle2.record(
            {
                "fact": "forgiven", "npc": LOBART.lower(), "crime": CRIME, "paid": True,
                "hero_gives": [{"item": "ITMI_GOLD", "count": 15}],
            }
        )
        await _until(lambda: len(amends2._background) >= 2)
        fake2.release_held.set_result(None)
        await _until(lambda: not amends2._background)

        assert s2.stage == "done" and s2.gold == 15
        assert script_symbol(s2.pay) not in amends2.patches_nodes()
        assert {"op": "remove_node", "node": s2.pay} in _ops(fake2)
        assert len(chronicle2.facts("amends")) == 1


async def test_close_is_idempotent_cleans_listeners_exits_run_and_guards_calls(graph, caplog):
    fake = FakeGame(branch="A")
    async with _amends_env(fake, graph, crimes=True, with_dialogue=True) as env:
        amends, chronicle, link, dialogue = env.amends, env.chronicle, env.link, env.dialogue
        assert dialogue is not None
        assert amends._on_fact in chronicle.on_fact
        assert amends._on_message in link.listeners
        assert amends in dialogue.extensions

        run_task = asyncio.create_task(amends.run())
        await asyncio.sleep(0)
        amends._spawn(asyncio.sleep(10))
        assert amends._background

        await amends.close()
        await asyncio.wait_for(run_task, timeout=1.0)
        assert amends._closed is True
        assert amends._background == set()
        assert amends._on_fact not in chronicle.on_fact
        assert amends._on_message not in link.listeners
        assert amends not in dialogue.extensions

        # Idempotent second close.
        await amends.close()

        async def _never_awaited() -> None:
            return None

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", RuntimeWarning)
            amends._on_fact({"fact": "found_out", "quest": QUEST, "npc": LOBART})
            amends._on_fact({"fact": "deal", "npc": ANDRE, "forgive": [LIE], "gold": 10})
            amends._on_message(Hello(type="hello", protocol=fake.protocol, client="fake", codepage="utf-8"))
            amends._on_message(Loading(type="loading"))
            amends._on_message(Session(type="session", branch="B", reason="load"))
            amends._on_message(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
            amends._on_message(DialogChosen(type="dialog_chosen", npc=ANDRE, node="ANY", made=True))
            assert await amends.consider(LIE, ANDRE, "Лобарт") is None
            assert await amends.demand(LOBART, CRIME) is None
            amends._spawn(_never_awaited())
            gc.collect()

        assert not [w for w in caught_warnings if "was never awaited" in str(w.message)]
        assert amends._background == set()

    # Separately verify link.closed exits run() promptly even without close() and without warning.
    fake2 = _SlowAmendsGame(branch="A", hold_msg="story_state", hold_nth=2)
    async with _amends_env(fake2, graph) as env2:
        amends2, chronicle2, link2 = env2.amends, env2.chronicle, env2.link
        fake2.release_held = asyncio.get_running_loop().create_future()
        run_task2 = asyncio.create_task(amends2.run())
        try:
            with caplog.at_level(logging.WARNING, logger="gothic_ai.amends"):
                chronicle2.record(
                    {
                        "fact": "rumor", "quest": QUEST, "kind": "caught", "about": LOBART,
                        "from": LOBART, "from_name": "Лобарт", "to": ANDRE, "hops": 1,
                    }
                )
                await fake2.held_seen.wait()
                assert fake2.ws is not None
                await fake2.ws.close()
                await _until(lambda: link2.closed.is_set())
                await asyncio.wait_for(run_task2, timeout=1.0)
            assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []
        finally:
            if not run_task2.done():
                run_task2.cancel()
                await asyncio.gather(run_task2, return_exceptions=True)


class _MinimalAmendsLink:
    def __init__(self, *, branch: str = "A") -> None:
        self.listeners: list[Any] = []
        self.session: Session | None = Session(type="session", branch=branch, reason="new_game")
        self.sent: list[Any] = []
        self.patched: list[list[dict[str, Any]]] = []

    async def send(self, msg: Any) -> None:
        self.sent.append(msg)

    async def story_state(self, **kwargs: Any) -> dict[str, Any]:
        return {
            "vars": {QUEST: 1, "KAPITEL": 1, PECK: 0},
            "npcs": {n: {"state": "alive", "name": name} for n, name in {**NAMES, ANDRE: "Андре"}.items()},
            "knows": {},
            "symbols": {**SYMBOLS, ANDRE: "npc", PECK: "var"},
            "dialog": False,
            "cutscene": False,
        }

    async def patch_graph(self, ops: list[dict[str, Any]], *, replace: bool = False) -> None:
        self.patched.append(list(ops))


async def test_minimal_link_double_resilience(graph):
    link: Any = _MinimalAmendsLink(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[FakeStep("", [_proposal()])], delay=0)
    patches = StoryPatches(link, store)
    chronicle = Chronicle(link, store)
    director = Director(link, graph, patches, chronicle, llm, pacing=Pacing(cooldown_s=0), settle_s=0)
    amends = Amends(link, graph, patches, chronicle, director, llm)
    run_task = asyncio.create_task(amends.run())
    try:
        chronicle.record(
            {"fact": "caught", "quest": QUEST, "npc": LOBART, "name": "Лобарт",
             "title": "Убрать поле репы", "how": "видел сам", "day": 1}
        )
        s = await amends.consider(LIE, ANDRE, "Лобарт")
        assert s is not None

        for listener in list(link.listeners):
            listener(Loading(type="loading"))
        for listener in list(link.listeners):
            listener(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
        await _until(lambda: not amends._loading and not amends._background)
    finally:
        await amends.close()
        await asyncio.wait_for(run_task, timeout=1.0)
        await asyncio.gather(*chronicle._background, *patches._background, return_exceptions=True)
        store.close()


async def test_run_discards_pre_session_dequeued_item_and_processes_new_session_item(graph):
    fake = FakeGame(branch="A")
    llm = FakeBackend(script=[FakeStep("", [_crime_proposal()])], delay=0)
    async with _amends_env(fake, graph, llm=llm, crimes=True) as env:
        amends, chronicle = env.amends, env.chronicle
        amends._drain_queue()
        orig_get = amends._queue.get
        idle_wait = asyncio.Event()
        popped = asyncio.Event()
        proceed = asyncio.Event()
        second_wait = asyncio.Event()
        calls = 0

        async def _hooked_get():
            nonlocal calls
            calls += 1
            if calls == 1:
                idle_wait.set()
            elif calls == 2:
                second_wait.set()
            res = await orig_get()
            if res is not None and not popped.is_set():
                popped.set()
                await proceed.wait()
            return res

        amends._queue.get = _hooked_get
        run_task = asyncio.create_task(amends.run())
        try:
            await idle_wait.wait()
            chronicle.record(
                {
                    "fact": "rumor", "quest": QUEST, "kind": "caught", "about": LOBART,
                    "from": LOBART, "from_name": "Лобарт", "to": ANDRE, "hops": 1,
                }
            )
            await popped.wait()
            assert amends._queue.empty()

            # Session switch occurs after get_task popped the item from A, before run() enters consider().
            await fake.send(type="session", branch="B", parent=None, parent_seq=0, reason="load")
            await _until(
                lambda: (
                    env.patches.branch == "B"
                    and chronicle.branch == "B"
                    and not amends._background
                )
            )
            proceed.set()
            await second_wait.wait()

            assert llm.calls == []
            assert chronicle.facts("amends_open") == []
            assert amends.storylets == {}
            assert not any(op == {"op": "disable", "node": JOIN} for op in _ops(fake))

            # Converse: Session("C") happens while run() waits on an empty queue and queues a crime.
            env.store.ensure_branch("C")
            env.store.add_fact(
                "C",
                json.dumps(
                    {
                        "fact": "crime", "id": CRIME, "kind": "theft", "victim": LOBART, "owner": LOBART,
                        "item": STOLEN, "count": 3, "witnesses": [HILDA], "community": "farm",
                        "day": 1, "hour": 10, "minute": 0,
                    },
                    ensure_ascii=False,
                ),
            )
            env.store.add_fact(
                "C",
                json.dumps({"fact": "crime_seen", "crime": CRIME, "npc": LOBART}, ensure_ascii=False),
            )
            await fake.send(type="session", branch="C", parent=None, parent_seq=0, reason="load")
            await _until(lambda: len(chronicle.facts("amends_open")) == 1)
            assert chronicle.branch == "C"
            assert len(llm.calls) == 1
            assert any(s.lie == f"crime:{CRIME}" for s in amends.storylets.values())
        finally:
            proceed.set()
            await amends.close()
            await asyncio.wait_for(run_task, timeout=1.0)
