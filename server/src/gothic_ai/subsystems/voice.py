"""Voice input (ASR) and facial animation track (A2F) session facade."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass

from ..face_track import FaceSource, FaceVoice, emotion_table
from ..game import GameLink
from ..journal import Journal
from ..voice import AsrClient, AudioSource, VoiceInput


@dataclass
class VoiceSubsystem:
    """Owns voice input (`VoiceInput`) and builds the `FaceVoice` adapter for dialogue."""

    voice: VoiceInput | None = None

    @staticmethod
    def build_face_voice(face: FaceSource | None, a2f_emotion: str) -> FaceVoice | None:
        return None if face is None else FaceVoice(face, emotion_table(a2f_emotion))

    def init_voice(
        self,
        args: argparse.Namespace,
        link: GameLink,
        *,
        asr: AsrClient | None,
        source: AudioSource | None,
        journal: Journal,
        on_hear: Callable[[str, str | None], None],
        asr_hints: Callable[[], list[str]],
    ) -> VoiceInput | None:
        if asr is not None and source is not None:
            self.voice = VoiceInput(
                link,
                on_hear,
                source,
                asr,
                journal=journal,
                files=args.voice_files,
                player_face=not args.no_player_face,
                hints=asr_hints,
            )
        return self.voice

    async def close(self) -> None:
        pass
