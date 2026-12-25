<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" alt="KhoshKhat" width="100%"></picture>

# KhoshKhat

**An open-source Persian and Latin typeface with 7 weights and 6 dot shapes.**

[![CI](https://github.com/dastyar-io/khoshkhat-open-font/actions/workflows/ci.yml/badge.svg)](https://github.com/dastyar-io/khoshkhat-open-font/actions/workflows/ci.yml)
[![License: OFL 1.1](https://img.shields.io/badge/license-SIL%20OFL%201.1-d9231d)](OFL.txt)

[فارسی](README.md) · **English**

[Website](https://dastyar-io.github.io/khoshkhat-open-font/) · [Download](https://github.com/dastyar-io/khoshkhat-open-font/releases/latest) · [Dot game](https://dastyar-io.github.io/khoshkhat-open-font/game.html) · [Poster maker](https://dastyar-io.github.io/khoshkhat-open-font/poster.html)

</div>

Persian calligraphers measure letters in dots. KhoshKhat (خوشخط, "good handwriting") treats the dot as a design choice: six shapes in one font file, switched with one setting, without moving a letter or breaking a join.

## Dot shapes

<img src="assets/images/dots.png" alt="One word in six dot shapes" width="100%">

| Shape | In the main font | As its own family |
|---|---|---|
| Pen (default) | | `KhoshKhat` |
| Bar | `ss01` | `KhoshKhat Bar` |
| Square | `ss02` | `KhoshKhat Square` |
| Diamond | `ss03` | `KhoshKhat Diamond` |
| Circle | `ss04` | `KhoshKhat Circle` |
| CircleBar | `ss05` | `KhoshKhat CircleBar` |

Use the stylistic sets in design apps and CSS. Use the separate families in apps without stylistic sets.

## Weights

From پر (feather, 300) to کوه (mountain, 900), plus a variable font.

<img src="assets/images/weights.png" alt="Seven weights" width="100%">

## Install

Get `KhoshKhat.zip` from the [latest release](https://github.com/dastyar-io/khoshkhat-open-font/releases/latest).

> [!IMPORTANT]
> Install the files in `fonts/ttf` or the one in `fonts/variable`, not both. They share a family name and some apps mix them up.

## On the web

Put the contents of `KhoshKhat-Web.zip` in your project:

```html
<link rel="stylesheet" href="/fonts/khoshkhat.css">
<style>
  body   { font-family: "KhoshKhat", sans-serif; line-height: 1.9; }
  .title { font-weight: 800; font-feature-settings: "ss03"; }
</style>
```

> [!TIP]
> The `font:` shorthand resets `font-feature-settings`, so a later `font:` brings the default dots back. Write size and weight separately, or put `font:` first.

### Coloured dots

`KhoshKhat Color` paints only the dots. Letters keep the text colour, and the text stays selectable.

```html
<link rel="stylesheet" href="/fonts/khoshkhat-color.css">
<style>
  @font-palette-values --my-dots {
    font-family: "KhoshKhat Color";
    override-colors: 0 #1f3fc4;
  }
  h1 { font-family: "KhoshKhat Color", "KhoshKhat", sans-serif; font-palette: --my-dots; }
</style>
```

See [how KhoshKhat was made](documentation/DESIGN.md): what differs from Google Sans, where the outlines come from, and how AI was used.

## Samples

<img src="assets/images/samples.png" alt="KhoshKhat on a newspaper, road sign, tea tin, phone, ticket, book and exercise book" width="100%">

<img src="assets/images/posters.png" alt="Eight posters set in KhoshKhat" width="100%">

The posters come from the [poster maker](https://dastyar-io.github.io/khoshkhat-open-font/poster.html), which exports real outlines as SVG. The files are in [`assets/posters`](assets/posters). The logo, dot patterns and [PDF specimen](assets/specimen/KhoshKhat-Specimen.pdf) are in [`assets`](assets).

## Coverage and limits

- Persian and Arabic, other Arabic-script letters from the source fonts, basic and extended Latin.
- Persian has been checked closely. Other Arabic-script languages have not.
- The ligatures and stylistic alternates of the Latin source are not included.

## Build

```bash
pip install -r requirements.txt
sh scripts/build.sh
python scripts/test_fonts.py
```

The editable masters are in `sources`. See [CONTRIBUTING.md](CONTRIBUTING.md) to change the font and [docs/RELEASING.md](docs/RELEASING.md) to publish a version.

## License and credits

[SIL Open Font License 1.1](OFL.txt). Use it anywhere, commercial work included. Do not sell the font files by themselves.

KhoshKhat is a modified version of the open-source [Google Sans](https://github.com/googlefonts/googlesans) fonts (commit `d063522`). It is not affiliated with or endorsed by Google. "Google Sans" is a trademark of Google LLC.

Made by [Dastyar](https://dastyar.io), who also make [Dastkhat](https://github.com/dastyar-io/dastkhat-font).
