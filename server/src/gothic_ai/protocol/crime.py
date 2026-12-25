"""Hero/NPC crime deed snapshots and crime-reaction control protocol messages."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, model_validator

from .core import _Command, _GameMessage


class DeedPosition(_GameMessage):
    x: float
    y: float
    z: float


class DeedItem(_GameMessage):
    item: str
    count: int


class DeedWitness(_GameMessage):
    npc: str
    guild: int
    npctype: int = 0


class DeedSnapshot(_GameMessage):
    """Raw action, rather than a crime verdict (v42). Witnesses passed the engine's perception gates.

    Empty owner ids and guild -1 mean unknown; guild 15 is the scripts' public ownership. Inventory and
    pocket flags bracket the original pickpocket function; the server decides whether it succeeded.
    """

    id: str
    kind: Literal["take_item", "use_mob", "attack", "murder", "pickpocket"]
    item: str = ""
    count: int = 0
    item_dropped: bool = False
    owner: str = ""
    owner_guild: int = -1
    owner_npc_guild: int = -1
    owner_npctype: int = 0
    room: str = ""
    room_owner: str = ""
    room_guild: int = -1
    room_owner_guild: int = -1
    room_owner_npctype: int = 0
    chest: str = ""
    chest_owner: str = ""
    chest_guild: int = -1
    chest_owner_guild: int = -1
    chest_owner_npctype: int = 0
    victim: str = ""
    victim_guild: int = -1
    victim_npctype: int = 0
    victim_is_monster: bool = False
    victim_is_sheep: bool = False
    victim_in_fight: bool = False
    victim_enemy: bool = False
    victim_started_fight: bool = False
    victim_tough_guy: bool = False
    hero_guild: int = 0
    position: DeedPosition
    waypoint: str = ""
    day: int = 0
    hour: int = 0
    minute: int = 0
    witnesses: list[str] = Field(default_factory=list)
    witnesses_metadata: list[DeedWitness] = Field(default_factory=list)
    inventory_before: list[DeedItem] = Field(default_factory=list)
    inventory_after: list[DeedItem] = Field(default_factory=list)
    picked_pocket_before: int = 0
    picked_pocket_after: int = 0
    caught: bool = False


class HeroDeed(DeedSnapshot):
    type: Literal["hero_deed"]


class NpcDeed(DeedSnapshot):
    """A physical deed explicitly started by the server (v47); never a vanilla NPC fight."""

    type: Literal["npc_deed"]
    culprit: str
    culprit_guild: int = -1
    culprit_npctype: int = 0
    kind: Literal["take_item", "attack"]


class ThreatControlCmd(_Command):
    """Independent switches for model-owned threats (v6), deeds/rooms (v44/46) and bandits (v49)."""

    type: Literal["threat_control"] = "threat_control"
    hold: bool | None = None
    deeds: bool | None = None
    bandits: bool | None = None


class HoldVerdictCmd(_Command):
    """`server`: a threat's body action, or deed/room rules; `scripts`: release; `parley`: lease (v49)."""

    type: Literal["hold_verdict"] = "hold_verdict"
    hold: str
    to: Literal["server", "scripts", "parley"]
    ms: Annotated[int, Field(strict=True, ge=1000, le=15000)] | None = None

    @model_validator(mode="after")
    def parley_duration(self) -> HoldVerdictCmd:
        if self.to == "parley" and self.ms is None:
            raise ValueError("parley verdict requires ms")
        return self
