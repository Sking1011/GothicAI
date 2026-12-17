#!/usr/bin/env bash
# Gothic AI on Linux: check whether the default input device supports the game's audio format
# (16 kHz, 1 channel, int16) via PortAudio and sounddevice (the Linux counterpart of Check-Microphone.cmd).
#
# Read-only: records nothing, sends no data and changes no system settings. Does not check volume,
# signal level or speech recognition. Normal launch without a microphone remains unchanged.
#
#   ./Check-Microphone.sh
set -uo pipefail

GOTHIC_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/linux/common.sh
source "$GOTHIC_ROOT/scripts/linux/common.sh"

usage() { say "Запуск: ./Check-Microphone.sh"; }

case "${1:-}" in
  '') ;;
  -h | --help) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac
if (($# > 1)); then usage >&2; exit 2; fi

if ! have_library libportaudio.so.2; then
  {
    say "Не найдена библиотека PortAudio (libportaudio.so.2): без неё Gothic AI не видит микрофон."
    say "Обычный запуск игры без микрофона при этом работает. Чтобы включить микрофон, установите PortAudio и запустите ./Check-Microphone.sh снова:"
    say "  Ubuntu, Debian:  sudo apt install libportaudio2"
    say "  Fedora:          sudo dnf install portaudio"
    say "  Arch:            sudo pacman -S portaudio"
  } >&2
  exit 1
fi

if ! find_uv; then
  say "Не найден uv. Сначала запустите ./Setup-GothicAI.sh." >&2
  exit 2
fi

"$UV" run --locked --project "$GOTHIC_ROOT/server" python "$GOTHIC_ROOT/scripts/linux/microphone_check.py"
