#!/usr/bin/env bash
# Descarga la voz con IA (Piper, código abierto) en tools/voz/. Se ejecuta una vez.
# Voz: "carlfm" (español, masculina; datos de dominio público). Solo Linux x86_64.
# En Mac/Windows, instala Piper con:  pip install piper-tts  (y usa PIPER_BIN=piper)
set -e
cd "$(dirname "$0")"; mkdir -p voz && cd voz
curl -sL https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz | tar xz
curl -sL https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-es-carlfm-x-low.tar.gz | tar xz
echo "Voz instalada en tools/voz/"
