#!/bin/sh
# Run Google Fonts' own checks on the main variable font, laid out as in its catalogue.
# Needs fontspector: https://github.com/fonttools/fontspector/releases
# Left out: family_name_compliance rejects the capital K in the middle of KhoshKhat, which is for Google to decide.
# tofu fails only for Aleut, because Google's web subsets do not serve U+0302; the font itself has it.
set -e
cd "$(dirname "$0")/.."
T=$(mktemp -d)/ofl/khoshkhat
mkdir -p "$T"
cp OFL.txt documentation/METADATA.pb "fonts/variable/KhoshKhat[wght].ttf" "$T"
cp -R documentation/article "$T"
"${FONTSPECTOR:-fontspector}" -p googlefonts --succinct -x family_name_compliance -x googlefonts/tofu "$@" "$T"/*
