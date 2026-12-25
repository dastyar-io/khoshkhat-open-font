#!/bin/sh
# Render posters.html to showcase/images. Needs Google Chrome.
cd "$(dirname "$0")"
# Embed the current font, so the pages also work when opened straight from disk
printf '@font-face{font-family:KhoshKhat;font-weight:300 900;font-display:block;src:url(data:font/woff2;base64,%s) format("woff2")}\n' "$(base64 < '../fonts/webfonts/KhoshKhat[wght].woff2' | tr -d '\n')" > font.css
C=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
U="file://$(python3 -c 'import os,urllib.parse;print(urllib.parse.quote(os.getcwd()))')/posters.html"
for i in cover dots weights letters text ui poster; do
  s=1600,1000; [ $i = poster ] && s=1200,1600
  T=$(mktemp -d); "$C" --headless=new --user-data-dir="$T" --hide-scrollbars --force-device-scale-factor=1.5 --window-size=$s --screenshot="$PWD/images/$i.png" "$U#$i" >/dev/null 2>&1 &
done; wait
