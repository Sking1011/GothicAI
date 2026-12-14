"""How much of the hero's insolence an npc takes (docs/xardas-wrath.md): on by default, off with
`serve --no-wrath`.

Temper configurations are data-driven via `WorldPack.wraths` (`ai/wraths.json` in a game/mod pack, or
`gamedata/wraths.json` for the built-in Gothic II default). The conversational model judges each insult
with `take_offense`; the code tracks the scales and triggers `raise_dead` when patience runs out.
"""

from __future__ import annotations

import asyncio
import logging
import stat
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Any

from .game import GameError, GameLink
from .journal import Journal
from .llm import Tool, ToolCall
from .protocol import EndCard, Snapshot
from .turn import ToolOutcome
from .worldpack import WorldPack, default_wraths

if TYPE_CHECKING:
    from .dialogue import Conversation, DialogueManager

log = logging.getLogger(__name__)

TAKE_OFFENSE = "take_offense"
ASSETS = Path(__file__).parent / "assets"

LAST_WORD = (
    "Чаша твоего терпения переполнена: сейчас ты убьёшь его своей магией и поднимешь из мёртвых — пусть "
    "служит тебе скелетом. Скажи одну короткую фразу, последнюю, что он услышит, и больше ничего."
)


@dataclass(frozen=True)
class Temper:
    patience: int  # points of insult it takes; the next that reaches it tips the scales
    unforgivable: str  # what tips them at once, as the npc sees it
    spell: str  # what it kills with
    card: EndCard  # the picture the game ends on
    last_word: str = LAST_WORD


def _is_unsafe_card_image_path(raw: str) -> bool:
    if not raw or "\x00" in raw:
        return True
    if raw.startswith(("/", "\\")):
        return True
    if len(raw) >= 2 and raw[1] == ":" and raw[0].isalpha():
        return True
    normalized = raw.replace("\\", "/")
    posix = PurePosixPath(normalized)
    if posix.is_absolute():
        return True
    return any(part in ("", ".", "..") for part in posix.parts)


def _approved_asset_roots(
    asset_root: Path | None,
    extra_roots: Sequence[Path] = (),
) -> list[Path]:
    roots: list[Path] = []
    seen: set[Path] = set()

    def _add(root: Path) -> None:
        try:
            resolved = root.resolve(strict=False)
        except OSError:
            return
        if resolved not in seen and resolved.is_dir():
            seen.add(resolved)
            roots.append(resolved)

    def _add_pack_root(base: Path) -> None:
        _add(base)
        _add(base / "assets")
        if base.name == "ai":
            _add(base.parent / "assets")

    for overlay in reversed(extra_roots):
        _add_pack_root(overlay)
    if asset_root is not None:
        _add_pack_root(asset_root)
    _add(ASSETS)
    return roots


def _resolve_card_image(
    raw_image: str,
    asset_root: Path | None,
    *,
    extra_roots: Sequence[Path] = (),
) -> str:
    raw = raw_image.strip()
    if not raw:
        return ""
    if _is_unsafe_card_image_path(raw):
        log.warning("wrath: rejecting unsafe card image path %r", raw_image)
        return ""
    rel = PurePosixPath(raw.replace("\\", "/"))
    for root in _approved_asset_roots(asset_root, extra_roots):
        try:
            candidate = root.joinpath(*rel.parts).resolve(strict=True)
        except OSError:
            continue
        if not candidate.is_relative_to(root):
            log.warning("wrath: rejecting card image escaping root %s: %r", root, raw_image)
            continue
        try:
            st = candidate.stat()
        except OSError:
            continue
        if stat.S_ISREG(st.st_mode):
            return str(candidate)
    log.warning("wrath: card image %r not found inside approved asset roots", raw_image)
    return ""


def parse_tempers(
    raw: Mapping[str, Mapping[str, Any]] | None,
    *,
    asset_root: Path | None = None,
    extra_roots: Sequence[Path] = (),
) -> dict[str, Temper]:
    if not raw:
        return {}
    out: dict[str, Temper] = {}
    for npc, spec in raw.items():
        if not isinstance(spec, Mapping):
            continue
        card_raw = spec.get("card") or {}
        if not isinstance(card_raw, Mapping):
            card_raw = {}
        card = EndCard(
            image=_resolve_card_image(
                str(card_raw.get("image", "")),
                asset_root,
                extra_roots=extra_roots,
            ),
            title=str(card_raw.get("title", "")),
            text=str(card_raw.get("text", "")),
        )
        out[str(npc).upper()] = Temper(
            patience=max(1, int(spec.get("patience", 5))),
            unforgivable=str(spec.get("unforgivable", "")),
            spell=str(spec.get("spell", "")),
            card=card,
            last_word=str(spec.get("last_word") or LAST_WORD),
        )
    return out


TEMPERS: dict[str, Temper] = parse_tempers(default_wraths())

TOOL = Tool(
    TAKE_OFFENSE,
    "Герой тебя оскорбил, унизил или нагло тебе дерзит — отметь это. severity: 1 — дерзость, грубость; "
    "2 — оскорбление; 3 — тяжкое оскорбление, издёвка над тем, что тебе дорого. unforgivable: true, если он "
    "задел то, чего ты не прощаешь никому (это сказано в обстановке). Не отмечай спор, несогласие, шутку "
    "без злобы или грубость, на которую ты сам его вызвал. Терпение твоё не бесконечно: сколько его осталось "
    "— в обстановке. Когда оно кончится, ты ответишь не словами — это сделает игра; не обещай этого заранее.",
    {
        "type": "object",
        "properties": {
            "severity": {"type": "integer", "description": "1, 2 или 3"},
            "unforgivable": {"type": "boolean", "description": "задел то, чего ты не прощаешь"},
            "what": {"type": "string", "description": "чем он тебя задел, коротко"},
        },
        "required": ["severity", "unforgivable", "what"],
        "additionalProperties": False,
    },
)


@dataclass
class Scales:
    """What one npc took from the hero on a save branch."""

    took: int = 0
    insults: list[str] = field(default_factory=list)
    tipped: bool = False


class Wrath:
    """A TurnExtension: the scales of the npc's patience, its tool, and its answer when they tip."""

    def __init__(
        self,
        link: GameLink,
        dialogue: DialogueManager,
        *,
        journal: Journal | None = None,
        world_pack: WorldPack | None = None,
        tempers: Mapping[str, Temper] | None = None,
    ) -> None:
        self.link = link
        self.dialogue = dialogue
        self.journal = journal or dialogue.journal
        if tempers is not None:
            self.tempers: dict[str, Temper] = {k.upper(): v for k, v in tempers.items()}
        elif world_pack is not None:
            self.tempers = parse_tempers(
                world_pack.wraths,
                asset_root=world_pack.root,
                extra_roots=world_pack.overlays,
            )
        else:
            self.tempers = dict(TEMPERS)
        self.scales: dict[tuple[str | None, str], Scales] = {}

    def of(self, npc: str) -> Scales:
        return self.scales.setdefault((self.dialogue.branch, npc.upper()), Scales())

    # --- the conversation (TurnExtension) ------------------------------------------------------

    async def prepare(self, npc: str) -> None:
        pass

    def situation(self, npc: str) -> str | None:
        temper = self.tempers.get(npc.upper())
        if temper is None:
            return None
        s = self.of(npc)
        if s.tipped:
            return None
        left = max(0, temper.patience - s.took)
        lines = [
            f"Твоё терпение к дерзостям героя: осталось {left} из {temper.patience}. Каждую его дерзость "
            f"отмечай вызовом {TAKE_OFFENSE}: иначе игра не узнает, что он тебя задел."
        ]
        if s.insults:
            lines.append(f"- он уже задел тебя: {'; '.join(s.insults)}")
        if 0 < left <= 2:
            lines.append("- ты на пределе: ещё одна дерзость — и ты ответишь не словами")
        if temper.unforgivable:
            lines.append(
                f"- {temper.unforgivable}: этого ты не прощаешь никому. Задел хоть словом — вызови "
                f"{TAKE_OFFENSE} с unforgivable=true, и разговор на этом кончится"
            )
        return "\n".join(lines)

    all_tools: tuple[Tool, ...] = (TOOL,)

    def tools(self, npc: str) -> list[Tool]:
        if npc.upper() not in self.tempers or self.of(npc).tipped:
            return []
        return [TOOL]

    async def handle(
        self, dialogue: DialogueManager, conv: Conversation, call: ToolCall, snap: Snapshot | None
    ) -> ToolOutcome | None:
        if call.name != TAKE_OFFENSE:
            return None
        temper = self.tempers.get(conv.npc.upper())
        if temper is None:
            return ToolOutcome("Тебе нечего отмечать", "rejected")
        s = self.of(conv.npc)
        if s.tipped:
            return ToolOutcome("Ты уже ответил ему", "ignored")
        severity = min(3, max(1, int(call.arguments.get("severity", 1))))
        unforgivable = bool(call.arguments.get("unforgivable")) and bool(temper.unforgivable)
        what = str(call.arguments.get("what", "")).strip()
        s.took += temper.patience if unforgivable else severity
        if what:
            s.insults.append(what)
        self.journal.add(
            "offense",
            npc=conv.npc,
            name=conv.persona.name,
            severity=severity,
            unforgivable=unforgivable,
            what=what,
            took=s.took,
            patience=temper.patience,
        )
        log.info(
            "%s takes offense (%d%s): %s; %d of %d",
            conv.npc,
            severity,
            ", unforgivable" if unforgivable else "",
            what,
            s.took,
            temper.patience,
        )
        if s.took < temper.patience:
            return ToolOutcome(
                f"Терпения осталось {temper.patience - s.took} из {temper.patience}", "accepted"
            )
        s.tipped = True
        dialogue.change_intent(
            conv.npc, conv.persona.name, attitude="hostile", agenda="punish the hero for his insolence"
        )
        self._answer(conv, temper)
        return ToolOutcome(temper.last_word or LAST_WORD, "read")

    def _answer(self, conv: Conversation, temper: Temper) -> None:
        """Once the npc has said all of this turn: the game's raise_dead."""
        reply = conv.reply

        async def run() -> None:
            if reply is not None and reply is not asyncio.current_task():
                await asyncio.wait({reply})
            if conv.voice is not None:
                await conv.voice.join()
            try:
                await self.link.raise_dead(conv.npc, temper.card, temper.spell)
            except (GameError, TimeoutError) as err:
                log.warning("%s: raise_dead: %s", conv.npc, err)
                return
            self.journal.add("raise_dead", npc=conv.npc, name=conv.persona.name, spell=temper.spell)
            self.dialogue.remember(
                conv.npc,
                conv.persona.name,
                "Ты убил героя за его дерзость и поднял его из мёртвых скелетом — теперь он служит тебе",
            )

        task = asyncio.create_task(run())
        conv.actions.add(task)
        task.add_done_callback(conv.actions.discard)


PatronWrathService = Wrath
