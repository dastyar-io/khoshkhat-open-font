# Contributing

Issues and pull requests are welcome in Persian or English. Contributions are released under the [SIL OFL 1.1](OFL.txt).

## Report a problem

Open an issue with the text you typed, a screenshot, the app or browser, and the font file name.

## Change the font

1. Edit the UFO masters in `sources/`. Keep Light, Regular and Black compatible: same points, same order.
2. Build and test:

   ```bash
   pip install -r requirements.txt
   sh scripts/build.sh
   python scripts/test_fonts.py
   python scripts/make_assets.py
   ```

3. Commit `sources/`, `fonts/` and any changed `assets/` and `site/data/` files together. CI rebuilds the fonts and fails if the committed files do not match the sources.

`sh scripts/build.sh path/to/googlesans/sources` regenerates the masters from Google Sans and **overwrites hand edits** in `sources/`.

## Change the website

```bash
python3 scripts/build_site.py --serve    # http://localhost:8766
```

Pages are plain HTML, CSS and JavaScript in `site/`. To refresh the posters, README images and PDF (needs Google Chrome):

```bash
pip install playwright pillow
python scripts/render.py
```

## Ground rules

- One change per pull request, with a line in `CHANGELOG.md` if users will notice it.
- Do not copy outlines from fonts whose licence is not compatible with the OFL.
- Do not commit release zips. The release workflow builds them.
- Be kind. We follow the [Contributor Covenant](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
