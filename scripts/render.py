"""Render posters, README images and the PDF specimen from the built site.

Needs Google Chrome, plus: pip install playwright pillow. Run after build_site.py."""
import asyncio, shutil, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from PIL import Image
from playwright.async_api import async_playwright
from build_site import OUT, ROOT, build

A = ROOT / "assets"
#           file       text          layout   dots         colours    weight seed
POSTERS = [("se-noghte", "ش", "dots", "pen", "red", 900, 1), ("barf", "برف\nمی‌بارد", "spill", "circle", "lapis", 900, 9),
           ("pich", "پیچ", "zoom", "circlebar", "rose", 900, 4), ("yek-dar-mian", "یک در\nمیان", "fit", "diamond", "saffron", 900, 1),
           ("chek-chek", "چکه", "stack", "circle", "night", 800, 1), ("bi-noghte", "بی‌نقطه", "spill", "pen", "white", 900, 3),
           ("panjere", "پنجره", "stack", "bar", "leaf", 900, 1), ("shab", "شب\nبیداری", "fit", "bar", "night", 700, 1)]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def png(data, path, width=None, colors=128):
    """Save small: flat artwork needs few colours."""
    im = Image.open(BytesIO(data)).convert("RGB")
    if width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True); im.quantize(colors, dither=Image.Dither.NONE if colors < 256 else Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)
    print(path.relative_to(ROOT), path.stat().st_size // 1024, "KB"); return im

async def main(url):
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        async def page(path, w, h, scale=1):
            c = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale, reduced_motion="reduce")
            g = await c.new_page(); g.on("pageerror", lambda e: print("PAGE ERROR", path, e))
            await g.goto(url + path, wait_until="networkidle"); await g.evaluate("document.fonts.ready"); return g
        async def posters():
            g = await page("poster.html", 1000, 1400); await g.wait_for_function("() => !!window.poster"); done = []
            for name, text, lay, style, pal, wght, seed in POSTERS:
                svg = await g.evaluate("o => poster(o)", dict(text=text, lay=lay, style=style, pal=pal, wght=wght, seed=seed, fmt="tall"))
                (A / "posters").mkdir(exist_ok=True); (A / "posters" / f"{name}.svg").write_text(svg + "\n", encoding="utf-8")
                await g.evaluate("s => { document.body.innerHTML = s; document.body.style.background = 'none' }", svg)
                done.append(png(await g.screenshot(), A / "posters" / f"{name}.png"))
            wall = Image.new("RGB", (2000, 1400))
            for i, im in enumerate(done): wall.paste(im.resize((500, 700), Image.LANCZOS), (i % 4 * 500, i // 4 * 700))
            f = BytesIO(); wall.save(f, "PNG"); png(f.getvalue(), A / "images" / "posters.png")
        async def cards():
            g = await page("cards.html", 1600, 1000)
            for i in ("social", "dots", "weights"): png(await g.locator("#" + i).screenshot(), A / "images" / f"{i}.png")
        async def samples():
            g = await page("samples.html", 1440, 1000, 1.25); png(await g.locator(".room").screenshot(), A / "images" / "samples.png", 1600, 256)
        async def pages():
            for name in ("game", "measure"):
                g = await page(f"{name}.html", 1280, 800)
                if name == "game":
                    for c in "بب": await g.get_by_role("button", name=c, exact=True).click()
                else: await g.locator("#stage").scroll_into_view_if_needed()
                png(await g.screenshot(), A / "images" / f"{name}.png")
        async def specimen():
            g = await page("specimen.html", 1123, 794); (A / "specimen").mkdir(exist_ok=True)
            await g.pdf(path=A / "specimen" / "KhoshKhat-Specimen.pdf", prefer_css_page_size=True, print_background=True)
        await asyncio.gather(posters(), cards(), samples(), pages(), specimen()); await b.close()

if __name__ == "__main__":
    build()
    for n in ("cards.html", "specimen.html"): shutil.copy(A / "src" / n, OUT / n)
    ThreadingHTTPServer.request_queue_size = 128
    s = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=OUT)); threading.Thread(target=s.serve_forever, daemon=True).start()
    asyncio.run(main(f"http://127.0.0.1:{s.server_port}/")); s.shutdown(); build()      # rebuild with the fresh images
