#!/usr/bin/env bash
# Installe la transcription française dans ~/.cache/tiktok-asr
# Avec « decors » en argument : ajoute aussi Blender (bpy) et Pillow, pour decors.py et graphiques.py
set -euo pipefail
D="$HOME/.cache/tiktok-asr"; mkdir -p "$D"
[ -x "$D/venv/bin/python" ] || python3 -m venv "$D/venv"
"$D/venv/bin/pip" -q install "sherpa-onnx==2.0.4" "numpy<3"
M=sherpa-onnx-streaming-zipformer-fr-2023-04-14
[ -d "$D/$M" ] || curl -fsSL "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$M.tar.bz2" | tar xj -C "$D"
if [ "${1:-}" = decors ]; then "$D/venv/bin/pip" -q install "bpy==5.3.1" pillow; fi
echo "OK. Lance : $D/venv/bin/python outils/monter.py videos/noel-01"
