"""Typed schemas and helpers for facts stored in `Chronicle`."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, Required, TypedDict

Fact = dict[str, Any]


class BaseFact(TypedDict):
    fact: str


class DiedFact(TypedDict, total=False):
    fact: Required[Literal["died"]]
    npc: Required[str]
    name: str
    tag: str | None
    killer: str | None
    monster: bool
    guild: int


class SpawnedFact(TypedDict, total=False):
    fact: Required[Literal["spawned"]]
    tag: Required[str]
    instance: str
    count: int
    waypoint: str


class DefeatedFact(TypedDict, total=False):
    fact: Required[Literal["defeated"]]
    npc: Required[str]
    day: Required[int]
    name: str
    by: str
    time: int
    t: int
    until: int
    count: int
    place: str
    place_name: str
    witnesses: list[str]


class QuestFact(TypedDict, total=False):
    fact: Required[Literal["quest"]]
    id: Required[str]
    npc: str
    title: str
    state: str


class PaidFact(TypedDict, total=False):
    fact: Required[Literal["paid"]]
    quest: str
    npc: str
    gold: int


class ClaimFact(TypedDict, total=False):
    fact: Required[Literal["claim"]]
    quest: str
    npc: str
    name: str
    checked: bool


class CaughtFact(TypedDict, total=False):
    fact: Required[Literal["caught"]]
    quest: str
    npc: str
    witness: str


RumorFact = TypedDict(
    "RumorFact",
    {
        "fact": Required[Literal["rumor"]],
        "from": str,
        "to": str,
        "crime": str,
    },
    total=False,
)


class FeatFact(TypedDict):
    fact: Literal["feat"]
    id: str
    title: str
    text: str
    category: str
    chapter: int
    day: int


class FeatEpilogueFact(TypedDict):
    fact: Literal["feat_epilogue"]
    feat: str
    text: str


class FeatEpilogueShownFact(TypedDict):
    fact: Literal["feat_epilogue_shown"]
    feat: str


class FateEndFact(TypedDict):
    fact: Literal["fate_end"]
    kind: str
    title: str
    text: str
    name: str
    chapter: int
    day: int


class CrimeFact(TypedDict, total=False):
    fact: Required[Literal["crime"]]
    id: Required[str]
    kind: str
    owner: str
    day: int


class BrokenFact(TypedDict, total=False):
    fact: Required[Literal["broken"]]
    contract: str
    npc: str


type KnownFact = (
    DiedFact
    | SpawnedFact
    | DefeatedFact
    | QuestFact
    | PaidFact
    | ClaimFact
    | CaughtFact
    | RumorFact
    | FeatFact
    | FeatEpilogueFact
    | FeatEpilogueShownFact
    | FateEndFact
    | CrimeFact
    | BrokenFact
    | Mapping[str, Any]
)


@dataclass(frozen=True, slots=True)
class DeathSummary:
    """Recorded death counts for one director tag."""

    tag: str
    total: int
    by_killer: dict[str, int]


def died_fact(
    npc: str,
    *,
    name: str = "",
    tag: str | None = None,
    killer: str | None = None,
    monster: bool | None = None,
    guild: int | None = None,
) -> DiedFact:
    """Build a canonical `"died"` chronicle fact dictionary."""
    fact: DiedFact = {
        "fact": "died",
        "npc": npc,
        "name": name,
        "tag": tag,
        "killer": killer,
    }
    if monster is not None:
        fact["monster"] = monster
    if guild is not None:
        fact["guild"] = guild
    return fact


__all__ = [
    "BaseFact",
    "BrokenFact",
    "CaughtFact",
    "ClaimFact",
    "CrimeFact",
    "DeathSummary",
    "DefeatedFact",
    "DiedFact",
    "Fact",
    "FateEndFact",
    "FeatEpilogueFact",
    "FeatEpilogueShownFact",
    "FeatFact",
    "KnownFact",
    "PaidFact",
    "QuestFact",
    "RumorFact",
    "SpawnedFact",
    "died_fact",
]
