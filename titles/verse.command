#!/bin/zsh
set -eu
cd "${0:a:h}"
props=()
if [[ -f verse.local.json ]]; then
  props=(--props=verse.local.json)
fi
exec node_modules/.bin/remotion render index.tsx Verse ../work/verse --sequence --image-format=png --frames=0-51 --concurrency=1 --timeout=180000 --overwrite "${props[@]}"
