"""Read-only Linux microphone check for Gothic AI (Check-Microphone.sh).

Checks PortAudio availability via the project's `sounddevice`, the default input device and support for
the game's capture parameters (`server/src/gothic_ai/voice_audio.py`: 16 kHz, 1 channel, int16).
Records no audio, sends no data and changes no system settings.
"""

from __future__ import annotations

import sys
from typing import Any

SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"


def check_microphone(sd_module: Any = None) -> tuple[int, list[str]]:
    """Return `(exit_code, lines)` in Russian without opening an input stream or recording audio."""
    if sd_module is None:
        try:
            import sounddevice as sd
        except ImportError as err:
            return 1, [
                f"Не найден Python-модуль sounddevice: {err}",
                "Запустите ./Setup-GothicAI.sh, чтобы подготовить окружение ИИ-сервисов, "
                "затем повторите ./Check-Microphone.sh.",
            ]
        except OSError as err:
            return 1, [
                f"Не найдена или не загрузилась библиотека PortAudio (libportaudio.so.2): {err}",
                "Установите PortAudio из своего дистрибутива и запустите ./Check-Microphone.sh снова:",
                "  Ubuntu, Debian:  sudo apt install libportaudio2",
                "  Fedora:          sudo dnf install portaudio",
                "  Arch:            sudo pacman -S portaudio",
            ]
    else:
        sd = sd_module

    try:
        info = sd.query_devices(kind="input")
    except Exception as err:
        return 1, [
            f"Не удалось найти устройство ввода по умолчанию: {err}",
            "Подключите микрофон, выберите его устройством ввода по умолчанию в настройках звука Linux "
            "(PipeWire/PulseAudio) и запустите ./Check-Microphone.sh снова.",
        ]

    if not isinstance(info, dict) or int(info.get("max_input_channels") or 0) < CHANNELS:
        return 1, [
            "Устройство ввода по умолчанию не найдено или не поддерживает запись звука.",
            "Подключите микрофон, выберите его устройством ввода по умолчанию в настройках звука Linux "
            "(PipeWire/PulseAudio) и запустите ./Check-Microphone.sh снова.",
        ]

    name = str(info.get("name") or "устройство по умолчанию")
    device = info.get("index")
    try:
        sd.check_input_settings(
            device=device,
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype=DTYPE,
        )
    except Exception as err:
        return 1, [
            f"Устройство ввода по умолчанию («{name}») не поддерживает формат игры "
            f"(16 кГц, 1 канал, {DTYPE}): {err}",
            "Выберите другое устройство ввода по умолчанию в настройках звука или проверьте настройки "
            "PipeWire/PulseAudio, затем запустите ./Check-Microphone.sh снова.",
        ]

    return 0, [
        f"Микрофон по умолчанию: {name}.",
        f"Устройство поддерживает формат игры (16 кГц, 1 канал, {DTYPE}).",
        "Проверка не записывает звук, не меняет настройки и не проверяет громкость, "
        "сигнал или распознавание речи.",
    ]


def main() -> int:
    code, lines = check_microphone()
    stream = sys.stdout if code == 0 else sys.stderr
    for line in lines:
        print(line, file=stream)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
