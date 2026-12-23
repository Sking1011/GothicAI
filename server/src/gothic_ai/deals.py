"""Deals with the hero (docs/npc-tools.md, wave 1): the npc offers terms, the player accepts them with a key.

The conversational model proposes (`propose_deal`) what each side gives, once the two have talked it
over. The game shows it in a window that does not take the controls: the hero keeps walking, talking and
fighting. Proposing again in the same conversation changes the terms in that window (a new version): the
two haggle in words. The hero declines with N (the npc hears of it and may offer again); the offer also
goes when the npc withdraws it (`withdraw_deal`) or the conversation is over.

The hero accepts the version he sees (Y). The game sends it only once he has all he gives and the terms
have not changed for a moment; here an older version is not carried out. Then everything changes hands
at once, through the scripts' own giving, all or nothing (`story_effect` with `check`), and it is a fact
of the chronicle.

The terms are what the code can carry out and check (step 2: deals in the story):
- gold and items, either way. The npc gives only what it has. What the hero has, the npc does not see (his
  purse is his): the window marks what he lacks. It asks for his things by the scripts' ids, and it can
  only guess them: a guessed id that is no item is matched against items of the same kind from the NPC's
  story graph that the hero carries (when unique). Else it is told the things of its story;
- the npc forgives a lie of the hero's it knows of (`forgive`): trust.py no longer counts it against his
  word with it, and a storylet of amends for it at it (amends.py) is settled;
- the npc keeps silent about it (`silence`): it no longer passes the rumor on (social.py); whom it told
  already, knows;
- the hero gives later, by a day (`hero_later`): a debt. Paid back in a later deal (`repay`); a debt not paid
  by its day is a broken word (trust.py) and a rumor (social.py);
- past the inventory (contracts.py, docs/contracts.md): experience (`npc_xp`), teaching for the hero's
  learning points (`npc_teach`), the things the npc keeps elsewhere (its stash, in `npc_gives` like the rest);
- a task (`task`: whom to kill, what to bring, by a day or with none) and its reward (`reward`): the code
  pays it when the task is done, the next time the hero talks to the npc;
- the npc leads the hero to a place (`lead`, guide.py): once he says yes, it sets off and he goes after it;
- a meeting (`meet`, meetings.py): where, on which game day and hour, how long the npc waits; the hero gives
  his word to come, and not coming breaks it.
- a bandit's truce (`truce`, parley.py): its gang leaves the hero alone for the agreed game hours,
  unless he gives a new cause for violence.
- a bandit's secret (`secret`, bounty.py): the hero pays for a name or a hideout; the npc may then
  reveal it with `tell_secret`.
"""

from __future__ import annotations

import asyncio
import inspect
import itertools
import logging
import math
import uuid
from collections.abc import Callable, Collection, Coroutine, Mapping
from copy import deepcopy
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Literal

from .chronicle import Chronicle, Fact
from .contracts import (
    GOLD,
    MAX_COUNT,
    MAX_TASK_DAYS,
    MAX_TERMS,
    TEACH_KINDS,
    Contracts,
    Give,
    Reward,
    Stash,
    Task,
    Teach,
    carried,
    parse_kills,
    parse_teach,
    split,
)
from .deal_items import APPRAISE_TOOL, ITEM_LIST, DealItemLookup, appraise_deal, format_appraisal, parse_items
from .deal_text import term
from .game import GameDisconnected, GameError, GameLink
from .gamedata import session_language
from .gates import GateResultUnknown
from .journal import Journal
from .llm import Tool, ToolCall
from .npc_cheat import INTENT_LABELS, breach, decide, hearers, keeps
from .people_knowledge import rumor_subject
from .protocol import (
    ChatStatusCmd,
    DealAccept,
    DealDecline,
    DealHideCmd,
    DealShowCmd,
    DealTerm,
    GameMessage,
    Hello,
    Loading,
    RosterEntry,
    Session,
    Snapshot,
    WorldLoaded,
)
from .purse import Purse, meeting_words
from .talk_text import notice
from .turn import ToolOutcome
from .worldpack import active_currency_item

if TYPE_CHECKING:
    from .bounty import Bounty
    from .characters import Card
    from .crimes import Crimes
    from .dialogue import Conversation, DialogueManager
    from .gates import Gates
    from .guide import Guide, Way
    from .meetings import Meetings, MeetTerm
    from .parley import Parley

log = logging.getLogger(__name__)

PROPOSE_DEAL = "propose_deal"
WITHDRAW_DEAL = "withdraw_deal"
MAX_VOUCH = 200
MAX_DAYS = 10  # the furthest a debt may be due
STORY_ITEMS = 8  # the things of its story an npc is told of, when it asked for one that is not
DEBTS_EVERY_S = 10.0  # how often the debts' days are checked
LIE_KINDS = ("found_out", "caught")
Token = tuple[int, int, str | None, int]


def _link_closed(link: Any) -> bool:
    closed = getattr(link, "closed", None)
    return bool(closed is not None and closed.is_set())


def _world_generation(link: Any) -> int:
    return int(getattr(link, "world_generation", 0) or 0)


async def _wait_stop_or_disconnect(
    link: Any, stop_event: asyncio.Event | None, timeout: float | None
) -> bool:
    """Wait up to `timeout` seconds for stop_event or link.closed; returns True if either fired."""
    waiters: list[asyncio.Future[Any]] = []
    if stop_event is not None:
        waiters.append(asyncio.create_task(stop_event.wait()))
    closed = getattr(link, "closed", None)
    if closed is not None and callable(getattr(closed, "wait", None)):
        wait_call = closed.wait()
        if inspect.isawaitable(wait_call):
            waiters.append(asyncio.ensure_future(wait_call))
    if not waiters:
        if timeout is not None:
            await asyncio.sleep(timeout)
        return False
    try:
        done, pending = await asyncio.wait(waiters, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        return bool(done)
    except asyncio.CancelledError:
        for task in waiters:
            if not task.done():
                task.cancel()
        await asyncio.gather(*waiters, return_exceptions=True)
        raise

_IDS = {"type": "array", "items": {"type": "string"}}
_TEACH = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "what": {"type": "string", "enum": list(TEACH_KINDS)},
            "arg": {"type": "string", "description": "Script constant, empty for circle"},
            "count": {"type": "integer", "description": "Points, percent or circle number, otherwise 1"},
        },
        "required": ["what", "arg", "count"],
        "additionalProperties": False,
    },
}
_KILLS = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "target": {
                "type": "string",
                "description": "Script symbol or name for an individual, GIL_… guild for a group",
            },
            "count": {"type": "integer", "description": "Number to kill, 1 for an individual"},
        },
        "required": ["target", "count"],
        "additionalProperties": False,
    },
}

_COVER_DESCRIPTION = (
    "To cover for the hero if questioned (cover), specify a crime you witnessed (crime), traces from "
    "today or yesterday (day from 'Time: day N'), or what you will say instead (vouch, up to 200 "
    "characters in the game's language). An empty vouch means you saw nothing. Supply at least one "
    "field. A vouch alone covers today. "
)
_TRUCE_DESCRIPTION = (
    "Bandits can offer a truce with their gang for 1–24 game hours. Ask for gold or items in "
    "hero_gives in exchange for truce. The truce starts when the hero accepts. "
)
_GATE_DESCRIPTION = (
    "At your gate post, you can grant passage (let_pass: true) in exchange for gold paid now. "
    "This must be the only exchange. Acceptance collects the gold and grants passage together. "
)
_SECRET_DESCRIPTION = (
    "Sell a secret you know about the hunt for the hero (secret): client_name for the client's name, "
    "client_place for the hideout. Ask for gold now in hero_gives, at or above the price in your "
    "bounty information. Once the hero accepts, reveal the purchased secret with tell_secret. "
)
_SECRETS = ("client_name", "client_place")

PROPOSE_TOOL = Tool(
    PROPOSE_DEAL,
    "Offer the hero a deal. The hero sees the terms and chooses whether to accept. Acceptance "
    "exchanges the items. Call again with revised terms to replace the previous offer. "
    "Before bargaining, check unit prices. Use appraise_deal to price the hero's goods and total "
    "both sides. Account for quantities and give an in-character reason for a discount or gift. "
    "Offer items from your inventory or stash (see the situation) in npc_gives. Ask for the hero's "
    f"items by script ID, using {GOLD} for gold. If unsure of an ID, guess the same kind "
    "(letter/document IDs for letters and books, misc IDs for miscellaneous items). "
    "The game can substitute a "
    "matching item from your quests that the hero carries. You do not know how much the hero has. "
    "Acceptance checks the goods, so you need not inspect them first. "
    "You can forgive a known lie or a deed against you (forgive), or promise silence about a lie "
    "or a deed you witnessed (silence). "
    + _COVER_DESCRIPTION
    + "Lend goods to be repaid by a deadline (hero_later), or accept repayment of an existing debt "
    "(repay). Lie and debt IDs are in the situation. To promise your own goods later, set npc_later "
    f"with items and the first day you will pay (from 'Time: day N', up to {MAX_DAYS} days ahead). "
    "For stolen goods, use the crime:… ID in repay and put all stolen goods or the agreed gold "
    "price in hero_gives to forgive the theft on payment. "
    "Give experience with npc_xp or teach with npc_teach at the cost of the hero's learning points. "
    "For attribute, use ATR_STRENGTH, ATR_DEXTERITY or ATR_MANA_MAX and count in points. For fight, "
    "use NPC_TALENT_1H, NPC_TALENT_2H, NPC_TALENT_BOW or NPC_TALENT_CROSSBOW and count in percent. "
    "For thief, use NPC_TALENT_PICKLOCK, NPC_TALENT_SNEAK, NPC_TALENT_PICKPOCKET or NPC_TALENT_ACROBAT. "
    "For circle, count is the magic circle (1–6). Use SPL_… for rune, POTION_… for alchemy, "
    "WEAPON_… for smith and TROPHY_… for trophy. The deal requires sufficient learning points. "
    "For a task, specify whom to kill by script symbol or name, or a species or group by guild "
    "Use a guild ID from the active world's guild list (for monsters or hostile factions). "
    "Specify any items to bring and a deadline "
    "in days (0 for none). Promise only a reward you can give: the game grants it when the hero "
    "next speaks to you after completing the task. "
    "You can guide the hero (lead), even for free. Once the hero accepts, you lead and the hero "
    "follows. Use a place ID from where or a place name. Guide the hero to public places or your "
    "own places, and only to the entrance of someone else's home. For a meeting (meet), set the "
    "place, game day (from 'Time: day N'), time and how many hours you will wait. The hero promises "
    "to attend, and you go there at the agreed time. "
    + _TRUCE_DESCRIPTION
    + _GATE_DESCRIPTION
    + _SECRET_DESCRIPTION
    + "Agree on the terms in conversation first, then make the offer and tell the hero what you "
    "are offering in the game's language. Use empty lists, zero numbers and empty strings for "
    "unused terms as specified below.",
    {
        "type": "object",
        "properties": {
            "npc_gives": {**ITEM_LIST, "description": "Items you give"},
            "hero_gives": {**ITEM_LIST, "description": "Items the hero gives now"},
            "let_pass": {"type": "boolean", "description": "Grant passage through the gate, otherwise false"},
            "forgive": {
                **_IDS,
                "description": "IDs of known lies or deeds against you that you forgive",
            },
            "silence": {**_IDS, "description": "IDs of lies or witnessed deeds you promise to keep secret"},
            "cover": {
                "type": ["object", "null"],
                "properties": {
                    "crime": {"type": ["string", "null"], "description": "ID of a deed you witnessed"},
                    "day": {
                        "type": ["integer", "null"],
                        "description": "Today or yesterday, using the day in 'Time: day N'",
                    },
                    "vouch": {
                        "type": ["string", "null"],
                        "description": (
                            "What you will say in the game's language, up to 200 characters. "
                            "Empty means you saw nothing"
                        ),
                    },
                },
                "required": ["crime", "day", "vouch"],
                "additionalProperties": False,
                "description": "Cover for the hero. Use null for unused fields, or null for no cover",
            },
            "hero_later": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "item": {
                            "type": "string",
                            "description": f"Item script ID, {GOLD} for gold",
                        },
                        "count": {"type": "integer", "description": "Quantity, at least 1"},
                        "days": {"type": "integer", "description": f"Days until due, 1–{MAX_DAYS}"},
                    },
                    "required": ["item", "count", "days"],
                    "additionalProperties": False,
                },
                "description": "Goods the hero owes you by the deadline",
            },
            "npc_later": {
                "type": ["object", "null"],
                "properties": {
                    "items": {**ITEM_LIST, "description": "Items you will give the hero later"},
                    "day": {"type": "integer", "description": "First game day you will pay, counting from 1"},
                },
                "required": ["items", "day"],
                "additionalProperties": False,
                "description": f"Your deferred payment, at most {MAX_DAYS} days ahead. Use null for none",
            },
            "repay": {
                **_IDS,
                "description": "Debt IDs the hero repays now. Amounts owed are included automatically. "
                "Do not repeat them in hero_gives. For theft, use the crime:… ID and put the stolen "
                "items or agreed gold price in hero_gives to forgive the theft",
            },
            "npc_xp": {"type": "integer", "description": "Experience you grant now, 0 for none"},
            "npc_teach": {**_TEACH, "description": "Skills you teach now using the hero's learning points"},
            "task": {
                "type": "object",
                "properties": {
                    "kill": {**_KILLS, "description": "Targets the hero must kill"},
                    "bring": {**ITEM_LIST, "description": "Items the hero must bring you"},
                    "days": {"type": "integer", "description": "Deadline in days, 0 for none"},
                },
                "required": ["kill", "bring", "days"],
                "additionalProperties": False,
                "description": "Task for the hero. Use empty lists for no task",
            },
            "reward": {
                "type": "object",
                "properties": {
                    "npc_gives": {**ITEM_LIST, "description": "Items you will give"},
                    "xp": {"type": "integer", "description": "Experience, 0 for none"},
                    "teach": {**_TEACH, "description": "Skills you will teach"},
                },
                "required": ["npc_gives", "xp", "teach"],
                "additionalProperties": False,
                "description": "Reward for completing the task. Leave empty if there is no task",
            },
            "lead": {
                "type": "string",
                "description": "Place ID or name where you will guide the hero, empty for none",
            },
            "meet": {
                "type": "object",
                "properties": {
                    "where": {
                        "type": "string",
                        "description": "Place ID or name, empty for no meeting",
                    },
                    "day": {"type": "integer", "description": "Game day from 'Time: day N'"},
                    "hour": {"type": "integer", "description": "Hour, 0–23"},
                    "minute": {"type": "integer", "description": "Minute, 0–59"},
                    "hours": {"type": "integer", "description": "Hours to wait there, 1–4"},
                },
                "required": ["where", "day", "hour", "minute", "hours"],
                "additionalProperties": False,
                "description": "Meeting with the hero. For no meeting, leave where empty and use zeros",
            },
            "truce": {
                "type": ["object", "null"],
                "properties": {"hours": {"type": "integer", "minimum": 1, "maximum": 24}},
                "required": ["hours"],
                "additionalProperties": False,
                "description": "Bandits only: truce with your gang for 1–24 game hours. Otherwise null",
            },
            "secret": {
                "type": "string",
                "enum": ["", *_SECRETS],
                "description": "Secret to sell, empty for none",
            },
        },
        "required": [
            "npc_gives",
            "hero_gives",
            "let_pass",
            "forgive",
            "silence",
            "cover",
            "hero_later",
            "npc_later",
            "repay",
            "npc_xp",
            "npc_teach",
            "task",
            "reward",
            "lead",
            "meet",
            "truce",
            "secret",
        ],
        "additionalProperties": False,
    },
)

_NO_COVER_PARAMETERS = deepcopy(PROPOSE_TOOL.parameters)
del _NO_COVER_PARAMETERS["properties"]["cover"]
_NO_COVER_PARAMETERS["required"].remove("cover")
NO_COVER_TOOL = Tool(
    PROPOSE_DEAL, PROPOSE_TOOL.description.replace(_COVER_DESCRIPTION, ""), _NO_COVER_PARAMETERS
)

_NO_GATES_PARAMETERS = deepcopy(PROPOSE_TOOL.parameters)
del _NO_GATES_PARAMETERS["properties"]["let_pass"]
_NO_GATES_PARAMETERS["required"].remove("let_pass")
NO_GATES_TOOL = Tool(
    PROPOSE_DEAL, PROPOSE_TOOL.description.replace(_GATE_DESCRIPTION, ""), _NO_GATES_PARAMETERS
)
_NO_COVER_NO_GATES_PARAMETERS = deepcopy(_NO_GATES_PARAMETERS)
del _NO_COVER_NO_GATES_PARAMETERS["properties"]["cover"]
_NO_COVER_NO_GATES_PARAMETERS["required"].remove("cover")
NO_COVER_NO_GATES_TOOL = Tool(
    PROPOSE_DEAL, NO_GATES_TOOL.description.replace(_COVER_DESCRIPTION, ""), _NO_COVER_NO_GATES_PARAMETERS
)

_NO_TRUCE_TOOLS = {}
for _tool in (PROPOSE_TOOL, NO_COVER_TOOL, NO_GATES_TOOL, NO_COVER_NO_GATES_TOOL):
    _parameters = deepcopy(_tool.parameters)
    del _parameters["properties"]["truce"]
    _parameters["required"].remove("truce")
    _NO_TRUCE_TOOLS[_tool.description] = Tool(
        PROPOSE_DEAL, _tool.description.replace(_TRUCE_DESCRIPTION, ""), _parameters
    )

_NO_SECRET_TOOLS = {}
for _tool in (
    PROPOSE_TOOL, NO_COVER_TOOL, NO_GATES_TOOL, NO_COVER_NO_GATES_TOOL, *_NO_TRUCE_TOOLS.values()
):
    _parameters = deepcopy(_tool.parameters)
    del _parameters["properties"]["secret"]
    _parameters["required"].remove("secret")
    _NO_SECRET_TOOLS[_tool.description] = Tool(
        PROPOSE_DEAL, _tool.description.replace(_SECRET_DESCRIPTION, ""), _parameters
    )

WITHDRAW_TOOL = Tool(
    WITHDRAW_DEAL,
    "Withdraw your offer if you change your mind or the conversation moves on.",
    {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
)


# how the conversation ended, for the npc's memory of an offer not taken
ENDED = {
    "npc": "You ended the conversation before the hero accepted",
    "switched": "The hero turned to someone else without accepting",
    "gone": "The conversation ended before the hero accepted",
    "walked_away": "The hero walked away without accepting",
}


@dataclass(frozen=True)
class LieRef:
    """A lie of the hero's an npc knows of: lied to it, or heard of (the key of amends.Lie, social.Rumor)."""

    key: str  # kind:about:quest
    title: str
    about: str  # the one lied to
    about_name: str
    said: bool = False  # caught: the title is his own words, seen to be false (sightings.py), not a quest

    def words(self, npc: str) -> str:
        """What the hero did, to the npc's face."""
        whom = "you" if self.about == npc else self.about_name
        if self.key.startswith("found_out:"):
            return f"deceived {whom} by taking the reward for “{self.title}” without doing the work"
        if self.said:
            return f"lied to {whom} by saying “{self.title}”"
        return f"lied to {whom} about completing “{self.title}”"


@dataclass(frozen=True)
class CrimeRef:
    """A chronicle deed the npc really knows, referenced like a lie in the same deal window."""

    key: str  # crime:<id>, never a model-created deed
    title: str
    victim: str
    kind: str
    degree: str
    items: tuple[tuple[str, int], ...] = ()

    window_title: str = ""

    def display_title(self, lang: str) -> str:
        return self.title if lang == "en" else self.window_title or self.title

    @property
    def crime(self) -> str:
        return self.key.removeprefix("crime:")


def _amends(ref: LieRef | CrimeRef, lang: str, *, silence: bool = False) -> str:
    action = "silence" if silence else "forgive"
    kind = "crime" if isinstance(ref, CrimeRef) else "lie"
    title = ref.display_title(lang) if isinstance(ref, CrimeRef) else ref.title
    return term(f"{action}_{kind}", lang, title)


@dataclass(frozen=True)
class Cover:
    crime: CrimeRef | None = None
    day: int | None = None  # internal game day, 0-based
    vouch: str | None = None

    def text(self, lang: str = "en") -> str:
        parts = []
        if self.crime is not None:
            parts.append(term("deed", lang, self.crime.display_title(lang)))
        if self.day is not None:
            parts.append(term("day", lang, self.day + 1))
        parts.append(term("vouch", lang, self.vouch) if self.vouch else term("saw_nothing", lang))
        return "; ".join(parts)

    def fact(self) -> dict[str, Any]:
        return {
            **({"crime": self.crime.crime} if self.crime is not None else {}),
            **({"day": self.day} if self.day is not None else {}),
            **({"vouch": self.vouch} if self.vouch is not None else {}),
        }


@dataclass(frozen=True)
class Later:
    """What the hero gives later: a debt, due by the end of a game day (0-based, as the game counts)."""

    give: Give
    due: int

    def text(self, lang: str = "en", labels: Mapping[str, str] | None = None) -> str:
        return f"{self.give.text(lang, labels)} — {term('due', lang, self.due + 1)}"


@dataclass
class NpcLater:
    gives: tuple[Give, ...]
    day: int
    deal: str = ""
    npc: str = ""
    name: str = ""
    paid: bool = False
    missing: str = ""
    unsure: bool = False  # the game did not answer the handover: it may still run it, so it is not sent again

    def text(self, lang: str = "en", labels: Mapping[str, str] | None = None) -> str:
        return f"{_list(self.gives, lang, labels)}, {term('from_day', lang, self.day + 1)}"

    def fact(self) -> dict[str, Any]:
        return {"items": [g.fact() for g in self.gives], "day": self.day}


@dataclass
class Debt:
    id: str
    npc: str
    name: str
    give: Give
    due: int
    paid: bool = False
    broken: bool = False

    def what(self) -> str:
        return f"{self.give.text()} by the end of day {self.due + 1}"


DealState = Literal["open", "accepting", "unknown", "done", "withdrawn", "declined", "expired"]


@dataclass
class Deal:
    id: str
    npc: str
    name: str
    version: int
    npc_gives: tuple[Give, ...]
    hero_gives: tuple[Give, ...]
    forgive: tuple[LieRef | CrimeRef, ...] = ()
    silence: tuple[LieRef | CrimeRef, ...] = ()
    later: tuple[Later, ...] = ()
    repay: tuple[Debt, ...] = ()
    xp: int = 0  # the npc gives experience now
    teach: tuple[Teach, ...] = ()  # the npc teaches now, for the hero's learning points
    task: Task | None = None  # the hero takes on a task...
    reward: Reward = field(default_factory=Reward)  # ...the npc pays this when it is done (contracts.py)
    lead: Way | None = None  # it leads him there (guide.py)
    meet: MeetTerm | None = None  # they meet there and then; his word to come (meetings.py)
    crime_repay: tuple[CrimeRef, ...] = ()  # paid amends through hero_gives, no second transfer
    cover: Cover | None = None
    state: DealState = "open"
    npc_later: NpcLater | None = None
    truce: int | None = None  # agreed game hours, only bandits (parley.py)
    let_pass: bool = False
    secret: str = ""
    appraisal: str = ""  # base prices of the items changing hands now, for the NPC

    item_labels: Mapping[str, str] = field(default_factory=dict, repr=False)

    def same(self, other: Deal) -> bool:
        return replace(self, id=other.id, version=other.version, appraisal=other.appraisal) == other

    def gold(self) -> int:
        """What the hero pays in gold now."""
        currency = active_currency_item()
        return sum(g.count for g in (*self.hero_gives, *(d.give for d in self.repay)) if g.item == currency)

    def terms(self) -> str:
        """In the npc's words: what it gives and what the hero gives."""
        offer = self.show("en")
        mine = ", ".join(row.text for row in offer.npc_gives) or "nothing"
        his = ", ".join(row.text for row in offer.hero_gives) or "nothing"
        return f"From you: {mine}. From the hero: {his}"

    def show(self, lang: str | None = None) -> DealShowCmd:
        lang = lang or session_language()
        mine = [g.term(g.text(lang, self.item_labels)) for g in self.npc_gives]
        his = [g.term(g.text(lang, self.item_labels)) for g in self.hero_gives]

        def row(key: str, value: object = "") -> DealTerm:
            return DealTerm(item="", count=0, text=term(key, lang, value))

        for refs, silence in ((self.forgive, False), (self.silence, True)):
            mine.extend(DealTerm(item="", count=0, text=_amends(ref, lang, silence=silence)) for ref in refs)
        if self.cover:
            mine.append(row("cover", self.cover.text(lang)))
        if self.npc_later:
            mine.append(row("later", self.npc_later.text(lang, self.item_labels)))
        if self.let_pass:
            mine.append(row("passage"))
        mine.extend(row("amends", ref.display_title(lang)) for ref in self.crime_repay)
        if self.xp:
            mine.append(row("xp", self.xp))
        mine.extend(row("teach", t.text(lang)) for t in self.teach)
        if self.task:
            mine.extend(row("reward", part) for part in self.reward.parts(lang, self.item_labels))
        if self.lead:
            mine.append(row("lead", self.lead.title(lang)))
        if self.truce is not None:
            mine.append(row("truce", self.truce))
        if self.secret:
            mine.append(row("secret", term(self.secret, lang)))
        his.extend(d.give.term(term("debt", lang, d.give.text(lang, self.item_labels))) for d in self.repay)
        his.extend(row("deferred", x.text(lang, self.item_labels)) for x in self.later)
        if self.task:
            his.extend(row("task", part) for part in self.task.parts(lang, self.item_labels))
            his.append(row("deadline", self.task.when(lang)))
        if self.meet:
            his.append(row("meet", self.meet.text(lang)))
        return DealShowCmd(deal=self.id, version=self.version, npc=self.npc, npc_gives=mine, hero_gives=his)

    def effects(self) -> list[dict[str, Any]]:
        """Teaching first (the check has counted his learning points), the hero's things, the npc's (out of
        its stash first), experience last."""
        out = [t.effect() for t in self.teach]
        out += [g.effect("self") for g in self.hero_gives] + [d.give.effect("self") for d in self.repay]
        for g in self.npc_gives:
            out += g.effects("hero")
        if self.xp:
            out.append({"do": "xp", "amount": self.xp})
        return out


def _tool_for_currency(tool: Tool, currency: str) -> Tool:
    if currency == GOLD:
        return tool
    params = deepcopy(tool.parameters)
    try:
        item_prop = params["properties"]["hero_later"]["items"]["properties"]["item"]
        item_prop["description"] = f"Item script ID, {currency} for gold"
    except (KeyError, TypeError):
        pass
    return Tool(
        tool.name,
        tool.description.replace(f"using {GOLD} for gold", f"using {currency} for gold"),
        params,
    )


class Deals:
    """The deals npc's offer the hero in conversation: a TurnExtension, what the window answers, and the
    hero's debts."""

    _world_generation: int = 0
    _loading: bool = False
    _closed: bool = False
    _seen_world_gen: int = 0
    _stop_event: asyncio.Event | None = None
    _world_invalidated: asyncio.Event | None = None
    _pending_uncertain: dict[str, str] | None = None
    _load_epoch: int = 0
    _accept_tasks: set[asyncio.Task[Any]] | None = None
    _pending_accept_ids: dict[str, str | None] | None = None
    _paying_in_flight: set[str] | None = None

    def __init__(
        self,
        link: GameLink,
        dialogue: DialogueManager,
        chronicle: Chronicle,
        *,
        journal: Journal | None = None,
        names: Callable[[str], str | None] | None = None,
        item_labels: Mapping[str, str] | None = None,
        things: Callable[[str], Collection[str]] | None = None,
        crimes: Crimes | None = None,
        cover: bool = True,
        cards: Mapping[str, Card] | None = None,
        cheat: bool = True,
        parley: Parley | None = None,
        gates: Gates | None = None,
        bounty: Bounty | None = None,
        world_pack: Any = None,
    ) -> None:
        self.link = link
        self.dialogue = dialogue
        self.chronicle = chronicle
        self.journal = journal or dialogue.journal
        self.names = names  # an npc's name -> its symbol, for whom a task is to kill (the character cards)
        self.item_labels = item_labels or {}
        self.things = things  # an npc -> the item ids of its story (StoryGraph.things_of), for a guessed id
        self.crimes = crimes
        self.cover = cover
        self.cards = dialogue.personas.cards if cards is None else cards
        self.cheat = cheat
        self.parley = parley
        self.gates = gates
        self.bounty = bounty
        pack = (
            world_pack
            or getattr(getattr(dialogue, "personas", None), "world_pack", None)
            or getattr(dialogue, "world_pack", None)
        )
        self._killer_guilds = (
            frozenset(pack.meta.killer_guilds)
            if pack is not None
            else frozenset(getattr(dialogue, "killer_guilds", (9,)))
        )
        stash_data = pack.stash if pack is not None else None
        self.chronicle.npc_cheat_enabled = cheat
        self.roster: Callable[[], Mapping[str, RosterEntry]] = dict
        self.stash = Stash(chronicle, labels=self.item_labels, data=stash_data)
        self.purse = Purse(chronicle, data=stash_data)
        # what the npc knows it keeps in its chests (chests.py): a thing it offers may be there
        self.in_chests: Callable[[str], dict[str, tuple[int, str]]] = lambda npc: {}
        # the tasks of the deals and their rewards: a TurnExtension of its own (cli.py)
        self.contracts = Contracts(link, dialogue, chronicle, self.stash, journal=self.journal)
        self.guide: Guide | None = None  # where it may lead the hero, and the way (guide.py)
        self.meetings: Meetings | None = None  # where and when it may meet him, and the meetings
        self.open: dict[str, Deal] = {}  # npc -> its offer, while the conversation lasts
        self.debts: dict[str, Debt] = {}  # by id, of the save branch
        self.npc_later: dict[str, NpcLater] = {}
        self._paying: dict[str, asyncio.Task[bool]] = {}
        self._world_generation = 0
        self.day: int | None = None  # the game day, as last read
        self.on_day: list[Callable[[int], None]] = []  # a new game day (concerns.py: a debt due today)
        self.on_reload: list[Callable[[], None]] = []  # the debts were read again (concerns.py)
        self._ids = itertools.count(1)
        self._background: set[asyncio.Task[Any]] = set()
        self._loaded_branch: str | None = None
        self._pending_uncertain: dict[str, str] = {}
        self._load_epoch = 0
        self._accept_tasks: set[asyncio.Task[Any]] = set()
        self._pending_accept_ids: dict[str, str | None] = {}
        self._paying_in_flight: set[str] = set()
        self._loading = False
        self._closed = False
        self._seen_world_gen = _world_generation(link)
        self._stop_event = asyncio.Event()
        self._world_invalidated = asyncio.Event()
        link.listeners.append(self._on_message)
        self._load()

    def _token(self) -> Token:
        link = getattr(self, "link", None)
        chronicle = getattr(self, "chronicle", None)
        branch = getattr(chronicle, "branch", None) if chronicle is not None else None
        session_id = id(getattr(link, "session", None)) if link is not None else 0
        return (self._world_generation, _world_generation(link), branch, session_id)

    def _valid(self, token: Token) -> bool:
        return (
            not self._closed
            and not self._loading
            and not _link_closed(getattr(self, "link", None))
            and token[2] is not None
            and self._token() == token
        )

    def _active_sync(self) -> bool:
        if self._closed or self._loading:
            return False
        link = getattr(self, "link", None)
        if link is not None and _link_closed(link):
            return False
        chronicle = getattr(self, "chronicle", None)
        if chronicle is None or (hasattr(chronicle, "branch") and chronicle.branch is None):
            return False
        return True

    def _can_commit_settled(self, orig_branch: str | None, orig_load_epoch: int) -> bool:
        if self._closed or orig_branch is None or self._load_epoch != orig_load_epoch:
            return False
        chronicle = getattr(self, "chronicle", None)
        return chronicle is not None and getattr(chronicle, "branch", None) == orig_branch

    def _cancel_background(self) -> None:
        current = asyncio.current_task()
        for task in tuple(getattr(self, "_background", ())):
            if task is not current and not task.done() and not task.cancelling():
                task.cancel()

    def _stash_uncertain(self) -> None:
        pending = getattr(self, "_pending_uncertain", None)
        if not isinstance(pending, dict):
            pending = {}
            self._pending_uncertain = pending
        npc_later = getattr(self, "npc_later", None)
        if isinstance(npc_later, dict):
            for key, value in npc_later.items():
                if value.unsure:
                    pending[key] = value.missing
        paying = getattr(self, "_paying", None)
        paying_in_flight = getattr(self, "_paying_in_flight", None)
        if isinstance(paying, dict) and isinstance(npc_later, dict) and paying_in_flight:
            for deal_id in tuple(paying_in_flight):
                task = paying.get(deal_id)
                if (
                    task is not None
                    and not task.done()
                    and (value := npc_later.get(deal_id)) is not None
                    and not value.paid
                ):
                    pending[deal_id] = (
                        value.missing
                        or "the game did not confirm the handover, it may be made: do not give again"
                    )

    def _meeting_lead(self, npc: str, term: MeetTerm) -> int:
        from .meetings import LEAD_MIN, SPARE_MIN, WALK_M_PER_MIN, WAY_LONGER

        snapshots = getattr(getattr(self, "link", None), "snapshots", None) or {}
        here = snapshots.get(npc.upper())
        far_m = math.dist(here.npc.pos, term.way.pos) / 100 if here is not None else 0.0
        walk = math.ceil(far_m * WAY_LONGER / WALK_M_PER_MIN)
        return min(LEAD_MIN[1], max(LEAD_MIN[0], walk + SPARE_MIN))

    def _reset_world(self, *, loading: bool) -> None:
        self._loading = loading
        self._cancel_payments()
        self._seen_world_gen = _world_generation(getattr(self, "link", None))
        prev = getattr(self, "_world_invalidated", None)
        if prev is not None:
            prev.set()
        self._world_invalidated = asyncio.Event()
        self._cancel_background()
        open_deals = getattr(self, "open", None)
        if isinstance(open_deals, dict):
            open_deals.clear()
        self.day = None

    async def _await_while_valid(
        self,
        awaitable: Any,
        token: Token,
        timeout: float | None = None,
        *,
        cancel_target: bool = False,
    ) -> bool:
        if not self._valid(token):
            if inspect.iscoroutine(awaitable):
                awaitable.close()
            elif cancel_target and isinstance(awaitable, asyncio.Future) and not awaitable.done():
                awaitable.cancel()
            return False
        target = asyncio.ensure_future(awaitable)
        waiters: list[asyncio.Future[Any]] = []
        invalidated = getattr(self, "_world_invalidated", None)
        if invalidated is not None:
            waiters.append(asyncio.create_task(invalidated.wait()))
        closed = getattr(getattr(self, "link", None), "closed", None)
        if closed is not None and callable(getattr(closed, "wait", None)):
            wait_call = closed.wait()
            if inspect.isawaitable(wait_call):
                waiters.append(asyncio.ensure_future(wait_call))
        completed: set[asyncio.Future[Any]] = set()
        try:
            completed, _ = await asyncio.wait(
                [target, *waiters],
                timeout=timeout,
                return_when=asyncio.FIRST_COMPLETED,
            )
        finally:
            for task in waiters:
                if not task.done():
                    task.cancel()
            if waiters:
                await asyncio.gather(*waiters, return_exceptions=True)
            if cancel_target and not target.done():
                target.cancel()
                await asyncio.gather(target, return_exceptions=True)
        if target not in completed or not self._valid(token):
            if cancel_target and target in completed and not target.cancelled():
                target.exception()
            return False
        if cancel_target:
            target.result()
        return True

    def _on_message(self, msg: GameMessage) -> None:
        if self._closed:
            return
        match msg:
            case DealAccept():
                if self._active_sync():
                    token = self._token()
                    self._spawn(self.accept(msg.deal, msg.version, token=token), accept=True)
            case DealDecline():
                if self._active_sync():
                    token = self._token()
                    self._spawn(self.decline(msg.deal, msg.version, token=token))
            case Hello():
                self._reset_world(loading=False)
            case Loading():
                self._stash_uncertain()
                self._reset_world(loading=True)
                self.npc_later.clear()
            case Session(branch=branch, reason=reason):
                if reason != "connect" or branch != self._loaded_branch:
                    self._load_epoch += 1
                self._reset_world(loading=False)
                self._load(preserve_uncertain=reason == "connect")
            case WorldLoaded():
                portal = self._loading
                if portal or self._seen_world_gen != _world_generation(getattr(self, "link", None)):
                    self._reset_world(loading=False)
                    if portal and self._active_sync():
                        self._load(preserve_uncertain=True)

    # --- the conversation (TurnExtension) ------------------------------------------------------

    async def prepare(self, npc: str) -> None:
        token = self._token()
        generation = token[0]
        if not self._valid(token):
            return
        pending = [x for x in self.npc_later.values() if x.npc == npc.upper() and not x.paid]
        if not pending:
            return
        day = await _day(self.link)
        if not self._valid(token) or "day" not in day:
            return
        self._set_day(day["day"])
        for later in pending:
            if not self._valid(token):
                return
            if day["day"] < later.day:
                continue
            task = self._paying.get(later.deal)
            if task is None or task.done():
                task = self._paying[later.deal] = asyncio.create_task(
                    self.pay_later(later, day, generation=generation, token=token)
                )
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                current = asyncio.current_task()
                if (current is None or current.cancelling() == 0) and not self._valid(token):
                    return
                raise

    def situation(self, npc: str) -> str | None:
        if not self._active_sync():
            return None
        npc = npc.upper()
        lines = []
        if self.cheat:
            for intent in self.chronicle.facts("npc_intent"):
                if intent.get("npc") == npc and not intent.get("keeps", True):
                    terms = ", ".join(INTENT_LABELS.get(h, h) for h in intent.get("how", ()))
                    lines.append(f"You do not intend to honor these terms of deal {intent['deal']}: {terms}.")
        for later in self.npc_later.values():
            if later.npc != npc or later.paid:
                continue
            if not keeps(self.chronicle, later.deal, "npc_later") and any(
                f.get("deal") == later.deal and f.get("how") == "unpaid"
                for f in self.chronicle.facts("npc_broken")
            ):
                lines.append("[The hero expects the promised goods or money. You decided to withhold them.]")
            else:
                missing = f"; {later.missing}" if later.missing else ""
                lines.append(
                    f"You promised the hero a later payment: {later.text()} ({later.deal}){missing}."
                )
        if (deal := self.open.get(npc)) is not None:
            if deal.state == "unknown":
                lines.append("The outcome of the gate deal is unknown. Do not collect payment again.")
            else:
                lines.append(f"The hero has yet to accept your offer: {deal.terms()}.")
                if deal.appraisal:
                    lines.append(deal.appraisal)
        known, forgiven, silent = self.lies_of(npc)
        open_lies = {k: lie for k, lie in known.items() if k not in forgiven}
        if open_lies:
            lines.append(
                "Known lies: use forgive or silence with a listed ID."
            )
            for k, lie in open_lies.items():
                hushed = " (you already promised silence)" if k in silent else ""
                lines.append(f"- {k}: the hero {lie.words(npc)}{hushed}")
        crimes, forgiven_crimes, silent_crimes = self.crimes_of(npc)
        open_crimes = {k: ref for k, ref in crimes.items() if k not in forgiven_crimes}
        if open_crimes:
            lines.append("Known deeds for a deal (use only these IDs):")
            for key, ref in open_crimes.items():
                terms = []
                if ref.victim == npc:
                    terms.append("forgive")
                    if ref.kind == "theft" and ref.items:
                        terms.append("repay: put the goods or agreed gold price in hero_gives")
                if ref.degree == "seen" and key not in silent_crimes:
                    terms.append("silence")
                if ref.degree == "seen" and self.cover and self.crimes is not None:
                    terms.append("cover")
                if key in silent_crimes:
                    terms.append("you already promised silence")
                if terms:
                    lines.append(f"- {key}: {ref.title}; {'; '.join(terms)}")
        debts = [d for d in self.debts.values() if d.npc == npc and not d.paid]
        if debts:
            lines.append("The hero's debts to you (use repay with the ID):")
            for d in debts:
                state = " — overdue, the hero broke his word" if d.broken else ""
                lines.append(f"- {d.id}: {d.what()}{state}")
        return "\n".join(lines) or None

    @property
    def all_tools(self) -> tuple[Tool, ...]:
        if self.gates is not None:
            # The offered schema depends on whether this npc is at its gate post.
            return (APPRAISE_TOOL, WITHDRAW_TOOL)
        tool = NO_GATES_TOOL if self.cover and self.crimes is not None else NO_COVER_NO_GATES_TOOL
        if self.parley is None:
            tool = _NO_TRUCE_TOOLS[tool.description]
        if self.bounty is None:
            tool = _NO_SECRET_TOOLS[tool.description]
        return (tool, APPRAISE_TOOL, WITHDRAW_TOOL)

    def tools(self, npc: str) -> list[Tool]:
        if not self._active_sync():
            return []
        if (deal := self.open.get(npc.upper())) is not None and deal.state == "unknown":
            return []
        if self.gates is not None and self.gates.on_post(npc):
            tool = PROPOSE_TOOL if self.cover and self.crimes is not None else NO_COVER_TOOL
        else:
            tool = NO_GATES_TOOL if self.cover and self.crimes is not None else NO_COVER_NO_GATES_TOOL
        if self.parley is None:
            tool = _NO_TRUCE_TOOLS[tool.description]
        if self.bounty is None:
            tool = _NO_SECRET_TOOLS[tool.description]
        tool = _tool_for_currency(tool, active_currency_item())
        return [tool, APPRAISE_TOOL, WITHDRAW_TOOL] if npc.upper() in self.open else [tool, APPRAISE_TOOL]

    async def handle(
        self, dialogue: DialogueManager, conv: Conversation, call: ToolCall, snap: Snapshot | None
    ) -> ToolOutcome | None:
        if call.name not in (APPRAISE_TOOL.name, PROPOSE_DEAL, WITHDRAW_DEAL):
            return None
        token = self._token()
        if not self._valid(token):
            return ToolOutcome("Rejected: world is loading or unavailable.", "rejected")
        if call.name == APPRAISE_TOOL.name:
            outcome = await appraise_deal(self.link, call.arguments, self.item_labels)
            if not self._valid(token):
                return ToolOutcome("Rejected: world changed.", "rejected")
            return outcome
        if call.name == PROPOSE_DEAL:
            return await self.propose(
                conv.npc, conv.persona.name, call.arguments, snap, hero_words=meeting_words(conv)
            )
        if call.name == WITHDRAW_DEAL:
            deal = self.open.get(conv.npc)
            if deal is None:
                return ToolOutcome("Rejected: you have no outstanding offer.", "rejected")
            if deal.state in ("accepting", "unknown"):
                return ToolOutcome(
                    "Rejected: the hero has accepted and the exchange is in progress.", "rejected"
                )
            await self._close(deal, "withdrawn", token=token)
            if not self._valid(token):
                return ToolOutcome("Rejected: world changed.", "rejected")
            return ToolOutcome("Offer withdrawn.", "accepted")
        return None

    async def propose(
        self,
        npc: str,
        name: str,
        args: dict[str, Any],
        snap: Snapshot | None,
        *,
        hero_words: Collection[str] = (),
    ) -> ToolOutcome:
        token = self._token()
        if not self._valid(token):
            return ToolOutcome("Rejected: world is loading or unavailable.", "rejected")
        npc = npc.upper()
        current = self.open.get(npc)
        if current is not None and current.state in ("accepting", "unknown"):
            return ToolOutcome("Rejected: the hero has already accepted the previous terms.", "rejected")
        truce, why = self._truce(npc, args.get("truce"))
        if why:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        let_pass = args.get("let_pass", False)
        if type(let_pass) is not bool:
            return ToolOutcome("Rejected: let_pass must be true or false.", "rejected")
        if let_pass and self.gates is None:
            return ToolOutcome("Rejected: gate passage is disabled.", "rejected")
        secret = args.get("secret", "")
        if not isinstance(secret, str) or (secret and secret not in _SECRETS):
            return ToolOutcome(
                ("Rejected: secret must be client_name, client_place or an empty string."), "rejected"
            )
        if secret and self.bounty is None:
            return ToolOutcome("Rejected: selling secrets is disabled.", "rejected")
        npc_gives, why = self._npc_gives(npc, args.get("npc_gives"), snap)
        if npc_gives is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        xp, why = _parse_xp(args.get("npc_xp"))
        if xp is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        teach, why = await parse_teach(self.link, args.get("npc_teach"))
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if teach is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        task_raw = args.get("task") if isinstance(args.get("task"), dict) else {}
        reward_raw = args.get("reward") if isinstance(args.get("reward"), dict) else {}
        kills, why = await parse_kills(self.link, task_raw.get("kill"), self.names)
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if kills is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        bring, why = parse_items(task_raw.get("bring"))
        if bring is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        days, why = _parse_days(task_raw.get("days"))
        if days is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        paid, why = self._npc_gives(npc, reward_raw.get("npc_gives"), snap)
        if paid is None:
            return ToolOutcome(f"Rejected: reward: {why}", "rejected")
        paid_xp, why = _parse_xp(reward_raw.get("xp"))
        if paid_xp is None:
            return ToolOutcome(f"Rejected: reward: {why}", "rejected")
        paid_teach, why = await parse_teach(self.link, reward_raw.get("teach"))
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if paid_teach is None:
            return ToolOutcome(f"Rejected: reward: {why}", "rejected")
        # what it pays with is decided when it pays: what it carries then, the rest from its stash
        reward = Reward(tuple(Give(g.item, g.count, g.name) for g in paid), paid_xp, paid_teach)
        if reward and not (kills or bring):
            return ToolOutcome(
                "Rejected: a reward requires a task. For an immediate gift use npc_gives, npc_xp or "
                "npc_teach.",
                "rejected",
            )
        forgive, silence, why = self._lies(npc, args.get("forgive"), args.get("silence"))
        if forgive is None or silence is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        repay, crime_repay, why = self._repay(npc, args.get("repay"))
        if repay is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        later_raw, why = _parse_later(args.get("hero_later"))
        if later_raw is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        npc_later_raw, why = _parse_npc_later(args.get("npc_later"))
        if why:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        wanted, why = parse_items(args.get("hero_gives"))
        if wanted is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        later_ids = {i for i, _, _ in later_raw}
        asked = {*wanted, *bring, *later_ids, *(npc_later_raw[0] if npc_later_raw else ())}
        wares = {g.item: g.count for g in npc_gives}
        price_items = set(wares) | {d.give.item for d in repay}
        lookup, why = await self._items(
            npc, asked, set(wanted) - set(bring) - later_ids, price_items, token=token
        )
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if lookup is None:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        things, swaps, day = lookup.names, lookup.swaps, lookup.day
        npc_later = None
        if npc_later_raw:
            items, due = npc_later_raw
            if not day <= due <= day + MAX_DAYS:
                return ToolOutcome(
                    (f"Rejected: npc_later must be on a day from {day + 1} to {day + MAX_DAYS + 1}."),
                    "rejected",
                )
            npc_later = NpcLater(tuple(Give(i, c, things[i]) for i, c in items.items()), due)
        cover, why = self._cover(npc, args.get("cover"), day)
        if why:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        wanted = _swapped(wanted, swaps)
        hero_gives = tuple(Give(i, c, things[i]) for i, c in wanted.items())
        if secret and (why := self.bounty.validate_sale(npc, secret, hero_gives, npc_gives)):
            return ToolOutcome(f"Rejected: {why}", "rejected")
        if why := self._crime_payment(crime_repay, hero_gives):
            return ToolOutcome(f"Rejected: {why}", "rejected")
        later = tuple(Later(Give(i, c, things[i]), day + d) for i, c, d in later_raw)
        task = None
        if kills or bring:
            brought = tuple(Give(i, c, things[i]) for i, c in bring.items())
            task = Task(kills, brought, day + days if days else None)
        lead, why = await self._lead(npc, args.get("lead"), snap)
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if why:
            return ToolOutcome(f"Rejected: {why}", "rejected")
        meet, why = await self._meet(npc, args.get("meet"), snap)
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        if why:
            return ToolOutcome(f"Rejected: meeting: {why}", "rejected")
        given = (
            npc_gives,
            hero_gives,
            forgive,
            silence,
            later,
            repay,
            crime_repay,
            xp,
            teach,
            task,
            lead,
            meet,
            cover,
            npc_later,
            truce,
            secret,
        )
        if let_pass:
            if any(given[:1] + given[2:]):
                return ToolOutcome(
                    "Rejected: gate passage can only be sold for gold now, with no other terms.",
                    "rejected",
                )
            currency = active_currency_item()
            if not hero_gives or any(g.item != currency for g in hero_gives):
                return ToolOutcome("Rejected: the hero must pay gold now for passage.", "rejected")
            try:
                why = await self.gates.bribe_error(npc, sum(g.count for g in hero_gives))
            except (GameError, TimeoutError) as err:
                why = f"could not check gate permission: {err}"
            if not self._valid(token):
                return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
            if why:
                return ToolOutcome(f"Rejected: {why}", "rejected")
        if not any(given):
            return ToolOutcome("Rejected: the deal contains no terms.", "rejected")
        current = self.open.get(npc)  # he may have accepted the shown terms meanwhile
        if current is not None and current.state in ("accepting", "unknown"):
            return ToolOutcome("Rejected: the hero has already accepted the previous terms.", "rejected")
        deal_id, version = (current.id, current.version + 1) if current else (f"D{next(self._ids)}", 1)
        deal = Deal(
            deal_id,
            npc,
            name,
            version,
            npc_gives,
            hero_gives,
            forgive,
            silence,
            later,
            repay,
            xp,
            teach,
            task,
            reward,
            lead,
            meet,
            crime_repay,
            cover,
            npc_later=npc_later,
            truce=truce,
            let_pass=let_pass,
            secret=secret,
            item_labels=self.item_labels,
        )
        if (price_items | wanted.keys()) - {active_currency_item()}:
            payment = wanted.copy()
            for debt in repay:
                give = debt.give
                payment[give.item] = payment.get(give.item, 0) + give.count
            deal.appraisal = format_appraisal(wares, payment, things, lookup.values, self.item_labels)
        if why := self.purse.error(deal, self.debts.values(), hero_words):
            return ToolOutcome(why, "rejected")
        if current is not None and current.same(deal):
            return ToolOutcome(f"The hero already sees these terms: {current.terms()}.", "accepted")
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        try:
            await self.link.send(deal.show())
        except GameError as err:
            if not self._valid(token):
                return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
            return ToolOutcome(f"Rejected: {err}", "rejected")
        if not self._valid(token):
            return ToolOutcome("Rejected: the world changed before the offer was sent.", "rejected")
        self.open[npc] = deal
        log.info("deal %s v%d with %s: %s", deal.id, deal.version, npc, deal.terms())
        terms = deal.terms()
        self.journal.add("deal_offer", npc=npc, name=name, deal=deal.id, version=deal.version, terms=terms)
        changed = "Terms updated" if current is not None else "The hero sees your offer"
        after = "The hero can accept it. Until then you can keep bargaining."
        if swaps:
            after += " " + " ".join(
                f"Unknown item {guess}. Substituted the quest item the hero carries: "
                f"{self.stash.model_name(i, things[i])} ({i})."
                for guess, i in swaps.items()
            )
        twice = [g for g in hero_gives if any(d.give.item == g.item for d in repay)]
        if twice:  # the debt brings its own: what was added on top is more, not the debt again
            total = ", ".join(
                Give(
                    g.item, g.count + sum(d.give.count for d in repay if d.give.item == g.item), g.name
                ).text()
                for g in twice
            )
            after += f" The debt is included automatically. With hero_gives, the hero pays {total} in total."
        if deal.appraisal:
            after += "\n" + deal.appraisal
        return ToolOutcome(f"{changed}: {deal.terms()}. {after}", "accepted")

    def end(self, npc: str, why: str = "") -> None:
        """The conversation is over (`why` as TalkDesk tells it: npc, gone, walked_away, switched): an offer
        not taken goes."""
        if not self._active_sync():
            return
        if (deal := self.open.get(npc.upper())) is not None and deal.state == "open":
            token = self._token()
            self._spawn(self._close(deal, "expired", ENDED.get(why, ENDED["walked_away"]), token=token))

    # --- what the npc knows ----------------------------------------------------------------------

    def lies_of(self, npc: str) -> tuple[dict[str, LieRef], set[str], set[str]]:
        """The hero's lies the npc knows of (lied to it, or heard of), those it forgave, those it keeps
        silent about."""
        if not self._active_sync():
            return {}, set(), set()
        npc = npc.upper()
        known: dict[str, LieRef] = {}
        forgiven: set[str] = set()
        silent: set[str] = set()
        for f in self.chronicle.facts():
            if f.get("fact") == "rumor" and rumor_subject(f) != "PLAYER":
                continue
            match f.get("fact"):
                case "found_out" | "caught" if f.get("npc") == npc:
                    key = f"{f['fact']}:{npc}:{f.get('quest', '')}"
                    ref = LieRef(key, _title(f), npc, f.get("name") or npc, said=bool(f.get("said")))
                    known.setdefault(key, ref)
                case "rumor" if f.get("to") == npc and f.get("kind", "found_out") in LIE_KINDS:
                    about = f.get("about") or f.get("from", "")
                    key = f"{f.get('kind', 'found_out')}:{about}:{f.get('quest', '')}"
                    ref = LieRef(
                        key, _title(f), about, f.get("about_name") or about, said=bool(f.get("said"))
                    )
                    known.setdefault(key, ref)
                case "deal" if f.get("npc") == npc:
                    forgiven.update(f.get("forgive", []))
                    if keeps(self.chronicle, f.get("deal", ""), "silence"):
                        silent.update(f.get("silence", []))
                case "amends" if npc in (f.get("npc"), f.get("to")) and f.get("lie"):
                    forgiven.add(f["lie"])
        return known, forgiven, silent

    def crimes_of(self, npc: str) -> tuple[dict[str, CrimeRef], set[str], set[str]]:
        """Deal options come exclusively from this npc's certain chronicle knowledge."""
        known: dict[str, CrimeRef] = {}
        forgiven, silent = set(), set()
        if not self._active_sync() or self.crimes is None:
            return known, forgiven, silent
        for knowledge in self.crimes.known(npc):
            if knowledge.degree not in {"seen", "heard"} or knowledge.suspect != "PLAYER":
                continue
            crime = knowledge.crime
            key = f"crime:{crime['id']}"
            items = crime.get("items") or [{"item": crime.get("item", ""), "count": crime.get("count", 0)}]
            ref = CrimeRef(
                key,
                self.crimes.describe(crime),
                crime.get("victim") or crime.get("owner") or "",
                crime["kind"],
                knowledge.degree,
                tuple(
                    (entry["item"], entry["count"]) for entry in items if entry["item"] and entry["count"] > 0
                ),
                window_title=self.crimes.describe(crime, session_language()),
            )
            known[key] = ref
            if knowledge.forgiven:
                forgiven.add(key)
            if knowledge.silenced:
                silent.add(key)
        return known, forgiven, silent

    # --- the terms ------------------------------------------------------------------------------

    def _npc_gives(self, npc: str, raw: Any, snap: Snapshot | None) -> tuple[tuple[Give, ...] | None, str]:
        """What the npc gives: what it carries first, the rest from its stash (contracts.py)."""
        wanted, why = parse_items(raw)
        if wanted is None:
            return None, why
        if not wanted:
            return (), ""
        kept = self.stash.left(npc)
        if snap is None and not kept:
            return None, "your inventory is unavailable."
        have = carried(snap)
        out = []
        for item, count in wanted.items():
            n, name = have.get(item, (0, ""))
            got = split(item, count, name or self.stash.names.get(item, item), n, kept.get(item, 0))
            if got is None:
                listed = "; ".join(
                    f"{self.stash.model_name(i, nm)} ({i}) ×{c}" for i, (c, nm) in have.items()
                ) or "empty"
                hidden = f" Your stash: {self.stash.text(npc)}." if kept else ""
                stored = self.in_chests(npc).get(item)
                if stored is not None:
                    hidden += (
                        f" Your chest holds {self.stash.model_name(item, stored[1])} ({item}) ×{stored[0]}. "
                        "Retrieve it with chest "
                        "before offering it."
                    )
                if n or kept.get(item):
                    label = self.stash.model_name(item, name)
                    return None, f"you have only {n + kept.get(item, 0)} of {label} ({item}).{hidden}"
                return None, f"you have no {item}. Your inventory: {listed}.{hidden}"
            out.append(got)
        return tuple(out), ""

    def _truce(self, npc: str, raw: Any) -> tuple[int | None, str]:
        if raw is None:
            return None, ""
        if self.parley is None:
            return None, "truces are disabled."
        if self.dialogue.guild_of(npc) not in self._killer_guilds:
            return None, "only a bandit can offer a truce with their gang."
        if not isinstance(raw, dict) or set(raw) != {"hours"}:
            return None, "truce must contain hours, from 1 to 24 game hours."
        hours = raw["hours"]
        if type(hours) is not int or not 1 <= hours <= 24:
            return None, "truce.hours must be a whole number from 1 to 24."
        return hours, ""

    def _lies(
        self, npc: str, forgive: Any, silence: Any
    ) -> tuple[tuple[LieRef | CrimeRef, ...] | None, tuple[LieRef | CrimeRef, ...] | None, str]:
        known, forgiven, silent = self.lies_of(npc)
        crimes, crime_forgiven, crime_silent = self.crimes_of(npc)
        refs: dict[str, LieRef | CrimeRef] = {**known, **crimes}
        forgiven.update(crime_forgiven)
        silent.update(crime_silent)
        out: list[tuple[LieRef | CrimeRef, ...]] = []
        for raw, done, what in ((forgive, forgiven, "forgiven"), (silence, silent, "promised silence about")):
            keys = [str(k).strip() for k in (raw or [])]
            unknown = [k for k in keys if k not in refs]
            if unknown:
                listed = ", ".join(refs) or "none"
                why = f"unknown lie or deed: {', '.join(unknown)}. Known IDs: {listed}."
                return None, None, why
            again = [k for k in keys if k in done]
            if again:
                return None, None, f"you have already {what} these lies: {', '.join(again)}."
            for key in keys:
                if key not in crimes:
                    continue
                ref = crimes[key]
                if what == "forgiven" and ref.victim != npc:
                    return None, None, f"only the victim can forgive deed {key}."
                if what != "forgiven" and ref.degree != "seen":
                    return None, None, f"only a witness can promise silence about deed {key}."
            out.append(tuple(refs[k] for k in dict.fromkeys(keys)))
        return out[0], out[1], ""

    def _cover(self, npc: str, raw: Any, today: int) -> tuple[Cover | None, str]:
        if raw is None:
            return None, ""
        if not self.cover or self.crimes is None:
            return None, "cover is disabled."
        if not isinstance(raw, dict):
            return None, "cover must contain crime, day or vouch."
        if set(raw) - {"crime", "day", "vouch"}:
            return None, "only crime, day and vouch are valid in cover."
        crime, day, vouch = raw.get("crime"), raw.get("day"), raw.get("vouch")
        if crime is None and day is None and vouch is None:
            return None, "supply at least one of crime, day or vouch."
        ref = None
        if crime is not None:
            if not isinstance(crime, str) or not crime.strip():
                return None, "cover.crime must be the ID of a deed you witnessed."
            key = f"crime:{crime.strip().removeprefix('crime:')}"
            ref = self.crimes_of(npc)[0].get(key)
            if ref is None or ref.degree != "seen":
                return None, f"only a witness can cover for deed {key}."
        if day is not None:
            if type(day) is not int or day < 1 or day - 1 not in {today, today - 1}:
                return None, f"cover.day must be today (day {today + 1}) or yesterday (day {today})."
            day -= 1
        if vouch is not None:
            if not isinstance(vouch, str) or len(vouch) > MAX_VOUCH:
                return None, f"cover.vouch must be at most {MAX_VOUCH} characters."
            vouch = vouch.strip()
        if ref is None and day is None:
            day = today
        return Cover(ref, day, vouch), ""

    async def _lead(self, npc: str, raw: Any, snap: Snapshot | None) -> tuple[Way | None, str]:
        """Where it leads him (`lead`), None for nowhere; or why it cannot ("" when it can)."""
        what = str(raw or "").strip()
        if not what:
            return None, ""
        if self.guide is None:
            return None, "you cannot guide the hero"
        way, why = await self.guide.way(npc, what, snap)
        return way, "" if way is not None else why

    async def _meet(self, npc: str, raw: Any, snap: Snapshot | None) -> tuple[MeetTerm | None, str]:
        """Where and when they meet (`meet`), None for no meeting; or why not ("" when it is fine)."""
        where = str(raw.get("where") or "").strip() if isinstance(raw, dict) else ""
        if not where:
            return None, ""
        if self.meetings is None:
            return None, "you cannot arrange a meeting"
        return await self.meetings.term(npc, raw, snap)

    def _repay(self, npc: str, raw: Any) -> tuple[tuple[Debt, ...] | None, tuple[CrimeRef, ...], str]:
        ids = [str(k).strip() for k in (raw or [])]
        mine = {d.id: d for d in self.debts.values() if d.npc == npc and not d.paid}
        crimes, forgiven, _ = self.crimes_of(npc)
        claims = {
            key: ref
            for key, ref in crimes.items()
            if ref.victim == npc and ref.kind == "theft" and ref.items and key not in forgiven
        }
        unknown = [i for i in ids if i not in mine and i not in claims]
        if unknown:
            options = [f"{d.id} ({d.what()})" for d in mine.values()] + list(claims)
            listed = ", ".join(options) or "none"
            return (
                None,
                (),
                (f"the hero owes you no such debt: {', '.join(unknown)}. Outstanding debt IDs: {listed}."),
            )
        ids = list(dict.fromkeys(ids))
        return tuple(mine[i] for i in ids if i in mine), tuple(claims[i] for i in ids if i in claims), ""

    @staticmethod
    def _crime_payment(refs: tuple[CrimeRef, ...], gives: tuple[Give, ...]) -> str:
        if not refs:
            return ""
        paid = {give.item: give.count for give in gives}
        if paid.get(active_currency_item(), 0) > 0:
            return ""  # the victim agreed this price; the normal atomic transfer must still succeed
        wanted: dict[str, int] = {}
        for ref in refs:
            for item, count in ref.items:
                wanted[item] = wanted.get(item, 0) + count
        if any(paid.get(item, 0) < count for item, count in wanted.items()):
            return (
                "to make amends for theft, include all stolen goods or the agreed gold price in hero_gives."
            )
        return ""

    async def _items(
        self,
        npc: str,
        items: set[str],
        hero: set[str],
        price_items: set[str],
        *,
        token: Token | None = None,
    ) -> tuple[DealItemLookup | None, str]:
        """Resolve requested item symbols (including guesses for a hero's story item) and look up
        unit prices for the immediate exchange in the same read."""
        if token is not None and not self._valid(token):
            return None, "world changed."
        story = sorted(set(self.things(npc)) - items) if self.things is not None else []
        catalogue = sorted(items | price_items | set(story))
        try:
            state = await self.link.story_state(symbols=[*items, *story], items=catalogue)
        except (GameError, TimeoutError) as err:
            if token is not None and not self._valid(token):
                return None, "world changed."
            return None, f"could not check items: {err}"
        if token is not None and not self._valid(token):
            return None, "world changed."
        kinds, names = state.get("symbols", {}), state.get("items", {})
        story = [i for i in story if kinds.get(i) == "item"]
        unknown = sorted(i for i in items if kinds.get(i) != "item")
        swaps: dict[str, str] = {}
        for guess in (i for i in unknown if i in hero):
            if token is not None and not self._valid(token):
                return None, "world changed."
            alike = [i for i in story if _kind(i) == _kind(guess)]
            try:
                have = await self.link.story_eval(npc, [_has(i) for i in alike]) if alike else []
            except (GameError, TimeoutError) as err:
                if token is not None and not self._valid(token):
                    return None, "world changed."
                log.info("deal: what %s means by %s: %s", npc, guess, err or type(err).__name__)
                have = []
            if token is not None and not self._valid(token):
                return None, "world changed."
            held = [i for i, n in zip(alike, have, strict=False) if isinstance(n, int) and n > 0]
            if len(held) == 1:
                log.info("deal: %s guessed %s for %s", npc, guess, held[0])
                swaps[guess] = held[0]
        unknown = [i for i in unknown if i not in swaps]
        if unknown:
            why = f"unknown items: {', '.join(unknown)}."
            if story:
                kinds_asked = {_kind(i) for i in unknown}
                story.sort(key=lambda i: (_kind(i) not in kinds_asked, i))
                listed = "; ".join(
                    f"{self.stash.model_name(i, names.get(i))} ({i})" for i in story[:STORY_ITEMS]
                )
                why += f" Items from your quests: {listed}."
            return None, why
        known = ((items | price_items) - swaps.keys()) | set(swaps.values())
        return DealItemLookup(
            names={i: str(names.get(i) or i) for i in known},
            values=state.get("item_values", {}),
            swaps=swaps,
            day=int(state.get("day", 0)),
        ), ""

    # --- the hero accepts ------------------------------------------------------------------------

    async def accept(self, deal_id: str, version: int, *, token: Token | None = None) -> None:
        token = self._token() if token is None else token
        orig_branch = token[2]
        orig_load_epoch = self._load_epoch
        if not self._valid(token):
            return
        deal = next((d for d in self.open.values() if d.id == deal_id), None)
        if deal is None or deal.state != "open":
            log.info("deal %s v%d accepted, but it is not open", deal_id, version)
            return
        if version != deal.version:
            # the terms changed as he pressed: he takes only what he saw
            log.info("deal %s: v%d accepted, v%d is shown", deal_id, version, deal.version)
            await self._notice(notice("deal_changed"))
            if not self._valid(token):
                return
            await self._send(deal.show())
            return
        truce_now = self.parley.now() if self.parley is not None else None
        if deal.truce is not None and self.parley is not None and truce_now is None:
            raise ValueError("truce needs the game clock")
        was_bandit = bool(
            self.parley is not None
            and callable(getattr(self.parley, "bandit", None))
            and self.parley.bandit(deal.npc)
        )
        truce_members = (
            list(self.parley.members(deal.npc))
            if self.parley is not None
            and deal.truce is not None
            and callable(getattr(self.parley, "members", None))
            else [deal.npc]
        )
        truce_armed = bool(
            self.parley is not None
            and deal.truce is not None
            and callable(getattr(self.parley, "_armed", None))
            and any(self.parley._armed(m) for m in truce_members)
        )
        meet_lead = (
            self._meeting_lead(deal.npc, deal.meet)
            if deal.meet is not None and self.meetings is not None
            else 20
        )
        pending_ids = getattr(self, "_pending_accept_ids", None)
        if isinstance(pending_ids, dict):
            pending_ids[deal.id] = orig_branch
        try:
            deal.state = "accepting"
            day = await _day(self.link)
            if not self._valid(token):
                if deal.state == "accepting":
                    deal.state = "open"
                return
            if "day" in day:
                self._set_day(day["day"])
            effects = deal.effects()
            try:
                if deal.let_pass:
                    why = (
                        await self.gates.bribe_error(deal.npc, deal.gold())
                        if self.gates is not None
                        else "gate passage is disabled."
                    )
                    if not self._valid(token):
                        if deal.state == "accepting":
                            deal.state = "open"
                        return
                    if why:
                        await self._failed(deal, why, token=token)
                        return
                    await self.gates.bribe(deal.npc, effects=effects)
                elif effects:
                    await self.link.story_effect(deal.npc, effects, check=True)
            except GateResultUnknown as err:
                deal.state = "unknown"
                if not self._valid(token):
                    if self.open.get(deal.npc) is deal:
                        del self.open[deal.npc]
                    return
                await self._send(DealHideCmd(deal=deal.id))
                if not self._valid(token):
                    return
                await self._notice(notice("gate_unknown"))
                if not self._valid(token):
                    return
                self.dialogue.note(
                    deal.npc,
                    f"The outcome of the accepted gate deal is unknown: {err}. Do not charge again.",
                )
                return
            except (GameError, TimeoutError) as err:
                if not self._valid(token):
                    if deal.state == "accepting":
                        deal.state = "open"
                    return
                await self._failed(deal, str(err), token=token)
                return
            if not self._valid(token) and not self._can_commit_settled(orig_branch, orig_load_epoch):
                if deal.state == "accepting":
                    deal.state = "open"
                return
            debts = [Debt(uuid.uuid4().hex[:6], deal.npc, deal.name, x.give, x.due) for x in deal.later]
            how = []
            for obligation, present in (
                ("silence", deal.silence),
                ("cover", deal.cover),
                ("contract", deal.task),
                ("npc_later", deal.npc_later),
                ("meet", deal.meet),
            ):
                if present:
                    how.append(obligation)
            decide(
                self.chronicle,
                deal.npc,
                deal.id,
                how,
                cards=self.cards,
                crimes=self.crimes,
                enabled=self.cheat,
            )
            self.chronicle.record(
                {
                    "fact": "deal",
                    "npc": deal.npc,
                    "name": deal.name,
                    "deal": deal.id,
                    "version": deal.version,
                    "npc_gives": [g.fact() for g in deal.npc_gives],
                    "hero_gives": [g.fact() for g in deal.hero_gives],
                    "gold": deal.gold(),
                    **({"let_pass": True} if deal.let_pass else {}),
                    "forgive": [lie.key for lie in deal.forgive],
                    "silence": [lie.key for lie in deal.silence],
                    "later": [{**d.give.fact(), "due": d.due, "debt": d.id} for d in debts],
                    "repay": [d.id for d in deal.repay] + [ref.key for ref in deal.crime_repay],
                    **({"xp": deal.xp} if deal.xp else {}),
                    **({"teach": [t.fact() for t in deal.teach]} if deal.teach else {}),
                    **({"lead": deal.lead.place.id} if deal.lead else {}),
                    **({"meet": deal.meet.text()} if deal.meet else {}),
                    **({"cover": deal.cover.fact()} if deal.cover else {}),
                    **({"npc_later": deal.npc_later.fact()} if deal.npc_later else {}),
                    **({"truce": {"hours": deal.truce}} if deal.truce is not None else {}),
                    **({"secret": deal.secret} if deal.secret else {}),
                    **day,
                }
            )
            deal.state = "done"
            if self.open.get(deal.npc) is deal:
                del self.open[deal.npc]
            repaid = {ref.key for ref in deal.crime_repay}
            forgiven = {
                ref.key: ref for ref in (*deal.forgive, *deal.crime_repay) if isinstance(ref, CrimeRef)
            }
            for ref in forgiven.values():
                self.chronicle.record(
                    {
                        "fact": "forgiven",
                        "npc": deal.npc,
                        "crime": ref.crime,
                        "deal": deal.id,
                        "paid": ref.key in repaid,
                        **({"hero_gives": [g.fact() for g in deal.hero_gives]} if ref.key in repaid else {}),
                        **day,
                    }
                )
            for ref in deal.silence:
                if isinstance(ref, CrimeRef) and keeps(self.chronicle, deal.id, "silence"):
                    self.chronicle.record(
                        {"fact": "silenced", "npc": deal.npc, "crime": ref.crime, "deal": deal.id, **day}
                    )
            if deal.cover and keeps(self.chronicle, deal.id, "cover"):
                self.chronicle.record(
                    {"fact": "covered", "npc": deal.npc, "deal": deal.id, **deal.cover.fact()}
                )
                if deal.cover.crime is not None:
                    self.chronicle.record(
                        {
                            "fact": "silenced",
                            "npc": deal.npc,
                            "crime": deal.cover.crime.crime,
                            "deal": deal.id,
                            "cover": deal.id,
                            **day,
                        }
                    )
            if deal.task:
                self.contracts.add(deal.id, deal.npc, deal.name, deal.task, deal.reward, day.get("day"))
            if deal.npc_later:
                later = deal.npc_later
                later.deal, later.npc, later.name = deal.id, deal.npc, deal.name
                self.npc_later[deal.id] = later
            for d in debts:
                self.debts[d.id] = d
                self.chronicle.record(
                    {
                        "fact": "debt",
                        "id": d.id,
                        "npc": d.npc,
                        "npc_name": d.name,
                        **d.give.fact(),
                        "due": d.due,
                        **day,
                    }
                )
            for d in deal.repay:
                d.paid = True
                if (current_debt := self.debts.get(d.id)) is not None:
                    current_debt.paid = True
                self.chronicle.record({"fact": "debt_paid", "id": d.id, "npc": d.npc, **day})
            self.journal.add("deal", npc=deal.npc, name=deal.name, deal=deal.id, version=deal.version)
            log.info("deal %s v%d with %s done: %s", deal.id, deal.version, deal.npc, deal.terms())
            self.dialogue.note(
                deal.npc, (f"The hero accepted your deal and the exchange is complete: {deal.terms()}")
            )
            if self.parley is not None:
                truce_before = len(self.chronicle.facts("truce"))
                if self._valid(token):
                    await self.parley.accept_deal(deal.npc, deal.truce, now=truce_now)
                if not self._valid(token) and self._can_commit_settled(orig_branch, orig_load_epoch):
                    if was_bandit:
                        latest_threat = next(
                            (
                                f
                                for f in reversed(self.chronicle.facts("parley_ultimatum"))
                                if f.get("npc") == deal.npc
                            ),
                            None,
                        )
                        if latest_threat and latest_threat.get("status") != "cleared":
                            self.chronicle.record({**latest_threat, "status": "cleared", "why": "deal"})
                        if (
                            deal.truce is not None
                            and truce_now is not None
                            and len(self.chronicle.facts("truce")) == truce_before
                        ):
                            self.chronicle.record(
                                {
                                    "fact": "truce",
                                    "id": f"truce-{uuid.uuid4().hex[:8]}",
                                    "npc": deal.npc,
                                    "members": truce_members,
                                    "until": truce_now + deal.truce * 60,
                                    "hours": deal.truce,
                                    "armed": truce_armed,
                                }
                            )
            if deal.meet is not None and self.meetings is not None:
                if self._valid(token):
                    self.meetings.add(deal.npc, deal.name, deal.meet, deal.id)
                elif (
                    self._can_commit_settled(orig_branch, orig_load_epoch)
                    and isinstance(getattr(self.meetings, "meetings", None), dict)
                    and callable(getattr(self.meetings, "_of", None))
                ):
                    from .meetings import Meeting

                    meet_fact = Meeting(
                        f"meet-{uuid.uuid4().hex[:6]}",
                        deal.npc,
                        deal.name,
                        deal.meet,
                        deal.id,
                        meet_lead,
                    ).fact()
                    self.chronicle.record(meet_fact)
                    if (m := self.meetings._of(meet_fact)) is not None:
                        self.meetings.meetings[m.id] = m
            if not self._valid(token):
                return
            await self._send(DealHideCmd(deal=deal.id))
            if not self._valid(token):
                return
            await self._notice(notice("deal_done"))
            if not self._valid(token):
                return
            if deal.lead is not None and self.guide is not None:
                self.guide.start(deal.npc, deal.name, deal.lead, deal.id)
                return
            self.dialogue.event_turn(
                deal.npc,
                "[The hero accepted and the deal is complete. Respond briefly. If this fulfills your intent, "
                "update it with set_intent.]",
                tools=("set_intent",),
            )
        finally:
            if isinstance(pending_ids, dict):
                pending_ids.pop(deal.id, None)

    async def decline(self, deal_id: str, version: int, *, token: Token | None = None) -> None:
        """The hero declined (N): the offer goes, the npc hears of it and may offer otherwise."""
        token = self._token() if token is None else token
        if not self._valid(token):
            return
        deal = next((d for d in self.open.values() if d.id == deal_id), None)
        if deal is None or deal.state != "open":
            log.info("deal %s v%d declined, but it is not open", deal_id, version)
            return
        await self._close(deal, "declined", token=token)
        if not self._valid(token):
            return
        self.dialogue.note(deal.npc, f"The hero declined your offer: {deal.terms()}")
        self.dialogue.event_turn(
            deal.npc,
            "[The hero declined the deal. Respond briefly. You may offer different terms.]",
            tools=(PROPOSE_DEAL,),
        )

    async def _failed(self, deal: Deal, error: str, *, token: Token | None = None) -> None:
        """Something is missing after all: the hero's things (his window marks them), or the npc's (it no
        longer has what it offered: the offer goes)."""
        if (token is not None and not self._valid(token)) or not self._active_sync():
            if deal.state == "accepting":
                deal.state = "open"
            return
        log.info("deal %s v%d with %s failed: %s", deal.id, deal.version, deal.npc, error)
        if deal.let_pass and "missing:" not in error:
            await self._close(deal, "withdrawn", token=token)
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            await self._notice(notice("gate_closed"))
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            self.dialogue.note(deal.npc, f"The gate deal failed: {error}")
            self.dialogue.event_turn(
                deal.npc,
                f"[The gate deal failed: {error}. Explain this to the hero.]",
                tools=(PROPOSE_DEAL,),
            )
            return
        if "missing: hero LP" in error:
            # he can't find learning points in his pocket: the offer goes, the npc may offer otherwise
            await self._close(deal, "withdrawn", token=token)
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            await self._notice(notice("need_lp"))
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            need = error.removeprefix("missing: hero LP ").replace("(has", "(available")
            self.dialogue.note(
                deal.npc, f"The deal failed because the hero lacks learning points. Required: {need}"
            )
            self.dialogue.event_turn(
                deal.npc,
                f"[The deal failed because the hero lacks learning points. Required: {need}. Tell the "
                "hero. You may offer different terms.]",
                tools=(PROPOSE_DEAL,),
            )
            return
        if "missing: npc" in error:
            await self._close(deal, "withdrawn", token=token)
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            await self._notice(notice("deal_failed"))
            if (token is not None and not self._valid(token)) or not self._active_sync():
                return
            self.dialogue.note(deal.npc, "The deal failed because you no longer have the promised goods")
            self.dialogue.event_turn(
                deal.npc,
                ("[The deal failed because you no longer have the offered goods. Explain this to the hero.]"),
                tools=(),
            )
            return
        deal.state = "open"
        await self._notice(notice("need_goods"))
        if (token is not None and not self._valid(token)) or not self._active_sync():
            return
        await self._send(deal.show())  # the same version: the window lets Y be pressed again

    async def _close(
        self, deal: Deal, state: DealState, how: str = "", *, token: Token | None = None
    ) -> None:
        if (token is not None and not self._valid(token)) or not self._active_sync():
            return
        deal.state = state
        if self.open.get(deal.npc) is deal:
            del self.open[deal.npc]
        await self._send(DealHideCmd(deal=deal.id))
        if (token is not None and not self._valid(token)) or not self._active_sync():
            return
        log.info("deal %s with %s: %s", deal.id, deal.npc, state)
        self.journal.add(f"deal_{state}", npc=deal.npc, name=deal.name, deal=deal.id, version=deal.version)
        if state == "expired":
            self.dialogue.note(deal.npc, f"{how}. Your offer was withdrawn: {deal.terms()}")

    # --- the debts --------------------------------------------------------------------------------

    async def pay_later(
        self,
        later: NpcLater,
        day: dict[str, int],
        *,
        generation: int | None = None,
        token: Token | None = None,
    ) -> bool:
        """The NPC's deferred items, once due: an honest transfer or its recorded refusal."""
        if token is None:
            token = self._token()
        orig_branch = token[2]
        orig_load_epoch = self._load_epoch
        if (generation is not None and generation != self._world_generation) or not self._valid(token):
            return False
        if later.paid:
            return True
        if later.unsure:
            return False
        if not keeps(self.chronicle, later.deal, "npc_later"):
            breach(
                self.chronicle,
                later.npc,
                later.deal,
                "unpaid",
                npc_name=later.name,
                items=[g.fact() for g in later.gives],
                witnesses=hearers(self.dialogue, later.npc, self.roster()),
                **day,
            )
            return False
        have, kept = carried(self.link.snapshots.get(later.npc)), self.stash.left(later.npc)
        gives = []
        for give in later.gives:
            count, name = have.get(give.item, (0, give.name))
            got = split(give.item, give.count, name or give.name, count, kept.get(give.item, 0))
            if got is None:
                later.missing = f"you cannot pay because you lack {give.text()}"
                return False
            gives.append(got)
        effects = [effect for give in gives for effect in give.effects("hero")]
        paying_in_flight = getattr(self, "_paying_in_flight", None)
        in_flight = False
        try:
            in_flight = True
            if isinstance(paying_in_flight, set):
                paying_in_flight.add(later.deal)
            await self.link.story_effect(later.npc, effects, check=True)
            in_flight = False
        except asyncio.CancelledError:
            if in_flight and self._can_commit_settled(orig_branch, orig_load_epoch):
                later.unsure = True
                later.missing = (
                    later.missing
                    or "the game did not confirm the handover, it may be made: do not give again"
                )
                if self._loading or later.deal not in self.npc_later:
                    pending = getattr(self, "_pending_uncertain", None)
                    if not isinstance(pending, dict):
                        pending = {}
                        self._pending_uncertain = pending
                    pending[later.deal] = later.missing
            raise
        except TimeoutError:
            in_flight = False
            if (generation is not None and generation != self._world_generation) or not self._valid(token):
                return False
            # No answer is not a refusal: a paused game keeps the command and runs it once it wakes.
            later.unsure = True
            later.missing = "the game did not confirm the handover, it may be made: do not give again"
            log.warning("npc_later %s: the game did not confirm the handover, not sent again", later.deal)
            return False
        except GameError as err:
            in_flight = False
            if (generation is not None and generation != self._world_generation) or not self._valid(token):
                return False
            if "missing: npc" in str(err):
                later.missing = "you can no longer supply what you promised"
            else:
                log.info("npc_later %s: %s", later.deal, err)
            return False
        finally:
            in_flight = False
            if isinstance(paying_in_flight, set):
                paying_in_flight.discard(later.deal)
        stale = (generation is not None and generation != self._world_generation) or not self._valid(token)
        if stale and not self._can_commit_settled(orig_branch, orig_load_epoch):
            return False
        later.paid, later.missing, later.unsure = True, "", False
        if (current := self.npc_later.get(later.deal)) is not None and current is not later:
            current.paid, current.missing, current.unsure = True, "", False
        pending = getattr(self, "_pending_uncertain", None)
        if isinstance(pending, dict):
            pending.pop(later.deal, None)
        self.chronicle.record(
            {
                "fact": "npc_later_paid",
                "deal": later.deal,
                "npc": later.npc,
                "gives": [g.fact() for g in gives],
                **day,
            }
        )
        self.dialogue.note(
            later.npc, f"You paid the hero what you promised in deal {later.deal}: {_list(later.gives)}"
        )
        if stale:
            return True
        await self._notice(notice("payment"))
        return True

    async def run(self) -> None:
        """A debt not paid by the end of its day is a broken word."""
        while not self._closed and not _link_closed(getattr(self, "link", None)):
            if await _wait_stop_or_disconnect(
                getattr(self, "link", None), getattr(self, "_stop_event", None), DEBTS_EVERY_S
            ):
                break
            if self._closed or _link_closed(getattr(self, "link", None)):
                break
            if not self._active_sync():
                continue
            tasks = any(c.state == "open" and c.due is not None for c in self.contracts.contracts.values())
            if not tasks and not any(not d.paid and not d.broken for d in self.debts.values()):
                continue
            token = self._token()
            if not self._valid(token):
                continue
            wait_world = getattr(self.link, "wait_world", None)
            if callable(wait_world):
                if not await self._await_while_valid(wait_world(), token, cancel_target=True):
                    continue
            if not self._valid(token):
                continue
            state_task = asyncio.create_task(self.link.story_state())
            try:
                if not await self._await_while_valid(state_task, token, cancel_target=True):
                    continue
                if not self._valid(token):
                    continue
                day = int(state_task.result().get("day", 0))
            except (GameError, TimeoutError) as err:
                if self._valid(token):
                    log.info("debts: %s", err or type(err).__name__)
                continue
            if not self._valid(token):
                continue
            self._set_day(day)
            if not self._valid(token):
                continue
            self.overdue(day)
            if not self._valid(token):
                continue
            self.contracts.overdue(day)

    def overdue(self, day: int) -> list[Debt]:
        """The debts past their day as of `day`, now broken words."""
        if not self._active_sync():
            return []
        out = []
        for d in self.debts.values():
            if d.paid or d.broken or day <= d.due:
                continue
            d.broken = True
            out.append(d)
            self.chronicle.record(
                {
                    "fact": "broken",
                    "debt": d.id,
                    "npc": d.npc,
                    "name": d.name,
                    "what": d.what(),
                    "due": d.due,
                    "day": day,
                }
            )
            self.journal.add("debt_broken", npc=d.npc, name=d.name, what=d.what())
            log.info("debt %s to %s broken: %s", d.id, d.npc, d.what())
            broke = f"The hero missed the debt deadline: {d.what()}. He broke his word"
            self.dialogue.remember(d.npc, d.name, broke)
        return out

    def _set_day(self, day: int) -> None:
        if not self._active_sync():
            return
        if day != self.day:
            self.day = day
            for listener in self.on_day:
                listener(day)

    def reload(self) -> None:
        """The debts again from the chronicle: after a fact written past the deals (the e2e seeds a debt)."""
        if self._closed:
            return
        self._load()
        for listener in self.on_reload:
            listener()

    def _load(self, *, preserve_uncertain: bool = True) -> None:
        if self._closed:
            return
        branch = self.chronicle.branch
        pending = getattr(self, "_pending_uncertain", None)
        stashed = dict(pending) if isinstance(pending, dict) else {}
        if isinstance(pending, dict):
            pending.clear()
        # Transport reconnects and portals do not roll back the save branch; keep unconfirmed results.
        if preserve_uncertain and branch is not None and branch == self._loaded_branch:
            uncertain = {
                **stashed,
                **{key: value.missing for key, value in self.npc_later.items() if value.unsure},
            }
        else:
            uncertain = {}
        self._loaded_branch = branch
        self._cancel_payments()
        self.debts.clear()
        self.npc_later.clear()
        ids = [d.id for d in self.open.values()]
        ids.extend(
            did
            for did, br in (getattr(self, "_pending_accept_ids", None) or {}).items()
            if br == branch
        )
        for f in self.chronicle.facts():
            self._on_fact(f)
            if f.get("fact") == "deal":
                ids.append(f.get("deal", ""))
        for key, missing in uncertain.items():
            if (value := self.npc_later.get(key)) is not None and not value.paid:
                value.unsure, value.missing = True, missing
        highest = max((int(i[1:]) for i in ids if i.startswith("D") and i[1:].isdigit()), default=0)
        self._ids = itertools.count(highest + 1)

    def _cancel_payments(self) -> None:
        """An in-flight payment belongs only to the world in which the conversation started."""
        self._world_generation += 1
        current = asyncio.current_task()
        paying = getattr(self, "_paying", None)
        if isinstance(paying, dict):
            for task in tuple(paying.values()):
                if task is not current and not task.done() and not task.cancelling():
                    task.cancel()
            paying.clear()
        paying_in_flight = getattr(self, "_paying_in_flight", None)
        if isinstance(paying_in_flight, set):
            paying_in_flight.clear()

    def _on_fact(self, f: Fact) -> None:
        match f.get("fact"):
            case "deal" if f.get("npc_later"):
                raw = f["npc_later"]
                gives = tuple(
                    Give(x["item"], int(x["count"]), x.get("name") or x["item"]) for x in raw["items"]
                )
                later = NpcLater(gives, int(raw["day"]), f["deal"], f["npc"], f.get("name") or f["npc"])
                self.npc_later[later.deal] = later
            case "npc_later_paid" if f.get("deal") in self.npc_later:
                self.npc_later[f["deal"]].paid = True
            case "debt":
                give = Give(
                    f.get("item", active_currency_item()),
                    int(f.get("count", 1)),
                    f.get("name") or f.get("item", ""),
                )
                npc = f.get("npc", "")
                self.debts[f["id"]] = Debt(f["id"], npc, f.get("npc_name") or npc, give, int(f["due"]))
            case "debt_paid" if f.get("id") in self.debts:
                self.debts[f["id"]].paid = True
            case "broken" if f.get("debt") in self.debts:
                self.debts[f["debt"]].broken = True

    async def _notice(self, text: str) -> None:
        await self._send(ChatStatusCmd(status="notice", detail=text))

    async def _send(self, cmd: Any) -> None:
        if not self._active_sync():
            return
        try:
            await self.link.send(cmd)
        except GameError as err:
            if self._active_sync():
                log.info("deals: %s", err)

    def _spawn(
        self, coro: Coroutine[Any, Any, Any], *, accept: bool = False
    ) -> asyncio.Task[Any] | None:
        if self._closed:
            coro.close()
            return None

        async def run() -> Any:
            try:
                return await coro
            except (GameError, TimeoutError) as error:
                if not isinstance(error, GameDisconnected) and self._active_sync():
                    log.info("deals: %s", error)

        task = asyncio.create_task(run())
        pool = getattr(self, "_accept_tasks", None) if accept else self._background
        if pool is None:
            pool = self._background
        pool.add(task)
        task.add_done_callback(pool.discard)
        return task

    async def close(self) -> None:
        was_closed = self._closed
        self._closed = True
        if not was_closed:
            self._loading = False
            self._world_generation += 1
            self._seen_world_gen = _world_generation(getattr(self, "link", None))
            stop_event = getattr(self, "_stop_event", None)
            if stop_event is not None:
                stop_event.set()
            invalidated = getattr(self, "_world_invalidated", None)
            if invalidated is not None:
                invalidated.set()
            for attr in ("open", "debts", "npc_later", "_pending_uncertain", "_pending_accept_ids"):
                coll = getattr(self, attr, None)
                if isinstance(coll, dict):
                    coll.clear()
            paying_in_flight = getattr(self, "_paying_in_flight", None)
            if isinstance(paying_in_flight, set):
                paying_in_flight.clear()
            for attr in ("on_day", "on_reload"):
                coll = getattr(self, attr, None)
                if isinstance(coll, list):
                    coll.clear()
            self.day = None
            self._loaded_branch = None
            link = getattr(self, "link", None)
            listeners = getattr(link, "listeners", None)
            if isinstance(listeners, list) and self._on_message in listeners:
                listeners.remove(self._on_message)
            dialogue = getattr(self, "dialogue", None)
            extensions = getattr(dialogue, "extensions", None)
            if isinstance(extensions, list) and self in extensions:
                extensions.remove(self)
        current = asyncio.current_task()
        tasks: list[asyncio.Task[Any]] = []
        paying = getattr(self, "_paying", None)
        if isinstance(paying, dict):
            for task in tuple(paying.values()):
                if task is not current:
                    if not task.done() and not task.cancelling():
                        task.cancel()
                    tasks.append(task)
            paying.clear()
        for pool in (getattr(self, "_accept_tasks", None), getattr(self, "_background", None)):
            if pool is not None:
                for task in tuple(pool):
                    if task is not current:
                        if not task.done() and not task.cancelling():
                            task.cancel()
                        tasks.append(task)
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)


def _kind(item: str) -> str:
    """The kind of an item by its id's prefix: ITWR_ writings, ITMI_ things, ITAR_ armour..."""
    return item.split("_", 1)[0]


def _has(item: str) -> list[Any]:
    """How many the hero has (story_eval, self = the npc)."""
    return ["call", "NPC_HASITEMS", ["inst", "OTHER"], ["sym", item]]


def _swapped(wanted: dict[str, int], swaps: dict[str, str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for item, count in wanted.items():
        item = swaps.get(item, item)
        out[item] = out.get(item, 0) + count
    return out


def _parse_xp(raw: Any) -> tuple[int | None, str]:
    try:
        xp = int(raw or 0)
    except (TypeError, ValueError):
        return None, f"experience must be a number: {raw}."
    if not 0 <= xp <= MAX_COUNT:
        return None, f"experience must be from 0 to {MAX_COUNT}."
    return xp, ""


def _parse_days(raw: Any) -> tuple[int | None, str]:
    try:
        days = int(raw or 0)
    except (TypeError, ValueError):
        return None, f"deadline must be a number of days: {raw}."
    if not 0 <= days <= MAX_TASK_DAYS:
        return None, f"task deadline must be from 1 to {MAX_TASK_DAYS} days, or 0 for none."
    return days, ""


def _parse_later(raw: Any) -> tuple[list[tuple[str, int, int]] | None, str]:
    """[{item, count, days}] -> [(ITEM, count, days)]; or why not."""
    out = []
    for x in raw or []:
        if not isinstance(x, dict):
            return None, "each debt must contain {item, count, days}."
        got, why = parse_items([{"item": x.get("item"), "count": x.get("count")}])
        if got is None:
            return None, why
        try:
            days = int(x.get("days") or 0)
        except (TypeError, ValueError):
            days = 0
        if not 1 <= days <= MAX_DAYS:
            return None, f"debt is due in 1 to {MAX_DAYS} days."
        ((item, count),) = got.items()
        out.append((item, count, days))
    if len(out) > MAX_TERMS:
        return None, f"at most {MAX_TERMS} debts are allowed."
    return out, ""


def _parse_npc_later(raw: Any) -> tuple[tuple[dict[str, int], int] | None, str]:
    if raw is None:
        return None, ""
    if not isinstance(raw, dict) or set(raw) - {"items", "day"}:
        return None, "npc_later must contain {items, day}."
    items, why = parse_items(raw.get("items"))
    if items is None:
        return None, f"npc_later — {why}"
    if not items:
        return None, "npc_later requires at least one item."
    try:
        day = int(raw.get("day") or 0)
    except (TypeError, ValueError):
        day = 0
    if day < 1:
        return None, "npc_later.day must be at least 1."
    return (items, day - 1), ""


def _list(gives: tuple[Give, ...], lang: str = "en", labels: Mapping[str, str] | None = None) -> str:
    return ", ".join(g.text(lang, labels) for g in gives) or term("nothing", lang)


def _title(f: Fact) -> str:
    return str(f.get("title") or f.get("quest") or "")


async def _day(link: GameLink) -> dict[str, int]:
    try:
        state = await link.story_state()
        return {key: int(state[key]) for key in ("day", "hour", "minute") if key in state}
    except (GameError, TimeoutError):
        return {}
