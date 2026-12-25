"""Write the release files to release/. They go on GitHub Releases, never into git.

KhoshKhat.zip       everything: desktop, web, specimen, licence
KhoshKhat-Web.zip   WOFF2 and CSS only
SHA256SUMS.txt"""
import hashlib, zipfile
from pathlib import Path
from version import current

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "release"
DOCS = ["OFL.txt", "README.md", "README.en.md", "CHANGELOG.md"]
STAMP = (2026, 1, 1, 0, 0, 0)       # fixed, so the same input gives the same zip

def files(*parts):
    return [p for x in parts for q in [ROOT / x] for p in (sorted(q.rglob("*")) if q.is_dir() else [q])
            if p.is_file() and p.name != ".DS_Store"]

def pack(name, items):
    top = f"KhoshKhat-{current()}"
    with zipfile.ZipFile(OUT / name, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, dst in items:
            i = zipfile.ZipInfo(f"{top}/{dst}", STAMP); i.external_attr = 0o644 << 16; i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, src.read_bytes())
    print(name, len(items), "files", (OUT / name).stat().st_size // 1024, "KB")
    return OUT / name

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rel = lambda p: p.relative_to(ROOT)
    made = [
        pack("KhoshKhat.zip", [(p, rel(p)) for p in files("fonts", "assets/specimen", "assets/images", "assets/hero-light.svg", "assets/hero-dark.svg", "showcase", *DOCS)]),
        pack("KhoshKhat-Web.zip", [(p, p.name) for p in files("fonts/webfonts", "OFL.txt")]),
    ]
    (OUT / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in made))
