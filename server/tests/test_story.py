import asyncio
import json
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock, call

import pytest

from gothic_ai.game import GameError, GameLink
from gothic_ai.memory import MemoryStore
from gothic_ai.protocol import LineStarted, NpcSpec
from gothic_ai.scenarios import story as story_scenarios
from gothic_ai.story import FREED, NPC, QUEST, StoryPatches, freed
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import _until

HIDE = {"op": "disable", "node": "DIA_LOBART_WORKNOW"}
HIDE_HILDA = {"op": "disable", "node": "DIA_HILDA_HALLO"}


async def test_changes_follow_save_and_load():
    store = MemoryStore(":memory:")
    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        story = StoryPatches(link, store)
        # a session starts with the branch's changes, none yet: whatever the game had is dropped
        await _until(lambda: len(fake.graph) == 1)
        assert fake.graph[0]["replace"] is True and fake.graph[0]["ops"] == []

        await story.apply(HIDE)
        assert fake.graph[-1]["ops"] == [HIDE]
        await _until(lambda: fake.heads[-1:] == [("A", 1)])  # goes into the next save
        await story.apply(HIDE_HILDA)  # made after that save
        assert story.ops() == [HIDE, HIDE_HILDA]

        # the player loads the save made at seq 1: only the first change comes back
        await fake.send(type="session", branch="B", parent="A", parent_seq=1, reason="load")
        await _until(lambda: fake.graph[-1].get("replace") and story.branch == "B")
        assert fake.graph[-1]["ops"] == [HIDE]
        assert story.ops() == [HIDE]


async def test_rejected_changes_are_not_kept():
    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        story = StoryPatches(link, MemoryStore(":memory:"))
        try:
            await story.apply({"op": "disable", "node": "BAD"})
            raise AssertionError("taken")
        except GameError as err:
            assert "no dialog BAD" in str(err)
        assert story.ops() == []


async def test_multiple_records_are_kept_only_after_one_complete_patch():
    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        story = StoryPatches(link, MemoryStore(":memory:"))
        await _until(lambda: len(fake.graph) == 1)
        records = [{"op": QUEST, "quest": {"id": f"DIR_Q{k}"}} for k in (1, 2)]
        await story.make(records, [HIDE, HIDE_HILDA])
        assert len(fake.graph) == 2 and fake.graph[-1]["ops"] == [HIDE, HIDE_HILDA]
        assert story.records(QUEST) == records
        assert story.ops() == [HIDE, HIDE_HILDA]
        # Each description and each operation belongs to the save's log.
        await _until(lambda: fake.heads[-1:] == [("A", 4)])


async def test_refusing_a_multiple_record_patch_restores_the_previous_graph():
    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        story = StoryPatches(link, MemoryStore(":memory:"))
        await _until(lambda: len(fake.graph) == 1)
        await story.apply(HIDE)
        records = [{"op": QUEST, "quest": {"id": f"DIR_Q{k}"}} for k in (1, 2)]
        with pytest.raises(GameError, match="no dialog BAD"):
            await story.make(records, [HIDE_HILDA, {"op": "disable", "node": "BAD"}])
        assert story.records(QUEST) == [] and story.ops() == [HIDE]
        assert fake.graph[-1]["replace"] is True and fake.graph[-1]["ops"] == [HIDE]


async def test_a_chosen_added_dialog_stays_told():
    fake = FakeGame(branch="A")
    async with connected(fake) as link:
        story = StoryPatches(link, MemoryStore(":memory:"))
        await fake.send(type="dialog_chosen", npc="BAU_950_LOBART", node="DIA_LOBART_WORKNOW")
        await fake.send(type="dialog_chosen", npc="BAU_950_LOBART", node="DIR_WOLVES", made=True)
        await _until(lambda: story.ops() == [{"op": "told", "node": "DIR_WOLVES"}])


async def test_the_freed_npcs_dialogs_are_off_on_every_branch_and_never_recorded():
    store = MemoryStore(":memory:")
    fake = FakeGame(branch="A")
    static = freed(lambda node: node != "DIA_ADDON_CAVALORN_LETSKILLBANDITS")  # a game without it
    assert [op["node"] for op in static] == [
        node for node in FREED if node != "DIA_ADDON_CAVALORN_LETSKILLBANDITS"
    ]
    async with connected(fake) as link:
        story = StoryPatches(link, store, static=static)
        await _until(lambda: len(fake.graph) == 1)
        assert fake.graph[0]["ops"] == static
        await story.apply(HIDE)
        await fake.send(type="session", branch="B", parent="A", parent_seq=1, reason="load")
        await _until(lambda: len(fake.graph) == 3)
        assert fake.graph[-1]["replace"] is True and fake.graph[-1]["ops"] == [*static, HIDE]
        assert story.ops() == [HIDE]

async def test_programs_wait_for_the_world_to_resume_after_the_slow_dialog(monkeypatch):
    link = Mock(spec=GameLink)
    link.session = object()
    info, condition = "DIA_TEST_START", "DIA_TEST_OTHER"
    stock = {
        "fn": info,
        "patched": False,
        "returns": False,
        "steps": [{"do": "call", "call": ["fn", "B_GIVEPLAYERXP", ["int", 10]]}],
    }
    link.offered_dialogs.side_effect = [
        [info, condition], [info], [info, condition], [info], [info, "DIR_REFUSE_TEST"],
    ]
    link.story_program.side_effect = [{}, stock, {**stock, "patched": True}, stock, {"patched": True}]
    link.evaluate.side_effect = [
        0, 0, 7, 10, 7, 10, 10, 15, 10, 15, 12, 15, 12, 15, 12, 18,
    ]
    link.dialog_choices.side_effect = [
        [{"id": "DIR_CHOICE_TEST.1", "text": "Золото"}, {"id": "DIR_CHOICE_TEST.2", "text": "Дальше"}],
        [{"text": "Дальше"}],
        [{"text": "Опыт"}],
    ]
    title, exit_topic, stock_exit = "Проверка вариантов", "Завершить проверку диалога", "Конец"
    exit_id = "DIR_PROGRAM_WINDOW_EXIT"
    topics = [title, exit_topic, stock_exit]
    menus = iter([
        (22, []), (20, []), (0, topics),  # the previous line holds up the opening
        (28, []), (24, []), (0, ["Золото", "Дальше"]),  # the new line holds up the choices
        (0, ["Опыт"]), (0, topics),
    ])
    wall = 0.0
    exit_patches = []

    async def menu():
        nonlocal wall
        assert len(exit_patches) == 1
        waited, seen = next(menus)
        wall += waited
        return seen

    link.dialog_menu.side_effect = menu
    link.story_state.side_effect = [
        {"dialog": True, "cutscene": False},
        {"dialog": False, "cutscene": True},
        {"dialog": False, "cutscene": False},
    ]

    async def ping(*, timeout):
        nonlocal wall
        assert link.story_state.await_count == 3
        assert timeout == 110 - wall
        wall += 1  # The next tick at a rate of one frame per second.
        return 1

    evaluations = iter([[2, 3, 2], [3], [1, 0, 12], [3], [1, 0, 1], [0, 3], [1, 0, 12], [1, 3]])

    async def evaluate(_npc, _expressions):
        assert wall == 95
        assert exit_patches[-1] == {"op": "remove_node", "node": exit_id}
        return next(evaluations)

    link.ping.side_effect = ping
    link.story_eval.side_effect = evaluate
    link.routine.return_value = SimpleNamespace(current="ZS_STAND_WP", entries=[])
    link.check_conditions.return_value = {"programs": {"replaced": 1, "failed": 0}}

    async def apply(op):
        steps = op.get("steps") or []
        if steps == [{"do": "call", "call": ["call", "CREATEINVITEMS", ["inst", "OTHER"]]}]:
            raise GameError("CREATEINVITEMS takes 3 arguments")
        if op.get("node") == exit_id:
            assert op["op"] == "remove_node" and link.ping.await_count == 1
            exit_patches.append(op)
        elif op["op"] == "add_node" and op["node"]["id"] == exit_id:
            assert op["node"]["description"] == exit_topic
            assert op["node"]["program"] == [
                {"do": "call", "call": ["call", "AI_STOPPROCESSINFOS", ["inst", "SELF"]]},
            ]
            exit_patches.append(op)

    async def message(_link, kind, *_args, **_kwargs):
        if kind is LineStarted:
            return SimpleNamespace(line="AIB_G1")
        return object()

    async def save(game, slot):
        assert slot == 8
        assert game.pick_in_menu.await_args_list == [
            call(title), call("Дальше"), call("Опыт"), call(exit_topic),
        ]
        assert game.story_state.await_count == 3

    saver = AsyncMock(side_effect=save)
    monkeypatch.setattr(story_scenarios, "time", SimpleNamespace(monotonic=lambda: wall))
    monkeypatch.setattr(story_scenarios, "wait_message", message)
    monkeypatch.setattr(story_scenarios, "_save_or_fail", saver)
    results = await story_scenarios.graph_programs(link, SimpleNamespace(apply=apply))
    link.ping.assert_awaited_once_with(timeout=16)
    saver.assert_awaited_once_with(link, 8)
    link.debug.assert_any_await("load", 8)
    for name in ("window", "after_load", "attitude", "npc_state_conditions", "npc_conditions", "refuse_talk"):
        assert results[name].startswith("done"), results


class _DelayedPatchGame(FakeGame):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.hold_patch = False
        self.hold_npc = False
        self.patch_started = asyncio.Event()
        self.npc_started = asyncio.Event()
        self.release_patch: asyncio.Future[None] | None = None
        self.release_npc: asyncio.Future[None] | None = None

    async def handle(self, msg: dict[str, Any]) -> None:
        if msg["type"] == "graph_patch" and self.hold_patch and not msg.get("replace"):
            self.hold_patch = False
            self.patch_started.set()
            release = self.release_patch
            assert release is not None

            async def finish_patch() -> None:
                await release
                await FakeGame.handle(self, msg)

            self._spawn(finish_patch())
            return
        if msg["type"] == "story_npc" and self.hold_npc:
            self.hold_npc = False
            self.npc_started.set()
            release = self.release_npc
            assert release is not None

            async def finish_npc() -> None:
                await release
                await FakeGame.handle(self, msg)

            self._spawn(finish_npc())
            return
        await super().handle(msg)


@pytest.mark.parametrize("method", ["apply", "make", "introduce"])
@pytest.mark.parametrize("reset", ["loading", "session", "loading_and_session"])
async def test_story_patches_abort_on_loading_or_session_mid_call(method: str, reset: str):
    store = MemoryStore(":memory:")
    fake = _DelayedPatchGame(branch="A")
    spec = NpcSpec(npc="DIR_NPC_1", like="BAU_950_LOBART", at="NW_XARDAS_TOWER_IN1_31", name="Путник")
    quest_record = {"op": QUEST, "quest": {"id": "DIR_Q1"}}
    try:
        async with connected(fake) as link:
            story = StoryPatches(link, store)
            await _until(lambda: len(fake.graph) == 1 and story.branch == "A")

            if method == "introduce":
                fake.hold_npc = True
                fake.release_npc = asyncio.get_running_loop().create_future()
                task = asyncio.create_task(story.introduce(spec))
                await fake.npc_started.wait()
            else:
                fake.hold_patch = True
                fake.release_patch = asyncio.get_running_loop().create_future()
                coro = story.apply(HIDE) if method == "apply" else story.make(quest_record, [HIDE])
                task = asyncio.create_task(coro)
                await fake.patch_started.wait()

            graph_before = len(fake.graph)
            if reset == "loading":
                await fake.send(type="loading")
                await _until(lambda: story._loading)
                await fake.send(type="dialog_chosen", npc="BAU_950_LOBART", node="DIR_WOLVES", made=True)
                with pytest.raises(GameError, match="world is loading"):
                    if method == "introduce":
                        await story.introduce(spec)
                    elif method == "apply":
                        await story.apply(HIDE_HILDA)
                    else:
                        await story.make(quest_record, [HIDE_HILDA])
            else:
                if reset == "loading_and_session":
                    await fake.send(type="loading")
                await fake.send(type="session", branch="B", parent="A", parent_seq=0, reason="load")
                await _until(lambda: story.branch == "B" and len(fake.graph) > graph_before)

            release = fake.release_npc if method == "introduce" else fake.release_patch
            assert release is not None
            release.set_result(None)
            with pytest.raises(GameError, match="session or world changed during patch"):
                await task

            assert store.patches("A") == []
            assert story.ops() == []
            assert story.records(QUEST) == []
            assert story.records(NPC) == []
            if reset != "loading":
                replays = [m for m in fake.graph if m.get("replace")]
                assert len(replays) == 2 and replays[-1]["ops"] == []
                assert store.patches("B") == []
    finally:
        store.close()


async def test_make_failure_does_not_replay_onto_new_branch():
    store = MemoryStore(":memory:")
    fake = _DelayedPatchGame(branch="A")
    try:
        async with connected(fake) as link:
            story = StoryPatches(link, store)
            await _until(lambda: len(fake.graph) == 1 and story.branch == "A")
            await story.apply(HIDE)
            await _until(lambda: fake.heads[-1:] == [("A", 1)])

            fake.hold_patch = True
            fake.release_patch = asyncio.get_running_loop().create_future()
            task = asyncio.create_task(
                story.make(
                    {"op": QUEST, "quest": {"id": "DIR_Q1"}},
                    [HIDE_HILDA, {"op": "disable", "node": "BAD"}],
                )
            )
            await fake.patch_started.wait()

            graph_before_b = len(fake.graph)
            await fake.send(type="loading")
            await fake.send(type="session", branch="B", parent="A", parent_seq=0, reason="load")
            await _until(lambda: story.branch == "B" and len(fake.graph) > graph_before_b)
            graph_after_b = len(fake.graph)

            fake.release_patch.set_result(None)
            with pytest.raises(GameError, match="no dialog BAD"):
                await task
            await asyncio.gather(*tuple(story._background), return_exceptions=True)

            replays = [m for m in fake.graph if m.get("replace")]
            assert len(replays) == 2 and replays[-1]["ops"] == []
            assert len(fake.graph) == graph_after_b + 1
            assert story.ops() == []
            assert store.patches("A") == [json.dumps(HIDE)]
            assert store.patches("B") == []
    finally:
        store.close()


@pytest.mark.parametrize("reset", ["loading", "session"])
async def test_replay_aborts_when_loading_or_session_arrives_mid_replay(reset: str):
    store = MemoryStore(":memory:")
    fake = _DelayedPatchGame(branch="A")
    spec = NpcSpec(npc="DIR_NPC_1", like="BAU_950_LOBART", at="NW_XARDAS_TOWER_IN1_31", name="Путник")
    try:
        async with connected(fake) as link:
            story = StoryPatches(link, store)
            await _until(lambda: len(fake.graph) == 1 and story.branch == "A")
            await story.introduce(spec)
            await story.apply(HIDE)
            await _until(lambda: fake.heads[-1:] == [("A", 2)])
            seq_a = store.head("A")

            fake.hold_npc = True
            fake.release_npc = asyncio.get_running_loop().create_future()
            await fake.send(type="session", branch="B", parent="A", parent_seq=seq_a, reason="load")
            await fake.npc_started.wait()

            graph_before = len(fake.graph)
            if reset == "loading":
                await fake.send(type="loading")
                await _until(lambda: story._loading)
                fake.release_npc.set_result(None)
                await asyncio.gather(*tuple(story._background), return_exceptions=True)
                assert len(fake.graph) == graph_before
            else:
                await fake.send(type="session", branch="C", parent="A", parent_seq=0, reason="load")
                await _until(lambda: story.branch == "C" and len(fake.graph) > graph_before)
                graph_after_c = len(fake.graph)
                assert fake.graph[-1]["replace"] is True and fake.graph[-1]["ops"] == []
                fake.release_npc.set_result(None)
                await asyncio.gather(*tuple(story._background), return_exceptions=True)
                assert len(fake.graph) == graph_after_c
    finally:
        store.close()


@pytest.mark.parametrize("method", ["apply", "make"])
async def test_world_loaded_without_session_clears_loading_and_keeps_prior_aborted(method: str):
    store = MemoryStore(":memory:")
    fake = _DelayedPatchGame(branch="A")
    quest_record = {"op": QUEST, "quest": {"id": "DIR_Q1"}}
    try:
        async with connected(fake) as link:
            story = StoryPatches(link, store)
            await _until(lambda: len(fake.graph) == 1 and story.branch == "A")

            fake.hold_patch = True
            fake.release_patch = asyncio.get_running_loop().create_future()
            coro = story.apply(HIDE) if method == "apply" else story.make(quest_record, [HIDE])
            task = asyncio.create_task(coro)
            await fake.patch_started.wait()

            await fake.send(type="loading")
            await _until(lambda: story._loading)
            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: not story._loading and link.world == "OLDWORLD.ZEN")

            fake.release_patch.set_result(None)
            with pytest.raises(GameError, match="session or world changed during patch"):
                await task

            assert store.patches("A") == []
            assert story.ops() == []
            assert story.records(QUEST) == []

            await story.apply(HIDE)
            await story.make({"op": QUEST, "quest": {"id": "DIR_Q2"}}, [HIDE_HILDA])
            await fake.send(type="dialog_chosen", npc="BAU_950_LOBART", node="DIR_WOLVES", made=True)
            await _until(
                lambda: story.ops() == [HIDE, HIDE_HILDA, {"op": "told", "node": "DIR_WOLVES"}]
            )
            assert story.branch == "A" and len(story.records(QUEST)) == 1
    finally:
        store.close()


@pytest.mark.parametrize("method", ["apply", "make"])
async def test_world_loaded_after_session_does_not_abort_in_flight_patch(method: str):
    store = MemoryStore(":memory:")
    fake = _DelayedPatchGame(branch="A")
    quest_record = {"op": QUEST, "quest": {"id": "DIR_Q1"}}
    try:
        async with connected(fake) as link:
            story = StoryPatches(link, store)
            await _until(lambda: len(fake.graph) == 1 and story.branch == "A")

            await fake.send(type="loading")
            await fake.send(type="session", branch="B", parent="A", parent_seq=0, reason="load")
            await _until(lambda: story.branch == "B" and not story._loading)

            fake.hold_patch = True
            fake.release_patch = asyncio.get_running_loop().create_future()
            coro = story.apply(HIDE) if method == "apply" else story.make(quest_record, [HIDE])
            task = asyncio.create_task(coro)
            await fake.patch_started.wait()

            await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
            await _until(lambda: link.world == "OLDWORLD.ZEN")

            fake.release_patch.set_result(None)
            await task

            assert story.ops() == [HIDE]
            assert len(story.records(QUEST)) == (1 if method == "make" else 0)
    finally:
        store.close()
