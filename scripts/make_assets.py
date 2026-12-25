"""Draw the logo, README hero, dot patterns and site data from the built font.

Everything here comes from the real outlines, so nothing goes stale: run it after every build."""
import json, unicodedata
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from color import DOT
from finish import VF

ROOT = Path(__file__).resolve().parent.parent
INK, RED, NIGHT_RED, WHITE = "#14161c", "#d9231d", "#ff4a3d", "#ffffff"
STYLES = ["pen", "bar", "square", "diamond", "circle", "circlebar"]
tt = TTFont(VF); ORDER = tt.getGlyphOrder()
face = hb.Face(hb.Blob.from_file_path(str(VF)))

def draw(text, wght=900, style="pen"):
    """Shape text. Returns the letters as one path, each dot contour as its own path, and the ink box (y down)."""
    font = hb.Font(face); font.set_variations({"wght": wght}); gs = tt.getGlyphSet(location={"wght": wght})
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
    i = STYLES.index(style); hb.shape(font, b, {f"ss0{i}": True} if i else {})
    x, letters, dots, box = 0, SVGPathPen(None, ntos=lambda v: f"{v:.0f}"), [], BoundsPen(None)
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        n = ORDER[g.codepoint]; m = (1, 0, 0, -1, x + p.x_offset, -p.y_offset); x += p.x_advance
        rec = DecomposingRecordingPen(gs); gs[n].draw(rec); rec.replay(TransformPen(box, m))
        if not DOT.match(n): rec.replay(TransformPen(letters, m)); continue
        part = []
        for op in rec.value:
            part.append(op)
            if op[0] in ("closePath", "endPath"):
                sp, bp = SVGPathPen(None, ntos=lambda v: f"{v:.0f}"), BoundsPen(None)
                for pen in (sp, bp):
                    t = TransformPen(pen, m)
                    for name, args in part: getattr(t, name)(*args)
                l, top, r, bot = bp.bounds
                dots.append({"d": sp.getCommands(), "x": round((l + r) / 2), "y": round((top + bot) / 2)}); part = []
    dots.sort(key=lambda d: -d["x"])
    return letters.getCommands(), dots, [round(v) for v in box.bounds]

def save(path, text):
    p = ROOT / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text + "\n", encoding="utf-8"); print(path, len(text) // 1024, "KB")

def paths(letters, dots, ink, red):
    return f'<path fill="{ink}" d="{letters}"/>' + "".join(f'<path fill="{red}" d="{d["d"]}"/>' for d in dots)

def logo():
    letters, dots, (l, t, r, b) = draw("خ", 900)
    k = 512 * 0.62 / max(r - l, b - t); mv = f'translate({256 - (l + r) / 2 * k:.1f} {256 - (t + b) / 2 * k:.1f}) scale({k:.4f})'
    save("assets/logo/khoshkhat-icon.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="KhoshKhat"><rect width="512" height="512" rx="116" fill="{INK}"/><g transform="{mv}">{paths(letters, dots, WHITE, NIGHT_RED)}</g></svg>')
    letters, dots, (l, t, r, b) = draw("خوشخط", 900)
    for name, ink, red in (("", INK, RED), ("-dark", WHITE, NIGHT_RED), ("-mono", "currentColor", "currentColor")):
        save(f"assets/logo/khoshkhat-wordmark{name}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{l} {t} {r - l} {b - t}" role="img" aria-label="خوشخط">{paths(letters, dots, ink, red)}</svg>')

def hero():
    """Animated SVG: the word waits without dots, then each dot shape drops in for three seconds."""
    turn, n = 18, len(STYLES); show = 100 / n
    for name, ink, red in (("light", INK, RED), ("dark", WHITE, NIGHT_RED)):
        body, css = "", []
        for i, s in enumerate(STYLES):
            letters, dots, box = draw("خوشخط", 900, s)
            if not i: body += f'<path fill="{ink}" d="{letters}"/>'; l, t, r, b = box
            body += "".join(f'<path class="d{" first" if not i else ""}" style="animation-delay:{i * turn / n + j * .09 - turn:.2f}s" d="{d["d"]}"/>' for j, d in enumerate(dots))
        css = (f'.d{{fill:{red};opacity:0;transform-box:fill-box;transform-origin:center;animation:drop {turn}s infinite}}'
               f'@keyframes drop{{0%{{opacity:0;transform:translateY(-620px) rotate(-50deg);animation-timing-function:cubic-bezier(.5,0,.9,.6)}}.3%{{opacity:1}}'
               f'2.6%{{opacity:1;transform:none;animation-timing-function:ease-out}}3.4%{{transform:translateY(-46px) rotate(5deg);animation-timing-function:ease-in}}4.2%{{transform:none}}'
               f'{show - 2.6:.2f}%{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.6,0,1,.6)}}{show - .7:.2f}%{{opacity:1;transform:translateY(900px) rotate(40deg)}}{show - .6:.2f}%,100%{{opacity:0;transform:translateY(900px)}}}}'
               f'@media (prefers-reduced-motion:reduce){{.d{{animation:none}}.first{{opacity:1}}}}')
        save(f"assets/hero-{name}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{l - 60} {t - 90} {r - l + 120} {b - t + 150}" role="img" aria-label="خوشخط"><title>خوشخط، KhoshKhat</title><style>{css}</style>{body}</svg>')

def patterns():
    """Seamless tiles made of dot groups."""
    for s in STYLES:
        _, up, _ = draw("ش", 900, s); cx = sum(d["x"] for d in up) / len(up); cy = sum(d["y"] for d in up) / len(up)
        g = "".join(f'<path d="{d["d"]}"/>' for d in up)
        spots = [(0, 0, 0), (400, 0, 0), (0, 400, 0), (400, 400, 0), (200, 200, 180)]
        save(f"assets/patterns/{s}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="0 0 400 400" fill="{RED}">' + "".join(f'<g transform="translate({x} {y}) rotate({a}) scale(.55) translate({-cx:.0f} {-cy:.0f})">{g}</g>' for x, y, a in spots) + "</svg>")

def data():
    letters, _, box = draw("خوشخط", 900)
    save("site/data/hero.js", "export default " + json.dumps({"letters": letters, "box": box, "dots": {s: draw("خوشخط", 900, s)[1] for s in STYLES}}, separators=(",", ":")) + ";")
    chars = [[c, unicodedata.name(chr(c), "")] for c in sorted(tt.getBestCmap()) if unicodedata.category(chr(c)) not in ("Cc", "Cf", "Zs", "Zl", "Zp", "Cn", "Co")]
    save("site/data/glyphs.json", json.dumps(chars, ensure_ascii=False, separators=(",", ":")))

if __name__ == "__main__":
    logo(); hero(); patterns(); data()
