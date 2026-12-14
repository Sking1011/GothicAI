"""Modkit Phase 3 + M8e ModDesk v2 projection on the AI server.

Listens to `mod_catalog`, `mod_fact`, `session` and `saved` from the game bridge (protocol v66)
and exposes an active `TurnExtension`:
- projects modded items, quests, reputations and facts into NPC context;
- loads mod-declared conversational tools from `WorldPack.mod_tools` (`<game|mod>/ai/tools.json`),
  offers them to matching NPCs via `tools(npc)` and executes declarative effects (facts, quests,
  reputation deltas, intent updates, memory notes, item transfers) or custom callbacks via `handle(...)`
  with full save-branch checkpoint/rewind support.
"""

from __future__ import annotations

import copy
import inspect
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from .llm import Tool, ToolCall
from .protocol import (
    GameMessage,
    InventoryItem,
    ModCatalog,
    ModFact,
    ModFactEntry,
    ModFactionSnap,
    ModInfoSnap,
    ModItemDefSnap,
    ModQuestSnap,
    ModRecipeDefSnap,
    Saved,
    Session,
    Snapshot,
)
from .turn import ToolOutcome

if TYPE_CHECKING:
    from .dialogue import Conversation, DialogueManager
    from .game import GameLink
    from .journal import Journal
    from .worldpack import WorldPack

log = logging.getLogger("gothic_ai.modkit")

_MAX_FACTS = 256


class _SafeFormatDict(dict[str, Any]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _render_template(template: str, ctx: Mapping[str, Any]) -> str:
    if not template or "{" not in template:
        return template
    return template.format_map(_SafeFormatDict(ctx))


@dataclass(frozen=True)
class ModToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    npcs: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    effects: tuple[dict[str, Any], ...] = ()
    response: str = "Done."
    once: bool = False
    mod: str = ""

    def to_tool(self) -> Tool:
        return Tool(self.name, self.description, copy.deepcopy(self.parameters))


def parse_mod_tools(raw_tools: Sequence[Mapping[str, Any]] | None) -> dict[str, ModToolSpec]:
    if not raw_tools:
        return {}
    out: dict[str, ModToolSpec] = {}
    for raw in raw_tools:
        if not isinstance(raw, Mapping):
            continue
        name = str(raw.get("name", "")).strip()
        if not name:
            continue
        desc = str(raw.get("description", "")).strip() or f"Mod action {name}"
        params_raw = raw.get("parameters")
        if isinstance(params_raw, Mapping):
            params = copy.deepcopy(dict(params_raw))
        else:
            params = {"type": "object", "properties": {}, "additionalProperties": False}
        npcs = tuple(str(n).upper() for n in (raw.get("npcs") or ()) if str(n).strip())
        tags = tuple(str(t) for t in (raw.get("tags") or ()) if str(t).strip())
        effects_raw = raw.get("effects") or ()
        effects = tuple(copy.deepcopy(dict(e)) for e in effects_raw if isinstance(e, Mapping))
        out[name] = ModToolSpec(
            name=name,
            description=desc,
            parameters=params,
            npcs=npcs,
            tags=tags,
            effects=effects,
            response=str(raw.get("response") or "Done."),
            once=bool(raw.get("once", False)),
            mod=str(raw.get("mod", "")),
        )
    return out


@dataclass
class _BranchSnapshot:
    quests: dict[str, ModQuestSnap] = field(default_factory=dict)
    factions: dict[str, ModFactionSnap] = field(default_factory=dict)
    facts: list[ModFactEntry] = field(default_factory=list)
    used_once: set[tuple[str, str]] = field(default_factory=set)


def _format_item_props(item: InventoryItem) -> str:
    parts: list[str] = []
    if item.props is not None:
        if item.props.quality is not None:
            parts.append(f"качество {round(item.props.quality * 100)}%")
        if item.props.temperature is not None:
            parts.append(f"температура {round(item.props.temperature)}°")
        if item.props.durability is not None and item.props.max_durability:
            parts.append(f"прочность {round(item.props.durability)}/{round(item.props.max_durability)}")
    if item.equipped:
        parts.append("экипировано")
    return ", ".join(parts)


ToolCallCallback = Callable[
    [ModToolSpec, "DialogueManager", "Conversation", ToolCall, Snapshot | None],
    ToolOutcome | None | Awaitable[ToolOutcome | None],
]


class ModDesk:
    """TurnExtension projecting active Modkit catalog, quests, reputation, facts, and mod tools."""

    def __init__(
        self,
        link: GameLink,
        *,
        world_pack: WorldPack | None = None,
        tools: Sequence[Mapping[str, Any]] | None = None,
        journal: Journal | None = None,
        on_tool_call: ToolCallCallback | None = None,
    ) -> None:
        self.link = link
        self.journal = journal
        self.on_tool_call = on_tool_call
        self.mods: dict[str, ModInfoSnap] = {}
        self.items: dict[str, ModItemDefSnap] = {}
        self.recipes: dict[str, ModRecipeDefSnap] = {}
        self.quests: dict[str, ModQuestSnap] = {}
        self.factions: dict[str, ModFactionSnap] = {}
        self.facts: list[ModFactEntry] = []
        self._used_once: set[tuple[str, str]] = set()
        self._checkpoints: dict[tuple[str, int], _BranchSnapshot] = {}

        raw_tools: Sequence[Mapping[str, Any]] = (
            tools if tools is not None else (world_pack.mod_tools if world_pack is not None else ())
        )
        self._tool_specs: dict[str, ModToolSpec] = parse_mod_tools(raw_tools)
        self.all_tools: tuple[Tool, ...] = tuple(spec.to_tool() for spec in self._tool_specs.values())
        link.listeners.append(self.on_message)

    def on_message(self, msg: GameMessage) -> None:
        match msg:
            case ModCatalog():
                self._apply_catalog(msg)
            case ModFact():
                self._record_fact(
                    ModFactEntry(
                        fact_id=msg.fact_id,
                        mod=msg.mod,
                        scope=msg.scope,
                        subject=msg.subject,
                        text=msg.text,
                        tags=list(msg.tags),
                        t=msg.t,
                    )
                )
            case Saved():
                self._checkpoints[(msg.branch, msg.seq)] = _BranchSnapshot(
                    quests=copy.deepcopy(self.quests),
                    factions=copy.deepcopy(self.factions),
                    facts=list(self.facts),
                    used_once=set(self._used_once),
                )
            case Session():
                if msg.parent is not None:
                    snap = self._checkpoints.get((msg.parent, msg.parent_seq))
                    if snap is not None:
                        self.quests = copy.deepcopy(snap.quests)
                        self.factions = copy.deepcopy(snap.factions)
                        self.facts = list(snap.facts)
                        self._used_once = set(snap.used_once)
                    else:
                        self.quests.clear()
                        self.factions.clear()
                        self.facts.clear()
                        self._used_once.clear()
                elif msg.reason != "connect":
                    self.quests.clear()
                    self.factions.clear()
                    self.facts.clear()
                    self._used_once.clear()

    def _apply_catalog(self, cat: ModCatalog) -> None:
        self.mods = {m.id: m for m in cat.mods}
        self.items = {it.id: it for it in cat.items}
        self.recipes = {r.id: r for r in cat.recipes}
        self.quests = {q.id: q for q in cat.quests}
        self.factions = {f.id: f for f in cat.factions}
        self.facts = list(cat.facts[-_MAX_FACTS:])
        log.info(
            "mod_catalog: %d mod(s), %d item(s), %d recipe(s), %d quest(s), %d fact(s)",
            len(self.mods),
            len(self.items),
            len(self.recipes),
            len(self.quests),
            len(self.facts),
        )

    def _record_fact(self, entry: ModFactEntry) -> None:
        for i, existing in enumerate(self.facts):
            if entry.fact_id and existing.fact_id == entry.fact_id:
                self.facts[i] = entry
                return
        self.facts.append(entry)
        if len(self.facts) > _MAX_FACTS:
            del self.facts[: len(self.facts) - _MAX_FACTS]

    def has_data(self) -> bool:
        return bool(self.mods or self.quests or self.facts or self.factions or self._tool_specs)

    def facts_for_npc(self, npc: str) -> list[ModFactEntry]:
        npc_upper = npc.upper()
        out: list[ModFactEntry] = []
        for fact in self.facts:
            scope = fact.scope.lower()
            if scope == "global" or scope == "faction":
                out.append(fact)
            elif scope == "npc" and (not fact.subject or fact.subject.upper() == npc_upper):
                out.append(fact)
        return out

    async def prepare(self, npc: str) -> None:
        return None

    def tools(self, npc: str) -> list[Tool]:
        if not self._tool_specs:
            return []
        npc_upper = npc.upper()
        offered: list[Tool] = []
        for spec in self._tool_specs.values():
            if spec.npcs and npc_upper not in spec.npcs:
                continue
            if spec.once and (npc_upper, spec.name) in self._used_once:
                continue
            offered.append(spec.to_tool())
        return offered

    async def handle(
        self,
        dialogue: DialogueManager,
        conv: Conversation,
        call: ToolCall,
        snap: Snapshot | None,
    ) -> ToolOutcome | None:
        spec = self._tool_specs.get(call.name)
        if spec is None:
            return None
        npc_upper = conv.npc.upper()
        if spec.npcs and npc_upper not in spec.npcs:
            return ToolOutcome("This action is not available to you.", "rejected")
        if spec.once and (npc_upper, spec.name) in self._used_once:
            return ToolOutcome("You already did that.", "ignored")

        if self.on_tool_call is not None:
            result = self.on_tool_call(spec, dialogue, conv, call, snap)
            if inspect.isawaitable(result):
                result = await result
            if result is not None:
                if spec.once and result.status == "accepted":
                    self._used_once.add((npc_upper, spec.name))
                return result

        ctx: dict[str, Any] = {
            "npc": conv.npc,
            "name": conv.persona.name,
            **{str(k): v for k, v in (call.arguments or {}).items()},
        }
        await self._apply_effects(spec, dialogue, conv, ctx, snap)
        if spec.once:
            self._used_once.add((npc_upper, spec.name))
        if self.journal is not None:
            self.journal.add(
                "mod_tool",
                tool=spec.name,
                npc=conv.npc,
                name=conv.persona.name,
                args=dict(call.arguments or {}),
            )
        return ToolOutcome(_render_template(spec.response, ctx), "accepted")

    async def _apply_effects(
        self,
        spec: ModToolSpec,
        dialogue: DialogueManager,
        conv: Conversation,
        ctx: Mapping[str, Any],
        snap: Snapshot | None,
    ) -> None:
        now_t = snap.t if snap is not None else 0
        for eff in spec.effects:
            op = str(eff.get("do", "")).lower()
            if op == "fact":
                text = _render_template(str(eff.get("text", "")), ctx).strip()
                if not text:
                    continue
                fact_id = _render_template(str(eff.get("fact_id", f"{spec.name}:{conv.npc}")), ctx)
                scope = str(eff.get("scope", "global")).lower()
                subject = _render_template(str(eff.get("subject", conv.npc if scope == "npc" else "")), ctx)
                tags = [_render_template(str(t), ctx) for t in (eff.get("tags") or ())]
                self._record_fact(
                    ModFactEntry(
                        fact_id=fact_id,
                        mod=spec.mod or "modkit",
                        scope=scope,
                        subject=subject,
                        text=text,
                        tags=tags,
                        t=now_t,
                    )
                )
            elif op == "quest":
                qid = _render_template(str(eff.get("id", "")), ctx).strip()
                if not qid:
                    continue
                existing = self.quests.get(qid)
                title = _render_template(str(eff.get("title", existing.title if existing else qid)), ctx)
                status = str(eff.get("status", existing.status if existing else "running"))
                summary = _render_template(str(eff.get("summary", existing.summary if existing else "")), ctx)
                entries = list(existing.entries) if existing is not None else []
                entry = _render_template(str(eff.get("entry", "")), ctx).strip()
                if entry:
                    entries.append(entry)
                self.quests[qid] = ModQuestSnap(
                    id=qid, title=title, status=status, summary=summary, entries=entries
                )
            elif op == "reputation":
                fid = _render_template(str(eff.get("faction", "")), ctx).strip()
                if not fid:
                    continue
                delta = int(eff.get("delta", 0))
                existing_f = self.factions.get(fid)
                if existing_f is not None:
                    self.factions[fid] = ModFactionSnap(
                        id=existing_f.id,
                        name=existing_f.name,
                        reputation=existing_f.reputation + delta,
                    )
                else:
                    fname = _render_template(str(eff.get("name", fid)), ctx)
                    self.factions[fid] = ModFactionSnap(id=fid, name=fname, reputation=delta)
            elif op == "intent":
                dialogue.change_intent(
                    conv.npc,
                    conv.persona.name,
                    attitude=eff.get("attitude"),
                    agenda=_render_template(str(eff.get("agenda", "")), ctx) if eff.get("agenda") else None,
                )
            elif op == "remember":
                note = _render_template(str(eff.get("text", "")), ctx).strip()
                if note:
                    dialogue.remember(conv.npc, conv.persona.name, note)
            elif op == "give_item":
                item = _render_template(str(eff.get("item", "")), ctx).strip()
                count = max(1, int(eff.get("count", 1)))
                give_fn = getattr(self.link, "give_item", None)
                if item and callable(give_fn):
                    res = give_fn(conv.npc, item, count)
                    if inspect.isawaitable(res):
                        await res

    def situation(self, npc: str) -> str | None:
        lines: list[str] = []

        # 1. Hero's modded / custom-property gear visible in the latest snapshot
        snap = self.link.snapshots.get(npc)
        if snap is not None and snap.player is not None and snap.player.mod_items:
            gear_parts: list[str] = []
            for item in snap.player.mod_items[:8]:
                meta = _format_item_props(item)
                cid = item.canonical_id or item.item
                arch = self.items.get(cid)
                label = item.name or (arch.name if arch else cid)
                if item.count > 1:
                    label = f"{label} ×{item.count}"
                if meta:
                    label = f"{label} ({meta})"
                if arch is not None and arch.description:
                    label = f"{label} — {arch.description}"
                gear_parts.append(label)
            if gear_parts:
                lines.append("Особые предметы героя: " + "; ".join(gear_parts))

        # 2. Active/completed mod quests
        active_quests = [q for q in self.quests.values() if q.status != "none"]
        if active_quests:
            q_parts: list[str] = []
            for q in active_quests[:6]:
                tail = f" — {q.entries[-1]}" if q.entries else (f" — {q.summary}" if q.summary else "")
                q_parts.append(f"«{q.title or q.id}» [{q.status}]{tail}")
            lines.append("Задания модов: " + "; ".join(q_parts))

        # 3. Non-zero faction reputations
        reps = [f for f in self.factions.values() if f.reputation != 0]
        if reps:
            r_parts = [f"{f.name or f.id}: {f.reputation:+d}" for f in reps[:6]]
            lines.append("Репутация героя: " + ", ".join(r_parts))

        # 4. Structured mod facts relevant to this NPC
        npc_facts = self.facts_for_npc(npc)
        if npc_facts:
            lines.append("Известные события: " + " ".join(f.text for f in npc_facts[-8:]))

        return "\n".join(lines) if lines else None

    def recall(self, npc: str, query: str) -> str | None:
        q = query.strip().lower()
        if not q:
            return None
        hits: list[str] = []
        for item in self.items.values():
            hay = " ".join((item.id, item.name, item.description, *item.ai_tags)).lower()
            if q in hay:
                hits.append(f"Предмет {item.name} ({item.id}): {item.description} (цена {item.value})")
        for quest in self.quests.values():
            hay = " ".join((quest.id, quest.title, quest.summary, *quest.entries)).lower()
            if q in hay:
                detail = quest.entries[-1] if quest.entries else quest.summary
                hits.append(f"Задание «{quest.title}» ({quest.status}): {detail}")
        for fact in self.facts_for_npc(npc):
            hay = " ".join((fact.fact_id, fact.text, *fact.tags)).lower()
            if q in hay:
                hits.append(f"Факт: {fact.text}")
        return "\n".join(hits[:6]) if hits else None
