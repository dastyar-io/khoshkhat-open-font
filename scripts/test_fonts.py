"""Check coverage, joining, metadata. Usage: test_fonts.py [reference GoogleSans.ttf]"""
import sys
from itertools import product
from pathlib import Path
import re
from concurrent.futures import ProcessPoolExecutor
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen

ROOT = Path(__file__).resolve().parent.parent / "fonts"
LET = "ءآأؤئابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیةۀ"
NEED = LET + "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩،؛؟٪٫٬ـ«»…–—\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670\u0654\u200c\u200d\u200f\ufdfc" + "".join(map(chr, range(0x20, 0x7F)))
TEXT = [a + b + c for a, b, c in product(LET, LET, "ابرمهیکگ")] + "می‌خواهم خانه‌ی لله لا گل‌ها مُدَرَّس پژوهشگر چگونه ۱۴۰۵/۱۰/۰۴ ۱۲٫۵٪".split()

def shaper(p):
    face = hb.Face(hb.Blob.from_file_path(str(p))); font = hb.Font(face); order = TTFont(p).getGlyphOrder()
    def run(t, features={}):
        b = hb.Buffer(); b.add_str(t); b.direction, b.script, b.language = "rtl", "Arab", "fa"
        hb.shape(font, b, features)
        run.pos = [q.position for q in b.glyph_positions]
        return [order[i.codepoint] for i in b.glyph_infos], sum(q.x_advance for q in b.glyph_positions)
    return run
from fontTools.varLib.instancer import instantiateVariableFont
from finish import VF, W, ink, same
ref = shaper(sys.argv[1]) if len(sys.argv) > 1 else None
want = [ref(t)[0] for t in TEXT] if ref else None
def check(p):
    f = TTFont(p); cmap = f.getBestCmap(); err = []
    miss = [hex(ord(c)) for c in NEED if ord(c) not in cmap]
    if miss: err.append(f"missing {miss}")
    run = shaper(p); got = [run(t) for t in TEXT]
    if any(".notdef" in g for g, _ in got): err.append(".notdef while shaping")
    if any(a <= 0 for _, a in got): err.append("non-positive advance")
    if want:
        d = [(t, g, w) for t, (g, _), w in zip(TEXT, got, want) if g != w]
        if d: err.append(f"{len(d)} shaping differences, e.g. {d[0]}")
    names = {n.nameID: str(n) for n in f["name"].names}
    if any("google" in v.lower() for k, v in names.items() if k in (1, 3, 4, 6, 7, 16)): err.append("trademark in font name")
    if "Google Sans Project Authors" not in names[0]: err.append("upstream copyright missing")
    if f["OS/2"].fsType: err.append("embedding restricted")
    gs = f.getGlyphSet()
    for c in LET:
        for n in {x for t in (c, "ب" + c, c + "ب", "ب" + c + "ب") for x in run(t)[0]}:
            a = AreaPen(gs); gs[n].draw(a)
            if a.value == 0 and n != "space": err.append(f"empty/cancelled outline {n}")
    if "fvar" not in f and p.parent.parent == ROOT:      # static outlines must look like the variable font
        v = ink(instantiateVariableFont(TTFont(VF), {"wght": W[p.stem.split("-")[1]]})); s = ink(f)
        d = [n for n in v if not same(v[n], s[n])]
        if d: err.append(f"{len(d)} glyphs differ from variable font: {d[:5]}")
    if "GSUB" in f and any(re.match(r"dotabove-?ar\.bar$", g) for g in f.getGlyphOrder()):
        some = TEXT[::9] + TEXT[-9:]        # each dot style: right glyphs, exactly the default positions
        base = [(run(t)[0], run.pos) for t in some]
        for k, ss in (("bar", "ss01"), ("square", "ss02"), ("diamond", "ss03"), ("circle", "ss04"), ("circlebar", "ss05")):
            alt = [(run(t, {ss: True})[0], run.pos) for t in some]
            if any(x[1] != y[1] for x, y in zip(base, alt)): err.append(f"{ss} moves marks")
            left = {g for x, _ in alt for g in x if re.match(r"(two|three)?dots?(horizontal|vertical|up|down)?(above|below|center)", g) and not g.endswith("." + k)}
            if left: err.append(f"{ss} leaves default dots {left}")
    print("PASS" if not err else "FAIL", p.name, names[4], f["OS/2"].usWeightClass, "glyphs", f["maxp"].numGlyphs, "strings", len(TEXT), *err[:4])
    return bool(err)

if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: bad = sum(ex.map(check, sorted(ROOT.rglob("*.ttf"))))
    print("fonts with problems:", bad); sys.exit(bad > 0)
