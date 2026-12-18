import json
from types import SimpleNamespace
from typing import Any

from gothic_ai.chronicle import Chronicle, DeathSummary, DefeatedFact, died_fact
from gothic_ai.memory import MemoryStore
from gothic_ai.protocol import HeroKill, NpcDied, Session

LOBART = "BAU_950_LOBART"


class Link:
    """Just what the chronicle uses of the game link: it starts on branch A."""

    def __init__(self) -> None:
        self.listeners: list[Any] = []
        self.session = Session(type="session", branch="A")
        self.sent: list[Any] = []

    async def send(self, msg: Any) -> None:
        self.sent.append(msg)


def _chronicle(store: MemoryStore) -> tuple[Chronicle, list[tuple[str, int]]]:
    """A chronicle on branch A, and every (branch, seq) it asked the store for."""
    asked: list[tuple[str, int]] = []
    since = store.facts_since

    def spy(branch: str, seq: int) -> list[tuple[int, str]]:
        asked.append((branch, seq))
        return since(branch, seq)

    store.facts_since = spy  # type: ignore[method-assign]
    return Chronicle(Link(), store), asked  # type: ignore[arg-type]


def died(npc: str, tag: str | None = None) -> dict[str, Any]:
    return {"fact": "died", "npc": npc, "name": npc, "tag": tag, "killer": "PLAYER"}


async def test_facts_are_read_once_then_only_the_new_ones():
    store = MemoryStore(":memory:")
    chronicle, asked = _chronicle(store)
    chronicle.record(died(LOBART))
    chronicle.record({"fact": "quest", "id": "Q"})
    assert [f["fact"] for f in chronicle.facts()] == ["died", "quest"]
    assert asked == [("A", 0)]
    chronicle.record({"fact": "paid", "quest": "Q"})
    assert [f["fact"] for f in chronicle.facts()] == ["died", "quest", "paid"]
    assert chronicle.facts() == chronicle.facts()  # nothing new: the same facts
    assert asked == [("A", 0), ("A", 2), ("A", 3), ("A", 3)]


async def test_a_fact_written_straight_into_the_store_is_seen():
    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)
    chronicle.record(died(LOBART))
    assert chronicle.killed("", "PLAYER") == 0 and len(chronicle.facts("died")) == 1
    store.append("A", LOBART, "user", "не факт")  # other events take seqs too
    store.add_fact("A", json.dumps(died("HILDA", "WOLVES")))  # as a test or another reader writes it
    assert [f["npc"] for f in chronicle.facts("died")] == [LOBART, "HILDA"]
    assert chronicle.killed("WOLVES", "PLAYER") == 1


async def test_kind_filters():
    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)
    chronicle._on_message(HeroKill(type="hero_kill", npc=LOBART, guild=12, monster=False))
    chronicle._on_message(NpcDied(type="npc_died", npc=LOBART, killer="PLAYER"))
    chronicle.record({"fact": "quest", "id": "Q"})
    chronicle._on_message(NpcDied(type="npc_died", npc="HILDA", killer="OTHER"))
    chronicle.record({"note": "no kind"})
    deaths = chronicle.facts("died")
    assert [f["npc"] for f in deaths] == [LOBART, "HILDA"]
    assert deaths[0]["guild"] == 12 and deaths[0]["monster"] is False
    assert "guild" not in deaths[1] and "monster" not in deaths[1]
    assert [f["id"] for f in chronicle.facts("quest")] == ["Q"]
    assert chronicle.facts("rumor") == []
    assert len(chronicle.facts()) == 4


async def test_a_branch_switch_resets_the_cache():
    store = MemoryStore(":memory:")
    chronicle, asked = _chronicle(store)
    chronicle.record(died(LOBART))
    saved = store.head("A")
    chronicle.record(died("HILDA"))
    assert len(chronicle.facts("died")) == 2

    # a load of the save made after Lobart died: Hilda lives on the new branch
    chronicle._on_message(Session(type="session", branch="B", parent="A", parent_seq=saved, reason="load"))
    assert [f["npc"] for f in chronicle.facts("died")] == [LOBART]
    assert asked[-1] == ("B", 0)
    chronicle.record({"fact": "quest", "id": "Q"})
    assert [f["fact"] for f in chronicle.facts()] == ["died", "quest"]

    # and back: branch A is read anew, from its start
    chronicle._on_message(Session(type="session", branch="A", reason="connect"))
    assert [f["npc"] for f in chronicle.facts("died")] == [LOBART, "HILDA"]
    assert chronicle.facts("quest") == []
    chronicle.branch = None  # no session: nothing
    assert chronicle.facts() == []


async def test_the_lists_are_the_callers_own():
    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)
    fact = died(LOBART)
    chronicle.record(fact)
    every, deaths = chronicle.facts(), chronicle.facts("died")
    every.clear()
    deaths.append(died("HILDA"))
    assert len(chronicle.facts()) == 1 and len(chronicle.facts("died")) == 1
    # the dicts come from the store, not from whoever recorded them: changing one's own does no harm
    fact["npc"] = "HILDA"
    assert chronicle.facts("died")[0]["npc"] == LOBART
    # but they are shared between readers (read-only by agreement): no copy per call
    assert chronicle.facts()[0] is chronicle.facts("died")[0]


async def test_no_session_no_facts():
    store = MemoryStore(":memory:")
    link = SimpleNamespace(listeners=[], session=None)
    chronicle = Chronicle(link, store)  # type: ignore[arg-type]
    chronicle.record(died(LOBART))  # not kept
    assert chronicle.facts() == [] and store.branches() == []
    assert chronicle.killed("WOLVES") == 0
    assert chronicle.death_summary("WOLVES") == DeathSummary(tag="WOLVES", total=0, by_killer={})


async def test_defeated_projection_keeps_latest_per_npc_and_day_across_updates_and_rollbacks():
    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)

    def defeated(npc: str, day: int, count: int) -> DefeatedFact:
        return {"fact": "defeated", "npc": npc, "day": day, "count": count}

    chronicle.record(defeated(LOBART, day=1, count=1))
    saved = store.head("A")
    assert [(f["npc"], f["day"], f["count"]) for f in chronicle.facts("defeated")] == [(LOBART, 1, 1)]
    assert not chronicle._defeated_dirty

    chronicle.record({"fact": "quest", "id": "Q1"})
    assert not chronicle._defeated_dirty

    # Second defeat on same (npc, day) supersedes the earlier snapshot while keeping distinct days/NPCs.
    chronicle.record(defeated(LOBART, day=1, count=2))
    chronicle.record(defeated(LOBART, day=2, count=1))
    chronicle.record(defeated("HILDA", day=1, count=1))
    assert [(f["npc"], f["day"], f["count"]) for f in chronicle.facts("defeated")] == [
        (LOBART, 1, 2), (LOBART, 2, 1), ("HILDA", 1, 1),
    ]
    assert [f["fact"] for f in chronicle.facts()] == ["quest", "defeated", "defeated", "defeated"]
    assert not chronicle._defeated_dirty

    # Steady-state non-defeated facts append in O(1) without dirtying the defeated projection.
    chronicle.record({"fact": "paid", "quest": "Q1"})
    assert [f["fact"] for f in chronicle.facts()] == ["quest", "defeated", "defeated", "defeated", "paid"]
    assert not chronicle._defeated_dirty

    # Direct store writes are also reflected in the incremental projection.
    store.add_fact("A", json.dumps(defeated(LOBART, day=1, count=3)))
    assert [(f["npc"], f["day"], f["count"]) for f in chronicle.facts("defeated")] == [
        (LOBART, 2, 1), ("HILDA", 1, 1), (LOBART, 1, 3),
    ]

    # Save rollback restores the earlier defeated snapshot cleanly.
    chronicle._on_message(Session(type="session", branch="B", parent="A", parent_seq=saved, reason="load"))
    assert [(f["npc"], f["day"], f["count"]) for f in chronicle.facts("defeated")] == [(LOBART, 1, 1)]
    assert [f["fact"] for f in chronicle.facts()] == ["defeated"]


async def test_killed_incremental_counters_and_death_summary_follow_direct_writes_and_rollbacks():
    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)

    chronicle._on_message(NpcDied(type="npc_died", npc="WOLF_1", tag="WOLVES", killer="PLAYER"))
    chronicle.record(died_fact("WOLF_2", name="Волк", tag="WOLVES", killer="GUARD"))
    saved = store.head("A")
    store.add_fact("A", json.dumps(died_fact("WOLF_3", tag="WOLVES", killer="PLAYER")))
    store.add_fact("A", json.dumps(died_fact("WOLF_4", tag="WOLVES", killer=None)))
    store.add_fact("A", json.dumps(died_fact(LOBART, tag=None, killer="PLAYER")))

    assert chronicle.killed("WOLVES") == 4
    assert chronicle.killed("WOLVES", "PLAYER") == 2
    assert chronicle.killed("WOLVES", "GUARD") == 1
    assert chronicle.killed("WOLVES", "OTHER") == 0
    assert chronicle.killed("BANDITS") == 0
    assert chronicle.death_summary("WOLVES") == DeathSummary(
        tag="WOLVES", total=4, by_killer={"PLAYER": 2, "GUARD": 1},
    )

    # Save rollback resets the incremental kill counters to the saved prefix.
    chronicle._on_message(Session(type="session", branch="B", parent="A", parent_seq=saved, reason="load"))
    assert chronicle.killed("WOLVES") == 2
    assert chronicle.killed("WOLVES", "PLAYER") == 1
    assert chronicle.killed("WOLVES", "GUARD") == 1
    assert chronicle.death_summary("WOLVES") == DeathSummary(
        tag="WOLVES", total=2, by_killer={"PLAYER": 1, "GUARD": 1},
    )


async def test_typed_fact_helpers_preserve_dict_contract():
    plain = died_fact(LOBART, name="Лобарт", tag="FARM", killer="PLAYER")
    assert plain == {
        "fact": "died", "npc": LOBART, "name": "Лобарт", "tag": "FARM", "killer": "PLAYER",
    }
    assert "monster" not in plain and "guild" not in plain

    with_kill = died_fact("WOLF_1", tag="WOLVES", killer="PLAYER", monster=True, guild=28)
    assert with_kill["monster"] is True and with_kill["guild"] == 28

    store = MemoryStore(":memory:")
    chronicle, _ = _chronicle(store)
    chronicle.record(with_kill)
    assert chronicle.facts()[0] is chronicle.facts("died")[0]
    assert chronicle.facts("died")[0] == with_kill
