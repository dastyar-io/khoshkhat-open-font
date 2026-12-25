"""Put the website together in _site/. Plain files, no framework.

build_site.py           build
build_site.py --serve   build, then serve on http://localhost:8766"""
import shutil, sys
from pathlib import Path
from version import current

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
REPO = "https://github.com/dastyar-io/khoshkhat-open-font"
URL = "https://dastyar-io.github.io/khoshkhat-open-font/"
NAV = [("game.html", "نقطه‌بازی"), ("measure.html", "نقطه‌سنج"), ("poster.html", "پوسترساز"), ("samples.html", "نمونه‌ها"), ("glyphs.html", "نویسه‌ها")]

def fill(html, page):
    here = lambda h: ' aria-current="page"' if h == page else ""
    parts = {
        "head": f'''<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="assets/logo/khoshkhat-icon.svg" type="image/svg+xml">
<link rel="canonical" href="{URL}{"" if page == "index.html" else page}">
<meta property="og:image" content="{URL}assets/images/social.png"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/KhoshKhat%5Bwght%5D.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="fonts/khoshkhat.css"><link rel="stylesheet" href="fonts/khoshkhat-color.css"><link rel="stylesheet" href="css/base.css">''',
        "nav": f'''<a class="skip" href="#main">رفتن به محتوا</a><header class="top"><a class="brand" href="./"><img src="assets/logo/khoshkhat-icon.svg" alt="" width="36" height="36">خوشخط</a><nav aria-label="صفحه‌ها">{"".join(f'<a href="{h}"{here(h)}>{t}</a>' for h, t in NAV)}</nav><a class="gh" href="{REPO}">گیت‌هاب</a></header>''',
        "foot": f'''<footer class="foot"><p>قلم خوشخط بر پایه‌ی منابع متن‌باز <bdi lang="en">Google Sans</bdi> ساخته شده و مجوز آن <bdi lang="en">SIL Open Font License 1.1</bdi> است. این قلم به گوگل وابسته نیست و گوگل آن را تأیید نکرده است.</p><p>نسخه‌ی <bdi lang="en">{current()}</bdi>، کاری از <a href="https://dastyar.io">دستیار</a></p></footer>''',
        "repo": REPO, "version": current(),
    }
    for k, v in parts.items(): html = html.replace("{{" + k + "}}", v)
    return html

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "site", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copytree(ROOT / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".DS_Store", "src"))
    shutil.copytree(ROOT / "fonts" / "webfonts", OUT / "fonts", ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copy(ROOT / "fonts" / "variable" / "KhoshKhat[wght].ttf", OUT / "fonts" / "KhoshKhat.ttf")   # for HarfBuzz
    shutil.copy(ROOT / "OFL.txt", OUT)
    for p in OUT.glob("*.html"): p.write_text(fill(p.read_text(encoding="utf-8"), p.name), encoding="utf-8")
    print("built", OUT.name, sum(1 for p in OUT.rglob("*") if p.is_file()), "files")

if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        ThreadingHTTPServer.request_queue_size = 128
        print("http://localhost:8766", flush=True); ThreadingHTTPServer(("127.0.0.1", 8766), partial(SimpleHTTPRequestHandler, directory=OUT)).serve_forever()
