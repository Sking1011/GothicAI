import asyncio
import gc
import os
import warnings
from contextlib import asynccontextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from gothic_ai.chronicle import Chronicle
from gothic_ai.dialogue import REACT_HINT, DialogueManager
from gothic_ai.executor import Intent
from gothic_ai.gamedata.storygraph import Node, StoryGraph, load
from gothic_ai.llm import FakeBackend, FakeStep, Message, ToolCall, ToolResult
from gothic_ai.memory import MemoryStore
from gothic_ai.orders import Orders
from gothic_ai.parley import AGREEMENT, EXPIRY_CUE, HAIL_CUE, LEASE_MS, NO_REASON, Parley
from gothic_ai.perception import PerceptionDesk
from gothic_ai.persona import PersonaProvider
from gothic_ai.places import PlaceBook
from gothic_ai.protocol import (
    Hello,
    HeroDeed,
    HoldVerdictCmd,
    Loading,
    NpcDeed,
    NpcEvent,
    NpcRoster,
    NpcState,
    NpcView,
    NpcViews,
    Perception,
    PerceptionHeld,
    Session,
    Snapshot,
    WorldInfo,
    WorldLoaded,
)
from gothic_ai.story import StoryPatches, freed
from gothic_ai.talk import TalkDesk
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import _until

BRAGO, MATE, OTHER = "BDT_1014_BANDIT_L", "BDT_1015_BANDIT_L", "VLK_414_RUPERT"
COMPANION = "PC_THIEF"
FIGHT = ToolCall("set_intent", {"goal": "fight", "target": "PLAYER", "attitude": "hostile"})


@asynccontextmanager
async def world(script=None):
    fake = FakeGame()
    fake.nearby = [{"id": MATE, "name": "Бандит", "distance": 350, "guild": 9}]
    async with connected(fake) as link:
        store = MemoryStore(":memory:")
        dialogue = DialogueManager(
            link, FakeBackend(script=script, delay=0), PersonaProvider(None), memory=store
        )
        dialogue.guild_of = lambda npc: 9 if npc in {BRAGO, MATE} else 3
        chronicle = Chronicle(link, store)
        perception = PerceptionDesk(link)
        await link.attach(BRAGO)
        await link.snapshot(BRAGO, fresh=True)
        dialogue.open(BRAGO, "Браго", warm=False)
        parley = Parley(
            link,
            dialogue,
            chronicle,
            perception=perception,
            companion=lambda npc: npc == COMPANION,
            lead=lambda npc: 10 if npc == BRAGO else 2,
        )
        dialogue.extensions.append(parley)
        perception._store(
            NpcView(
                npc=BRAGO,
                name="Браго",
                hero={
                    "id": "PLAYER",
                    "name": "Герой",
                    "distance": 100,
                    "seen": True,
                },
            )
        )
        yield fake, link, dialogue, chronicle, parley


async def demand(dialogue, parley, seconds=10, npc=BRAGO):
    conv = dialogue.open(npc, "Браго" if npc == BRAGO else "Бандит", warm=False)
    return await parley.handle(
        dialogue,
        conv,
        ToolCall(
            "ultimatum",
            {
                "demand": "Сто золотых или уходи",
                "seconds": seconds,
            },
        ),
        dialogue.link.snapshots.get(npc),
    )


def armed(parley, weapon):
    view = parley.perception.view(BRAGO)
    parley.perception._store(
        view.model_copy(update={"hero": view.hero.model_copy(update={"weapon": weapon})})
    )


async def test_no_reason_rejects_the_bandit_but_not_a_citizen():
    async with world() as (fake, link, dialogue, _, parley):
        conv = dialogue.conversations[BRAGO]
        result = dialogue._set_intent(conv, FIGHT, link.snapshots[BRAGO])
        assert result.status == "rejected" and NO_REASON in result.output
        citizen = dialogue.open(OTHER, "Горожанин", warm=False)
        assert dialogue._set_intent(citizen, FIGHT, None).status == "accepted"
        assert citizen.intent.goal == "fight"
        assert parley.tools(OTHER) == [] and parley.situation(OTHER) is None
        assert await dialogue._attack_hero(citizen, citizen.intent) == ("Ты напал на героя.", True)
        assert any(
            msg.get("npc") == OTHER and msg.get("effects") == [{"do": "attack", "reason": "AR_NONE"}]
            for msg in fake.story
        )


async def test_rejected_fight_can_be_replaced_with_an_ultimatum_in_the_same_turn():
    script = [
        FakeStep("Стоять!", [FIGHT]),
        FakeStep(
            "Сто золотых или уходи.",
            [
                ToolCall(
                    "ultimatum",
                    {"demand": "Сто золотых или уходи", "seconds": 30},
                )
            ],
        ),
    ]
    async with world(script) as (fake, _, dialogue, _, parley):
        await dialogue.say_as_player(BRAGO, "Вечер в хату")
        assert len(dialogue.llm.calls) == 2
        rejected = next(i for i in dialogue.llm.calls[1][1] if isinstance(i, ToolResult))
        assert NO_REASON in rejected.output
        assert parley.ultimatum(BRAGO)["status"] == "active"
        assert not any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))


@pytest.mark.parametrize("weapon", ["melee", "ranged", "magic"])
async def test_drawn_weapon_is_a_current_reason(weapon):
    async with world() as (_, link, dialogue, _, parley):
        armed(parley, weapon)
        assert (
            dialogue._set_intent(dialogue.conversations[BRAGO], FIGHT, link.snapshots[BRAGO]).status
            == "accepted"
        )
        armed(parley, "none")
        parley._on_message(
            Perception(type="perception", npc=BRAGO, perc="DRAWWEAPON", other="PLAYER", distance=100)
        )
        assert parley.fight_reason(BRAGO) == NO_REASON


@pytest.mark.parametrize(
    ("perc", "culprit", "victim"),
    [
        ("ASSESSDAMAGE", "PLAYER", None),
        ("ASSESSDAMAGE", COMPANION, None),
        ("ASSESSOTHERSDAMAGE", "PLAYER", MATE),
        ("ASSESSOTHERSDAMAGE", COMPANION, MATE),
        ("ASSESSMURDER", "PLAYER", MATE),
        ("ASSESSMURDER", COMPANION, MATE),
    ],
)
async def test_witnessed_attack_or_murder_by_hero_or_companion_is_a_reason(perc, culprit, victim):
    async with world() as (_, link, dialogue, _, parley):
        if perc == "ASSESSMURDER":
            snap = link.snapshots[BRAGO]
            link.snapshots[BRAGO] = snap.model_copy(
                update={
                    "nearby_npcs": [o.model_copy(update={"dead": True}) for o in snap.nearby_npcs],
                }
            )
        parley._on_message(
            Perception(type="perception", npc=BRAGO, perc=perc, other=culprit, victim=victim, distance=100)
        )
        assert (
            dialogue._set_intent(dialogue.conversations[BRAGO], FIGHT, link.snapshots[BRAGO]).status
            == "accepted"
        )
        link.snapshots[BRAGO].nearby_npcs.clear()
        assert parley.fight_reason(BRAGO) is None  # the witness remembers after the victim has left


async def test_chronicle_requires_a_witness_and_caught_requires_this_npc():
    async with world() as (_, _, _, chronicle, parley):
        chronicle.record({"fact": "died", "npc": MATE, "killer": "PLAYER"})
        chronicle.record({"fact": "caught", "npc": MATE, "quest": "lie"})
        assert parley.fight_reason(BRAGO) == NO_REASON
        chronicle.record({"fact": "crime", "id": "hit", "kind": "attack", "victim": MATE})
        assert parley.fight_reason(BRAGO) == NO_REASON
        chronicle.record({"fact": "crime_seen", "npc": BRAGO, "crime": "hit"})
        assert parley.fight_reason(BRAGO) is None
    async with world() as (_, _, _, chronicle, parley):
        chronicle.record({"fact": "caught", "npc": BRAGO, "quest": "lie"})
        assert parley.fight_reason(BRAGO) is None


async def test_raw_hero_deed_keeps_bandit_self_defence_even_if_crimes_does_not():
    async with world() as (_, _, _, _, parley):
        deed = HeroDeed(
            type="hero_deed",
            id="hit-bandit",
            kind="attack",
            victim=MATE,
            victim_guild=9,
            position={"x": 0, "y": 0, "z": 0},
            witnesses=[BRAGO],
        )
        parley._on_message(deed)
        assert parley.fight_reason(BRAGO) is None
        assert parley.fight_reason(MATE) == NO_REASON


async def test_picking_up_own_dropped_item_does_not_break_a_truce():
    async with world() as (_, _, _, _, parley):
        await parley.accept_deal(BRAGO, 4)
        parley._on_message(
            HeroDeed(
                type="hero_deed",
                id="own-item",
                kind="take_item",
                owner="PLAYER",
                item_dropped=True,
                item="ITMI_GOLD",
                count=1,
                position={"x": 0, "y": 0, "z": 0},
                witnesses=[BRAGO],
            )
        )
        assert parley.fight_reason(BRAGO) == AGREEMENT
        assert parley.truce(MATE)


@pytest.mark.parametrize("seconds", [9, 61, True, 10.5, "10"])
async def test_ultimatum_seconds_are_checked(seconds):
    async with world() as (_, _, dialogue, _, parley):
        assert (await demand(dialogue, parley, seconds)).status == "rejected"
        assert parley.ultimatum(BRAGO) is None


async def test_ultimatum_expires_once_and_gives_a_turn_and_permission():
    async with world() as (_, _, dialogue, _, parley):
        turns = []
        dialogue.event_turn = lambda npc, cue, **kw: turns.append((npc, cue, kw)) or True
        await demand(dialogue, parley)
        assert parley.fight_reason(BRAGO) == NO_REASON
        parley._on_message(NpcViews(type="npc_views", t=11000, views=[]))
        parley.tick()
        parley.tick()
        assert parley.ultimatum(BRAGO)["status"] == "expired"
        assert parley.fight_reason(BRAGO) is None
        assert len(turns) == 1 and turns[0][1] == "[Срок вышел: герой не подчинился]"
        assert turns[0][2]["relevant"]()
        await parley.accept_deal(BRAGO)
        assert not turns[0][2]["relevant"]()


async def test_the_real_expiry_turn_offers_ultimatum_and_can_attack():
    async with world([FakeStep("Сам напросился.", [FIGHT])]) as (fake, _, dialogue, _, parley):
        await demand(dialogue, parley)
        parley._on_message(NpcViews(type="npc_views", t=11000, views=[]))
        parley.tick()
        conv = dialogue.conversations[BRAGO]
        async with asyncio.timeout(3):
            await conv.reply
            await asyncio.gather(*conv.actions)
        assert len(dialogue.llm.calls) == 1
        _, messages, tools = dialogue.llm.calls[0]
        assert {"ultimatum", "set_intent"} <= {tool.name for tool in tools}
        assert any(EXPIRY_CUE in item.content for item in messages if hasattr(item, "content"))
        assert conv.intent.goal == "fight"
        assert any(
            msg.get("npc") == BRAGO
            and msg.get("effects") == [{"do": "attack", "reason": "AR_SUDDENENEMYINFERNO"}]
            for msg in fake.story
        )


async def test_expiry_waits_for_a_busy_turn_instead_of_losing_the_turn():
    async with world() as (_, _, dialogue, _, parley):
        turns = []
        dialogue.event_turn = lambda npc, cue, **kw: turns.append(cue) or True
        await demand(dialogue, parley)
        conv = dialogue.conversations[BRAGO]
        busy = asyncio.create_task(asyncio.Event().wait())
        conv.reply = busy
        parley._on_message(NpcViews(type="npc_views", t=11000, views=[]))
        parley.tick()
        assert not turns
        busy.cancel()
        await asyncio.gather(busy, return_exceptions=True)
        parley.tick()
        parley.tick()
        assert len(turns) == 1


async def test_a_restored_ultimatum_opens_its_npc_for_the_expiry_turn():
    async with world() as (_, _, dialogue, _, parley):
        await demand(dialogue, parley)
        dialogue.conversations.clear()  # a load opens conversations lazily again
        turns = []
        dialogue.event_turn = lambda npc, cue, **kw: turns.append(cue) or True
        parley._on_message(NpcViews(type="npc_views", t=11000, views=[]))
        parley.tick()
        assert BRAGO in dialogue.conversations and len(turns) == 1


async def test_world_change_clears_old_demands_and_resumes_the_new_world_clock():
    async with world() as (_, link, dialogue, _, parley):
        snap, view = link.snapshots[BRAGO], parley.perception.view(BRAGO)
        turns = []
        dialogue.event_turn = lambda npc, cue, **kw: turns.append(cue) or True
        link._dispatch(NpcRoster(type="npc_roster", t=900000, npcs=[]))
        await demand(dialogue, parley)
        assert parley.ultimatum(BRAGO)["deadline"] == 910000
        link._dispatch(Loading(type="loading"))
        link._dispatch(WorldLoaded(type="world_loaded", world="ADDONWORLD.ZEN"))
        assert not parley._loading and parley._ticks == 0
        assert not parley._roster and not parley._roster_complete and parley._minute is None
        assert parley.ultimatum(BRAGO) is None
        link._dispatch(snap.model_copy(update={"t": 100}))
        link._dispatch(NpcViews(type="npc_views", t=100, views=[view]))
        await demand(dialogue, parley)
        assert parley.ultimatum(BRAGO)["deadline"] == 10100
        link._dispatch(NpcViews(type="npc_views", t=10100, views=[view]))
        parley.tick()
        assert parley.ultimatum(BRAGO)["status"] == "expired"
        assert turns == [EXPIRY_CUE]
        assert parley.fight_reason(BRAGO) is None
        await demand(dialogue, parley)
        link._dispatch(
            NpcViews(
                type="npc_views",
                t=10200,
                views=[view.model_copy(update={"hero": view.hero.model_copy(update={"distance": 1501})})],
            )
        )
        parley.tick()
        assert parley.ultimatum(BRAGO) is None


async def test_loading_a_save_preserves_its_ultimatum_across_world_loaded():
    async with world() as (_, link, dialogue, chronicle, parley):
        view = parley.perception.view(BRAGO)
        await demand(dialogue, parley)
        threat = parley.ultimatum(BRAGO)
        turns = []
        dialogue.event_turn = lambda npc, cue, **kw: turns.append(cue) or True
        link._dispatch(Loading(type="loading"))
        link._dispatch(
            Session(
                type="session",
                branch="restored-ultimatum",
                parent=chronicle.branch,
                parent_seq=chronicle.memory.head(chronicle.branch),
                reason="load",
            )
        )
        link._dispatch(WorldLoaded(type="world_loaded", world="NEWWORLD.ZEN"))
        assert parley.ultimatum(BRAGO) == threat
        link._dispatch(NpcViews(type="npc_views", t=threat["deadline"], views=[view]))
        parley.tick()
        assert parley.ultimatum(BRAGO)["status"] == "expired"
        assert turns == [EXPIRY_CUE]


async def test_answer_or_nearby_leaders_ultimatum_allows_fight_but_a_subordinates_does_not():
    async with world([FakeStep("Сам напросился.", [FIGHT])]) as (_, _, dialogue, _, parley):
        await demand(dialogue, parley)
        assert parley.fight_reason(BRAGO) == NO_REASON
        await dialogue.say_as_player(BRAGO, "Сколько?")
        assert parley.fight_reason(BRAGO) is None
        assert dialogue.conversations[BRAGO].intent.goal == "fight"
        # The mate has no snapshot yet, but is present in Brago's snapshot.
        snap = parley.link.snapshots[BRAGO]
        parley.link.snapshots[MATE] = snap.model_copy(
            update={
                "npc": snap.npc.model_copy(update={"id": MATE}),
                "nearby_npcs": [snap.nearby_npcs[0].model_copy(update={"id": BRAGO})],
            }
        )
        assert parley.fight_reason(MATE) is None
        await parley.accept_deal(BRAGO)
        await demand(dialogue, parley, npc=MATE)
        parley.hero_said(MATE)
        assert parley.fight_reason(BRAGO) == NO_REASON


@pytest.mark.parametrize("group", [False, True])
async def test_only_words_addressed_to_the_bandit_answer_his_ultimatum(group):
    async with world() as (_, _, dialogue, _, parley):
        await demand(dialogue, parley, seconds=30)
        if group:
            dialogue.told_all(BRAGO, "Браго", "Ребята, денег нет", "Бандит")
        else:
            dialogue.overheard(BRAGO, "Браго", "Кавалорн, пошли", "Кавалорн")
        assert parley.fight_reason(BRAGO) == (None if group else NO_REASON)


async def test_leaving_beyond_fifteen_metres_or_accepting_a_deal_clears_ultimatum():
    async with world() as (_, _, dialogue, _, parley):
        await demand(dialogue, parley)
        parley._on_message(
            NpcRoster(
                type="npc_roster",
                t=2000,
                npcs=[
                    {
                        "id": BRAGO,
                        "name": "Браго",
                        "guild": 9,
                        "distance": 1501,
                    }
                ],
            )
        )
        parley.tick()
        assert parley.ultimatum(BRAGO) is None
        assert parley.fight_reason(BRAGO) == NO_REASON
        await demand(dialogue, parley)
        await parley.accept_deal(BRAGO)
        assert parley.ultimatum(BRAGO) is None


async def test_a_bandit_missing_from_the_roster_keeps_the_gate_and_loses_his_ultimatum():
    async with world() as (_, _, dialogue, _, parley):
        await demand(dialogue, parley)
        parley.hero_said(BRAGO)
        assert parley.fight_reason(BRAGO) is None
        dialogue.guild_of = lambda npc: None
        parley._on_message(NpcRoster(type="npc_roster", t=2000, npcs=[]))
        assert parley.bandit(BRAGO)
        assert parley.fight_reason(BRAGO) == NO_REASON
        assert parley.ultimatum(BRAGO) is None


async def test_a_known_bandit_keeps_the_gate_after_a_session_before_the_roster():
    async with world() as (_, _, dialogue, chronicle, parley):
        assert parley.bandit(BRAGO)
        parley._on_message(Session(type="session", branch=chronicle.branch))
        dialogue.guild_of = lambda npc: 3 if npc == OTHER else None
        assert parley.fight_reason(BRAGO) == NO_REASON
        assert parley.fight_reason(OTHER) is None


async def test_an_unclassified_npc_keeps_the_original_fight_behavior():
    async with world() as (fake, _, dialogue, _, parley):
        dialogue.guild_of = lambda npc: None
        citizen = dialogue.open(OTHER, "Горожанин", warm=False)
        assert parley.fight_reason(OTHER) is None
        assert dialogue._set_intent(citizen, FIGHT, None).status == "accepted"
        assert await dialogue._attack_hero(citizen, citizen.intent) == ("Ты напал на героя.", True)
        assert any(
            msg.get("npc") == OTHER and msg.get("effects") == [{"do": "attack", "reason": "AR_NONE"}]
            for msg in fake.story
        )


@pytest.mark.parametrize("restart", [False, True])
async def test_truce_facts_keep_the_gate_before_the_roster_after_session_or_restart(restart):
    async with world() as (_, link, dialogue, chronicle, parley):
        await parley.accept_deal(BRAGO, 1)
        until = parley.truce(BRAGO)["until"]
        if restart:
            parley = Parley(link, dialogue, chronicle, perception=parley.perception)
        else:
            parley._on_message(Session(type="session", branch=chronicle.branch))
        dialogue.guild_of = lambda npc: 3 if npc == OTHER else None
        assert parley.fight_reason(BRAGO) == AGREEMENT
        assert parley.fight_reason(MATE) == AGREEMENT
        assert parley.fight_reason(OTHER) is None
        parley._minute = until
        assert parley.fight_reason(BRAGO) == NO_REASON
        assert parley.fight_reason(MATE) == NO_REASON


async def test_a_restored_bandit_truce_waits_for_the_game_clock_before_fighting():
    async with world() as (_, link, dialogue, chronicle, parley):
        chronicle.record({"fact": "caught", "npc": BRAGO})
        await parley.accept_deal(BRAGO, 1)
        until = parley.truce(BRAGO)["until"]
        link.snapshots.clear()
        dialogue.guild_of = lambda npc: None
        restored = Parley(link, dialogue, chronicle, perception=parley.perception)
        assert restored.fight_reason(BRAGO) == AGREEMENT
        assert restored.fight_reason(MATE) == AGREEMENT
        restored._minute = until - 1
        assert restored.fight_reason(BRAGO) == AGREEMENT
        assert restored.fight_reason(MATE) == AGREEMENT
        restored._minute = until
        assert restored.fight_reason(BRAGO) is None
        assert restored.fight_reason(MATE) == NO_REASON


async def test_truce_covers_the_band_and_ignores_old_violence_lies_and_ultimatums():
    async with world() as (_, _, dialogue, chronicle, parley):
        parley._on_message(
            Perception(type="perception", npc=BRAGO, perc="ASSESSDAMAGE", other="PLAYER", distance=100)
        )
        chronicle.record({"fact": "caught", "npc": BRAGO, "quest": "lie"})
        await demand(dialogue, parley)
        parley.hero_said(BRAGO)
        await parley.accept_deal(BRAGO, 4)
        assert parley.ultimatum(BRAGO) is None
        assert parley.fight_reason(BRAGO) == AGREEMENT
        assert parley.fight_reason(MATE) == AGREEMENT
        chronicle.record({"fact": "caught", "npc": BRAGO, "quest": "new-lie"})
        assert parley.fight_reason(BRAGO) == AGREEMENT
        assert "уговор с героем до дня" in parley.situation(BRAGO)


async def test_truce_covers_bandits_at_the_same_place_even_beyond_fifteen_metres():
    async with world() as (_, link, _, _, parley):
        link.snapshots[BRAGO].nearby_npcs.clear()
        parley.places = PlaceBook(
            {
                "points": {"CAVE_ENTRANCE": 0, "CAVE_REAR": 0},
                "places": [
                    {
                        "id": "CAVE",
                        "ru": "пещера",
                        "where_ru": "в пещере",
                        "en": "cave",
                        "where_en": "in the cave",
                    }
                ],
            }
        )
        view = parley.perception.view(BRAGO)
        parley.perception._store(view.model_copy(update={"waypoint": "CAVE_ENTRANCE"}))
        parley.perception._store(
            NpcView(
                npc=MATE,
                name="Бандит",
                waypoint="CAVE_REAR",
                hero={
                    "id": "PLAYER",
                    "name": "Герой",
                    "distance": 3000,
                    "seen": True,
                },
            )
        )
        parley.perception._store(NpcView(npc=OTHER, name="Горожанин", waypoint="CAVE_REAR"))
        assert parley.members(BRAGO) == sorted([BRAGO, MATE])
        await parley.accept_deal(BRAGO, 1)
        assert parley.fight_reason(MATE) == AGREEMENT
        assert parley.fight_reason(OTHER) is None


@pytest.mark.parametrize("kind", ["attack", "murder", "theft", "weapon"])
async def test_new_cause_breaks_truce_for_the_whole_band(kind):
    async with world() as (_, _, _, _, parley):
        await parley.accept_deal(BRAGO, 4)
        parley._on_message(
            NpcEvent(
                type="npc_event",
                npc=BRAGO,
                kind={
                    "attack": "attack",
                    "murder": "murder",
                    "theft": "theft",
                    "weapon": "weapon_drawn",
                }[kind],
                other="PLAYER",
                detail="you",
            )
        )
        assert parley.fight_reason(MATE) is None  # no prior gate/lookup for Brago is needed
        assert parley.truce(BRAGO) is None and parley.truce(MATE) is None
        assert parley.fight_reason(BRAGO) is None


async def test_theft_is_a_reason_after_breaking_a_truce_and_does_not_grant_one_before():
    async with world() as (_, _, _, _, parley):
        event = NpcEvent(type="npc_event", npc=BRAGO, kind="theft", other="PLAYER")
        parley._on_message(event)
        assert parley.fight_reason(BRAGO) == NO_REASON
        await parley.accept_deal(BRAGO, 1)
        assert parley.fight_reason(BRAGO) == AGREEMENT
        parley._on_message(event)
        assert parley.fight_reason(BRAGO) is None
        assert parley.fight_reason(BRAGO) is None


@pytest.mark.parametrize("kind", ["weapon_drawn", "theft"])
@pytest.mark.parametrize("renew", [False, True])
async def test_broken_truce_reason_ends_with_its_term_or_a_later_truce(kind, renew):
    async with world() as (_, _, _, _, parley):
        await parley.accept_deal(BRAGO, 4)
        now = parley.now()
        parley._on_message(NpcEvent(type="npc_event", npc=BRAGO, kind=kind, other="PLAYER"))
        assert parley.fight_reason(BRAGO) is None
        assert parley.fight_reason(MATE) is None
        if renew:
            await parley.accept_deal(BRAGO, 1)
            assert parley.fight_reason(BRAGO) == AGREEMENT
            assert parley.fight_reason(MATE) == AGREEMENT
            parley._minute = now + 60
        else:
            parley._minute = now + 3 * 1440
        assert parley.fight_reason(BRAGO) == NO_REASON
        assert parley.fight_reason(MATE) == NO_REASON
        assert "Сначала давишь словами" in parley.situation(BRAGO)


async def test_truce_ends_on_the_game_clock_and_the_save_branch_rolls_it_back():
    async with world() as (_, link, _, chronicle, parley):
        before = chronicle.memory.head(chronicle.branch)
        await parley.accept_deal(BRAGO, 1)
        assert parley.truce(BRAGO)
        parley._minute = 9 * 60
        assert parley.truce(BRAGO) is None
        assert parley.fight_reason(BRAGO) == NO_REASON
        session = Session(type="session", branch="before-truce", parent=chronicle.branch, parent_seq=before)
        chronicle._on_message(session)
        parley._on_message(session)
        assert parley.truce(BRAGO) is None
        assert link.snapshots[BRAGO].world.hour == 8


async def test_a_deferred_attack_rechecks_a_deal_accepted_while_the_npc_spoke():
    async with world() as (fake, _, dialogue, _, parley):
        conv = dialogue.conversations[BRAGO]
        fight = Intent("fight", "PLAYER", "hostile")
        conv.intent = fight
        await parley.accept_deal(BRAGO, 4)
        conv.intent = fight  # recheck the side effect even if a stale intent survives another callback
        note, ok = await dialogue._attack_hero(conv, fight)
        assert not ok and "У вас уговор" in note
        assert conv.intent.goal != "fight"
        assert not any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))


@pytest.mark.parametrize("native", [False, True])
async def test_truce_immediately_ends_its_own_or_a_band_members_native_fight(native):
    async with world() as (fake, _, dialogue, _, parley):
        target = MATE if native else BRAGO
        if native:
            dialogue.fights_hero = lambda npc: npc == MATE
            assert MATE not in dialogue.conversations
        else:
            conv = dialogue.conversations[BRAGO]
            conv.intent = Intent("fight", "PLAYER", "hostile")
            conv.voice = asyncio.Queue()
            conv.voice.put_nowait(None)  # an unfinished line must not hold up the accepted peace
        await asyncio.wait_for(parley.accept_deal(BRAGO, 4), 1)
        assert any(
            msg["npc"] == target and op.get("do") == "calm"
            for msg in fake.story
            for op in msg.get("effects", [])
        )
        assert dialogue.conversations[target].intent.goal == "none"
        assert parley.fight_reason(BRAGO) == AGREEMENT
        assert parley.fight_reason(MATE) == AGREEMENT


async def test_balance_uses_visible_equipment_health_and_people_not_levels():
    async with world() as (_, link, _, _, parley):
        line = parley.situation(BRAGO)
        assert "он слабее вас" in line and "вас на ногах 2" in line
        assert "Сначала давишь словами" in line
        snap = link.snapshots[BRAGO]
        link.snapshots[BRAGO] = snap.model_copy(
            update={
                "player": snap.player.model_copy(update={"armor": "ITAR_PAL_H"}),
                "nearby_npcs": [],
            }
        )
        assert "он опасен" in parley.situation(BRAGO)
        assert "уров" not in parley.situation(BRAGO).lower()


def held(*, npc=BRAGO, other="PLAYER", kind="bandit_enemy", key="bandit-hold"):
    return PerceptionHeld(
        type="perception_held", hold=key, npc=npc, other=other, kind=kind, distance=100,
    )


def verdicts(monkeypatch, link):
    sent = []
    original = link.send

    async def send(command):
        if isinstance(command, HoldVerdictCmd):
            sent.append(command)
        await original(command)

    monkeypatch.setattr(link, "send", send)
    return sent


async def finish_hails(parley):
    async with asyncio.timeout(2):
        while parley._background:
            await asyncio.gather(*parley._background)


def hail_body(monkeypatch, dialogue, parley):
    approaches, turns = [], []
    parley.bodies = SimpleNamespace(busy=lambda npc: False)
    begun = []
    parley.talk = SimpleNamespace(
        partner=None, begun=begun, begin=lambda npc, name: begun.append(npc) or True,
        people={BRAGO: SimpleNamespace(activity="routine", state="ZS_STAND")},
    )
    monkeypatch.setattr(dialogue, "body_busy", lambda npc: False)

    async def approach(link, bodies, talk, npc, *, valid):
        assert valid()
        approaches.append(npc)
        return True

    monkeypatch.setattr("gothic_ai.initiative.approach", approach)
    monkeypatch.setattr(
        dialogue, "event_turn", lambda npc, cue, **kw: turns.append((npc, cue, kw)) or True,
    )
    return approaches, turns


@pytest.mark.parametrize("other", ["PLAYER", COMPANION])
async def test_held_truce_silently_leases_sightings_of_hero_and_companion(monkeypatch, other):
    async with world() as (_, link, dialogue, _, parley):
        _, turns = hail_body(monkeypatch, dialogue, parley)
        sent = verdicts(monkeypatch, link)
        await parley.accept_deal(BRAGO, 4)
        await parley._held(held(other=other), parley._generation)
        await finish_hails(parley)
        assert [(s.to, s.ms) for s in sent] == [("parley", LEASE_MS)]
        assert not turns and not dialogue.llm.calls


@pytest.mark.parametrize("npc", [BRAGO, "BDT_10300_RANGERBANDIT"])
@pytest.mark.parametrize("other", ["PLAYER", COMPANION])
async def test_cause_attacks_player_immediately_for_overridden_and_native_bandits(monkeypatch, npc, other):
    async with world() as (fake, link, dialogue, chronicle, parley):
        # Brago's native AIV_EnemyOverride suppresses B_AssessEnemy; road bandits use that path normally.
        dialogue.guild_of = lambda who: 9
        chronicle.record({"fact": "caught", "npc": npc, "quest": "lie"})
        sent = verdicts(monkeypatch, link)
        started = asyncio.get_running_loop().time()
        await parley._held(held(npc=npc, other=other), parley._generation)
        elapsed = asyncio.get_running_loop().time() - started
        assert elapsed < 2
        assert [(s.to, s.ms) for s in sent] == [("scripts", None)]
        assert (dialogue.conversations[npc].intent.goal, dialogue.conversations[npc].intent.target) == (
            "fight", "PLAYER",
        )
        assert any(
            msg.get("npc") == npc
            and msg.get("effects") == [{"do": "attack", "reason": "AR_SUDDENENEMYINFERNO"}]
            for msg in fake.story
        )
        assert not dialogue.llm.calls


@pytest.mark.parametrize(("membership", "cause"), [
    ("orders", "weapon"), ("orders", "attack"), ("party", "weapon"),
])
async def test_bandit_needs_a_cause_to_fight_a_companion_and_keeps_the_chosen_target(
    monkeypatch, membership, cause,
):
    async with world() as (fake, link, dialogue, _, parley):
        fake.nearby.append({"id": COMPANION, "name": "Диего", "distance": 200, "guild": 3})
        snap = await link.snapshot(BRAGO, fresh=True)
        orders = Orders(link, TalkDesk(link, dialogue), dialogue)
        companion = dialogue.open(COMPANION, "Диего", warm=False)
        companion.intent = Intent("follow_hero", "PLAYER", "friendly")
        parley.companion = orders.companion if membership == "orders" else lambda npc: False
        if membership == "party":
            link.party[COMPANION] = (1, 1)
        conv = dialogue.conversations[BRAGO]
        attack = ToolCall("set_intent", {"goal": "fight", "target": COMPANION.lower(), "attitude": "hostile"})
        result = dialogue._set_intent(conv, attack, snap)
        assert result.status == "rejected" and NO_REASON in result.output
        assert conv.intent.goal != "fight"
        citizen = dialogue.open(OTHER, "Горожанин", warm=False)
        assert dialogue._set_intent(citizen, attack, snap).status == "accepted"

        sent = verdicts(monkeypatch, link)
        await parley._held(held(other=COMPANION), parley._generation)
        await finish_hails(parley)
        assert [(s.to, s.ms) for s in sent] == [("parley", LEASE_MS)]
        if cause == "weapon":
            armed(parley, "melee")
        else:
            parley._on_message(Perception(
                type="perception", npc=BRAGO, perc="ASSESSDAMAGE", other=COMPANION, distance=100,
            ))
        assert dialogue._set_intent(conv, attack, snap).status == "accepted"
        intent = conv.intent
        await parley._held(held(other=COMPANION, key="chosen-target"), parley._generation)
        assert sent[-1].to == "scripts" and sent[-1].ms is None
        assert conv.intent is intent and intent.target == COMPANION
        assert not any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))


async def test_disabled_hail_keeps_the_lease_and_negotiation_rules(monkeypatch):
    async with world() as (_, link, dialogue, _, parley):
        approaches, turns = hail_body(monkeypatch, dialogue, parley)
        parley.hail = False
        sent = verdicts(monkeypatch, link)
        await parley._held(held(), parley._generation)
        assert [(s.to, s.ms) for s in sent] == [("parley", LEASE_MS)]
        assert not parley._pending_hails and not approaches and not turns
        conv = dialogue.conversations[BRAGO]
        assert dialogue._set_intent(conv, FIGHT, link.snapshots[BRAGO]).status == "rejected"
        await demand(dialogue, parley)
        assert parley.ultimatum(BRAGO)["status"] == "active"


async def test_no_cause_leases_before_a_slow_approach_and_hails_the_leader_once(monkeypatch):
    async with world() as (_, link, dialogue, chronicle, parley):
        approaches, turns = hail_body(monkeypatch, dialogue, parley)
        sent = verdicts(monkeypatch, link)
        arrived = asyncio.Event()
        approaching = asyncio.Event()

        async def approach(link, bodies, talk, npc, *, valid):
            assert valid() and sent[0].to == "parley"
            approaches.append(npc)
            approaching.set()
            await arrived.wait()
            return True

        monkeypatch.setattr("gothic_ai.initiative.approach", approach)
        parley._on_message(held())
        async with asyncio.timeout(1):
            await approaching.wait()
        assert sent[0].to == "parley" and not turns
        await parley._held(held(key="again"), parley._generation)
        arrived.set()
        await finish_hails(parley)
        await parley._held(held(npc=MATE, key="mate"), parley._generation)
        await finish_hails(parley)
        assert approaches == [BRAGO]
        assert parley.talk.begun == [BRAGO]
        assert len(turns) == 1 and turns[0][:2] == (BRAGO, HAIL_CUE)
        assert turns[0][2]["tools"] == {"ultimatum", "propose_deal", "set_intent", "recall"}
        assert turns[0][2]["relevant"]()
        assert parley._encounters()[0]["hailed"]
        assert parley._encounters()[0]["members"] == sorted([BRAGO, MATE])
        assert len(chronicle.facts("parley_encounter")) == 3


@pytest.mark.parametrize("arrived", [False, True])
async def test_hail_renewals_do_not_repeat_an_attempt_or_snapshot(monkeypatch, arrived):
    async with world() as (_, link, dialogue, chronicle, parley):
        approaches, turns = hail_body(monkeypatch, dialogue, parley)
        snapshots = []
        original = link.snapshot

        async def snapshot(npc, **kw):
            snapshots.append(npc)
            return await original(npc, **kw)

        async def approach(link, bodies, talk, npc, *, valid):
            assert valid()
            approaches.append(npc)
            return arrived

        monkeypatch.setattr(link, "snapshot", snapshot)
        monkeypatch.setattr("gothic_ai.initiative.approach", approach)
        for i in range(5):
            parley._ticks += LEASE_MS + 1
            await parley._held(held(npc=MATE if i % 2 else BRAGO, key=str(i)), parley._generation)
            await finish_hails(parley)
        assert approaches == [BRAGO] and len(snapshots) == 1
        assert len(turns) == int(arrived)
        assert parley._encounters()[0]["hail_attempted"]
        assert len(chronicle.facts("parley_encounter")) == 2 + int(arrived)


@pytest.mark.parametrize("busy", ["dialog", "cutscene", "missing", "partner", "body"])
async def test_native_busy_preflight_does_not_consume_the_hail_attempt(monkeypatch, busy):
    async with world() as (fake, _, dialogue, _, parley):
        approaches, turns = hail_body(monkeypatch, dialogue, parley)
        if busy == "dialog":
            fake.in_dialog = True
        elif busy == "cutscene":
            fake.in_cutscene = True
        elif busy == "missing":
            parley.talk.people.clear()
        elif busy == "partner":
            parley.talk.partner = SimpleNamespace(npc=OTHER)
        else:
            parley.bodies.busy = lambda npc: True
        await parley._held(held(), parley._generation)
        await finish_hails(parley)
        assert not approaches and not turns
        assert not parley._encounters()[0].get("hail_attempted")
        fake.in_dialog, fake.in_cutscene = False, False
        parley.talk.people[BRAGO] = SimpleNamespace(activity="routine", state="ZS_STAND")
        parley.talk.partner = None
        parley.bodies.busy = lambda npc: False
        await parley._held(held(key="eligible"), parley._generation)
        await finish_hails(parley)
        assert approaches == [BRAGO] and len(turns) == 1
        assert parley._encounters()[0]["hail_attempted"]


async def test_hail_preserves_members_added_during_approach(monkeypatch):
    async with world() as (_, link, dialogue, _, parley):
        _, turns = hail_body(monkeypatch, dialogue, parley)
        approaching, arrived = asyncio.Event(), asyncio.Event()

        async def approach(link, bodies, talk, npc, *, valid):
            approaching.set()
            await arrived.wait()
            return True

        monkeypatch.setattr("gothic_ai.initiative.approach", approach)
        await parley._held(held(), parley._generation)
        async with asyncio.timeout(1):
            await approaching.wait()
        third = "BDT_1013_BANDIT"
        dialogue.guild_of = lambda npc: 9
        snap = link.snapshots[BRAGO]
        snap.nearby_npcs.append(snap.nearby_npcs[0].model_copy(update={"id": third}))
        widened = parley._encounter(BRAGO)
        assert third in widened["members"]
        arrived.set()
        await finish_hails(parley)
        assert parley._encounters()[0]["members"] == sorted([BRAGO, MATE, third])
        await parley._held(held(npc=third, key="third"), parley._generation)
        await finish_hails(parley)
        assert len(turns) == 1


@pytest.mark.parametrize("busy", ["sleep", "fight", "reply", "partner"])
async def test_hail_waits_when_the_leader_is_busy_or_hero_talks_to_the_band(monkeypatch, busy):
    async with world() as (_, link, dialogue, _, parley):
        approaches, turns = hail_body(monkeypatch, dialogue, parley)
        row = {
            "id": BRAGO, "name": "Браго", "guild": 9, "distance": 100,
            "state": "ZS_SLEEP" if busy == "sleep" else "ZS_STAND", "activity": "routine",
        }
        if busy == "fight":
            row["activity"] = "fight"
        elif busy == "reply":
            dialogue.conversations[BRAGO].reply = asyncio.create_task(asyncio.Event().wait())
        elif busy == "partner":
            parley.talk.partner = SimpleNamespace(npc=MATE)
        parley._on_message(NpcRoster(type="npc_roster", t=1000, npcs=[row]))
        await parley._held(held(), parley._generation)
        await finish_hails(parley)
        assert not approaches and not turns
        reply = dialogue.conversations[BRAGO].reply
        if reply is not None:
            reply.cancel()
            await asyncio.gather(reply, return_exceptions=True)
        parley.talk.partner = None
        parley._on_message(NpcRoster(type="npc_roster", t=2000, npcs=[{
            **row, "state": "ZS_STAND", "activity": "routine",
        }]))
        await parley._held(held(key="ready"), parley._generation)
        await finish_hails(parley)
        assert approaches == [BRAGO] and len(turns) == 1


async def test_encounter_boundary_oscillation_does_not_grow_the_chronicle():
    async with world() as (_, _, _, chronicle, parley):
        original = parley._encounter(BRAGO)["id"]
        for i in range(100):
            parley._on_message(NpcRoster(type="npc_roster", t=1000 + i * 250, npcs=[
                {"id": npc, "name": "Бандит", "guild": 9, "distance": 2990 if i % 2 else 3010}
                for npc in (BRAGO, MATE)
            ]))
            parley.tick()
        assert parley._encounters()[0]["id"] == original
        assert len(chronicle.facts("parley_encounter")) == 1


async def test_leaving_all_members_for_sixty_continuous_seconds_starts_a_new_encounter(monkeypatch):
    async with world() as (_, link, dialogue, _, parley):
        _, turns = hail_body(monkeypatch, dialogue, parley)
        await parley._held(held(), parley._generation)
        await finish_hails(parley)
        original = parley._encounters()[0]["id"]

        def roster(t, brago=3100, mate=3100):
            parley._on_message(NpcRoster(type="npc_roster", t=t, npcs=[
                {"id": npc, "name": "Бандит", "guild": 9, "distance": distance}
                for npc, distance in ((BRAGO, brago), (MATE, mate))
            ]))
            parley.tick()

        roster(2000)
        roster(61000, mate=3000)  # one member is still within 30 m: restart the timer
        roster(62000)
        roster(121999)
        assert parley._encounters()[0]["id"] == original
        roster(122000)
        assert not parley._encounters()
        roster(123000, brago=100, mate=200)
        await parley._held(held(key="new-meeting"), parley._generation)
        await finish_hails(parley)
        assert len(turns) == 2 and parley._encounters()[0]["id"] != original


async def test_deal_keeps_the_encounter_band_after_its_leader_steps_away():
    async with world() as (_, link, _, chronicle, parley):
        encounter = parley._encounter(BRAGO)
        assert encounter["members"] == sorted([BRAGO, MATE])
        # The greeting moved Brago: the farthest member is now beyond his snapshot's 15 m radius.
        link.snapshots[BRAGO].nearby_npcs.clear()
        assert parley.members(BRAGO) == sorted([BRAGO, MATE])
        assert parley.members(MATE) == sorted([BRAGO, MATE])
        await parley.accept_deal(BRAGO, 4)
        assert chronicle.facts("truce")[-1]["members"] == sorted([BRAGO, MATE])
        assert parley.truce(MATE) is not None
        parley.chronicle.record({**encounter, "status": "closed", "why": "left"})
        assert parley.members(BRAGO) == [BRAGO]


async def test_encounter_hail_rolls_back_with_the_save_branch_and_world_change_ends_it(monkeypatch):
    async with world() as (_, link, dialogue, chronicle, parley):
        _, turns = hail_body(monkeypatch, dialogue, parley)
        before = chronicle.memory.head(chronicle.branch)
        await parley._held(held(), parley._generation)
        await finish_hails(parley)
        parent, head = chronicle.branch, chronicle.memory.head(chronicle.branch)
        parley._on_message(Loading(type="loading"))
        link._dispatch(Session(type="session", branch="after-hail", parent=parent, parent_seq=head))
        link._dispatch(WorldLoaded(type="world_loaded", world="NEWWORLD.ZEN"))
        await parley._held(held(key="after-load"), parley._generation)
        await finish_hails(parley)
        assert len(turns) == 1 and parley._encounters()[0]["hailed"]
        link._dispatch(Session(type="session", branch="before-hail", parent=parent, parent_seq=before))
        assert not parley._encounters()
        await parley._held(held(key="replayed"), parley._generation)
        await finish_hails(parley)
        assert len(turns) == 2
        parley._on_message(Loading(type="loading"))
        parley._on_message(WorldLoaded(type="world_loaded", world="ADDONWORLD.ZEN"))
        assert not parley._encounters() and not turns[-1][2]["relevant"]()


@pytest.mark.parametrize("number", [1040, 1049, 1060, 1068])
async def test_dexter_camp_sightings_return_to_the_scripts(monkeypatch, number):
    async with world() as (_, link, dialogue, _, parley):
        npc = f"BDT_{number}_BANDIT"
        dialogue.guild_of = lambda who: 9
        sent = verdicts(monkeypatch, link)
        await parley._held(held(npc=npc), parley._generation)
        assert sent[0].to == "scripts" and parley.fight_reason(npc) is None
        assert npc not in dialogue.conversations


async def test_important_dialog_stays_native_until_story_patches_disable_it(monkeypatch):
    async with world() as (_, link, dialogue, chronicle, parley):
        node = Node("DIA_BANDIT_WARN", "dialog", BRAGO, "", [], set(), important=True)
        parley.graph = StoryGraph({node.id: node}, {}, {}, {}, {})
        parley.patches = StoryPatches(link, chronicle.memory)
        sent = verdicts(monkeypatch, link)
        await parley._held(held(), parley._generation)
        assert sent[-1].to == "scripts" and parley.fight_reason(BRAGO) is None
        await parley.patches.apply({"op": "disable", "node": node.id})
        await parley._held(held(key="freed"), parley._generation)
        await finish_hails(parley)
        assert sent[-1].to == "parley" and parley.fight_reason(BRAGO) == NO_REASON
        await parley.patches.apply({"op": "enable", "node": node.id})
        await parley._held(held(key="native-again"), parley._generation)
        assert sent[-1].to == "scripts"


async def test_an_added_dialog_on_the_branch_keeps_the_bandit_negotiable():
    # 2026-11-01 play: an amends dialog (add_node, its node a dict) broke every later turn of Brago's band
    async with world() as (_, link, _, chronicle, parley):
        node = Node("DIA_BANDIT_WARN", "dialog", BRAGO, "", [], set(), important=True)
        parley.graph = StoryGraph({node.id: node}, {}, {}, {}, {})
        parley.patches = StoryPatches(link, chronicle.memory)
        await parley.patches.apply({"op": "disable", "node": node.id})
        await parley.patches.apply({"op": "add_node", "node": {"id": "DIR_AMENDS_X_1", "npc": BRAGO}})
        assert parley.negotiable(BRAGO) and parley.situation(BRAGO) is not None


@pytest.fixture(scope="module")
def real_graph():
    data = Path(os.environ.get("GOTHIC_AI_DATA", Path.home() / ".local/share/gothic-ai"))
    path = Path(os.environ.get("GOTHIC_STORY_GRAPH", data / "story.json"))
    if not path.exists():
        pytest.skip("needs actual storygraph export (GOTHIC_STORY_GRAPH)")
    return load(path)


@pytest.mark.parametrize("npc", ["SLD_840_ALVARES", "SLD_841_ENGARDO"])
async def test_freed_akil_farm_bandits_become_negotiable(monkeypatch, real_graph, npc):
    async with world() as (_, link, dialogue, chronicle, parley):
        dialogue.guild_of = lambda who: 9
        parley.graph = real_graph
        assert any(n.important for n in parley.graph.dialogs_of(npc))
        sent = verdicts(monkeypatch, link)
        await parley._held(held(npc=npc), parley._generation)
        assert sent[-1].to == "scripts" and not parley.negotiable(npc)
        parley.patches = StoryPatches(
            link, chronicle.memory, static=freed(parley.graph.nodes.__contains__),
        )
        await parley._held(held(npc=npc, key="freed"), parley._generation)
        await finish_hails(parley)
        assert sent[-1].to == "parley" and parley.negotiable(npc)


async def test_party_enemy_leases_a_peaceful_gang_and_releases_a_provoked_gang(monkeypatch):
    async with world() as (_, link, _, _, parley):
        sent = verdicts(monkeypatch, link)
        signal = held(npc=COMPANION, other=BRAGO, kind="party_enemy")
        await parley._held(signal, parley._generation)
        assert sent[-1].to == "parley"
        await parley.accept_deal(BRAGO, 4)
        await parley._held(signal, parley._generation)
        assert sent[-1].to == "parley"
        armed(parley, "melee")
        await parley._held(signal, parley._generation)
        assert sent[-1].to == "scripts"


@pytest.mark.parametrize("pending", ["reply", "offer"])
async def test_answered_ultimatum_does_not_interrupt_a_slow_reply_or_deal_window(monkeypatch, pending):
    async with world() as (fake, link, dialogue, _, parley):
        sent = verdicts(monkeypatch, link)
        await demand(dialogue, parley)
        parley.hero_said(BRAGO)
        assert parley.fight_reason(BRAGO) is None
        reply = asyncio.create_task(asyncio.Event().wait())
        if pending == "reply":
            dialogue.conversations[BRAGO].reply = reply
        else:
            parley.offer_pending = lambda npc: npc == BRAGO
        await parley._held(held(), parley._generation)
        assert sent[-1].to == "parley" and not fake.story
        armed(parley, "melee")
        await parley._held(held(key="weapon"), parley._generation)
        assert sent[-1].to == "scripts"
        assert any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))
        reply.cancel()
        await asyncio.gather(reply, return_exceptions=True)


@pytest.mark.parametrize("kind", ["bandit_enemy", "party_enemy"])
async def test_answered_ultimatum_keeps_silence_without_a_talk_partner_until_expiry(monkeypatch, kind):
    async with world() as (fake, link, dialogue, _, parley):
        monkeypatch.setattr(dialogue, "event_turn", lambda *a, **kw: None)
        sent = verdicts(monkeypatch, link)
        await demand(dialogue, parley)
        parley.hero_said(BRAGO)
        assert parley.talk is None and parley.fight_reason(BRAGO) is None
        signal = held() if kind == "bandit_enemy" else held(npc=COMPANION, other=BRAGO, kind=kind)
        parley._ticks = parley.ultimatum(BRAGO)["deadline"] - 1
        await parley._held(signal, parley._generation)
        assert sent[-1].to == "parley" and not fake.story
        parley._ticks += 1
        await parley._held(signal, parley._generation)
        assert parley.ultimatum(BRAGO)["status"] == "expired"
        assert sent[-1].to == "scripts"
        if kind == "bandit_enemy":
            assert any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))


async def test_companion_model_waits_for_negotiations_but_a_hero_order_does_not(monkeypatch):
    async with world() as (fake, link, dialogue, _, parley):
        fake.nearby = [{"id": BRAGO, "name": "Браго", "distance": 100, "guild": 9}]
        await link.attach(COMPANION)
        snap = await link.snapshot(COMPANION, fresh=True)
        talk = TalkDesk(link, dialogue)
        orders = Orders(link, talk, dialogue)
        orders.parley_quiet = parley.quiet
        assert dialogue.fight_reason == parley.fight_reason
        conv = dialogue.open(COMPANION, "Диего", warm=False)
        conv.intent = Intent("follow_hero", "PLAYER", "friendly")
        starts = []
        monkeypatch.setattr(orders, "_start", lambda npc, target, standing: starts.append((npc, target)))
        monkeypatch.setattr(dialogue, "event_turn", lambda *a, **kw: None)
        attack = ToolCall("set_intent", {"goal": "fight", "target": BRAGO, "attitude": "friendly"})

        await demand(dialogue, parley)
        parley.hero_said(BRAGO)
        assert parley.fight_reason(BRAGO) is None and parley.quiet(BRAGO)
        result = dialogue._set_intent(conv, attack, snap)
        assert result.status == "rejected" and "Нужен приказ героя" in result.output
        assert conv.intent.goal == "follow_hero" and not starts
        assert orders.fight_intent(COMPANION, BRAGO)
        assert starts == [(COMPANION, BRAGO)]

        # A new, unanswered demand expires: the model follows the usual fight rules again.
        await demand(dialogue, parley)
        parley._ticks = parley.ultimatum(BRAGO)["deadline"]
        parley.tick()
        assert not parley.ultimatum(BRAGO).get("answered") and not parley.quiet(BRAGO)
        assert dialogue._set_intent(conv, attack, snap).status == "accepted"
        assert starts == [(COMPANION, BRAGO), (COMPANION, BRAGO)]


@pytest.mark.parametrize("trigger", ["player", "incident"])
async def test_companion_fight_in_a_reply_to_the_hero_is_an_order_but_an_event_is_not(monkeypatch, trigger):
    attack = ToolCall("set_intent", {"goal": "fight", "target": BRAGO, "attitude": "friendly"})
    async with world([
        FakeStep("Сейчас я им покажу!", [attack]), FakeStep("Тогда подожду."),
    ]) as (fake, link, dialogue, _, parley):
        fake.nearby = [{"id": BRAGO, "name": "Браго", "distance": 100, "guild": 9}]
        await link.attach(COMPANION)
        await link.snapshot(COMPANION, fresh=True)
        orders = Orders(link, TalkDesk(link, dialogue), dialogue)
        orders.parley_quiet = parley.quiet
        parley.companion = orders.companion
        conv = dialogue.open(COMPANION, "Диего", warm=False)
        conv.intent = Intent("follow_hero", "PLAYER", "friendly")
        starts = []
        monkeypatch.setattr(orders, "_start", lambda npc, target, standing: starts.append((npc, target)))
        assert parley.quiet(BRAGO)
        if trigger == "player":
            await dialogue.say_as_player(COMPANION, "Там в пещере бандиты, разберись с ними.")
            assert conv.intent.goal == "fight" and starts == [(COMPANION, BRAGO)]
        else:
            await dialogue.event_turn(COMPANION, "[Рядом замечены бандиты]", tools=["set_intent"])
            assert conv.intent.goal == "follow_hero" and not starts
            rejected = next(i for i in dialogue.llm.calls[1][1] if isinstance(i, ToolResult))
            assert "Нужен приказ героя" in rejected.output
        assert orders.fight_intent(COMPANION, BRAGO)
        assert starts[-1] == (COMPANION, BRAGO)


async def test_expired_ultimatum_attacks_even_with_a_lingering_talk_partner(monkeypatch):
    async with world() as (fake, link, dialogue, _, parley):
        parley.talk = SimpleNamespace(partner=SimpleNamespace(npc=BRAGO))
        monkeypatch.setattr(dialogue, "event_turn", lambda *a, **kw: None)
        await demand(dialogue, parley)
        parley._ticks = 11000
        sent = verdicts(monkeypatch, link)
        await parley._held(held(), parley._generation)
        assert parley.ultimatum(BRAGO)["status"] == "expired"
        assert sent[-1].to == "scripts"
        assert any(op.get("do") == "attack" for msg in fake.story for op in msg.get("effects", []))


async def test_quick_summaries_include_the_same_balance_without_waiting_for_extensions(monkeypatch):
    async with world() as (_, link, dialogue, _, parley):
        conv = dialogue.conversations[BRAGO]
        conv.intent = Intent(attitude="wary")
        quick = FakeBackend("Твоё невежество граничит с безумием.", delay=0)
        dialogue.quick = quick

        async def no_preparation(npc):
            raise AssertionError("the quick summary must not prepare extensions")

        parley.prepare = no_preparation
        brief, _, _ = await dialogue._situation(conv, None, brief=True)
        balance = parley.balance(BRAGO)
        assert balance and balance in brief and balance in parley.situation(BRAGO)
        assert conv.intent.describe_en() in brief
        assert balance in dialogue._brief(conv)
        request = [
            *conv.history, Message("developer", brief + "\n" + REACT_HINT), Message("user", "Я убью вас!")
        ]
        await dialogue._first_reaction(conv, "Я убью вас!", request)
        assert balance in quick.calls[0][1][-2].content
        assert quick.temperatures == [0.6]
        assert parley.balance(OTHER) is None

        dialogue.guild_of = lambda npc: None
        parley._guilds.clear()

        def no_facts(*args):
            raise AssertionError("the quick summary must not read the database")

        monkeypatch.setattr(parley.chronicle, "facts", no_facts)
        assert parley.balance(BRAGO) == balance
        assert parley.balance(OTHER) is None
        parley._on_message(Session(type="session", branch="another"))
        assert parley.balance(BRAGO) is None


@asynccontextmanager
async def _parley_env(fake: FakeGame, *, script=None, hail: bool = True):
    async with connected(fake) as link:
        store = MemoryStore(":memory:")
        dialogue = DialogueManager(
            link, FakeBackend(script=script, delay=0), PersonaProvider(None), memory=store
        )
        dialogue.guild_of = lambda npc: 9 if npc in {BRAGO, MATE} else 3
        chronicle = Chronicle(link, store)
        perception = PerceptionDesk(link)
        if fake.branch is not None:
            await link.attach(BRAGO)
            await link.snapshot(BRAGO, fresh=True)
            dialogue.open(BRAGO, "Браго", warm=False)
        parley = Parley(
            link,
            dialogue,
            chronicle,
            perception=perception,
            companion=lambda npc: npc == COMPANION,
            lead=lambda npc: 10 if npc == BRAGO else 2,
            hail=hail,
        )
        dialogue.extensions.append(parley)
        perception._store(
            NpcView(
                npc=BRAGO,
                name="Браго",
                hero={"id": "PLAYER", "name": "Герой", "distance": 100, "seen": True},
            )
        )
        try:
            yield link, dialogue, chronicle, parley
        finally:
            await parley.close()
            if chronicle._background or dialogue._background:
                await asyncio.gather(
                    *chronicle._background, *dialogue._background, return_exceptions=True
                )
            store.close()


async def _drain_background(parley: Parley) -> None:
    async with asyncio.timeout(2):
        while parley._background:
            results = await asyncio.gather(*parley._background, return_exceptions=True)
            for result in results:
                if isinstance(result, BaseException) and not isinstance(result, asyncio.CancelledError):
                    raise result


async def _invalidate_parley(
    fake: FakeGame,
    link,
    chronicle: Chronicle,
    parley: Parley,
    transition: str,
    *,
    branch: str = "B",
    parent_seq: int | None = None,
) -> None:
    if transition == "loading":
        await fake.send(type="loading")
        await _until(lambda: parley._loading)
    elif transition == "loading_world_loaded":
        await fake.send(type="loading")
        await _until(lambda: parley._loading)
        await fake.send(type="world_loaded", world="ADDONWORLD.ZEN")
        await _until(lambda: not parley._loading and link.world == "ADDONWORLD.ZEN")
    elif transition == "direct_world_loaded":
        before_gen = parley._generation
        await fake.send(type="world_loaded", world="OTHERWORLD.ZEN")
        await _until(lambda: link.world == "OTHERWORLD.ZEN" and parley._generation > before_gen)
    elif transition == "hello":
        before_gen = parley._generation
        await fake.send(type="hello", protocol=fake.protocol, client="fake", codepage="utf-8")
        await _until(lambda: parley._generation > before_gen)
    elif transition == "same_branch_session":
        before_gen = parley._generation
        await fake.send(type="session", branch=chronicle.branch, reason="load")
        await _until(lambda: parley._generation > before_gen)
    elif transition == "session_switch":
        parent = chronicle.branch
        seq = chronicle.memory.head(parent) if parent_seq is None and parent else (parent_seq or 0)
        await fake.send(type="loading")
        await _until(lambda: parley._loading)
        await fake.send(type="session", branch=branch, parent=parent, parent_seq=seq, reason="load")
        await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
        await _until(
            lambda: chronicle.branch == branch and not parley._loading and link.world == "NEWWORLD.ZEN"
        )
    elif transition in {"close", "closed"}:
        await parley.close()
    elif transition in {"disconnect", "disconnected"}:
        assert fake.ws is not None
        await fake.ws.close()
        await _until(lambda: link.closed.is_set())
    else:
        raise AssertionError(f"unknown transition: {transition}")


@pytest.mark.parametrize("stage", ["send_scripts", "attack_hero", "send_lease"])
@pytest.mark.parametrize(
    "transition",
    ["loading_world_loaded", "session_switch", "same_branch_session", "hello", "close", "disconnect"],
)
async def test_held_mid_flight_invalidation_skips_stale_actions_and_cleans_attacking(
    monkeypatch, stage: str, transition: str,
):
    fake = FakeGame(branch="test-branch")
    fake.nearby = [{"id": MATE, "name": "Бандит", "distance": 350, "guild": 9}]
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        hail_body(monkeypatch, dialogue, parley)
        hailed: list[str] = []

        async def spy_hail(npc: str, generation: int, *, token=None) -> None:
            hailed.append(npc)

        monkeypatch.setattr(parley, "_hail", spy_hail)

        if stage in {"send_scripts", "attack_hero"}:
            chronicle.record({"fact": "caught", "npc": BRAGO, "quest": "lie"})

        entered = asyncio.Event()
        release = asyncio.get_running_loop().create_future()

        change_intents: list[tuple[str, str | None]] = []
        orig_change_intent = dialogue.change_intent

        def tracked_change_intent(npc: str, name: str, **kw):
            change_intents.append((npc, kw.get("goal")))
            return orig_change_intent(npc, name, **kw)

        monkeypatch.setattr(dialogue, "change_intent", tracked_change_intent)

        attack_heroes: list[str] = []

        async def tracked_attack_hero(conv, intent):
            attack_heroes.append(conv.npc)
            if stage == "attack_hero":
                entered.set()
                await release
            return "", False

        monkeypatch.setattr(dialogue, "_attack_hero", tracked_attack_hero)

        orig_send = link.send

        async def tracked_send(cmd):
            if isinstance(cmd, HoldVerdictCmd) and (
                (stage == "send_scripts" and cmd.to == "scripts")
                or (stage == "send_lease" and cmd.to == "parley")
            ):
                entered.set()
                await release
            await orig_send(cmd)

        monkeypatch.setattr(link, "send", tracked_send)

        task = asyncio.create_task(parley._held(held(), parley._generation))
        try:
            async with asyncio.timeout(2):
                await entered.wait()
            before_intents = len(change_intents)
            await _invalidate_parley(fake, link, chronicle, parley, transition)
            if not release.done():
                release.set_result(None)
            async with asyncio.timeout(2):
                await task
            await _drain_background(parley)
        finally:
            if not release.done():
                release.set_result(None)
            if not task.done():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            await _drain_background(parley)

        if stage in {"send_scripts", "send_lease"}:
            assert change_intents == []
            assert attack_heroes == []
        else:
            assert len(change_intents) == before_intents
            assert attack_heroes == [BRAGO]
        assert hailed == []
        assert parley._pending_hails == {}
        assert parley._hails == {}
        assert parley._attacking == set()


@pytest.mark.parametrize("transition", ["loading_world_loaded", "disconnect"])
async def test_held_finally_preserves_new_world_attacking_and_cleans_on_disconnect(
    monkeypatch, transition: str,
):
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        chronicle.record({"fact": "caught", "npc": BRAGO, "quest": "lie"})
        entered = asyncio.Event()
        release = asyncio.get_running_loop().create_future()

        async def slow_attack(_conv, _intent):
            entered.set()
            await release
            return "", False

        monkeypatch.setattr(dialogue, "_attack_hero", slow_attack)
        task = asyncio.create_task(parley._held(held(), parley._generation))
        try:
            async with asyncio.timeout(2):
                await entered.wait()
            await _invalidate_parley(fake, link, chronicle, parley, transition)
            if transition == "loading_world_loaded":
                parley._attacking.add(BRAGO)
            release.set_result(None)
            async with asyncio.timeout(2):
                await task
        finally:
            if not release.done():
                release.set_result(None)
            if not task.done():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

        if transition == "loading_world_loaded":
            assert BRAGO in parley._attacking
        else:
            assert BRAGO not in parley._attacking


@pytest.mark.parametrize("stage", ["snapshot", "story_state", "approach"])
@pytest.mark.parametrize(
    "transition",
    ["loading_world_loaded", "session_switch", "hello", "close", "disconnect"],
)
async def test_hail_mid_flight_invalidation_aborts_without_hailed_fact_or_turn(
    monkeypatch, stage: str, transition: str,
):
    fake = FakeGame(branch="test-branch")
    fake.nearby = [{"id": MATE, "name": "Бандит", "distance": 350, "guild": 9}]
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        _, turns = hail_body(monkeypatch, dialogue, parley)
        opens: list[tuple[str, str]] = []
        orig_open = dialogue.open

        def tracked_open(npc: str, name: str, **kw):
            opens.append((npc, name))
            return orig_open(npc, name, **kw)

        monkeypatch.setattr(dialogue, "open", tracked_open)

        entered = asyncio.Event()
        release = asyncio.get_running_loop().create_future()

        if stage == "snapshot":
            orig_snapshot = link.snapshot

            async def slow_snapshot(npc: str, **kw):
                entered.set()
                await release
                return await orig_snapshot(npc, **kw)

            monkeypatch.setattr(link, "snapshot", slow_snapshot)
        elif stage == "story_state":
            orig_story_state = link.story_state

            async def slow_story_state(**kw):
                entered.set()
                await release
                return await orig_story_state(**kw)

            monkeypatch.setattr(link, "story_state", slow_story_state)
        else:
            async def slow_approach(lk, bodies, talk, npc, *, valid):
                entered.set()
                await release
                return True

            monkeypatch.setattr("gothic_ai.initiative.approach", slow_approach)

        await parley._held(held(), parley._generation)
        try:
            async with asyncio.timeout(2):
                await entered.wait()
            await _invalidate_parley(fake, link, chronicle, parley, transition)
            if not release.done():
                release.set_result(None)
            await _drain_background(parley)
        finally:
            if not release.done():
                release.set_result(None)
            await _drain_background(parley)

        assert parley.talk.begun == []
        assert opens == []
        assert turns == []
        assert not any(f.get("hailed") for f in chronicle.facts("parley_encounter"))
        assert parley._hails == {}
        assert parley._pending_hails == {}


@pytest.mark.parametrize("kind", ["bandit_hail", "ultimatum"])
@pytest.mark.parametrize(
    "transition",
    [
        "loading",
        "session_switch",
        "switch_away_and_back",
        "hello",
        "loading_world_loaded",
        "close",
        "disconnect",
    ],
)
async def test_relevant_callbacks_become_false_across_lifecycle_transitions(
    monkeypatch, kind: str, transition: str,
):
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        turns: list[tuple[str, str, dict]] = []
        if kind == "bandit_hail":
            _, turns = hail_body(monkeypatch, dialogue, parley)
            await parley._held(held(), parley._generation)
            await finish_hails(parley)
        else:
            monkeypatch.setattr(
                dialogue, "event_turn", lambda npc, cue, **kw: turns.append((npc, cue, kw)) or True,
            )
            await demand(dialogue, parley)
            parley._on_message(NpcViews(type="npc_views", t=11000, views=[]))
            parley.tick()

        assert len(turns) == 1
        relevant = turns[0][2]["relevant"]
        assert relevant() is True

        if transition == "switch_away_and_back":
            orig_branch = chronicle.branch
            seq = chronicle.memory.head(orig_branch)
            await _invalidate_parley(
                fake, link, chronicle, parley, "session_switch", branch="B", parent_seq=seq,
            )
            await fake.send(type="loading")
            await _until(lambda: parley._loading)
            await fake.send(type="session", branch=orig_branch, reason="load")
            await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
            await _until(
                lambda: (
                    chronicle.branch == orig_branch and not parley._loading and link.world == "NEWWORLD.ZEN"
                )
            )
        else:
            await _invalidate_parley(fake, link, chronicle, parley, transition)

        assert relevant() is False


@pytest.mark.parametrize("reason", ["loading", "closed", "disconnected", "no_branch"])
async def test_accept_deal_is_noop_when_inactive_on_entry(reason: str):
    fake = FakeGame(branch=None if reason == "no_branch" else "test-branch")
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        if reason != "no_branch":
            await demand(dialogue, parley)
            await _invalidate_parley(fake, link, chronicle, parley, reason)
        await parley.accept_deal(BRAGO, 4, now=480)
        if reason != "no_branch":
            assert chronicle.facts("truce") == []
            assert parley.ultimatum(BRAGO) is None
            assert chronicle.facts("parley_ultimatum")[-1]["status"] == "active"


@pytest.mark.parametrize(
    "transition",
    ["loading_world_loaded", "session_switch", "hello", "close", "disconnect"],
)
async def test_accept_deal_stops_between_calm_calls_when_invalidated_mid_loop(
    monkeypatch, transition: str,
):
    fake = FakeGame(branch="test-branch")
    fake.nearby = [{"id": MATE, "name": "Бандит", "distance": 350, "guild": 9}]
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        for npc, name in ((BRAGO, "Браго"), (MATE, "Бандит")):
            conv = dialogue.open(npc, name, warm=False)
            conv.intent = Intent("fight", "PLAYER", "hostile")

        calmed: list[str] = []

        async def slow_calm(conv, intent, *, native_attitude="ATT_NEUTRAL"):
            calmed.append(conv.npc)
            if len(calmed) == 1:
                await _invalidate_parley(fake, link, chronicle, parley, transition)

        monkeypatch.setattr(dialogue, "_calm", slow_calm)
        await parley.accept_deal(BRAGO, 4)
        assert len(calmed) == 1


@pytest.mark.parametrize("reason", ["loading", "closed", "disconnected", "no_branch"])
async def test_sync_entrypoints_and_on_message_are_guarded_when_inactive(monkeypatch, reason: str):
    fake = FakeGame(branch=None if reason == "no_branch" else "test-branch")
    fake.nearby = [{"id": MATE, "name": "Бандит", "distance": 350, "guild": 9}]
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        snap_msg = link.snapshots.get(BRAGO)
        if reason != "no_branch":
            assert snap_msg is not None
            await parley.accept_deal(BRAGO, 4)
            await demand(dialogue, parley)
            parley._on_message(
                NpcViews(type="npc_views", t=2000, views=[parley.perception.view(BRAGO)])
            )
            assert parley.negotiable(BRAGO) is True
            assert parley.quiet(BRAGO) is True
            assert parley.truce(BRAGO) is not None
            assert parley.ultimatum(BRAGO) is not None
            assert parley.balance(BRAGO) is not None
            assert parley.combat_balance(BRAGO) is not None
            assert parley.situation(BRAGO) is not None
            assert parley.tools(BRAGO) != []
            assert parley.now() is not None
            await _invalidate_parley(fake, link, chronicle, parley, reason)
        else:
            snap_msg = Snapshot(
                type="snapshot",
                t=1000,
                world=WorldInfo(name="NEWWORLD.ZEN", day=0, hour=8, minute=0),
                npc=NpcState(
                    id=BRAGO,
                    name="Браго",
                    pos=(0.0, 0.0, 0.0),
                    rot=0.0,
                    hp=100,
                    hp_max=100,
                    busy=False,
                ),
            )

        turns: list = []
        monkeypatch.setattr(dialogue, "event_turn", lambda *a, **kw: turns.append((a, kw)) or True)

        assert parley.negotiable(BRAGO) is False
        assert parley.quiet(BRAGO) is False
        assert parley.fight_reason(BRAGO) is None
        assert parley.truce(BRAGO) is None
        assert parley.ultimatum(BRAGO) is None
        assert parley.bandit(BRAGO) is False
        assert parley.members(BRAGO) == []
        assert parley.now() is None
        assert parley.balance(BRAGO) is None
        assert parley.combat_balance(BRAGO) is None
        assert parley.situation(BRAGO) is None
        assert parley.tools(BRAGO) == []
        assert parley._relevant(BRAGO, "u1") is False

        ult_before = chronicle.facts("parley_ultimatum") if chronicle.branch is not None else []
        parley._ticks = 999999
        parley.hero_said(BRAGO)
        parley.tick()
        await parley.prepare(BRAGO)
        assert turns == []
        if chronicle.branch is not None:
            assert chronicle.facts("parley_ultimatum") == ult_before

        conv = SimpleNamespace(npc=BRAGO, persona=SimpleNamespace(name="Браго"))
        rejected = await parley.handle(
            dialogue, conv, ToolCall("ultimatum", {"demand": "Золото", "seconds": 20}), None,
        )
        assert rejected is not None and rejected.status == "rejected"
        unrelated = await parley.handle(
            dialogue, conv, ToolCall("set_intent", {"goal": "none"}), None,
        )
        assert unrelated is None

        ticks_before = parley._ticks
        minute_before = parley._minute
        roster_before = dict(parley._roster)
        guilds_before = dict(parley._guilds)
        roster_complete_before = parley._roster_complete
        causes_before = len(chronicle.facts("parley_cause")) if chronicle.branch is not None else 0
        spawned: list = []

        def spy_spawn(coro):
            spawned.append(coro)
            coro.close()
            return None

        monkeypatch.setattr(parley, "_spawn", spy_spawn)

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", RuntimeWarning)
            parley._on_message(snap_msg.model_copy(update={"t": ticks_before + 5000}))
            parley._on_message(
                NpcViews(
                    type="npc_views",
                    t=ticks_before + 6000,
                    views=[NpcView(npc=BRAGO, name="Браго", time=999)],
                )
            )
            parley._on_message(
                NpcRoster(
                    type="npc_roster",
                    t=ticks_before + 7000,
                    full=True,
                    npcs=[{"id": "BDT_999_NEW", "name": "Новый", "guild": 9, "distance": 100}],
                )
            )
            parley._on_message(held())
            parley._on_message(
                Perception(type="perception", npc=BRAGO, perc="ASSESSDAMAGE", other="PLAYER", distance=100)
            )
            parley._on_message(
                NpcEvent(type="npc_event", npc=BRAGO, kind="attack", other="PLAYER", detail="you")
            )
            parley._on_message(
                HeroDeed(
                    type="hero_deed",
                    id="hd-inactive",
                    kind="attack",
                    victim=MATE,
                    victim_guild=9,
                    position={"x": 0, "y": 0, "z": 0},
                    witnesses=[BRAGO],
                )
            )
            parley._on_message(
                NpcDeed(
                    type="npc_deed",
                    id="nd-inactive",
                    kind="attack",
                    culprit=COMPANION,
                    victim=MATE,
                    victim_guild=9,
                    position={"x": 0, "y": 0, "z": 0},
                    witnesses=[BRAGO],
                )
            )
            gc.collect()

        assert not [w for w in caught_warnings if "was never awaited" in str(w.message)]
        assert spawned == []
        assert parley._ticks == ticks_before
        assert parley._minute == minute_before
        assert parley._roster == roster_before
        assert parley._guilds == guilds_before
        assert parley._roster_complete is roster_complete_before
        if chronicle.branch is not None:
            assert len(chronicle.facts("parley_cause")) == causes_before


@pytest.mark.parametrize("transition", ["hello", "direct_world_loaded"])
async def test_hello_and_bumped_world_loaded_reset_world_and_cancel_hails(monkeypatch, transition: str):
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        hail_body(monkeypatch, dialogue, parley)
        approaching = asyncio.Event()
        release = asyncio.get_running_loop().create_future()
        cancelled = False

        async def slow_approach(lk, bodies, talk, npc, *, valid):
            nonlocal cancelled
            approaching.set()
            try:
                await release
                return True
            except asyncio.CancelledError:
                cancelled = True
                raise

        monkeypatch.setattr("gothic_ai.initiative.approach", slow_approach)
        parley._on_message(
            NpcRoster(
                type="npc_roster",
                t=5000,
                full=True,
                npcs=[{"id": BRAGO, "name": "Браго", "guild": 9, "distance": 100}],
            )
        )
        parley._on_message(
            NpcViews(
                type="npc_views",
                t=5000,
                views=[parley.perception.view(BRAGO).model_copy(update={"time": 500})],
            )
        )
        parley.balance(BRAGO)
        assert parley._ticks == 5000 and parley._minute == 500
        assert BRAGO in parley._roster and parley._roster_complete is True
        assert BRAGO in parley._last_balance

        await parley._held(held(), parley._generation)
        try:
            async with asyncio.timeout(2):
                await approaching.wait()
            assert parley._pending_hails and parley._hails
            gen_before = parley._generation
            await _invalidate_parley(fake, link, chronicle, parley, transition)
            await _drain_background(parley)
        finally:
            if not release.done():
                release.set_result(None)
            await _drain_background(parley)

        assert cancelled is True
        assert parley._generation > gen_before
        assert parley._loading is False
        assert parley._ticks == 0
        assert parley._minute is None
        assert parley._roster == {}
        assert parley._roster_complete is False
        assert parley._last_balance == {}
        assert parley._pending_hails == {}
        assert parley._hails == {}
        assert parley._far_since == {}
        assert parley._attacking == set()
        assert BRAGO in parley._guilds


async def test_portal_clears_while_loading_session_world_loaded_preserves_ultimatum_and_encounter():
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, dialogue, chronicle, parley):
        await demand(dialogue, parley)
        threat = parley.ultimatum(BRAGO)
        encounter = parley._encounter(BRAGO)
        assert threat is not None and encounter is not None

        await _invalidate_parley(fake, link, chronicle, parley, "session_switch", branch="loaded-save")
        assert parley.ultimatum(BRAGO) == threat
        assert [f["id"] for f in parley._encounters()] == [encounter["id"]]

        await _invalidate_parley(fake, link, chronicle, parley, "loading_world_loaded")
        assert parley.ultimatum(BRAGO) is None
        assert chronicle.facts("parley_ultimatum")[-1]["why"] == "left"
        assert parley._encounters() == []
        assert chronicle.facts("parley_encounter")[-1]["why"] == "world"


async def test_run_exits_on_close_and_disconnect_and_skips_while_loading_or_no_branch(monkeypatch):
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, _, chronicle, parley):
        ticks: list[int] = []
        orig_tick = parley.tick
        monkeypatch.setattr(parley, "tick", lambda: (ticks.append(1), orig_tick())[1])

        await _invalidate_parley(fake, link, chronicle, parley, "loading")
        run_task = asyncio.create_task(parley.run())
        try:
            await asyncio.sleep(0.03)
            assert ticks == []

            await fake.send(type="world_loaded", world="ADDONWORLD.ZEN")
            await _until(lambda: not parley._loading and link.world == "ADDONWORLD.ZEN")
            await _until(lambda: len(ticks) >= 1, timeout=1.5)

            await parley.close()
            await asyncio.wait_for(run_task, timeout=1.0)
        finally:
            if not run_task.done():
                run_task.cancel()
                await asyncio.gather(run_task, return_exceptions=True)

    fake2 = FakeGame(branch="test-branch")
    async with _parley_env(fake2) as (link2, _, _, parley2):
        run_task2 = asyncio.create_task(parley2.run())
        try:
            await asyncio.sleep(0.02)
            assert fake2.ws is not None
            await fake2.ws.close()
            await _until(lambda: link2.closed.is_set())
            await asyncio.wait_for(run_task2, timeout=1.0)
        finally:
            if not run_task2.done():
                run_task2.cancel()
                await asyncio.gather(run_task2, return_exceptions=True)

    fake3 = FakeGame(branch=None)
    async with _parley_env(fake3) as (_, _, _, parley3):
        ticks3: list[int] = []
        monkeypatch.setattr(parley3, "tick", lambda: ticks3.append(1))
        run_task3 = asyncio.create_task(parley3.run())
        try:
            await asyncio.sleep(0.03)
            assert ticks3 == []
            await parley3.close()
            await asyncio.wait_for(run_task3, timeout=1.0)
        finally:
            if not run_task3.done():
                run_task3.cancel()
                await asyncio.gather(run_task3, return_exceptions=True)


async def test_close_clears_detaches_preserves_other_callbacks_and_is_idempotent():
    fake = FakeGame(branch="test-branch")
    async with _parley_env(fake) as (link, dialogue, _, parley):
        bg_entered = asyncio.Event()
        bg_cancelled = False

        async def bg_job() -> None:
            nonlocal bg_cancelled
            bg_entered.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                bg_cancelled = True
                raise

        bg_task = parley._spawn(bg_job())
        assert bg_task is not None
        async with asyncio.timeout(2):
            await bg_entered.wait()

        parley._far_since["enc-1"] = 100
        parley._attacking.add(BRAGO)
        parley._roster[BRAGO] = SimpleNamespace(name="Браго")
        parley._guilds[BRAGO] = 9
        parley._last_balance[BRAGO] = "bal"
        parley._ticks = 5000
        parley._minute = 480
        parley._roster_complete = True

        assert parley._on_message in link.listeners
        assert parley in dialogue.extensions
        assert parley.hero_said in dialogue.on_player_said
        assert dialogue.fight_reason == parley.fight_reason
        assert dialogue.balance == parley.balance

        await parley.close()
        assert parley._closed is True
        assert bg_cancelled is True
        assert bg_task.done() is True
        assert parley._background == set()
        assert parley._pending_hails == {}
        assert parley._hails == {}
        assert parley._far_since == {}
        assert parley._attacking == set()
        assert parley._roster == {}
        assert parley._guilds == {}
        assert parley._last_balance == {}
        assert parley._ticks == 0
        assert parley._minute is None
        assert parley._roster_complete is False
        assert parley._on_message not in link.listeners
        assert parley not in dialogue.extensions
        assert parley.hero_said not in dialogue.on_player_said
        assert dialogue.fight_reason is None
        assert dialogue.balance is None

        await parley.close()
        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", RuntimeWarning)
            parley._on_message(Hello(type="hello", protocol=fake.protocol, client="fake", codepage="utf-8"))
            parley._on_message(Loading(type="loading"))
            parley._on_message(Session(type="session", branch="B", reason="load"))
            parley._on_message(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
            parley._on_message(held())
            gc.collect()
        assert not [w for w in caught_warnings if "was never awaited" in str(w.message)]
        assert parley._closed is True

    fake2 = FakeGame(branch="test-branch")
    async with _parley_env(fake2) as (_, dialogue2, _, parley2):
        def other_reason(npc, snap=None, target="PLAYER"):
            return None

        def other_balance(npc):
            return None

        dialogue2.fight_reason = other_reason
        dialogue2.balance = other_balance
        await parley2.close()
        assert dialogue2.fight_reason is other_reason
        assert dialogue2.balance is other_balance


async def test_minimal_stub_link_and_parley_new_resilience():
    class _StubLink:
        def __init__(self, *, with_extras: bool) -> None:
            self.listeners: list = []
            if with_extras:
                self.closed = asyncio.Event()
                self.session = None
                self.world_generation = 0
                self.snapshots: dict = {}

    for with_extras in (False, True):
        stub = _StubLink(with_extras=with_extras)
        dialogue = SimpleNamespace(
            guild_of=lambda _npc: None,
            extensions=[],
            on_player_said=[],
            conversations={},
        )
        chronicle = SimpleNamespace(branch="A", facts=lambda _kind=None: [], record=lambda _f: None)
        parley = Parley(stub, dialogue, chronicle)
        dialogue.extensions.append(parley)

        assert parley._seen_world_gen == 0
        token0 = parley._token()
        assert parley._valid(token0) is True
        assert parley._active_sync() is True

        parley._on_message(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
        assert parley._valid(token0) is True

        if with_extras:
            stub.world_generation = 1
            parley._on_message(WorldLoaded(type="world_loaded", world="ADDONWORLD.ZEN"))
            assert parley._valid(token0) is False
            assert parley._valid(parley._token()) is True

        run_task = asyncio.create_task(parley.run())
        try:
            await asyncio.sleep(0.02)
            if with_extras:
                stub.closed.set()
            else:
                await parley.close()
            await asyncio.wait_for(run_task, timeout=1.0)
            await parley.close()
            await parley.close()
        finally:
            if not run_task.done():
                run_task.cancel()
                await asyncio.gather(run_task, return_exceptions=True)

        assert parley._on_message not in stub.listeners
        assert parley not in dialogue.extensions
        assert parley.hero_said not in dialogue.on_player_said
        assert dialogue.fight_reason is None
        assert dialogue.balance is None

    for with_branch_none in (False, True):
        bare = Parley.__new__(Parley)
        if with_branch_none:
            bare.chronicle = SimpleNamespace(branch=None)
        assert bare._active_sync() is False
        assert bare.negotiable(BRAGO) is False
        assert bare.quiet(BRAGO) is False
        assert bare.bandit(BRAGO) is False
        assert bare.members(BRAGO) == []
        assert bare.now() is None
        assert bare.ultimatum(BRAGO) is None
        assert bare.truce(BRAGO) is None
        assert bare.fight_reason(BRAGO) is None
        assert bare.balance(BRAGO) is None
        assert bare.combat_balance(BRAGO) is None
        assert bare.situation(BRAGO) is None
        assert bare.tools(BRAGO) == []
        assert bare._relevant(BRAGO, "u1") is False
        bare.hero_said(BRAGO)
        bare.tick()
        await bare.prepare(BRAGO)
        await bare.accept_deal(BRAGO, 4)
        out = await bare.handle(None, SimpleNamespace(npc=BRAGO), ToolCall("ultimatum", {}), None)
        assert out is not None and out.status == "rejected"
        await bare.close()
