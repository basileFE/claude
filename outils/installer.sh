#!/usr/bin/env bash
# Installe la transcription française (~130 Mo utiles) dans ~/.cache/tiktok-asr
set -euo pipefail
D="$HOME/.cache/tiktok-asr"; mkdir -p "$D"
[ -x "$D/venv/bin/python" ] || python3 -m venv "$D/venv"
"$D/venv/bin/pip" -q install "sherpa-onnx==2.0.4" "numpy<3"
M=sherpa-onnx-streaming-zipformer-fr-2023-04-14
[ -d "$D/$M" ] || curl -fsSL "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$M.tar.bz2" | tar xj -C "$D"
echo "OK. Lance : $D/venv/bin/python outils/monter.py videos/noel-01"
