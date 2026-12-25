"""KhoshKhat Color: the variable font with every dot painted in a CPAL colour.

In KhoshKhat the dots are separate glyphs, so a small COLR table is enough: letters keep
the text colour and dots take palette entry 0. Works with wght and ss01 to ss05."""
import re
from pathlib import Path
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont
from finish import ROOT, VF, family

DOT = re.compile(r"(two|three|four)?dots?(horizontal|vertical|up|down)?(above|below|center|-?ar)")
PALETTES = [[(0xD9 / 255, 0x23 / 255, 0x1D / 255, 1)], [(1, 0x4A / 255, 0x3D / 255, 1)]]   # on light, on dark

if __name__ == "__main__":
    f = TTFont(VF)
    dots = [g for g in f.getGlyphOrder() if DOT.match(g)]
    f["COLR"] = buildCOLR({g: [(g, 0)] for g in dots}, version=0)
    f["CPAL"] = buildCPAL(PALETTES, paletteTypes=[1, 2])       # usable with light / dark background
    family(f, "Color")
    out = ROOT / "color" / "KhoshKhatColor[wght].ttf"; out.parent.mkdir(exist_ok=True); f.save(out)
    f.flavor = "woff2"; f.save(ROOT / "webfonts" / "KhoshKhatColor[wght].woff2")
    print("color font:", len(dots), "dot glyphs")
