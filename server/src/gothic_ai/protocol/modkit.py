"""ModKit catalog and declarative mod-fact protocol messages."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from .core import _GameMessage


class ModInfoSnap(_GameMessage):
    id: str
    version: str = ""


class ModItemDefSnap(_GameMessage):
    id: str
    name: str = ""
    description: str = ""
    value: int = 0
    damage_total: int = 0
    ai_tags: list[str] = Field(default_factory=list)


class ModRecipeDefSnap(_GameMessage):
    id: str
    title: str = ""
    station_scheme: str = ""
    outputs: list[str] = Field(default_factory=list)


class ModQuestSnap(_GameMessage):
    id: str
    title: str = ""
    status: Literal["none", "running", "success", "failed", "obsolete"] = "none"
    summary: str = ""
    entries: list[str] = Field(default_factory=list)


class ModFactionSnap(_GameMessage):
    id: str
    name: str = ""
    reputation: int = 0


class ModFactEntry(_GameMessage):
    fact_id: str
    mod: str = ""
    scope: str = "global"
    subject: str = ""
    text: str
    tags: list[str] = Field(default_factory=list)
    t: int = 0


class ModCatalog(_GameMessage):
    """v66: active mod definitions, quests, faction reputations and recorded facts."""

    type: Literal["mod_catalog"]
    mods: list[ModInfoSnap] = Field(default_factory=list)
    items: list[ModItemDefSnap] = Field(default_factory=list)
    recipes: list[ModRecipeDefSnap] = Field(default_factory=list)
    quests: list[ModQuestSnap] = Field(default_factory=list)
    factions: list[ModFactionSnap] = Field(default_factory=list)
    facts: list[ModFactEntry] = Field(default_factory=list)


class ModFact(_GameMessage):
    """v66: incremental structured fact emitted by a mod transaction (`tx:emit_fact`)."""

    type: Literal["mod_fact"]
    fact_id: str
    mod: str = ""
    scope: str = "global"
    subject: str = ""
    text: str
    tags: list[str] = Field(default_factory=list)
    t: int = 0
