import asyncio
import copy
import gc
import json
import warnings
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pytest

from gothic_ai.chronicle import Chronicle
from gothic_ai.consequences import LieConsequences, rewrite, strip_reward
from gothic_ai.director import Director, Pacing
from gothic_ai.game import GameDisconnected
from gothic_ai.gamedata.storygraph import StoryGraph, load
from gothic_ai.journal import Journal
from gothic_ai.llm.fake import FakeBackend
from gothic_ai.memory import MemoryStore
from gothic_ai.protocol import DialogChosen
from gothic_ai.story import StoryPatches
from tests.fake_game import FakeGame, connected
from tests.test_dialogue import _until
from tests.test_director import GRAPH, HILDA, LOBART, NAMES, QUEST, SYMBOLS, _node

CLOTHES, PRICE = "DIA_LOBART_BUYCLOTHES", "WERT_LOBARTSRUESTUNG"
ENDING, GOLD_CHOICE = "DIA_LOBART_RUEBENRUNNING", "DIA_LOBART_RUEBENRUNNING_GOLD"
DONE = ["==", ["var", QUEST], ["int", 2, "LOG_SUCCESS"]]


def _out(line: str, speaker: str = "SELF") -> dict[str, Any]:
    other = "OTHER" if speaker == "SELF" else "SELF"
    return {"do": "call", "call": ["call", "AI_OUTPUT", ["inst", speaker], ["inst", other], ["str", line]]}


def _gold(n: int, src: str = "SELF", dst: str = "OTHER") -> dict[str, Any]:
    give = ["fn", "B_GIVEINVITEMS", ["inst", src], ["inst", dst], ["sym", "ITMI_GOLD"], ["int", n]]
    return {"do": "call", "call": give}


# Lobart's work clothes as the scripts price them, cut down: 80, 10 off for the turnips
CLOTHES_INFO = [
    {"do": "set", "target": ["var", PRICE], "value": ["int", 80]},
    {
        "do": "if",
        "cond": DONE,
        "then": [
            _out("DIA_Lobart_BuyClothes_05_02"),
            {"do": "set", "target": ["var", PRICE], "value": ["-", ["var", PRICE], ["int", 10]]},
        ],
    },
    {"do": "return"},
]
GOLD_INFO = [_out("DIA_Lobart_RuebenRunning_Gold_05_01"), _gold(5), {"do": "return"}]
XP = {"do": "call", "call": ["fn", "B_GIVEPLAYERXP", ["int", 50, "XP_LOBARTHOLRUEBEN"]]}
PAYING = {
    "do": "call",
    "call": [
        "call",
        "INFO_ADDCHOICE",
        ["sym", "DIA_LOBART_RUEBENRUNNING"],
        ["str", "Дай мне 5 золотых!"],
        ["sym", GOLD_CHOICE],
    ],
}
ENDING_INFO = [
    {"do": "set", "target": ["var", QUEST], "value": ["int", 2, "LOG_SUCCESS"]},
    {"do": "if", "cond": ["==", ["field", ["inst", "HERO"], "GUILD"], ["int", 0]], "then": [XP]},
    _out("DIA_Lobart_RuebenRunning_05_04"),
    PAYING,
    {"do": "return"},
]


def test_the_quest_reads_as_running_and_the_pay_is_halved():
    made = rewrite(CLOTHES_INFO, {QUEST}, halve=False)
    assert made is not None
    steps, why = made
    assert why == ["quest"]
    assert steps[1]["cond"] == ["==", ["int", 1, "LOG_RUNNING"], ["int", 2, "LOG_SUCCESS"]]
    assert steps[0] == CLOTHES_INFO[0] and steps[1]["then"] == CLOTHES_INFO[1]["then"]  # only what it reads
    assert CLOTHES_INFO[1]["cond"] == DONE  # the scripts' program is left as it was

    assert rewrite(GOLD_INFO, {QUEST}, halve=False) is None  # nothing of the quest, no halving: no change
    steps, why = rewrite(GOLD_INFO, {QUEST}, halve=True) or ([], [])
    assert why == ["pay"] and steps[1] == _gold(2)
    assert rewrite([_gold(1)], set(), halve=True) == ([_gold(1)], ["pay"])  # at least one
    # the hero paying the npc is not its pay; a store into the quest is not a read of it
    assert rewrite([_gold(80, "OTHER", "SELF")], set(), halve=True) is None
    assert rewrite(ENDING_INFO, {QUEST}, halve=True) is None
    # choices of its own pay less too
    choice = {"do": "choice", "text": "Плата", "steps": [_gold(20)]}
    steps, why = rewrite([choice], set(), halve=True) or ([], [])
    assert steps[0]["steps"] == [_gold(10)]


def test_a_second_chance_pays_nothing_again():
    steps = strip_reward(ENDING_INFO, {GOLD_CHOICE})
    assert steps is not None
    # the quest ends and the lines are said as the scripts have it; no experience, no choice that pays
    assert steps == [ENDING_INFO[0], {**ENDING_INFO[1], "then": []}, ENDING_INFO[2], ENDING_INFO[4]]
    assert strip_reward([_gold(5), _gold(80, "OTHER", "SELF")], set()) == [_gold(80, "OTHER", "SELF")]
    assert strip_reward(GOLD_INFO[:1], set()) is None  # nothing paid: the scripts' own


@pytest.fixture
def graph(tmp_path: Path) -> StoryGraph:
    """Lobart's turnips and his work clothes."""
    g = copy.deepcopy(GRAPH)
    g["nodes"].append(
        _node(CLOTHES, LOBART, [], description="Сколько стоит эта рабочая одежда?", permanent=True)
    )
    path = tmp_path / "story.json"
    path.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    return load(path)


def _ops(fake: FakeGame) -> list[dict[str, Any]]:
    return [op for m in fake.graph for op in m["ops"] if op.get("op") == "program"]


async def test_a_lie_found_out_changes_the_dialogs_of_the_one_lied_to(graph):
    fake = FakeGame(branch="A")
    fake.vars = {QUEST: 2, "KAPITEL": 1}  # the lie: the scripts have the quest done
    fake.npc_states = {n: {"state": "alive", "name": name} for n, name in NAMES.items()}
    fake.symbols = {**SYMBOLS, PRICE: "var", "AI_OUTPUT": "func", "B_GIVEINVITEMS": "func"}
    fake.programs = {
        (CLOTHES, "information"): CLOTHES_INFO,
        (CLOTHES, "condition"): [{"do": "return", "value": ["int", 1]}],
        (GOLD_CHOICE, "information"): GOLD_INFO,
        (ENDING, "information"): ENDING_INFO,  # the quest's own: as the lie left it
        ("DIA_HILDA_HALLO", "condition"): [{"do": "return", "value": ["!=", ["var", QUEST], ["int", 2]]}],
    }
    store = MemoryStore(":memory:")
    async with connected(fake) as link:
        patches = StoryPatches(link, store)
        chronicle = Chronicle(link, store)
        llm = FakeBackend("", delay=0)
        director = Director(link, graph, patches, chronicle, llm, pacing=Pacing(cooldown_s=0), settle_s=0)
        lies = LieConsequences(link, graph, patches, chronicle, director)
        await _until(lambda: patches.branch is not None and chronicle.branch is not None)

        found = {
            "fact": "found_out",
            "quest": QUEST,
            "npc": LOBART,
            "name": "Лобарт",
            "title": "Убрать поле репы",
        }
        chronicle.record({**found, "how": "наутро не досчитался репы", "day": 2})
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        ops = {(op["node"], op["part"]): op["steps"] for op in _ops(fake)}
        # the clothes cost what they cost without the turnips, his gold for the turnips is halved
        assert set(ops) == {(CLOTHES, "information"), (GOLD_CHOICE, "information")}
        assert ops[(CLOTHES, "information")][1]["cond"][1] == ["int", 1, "LOG_RUNNING"]
        assert ops[(GOLD_CHOICE, "information")][1] == _gold(2)
        fact = chronicle.facts("lie_consequences")[-1]
        assert (fact["npc"], fact["quests"], fact["halved"]) == (LOBART, [QUEST], True)
        assert HILDA not in {graph.nodes[n].npc for n, _ in ops}  # only the one lied to

        # the hero makes amends: Lobart pays as before, and the turnips are his job again, for real; the
        # ending pays nothing a second time
        before = len(_ops(fake))
        chronicle.record(
            {"fact": "amends", "npc": LOBART, "to": LOBART, "about": LOBART, "quest": QUEST, "gold": 5}
        )
        await _until(lambda: len(_ops(fake)) >= before + 2)
        assert {(op["node"], op["steps"] is None) for op in _ops(fake)[before:]} == {
            (GOLD_CHOICE, True),
            (ENDING, False),
        }
        ending = next(op["steps"] for op in _ops(fake)[before:] if op["node"] == ENDING)
        assert "B_GIVEPLAYERXP" not in str(ending) and PAYING not in ending and ending[0] == ENDING_INFO[0]
        reopen = next(m for m in fake.story if m.get("type") == "story_effect")
        assert reopen["npc"] == LOBART and reopen["effects"][0] == {"do": "set", "var": QUEST, "value": 1}
        assert (
            reopen["effects"][1]["topic"] == "Убрать поле репы"
            and reopen["effects"][1]["status"] == "LOG_RUNNING"
        )
        lie = lies.lies(LOBART)
        assert (lie.unbelieved, lie.halve, lie.second_chance) == ({QUEST}, False, {QUEST})
        # the branch has them: once more, nothing to change
        assert await lies.update(LOBART) == []

        # he brings the turnips for real: the lie is made good, Lobart's dialogs are the scripts' own again
        fake.vars[QUEST] = 2
        before = len(_ops(fake))
        await fake.send(type="dialog_chosen", npc=LOBART, node=ENDING, made=False)
        await _until(lambda: chronicle.facts("lie_made_good") != [])
        await _until(lambda: len(_ops(fake)) >= before + 2)
        assert {(op["node"], op["steps"]) for op in _ops(fake)[before:]} == {(CLOTHES, None), (ENDING, None)}
        assert lies.lies(LOBART).unbelieved == set()


FOUND_OUT = {
    "fact": "found_out",
    "quest": QUEST,
    "npc": LOBART,
    "name": "Лобарт",
    "title": "Убрать поле репы",
    "how": "наутро не досчитался репы",
    "day": 2,
}
AMENDS = {"fact": "amends", "npc": LOBART, "to": LOBART, "about": LOBART, "quest": QUEST, "gold": 5}


class _FakeDialogue:
    def __init__(self) -> None:
        self.remembered: list[tuple[str, str, str]] = []

    def remember(self, npc: str, name: str, text: str) -> None:
        self.remembered.append((npc, name, text))


class _SlowConsequencesGame(FakeGame):
    def __init__(self, *, hold_msg: str | None = None, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.hold_msg = hold_msg
        self.held_seen = asyncio.Event()
        self.release_held: asyncio.Future[None] | None = None
        self.story_effect_calls = 0
        self.story_state_calls = 0
        self.story_state_errors = 0

    async def handle(self, msg: dict[str, Any]) -> None:
        msg_type = msg["type"]
        if msg_type == "story_effect":
            self.story_effect_calls += 1
        elif msg_type == "story_state":
            self.story_state_calls += 1

        if self.hold_msg == msg_type and (msg_type != "graph_patch" or not msg.get("replace")):
            self.hold_msg = None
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

        if msg_type == "story_state" and self.story_state_errors > 0:
            self.story_state_errors -= 1
            await self.send(type="result", req=msg["req"], ok=False, error="busy")
            return

        await super().handle(msg)


def _setup_fake(fake: FakeGame) -> None:
    fake.vars = {QUEST: 2, "KAPITEL": 1}
    fake.npc_states = {n: {"state": "alive", "name": name} for n, name in NAMES.items()}
    fake.symbols = {**SYMBOLS, PRICE: "var", "AI_OUTPUT": "func", "B_GIVEINVITEMS": "func"}
    fake.programs = {
        (CLOTHES, "information"): CLOTHES_INFO,
        (CLOTHES, "condition"): [{"do": "return", "value": ["int", 1]}],
        (GOLD_CHOICE, "information"): GOLD_INFO,
        (ENDING, "information"): ENDING_INFO,
        ("DIA_HILDA_HALLO", "condition"): [{"do": "return", "value": ["!=", ["var", QUEST], ["int", 2]]}],
    }


@asynccontextmanager
async def _consequences_env(
    fake: FakeGame,
    graph: StoryGraph,
    *,
    store: MemoryStore | None = None,
):
    _setup_fake(fake)
    mem = MemoryStore(":memory:") if store is None else store
    dialogue = _FakeDialogue()
    journal_entries: list[dict[str, Any]] = []
    async with connected(fake) as link:
        patches = StoryPatches(link, mem)
        chronicle = Chronicle(link, mem)
        director = Director(
            link,
            graph,
            patches,
            chronicle,
            FakeBackend("", delay=0),
            pacing=Pacing(cooldown_s=0),
            settle_s=0,
        )
        lies = LieConsequences(
            link,
            graph,
            patches,
            chronicle,
            director,
            dialogue=dialogue,
            journal=Journal(journal_entries.append),
        )
        if fake.branch is not None:
            await _until(lambda: patches.branch == fake.branch and chronicle.branch == fake.branch)
        try:
            yield link, mem, patches, chronicle, lies, dialogue, journal_entries
        finally:
            rel = getattr(fake, "release_held", None)
            if rel is not None and not rel.done():
                rel.set_result(None)
            await lies.close()
            mem.close()


async def _switch_branch(
    fake: FakeGame,
    patches: StoryPatches,
    chronicle: Chronicle,
    lies: LieConsequences,
    *,
    branch: str,
    parent: str,
    parent_seq: int,
) -> int:
    prev_graph = len(fake.graph)
    await fake.send(type="loading")
    await fake.send(type="session", branch=branch, parent=parent, parent_seq=parent_seq, reason="load")
    await _until(
        lambda: (
            patches.branch == branch
            and chronicle.branch == branch
            and not lies._loading
            and len(fake.graph) > prev_graph
            and fake.graph[-1].get("replace") is True
        )
    )
    return len(fake.graph) - 1


@pytest.mark.parametrize("stage", ["story_program", "story_state", "graph_patch"])
async def test_world_reset_during_update_does_not_leak_to_branch_b(graph, stage: str):
    fake = _SlowConsequencesGame(hold_msg=stage, branch="A")
    async with _consequences_env(fake, graph) as (_, store, patches, chronicle, lies, _, journal):
        seq_before_lie = store.head("A")
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()

        a_patches = store.patches("A")
        a_facts = store.facts("A")
        replay_idx = await _switch_branch(
            fake, patches, chronicle, lies, branch="B", parent="A", parent_seq=seq_before_lie
        )

        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert fake.graph[replay_idx + 1 :] == []
        assert patches.ops() == []
        assert chronicle.facts("lie_consequences") == []
        assert journal == []
        assert store.patches("A") == a_patches
        assert store.facts("A") == a_facts

        # Subsequent found_out on branch B runs cleanly without leaking to A.
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        await _until(lambda: not lies._background)
        ops_b = [
            (op["node"], op["part"])
            for m in fake.graph[replay_idx + 1 :]
            for op in m["ops"]
            if op.get("op") == "program"
        ]
        assert chronicle.branch == "B"
        assert set(ops_b) == {(CLOTHES, "information"), (GOLD_CHOICE, "information")}
        assert len(journal) == 1 and journal[0]["kind"] == "lie_consequences"
        assert store.patches("A") == a_patches
        assert store.facts("A") == a_facts


async def test_loading_then_world_loaded_drops_stale_update_and_allows_subsequent(graph):
    fake = _SlowConsequencesGame(hold_msg="story_program", branch="A")
    async with _consequences_env(fake, graph) as (link, _, patches, chronicle, lies, _, journal):
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        assert _ops(fake) == []
        assert patches.ops() == []
        assert chronicle.facts("lie_consequences") == []
        assert journal == []

        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: not lies._loading and link.world == "OLDWORLD.ZEN")
        await _until(lambda: len(chronicle.facts("lie_consequences")) == 1 and len(_ops(fake)) == 2)

        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert len(_ops(fake)) == 2
        assert {(op["node"], op["part"]) for op in _ops(fake)} == {
            (CLOTHES, "information"),
            (GOLD_CHOICE, "information"),
        }
        assert len(chronicle.facts("lie_consequences")) == 1
        assert len(journal) == 1
        assert chronicle.branch == "A"
        assert await lies.update(LOBART) == []


async def test_direct_world_loaded_invalidates_in_flight_update(graph):
    fake = _SlowConsequencesGame(hold_msg="story_program", branch="A")
    async with _consequences_env(fake, graph) as (link, _, patches, chronicle, lies, _, journal):
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()
        assert _ops(fake) == []
        assert patches.ops() == []
        assert chronicle.facts("lie_consequences") == []
        assert journal == []

        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: link.world == "OLDWORLD.ZEN")
        await _until(lambda: len(chronicle.facts("lie_consequences")) == 1 and len(_ops(fake)) == 2)

        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert len(_ops(fake)) == 2
        assert {(op["node"], op["part"]) for op in _ops(fake)} == {
            (CLOTHES, "information"),
            (GOLD_CHOICE, "information"),
        }
        assert len(chronicle.facts("lie_consequences")) == 1
        assert len(journal) == 1
        assert await lies.update(LOBART) == []


async def test_world_loaded_after_session_does_not_abort_post_session_update(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (link, store, patches, chronicle, lies, _, journal):
        seq = store.head("A")
        await _switch_branch(fake, patches, chronicle, lies, branch="B", parent="A", parent_seq=seq)

        fake.hold_msg = "story_program"
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()

        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: link.world == "OLDWORLD.ZEN")

        fake.release_held.set_result(None)
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        await _until(lambda: not lies._background)

        assert chronicle.branch == "B"
        assert {(op["node"], op["part"]) for op in _ops(fake)} == {
            (CLOTHES, "information"),
            (GOLD_CHOICE, "information"),
        }
        assert len(journal) == 1 and journal[0]["kind"] == "lie_consequences"


async def test_stale_later_retry_cancelled_and_invalidated_on_session_switch(graph, monkeypatch):
    monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 0.25)
    fake = _SlowConsequencesGame(branch="A")
    fake.story_state_errors = 1
    async with _consequences_env(fake, graph) as (_, store, patches, chronicle, lies, _, journal):
        seq_before_lie = store.head("A")
        chronicle.record(dict(FOUND_OUT))
        await _until(
            lambda: fake.story_state_calls == 1 and not lies._lock.locked() and bool(lies._background)
        )

        replay_idx = await _switch_branch(
            fake, patches, chronicle, lies, branch="B", parent="A", parent_seq=seq_before_lie
        )
        await asyncio.sleep(0.30)

        assert fake.story_state_calls == 1
        assert fake.graph[replay_idx + 1 :] == []
        assert chronicle.facts("lie_consequences") == []
        assert journal == []
        assert lies._background == set()

        # Also verify _later itself drops stale tokens after RETRY_S expires.
        monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 0.01)
        stale_token = lies._token()
        await _switch_branch(
            fake, patches, chronicle, lies, branch="C", parent="B", parent_seq=store.head("B")
        )
        await lies._later(LOBART, 2, stale_token)
        assert fake.story_state_calls == 1
        assert chronicle.facts("lie_consequences") == []


@pytest.mark.parametrize("stage", ["story_program", "graph_patch"])
async def test_no_retry_on_game_disconnected(graph, monkeypatch, stage: str):
    monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 0.01)
    fake = _SlowConsequencesGame(hold_msg=stage, branch="A")
    async with _consequences_env(fake, graph) as (link, store, patches, chronicle, lies, _, journal):
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()

        assert fake.ws is not None
        await fake.ws.close()
        await _until(lambda: link.closed.is_set())
        await _until(lambda: not lies._background)

        assert lies._background == set()
        assert chronicle.facts("lie_consequences") == []
        assert journal == []
        assert patches.ops() == []
        assert store.patches("A") == []
        assert await lies.update(LOBART) == []


async def test_no_retry_when_loading_or_direct_game_disconnected(graph, monkeypatch):
    monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 0.01)
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (link, _, _, chronicle, lies, _, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])

        async def _raise_disconnected(*_args: Any, **_kwargs: Any) -> dict[str, Any]:
            raise GameDisconnected("gone")

        monkeypatch.setattr(link, "story_program", _raise_disconnected)
        assert await lies.update(LOBART) == []
        assert lies._background == set()
        assert len(chronicle.facts("lie_consequences")) == 1
        assert len(journal) == 1

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        assert await lies.update(LOBART) == []
        assert lies._background == set()


async def test_world_reset_during_second_chance_does_not_leak_to_branch_b(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (_, store, patches, chronicle, lies, dialogue, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        await _until(lambda: not lies._background)

        seq_before_amends = store.head("A")
        journal_before = len(journal)

        fake.hold_msg = "story_effect"
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(AMENDS))
        await fake.held_seen.wait()

        a_patches = store.patches("A")
        a_facts = store.facts("A")

        replay_idx = await _switch_branch(
            fake, patches, chronicle, lies, branch="B", parent="A", parent_seq=seq_before_amends
        )
        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert chronicle.facts("quest_reopened") == []
        assert len(chronicle.facts("lie_consequences")) == 1
        assert len(journal) == journal_before
        assert dialogue.remembered == []
        assert fake.graph[replay_idx + 1 :] == []
        assert store.patches("A") == a_patches
        assert store.facts("A") == a_facts


async def test_world_reset_during_done_does_not_leak_to_branch_b(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (_, store, patches, chronicle, lies, dialogue, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        chronicle.record(dict(AMENDS))
        await _until(lambda: chronicle.facts("quest_reopened") != [])
        await _until(lambda: len(chronicle.facts("lie_consequences")) == 2 and not lies._background)
        fake.vars[QUEST] = 1

        seq_before_done = store.head("A")
        a_patches = store.patches("A")
        a_facts = store.facts("A")
        journal_before = len(journal)
        remembered_before = len(dialogue.remembered)

        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        await fake.send(type="dialog_chosen", npc=LOBART, node=ENDING, made=False)
        await fake.held_seen.wait()

        replay_idx = await _switch_branch(
            fake, patches, chronicle, lies, branch="B", parent="A", parent_seq=seq_before_done
        )
        await _until(lambda: not lies._background)

        fake.vars[QUEST] = 2
        fake.release_held.set_result(None)
        await asyncio.sleep(0.02)
        await _until(lambda: not lies._background)

        assert chronicle.facts("lie_made_good") == []
        assert len(chronicle.facts("lie_consequences")) == 2
        assert len(journal) == journal_before
        assert len(dialogue.remembered) == remembered_before
        assert fake.graph[replay_idx + 1 :] == []
        assert store.patches("A") == a_patches
        assert store.facts("A") == a_facts


async def test_concurrent_amends_deduplicates_story_effect_and_quest_reopened(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (_, _, _, chronicle, lies, dialogue, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        await _until(lambda: not lies._background)

        fake.hold_msg = "story_effect"
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(AMENDS))
        await fake.held_seen.wait()

        # Second amends while first story_effect is in flight must serialize on _reopen_lock.
        chronicle.record(dict(AMENDS))
        await asyncio.sleep(0.02)
        assert fake.story_effect_calls == 1

        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert fake.story_effect_calls == 1
        assert len(chronicle.facts("quest_reopened")) == 1
        assert sum(1 for e in journal if e["kind"] == "quest_reopened") == 1
        assert len(dialogue.remembered) == 1
        assert lies.lies(LOBART).second_chance == {QUEST}


async def test_done_skips_when_quest_no_longer_in_second_chance(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (_, _, _, chronicle, lies, dialogue, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        chronicle.record(dict(AMENDS))
        await _until(lambda: chronicle.facts("quest_reopened") != [])
        await _until(lambda: len(chronicle.facts("lie_consequences")) == 2 and not lies._background)

        ops_before = len(_ops(fake))
        journal_before = len(journal)
        remembered_before = len(dialogue.remembered)

        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        await fake.send(type="dialog_chosen", npc=LOBART, node=ENDING, made=False)
        await fake.held_seen.wait()

        chronicle.record({"fact": "lie_made_good", "npc": LOBART, "name": "Лобарт", "quest": QUEST})
        fake.vars[QUEST] = 2
        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        assert len(chronicle.facts("lie_made_good")) == 1
        assert len(journal) == journal_before
        assert len(dialogue.remembered) == remembered_before
        assert len(_ops(fake)) == ops_before


@pytest.mark.parametrize("stage", ["story_program", "story_state"])
@pytest.mark.parametrize("change", ["quest_reopened", "lie_made_good"])
async def test_same_branch_lies_change_during_update_refreshes_ops(graph, stage: str, change: str):
    fake = _SlowConsequencesGame(hold_msg=stage, branch="A")
    async with _consequences_env(fake, graph) as (_, store, patches, chronicle, lies, _, journal):
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(FOUND_OUT))
        await fake.held_seen.wait()

        if change == "quest_reopened":
            store.add_fact("A", json.dumps(AMENDS, ensure_ascii=False))
            store.add_fact(
                "A",
                json.dumps(
                    {"fact": "quest_reopened", "npc": LOBART, "name": "Лобарт", "quest": QUEST},
                    ensure_ascii=False,
                ),
            )
        else:
            store.add_fact(
                "A",
                json.dumps(
                    {"fact": "lie_made_good", "npc": LOBART, "name": "Лобарт", "quest": QUEST},
                    ensure_ascii=False,
                ),
            )

        fake.release_held.set_result(None)
        await _until(lambda: not lies._background)

        if change == "quest_reopened":
            ops = {(op["node"], op["part"]): op["steps"] for op in _ops(fake)}
            assert set(ops) == {(CLOTHES, "information"), (ENDING, "information")}
            fact = chronicle.facts("lie_consequences")[-1]
            assert fact["halved"] is False
            assert fact["second_chance"] == [QUEST]
            assert set(fact["nodes"]) == {CLOTHES, ENDING}
        else:
            assert _ops(fake) == []
            assert patches.ops() == []
            assert chronicle.facts("lie_consequences") == []
            assert journal == []


@pytest.mark.parametrize("in_flight", ["update", "later"])
async def test_close_is_idempotent_cancels_background_and_guards_calls(graph, monkeypatch, in_flight: str):
    monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 5.0)
    fake = _SlowConsequencesGame(branch="A")
    if in_flight == "update":
        fake.hold_msg = "story_program"
    else:
        fake.story_state_errors = 1

    async with _consequences_env(fake, graph) as (link, _, _, chronicle, lies, _, _):
        assert lies._on_fact in chronicle.on_fact
        assert lies._on_message in link.listeners

        if in_flight == "update":
            fake.release_held = asyncio.get_running_loop().create_future()
            chronicle.record(dict(FOUND_OUT))
            await fake.held_seen.wait()
        else:
            chronicle.record(dict(FOUND_OUT))
            await _until(
                lambda: fake.story_state_calls == 1 and not lies._lock.locked() and bool(lies._background)
            )

        await lies.close()
        assert lies._closed is True
        assert lies._background == set()
        assert lies._on_fact not in chronicle.on_fact
        assert lies._on_message not in link.listeners

        # Idempotent second close.
        await lies.close()

        async def _never_awaited() -> None:
            return None

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", RuntimeWarning)
            lies._on_fact(dict(FOUND_OUT))
            lies._on_fact(dict(AMENDS))
            lies._on_message(DialogChosen(type="dialog_chosen", npc=LOBART, node=ENDING, made=False))
            assert await lies.update(LOBART) == []
            await lies._second_chance(LOBART, QUEST)
            await lies._done(LOBART, QUEST)
            lies._spawn(_never_awaited())
            gc.collect()

        assert not [w for w in caught if "was never awaited" in str(w.message)]
        assert lies._background == set()


async def test_on_fact_and_dialog_chosen_ignored_while_loading_or_without_branch(graph):
    # No branch (branch=None)
    no_branch_fake = FakeGame(branch=None)
    async with _consequences_env(no_branch_fake, graph) as (_, _, patches, chronicle, lies, _, _):
        assert patches.branch is None and chronicle.branch is None
        lies._on_fact(dict(FOUND_OUT))
        lies._on_fact(dict(AMENDS))
        lies._on_message(DialogChosen(type="dialog_chosen", npc=LOBART, node=ENDING, made=False))
        assert lies._background == set()
        assert await lies.update(LOBART) == []

    # While loading is True
    fake = FakeGame(branch="A")
    async with _consequences_env(fake, graph) as (_, _, _, chronicle, lies, _, _):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        chronicle.record(dict(AMENDS))
        await _until(lambda: chronicle.facts("quest_reopened") != [])
        await _until(lambda: not lies._background)

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        lies._on_fact(dict(FOUND_OUT))
        lies._on_fact(dict(AMENDS))
        await fake.send(type="dialog_chosen", npc=LOBART, node=ENDING, made=False)
        await asyncio.sleep(0.02)
        assert lies._background == set()
        assert chronicle.facts("lie_made_good") == []


async def test_case_normalization_across_facts_and_dialog_chosen(graph):
    fake = FakeGame(branch="A")
    async with _consequences_env(fake, graph) as (_, _, _, chronicle, lies, _, _):
        chronicle.record(
            {"fact": "found_out", "quest": QUEST.lower(), "npc": LOBART.lower(), "name": "Лобарт"}
        )
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        chronicle.record(
            {"fact": "amends", "npc": LOBART.lower(), "about": LOBART.lower(), "quest": QUEST.lower()}
        )
        await _until(lambda: chronicle.facts("quest_reopened") != [])
        await _until(lambda: not lies._background)
        assert lies.lies(LOBART.lower()).second_chance == {QUEST}

        fake.vars[QUEST] = 2
        before = len(_ops(fake))
        await fake.send(
            type="dialog_chosen", npc="bau_950_lobart", node="dia_lobart_ruebenrunning", made=False
        )
        await _until(lambda: chronicle.facts("lie_made_good") != [])
        await _until(lambda: len(_ops(fake)) >= before + 2)
        await _until(lambda: not lies._background)

        made_good = chronicle.facts("lie_made_good")[-1]
        assert (made_good["npc"], made_good["quest"]) == (LOBART, QUEST)
        assert {(op["node"], op["steps"]) for op in _ops(fake)[before:]} == {
            (CLOTHES, None),
            (ENDING, None),
        }
        assert lies.lies(LOBART).unbelieved == set()


async def test_world_loaded_resumes_cancelled_later_retry(graph, monkeypatch):
    monkeypatch.setattr("gothic_ai.consequences.RETRY_S", 5.0)
    fake = _SlowConsequencesGame(branch="A")
    fake.story_state_errors = 1
    async with _consequences_env(fake, graph) as (link, _, _, chronicle, lies, _, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(
            lambda: fake.story_state_calls == 1 and not lies._lock.locked() and bool(lies._background)
        )

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: chronicle.facts("lie_consequences") != [] and not lies._background)

        assert not lies._loading and link.world == "OLDWORLD.ZEN"
        assert len(chronicle.facts("lie_consequences")) == 1
        assert {(op["node"], op["part"]) for op in _ops(fake)} == {
            (CLOTHES, "information"),
            (GOLD_CHOICE, "information"),
        }
        assert len(journal) == 1
        assert await lies.update(LOBART) == []


async def test_world_loaded_resumes_pending_second_chance(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (link, _, _, chronicle, lies, dialogue, journal):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [] and not lies._background)

        fake.hold_msg = "story_effect"
        fake.release_held = asyncio.get_running_loop().create_future()
        chronicle.record(dict(AMENDS))
        await fake.held_seen.wait()

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(
            lambda: (
                len(chronicle.facts("quest_reopened")) == 1
                and len(chronicle.facts("lie_consequences")) == 2
                and not lies._background
            )
        )

        fake.release_held.set_result(None)
        await asyncio.sleep(0.02)
        await _until(lambda: not lies._background)

        assert not lies._loading and link.world == "OLDWORLD.ZEN"
        assert len(chronicle.facts("quest_reopened")) == 1
        assert len(chronicle.facts("lie_consequences")) == 2
        assert fake.story_effect_calls == 2
        assert len(dialogue.remembered) == 1
        assert sum(1 for e in journal if e["kind"] == "quest_reopened") == 1
        assert lies.lies(LOBART).second_chance == {QUEST}
        assert await lies.update(LOBART) == []


async def test_session_resumes_unfinished_consequences_on_branch_load(graph):
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    store.add_fact("A", json.dumps(FOUND_OUT, ensure_ascii=False))
    store.add_fact("A", json.dumps(AMENDS, ensure_ascii=False))
    fake = FakeGame(branch=None)
    async with _consequences_env(fake, graph, store=store) as (_, _, patches, chronicle, lies, dialogue, _):
        assert patches.branch is None and chronicle.branch is None

        await fake.send(type="session", branch="A", reason="load")
        await _until(
            lambda: (
                len(chronicle.facts("quest_reopened")) == 1
                and len(chronicle.facts("lie_consequences")) == 1
                and not lies._background
            )
        )

        assert patches.branch == "A" and chronicle.branch == "A"
        assert {(op["node"], op["part"]) for op in _ops(fake)} == {
            (CLOTHES, "information"),
            (ENDING, "information"),
        }
        fact = chronicle.facts("lie_consequences")[0]
        assert fact["halved"] is False and fact["second_chance"] == [QUEST]
        assert len(dialogue.remembered) == 1
        assert await lies.update(LOBART) == []


async def test_world_loaded_resumes_interrupted_done_completion(graph):
    fake = _SlowConsequencesGame(branch="A")
    async with _consequences_env(fake, graph) as (link, _, _, chronicle, lies, _, _):
        chronicle.record(dict(FOUND_OUT))
        await _until(lambda: chronicle.facts("lie_consequences") != [])
        chronicle.record(dict(AMENDS))
        await _until(lambda: chronicle.facts("quest_reopened") != [])
        await _until(lambda: len(chronicle.facts("lie_consequences")) == 2 and not lies._background)
        fake.vars[QUEST] = 1
        ops_before = len(_ops(fake))

        fake.hold_msg = "story_state"
        fake.release_held = asyncio.get_running_loop().create_future()
        await fake.send(type="dialog_chosen", npc=LOBART, node=ENDING, made=False)
        await fake.held_seen.wait()

        await fake.send(type="loading")
        await _until(lambda: lies._loading)
        fake.vars[QUEST] = 2
        await fake.send(type="world_loaded", world="OLDWORLD.ZEN")
        await _until(lambda: chronicle.facts("lie_made_good") != [] and not lies._background)

        fake.release_held.set_result(None)
        await asyncio.sleep(0.02)
        await _until(lambda: not lies._background)

        assert not lies._loading and link.world == "OLDWORLD.ZEN"
        assert len(chronicle.facts("lie_made_good")) == 1
        assert len(chronicle.facts("lie_consequences")) == 3
        assert lies.lies(LOBART).unbelieved == set()
        assert len(_ops(fake)) == ops_before + 2
        assert {(op["node"], op["steps"]) for op in _ops(fake)[ops_before:]} == {
            (CLOTHES, None),
            (ENDING, None),
        }
        assert await lies.update(LOBART) == []


async def test_session_resumes_completed_second_chance_on_branch_load(graph):
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    store.add_fact("A", json.dumps(FOUND_OUT, ensure_ascii=False))
    store.add_fact("A", json.dumps(AMENDS, ensure_ascii=False))
    store.add_fact(
        "A",
        json.dumps(
            {"fact": "quest_reopened", "npc": LOBART, "name": "Лобарт", "quest": QUEST},
            ensure_ascii=False,
        ),
    )
    clothes_patched = rewrite(CLOTHES_INFO, {QUEST}, halve=False)
    assert clothes_patched is not None
    ending_patched = strip_reward(ENDING_INFO, {GOLD_CHOICE})
    assert ending_patched is not None
    store.add_patch(
        "A",
        json.dumps(
            {"op": "program", "node": CLOTHES, "part": "information", "steps": clothes_patched[0]},
            ensure_ascii=False,
        ),
    )
    store.add_patch(
        "A",
        json.dumps(
            {"op": "program", "node": ENDING, "part": "information", "steps": ending_patched},
            ensure_ascii=False,
        ),
    )

    fake = FakeGame(branch=None)
    async with _consequences_env(fake, graph, store=store) as (_, _, patches, chronicle, lies, dialogue, _):
        assert patches.branch is None and chronicle.branch is None
        fake.vars[QUEST] = 2

        await fake.send(type="session", branch="A", reason="load")
        await _until(
            lambda: (
                len(chronicle.facts("lie_made_good")) == 1
                and len(chronicle.facts("lie_consequences")) == 1
                and not lies._background
            )
        )

        assert patches.branch == "A" and chronicle.branch == "A"
        fact = chronicle.facts("lie_consequences")[0]
        assert (fact["quests"], fact["halved"], fact["second_chance"]) == ([], False, [])
        non_replay_ops = [
            op
            for m in fake.graph
            if not m.get("replace")
            for op in m["ops"]
            if op.get("op") == "program"
        ]
        assert {(op["node"], op["steps"]) for op in non_replay_ops} == {
            (CLOTHES, None),
            (ENDING, None),
        }
        assert lies.lies(LOBART).unbelieved == set()
        assert len(dialogue.remembered) == 1
        assert await lies.update(LOBART) == []
