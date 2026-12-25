"""Checks for CI.

check_repo.py fonts <dir>   fonts/ has the same tables as the fonts in <dir>. Overlap removal in the static
                            fonts can round differently per processor, so there equal pictures are enough
check_repo.py links         every local link in _site and the docs points to a file"""
import re, sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

def fonts(other):
    from fontTools.ttLib import TTFont
    from finish import ink, same
    a, b, bad = ROOT / "fonts", Path(other), []
    names = {str(p.relative_to(d)) for d in (a, b) for p in d.rglob("*.ttf")}
    for n in sorted(names):
        if not ((a / n).exists() and (b / n).exists()): bad.append(f"{n}: only in one place"); continue
        x, y = TTFont(a / n), TTFont(b / n)
        tables = (set(x.keys()) | set(y.keys())) - {"GlyphOrder", "head"}      # head holds the build time
        d = sorted(t for t in tables if t not in x or t not in y or x.getTableData(t) != y.getTableData(t))
        if d == ["glyf", "loca"] and "fvar" not in x and x.getGlyphOrder() == y.getGlyphOrder():
            i, j = ink(x), ink(y); d = [f"glyph {g}" for g in i if not same(i[g], j[g])]
        if d: bad.append(f"{n}: {', '.join(d)}")
    print("\n".join(bad) or f"{len(names)} fonts match"); return bool(bad) or not names

def links():
    bad, n = [], 0
    pages = [*(ROOT / "_site").glob("*.html"), *(ROOT / "_site").rglob("*.css"), *ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]
    for p in pages:
        t = re.sub(r"<pre.*?</pre>|```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        found = re.findall(r'(?:href|src|srcset)="([^"]+)"', t) + re.findall(r'url\("?([^")]+)"?\)', t) + (re.findall(r"\]\(([^)\s]+)\)", t) if p.suffix == ".md" else [])
        for u in found:
            u = unquote(u.split("#")[0].split("?")[0])
            if not u or re.match(r"[a-z]+:", u): continue
            n += 1
            if not (p.parent / u).exists(): bad.append(f"{p.relative_to(ROOT)}: {u}")
    print("\n".join(bad) or f"{n} local links work"); return bool(bad) or not n

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["fonts"] and len(a) == 2: sys.exit(fonts(a[1]))
    if a == ["links"]: sys.exit(links())
    sys.exit(__doc__)
