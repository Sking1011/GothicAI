"""Story graph, chronicle, fates, quest, deal, and director protocol messages."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .core import RoutineEntry, _Command, _GameMessage


class ChronicleGet(_GameMessage):
    """Read the current fate and the other fates of this playthrough (v55)."""

    type: Literal["chronicle_get"]
    req: str


class FateEnd(_GameMessage):
    """The hero's current fate has ended (v56)."""

    type: Literal["fate_end"]
    req: str
    kind: Literal["death", "wrath", "finale"]
    killer: str = ""
    name: str = ""


class DialogChosen(_GameMessage):
    """The player chose a dialog or one of its choices in the dialog menu (v8). `node` is the script
    symbol of the dialog (C_INFO) or of the choice's function, or the id of a dialog the director added
    (`made`)."""

    type: Literal["dialog_chosen"]
    npc: str
    node: str
    made: bool = False


class NpcDied(_GameMessage):
    """A person died, or a creature the director put under a tag (v8). `killer`: PLAYER, an npc's symbol,
    or empty if nobody hit it."""

    type: Literal["npc_died"]
    npc: str
    name: str = ""
    tag: str | None = None
    killer: str = ""


class TriggerFired(_GameMessage):
    """A trigger of the director's fired (v35, graph_patch `trigger`): `count` — how many times so far, as its
    variable has it; `npc` and `other` — self and other of its program (the npc of the event, the hero, the
    killer; empty: none); `error` — why the program stopped half way."""

    type: Literal["trigger_fired"]
    id: str
    count: int
    npc: str = ""
    other: str = ""
    error: str | None = None


class HeroKill(_GameMessage):
    """Whoever the hero killed, person or creature (v17): an npc's contract may count it. `guild` is the
    victim's guild as the scripts number it (GIL_*)."""

    type: Literal["hero_kill"]
    npc: str
    name: str = ""
    guild: int = 0
    monster: bool = False


class TagNear(_GameMessage):
    npc: str
    distance: float  # cm, to the nearest living creature of the tag
    seen: float | None = None  # cm, to the nearest living one the npc sees (v12); None: it sees none


class TagState(_GameMessage):
    tag: str
    alive: int
    dead: int
    near: list[TagNear] = Field(default_factory=list)


class StoryWorld(_GameMessage):
    """The director's tagged creatures, once a second while there are any (v8): how many live, and how
    far the nearest one is from each watched npc (`story_watch`)."""

    type: Literal["story_world"]
    tags: list[TagState]


class DealAccept(_GameMessage):
    """The player accepted the deal in the window (v10): Y, once the hero has all he gives and the terms
    have not changed for a moment. `version` is the one he saw: an older one is not carried out."""

    type: Literal["deal_accept"]
    deal: str
    version: int


class DealDecline(_GameMessage):
    """The player declined the deal in the window (v10): N. The window is gone already."""

    type: Literal["deal_decline"]
    deal: str
    version: int


class FeatToastCmd(_Command):
    """A quiet toast for a deed recorded by the chronicler (v53)."""

    type: Literal["feat_toast"] = "feat_toast"
    feat: str
    title: str
    text: str
    icon: str = ""


class ChronicleFeat(_Command):
    """A recorded deed, with only the epilogue already revealed on its branch."""

    id: str
    title: str
    text: str
    category: str
    chapter: int
    day: int
    engraving: str = ""
    icon: str = ""
    epilogue: str = ""


class ChronicleEnd(_Command):
    kind: Literal["death", "wrath", "finale"]
    title: str
    text: str
    name: str
    chapter: int
    day: int


class ChronicleFork(_Command):
    chapter: int
    day: int
    feats: list[ChronicleFeat] = Field(default_factory=list)
    ends: list[ChronicleEnd] = Field(default_factory=list)


class ChronicleCmd(_Command):
    """The journal's chronicle data, returned for every chronicle_get (v55)."""

    type: Literal["chronicle"] = "chronicle"
    req: str
    fate: list[ChronicleFeat] = Field(default_factory=list)
    others: list[ChronicleFork] = Field(default_factory=list)


class FateCardCmd(_Command):
    """The final fate card, returned for every fate_end (v56)."""

    type: Literal["fate_card"] = "fate_card"
    req: str
    off: bool = False
    title: str = ""
    text: str = ""
    feats: list[ChronicleFeat] = Field(default_factory=list, max_length=3)
    chapter: int = 1
    day: int = 0
    count: int = 0


class GraphPatchCmd(_Command):
    """Changes to the story graph (v8): which dialogs npc's offer. `replace` drops the earlier ones first.

    Operations (`op`): `disable` / `enable` a dialog or a choice (`node`); `condition`: add `expr` to the
    dialog's script condition (`expr` null drops the added ones); `add_node` (`node` = {id, npc,
    description, nr, important, permanent, condition, lines, effects, program}); `remove_node`; `told`: the
    hero has chosen that added dialog; `program` (v23): `steps` in place of the scripts' program of a dialog's
    information or condition (`part`) or of a choice (`node`), `steps` null brings the scripts' one back.
    The director's own dialogs offer choices with `choice` steps (v24). `vars` (v29): the director's story
    variables (`vars` = {name: first value}, names DIR_...), integer globals like the scripts' own that the
    save keeps: made with that value if missing, kept as they are if a save brought them back; conditions,
    programs, effects and story_state read and write them by name. `trigger` (v35): {id, on, npc?, node?,
    when?, steps, repeat?, world?} — `steps` run when the event `on` happens and `when` holds: `state` (the
    condition, four times a second; self: `npc` or the hero, other: the hero), `death` (self: the dead, `npc`
    if given; other: the killer), `dialog` (a dialog or choice `node` of `npc` ran; self: the npc, other: the
    hero). Its count is a variable of the director's by its id (DIR_...): once (the default) it fires while
    the count is 0, `repeat` fires whenever the condition comes true; `steps` null takes it away.
    With `req`, the game answers `result` (`error` lists rejected ops)."""

    type: Literal["graph_patch"] = "graph_patch"
    req: str | None = None
    replace: bool = False
    ops: list[dict[str, Any]]


class StorySpawnCmd(_Command):
    """Creatures for the director (v8): `count` of `instance` `distance` cm from `near` (default the
    player), or at `waypoint` as the scripts insert them, under `tag`. The game answers `result` (`value`:
    how many came)."""

    type: Literal["story_spawn"] = "story_spawn"
    req: str
    instance: str
    tag: str
    count: int = 1
    near: str | None = None
    distance: int = 600
    waypoint: str | None = None


class NpcLook(_Command):
    """How a character of the director's looks (v34), through the scripts' B_SetNpcVisual: `gender` MALE or
    FEMALE, `head` mesh (Hum_Head_Pony), `face` texture (FACE_N_NORMAL05), `skin` (BODYTEX_N), `armor` (an
    item, put on; the template's clothes go)."""

    gender: str
    head: str
    face: str
    skin: str
    armor: str | None = None


class NpcThing(_Command):
    item: str
    count: int = 1


class NpcSpec(_Command):
    """A character of the director's (docs/director.md, stage 2): an npc of ours `npc` (DIR_NPC_...) made like
    the script's npc `like` (its class, body, fight and senses come from its code), at waypoint `at`, named
    `name`, of `guild` (a GIL_* constant, default the template's), looking `look`, carrying `items` on top of
    the template's things, living `routine` (in place of the template's day; ZS_* states)."""

    npc: str
    like: str
    at: str
    name: str
    guild: str | None = None
    look: NpcLook | None = None
    items: list[NpcThing] = []
    routine: list[RoutineEntry] = []


class StoryNpcCmd(NpcSpec):
    """Make a character of the director's (v34), once. The game answers `result` (`value`: {npc, state,
    index: its symbol}): `made`; or, if it was made before (the save has it), `there`, `dead` or `absent`, and
    nothing changes: the save remembers what became of it. The server sends its branch's characters every
    session, before the graph's changes."""

    type: Literal["story_npc"] = "story_npc"
    req: str


class StoryWatchCmd(_Command):
    """Npc's whose distance to the living creatures of every tag the game reports (v8). Replaces the list of
    the same `owner`; the lists of all owners are reported."""

    type: Literal["story_watch"] = "story_watch"
    npcs: list[str]
    owner: str = ""


class StoryEffect(_Command):
    """A world effect; existing effect-specific fields pass through unchanged."""

    model_config = ConfigDict(extra="allow", frozen=True)

    do: Literal[
        "give", "xp", "set", "journal", "end", "attack", "refuse_talk", "routine", "create",
        "teach", "calm", "party", "knows", "crime_memory", "chest_take", "knockout", "wound",
    ]
    by: Annotated[str, Field(strict=True, min_length=1)] | None = None
    loss: Annotated[int, Field(strict=True, ge=0)] | None = None
    by_loss: Annotated[int, Field(strict=True, ge=0)] | None = None

    @model_validator(mode="after")
    def far_fight_fields(self) -> StoryEffect:
        if self.do in {"knockout", "wound"} and (self.by is None or self.loss is None):
            raise ValueError(f"{self.do} needs by and loss")
        if self.do == "wound" and self.by_loss is None:
            raise ValueError("wound needs by_loss")
        return self


class StoryEffectCmd(_Command):
    """Effects on an npc (v8), through the scripts' own functions, the npc as self and the hero as other:
    the same as in a dialog of the director (give, xp, set, journal, end) and `attack` (`reason`: an AR_*
    constant, AR_NONE by default: until the hero is down) and `refuse_talk` (`seconds`) — an npc held by
    the server is let go for these two; `routine` (`npc`: an instance symbol, default this npc; `routine`:
    START...) through B_StartOtherRoutine, as the dialogs change routines; `calm` (v20; `attitude`: an
    ATT_* constant, ATT_NEUTRAL by default): the npc calls off its fight with the hero and keeps to it, its
    attitude to him set through B_SetAttitude, a held npc let go too; `knows` (v31; `info`: a dialog's
    C_INFO symbol): the hero has heard that dialog of the npc's, as when it is played — the menu no longer
    offers it, Npc_KnowsInfo sees it (a quest of the scripts given or ended in a conversation). The game
    answers `result`.

    `check` (v10): the gives are checked first, and nothing happens unless each giver has all it gives
    (`error`: what is missing, e.g. "missing: hero <currency> 30 (has 12)").

    v39: `give` with `to: "npc"` and `npc` (an instance symbol): the npc gives it to that other npc (an
    errand far from the hero, errands.py); a mission item never (`error`: "a mission item: …").

    v48: `chest_take` with `chest`, `item`, `count`: the self npc takes the exact count into its own
    inventory, without walking, animation or script perceptions. Every source chest is checked before
    any effect runs, even without `check`; missing quantities and mission items reject the whole batch.
    The server's StoryGuard protects plot items before sending this effect.

    v59: `knockout` with `by` (winner instance), `loss` (nonnegative integer): self loses a far fight
    through the native unconscious state; the winner keeps at least 1 HP. Both participants are checked
    before any effect runs; inside simulation or controlled bodies reject the batch without changes.
    `result.value` reports `winner_hp` and `dropped` (item instance or null).

    v59: `wound` with `by`, `loss` (self), `by_loss` (by), both nonnegative integers: a far fight
    reaches its deadline with no knockout. The same participant checks apply; both keep at least
    1 HP, no weapon drops or perceptions occur. `result.value` reports `self_hp` and `by_hp`."""

    type: Literal["story_effect"] = "story_effect"
    req: str
    npc: str
    effects: list[dict[str, Any]]
    check: bool | None = None

    @model_validator(mode="after")
    def validate_far_fight(self) -> StoryEffectCmd:
        for effect in self.effects:
            if effect.get("do") in {"knockout", "wound"}:
                StoryEffect.model_validate(effect)
        return self


class EndCard(BaseModel):
    """The picture the game ends on (raise_dead): a file the game reads, a title and a line, plain text."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    image: str = ""
    title: str = ""
    text: str = ""


class RaiseDeadCmd(_Command):
    """A patron's wrath ending (v13, docs/xardas-wrath.md): `npc` casts `spell` (from `ai/wraths.json`)
    at the hero until he falls, raises him where he fell as a skeleton, the screen goes black and `card`
    comes up; a key takes the player to the main menu. The game answers `result` at once (ok: it began)."""

    type: Literal["raise_dead"] = "raise_dead"
    req: str
    npc: str
    spell: str | None = None
    card: EndCard


class DealTerm(BaseModel):
    """One thing a side gives: an item instance, how many, and the line the window shows."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    item: str
    count: int
    text: str


class DealShowCmd(_Command):
    """The deal window (v10, docs/npc-tools.md): what the npc and the hero give, as the window shows it.
    It does not take the controls. A new version replaces the one shown, the lines that changed are
    marked; what the hero lacks is red, Y accepts (`deal_accept`) once he has it all and the terms have
    not changed for a second, N declines (`deal_decline`)."""

    type: Literal["deal_show"] = "deal_show"
    deal: str
    version: int
    npc: str
    npc_gives: list[DealTerm] = []
    hero_gives: list[DealTerm] = []


class DealHideCmd(_Command):
    """The deal window goes: carried out, withdrawn, or the conversation is over (v10)."""

    type: Literal["deal_hide"] = "deal_hide"
    deal: str


class StoryStateCmd(_Command):
    """What the director's rules read (v8, stage 5). `result.value`: {"vars": {name: int}, "npcs": {symbol:
    {"state": "alive" | "dead" | "absent", "name", "pos": live world coordinates [x,y,z] (v48, if
    present in the world, including far NPCs), "distance": cm from `near`, alive or dead, and "seen":
    `near` sees it now (v12), if given}}, "knows": {dialog: bool} (the hero has heard it), "symbols": {name:
    "npc" | "item" | "info" | "var" | "const" | "func" | "other"} (unknown names are left out), "items":
    {instance: name in the game}, "item_values": {instance: gold per unit} (v67), "dialog": bool,
    "cutscene": bool, "day", "hour", "minute": the game time}."""

    type: Literal["story_state"] = "story_state"
    req: str
    vars: list[str] = []
    npcs: list[str] = []
    near: str | None = None
    knows: list[str] = []
    symbols: list[str] = []
    items: list[str] = []
    deed_target: dict[str, Any] | None = None  # v47: live steal target, ownership and mission protection


class StoryPeopleCmd(_Command):
    """Every person of the world, for the rumors (v8): `result.value` [{npc, name, guild, routine: [{start,
    end (minutes of the day), state, waypoint, pos?}]}] — alive, not the hero, no monsters."""

    type: Literal["story_people"] = "story_people"
    req: str


class StoryEvalCmd(_Command):
    """Story graph expressions computed on the live VM, self = `npc`, other = the hero (v8): what the
    director's rules ask. `result.value`: one value per expression (int, string, instance symbol, or null
    if it can't be computed)."""

    type: Literal["story_eval"] = "story_eval"
    req: str
    npc: str
    exprs: list[Any]


class StoryProgramCmd(_Command):
    """The program a dialog's script function runs now (v23): `node` is a dialog (C_INFO, `part` picks its
    "information" or "condition") or a choice's function; `own` (v25): the scripts' program even when the
    director's is in place. `result.value`: {"node", "fn", "returns", "patched": the director's program is in
    place, "steps": [...]} (docs/protocol.md, «Программы»)."""

    type: Literal["story_program"] = "story_program"
    req: str
    node: str
    part: Literal["information", "condition"] = "information"
    own: bool = False


class StoryTagCmd(_Command):
    """Npc's already in the world (`npcs`, symbols) watched under `tag` like the director's creatures (v8):
    their deaths and how near they are come in npc_died and story_world. `result.value`: how many were
    found."""

    type: Literal["story_tag"] = "story_tag"
    req: str
    tag: str
    npcs: list[str]


class NpcViewCmd(_Command):
    """What these npc's perceive (v11); `result.value`: their views (NpcView), unknown npc's left out."""

    type: Literal["npc_view"] = "npc_view"
    req: str
    npcs: list[str]


class StoryNearbyCmd(_Command):
    """People within `radius` cm of an npc (v8); `result.value`: [{npc, name, distance, guild}]."""

    type: Literal["story_nearby"] = "story_nearby"
    req: str
    npc: str
    radius: int = 2000
