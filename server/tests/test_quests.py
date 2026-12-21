import asyncio
import gc
import json
import logging
import warnings
from collections.abc import Callable
from contextlib import asynccontextmanager
from typing import Any

import pytest

from gothic_ai.chronicle import Chronicle
from gothic_ai.dialogue import DialogueManager
from gothic_ai.game import GameDisconnected, GameError
from gothic_ai.journal import Journal
from gothic_ai.llm import ToolCall
from gothic_ai.llm.fake import FakeBackend, FakeStep
from gothic_ai.memory import MemoryStore
from gothic_ai.persona import PersonaProvider
from gothic_ai.protocol import Session, WorldLoaded
from gothic_ai.quests import Lie, QuestBoard, caught, unmask
from gothic_ai.trust import WORD_BROKEN
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import XARDAS, _until

PAY = FakeStep("Держи, заслужил.", [ToolCall("pay_reward", {"quest": "Q1"}, "c1")])


async def _setup(fake: FakeGame, llm: FakeBackend, store: MemoryStore):
    link_cm = connected(fake)
    link = await link_cm.__aenter__()
    dialogue = DialogueManager(link, llm, PersonaProvider(None), memory=store)
    chronicle = Chronicle(link, store)
    board = QuestBoard(link, dialogue, chronicle, hero_distance=lambda npc: 300.0)
    await link.attach(XARDAS)  # the fake game hands items over only for attached npc's
    await link.snapshot(XARDAS)
    return link_cm, dialogue, chronicle, board


async def test_a_lie_is_paid_found_out_and_spread():
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[PAY, FakeStep("Ну?")], delay=0)
    link_cm, dialogue, chronicle, board = await _setup(fake, llm, store)
    try:
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        spawn = next(m for m in fake.story if m["type"] == "story_spawn")
        assert (spawn["instance"], spawn["count"], spawn["near"]) == ("WOLF", 2, XARDAS)
        assert q.tag == spawn["tag"] == "Q1_WOLF"
        await _until(lambda: any(m["type"] == "story_watch" and m["npcs"] == [XARDAS] for m in fake.story))

        # the hero kills one wolf of two and says he killed them all
        await fake.send(type="npc_died", npc="WOLF", tag=q.tag, killer="PLAYER")
        await _until(lambda: chronicle.killed(q.tag, "PLAYER") == 1)
        dialogue.open(XARDAS, "Ксардас")
        assert "pay_reward" in [t.name for t in dialogue._offered(XARDAS)]
        await dialogue.say_as_player(XARDAS, "Я перебил волков [Герой отдаёт шкуры], плати.")
        await _until(lambda: q.paid and q.lie)
        assert "(Герой отдаёт шкуры)" in llm.calls[0][1][-1].content  # his words, not a remark
        assert any(a["action"] == "give_item" for a in fake.received if a["type"] == "action")
        assert chronicle.facts("lie")[0]["truth"] == "killed 1 of 2"
        assert "You believed the hero" in board.situation(XARDAS)
        assert "pay_reward" not in [t.name for t in dialogue._offered(XARDAS)]  # paid already

        # a wolf that lives turns up 8 m from the giver, behind a wall: nothing yet
        fake.people_near = [{"npc": "PC_THIEF", "name": "Диего", "distance": 500, "guild": 0}]
        near = [{"npc": XARDAS, "distance": 800}]
        await fake.send(type="story_world", tags=[{"tag": q.tag, "alive": 1, "dead": 1, "near": near}])
        run = asyncio.create_task(board.run())
        await asyncio.sleep(1.5)
        assert chronicle.facts("found_out") == []
        # it comes out where the giver sees it: the lie is found out
        near = [{"npc": XARDAS, "distance": 800, "seen": 800}]
        await fake.send(type="story_world", tags=[{"tag": q.tag, "alive": 1, "dead": 1, "near": near}])
        await _until(lambda: chronicle.facts("rumor") != [], 5)  # the last of the consequences
        run.cancel()
        await _until(lambda: any(m["type"] == "story_effect" for m in fake.story))
        effects = next(m for m in fake.story if m["type"] == "story_effect")["effects"]
        assert [e["do"] for e in effects] == ["refuse_talk", "attack"]  # the hero is 3 m away
        assert dialogue.conversations[XARDAS].intent.attitude == "hostile"
        told = [e.content for e in dialogue.conversations[XARDAS].memory.entries]
        assert any("hero lied" in t and "8 m" in t for t in told)
        heard = [e.content for e in dialogue.conversations["PC_THIEF"].memory.entries]
        assert any(t.startswith("[Rumor: Ксардас") for t in heard)
        assert "lied about this" in board.situation(XARDAS)
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("killer", ["PLAYER", "NONE_100_XARDAS"])
async def test_the_truth_is_no_lie_and_quests_follow_the_save(killer):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(script=[PAY, FakeStep("Ну?")], delay=0)
    link_cm, dialogue, chronicle, board = await _setup(fake, llm, store)
    try:
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 1, "ITPO_HEALTH_01", "Эликсир", 1)
        await fake.send(type="npc_died", npc="WOLF", tag=q.tag, killer=killer)
        await _until(lambda: board.done(q))
        dialogue.open(XARDAS, "Ксардас")
        await dialogue.say_as_player(XARDAS, "Волк мёртв.")
        await _until(lambda: chronicle.facts("paid") != [])
        assert not q.lie and chronicle.facts("lie") == []

        # a load of a save made before the quest: it is gone; one made after it: it is back, paid
        head = store.head("A")
        await fake.send(type="session", branch="B", parent="A", parent_seq=0, reason="load")
        await _until(lambda: board.quests == {})
        await fake.send(type="session", branch="C", parent="A", parent_seq=head, reason="load")
        await _until(lambda: "Q1" in board.quests and board.quests["Q1"].paid)
    finally:
        await link_cm.__aexit__(None, None, None)


@pytest.mark.parametrize("lied", [False, True])
async def test_pay_reward_names_the_actual_trust_reason(lied):
    fake = FakeGame(branch="A")
    store = MemoryStore(":memory:")
    llm = FakeBackend(delay=0)
    link_cm, dialogue, chronicle, board = await _setup(fake, llm, store)
    try:
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 1, "ITPO_HEALTH_01", "Эликсир", 1)
        chronicle.record({"fact": "gate_vouch_broken", "npc": XARDAS, "crime_kind": "theft"})
        if lied:
            chronicle.record({"fact": "caught", "npc": XARDAS, "quest": "OLD_QUEST"})
        record = board.trust.of(XARDAS)
        assert record.crimes and not record.broke
        assert bool(record.lied) is lied
        conv = dialogue.open(XARDAS, "Ксардас")
        result = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), None)
        assert result is not None and result.status == "rejected"
        reason = "his deeds undermined your trust (you vouched for him and he committed a crime: theft)"
        if lied:
            reason = f"he has lied to you before; {reason}"
        else:
            assert "lied" not in result.output
        assert result.output == f"Rejected: {reason}. {WORD_BROKEN}"
        assert not q.paid and chronicle.facts("paid") == []
    finally:
        await link_cm.__aexit__(None, None, None)


class _SlowQuestsGame(FakeGame):
    def __init__(self, *, hold_msg: str | None = None, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.hold_msg = hold_msg
        self.held_seen = asyncio.Event()
        self.release_held: asyncio.Future[None] | None = None
        self.story_spawn_calls = 0
        self.story_effect_calls = 0
        self.story_nearby_calls = 0
        self.story_state_calls = 0

    async def handle(self, msg: dict[str, Any]) -> None:
        msg_type = msg["type"]
        if msg_type == "story_spawn":
            self.story_spawn_calls += 1
        elif msg_type == "story_effect":
            self.story_effect_calls += 1
        elif msg_type == "story_nearby":
            self.story_nearby_calls += 1
        elif msg_type == "story_state":
            self.story_state_calls += 1

        if self.hold_msg == msg_type:
            self.hold_msg = None
            self.held_seen.set()
            release = self.release_held
            assert release is not None

            async def finish() -> None:
                await release
                await FakeGame.handle(self, msg)

            self._spawn(finish())
            return

        await super().handle(msg)


@asynccontextmanager
async def _quests_env(fake: FakeGame, *, store: MemoryStore | None = None):
    mem = MemoryStore(":memory:") if store is None else store
    llm = FakeBackend(delay=0)
    journal_entries: list[dict[str, Any]] = []
    async with connected(fake) as link:
        dialogue = DialogueManager(link, llm, PersonaProvider(None), memory=mem)
        chronicle = Chronicle(link, mem)
        board = QuestBoard(
            link,
            dialogue,
            chronicle,
            hero_distance=lambda _npc: 300.0,
            journal=Journal(journal_entries.append),
        )
        if fake.branch is not None:
            await _until(lambda: chronicle.branch == fake.branch)
        await link.attach(XARDAS)
        await link.snapshot(XARDAS)
        try:
            yield link, mem, dialogue, chronicle, board, journal_entries
        finally:
            rel = getattr(fake, "release_held", None)
            if rel is not None and not rel.done():
                rel.set_result(None)
            await board.close()
            if chronicle._background or dialogue._background:
                await asyncio.gather(*chronicle._background, *dialogue._background, return_exceptions=True)
            if store is None:
                mem.close()


async def _switch_branch(
    fake: FakeGame,
    chronicle: Chronicle,
    board: QuestBoard,
    *,
    branch: str,
    parent: str,
    parent_seq: int,
) -> None:
    await fake.send(type="loading")
    await _until(lambda: board._loading)
    await fake.send(type="session", branch=branch, parent=parent, parent_seq=parent_seq, reason="load")
    await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
    await _until(lambda: chronicle.branch == branch and not board._loading and not board._background)


async def _give_and_pay_lie(
    link: Any,
    dialogue: DialogueManager,
    board: QuestBoard,
):
    q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
    conv = dialogue.open(XARDAS, "Ксардас")
    snap = link.snapshots[XARDAS]
    outcome = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), snap)
    assert outcome is not None and outcome.status == "accepted"
    await _until(lambda: not conv.actions and q.paid and q.lie)
    return q, conv, snap


class _MinimalLink:
    def __init__(self, *, branch: str | None = "A", with_world_gen: bool = False) -> None:
        self.listeners: list[Any] = []
        self.session: Any = Session(type="session", branch=branch, reason="new_game") if branch else None
        if with_world_gen:
            self.world_generation: int | None = None
        self.snapshots: dict[str, Any] = {}
        self.sent: list[Any] = []
        self.day = 2
        self.nearby: list[dict[str, Any]] = [{"npc": "PC_THIEF", "name": "Диего", "distance": 400}]
        self.effects: list[tuple[str, list[dict[str, Any]]]] = []
        self.watches: list[tuple[list[str], str]] = []
        self.spawned: list[tuple[str, str, int]] = []
        self.on_story_state: Callable[[], None] | None = None
        self.on_story_effect: Callable[[], None] | None = None
        self.on_story_nearby: Callable[[], None] | None = None

    async def send(self, msg: Any) -> None:
        self.sent.append(msg)

    async def story_state(self) -> dict[str, Any]:
        if self.on_story_state is not None:
            self.on_story_state()
        return {"day": self.day}

    async def story_effect(self, npc: str, effects: list[dict[str, Any]]) -> None:
        self.effects.append((npc, effects))
        if self.on_story_effect is not None:
            self.on_story_effect()

    async def story_nearby(self, npc: str, radius: int = 2000) -> list[dict[str, Any]]:
        if self.on_story_nearby is not None:
            self.on_story_nearby()
        return list(self.nearby)

    async def story_watch(self, npcs: list[str], owner: str = "") -> None:
        self.watches.append((list(npcs), owner))

    async def story_spawn(
        self, instance: str, tag: str, count: int = 1, near: str | None = None, distance: int = 600
    ) -> int:
        self.spawned.append((instance, tag, count))
        return count


@pytest.mark.parametrize("reason", ["loading", "no_branch", "closed", "disconnected"])
async def test_give_rejects_when_invalid_before_story_spawn(reason: str):
    fake = FakeGame(branch=None if reason == "no_branch" else "A")
    async with _quests_env(fake) as (link, _, _, chronicle, board, _):
        if reason == "loading":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
        elif reason == "closed":
            await board.close()
        elif reason == "disconnected":
            assert fake.ws is not None
            await fake.ws.close()
            await _until(lambda: link.closed.is_set())

        expected_exc = GameDisconnected if reason == "disconnected" else GameError
        with pytest.raises(expected_exc):
            await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)

        assert fake.story == []
        assert board.quests == {}
        if chronicle.branch is not None:
            assert chronicle.facts("spawned") == []
            assert chronicle.facts("quest") == []


@pytest.mark.parametrize("transition", ["loading_world_loaded", "session_switch"])
async def test_give_aborts_after_story_spawn_on_world_or_session_invalidation(transition: str):
    fake = _SlowQuestsGame(hold_msg="story_spawn", branch="A")
    async with _quests_env(fake) as (link, store, _, chronicle, board, _):
        fake.release_held = asyncio.get_running_loop().create_future()
        give_task = asyncio.create_task(
            board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        )
        await fake.held_seen.wait()

        if transition == "loading_world_loaded":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        else:
            await _switch_branch(fake, chronicle, board, branch="B", parent="A", parent_seq=store.head("A"))

        fake.release_held.set_result(None)
        with pytest.raises(GameError):
            await give_task

        assert board.quests == {}
        assert chronicle.facts("spawned") == []
        assert chronicle.facts("quest") == []
        assert store.facts("A") == []
        assert not any(m["type"] == "story_watch" and XARDAS in m["npcs"] for m in fake.story)

        # A subsequent give on the active world/branch succeeds cleanly.
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        assert q.id in board.quests and len(chronicle.facts("quest")) == 1


@pytest.mark.parametrize("transition", ["loading_world_loaded", "session_switch"])
async def test_pay_rolls_back_and_drops_facts_when_invalidated_before_or_during_give(transition: str):
    fake = _SlowQuestsGame(branch="A")
    async with _quests_env(fake) as (link, store, dialogue, chronicle, board, journal):
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        seq_with_q = store.head("A")
        conv = dialogue.open(XARDAS, "Ксардас")
        snap = link.snapshots[XARDAS]

        # Invalidated during dialogue.give().
        fake.hold_msg = "action"
        fake.release_held = asyncio.get_running_loop().create_future()
        outcome = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), snap)
        assert outcome is not None and outcome.status == "accepted" and q.paid is True
        await fake.held_seen.wait()

        story_before = len(fake.story)
        if transition == "loading_world_loaded":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        else:
            await _switch_branch(fake, chronicle, board, branch="B", parent="A", parent_seq=seq_with_q)

        fake.release_held.set_result(None)
        await _until(lambda: not conv.actions)

        if transition == "loading_world_loaded":
            # giveItem already executed on the same save branch: preserve confirmed payment.
            assert q.paid is True
            assert board.quests[q.id].paid is True
            assert q.lie is True
            assert len(chronicle.facts("paid")) == 1
            assert len(chronicle.facts("claim")) == 1
            assert len(chronicle.facts("belief")) == 1
            assert len(chronicle.facts("lie")) == 1
            assert len(journal) == 1 and journal[0]["kind"] == "lie"
            assert board.tools(XARDAS) == []
            assert any(
                m["type"] == "story_watch" and m["npcs"] == [XARDAS]
                for m in fake.story[story_before:]
            )
        else:
            assert q.paid is False
            assert board.quests[q.id].paid is False
            assert chronicle.facts("paid") == []
            assert chronicle.facts("claim") == []
            assert chronicle.facts("belief") == []
            assert chronicle.facts("lie") == []
            assert journal == []
            assert conv.memory.entries == []
            assert [json.loads(f)["fact"] for f in store.facts("A")] == ["spawned", "quest"]
            assert [t.name for t in board.tools(XARDAS)] == ["pay_reward"]


@pytest.mark.parametrize("transition", ["loading_world_loaded", "session_switch"])
async def test_pay_aborts_before_give_and_rejects_while_loading(transition: str):
    fake = _SlowQuestsGame(branch="A")
    async with _quests_env(fake) as (link, store, dialogue, chronicle, board, journal):
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        conv = dialogue.open(XARDAS, "Ксардас")
        snap = link.snapshots[XARDAS]

        await fake.send(type="loading")
        await _until(lambda: board._loading)
        assert board.tools(XARDAS) == []
        rejected = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), snap)
        assert rejected is not None and rejected.status == "rejected"
        assert board.quests[q.id].paid is False

        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        stale_token = board._token()
        if transition == "loading_world_loaded":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
            await _until(lambda: not board._loading and link.world == "NEWWORLD.ZEN")
        else:
            await _switch_branch(fake, chronicle, board, branch="B", parent="A", parent_seq=store.head("A"))

        active_q = board.quests[q.id]
        actions_before = sum(1 for m in fake.received if m["type"] == "action")
        active_q.paid = True
        give_call = ToolCall("give_item", {"item": active_q.reward_item, "count": 2}, "c2")
        note, ok = await board._pay(active_q, conv, give_call, snap, token=stale_token)
        assert (note, ok) == ("", False)
        assert active_q.paid is False
        assert sum(1 for m in fake.received if m["type"] == "action") == actions_before
        assert chronicle.facts("paid") == []
        assert chronicle.facts("claim") == []
        assert chronicle.facts("belief") == []
        assert chronicle.facts("lie") == []
        assert journal == []


async def test_pay_rolls_back_on_cancellation_and_failed_give():
    fake = _SlowQuestsGame(branch="A")
    async with _quests_env(fake) as (link, _, dialogue, chronicle, board, journal):
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        conv = dialogue.open(XARDAS, "Ксардас")
        snap = link.snapshots[XARDAS]

        # 1) CancelledError while dialogue.give() is in flight rolls back q.paid.
        fake.hold_msg = "action"
        fake.release_held = asyncio.get_running_loop().create_future()
        outcome = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), snap)
        assert outcome is not None and outcome.status == "accepted" and q.paid is True
        await fake.held_seen.wait()
        for task in tuple(conv.actions):
            task.cancel()
        await asyncio.gather(*tuple(conv.actions), return_exceptions=True)
        fake.release_held.set_result(None)
        assert q.paid is False
        assert chronicle.facts("paid") == []
        assert journal == []

        # 2) Failed dialogue.give() (NPC detached -> ok=False) rolls back q.paid.
        await link.detach(XARDAS)
        outcome = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c2"), snap)
        assert outcome is not None and outcome.status == "accepted"
        await _until(lambda: not conv.actions)
        assert q.paid is False
        assert chronicle.facts("paid") == []
        assert journal == []


@pytest.mark.parametrize(
    "transition",
    ["loading_world_loaded", "direct_world_loaded", "hello", "session_switch", "disconnect"],
)
async def test_found_out_aborts_and_rolls_back_during_day_lookup(transition: str):
    fake = _SlowQuestsGame(branch="A")
    async with _quests_env(fake) as (link, store, dialogue, chronicle, board, journal):
        q, conv, _ = await _give_and_pay_lie(link, dialogue, board)
        seq_paid = store.head("A")

        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(board.found_out(q, "saw them alive, 8 m away"))
        await fake.held_seen.wait()

        if transition == "loading_world_loaded":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        elif transition == "direct_world_loaded":
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: link.world == "OLDWORLD.ZEN")
        elif transition == "hello":
            before_world = board._world
            await fake.send(type="hello", protocol=fake.protocol, client="fake", codepage="utf-8")
            await _until(lambda: board._world > before_world)
        elif transition == "session_switch":
            await _switch_branch(fake, chronicle, board, branch="B", parent="A", parent_seq=seq_paid)
        else:
            assert fake.ws is not None
            await fake.ws.close()
            await _until(lambda: link.closed.is_set())

        if not fake.release_held.done():
            fake.release_held.set_result(None)
        await task

        assert q.found_out is False
        assert chronicle.facts("found_out") == []
        assert chronicle.facts("rumor") == []
        assert not any(e["kind"] == "lie_found_out" for e in journal)
        assert conv.intent.attitude != "hostile"
        assert fake.story_effect_calls == 0
        assert fake.story_nearby_calls == 0
        if transition == "session_switch":
            assert board.quests["Q1"].found_out is False
            assert [f for f in store.facts("A") if json.loads(f)["fact"] == "found_out"] == []


async def test_found_out_rollback_allows_rewatch_on_world_loaded_and_redetection_in_run(monkeypatch):
    monkeypatch.setattr("gothic_ai.quests.CHECK_EVERY_S", 0.02)
    fake = _SlowQuestsGame(branch="A")
    fake.people_near = [{"npc": "PC_THIEF", "name": "Диего", "distance": 500, "guild": 0}]
    async with _quests_env(fake) as (link, _, dialogue, chronicle, board, _):
        q, _, _ = await _give_and_pay_lie(link, dialogue, board)
        near = [{"npc": XARDAS, "distance": 800, "seen": 800}]
        await fake.send(
            type="story_world",
            tags=[{"tag": q.tag, "alive": 1, "dead": 0, "near": near}],
        )
        await _until(lambda: chronicle.seen(q.tag, XARDAS) == 800)

        # 1) Aborting during Loading rolls back q.found_out so WorldLoaded re-watches XARDAS.
        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(board.found_out(q, "saw them alive, 8 m away"))
        await fake.held_seen.wait()

        await fake.send(type="loading")
        await _until(lambda: board._loading)
        fake.release_held.set_result(None)
        await task
        assert q.found_out is False

        story_before = len(fake.story)
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        await _until(
            lambda: any(
                m["type"] == "story_watch" and m["npcs"] == [XARDAS] for m in fake.story[story_before:]
            )
        )

        # 2) Same-branch Loading -> WorldLoaded mid-_day in run() rolls back and re-detects on next tick.
        fake.held_seen.clear()
        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        run_task = asyncio.create_task(board.run())
        try:
            await fake.held_seen.wait()
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="NEWWORLD.ZEN")
            await _until(
                lambda: not board._loading and link.world == "NEWWORLD.ZEN" and not board._background
            )
            watch_after_world_loaded = len(fake.story)
            fake.release_held.set_result(None)

            await _until(lambda: len(chronicle.facts("rumor")) == 1, timeout=3.0)
            assert any(
                m["type"] == "story_watch" and m["npcs"] == [XARDAS]
                for m in fake.story[watch_after_world_loaded:]
            )
            assert q.found_out is True
            assert len(chronicle.facts("found_out")) == 1
        finally:
            run_task.cancel()
            await asyncio.gather(run_task, return_exceptions=True)


@pytest.mark.parametrize("stage", ["story_effect", "story_nearby"])
@pytest.mark.parametrize("transition", ["loading_world_loaded", "session_switch", "disconnect"])
async def test_found_out_post_record_invalidation_keeps_found_out_and_suppresses_rumors(
    stage: str, transition: str
):
    fake = _SlowQuestsGame(branch="A")
    fake.people_near = [{"npc": "PC_THIEF", "name": "Диего", "distance": 500, "guild": 0}]
    async with _quests_env(fake) as (link, store, dialogue, chronicle, board, _):
        q, _, _ = await _give_and_pay_lie(link, dialogue, board)
        seq_paid = store.head("A")

        fake.hold_msg = stage
        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(board.found_out(q, "saw them alive, 8 m away"))
        await fake.held_seen.wait()

        if transition == "loading_world_loaded":
            await fake.send(type="loading")
            await _until(lambda: board._loading)
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not board._loading and link.world == "OLDWORLD.ZEN")
        elif transition == "session_switch":
            await _switch_branch(fake, chronicle, board, branch="B", parent="A", parent_seq=seq_paid)
        else:
            assert fake.ws is not None
            await fake.ws.close()
            await _until(lambda: link.closed.is_set())

        if not fake.release_held.done():
            fake.release_held.set_result(None)
        await task

        assert q.found_out is True
        assert chronicle.facts("rumor") == []
        assert "PC_THIEF" not in dialogue.conversations
        if stage == "story_effect":
            assert fake.story_nearby_calls == 0
        if transition == "session_switch":
            a_facts = [json.loads(f)["fact"] for f in store.facts("A")]
            assert "found_out" in a_facts and "rumor" not in a_facts
            assert chronicle.facts("found_out") == []
            assert board.quests["Q1"].found_out is False
        else:
            assert len(chronicle.facts("found_out")) == 1


async def test_found_out_cancellation_during_day_rolls_back_flag():
    fake = _SlowQuestsGame(hold_msg="story_state", branch="A")
    async with _quests_env(fake) as (link, _, dialogue, chronicle, board, _):
        q, _, _ = await _give_and_pay_lie(link, dialogue, board)
        fake.release_held = asyncio.get_running_loop().create_future()
        task = asyncio.create_task(board.found_out(q, "saw them alive, 8 m away"))
        await fake.held_seen.wait()

        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert q.found_out is False
        assert chronicle.facts("found_out") == []


async def test_run_exits_on_close_and_disconnect_and_skips_ticks_while_loading(monkeypatch):
    monkeypatch.setattr("gothic_ai.quests.CHECK_EVERY_S", 0.02)

    # 1) Skips ticks while _loading, detects on WorldLoaded, exits cleanly on board.close().
    fake = FakeGame(branch="A")
    async with _quests_env(fake) as (link, _, dialogue, chronicle, board, _):
        q, _, _ = await _give_and_pay_lie(link, dialogue, board)
        near = [{"npc": XARDAS, "distance": 800, "seen": 800}]
        await fake.send(
            type="story_world",
            tags=[{"tag": q.tag, "alive": 1, "dead": 0, "near": near}],
        )
        await _until(lambda: chronicle.seen(q.tag, XARDAS) == 800)

        await fake.send(type="loading")
        await _until(lambda: board._loading)
        run_task = asyncio.create_task(board.run())
        try:
            await asyncio.sleep(0.08)
            assert chronicle.facts("found_out") == [] and q.found_out is False

            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: chronicle.facts("found_out") != [])
            assert q.found_out is True

            await board.close()
            await asyncio.wait_for(run_task, timeout=1.0)
        finally:
            if not run_task.done():
                run_task.cancel()
                await asyncio.gather(run_task, return_exceptions=True)

    # 2) Exits cleanly when link.closed is set.
    fake2 = FakeGame(branch="A")
    async with _quests_env(fake2) as (link, _, _, _, board, _):
        run_task = asyncio.create_task(board.run())
        try:
            assert fake2.ws is not None
            await fake2.ws.close()
            await _until(lambda: link.closed.is_set())
            await asyncio.wait_for(run_task, timeout=1.0)
        finally:
            if not run_task.done():
                run_task.cancel()
                await asyncio.gather(run_task, return_exceptions=True)


async def test_close_is_idempotent_cancels_background_and_guards_calls():
    fake = FakeGame(branch="A")
    async with _quests_env(fake) as (link, _, dialogue, _, board, _):
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 2, "ITPO_HEALTH_01", "Эликсир", 2)
        conv = dialogue.open(XARDAS, "Ксардас")
        snap = link.snapshots[XARDAS]
        assert board._on_message in link.listeners
        assert board in dialogue.extensions

        board._spawn(asyncio.sleep(10))
        assert board._background

        await board.close()
        assert board._closed is True
        assert board._background == set()
        assert board._on_message not in link.listeners
        assert board not in dialogue.extensions

        # Idempotent second close.
        await board.close()

        async def _never_awaited() -> None:
            return None

        with warnings.catch_warnings(record=True) as caught_warnings:
            warnings.simplefilter("always", RuntimeWarning)
            board._on_message(Session(type="session", branch="B", reason="load"))
            board._on_message(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
            await board._watch()
            await board.found_out(q, "saw them alive")
            assert board.tools(XARDAS) == []
            rejected = await board.handle(dialogue, conv, ToolCall("pay_reward", {"quest": q.id}, "c1"), snap)
            assert rejected is not None and rejected.status == "rejected"
            give_call = ToolCall("give_item", {"item": q.reward_item, "count": 2}, "c2")
            assert await board._pay(q, conv, give_call, snap) == ("", False)
            assert q.paid is False
            with pytest.raises(GameError):
                await board.give(
                    XARDAS, "Ксардас", "перебей волков", "WOLF", 1, "ITPO_HEALTH_01", "Эликсир", 1
                )
            board._spawn(_never_awaited())
            gc.collect()

        assert not [w for w in caught_warnings if "was never awaited" in str(w.message)]
        assert board._background == set()


@pytest.mark.parametrize("fn_name", ["unmask", "caught"])
@pytest.mark.parametrize("trigger", ["branch_none", "closed", "guard"])
async def test_unmask_and_caught_reject_invalid_at_entry(fn_name: str, trigger: str):
    link: Any = _MinimalLink(branch=None if trigger == "branch_none" else "A", with_world_gen=True)
    link.world_generation = 1
    link.closed = asyncio.Event()
    if trigger == "closed":
        link.closed.set()
    store = MemoryStore(":memory:")
    dialogue = DialogueManager(link, FakeBackend(delay=0), PersonaProvider(None), memory=store)
    chronicle = Chronicle(link, store)
    journal_entries: list[dict[str, Any]] = []
    journal = Journal(journal_entries.append)
    state_calls = 0

    def _on_state() -> None:
        nonlocal state_calls
        state_calls += 1

    link.on_story_state = _on_state
    lie = Lie("Q1", XARDAS, "Ксардас", "перебей волков", "Эликсир ×2")
    guard = (lambda: False) if trigger == "guard" else (lambda: True)
    try:
        if fn_name == "unmask":
            res = await unmask(
                link, dialogue, chronicle, journal, lie, "saw them alive", lambda _n: 300.0, guard=guard
            )
        else:
            res = await caught(link, dialogue, chronicle, journal, lie, "saw them alive", guard=guard)
        assert res is False
        assert state_calls == 0
        assert journal_entries == []
        assert XARDAS not in dialogue.conversations
        assert link.effects == []
        if chronicle.branch is not None:
            assert chronicle.facts() == []
    finally:
        await asyncio.gather(*chronicle._background, *dialogue._background, return_exceptions=True)
        store.close()


@pytest.mark.parametrize("fn_name", ["unmask", "caught"])
@pytest.mark.parametrize("trigger", ["session", "world_generation", "branch", "closed", "guard"])
async def test_unmask_and_caught_abort_after_day_on_invalidation(fn_name: str, trigger: str):
    link: Any = _MinimalLink(branch="A", with_world_gen=True)
    link.world_generation = 1
    link.closed = asyncio.Event()
    store = MemoryStore(":memory:")
    dialogue = DialogueManager(link, FakeBackend(delay=0), PersonaProvider(None), memory=store)
    chronicle = Chronicle(link, store)
    journal_entries: list[dict[str, Any]] = []
    journal = Journal(journal_entries.append)
    guard_ok = True

    def _invalidate() -> None:
        nonlocal guard_ok
        if trigger == "session":
            link.session = Session(type="session", branch="B", reason="load")
        elif trigger == "world_generation":
            assert link.world_generation is not None
            link.world_generation += 1
        elif trigger == "branch":
            chronicle.branch = "B"
        elif trigger == "closed":
            link.closed.set()
        else:
            guard_ok = False

    link.on_story_state = _invalidate
    lie = Lie("Q1", XARDAS, "Ксардас", "перебей волков", "Эликсир ×2")
    try:
        if fn_name == "unmask":
            res = await unmask(
                link,
                dialogue,
                chronicle,
                journal,
                lie,
                "saw them alive",
                lambda _n: 300.0,
                guard=lambda: guard_ok,
            )
        else:
            res = await caught(
                link, dialogue, chronicle, journal, lie, "saw them alive", guard=lambda: guard_ok
            )
        assert res is False
        assert chronicle.facts() == []
        assert store.facts("A") == []
        assert journal_entries == []
        assert XARDAS not in dialogue.conversations
        assert link.effects == []
    finally:
        await asyncio.gather(*chronicle._background, *dialogue._background, return_exceptions=True)
        store.close()


@pytest.mark.parametrize("fn_name", ["unmask", "caught"])
@pytest.mark.parametrize("mode", ["disconnect", "world_generation"])
async def test_unmask_and_caught_post_record_invalidation_suppresses_rumor_and_warning(
    fn_name: str, mode: str, caplog: pytest.LogCaptureFixture
):
    link: Any = _MinimalLink(branch="A", with_world_gen=True)
    link.world_generation = 1
    link.closed = asyncio.Event()
    store = MemoryStore(":memory:")
    dialogue = DialogueManager(link, FakeBackend(delay=0), PersonaProvider(None), memory=store)
    chronicle = Chronicle(link, store)
    journal_entries: list[dict[str, Any]] = []
    journal = Journal(journal_entries.append)
    nearby_calls = 0

    def _on_effect() -> None:
        if mode == "disconnect":
            link.closed.set()
            raise GameDisconnected("gone")
        assert link.world_generation is not None
        link.world_generation += 1

    def _on_nearby() -> None:
        nonlocal nearby_calls
        nearby_calls += 1
        if mode == "disconnect":
            link.closed.set()
            raise GameDisconnected("gone")
        assert link.world_generation is not None
        link.world_generation += 1
        raise GameError("world invalidated")

    if fn_name == "unmask":
        link.on_story_effect = _on_effect
    link.on_story_nearby = _on_nearby

    lie = Lie("Q1", XARDAS, "Ксардас", "перебей волков", "Эликсир ×2")
    try:
        with caplog.at_level(logging.WARNING, logger="gothic_ai.quests"):
            if fn_name == "unmask":
                res = await unmask(
                    link, dialogue, chronicle, journal, lie, "saw them alive", lambda _n: 300.0
                )
            else:
                res = await caught(link, dialogue, chronicle, journal, lie, "saw them alive")
        assert res is True
        expected_fact = "found_out" if fn_name == "unmask" else "caught"
        assert len(chronicle.facts(expected_fact)) == 1
        assert chronicle.facts("rumor") == []
        assert "PC_THIEF" not in dialogue.conversations
        if fn_name == "unmask":
            assert nearby_calls == 0
        else:
            assert nearby_calls == 1
        assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []
    finally:
        await asyncio.gather(*chronicle._background, *dialogue._background, return_exceptions=True)
        store.close()


@pytest.mark.parametrize("with_world_gen", [False, True])
async def test_unmask_caught_and_quest_board_tolerate_minimal_link_doubles(with_world_gen: bool):
    link: Any = _MinimalLink(branch="A", with_world_gen=with_world_gen)
    store = MemoryStore(":memory:")
    dialogue = DialogueManager(link, FakeBackend(delay=0), PersonaProvider(None), memory=store)
    chronicle = Chronicle(link, store)
    journal_entries: list[dict[str, Any]] = []
    journal = Journal(journal_entries.append)
    board = QuestBoard(link, dialogue, chronicle, journal=journal)
    try:
        q = await board.give(XARDAS, "Ксардас", "перебей волков", "WOLF", 1, "ITPO_HEALTH_01", "Эликсир", 1)
        assert q.id == "Q1" and link.watches[-1] == ([XARDAS], "quests")

        # Direct WorldLoaded without Loading on a link missing closed/world_generation is safe.
        for listener in list(link.listeners):
            listener(WorldLoaded(type="world_loaded", world="OLDWORLD.ZEN"))
        await _until(lambda: not board._background)

        lie = Lie("Q1", XARDAS, "Ксардас", "перебей волков", "Эликсир ×1")
        assert (
            await unmask(link, dialogue, chronicle, journal, lie, "saw them alive", lambda _n: 300.0)
            is True
        )
        assert len(chronicle.facts("found_out")) == 1
        assert len(chronicle.facts("rumor")) == 1

        plain_lie = Lie("MIS_TEST", XARDAS, "Ксардас", "сделал дело", "Золото ×10")
        assert await caught(link, dialogue, chronicle, journal, plain_lie, "увидел сам") is True
        assert len(chronicle.facts("caught")) == 1
        assert len(chronicle.facts("rumor")) == 2

        nearby_calls = 0

        def _count_nearby() -> None:
            nonlocal nearby_calls
            nearby_calls += 1

        link.on_story_nearby = _count_nearby
        link.nearby = [{"npc": "OTHER_NPC", "name": "Другой", "distance": 200}]
        crime_lie = Lie("SAID_TEST", XARDAS, "Ксардас", "я не брал", "", said=True, crime="theft")
        assert await caught(link, dialogue, chronicle, journal, crime_lie, "видел кражу") is True
        assert len(chronicle.facts("caught")) == 2
        assert len(chronicle.facts("rumor")) == 2
        assert "OTHER_NPC" not in dialogue.conversations
        assert nearby_calls == 0
    finally:
        await board.close()
        await asyncio.gather(*chronicle._background, *dialogue._background, return_exceptions=True)
        store.close()
