#!/bin/sh
# Build all KhoshKhat fonts. Needs: fontmake, ufoLib2, skia-pathops, brotli, freetype-py, uharfbuzz.
# Usage: scripts/build.sh [path to googlesans/sources]
# With a path, the masters are regenerated (overwrites manual edits in sources/*.ufo).
set -e
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
if [ -n "$1" ]; then
  TMP=$(mktemp -d)
  "$PY" scripts/make_masters.py "$1" sources
  "$PY" -m fontmake -m sources/KhoshKhat.designspace -o variable --no-production-names --output-path "$TMP/raw.ttf" --verbose ERROR
  "$PY" scripts/fill_letters.py "$TMP/raw.ttf"
fi
mkdir -p fonts/variable fonts/ttf fonts/webfonts
"$PY" -m fontmake -m sources/KhoshKhat.designspace -o variable --flatten-components --filter DecomposeTransformedComponentsFilter --output-path "fonts/variable/KhoshKhat[wght].ttf" --verbose WARNING
"$PY" scripts/finish.py
"$PY" scripts/color.py
