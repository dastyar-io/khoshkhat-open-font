"""Cut static weights, remove overlaps, write webfonts, and bake one family per dot style."""
import copy, re
from io import BytesIO
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import freetype
from fontTools import subset
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent / "fonts"
VF = ROOT / "variable" / "KhoshKhat[wght].ttf"
W = {"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700, "ExtraBold": 800, "Black": 900}

VERSION = re.search(r"^## (\d+\.\d{3})", (ROOT.parent / "CHANGELOG.md").read_text(), re.M)[1]   # see version.py
STYLES = {"Bar": "bar", "Square": "square", "Diamond": "diamond", "Circle": "circle", "CircleBar": "circlebar"}

def smooth(f):
    """Unhinted fonts: ask for symmetric smoothing at every size."""
    g = newTable("gasp"); g.version, g.gaspRange = 1, {0xFFFF: 15}; f["gasp"] = g
    p = newTable("prep"); p.program = Program(); p.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"]); f["prep"] = p
    f["head"].flags |= 1 << 3

def languages(f):
    """Declare what the font is designed for (Persian first) and what it also covers."""
    m = newTable("meta"); m.data = {"dlng": "fa-Arab, Latn", "slng": "Arab, Latn"}; f["meta"] = m

def family(f, name):
    """Rename every record from KhoshKhat to e.g. KhoshKhat Bar."""
    for r in f["name"].names:
        t = str(r)
        if r.nameID in (3, 6, 25): r.string = t.replace("KhoshKhat", "KhoshKhat" + name)
        elif r.nameID in (1, 4, 16): r.string = t.replace("KhoshKhat", "KhoshKhat " + name)
        elif r.nameID > 255 and t.startswith("KhoshKhat-"): r.string = t.replace("KhoshKhat", "KhoshKhat" + name)   # named instances

def bake(item):
    """Make one dot style the default and drop the alternates."""
    name, path = item; k = STYLES[name]; f = TTFont(path)
    alts = {g for g in f.getGlyphOrder() if g.rsplit(".", 1)[-1] in STYLES.values()}
    for a in alts:
        if a.endswith("." + k):
            b = a[:-len(k) - 1]; f["glyf"][b], f["hmtx"][b] = f["glyf"][a], f["hmtx"][a]
            if "gvar" in f: f["gvar"].variations[b] = f["gvar"].variations[a]
    o = subset.Options(layout_features=["*"], name_IDs=["*"], name_languages=["*"], notdef_outline=True, glyph_names=True, hinting=True, recalc_bounds=False)
    o.layout_features = sorted({r.FeatureTag for t in ("GSUB", "GPOS") for r in f[t].table.FeatureList.FeatureRecord} - {"ss01", "ss02", "ss03", "ss04", "ss05"})
    o.no_subset_tables += ["meta"]
    s = subset.Subsetter(o); s.populate(glyphs=[g for g in f.getGlyphOrder() if g not in alts], unicodes=list(f.getBestCmap())); s.subset(f)
    family(f, name)
    d = ROOT / "dot-styles" / name; vf = "fvar" in f
    out = d / ("variable" if vf else "ttf") / path.name.replace("KhoshKhat", "KhoshKhat" + name)
    out.parent.mkdir(parents=True, exist_ok=True); f.save(out)
    if vf:
        (d / "webfonts").mkdir(exist_ok=True); f.flavor = "woff2"; f.save(d / "webfonts" / out.with_suffix(".woff2").name)

def rename(f, style, w):
    n, full = f["name"], f"KhoshKhat {style}"
    ribbi = style in ("Regular", "Bold")
    for i in (16, 17, 25): n.removeNames(nameID=i)
    rec = {1: "KhoshKhat" if ribbi else full, 2: style if ribbi else "Regular", 3: f"{VERSION};NONE;KhoshKhat-{style}", 4: full, 6: f"KhoshKhat-{style}"}
    if not ribbi: rec.update({16: "KhoshKhat", 17: style})
    for i, v in rec.items(): n.setName(v, i, 3, 1, 0x409)
    o = f["OS/2"]; o.usWeightClass = w
    o.fsSelection = (o.fsSelection & ~0x61) | (0x20 if style == "Bold" else 0x40)
    f["head"].macStyle = int(style == "Bold")

def ink(f):
    """Rasterise every glyph: {name: coverage array}."""
    b = BytesIO(); f.save(b); b.seek(0)
    face = freetype.Face(b); face.set_pixel_sizes(0, 120); out = {}
    for i, n in enumerate(f.getGlyphOrder()):
        face.load_glyph(i, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        m = face.glyph.bitmap; out[n] = (face.glyph.bitmap_left, face.glyph.bitmap_top, m.width, m.rows, sum(m.buffer))
    return out
def same(a, b):
    return all(abs(x - y) <= 1 for x, y in zip(a[:4], b[:4])) and abs(a[4] - b[4]) <= 0.012 * max(a[4], b[4], 1) + 255

def clean_overlaps(f):
    """Remove overlaps, but keep the original outline wherever that changes the shape."""
    before, old = ink(f), {n: copy.deepcopy(f["glyf"][n]) for n in f.getGlyphOrder()}
    removeOverlaps(f, ignoreErrors=True)
    after = ink(f); bad = [n for n in before if not same(before[n], after[n])]
    for n in bad:
        g = old[n]
        if g.numberOfContours > 0: g.flags[0] |= 0x40
        f["glyf"][n] = g
    return len(bad)

def make(item):
    style, w = item
    f = instantiateVariableFont(TTFont(VF), {"wght": w}, inplace=True)
    kept = clean_overlaps(f)
    rename(f, style, w)
    if "STAT" in f: del f["STAT"]
    f.save(ROOT / "ttf" / f"KhoshKhat-{style}.ttf")
    f.flavor = "woff2"; f.save(ROOT / "webfonts" / f"KhoshKhat-{style}.woff2")
    return f"{style} (overlaps kept in {kept} glyphs)"

if __name__ == "__main__":
    f = TTFont(VF)
    for g in f["glyf"].glyphs:           # variable font keeps overlaps: flag them
        x = f["glyf"][g]
        if x.numberOfContours > 0: x.flags[0] |= 0x40
    buildStatTable(f, [dict(tag="wght", name="Weight", ordering=0, values=[
        dict(value=w, name=s, **({"flags": 2, "linkedValue": 700} if w == 400 else {})) for s, w in W.items()])], elidedFallbackName="Regular")
    f["name"].names = [r for r in f["name"].names if r.platformID != 1]
    smooth(f); languages(f); f.save(VF); f.flavor = "woff2"; f.save(ROOT / "webfonts" / "KhoshKhat[wght].woff2")
    with ProcessPoolExecutor(6) as p:
        print("built", *p.map(make, W.items()))
        jobs = [(n, x) for n in STYLES for x in [VF, *sorted((ROOT / "ttf").glob("*.ttf"))]]
        print("dot-style fonts", len(list(p.map(bake, jobs))))
