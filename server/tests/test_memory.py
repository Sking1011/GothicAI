import asyncio
import base64
import hashlib
import json
import sqlite3

import httpx
import numpy as np
import pytest

from gothic_ai.embeddings import EmbedClient, EmbedError
from gothic_ai.memory import MemoryStore


def test_branches_follow_saves() -> None:
    db = MemoryStore(":memory:")
    assert db.ensure_branch("A") == 0
    db.append("A", "XARDAS", "user", "Меня зовут Тестер", "день 1, 08:10")
    db.append("A", "XARDAS", "assistant", "Запомню.")
    saved_at = db.head("A")  # the game writes (A, 2) into the save
    db.append("A", "XARDAS", "user", "Это было после сохранения")
    db.append("A", "LESTER", "user", "Привет, Лестер")

    # loading the save starts branch B from (A, 2): later events are forgotten
    assert db.ensure_branch("B", "A", saved_at) == 2
    assert [e.content for e in db.load("B", "XARDAS").entries] == ["Меня зовут Тестер", "Запомню."]
    assert db.load("B", "LESTER").entries == []
    # the old branch is untouched, the new one continues after the inherited head
    assert len(db.load("A", "XARDAS").entries) == 3
    assert db.append("B", "XARDAS", "user", "Снова здесь") == 3
    # ensure_branch is idempotent (reconnects resend the session)
    assert db.ensure_branch("B", "A", saved_at) == 3

    # a branch of a branch inherits through the copy
    assert db.ensure_branch("C", "B", 3) == 3
    assert [e.seq for e in db.load("C", "XARDAS").entries] == [1, 2, 3]
    assert {b.id: (b.head, b.npcs) for b in db.branches()} == {"A": (4, 2), "B": (3, 1), "C": (3, 1)}


def test_summary_folds_older_messages() -> None:
    db = MemoryStore(":memory:")
    db.ensure_branch("A")
    for i in range(5):
        db.append("A", "XARDAS", "user", f"сообщение {i}")
    db.add_summary("A", "XARDAS", "Герой пять раз что-то говорил.", covers=3)
    mem = db.load("A", "XARDAS")
    assert mem.summary == "Герой пять раз что-то говорил." and mem.summary_seq == 3
    assert [e.content for e in mem.entries] == ["сообщение 3", "сообщение 4"]


def test_unknown_parent_starts_empty(tmp_path) -> None:
    db = MemoryStore(tmp_path / "m.sqlite3")
    assert db.ensure_branch("B", "LOST", 7) == 0
    db.close()
    # persisted across reopen
    db = MemoryStore(tmp_path / "m.sqlite3")
    assert [b.id for b in db.branches()] == ["B"]


def test_search_finds_older_messages_by_word_stems() -> None:
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    store.append("A", "X", "user", "Я видел ДРАКОНА у прохода!", "день 1, 10:00")
    store.append("A", "X", "assistant", "Драконы? Ты уверен?", "день 1, 10:00")
    store.append("A", "X", "user", "Принеси мне грибов", "день 1, 11:00")
    store.append("A", "X", "user", "Дракон снова прилетел", "день 2, 09:00")  # newer than asked for

    found = store.search("A", "X", "драконы", before_seq=3, limit=2)
    assert [(r.seq, r.game_time) for r in found] == [(1, "день 1, 10:00"), (2, "день 1, 10:00")]
    assert store.search("A", "X", "драконы", before_seq=0) == []
    # nothing matches: the latest older messages come back anyway (the model reads them)
    assert [r.seq for r in store.search("A", "X", "как меня зовут", before_seq=3, limit=2)] == [2, 3]


def test_facts_since_reads_only_the_newer_ones() -> None:
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    first = store.add_fact("A", '{"fact": "died"}')
    store.append("A", "X", "user", "не факт")  # other events share the seqs
    second = store.add_fact("A", '{"fact": "quest"}')
    third = store.add_fact("A", '{"fact": "paid"}')
    assert (first, second, third) == (1, 3, 4)
    assert store.facts_since("A", 0) == [
        (1, '{"fact": "died"}'),
        (3, '{"fact": "quest"}'),
        (4, '{"fact": "paid"}'),
    ]
    assert store.facts_since("A", first) == [(second, '{"fact": "quest"}'), (third, '{"fact": "paid"}')]
    assert store.facts_since("A", third) == []
    # a load inherits them with their seqs
    store.ensure_branch("B", "A", second)
    assert [seq for seq, _ in store.facts_since("B", 0)] == [first, second]
    assert store.facts_since("B", second) == []


class _Embeddings:
    def __init__(self):
        self.calls = []
        self.failure = None
        self.gate = None
        self.model = None
        self.dim = None

    def check_backoff(self):
        pass

    async def health(self):
        if self.failure is not None:
            raise self.failure
        self.model, self.dim = "test", 2
        return {"model": "test", "dim": 2}

    async def embed(self, texts, kind):
        self.calls.append((list(texts), kind))
        if self.gate is not None:
            await self.gate.wait()
        return np.array([[1, 0] if "башн" in text else [0, 1] for text in texts], dtype=np.float32)


async def test_vectors_are_float16_persisted_and_shared_by_branches(tmp_path):
    path = tmp_path / "memory.sqlite3"
    store = MemoryStore(path)
    store.ensure_branch("A")
    text = "Маг живёт в башне."
    store.append("A", "X", "assistant", text)
    store.append("A", "X", "assistant", text)
    store.ensure_branch("B", "A", 2)
    client = _Embeddings()
    store.embeddings = client
    await store.backfill("A", "X")
    await store.backfill("B", "X")
    rows = store._db.execute("SELECT hash, model, vec FROM vectors").fetchall()
    assert len(rows) == 1
    key, model, blob = rows[0]
    assert key == hashlib.sha256(text.encode()).hexdigest() and model == "test"
    assert len(blob) == 4 and list(np.frombuffer(blob, dtype="<f2")) == [1, 0]
    assert client.calls == [([text], "document")]
    store.close()
    store = MemoryStore(path)
    assert store._db.execute("SELECT COUNT(*) FROM vectors").fetchone() == (1,)
    store.close()
    with sqlite3.connect(path) as db:
        db.execute("DROP TABLE vectors")  # the schema of a database from before embeddings
    store = MemoryStore(path)
    assert store._db.execute("SELECT COUNT(*) FROM vectors").fetchone() == (0,)
    store.close()


async def test_searches_exclude_only_service_notes_and_keep_them_in_memory():
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    first = store.append("A", "X", "assistant", "Маг живёт в башне.")
    notes = [
        "Новая встреча с героем", "Ты закончил разговор", "Герой ушёл", "Герой перебил тебя",
        "You meet the hero again", "You ended the conversation", "The hero interrupted you",
        "The hero walked away before you finished speaking",
        "The hero walked away and the conversation ended",
    ]
    for note in notes:
        store.append("A", "X", "developer", f"[{note}, башня]")
    ordinary = store.append("A", "X", "developer", "Ты видел башню.")
    player = store.append("A", "X", "user", "[Новая встреча с героем, башня]")
    assert len(store.load("A", "X").entries) == len(notes) + 3
    before = store.head("A")
    assert [r.seq for r in store.search("A", "X", "башня", before)] == [first, ordinary, player]
    client = _Embeddings()
    store.embeddings = client
    found = await store.semantic_search("A", "X", "башня", before)
    assert [r.seq for r in found] == [first, ordinary, player]
    assert len(client.calls[0][0]) == 3 and client.calls[0][1] == "document"
    store.close()


async def test_semantic_search_obeys_window_branch_npc_and_sequence(monkeypatch):
    from gothic_ai import memory

    monkeypatch.setattr(memory, "SEARCH_SCAN", 3)
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    store.append("A", "X", "assistant", "Старая башня.")
    store.append("A", "Y", "assistant", "Башня другого NPC.")
    second = store.append("A", "X", "assistant", "Река.")
    third = store.append("A", "X", "assistant", "Новая башня.")
    store.append("A", "X", "assistant", "Лес.")
    store.ensure_branch("B", "A", 5)
    store.append("B", "X", "assistant", "Башня другой ветки.")
    store.append("A", "X", "assistant", "Башня после границы поиска.")
    store.embeddings = _Embeddings()
    found = await store.semantic_search("A", "X", "башня", before_seq=5, limit=2)
    assert [r.seq for r in found] == [third, 5]
    found = await store.semantic_search("A", "X", "река", before_seq=third, limit=1)
    assert [r.seq for r in found] == [second]
    assert await store.semantic_search("A", "X", "башня", before_seq=0) == []
    store.close()


async def test_append_batches_in_background_and_open_can_backfill_old_lines():
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    store.append("A", "OLD", "user", "Старая реплика.")
    client = _Embeddings()
    client.gate = asyncio.Event()
    store.embeddings = client
    for text in ["Раз.", "Два.", "Три."]:
        store.append("A", "X", "user", text)
    task = store._embedding_task
    await asyncio.sleep(0)
    assert client.calls == [(["Раз.", "Два.", "Три."], "document")]
    assert store.head("A") == 4 and not task.done()  # appends did not wait for the service
    client.gate.set()
    await task
    store.queue_embeddings("A", "OLD")
    await store._embedding_task
    assert client.calls[-1] == (["Старая реплика."], "document")
    assert store._db.execute("SELECT COUNT(*) FROM vectors").fetchone() == (4,)
    store.close()


async def test_background_embedding_errors_are_logged_at_most_once_a_minute(monkeypatch, caplog):
    from gothic_ai import memory

    now = 100.0
    monkeypatch.setattr(memory.time, "monotonic", lambda: now)
    store = MemoryStore(":memory:", embeddings=_Embeddings())
    store.ensure_branch("A")
    store.embeddings.failure = EmbedError("offline\nretry later")
    for now in (100.0, 110.0, 160.0):
        store.append("A", "X", "user", f"Сообщение {now}")
        await store._embedding_task
    warnings = [record for record in caplog.records if "memory background embeddings:" in record.message]
    assert len(warnings) == 2 and all("\n" not in record.message for record in warnings)
    store.close()


async def test_recall_waits_for_backfill_instead_of_dropping_uncached_candidates():
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    for i in range(257):
        store.append("A", "X", "user", f"Башня {i}")
    store.embeddings = _Embeddings()
    with pytest.raises(EmbedError, match="backfill pending: 257"):
        await store.semantic_search("A", "X", "башня", before_seq=257)
    await store._embedding_task
    documents = [texts for texts, kind in store.embeddings.calls if kind == "document"]
    assert [len(texts) for texts in documents] == [256, 1]
    assert len(await store.semantic_search("A", "X", "башня", before_seq=257)) == 6
    store.close()


async def test_long_messages_keep_full_hash_and_cached_recall_needs_one_request():
    calls = []

    def respond(request):
        body = json.loads(request.content) if request.content else {}
        calls.append((request.url.path, body))
        if request.url.path == "/health":
            return httpx.Response(200, json={
                "model": "test", "dim": 2, "dtype": "bfloat16", "device": "cuda",
            })
        assert all(len(text) <= 4000 for text in body["texts"])
        vectors = np.array([
            [1, 0] if "башня" in text.lower() else [0, 1] for text in body["texts"]
        ], dtype="<f4")
        return httpx.Response(200, json={
            "model": "test", "dim": 2, "vectors": base64.b64encode(vectors.tobytes()).decode(),
        })

    client = EmbedClient("http://embed", transport=httpx.MockTransport(respond))
    store = MemoryStore(":memory:")
    store.ensure_branch("A")
    text = "Башня " + "а" * 4001
    seq = store.append("A", "X", "assistant", text)
    store.append("A", "X", "user", "Река.")
    store.embeddings = client
    try:
        found = await store.semantic_search("A", "X", "Башня", before_seq=2, limit=1)
        assert [(r.seq, r.content) for r in found] == [(seq, text)]
        documents = next(body["texts"] for path, body in calls if body.get("kind") == "document")
        assert documents == ["Река.", text[:4000]] and len(documents[1]) == 4000
        hashes = {row[0] for row in store._db.execute("SELECT hash FROM vectors")}
        assert hashlib.sha256(text.encode()).hexdigest() in hashes
        assert hashlib.sha256(text[:4000].encode()).hexdigest() not in hashes
        calls.clear()
        assert (await store.semantic_search("A", "X", "Башня", before_seq=2, limit=1))[0].seq == seq
        assert calls == [("/embed", {"texts": ["Башня"], "kind": "query"})]
        calls.clear()
        await store.backfill("A", "X")
        assert not calls  # known metadata and cached documents need no health probe
    finally:
        store.close()
        await client.close()


def test_cow_branches_avoid_event_copies_and_isolate_future_writes(caplog):
    store = MemoryStore(":memory:")
    try:
        store.ensure_branch("A")
        store.append("A", "X", "user", "Первая башня.")
        store.add_seen("A", "X", '{"seen": 1}')
        store.add_chest("A", "X", '{"chest": 1}')
        store.add_patch("A", '{"op": "p1"}')
        store.set_intent("A", "X", '{"goal": "wait"}')
        saved = store.add_fact("A", '{"fact": "chapter", "value": 2, "day": 3}')
        store.append("A", "LESTER", "user", "После сохранения.")
        store.add_fact("A", '{"fact": "visited", "day": 9}')

        assert store.ensure_branch("B", "A", saved) == saved
        assert store._db.execute("SELECT COUNT(*) FROM events WHERE branch='B'").fetchone() == (0,)
        assert store.seen("B", "X") == ['{"seen": 1}']
        assert store.chests("B", "X") == ['{"chest": 1}']
        assert store.patches("B") == ['{"op": "p1"}']
        assert store.intent("B", "X") == '{"goal": "wait"}'
        assert store.fact_clock("B", saved) == (2, 3)

        # Branching off an empty CoW branch inherits through it without unknown-parent warnings.
        caplog.clear()
        assert store.ensure_branch("B_COPY", "B", saved) == saved
        assert not [r for r in caplog.records if "unknown" in r.message]
        assert store._db.execute("SELECT COUNT(*) FROM events WHERE branch='B_COPY'").fetchone() == (0,)
        assert [e.content for e in store.load("B_COPY", "X").entries] == ["Первая башня."]

        # Own writes on B override intent and summary without affecting A.
        b_msg = store.append("B", "X", "assistant", "Ответ в ветке B.")
        assert b_msg == saved + 1
        store.set_intent("B", "X", '{"goal": "trade"}')
        assert store.intent("B", "X") == '{"goal": "trade"}'
        assert store.intent("A", "X") == '{"goal": "wait"}'
        store.add_summary("B", "X", "Кратко о B.", covers=saved)
        mem_b = store.load("B", "X")
        assert mem_b.summary == "Кратко о B." and [e.seq for e in mem_b.entries] == [b_msg]
        assert store.load("A", "X").summary == ""

        # Rewinding past a parent's fork skips the parent slice cleanly.
        assert store.ensure_branch("REWIND", "B", 1) == 1
        assert [e.seq for e in store.load("REWIND", "X").entries] == [1]
        assert store.intent("REWIND", "X") is None

        # A parent_seq ahead of the parent's current head clamps at creation time so later parent
        # writes never leak into the child or collide with the child's own sequence numbers.
        head_a = store.head("A")
        assert store.ensure_branch("CLAMPED", "A", head_a + 100) == head_a
        store.append("A", "X", "user", "Поздняя запись в A.")
        child_seq = store.append("CLAMPED", "X", "user", "Своя запись в CLAMPED.")
        assert child_seq == head_a + 1
        assert [e.content for e in store.load("CLAMPED", "X").entries] == [
            "Первая башня.", "Своя запись в CLAMPED.",
        ]
        assert "Своя запись в CLAMPED." not in [e.content for e in store.load("A", "X").entries]
    finally:
        store.close()


def test_legacy_eager_database_upgrades_and_interoperates_with_cow(tmp_path):
    path = tmp_path / "legacy.sqlite3"
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE branches (
                id TEXT PRIMARY KEY, parent TEXT, parent_seq INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL
            );
            CREATE TABLE events (
                branch TEXT NOT NULL, seq INTEGER NOT NULL, npc TEXT NOT NULL, kind TEXT NOT NULL,
                role TEXT, content TEXT NOT NULL, covers INTEGER, game_time TEXT, created REAL NOT NULL,
                PRIMARY KEY (branch, seq)
            );
            INSERT INTO branches (id, parent, parent_seq, created) VALUES ('A', NULL, 0, 1.0);
            INSERT INTO branches (id, parent, parent_seq, created) VALUES ('B', 'A', 2, 2.0);
            INSERT INTO events VALUES ('A', 1, 'X', 'message', 'user', 'Раз', NULL, NULL, 1.0);
            INSERT INTO events VALUES ('A', 2, 'X', 'message', 'assistant', 'Два', NULL, NULL, 1.1);
            INSERT INTO events VALUES ('A', 3, 'Y', 'message', 'user', 'Три', NULL, NULL, 1.2);
            INSERT INTO events VALUES ('B', 1, 'X', 'message', 'user', 'Раз', NULL, NULL, 1.0);
            INSERT INTO events VALUES ('B', 2, 'X', 'message', 'assistant', 'Два', NULL, NULL, 1.1);
        """)
    store = MemoryStore(path)
    try:
        cols = {row[1] for row in store._db.execute("PRAGMA table_info(branches)").fetchall()}
        assert {"cow", "cow_seq"} <= cols
        assert store._db.execute("SELECT cow FROM branches WHERE id='B'").fetchone() == (0,)
        assert [e.content for e in store.load("B", "X").entries] == ["Раз", "Два"]

        assert store.ensure_branch("C", "B", 2) == 2
        assert store._db.execute("SELECT cow, cow_seq FROM branches WHERE id='C'").fetchone() == (1, 2)
        assert store._db.execute("SELECT COUNT(*) FROM events WHERE branch='C'").fetchone() == (0,)
        assert store.append("C", "Z", "user", "Новое") == 3
        assert [e.content for e in store.load("C", "X").entries] == ["Раз", "Два"]
        assert [e.content for e in store.load("C", "Z").entries] == ["Новое"]
        assert {b.id: (b.head, b.npcs) for b in store.branches()} == {
            "A": (3, 2), "B": (2, 1), "C": (3, 2),
        }
    finally:
        store.close()


async def test_semantic_search_caches_vectors_and_matrix_and_invalidates_on_append():
    store = MemoryStore(":memory:")
    client = _Embeddings()
    try:
        store.ensure_branch("A")
        first = store.append("A", "X", "assistant", "Маг в башне.")
        second = store.append("A", "X", "assistant", "Река у фермы.")
        third = store.append("A", "X", "assistant", "Маг в башне.")  # duplicate text + tie with first
        fourth = store.append("A", "X", "assistant", "Другая башня.")  # tie with first & third
        store.embeddings = client

        found = await store.semantic_search("A", "X", "башня", before_seq=10, limit=2)
        assert [r.seq for r in found] == [third, fourth]
        assert second not in [r.seq for r in found]

        queries: list[str] = []
        store._db.set_trace_callback(queries.append)
        try:
            again = await store.semantic_search("A", "X", "башня", before_seq=10, limit=2)
            assert [r.seq for r in again] == [third, fourth]
            assert queries == []  # served from cached matrix & vectors without SQLite reads
        finally:
            store._db.set_trace_callback(None)

        # Appending inside the searched before_seq window invalidates the cached matrix.
        fifth = store.append("A", "X", "assistant", "Новая башня на скале.")
        if store._embedding_task is not None:
            await store._embedding_task
        assert first < fifth <= 10
        after = await store.semantic_search("A", "X", "башня", before_seq=10, limit=2)
        assert [r.seq for r in after] == [fourth, fifth]
    finally:
        store.close()


async def test_async_file_db_methods_and_non_blocking_semantic_search(tmp_path):
    path = tmp_path / "async_memory.sqlite3"
    client = _Embeddings()
    store = MemoryStore(path, embeddings=client)
    try:
        assert await store.aensure_branch("A") == 0
        s1 = await store.aappend("A", "X", "assistant", "Маг в башне.")
        s2 = await store.aappend("A", "X", "user", "Тихий лес.")
        if store._embedding_task is not None:
            await store._embedding_task
        assert s1 == 1 and s2 == 2
        assert store._db.execute("SELECT COUNT(*) FROM vectors").fetchone() == (2,)

        mem = await store.aload("A", "X")
        assert [e.content for e in mem.entries] == ["Маг в башне.", "Тихий лес."]

        assert await store.aensure_branch("B", "A", s2) == s2
        fact_seq = store.add_fact(
            "B",
            json.dumps({
                "fact": "feat", "id": "f1", "title": "T", "text": "X",
                "category": "gold", "chapter": 1, "day": 1,
            }),
        )
        assert await store.afacts_since("B", 0) == [(fact_seq, store.facts("B")[0])]
        assert [seq for seq, _, _ in await store.afeat_facts("B")] == [fact_seq]

        ticks = 0

        async def ticker() -> None:
            nonlocal ticks
            for _ in range(3):
                ticks += 1
                await asyncio.sleep(0)

        found, _ = await asyncio.gather(
            store.semantic_search("B", "X", "башня", before_seq=s2, limit=1),
            ticker(),
        )
        assert [r.seq for r in found] == [s1]
        assert ticks == 3
    finally:
        store.close()
