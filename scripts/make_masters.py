"""Derive the KhoshKhat Light, Regular and Black masters from the Google Sans UFO sources.

Usage: python make_masters.py <googlesans/sources> <KhoshKhat/sources>
Only the OFL-licensed Google Sans sources are read. All design decisions are
the constants below; positions are linear in t (0 = GS Regular, 1 = GS Bold).
"""
import math, re, sys
from pathlib import Path
import ufoLib2
from safe_save import save
from ufoLib2.objects import Contour, Point

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
VERSION = re.search(r"^## (\d+\.\d{3})", (Path(__file__).resolve().parent.parent / "CHANGELOG.md").read_text(), re.M)[1]
MASTERS = {"Light": -0.35, "Regular": 0, "Black": 1.42}
WIDEN = 1.085      # letters get wider...
# ...while x comes from a lighter weight, so stems do not grow
X_LIGHTER = {"Light": 0.08, "Regular": 0.20, "Black": 0.20}
TENSION = 1.05     # longer handles: fuller, more open bowls
ASC_FROM, ASC_TO, ASC_DROP = 590, 700, 58   # lower ascenders
NIB = 0.32         # slant of flat stem tops
KAF_CUT = 0.21     # shorten the kaf/gaf top stroke
DOT_W, DOT_H = 0.93, 0.98   # nib dot size relative to the round dot
DOT_LEAN, DOT_TURN, DOT_SOFT = 0.13, 0.12, 0.13
DOT_SPREAD = (1.16, 1.24)  # Regular, Bold: keeps dots apart in Black

names = ("GoogleSans-opsz18-wght380-GRAD0.ufo", "GoogleSans-opsz18-wght734-GRAD0.ufo")
fonts = [ufoLib2.Font.open(SRC / n) for n in names]
feas = [(SRC / f"arabic-opsz18-wght{w}.fea").read_text() for w in (380, 734)]
R = fonts[0]
skip = set(R.lib["public.skipExportGlyphs"])
lerp = lambda a, b, t: a + (b - a) * t

# ---------- glyph set: everything the Arabic features use + Latin ----------
def latin(u):
    return (0x20 <= u <= 0x17F or u in (0x218, 0x219, 0x21A, 0x21B, 0x1E9E, 0x2212, 0xFEFF)
            or 0x2C6 <= u <= 0x2DD or 0x1E80 <= u <= 0x1E85 or u in (0x2BB, 0x2BC, 0x331, 0x1EF2, 0x1EF3, 0x2122, 0x25CC)   # rest of GF Latin Core, dotted circle
            or 0x2000 <= u <= 0x206F or 0x20A0 <= u <= 0x20BF)
def arabic(u):
    return any(a <= u <= b for a, b in ((0x600, 0x6FF), (0x750, 0x77F), (0x870, 0x8FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)))
code = re.sub(r"#.*", "", feas[0])
used = set(re.findall(r"[A-Za-z_][\w.\-]*", code))
keep = {n for n in R.keys() if n == ".notdef" or n in used or any(latin(u) or arabic(u) for u in R[n].unicodes)}
todo = list(keep)
while todo:
    for c in R[todo.pop()].components:
        if c.baseGlyph not in keep:
            keep.add(c.baseGlyph); todo.append(c.baseGlyph)
order = [n for n in R.lib["public.glyphOrder"] if n in keep]
order += sorted(keep - set(order))

def is_arabic(n):
    return bool(re.search(r"-(ar|farsi|persian)(\.|$)", n))
def is_letter(n):
    g = R[n]
    return is_arabic(n) and g.lib.get("com.schriftgestaltung.Glyphs.category") == "Letter"
def is_dots(n):
    return n != "dotcenter-ar" and is_arabic(n) and bool(leaves(R, n)) and all(b == "dotcenter-ar" for b, *_ in leaves(R, n))
def leaves(f, n, m=(1, 0, 0, 1, 0, 0)):
    """Dot centres of a composite, following flipped components too."""
    g = f[n]
    if n == "threedotsdowncenter-ar":   # drawn, not composed, in the source
        return [("dotcenter-ar", (b.xMin + b.xMax) / 2, (b.yMin + b.yMax) / 2) for b in (c.getBounds() for c in g)]
    if len(g):
        cx = (103 if f is R else 127) / 2
        return [(n, m[0] * cx + m[4], m[1] * cx + m[5])]
    r = []
    for c in g.components:
        a, b, cc, d, e, h = c.transformation
        r += leaves(f, c.baseGlyph, (m[0]*a + m[2]*b, m[1]*a + m[3]*b, m[0]*cc + m[2]*d, m[1]*cc + m[3]*d,
                                     m[0]*e + m[2]*h + m[4], m[1]*e + m[3]*h + m[5]))
    return r

def flat(f, n):
    """Outline with components decomposed: [[(x, y, type, smooth)]]"""
    out = [[(p.x, p.y, p.type, p.smooth) for p in c] for c in f[n]]
    for c in f[n].components:
        a, b, cc, d, e, g = c.transformation
        out += [[(a*x + cc*y + e, b*x + d*y + g, t, s) for x, y, t, s in k] for k in flat(f, c.baseGlyph)]
    return out

def drop(y):
    if y <= ASC_FROM: return y
    return y - ASC_DROP * min(1, (y - ASC_FROM) / (ASC_TO - ASC_FROM))

def nib_tops(c):
    """Index pairs (left, right) of flat stem tops, decided once on the Regular."""
    r, n = [], len(c)
    for i in range(n):
        j = (i + 1) % n
        (ax, ay, *_), (bx, by, bt, _) = c[i], c[j]
        if bt == "line" and c[i][2] and abs(ay - by) < 3 and 50 < abs(ax - bx) < 140 and ay > 600:
            if c[i-1][1] < ay - 40 and c[(j+1) % n][1] < ay - 40:
                r.append((i, j) if ax < bx else (j, i))
    return r
def kaf_ends(c):
    n = len(c)
    return [(i-1, i, (i+1) % n, (i+2) % n) for i in range(n)
            if c[(i+1) % n][2] == "line" and abs(c[i][0] - c[(i+1) % n][0]) < 3
            and 60 < abs(c[i][1] - c[(i+1) % n][1]) < 200 and min(c[i][1], c[(i+1) % n][1]) > 650
            and c[i-1][0] < c[i][0] - 150 and c[(i+2) % n][0] < c[i][0] - 150]

def poly(c):
    """Flatten a contour to a polygon."""
    n = len(c); st = next(i for i in range(n) if c[i][2]); c = c[st:] + c[:st] + [c[st]]
    out, buf = [], []
    for x, y, t, _ in c:
        if not t: buf.append((x, y)); continue
        if len(buf) == 2:
            a, (b, d), e = out[-1], buf, (x, y)
            for k in range(1, 9):
                u = k / 9; v = 1 - u
                out.append(tuple(v**3*a[i] + 3*v*v*u*b[i] + 3*v*u*u*d[i] + u**3*e[i] for i in (0, 1)))
        out.append((x, y)); buf = []
    return out[:-1]
def inside(p, q):
    r = False
    for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2-x1) * (p[1]-y1) / (y2-y1) + x1: r = not r
    return r
def nearest(p, q):
    best = None
    for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
        l = (x2-x1)**2 + (y2-y1)**2
        u = max(0, min(1, ((p[0]-x1)*(x2-x1) + (p[1]-y1)*(y2-y1)) / l)) if l else 0
        x, y = x1 + u*(x2-x1), y1 + u*(y2-y1); d = ((x-p[0])**2 + (y-p[1])**2) ** .5
        if best is None or d < best[0]: best = (d, x, y)
    return best
TUCKED = []
def tuck(n, src, res):
    """Stroke ends hidden inside another stroke in the source must stay hidden."""
    ps = [poly(c) for c in src]
    for ci, c in enumerate(src):
        for i, p in enumerate(c):
            if not p[2]: continue
            hosts = [k for k in range(len(src)) if k != ci and inside(p, ps[k]) and nearest(p, ps[k])[0] > 2]
            q = res[ci][i]
            new = {k: poly(res[k]) for k in hosts}
            if not hosts or any(inside(q, v) and nearest(q, v)[0] >= 4 for v in new.values()): continue
            v = min(new.values(), key=lambda v: nearest(q, v)[0])
            d, x, y = nearest(q, v); sg = -1 if inside(q, v) else 1
            if d > 40 or d == 0: continue
            mx, my = [(b - a) * sg * (1 + 5 * sg / d) if sg > 0 else (a - b) / d * (5 - d) for a, b in ((q[0], x), (q[1], y))]
            TUCKED.append((n, round(d)))
            m = len(c)
            for j in (i, (i-1) % m, (i+1) % m):
                if j == i or not c[j][2]: res[ci][j][0] += mx; res[ci][j][1] += my

def winding(p, polys):
    n = 0
    for q in polys:
        for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
            if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2-x1) * (p[1]-y1) / (y2-y1) + x1: n += 1 if y2 > y1 else -1
    return n
def redraw(n, reg, bold, t, xl=0):
    letter, res = is_letter(n), []
    is_kaf = re.match(r"(kaf|keheh|gafsarkash)", n) and "swash" not in n and "Dotless-" not in n.split("_")[0]
    for cr, cb in zip(reg, bold):
        assert len(cr) == len(cb), n
        if letter:
            q = [[WIDEN * lerp(a[0], b[0], t - xl), drop(lerp(a[1], b[1], t)), a[2], a[3]] for a, b in zip(cr, cb)]
            m = len(q)
            for i in range(m):
                k1, k2, e = (i+1) % m, (i+2) % m, (i+3) % m
                if cr[i][2] and not cr[k1][2] and not cr[k2][2] and cr[e][2] == "curve":
                    for h, o in ((k1, i), (k2, e)):
                        for ax in (0, 1): q[h][ax] = q[o][ax] + (q[h][ax] - q[o][ax]) * TENSION
            for l, r in nib_tops(cr):
                w = q[r][0] - q[l][0]; q[r][1] -= NIB * w
        else:
            q = [[lerp(a[0], b[0], t), lerp(a[1], b[1], t), a[2], a[3]] for a, b in zip(cr, cb)]
        if is_kaf:
            for h, i, j, k in kaf_ends(cr):
                for ax in (0, 1):
                    q[i][ax] = lerp(q[h][ax], q[i][ax], 1 - KAF_CUT)
                    q[j][ax] = lerp(q[k][ax], q[j][ax], 1 - KAF_CUT)
        res.append(q)
    if re.match(r"(feh|qaf)", n):       # the bowl's hidden end crosses itself when heavy: uncross it
        for c in res:
            ps, m = [poly(c)], len(c)
            for i in range(m):
                a, b = c[i], c[(i+1) % m]
                if (a[2] and b[2] == "line" and math.hypot(a[0]-b[0], a[1]-b[1]) < 130 and b[0] > a[0] - 2 and a[1] > 200
                        and winding((a[0] + 9, a[1] + 9), ps) and not c[i-1][2] and not c[(i+2) % m][2]):
                    y = min(a[1], b[1]) if b[1] < a[1] else a[1]
                    a[0], a[1] = min(a[0], b[0]), y
                    c[i-1][0] = max(c[i-1][0], a[0] - 4)
                    b[0], b[1] = a[0] - 8, a[1]
    if letter and t <= 0 and len(res) > 1: tuck(n, reg, res)
    return res

def nib_dot(d):
    """A leaning, pen-cut dot centred on the old round dot; sharp-ish, soft corners."""
    w, h = d * DOT_W / 2, d * DOT_H / 2
    lean, turn = d * DOT_LEAN / 2, d * DOT_TURN / 2
    cx, corners = d / 2, [(-w - lean, -h + turn), (w - lean, -h - turn), (w + lean, h - turn), (-w + lean, h + turn)]
    s, pts = DOT_SOFT, []
    for i, (x, y) in enumerate(corners):
        px, py = corners[i-1]; nx, ny = corners[(i+1) % 4]
        a, b = (lerp(x, px, s), lerp(y, py, s)), (lerp(x, nx, s), lerp(y, ny, s))
        k = 0.4
        pts += [(*a, "line"), (lerp(a[0], x, 1-k), lerp(a[1], y, 1-k), None), (lerp(b[0], x, 1-k), lerp(b[1], y, 1-k), None), (*b, "curve")]
    return [[(cx + x, y, t, False) for x, y, t in pts]]

def box(cx, cy, w, h, r=0.0):
    """Rectangle, or a pill/circle when r is given. Corners always have the same points."""
    k, out = 0.5523, []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = cx + sx * w / 2, cy + sy * h / 2
        if not r: out.append((x, y, "line")); continue
        ex, ey = (x, y - sy * r), (x - sx * r, y)
        a, b = (ex, ey) if sx * sy > 0 else (ey, ex)
        out += [(*a, "line"), (lerp(a[0], x, k), lerp(a[1], y, k), None), (lerp(b[0], x, k), lerp(b[1], y, k), None), (*b, "curve")]
    return [(x, y, t, False) for x, y, t in out]
def diamond(cx, cy, a):
    return [(cx + x, cy + y, "line", False) for x, y in ((0, -a), (a, 0), (0, a), (-a, 0))]

# name: (stylistic set, label, joins dots in a row, spread at Regular and Bold, row spacing)
DOT_STYLES = {
    "bar":       ("ss01", "Bar dots", True, (1.08, 1.10), 1.22),
    "square":    ("ss02", "Square dots", False, (1.12, 1.17), 1.19),
    "diamond":   ("ss03", "Diamond dots", False, (1.27, 1.31), 1.27),
    "circle":    ("ss04", "Circle dots", False, (1.06, 1.08), 1.08),
    "circlebar": ("ss05", "Circle bar dots", True, (1.10, 1.12), 1.30),
}
def styled_dots(n, t, style):
    _, _, joins, spread, up = DOT_STYLES[style]
    d, sp = lerp(103, 127, t), lerp(*spread, t)
    ls = [leaves(f, n) for f in fonts] if n != "dotcenter-ar" else [[("", 51.5, 0)], [("", 63.5, 0)]]
    p = [(lerp(a[1], b[1], t), lerp(a[2], b[2], t), round(a[2] / 20)) for a, b in zip(*ls)]
    if n == "threedotsdowncenter-ar": d *= lerp(0.95, 0.78, t); sp = lerp(1.04, 0.92, t) * (1.18 if style == "diamond" else 1); up = 1.02 if joins else sp
    xs, ys = [x for x, *_ in p], [y for _, y, _ in p]
    mx, my = (min(xs) + max(xs)) / 2, min(ys) if min(ys) >= 0 else max(ys)
    p = [(mx + (x - mx) * sp, my + (y - my) * up, row) for x, y, row in p]
    rows = {}
    for x, y, row in p: rows.setdefault(row, []).append((x, y))
    out = []
    for q in rows.values():
        if joins and len(q) > 1: q = [(min(x for x, _ in q), q[0][1], max(x for x, _ in q))]
        for x, y, *end in q:
            w = (end[0] - x if end else 0); cx = x + w / 2
            if style == "bar": out.append(box(cx, y, w + d * 0.94, d * 0.84))
            elif style == "square": out.append(box(cx, y, d * 0.92, d * 0.92))
            elif style == "diamond": out.append(diamond(cx, y, d * (0.57 if n == "threedotsdowncenter-ar" else 0.64)))
            elif style == "circle": out.append(box(cx, y, d * 1.02, d * 1.02, d * 0.51))
            else: out.append(box(cx, y, w + d * 0.98, d * 0.98, d * 0.49))
    return out

def dots(n, t):
    ls = [leaves(f, n) for f in fonts]
    d = lerp(103, 127, t)
    p = [(lerp(a[1], b[1], t) - d / 2, lerp(a[2], b[2], t)) for a, b in zip(*ls)]
    xs, ys = [x for x, _ in p], [y for _, y in p]
    sp = lerp(*DOT_SPREAD, t)
    if n == "threedotsdowncenter-ar":   # sits inside چ: smaller and tighter as weight grows
        k = lerp(0.97, 0.80, t); p = [(x + d * (1 - k) / 2, y) for x, y in p]; d *= k; sp = lerp(1.12, 1.0, t)
    mx = (min(xs) + max(xs)) / 2
    my = min(ys) if min(ys) >= 0 else max(ys)
    return [[(mx + (x - mx) * sp + px, my + (y - my) * sp + py, ty, s) for px, py, ty, s in c]
            for x, y in p for c in nib_dot(d)]

# ---------- features: interpolate every number, move letter anchors ----------
NUM = r"(?<![\w.\-])-?\d+(?![\w.\-])"
DOTS = [n for n in order if (n == "dotcenter-ar" or is_dots(n)) and n in used and n not in skip and "Symbol" not in n]
ALT = {n: " ".join([n] + [f"{n}.{k}" for k in DOT_STYLES]) for n in DOTS}
NAME = re.compile(r"(?<![\w.\-@])(" + "|".join(sorted(map(re.escape, DOTS), key=len, reverse=True)) + r")(?![\w.\-])")
def add_dot_styles(code):
    """Teach every positioning rule about the alternate dots, then add ss01-ss05."""
    lines, out, i, gpos = code.split("\n"), [], 0, False
    while i < len(lines):
        a = lines[i]; i += 1
        if a.startswith("lookup kern_rtl_arabic"): gpos = True
        m = re.match(r"\s*(markClass|pos mark) (\S+)", a)
        if a.lstrip().startswith("#"): out.append(a); continue
        if m:
            block = [a]
            while not block[-1].rstrip().endswith(";"): block.append(lines[i]); i += 1
            out += block
            if m[2] in ALT:
                for k in DOT_STYLES: out += [block[0].replace(m[2], f"{m[2]}.{k}", 1)] + block[1:]
            continue
        if re.match(r"\s*@(MFS_|dots\.above|RehKernedDots)", a) or (gpos and re.match(r"\s*(ignore )?(pos|lookupflag) ", a)):
            depth, new = 0, []
            for part in re.split(r"([\[\]])", a):
                if part in "[]" and part: depth += 1 if part == "[" else -1; new.append(part)
                else: new.append(NAME.sub(lambda k: ALT[k[1]] if depth else "[" + ALT[k[1]] + "]", part))
            a = "".join(new)
        out.append(a)
    for k, (ss, label, *_) in DOT_STYLES.items():
        out.append(f'feature {ss} {{\n    featureNames {{ name "{label}"; }};\n    sub [{" ".join(DOTS)}] by [{" ".join(f"{n}.{k}" for n in DOTS)}];\n}} {ss};')
    return "\n".join(out)

def extras(t):
    """Marks on the dotted circle, and i/j that lose their dot under an accent."""
    a, b = ({x.name: x for x in f["dottedCircle"].anchors} for f in fonts)
    at = lambda n: f"<anchor {round(lerp(a[n].x, b[n].x, t))} {round(lerp(a[n].y, b[n].y, t))}>"
    top = " ".join(n for n in order if R[n].unicodes and any(0x300 <= u <= 0x312 for u in R[n].unicodes))
    marks = "".join(f"    lookup dotted_circle_{k} {{ pos base dottedCircle {at(k)} mark @MC_{k}_arabic; }} dotted_circle_{k};\n"
                    for k in ("top", "bottom", "below", "waqf"))
    return f"""
feature mark {{
{marks}}} mark;
@latin_top = [{top}];
feature ccmp {{
    lookup soft_dotted {{
        lookupflag UseMarkFilteringSet @latin_top;
        sub [i j]' @latin_top by [idotless jdotless];
        sub iogonek' @latin_top by idotless ogonekcomb;
    }} soft_dotted;
}} ccmp;
"""

def features(t, xl):
    cur, out = None, []
    for a, b in zip(feas[0].split("\n"), feas[1].split("\n")):
        if a.lstrip().startswith("#"): out.append(a); continue
        m = re.match(r"\s*pos (base|ligature|mark) (\S+)", a)
        if m: cur = m[2] if m[1] != "mark" and m[2] in R and is_letter(m[2]) else None
        nb = iter(re.findall(NUM, b))
        if cur and "<anchor" in a:
            def anchor(k):
                x0, y0 = int(k[1]), int(k[2]); x1, y1 = int(next(nb)), int(next(nb))
                return f"<anchor {round(WIDEN * lerp(x0, x1, t - xl))} {round(drop(lerp(y0, y1, t)))}>"
            a = re.sub(r"<anchor (-?\d+) (-?\d+)>", anchor, a)
        else:
            a = re.sub(NUM, lambda k: str(round(lerp(int(k[0]), int(next(nb)), t))), a)
        if a.rstrip().endswith(";"): cur = None
        out.append(a)
    return ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n" + add_dot_styles("\n".join(out)) + extras(t)
            + "\nfeature kern {\n    # Automatic Code\n} kern;\n")

INFO = ("ascender descender capHeight xHeight unitsPerEm italicAngle openTypeHheaAscender openTypeHheaDescender openTypeHheaLineGap "
        "openTypeOS2TypoAscender openTypeOS2TypoDescender openTypeOS2TypoLineGap openTypeOS2WinAscent openTypeOS2WinDescent openTypeOS2Selection "
        "openTypeOS2StrikeoutPosition openTypeOS2StrikeoutSize postscriptUnderlinePosition postscriptUnderlineThickness").split()

for style, t in MASTERS.items():
    xl = X_LIGHTER[style]
    TUCKED.clear()
    f = ufoLib2.Font()
    for k in INFO:
        v = getattr(R.info, k)
        if v is not None: setattr(f.info, k, v)
    i = f.info
    i.familyName, i.styleName, i.versionMajor, i.versionMinor = "KhoshKhat", style, *map(int, VERSION.split("."))
    i.copyright = ("Copyright 2026 The KhoshKhat Project Authors (https://github.com/dastyar-io/khoshkhat-open-font). "
                   "Copyright 2025 The Google Sans Project Authors (https://github.com/googlefonts/googlesans)")
    i.openTypeNameLicense = R.info.openTypeNameLicense
    i.openTypeNameLicenseURL = "https://openfontlicense.org"
    i.openTypeNameDesigner = "KhoshKhat Project Authors; Google Sans Project Authors"
    i.openTypeOS2WinAscent = 1600
    i.openTypeOS2VendorID, i.openTypeOS2Type = "NONE", []
    for n in order:
        g, gs = f.newGlyph(n), [x[n] for x in fonts]
        g.unicodes = [u for u in gs[0].unicodes if not 0x370 <= u <= 0x3FF]
        letter, ar = is_letter(n), is_arabic(n)
        w = lerp(gs[0].width, gs[1].width, t - xl if letter else t)
        g.width = round(w * (WIDEN if letter else 1))
        if n == "dotcenter-ar": cs = nib_dot(lerp(103, 127, t))
        elif is_dots(n): cs = dots(n, t)
        elif ar: cs = redraw(n, flat(fonts[0], n), flat(fonts[1], n), t, xl)
        else:
            cs = redraw(n, *[[[(p.x, p.y, p.type, p.smooth) for p in c] for c in x] for x in gs], t)
            pen = g.getPen()
            for c0, c1 in zip(gs[0].components, gs[1].components):
                pen.addComponent(c0.baseGlyph, tuple(lerp(a, b, t) for a, b in zip(c0.transformation, c1.transformation)))
            for a0 in gs[0].anchors:
                a1 = next((a for a in gs[1].anchors if a.name == a0.name), None)
                if a1: g.appendAnchor(dict(name=a0.name, x=round(lerp(a0.x, a1.x, t)), y=round(lerp(a0.y, a1.y, t))))
            if n == "dottedCircle":     # the source has no place for an ogonek
                g.appendAnchor(dict(name="ogonek", **next(dict(x=x.x, y=x.y) for x in g.anchors if x.name == "bottom")))
        for c in cs: g.appendContour(Contour([Point(round(x), round(y), ty, s) for x, y, ty, s in c]))
    for n in DOTS:
        for k in DOT_STYLES:
            g = f.newGlyph(f"{n}.{k}"); g.width = f[n].width
            for c in styled_dots(n, t, k): g.appendContour(Contour([Point(round(x), round(y), ty, s) for x, y, ty, s in c]))
    for k, v in R.groups.items():
        m = [x for x in v if x in keep]
        if m: f.groups[k] = m
    ok = lambda x: x in keep or x in f.groups
    k0, k1 = fonts[0].kerning, fonts[1].kerning
    for p in set(k0) | set(k1):
        if ok(p[0]) and ok(p[1]):
            a, b = k0.get(p, k1.get(p, 0)), k1.get(p, k0.get(p, 0))
            f.kerning[p] = round(lerp(a, b, t))
    f.features.text = features(t, xl)
    f.lib["public.glyphOrder"] = order + [f"{n}.{k}" for n in DOTS for k in DOT_STYLES]
    f.lib["public.openTypeCategories"] = {k: v for k, v in R.lib["public.openTypeCategories"].items() if k in keep}
    f.lib["public.openTypeCategories"].update({f"{n}.{k}": "mark" for n in DOTS for k in DOT_STYLES})
    f.lib["public.postscriptNames"] = {k: v for k, v in R.lib["public.postscriptNames"].items() if k in keep}
    f.lib["public.skipExportGlyphs"] = [k for k in R.lib["public.skipExportGlyphs"] if k in keep]
    p = OUT / f"KhoshKhat-{style}.ufo"
    save(f, p)
    print(style, len(order), "glyphs", len(f.kerning), "kerns", len(TUCKED), "stroke ends tucked in")

# ---------- designspace ----------
L, _, K = (round(x * 1000) for x in MASTERS.values())
wmap = {300: L, 400: 0, 500: 494, 600: 745, 700: 1000, 800: 1210, 900: K}
inst = zip(wmap, "Light Regular Medium SemiBold Bold ExtraBold Black".split())
x = ['<?xml version="1.0" encoding="UTF-8"?>\n<designspace format="4.1">\n <axes>\n  <axis tag="wght" name="Weight" minimum="300" maximum="900" default="400">']
x += [f'   <map input="{a}" output="{b}"/>' for a, b in wmap.items()]
x += ["  </axis>\n </axes>\n <sources>"]
for s, v in (("Light", L), ("Regular", 0), ("Black", K)):
    x += [f'  <source filename="KhoshKhat-{s}.ufo" familyname="KhoshKhat" stylename="{s}"><location><dimension name="Weight" xvalue="{v}"/></location></source>']
x += [" </sources>\n <instances>"]
for w, s in inst:
    x += [f'  <instance familyname="KhoshKhat" stylename="{s}" postscriptfontname="KhoshKhat-{s}" filename="../build/KhoshKhat-{s}.ufo"><location><dimension name="Weight" uservalue="{w}"/></location></instance>']
x += [" </instances>\n</designspace>\n"]
(OUT / "KhoshKhat.designspace").write_text("\n".join(x))
