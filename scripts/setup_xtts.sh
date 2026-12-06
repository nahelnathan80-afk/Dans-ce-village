#!/usr/bin/env bash
# Voix XTTS-v2 (optionnelle) : environnement séparé + modèle depuis Hugging Face.
# Licence du modèle : Coqui Public Model License (usage NON commercial uniquement).
set -euo pipefail
cd "$(dirname "$0")/.."
[ -x /opt/xtts-venv/bin/python ] || python3 -m venv /opt/xtts-venv
/opt/xtts-venv/bin/pip install -q torch torchaudio "coqui-tts[codec]" six "transformers>=4.57,<4.58"
M=.models/xtts; mkdir -p "$M"
H=https://huggingface.co/coqui/XTTS-v2/resolve/main
for f in config.json model.pth vocab.json speakers_xtts.pth; do
  [ -f "$M/$f" ] || curl -fsSL -o "$M/$f" "$H/$f"
done
echo "XTTS-v2 prêt."
