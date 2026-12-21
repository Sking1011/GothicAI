"""Crime detection, law, memory projection, encounters, witnesses, and traces facade."""

from __future__ import annotations

import argparse
import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from ..blame import Blame
from ..crime_law_runtime import CrimeLawRuntime
from ..crime_meet import CrimeMeet
from ..crime_memory import CrimeMemoryRuntime
from ..crime_react import CrimeReact
from ..crimes import Crimes
from ..executor import Intent
from ..found_traces import FoundTraces
from ..game import GameLink
from ..initiative import ImportantApproach
from ..journal import Journal
from ..memory import MemoryStore
from ..npc_crime_law import NpcCrimeLaw
from ..npc_crimes import NpcCrimes
from ..npc_will import NpcWill
from ..protocol import ThreatControlCmd
from ..witnesses import Witnesses

if TYPE_CHECKING:
    from ..bodies import Bodies
    from ..budget import Budget
    from ..chronicle import Chronicle
    from ..dialogue import DialogueManager
    from ..gamedata import storygraph
    from ..gates import Gates
    from ..people_knowledge import PeopleKnowledge
    from ..perception import PerceptionDesk
    from ..persona import PersonaProvider
    from ..places import PlaceBook
    from ..sightings import Sightings
    from ..story import StoryPatches
    from ..storyguard import StoryGuard
    from ..talk import TalkDesk
    from ..worldpack import WorldPack


def perception_control(args: argparse.Namespace, *, planner: bool) -> ThreatControlCmd:
    """Deeds have rules even when no behavioral model is configured."""
    return ThreatControlCmd(
        hold=planner and not args.no_hold_threats,
        deeds=True if not args.no_crimes else None,
        bandits=not args.no_parley,
    )


@dataclass
class CrimeSubsystem:
    """Owns hero/NPC crime tracking, law runtimes, encounters, witnesses, and physical traces."""

    crimes: Crimes | None = None
    npc_crimes: NpcCrimes | None = None
    blame: Blame | None = None
    npc_will: NpcWill | None = None
    npc_crime_law: NpcCrimeLaw | None = None
    crime_law: CrimeLawRuntime | None = None
    crime_memory: CrimeMemoryRuntime | None = None
    crime_react: CrimeReact | None = None
    crime_meet: CrimeMeet | None = None
    witnesses: Witnesses | None = None
    found_traces: FoundTraces | None = None

    def init_crimes(
        self,
        args: argparse.Namespace,
        link: GameLink,
        pack: WorldPack,
        graph: storygraph.StoryGraph | None,
        place_book: PlaceBook | None,
        personas: PersonaProvider,
        *,
        dialogue: DialogueManager,
        chronicle: Chronicle,
        story: StoryPatches,
    ) -> None:
        if args.no_crimes:
            return
        self.crimes = Crimes(
            link,
            chronicle,
            graph=graph,
            dialogue=dialogue,
            places=place_book,
            names=lambda npc: personas.cards[npc].name if npc in personas.cards else npc,
            cover=not args.no_cover,
            mercy=not args.no_mercy,
            law_rules=pack.law,
        )
        dialogue.extensions.append(self.crimes)
        if graph is not None and pack.law.law_communities:
            self.crime_law = CrimeLawRuntime(
                link,
                self.crimes,
                graph,
                story,
                gates_config=pack.gates,
                plot_npcs=pack.meta.plot_npcs,
            )
        self.crime_memory = CrimeMemoryRuntime(link, self.crimes)
        self.crime_react = CrimeReact(
            link,
            self.crimes,
            self.crime_law.law if self.crime_law is not None else None,
            cards=personas.cards,
            project=self.crime_memory.project,
        )

    def init_npc_crimes_and_traces(
        self,
        args: argparse.Namespace,
        link: GameLink,
        personas: PersonaProvider,
        *,
        chronicle: Chronicle,
        dialogue: DialogueManager,
        guard: StoryGuard,
        sightings: Sightings,
        journal: Journal,
        chests: Any | None,
    ) -> None:
        self.npc_crimes = NpcCrimes(
            link,
            chronicle,
            crimes=self.crimes,
            cards=personas.cards,
            guard=guard,
            enabled=not args.no_crimes and not args.no_npc_crimes,
        )
        link.npc_crime_check = self.npc_crimes.check_command
        if not args.no_found_traces:
            # a body or blood first seen is a find: a stimulus, and suspicion by evidence (stage 8, 4б and 4в)
            self.found_traces = FoundTraces(
                sightings, crimes=self.crimes, npc_crimes=self.npc_crimes, journal=journal,
            )
        if self.crimes is not None:
            self.blame = Blame(
                link, chronicle, self.crimes, self.npc_crimes, dialogue, journal=journal,
            )
            dialogue.extensions.append(self.blame)
        if chests is not None:
            chests.npc_suspect = self.npc_crimes.suspect_chest

    def init_witnesses(
        self,
        args: argparse.Namespace,
        link: GameLink,
        personas: PersonaProvider,
        *,
        dialogue: DialogueManager,
        talk: TalkDesk,
        sightings: Sightings,
        perception: PerceptionDesk,
        chronicle: Chronicle,
        guard: StoryGuard,
        budget: Budget,
        journal: Journal,
        people_knowledge: PeopleKnowledge | None,
        gates: Gates | None,
        group: Any,
        concerns: Any,
        get_social: Callable[[], Any],
    ) -> asyncio.Task[None]:
        # the npc checks the hero's words by asking a witness it knows (wave 2 step 3)
        witnesses = self.witnesses = Witnesses(
            link,
            dialogue,
            sightings,
            perception,
            chronicle,
            guard,
            social=get_social,
            budget=budget,
            hero_cm=lambda npc: talk.people[npc].distance if npc in talk.people else None,
            state_of=lambda npc: talk.people[npc].state if npc in talk.people else "",
            controlled=lambda npc: npc.upper() in talk.attached,
            partner=lambda: talk.partner.npc if talk.partner is not None else None,
            talking=lambda npc, on: talk.planner.talking(npc, on) if talk.planner is not None else None,
            journal=journal,
            cover=not args.no_cover and not args.no_crimes,
            cards=personas.cards,
            people_knowledge=people_knowledge,
            npc_crimes=not args.no_crimes and not args.no_npc_crimes,
        )
        # its lines right after what the npc saw itself
        if gates is not None:
            witnesses.gate_claim = gates.claim_heard
        dialogue.extensions.insert(dialogue.extensions.index(sightings) + 1, witnesses)
        group.asks = witnesses.asking
        group.witness = witnesses.called
        concerns.extra.append(witnesses.concerns)
        witnesses.on_change.append(concerns.changed)  # a far answer's time on its mind is over
        return asyncio.create_task(witnesses.run())  # far witnesses are asked at their meeting

    def start_crime_tasks(self) -> list[asyncio.Task[None]]:
        tasks: list[asyncio.Task[None]] = []
        if self.crime_law is not None:
            tasks.append(asyncio.create_task(self.crime_law.run()))
        if self.crime_memory is not None:
            tasks.append(asyncio.create_task(self.crime_memory.run()))
        if self.crime_react is not None:
            tasks.append(asyncio.create_task(self.crime_react.run()))
        return tasks

    def init_npc_will(
        self,
        link: GameLink,
        pack: WorldPack,
        personas: PersonaProvider,
        *,
        chronicle: Chronicle,
        guard: StoryGuard,
        people_knowledge: PeopleKnowledge | None,
        rumors: Any,
        memory: MemoryStore,
        talk: TalkDesk,
        dialogue: DialogueManager,
    ) -> None:
        assert self.npc_crimes is not None
        self.npc_will = NpcWill(
            link,
            chronicle,
            self.npc_crimes,
            cards=personas.cards,
            guard=guard,
            people=people_knowledge,
            rumors=rumors,
            memory=memory,
            blame=self.blame,
            busy=lambda npc: npc in talk.attached or dialogue.speaking(npc),
            far_fight_data=pack.far_fight,
        )
        self.npc_crime_law = NpcCrimeLaw(
            link, chronicle, self.npc_crimes, will=self.npc_will,
        )

    def wire_crime_sides(
        self,
        *,
        dialogue: DialogueManager,
        talk: TalkDesk,
        book: Any | None,
    ) -> None:
        if self.crimes is None:
            return
        sides = self.crimes.sides
        sides.orders, sides.book = talk.orders, book
        previous_intent = dialogue.on_intent

        def remember_fight(npc: str, intent: Intent) -> None:
            sides.note_intent(npc, intent)
            if previous_intent is not None:
                previous_intent(npc, intent)

        dialogue.on_intent = remember_fight
        dialogue.on_fight = sides.note_fight
        dialogue.on_attack.append(lambda npc: sides.note_fight(npc, "PLAYER"))
        assert talk.orders is not None
        talk.orders.on_fight = sides.note_fight

    def start_crime_meet(
        self,
        link: GameLink,
        cards: Any,
        *,
        amends: Any | None,
        bodies: Bodies | None,
        talk: TalkDesk | None,
        guard: StoryGuard | None,
        chronicle: Chronicle | None,
        crime_meet_cls: type[CrimeMeet] = CrimeMeet,
        approach_cls: type[ImportantApproach] = ImportantApproach,
    ) -> asyncio.Task[None] | None:
        """The crime switch owns encounters too, independently of the behavioral planner."""
        if self.crimes is None:
            return None
        assert self.crime_react is not None and self.crime_memory is not None
        assert bodies is not None and talk is not None and chronicle is not None
        self.crime_meet = crime_meet_cls(
            link,
            self.crimes,
            self.crime_react,
            self.crime_memory,
            amends=amends,
            approach=approach_cls(link, bodies, talk, guard, chronicle),
            cards=cards,
        )
        talk.refuses = self.crime_meet.refuses
        talk.refusal = self.crime_meet.refusal
        return asyncio.create_task(self.crime_meet.run())

    async def close(self) -> None:
        if self.crime_react is not None:
            await self.crime_react.close()
        if self.npc_crime_law is not None:
            await self.npc_crime_law.close()
        if self.npc_will is not None:
            await self.npc_will.close()
        if self.npc_crimes is not None:
            await self.npc_crimes.close()
        if self.blame is not None:
            await self.blame.close()
        if self.crime_meet is not None:
            await self.crime_meet.close()
        if self.crime_memory is not None:
            await self.crime_memory.close()
        if self.crimes is not None:
            await self.crimes.close()
        if self.crime_law is not None:
            await self.crime_law.close()
        if self.witnesses is not None:
            await self.witnesses.close()
