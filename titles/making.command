#!/bin/zsh
set -eu
cd "${0:a:h}"
exec node_modules/.bin/remotion render index.tsx Making ../work/making --sequence --image-format=png --concurrency=1 --timeout=180000 --overwrite "$@"
