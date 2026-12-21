"""Story graph, chronicle, feats, fates, director, quests, rumors, and ModDesk session facade."""

from __future__ import annotations

import argparse
import asyncio
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, Any

from ..amends import Amends
from ..authoring import Author
from ..cast import Cast
from ..casting import Casting
from ..chains import ChainAuthor
from ..challenges import Challenges
from ..characters import Cards
from ..chronicle import Chronicle
from ..consequences import LieConsequences
from ..crime_law_graph import init_ops as crime_law_ops
from ..director import Director
from ..fatecard import FateCards
from ..fates import Fates
from ..feat_art import DEFAULT_ROOT, Artist
from ..feats import Feats
from ..game import GameLink
from ..gates import Gates
from ..journal import Journal
from ..knowledge import Knowledge
from ..memory import MemoryStore
from ..modkit import ModDesk, make_engine_tool_dispatcher
from ..occasions import Occasions
from ..people_knowledge import PeopleKnowledge
from ..questbook import QuestBook
from ..questlog import QuestLog
from ..quests import QuestBoard
from ..scenarios.feats import ScenarioArtist
from ..showrunner import Showrunner
from ..social import Rumors
from ..story import StoryPatches, freed
from ..storyguard import StoryGuard
from ..triggers import Triggers
from ..trust import Trust
from ..vanilla import VanillaQuests

if TYPE_CHECKING:
    from ..crimes import Crimes
    from ..deals import Deals
    from ..dialogue import DialogueManager
    from ..gamedata import storygraph
    from ..llm import LLMBackend
    from ..persona import PersonaProvider
    from ..places import PlaceBook
    from ..talk import TalkDesk
    from ..witnesses import Witnesses
    from ..worldpack import WorldPack


def start_showrunner(args: argparse.Namespace, showrunner: Showrunner) -> asyncio.Task[None] | None:
    """Ordinary play starts the loop; scenarios control their own model calls."""
    if args.no_showrunner or args.scenario is not None:
        return None
    return asyncio.create_task(showrunner.run())


@dataclass
class StorySubsystem:
    """Owns story patches, chronicle, feats/fates, director, quests, rumors, trust, and ModDesk."""

    story: StoryPatches | None = None
    chronicle: Chronicle | None = None
    quests: QuestBoard | None = None
    director: Director | None = None
    occasions: Occasions | None = None
    questlog: QuestLog | None = None
    showrunner: Showrunner | None = None
    feats: Feats | None = None
    fates: Fates | None = None
    fate_cards: FateCards | None = None
    feat_challenges: Challenges | None = None
    vanilla: VanillaQuests | None = None
    gates: Gates | None = None
    amends: Amends | None = None
    author: Author | None = None
    chains: ChainAuthor | None = None
    cast: Cast | None = None
    casting: Casting | None = None
    triggers: Triggers | None = None
    book: QuestBook | None = None
    consequences: LieConsequences | None = None
    knowledge: Knowledge | None = None
    guard: StoryGuard | None = None
    rumors: Rumors | None = None
    people_knowledge: PeopleKnowledge | None = None
    trust: Trust | None = None
    mod_desk: ModDesk | None = None
    feat_image_root: TemporaryDirectory[str] | None = None

    def init_story_and_knowledge(
        self,
        args: argparse.Namespace,
        link: GameLink,
        pack: WorldPack,
        graph: storygraph.StoryGraph | None,
        *,
        memory: MemoryStore,
        dialogue: DialogueManager,
    ) -> None:
        # the bandits below Xardas's tower are freed of their scripted ambush: our models decide (story.py)
        if pack.meta.freed_dialogs and args.free_bandits:
            static = freed(
                graph.nodes.__contains__ if graph is not None else (lambda _: True),
                dialogs=pack.meta.freed_dialogs,
            )
        else:
            static = []
        if graph is not None and not args.no_crimes and pack.law.law_communities:
            static += crime_law_ops(graph, law_rules=pack.law, gates_config=pack.gates)
        self.story = StoryPatches(link, memory, static=static)
        if graph is not None and not args.no_knowledge:
            # what each npc knows of the world as far as the story has got: its dialogs, quests, talk (M6)
            self.knowledge = Knowledge(link, graph, self.story)
            dialogue.extensions.append(self.knowledge)

    def init_chronicle_and_feats(
        self,
        args: argparse.Namespace,
        link: GameLink,
        pack: WorldPack,
        place_book: PlaceBook | None,
        *,
        memory: MemoryStore,
        llm: LLMBackend,
        journal: Journal,
        dialogue: DialogueManager,
        talk: TalkDesk,
    ) -> TemporaryDirectory[str] | None:
        # what really happened, the director's quests and the hero's lies about them (story graph, stage 4)
        self.chronicle = Chronicle(link, memory)
        if not getattr(args, "no_mods", False):
            self.mod_desk = ModDesk(
                link,
                world_pack=pack,
                journal=journal,
                chronicle=self.chronicle,
                on_tool_call=make_engine_tool_dispatcher(link),
            )
            dialogue.extensions.append(self.mod_desk)
        feat_image_root: TemporaryDirectory[str] | None = None
        if not args.no_feats and (
            args.scenario in {None, "feats", "live_director"}
            or (args.scenario == "lie" and args.llm == "off")
            or (args.scenario == "vanilla_line_live" and os.environ.get("GOTHIC_FORCE_CHALLENGE") == "1")
        ):
            artist = None
            if not args.no_feat_images and args.scenario in {None, "feats", "live_director"}:
                if args.scenario in {"feats", "live_director"}:
                    feat_image_root = TemporaryDirectory(prefix="feat-images-")
                    artist = ScenarioArtist(Path(feat_image_root.name), codex="scenario")
                else:
                    artist = Artist()
            self.feats = Feats(
                link,
                self.chronicle,
                llm,
                journal=journal,
                places=place_book,
                gather_s=1 if args.scenario in {"feats", "live_director"} else 20,
                artist=artist,
                fame=not args.no_feat_fame,
                hero_distance=lambda npc: (
                    talk.people[npc].distance if npc in talk.people else None
                ),
                image_wait_s=30 if args.scenario in {"feats", "live_director"} else 150,
            )
            feats = self.feats
            talk.on_phrase.append(lambda to, text: feats.hero_talk(to.id) if to else None)
        self.feat_image_root = feat_image_root
        self.fates = Fates(
            link,
            self.chronicle,
            enabled=not args.no_feats,
            art_root=(
                self.feats.artist.root
                if self.feats is not None and self.feats.artist is not None
                else DEFAULT_ROOT
            ),
        )
        self.fate_cards = FateCards(
            link,
            self.chronicle,
            llm,
            enabled=self.feats is not None and not args.no_fate_card,
            art_root=self.fates.art_root,
        )
        return feat_image_root

    def init_triggers_and_trust(
        self,
        link: GameLink,
        *,
        dialogue: DialogueManager,
        crimes: Crimes | None,
    ) -> None:
        assert self.chronicle is not None
        # the director's triggers fire in the game, with or without the server: the chronicle hears of them
        self.triggers = Triggers(link, self.chronicle)
        # what each npc knows of the hero's word: its lies found out, rumors, claims that were true
        self.trust = Trust(self.chronicle, crimes=crimes)
        self.people_knowledge = PeopleKnowledge(self.chronicle)
        dialogue.extensions.append(self.people_knowledge)
        dialogue.extensions.append(self.trust)

    def init_gates(
        self,
        args: argparse.Namespace,
        link: GameLink,
        pack: WorldPack,
        graph: storygraph.StoryGraph | None,
        *,
        dialogue: DialogueManager,
        crimes: Crimes | None,
    ) -> Gates | None:
        assert self.chronicle is not None
        if graph is not None and not args.no_gates and pack.gates:
            self.gates = Gates(
                link, dialogue, self.chronicle, graph, crimes=crimes, config=pack.gates,
            )
        return self.gates

    def init_guard(self, pack: WorldPack, graph: storygraph.StoryGraph | None) -> StoryGuard:
        self.guard = StoryGuard(graph, plot_npcs=pack.meta.plot_npcs)
        return self.guard

    def init_quests(
        self,
        link: GameLink,
        *,
        dialogue: DialogueManager,
        talk: TalkDesk,
        journal: Journal,
    ) -> asyncio.Task[None]:
        assert self.chronicle is not None and self.trust is not None
        self.quests = QuestBoard(
            link,
            dialogue,
            self.chronicle,
            hero_distance=lambda npc: talk.people[npc].distance if npc in talk.people else None,
            journal=journal,
            trust=self.trust,
        )
        return asyncio.create_task(self.quests.run())

    def init_director_and_rumors(
        self,
        args: argparse.Namespace,
        link: GameLink,
        pack: WorldPack,
        graph: storygraph.StoryGraph | None,
        place_book: PlaceBook | None,
        personas: PersonaProvider,
        *,
        llm: LLMBackend,
        journal: Journal,
        dialogue: DialogueManager,
        talk: TalkDesk,
        deals: Deals,
        witnesses: Witnesses,
        crimes: Crimes | None,
        crime_law_obj: Any | None,
        start_showrunner_fn: Callable[[argparse.Namespace, Showrunner], asyncio.Task[None] | None] = (
            start_showrunner
        ),
    ) -> list[asyncio.Task[None]]:
        assert self.chronicle is not None and self.story is not None and self.trust is not None
        directing: list[asyncio.Task[None]] = []
        if self.gates is not None:
            directing.append(asyncio.create_task(self.gates.run()))
        if place_book is not None and not args.no_occasions:
            self.occasions = Occasions(
                link,
                self.chronicle,
                place_book,
                crimes=not args.no_crimes,
                npc_crimes=not args.no_crimes and not args.no_npc_crimes,
            )
            directing.append(asyncio.create_task(self.occasions.run()))
        if graph is not None and not args.no_questlog:
            self.questlog = QuestLog(link, graph, self.chronicle)
            directing.append(asyncio.create_task(self.questlog.run()))
        if graph is not None and not args.no_director:
            # quests the hero can no longer finish get repaired (story graph, stage 5)
            self.director = Director(
                link,
                graph,
                self.story,
                self.chronicle,
                llm,
                dialogue=dialogue,
                journal=journal,
                book=self.book,
                plot_npcs=pack.meta.plot_npcs,
            )
            # the scripts' quests in their givers' conversations, and the hero's lies about them
            self.vanilla = VanillaQuests(
                link,
                dialogue,
                self.chronicle,
                graph,
                hero_distance=lambda npc: talk.people[npc].distance if npc in talk.people else None,
                journal=journal,
                trust=self.trust,
                quest_rewards=pack.quest_rewards,
            )
            # those who learn of a lie of the hero's ask him to make amends: the director's storylets
            self.amends = Amends(
                link,
                graph,
                self.story,
                self.chronicle,
                self.director,
                llm,
                dialogue=dialogue,
                journal=journal,
                crimes=crimes,
                plot_npcs=pack.meta.plot_npcs,
            )
            # the director's own characters (docs/director.md, stage 2): the branch keeps them, and whoever
            # reads npc's by id reads them as the scripts' own: their cards, persona and voice
            self.cast = Cast(link, self.story, self.chronicle)
            personas.cards = Cards(personas.cards, self.cast.cards)
            deals.cards = personas.cards
            witnesses.cards = personas.cards
            personas.people = self.cast.person
            # the director's model makes characters up for a place (layer 4): for now on the console's word
            if place_book is not None:
                self.casting = Casting(link, self.cast, llm, place_book, self.chronicle, journal=journal)
            # quests of the director's own as objects (docs/director.md, stage 3): the book makes and
            # follows them, the author makes them up (stage 1), for now on the console's word
            self.book = QuestBook(
                link,
                graph,
                self.story,
                self.chronicle,
                self.director,
                places=place_book,
                dialogue=dialogue,
                journal=journal,
                plot_npcs=pack.meta.plot_npcs,
            )
            self.director.book = self.book
            self.author = Author(
                link,
                graph,
                self.story,
                self.chronicle,
                self.director,
                llm,
                places=place_book,
                cards=personas.cards,
                dialogue=dialogue,
                journal=journal,
                book=self.book,
                plot_npcs=pack.meta.plot_npcs,
            )
            if self.casting is not None:
                self.chains = ChainAuthor(
                    self.author,
                    self.casting,
                    crimes=crimes,
                    npc_crimes=not args.no_crimes and not args.no_npc_crimes,
                )
                if self.occasions is not None:
                    self.showrunner = Showrunner(
                        self.occasions,
                        self.author,
                        self.chains,
                        self.casting,
                        llm,
                        crimes=crimes,
                        law=crime_law_obj,
                        feat_challenges=not args.no_feats and not args.no_feat_challenges,
                    )
                    if (task := start_showrunner_fn(args, self.showrunner)) is not None:
                        directing.append(task)
            # a lie found out changes the scripts' dialogs of the one lied to: the quest is not done there
            self.consequences = LieConsequences(
                link,
                graph,
                self.story,
                self.chronicle,
                self.director,
                dialogue=dialogue,
                journal=journal,
                plot_npcs=pack.meta.plot_npcs,
            )
            # Off scenarios own model calls, except those exercising these queues themselves.
            if args.scenario not in {"live_npc", "live_director"} and (
                args.llm != "off" or args.scenario is None or args.scenario in {"repair", "own_repair"}
            ):
                directing.append(asyncio.create_task(self.director.run()))
            directing.append(asyncio.create_task(self.vanilla.run()))
            if args.scenario not in {"live_npc", "live_director"} and (
                args.llm != "off"
                or args.scenario is None
                or args.scenario in {"amends", "amends_deal", "crime_director"}
            ):
                directing.append(asyncio.create_task(self.amends.run()))
        elif graph is not None and crimes is not None:
            # A victim's rule-driven demand remains available without background story authoring.
            # Neither repair nor optional Amends queues run in this mode; CrimeMeet calls demand.
            amends_director = Director(
                link, graph, self.story, self.chronicle, llm, plot_npcs=pack.meta.plot_npcs,
            )
            self.amends = Amends(
                link,
                graph,
                self.story,
                self.chronicle,
                amends_director,
                llm,
                dialogue=dialogue,
                journal=journal,
                crimes=crimes,
                plot_npcs=pack.meta.plot_npcs,
            )
        # rumors of the hero's lies go round the people that know each other (story graph, stage 5)
        self.rumors = Rumors(
            link,
            dialogue,
            self.chronicle,
            graph,
            bonds=self.cast.bonds if self.cast else dict,
            crimes=crimes,
        )
        if self.book is not None and not args.no_feats and not args.no_feat_challenges:
            self.feat_challenges = Challenges(
                self.chronicle,
                self.book,
                social=self.rumors.prepare_social if self.rumors is not None else None,
            )
        if self.cast is not None:
            self.cast.on_change.append(self.rumors.people_changed)
        directing.append(asyncio.create_task(self.rumors.run()))
        return directing

    async def close(self, *, feat_image_root: TemporaryDirectory[str] | None = None) -> None:
        if self.feats is not None:
            await self.feats.close()
        if self.fates is not None:
            await self.fates.close()
        if self.fate_cards is not None:
            await self.fate_cards.close()
        if self.feat_challenges is not None:
            self.feat_challenges.close()
        image_root = feat_image_root if feat_image_root is not None else self.feat_image_root
        if image_root is not None:
            image_root.cleanup()
            if image_root is self.feat_image_root:
                self.feat_image_root = None
        if self.questlog is not None:
            await self.questlog.close()
        if self.book is not None:
            await self.book.close()
        if self.consequences is not None:
            await self.consequences.close()
        if self.quests is not None:
            await self.quests.close()
        if self.amends is not None:
            await self.amends.close()
        if self.gates is not None:
            await self.gates.close()
        if self.vanilla is not None:
            await self.vanilla.close()
