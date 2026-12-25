# AGENTS.md

For AI coding agents. KhoshKhat (خوشخط) is a Persian and Latin typeface under the [SIL OFL 1.1](OFL.txt).

## Using the font

- Web: copy `fonts/webfonts/`, link `khoshkhat.css`, use `font-family: "KhoshKhat"`. Weights 300 to 900.
- Dot shapes: `font-feature-settings: "ss01"` bar, `"ss02"` square, `"ss03"` diamond, `"ss04"` circle, `"ss05"` circle bar. The `font:` shorthand resets this, so put `font:` first.
- Coloured dots: `khoshkhat-color.css`, family `"KhoshKhat Color"`, colour set with `@font-palette-values` and `override-colors: 0 <colour>`.
- Never install the static and variable fonts together.
- Persian text: `lang="fa" dir="rtl"`, line height about 1.9, no `letter-spacing`, half-space (U+200C) in words such as «می‌خواهم».

## Working on this repository

```
sources/    UFO masters and designspace, the source of truth
fonts/      built output, committed; never edit by hand
scripts/    build.sh, test_fonts.py, version.py, package.py, make_assets.py, build_site.py, render.py
site/       website source; build_site.py writes _site/
assets/     logo, posters, patterns, README images, PDF; src/ holds the HTML behind the images
showcase/   offline specimen, included in the release zip
docs/       RELEASING.md
documentation/  how the font was made, and the files for Google Fonts (METADATA.pb, article/)
```

- After changing `sources/`: `sh scripts/build.sh`, `python scripts/test_fonts.py`, `python scripts/make_assets.py`, then commit the results too.
- `build.sh` with a path argument overwrites `sources/`. Do not pass one unless asked.
- The version lives in `CHANGELOG.md`. Use `python scripts/version.py set`, never edit it elsewhere.
- `sh scripts/gf_qa.sh` runs the Google Fonts checks (needs fontspector).
- Never commit zips. Never put "Google" in a font, product or file name. Keep all three copyright lines in `OFL.txt`.
