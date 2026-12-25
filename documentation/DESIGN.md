# How KhoshKhat was made

KhoshKhat is a modified version of [Google Sans](https://github.com/googlefonts/googlesans), under the SIL Open Font License. Google neither made nor endorses it.

## What is different from Google Sans

| | Google Sans | KhoshKhat |
|---|---|---|
| Weights | 400 to 700 | 300 to 900; Light and Black are extrapolated and corrected |
| Dots | Round | Leaning, pen-cut, with five alternate shapes: bar, square, diamond, circle, circle bar |
| Persian and Arabic letters | | About 8.5% wider at the same stem weight, with fuller bowls |
| Ascenders | | Up to 58 units lower, with slanted stem tops |
| Kaf and gaf | Long top stroke | Top stroke about 21% shorter |
| Latin | | Same design, extended to the new weights |

The scripts keep joining and mark positioning in step with the new outlines, and switching dot shapes never moves a letter.

## Where the outlines come from

Every letter outline is computed from the Google Sans masters. The alternate dots are drawn from formulas. The constants and rules are in [`scripts/make_masters.py`](../scripts/make_masters.py), and this rebuilds the masters exactly:

```bash
sh scripts/build.sh path/to/googlesans/sources
```

No outline was traced or copied from any other typeface.

## Use of AI

The scripts that transform the outlines, the tests, the website and most of the documentation were written by Claude, an AI assistant, directed and reviewed by the designer. The outlines come from the scripts' fixed rules, not from an image or shape generator.
