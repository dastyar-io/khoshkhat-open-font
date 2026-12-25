"""One version for the whole repository: the newest heading in CHANGELOG.md.

version.py              print it
version.py check [tag]  fail if the sources, the built fonts or the git tag disagree
version.py set 1.100    write it into the sources and start a changelog entry
version.py notes        print the changelog entry, used as release notes"""
import plistlib, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "CHANGELOG.md"
HEAD = re.compile(r"^## (\d+\.\d{3})\b.*$", re.M)

def current():
    return HEAD.search(LOG.read_text(encoding="utf-8"))[1]

def infos():
    return sorted((ROOT / "sources").glob("*.ufo/fontinfo.plist"))

SHOWN = re.compile(r"(?<=KhoshKhat )\d+\.\d{3}")       # printed in the offline specimen

def check(tag=None):
    v, bad = current(), []
    if tag and tag.removeprefix("v") != v: bad.append(f"tag {tag}, changelog {v}")
    for p in infos():
        d = plistlib.loads(p.read_bytes()); x = f"{d['versionMajor']}.{d['versionMinor']:03d}"
        if x != v: bad.append(f"{p.relative_to(ROOT)} says {x}")
    for p in (ROOT / "showcase").glob("*.html"):
        bad += [f"{p.relative_to(ROOT)} shows {x}" for x in SHOWN.findall(p.read_text(encoding="utf-8")) if x != v]
    from fontTools.ttLib import TTFont
    fonts = [p for e in ("ttf", "woff2") for p in sorted((ROOT / "fonts").rglob("*." + e))]
    for p in fonts:
        n = TTFont(p, lazy=True)["name"]
        if n.getDebugName(5) != f"Version {v}" or not n.getDebugName(3).startswith(v + ";"):
            bad.append(f"{p.relative_to(ROOT)} says {n.getDebugName(5)}, {n.getDebugName(3)}")
    if not fonts: bad.append("no fonts found")
    print("\n".join(bad) or f"version {v} everywhere ({len(infos())} masters, {len(fonts)} font files)")
    return bool(bad)

def set_to(v):
    if not re.fullmatch(r"\d+\.\d{3}", v): sys.exit("use a version like 1.100")
    major, minor = map(int, v.split("."))
    for p in infos():
        t = p.read_text(encoding="utf-8")
        for k, n in (("versionMajor", major), ("versionMinor", minor)):
            t, hits = re.subn(rf"(<key>{k}</key>\s*<integer>)\d+", rf"\g<1>{n}", t)
            if hits != 1: sys.exit(f"{p}: {k} not found")
        p.write_text(t, encoding="utf-8")
    for p in (ROOT / "showcase").glob("*.html"): p.write_text(SHOWN.sub(v, p.read_text(encoding="utf-8")), encoding="utf-8")
    if v != current():
        t = LOG.read_text(encoding="utf-8")
        LOG.write_text(HEAD.sub(lambda m: f"## {v} ({date.today()})\n\n- \n\n{m[0]}", t, count=1), encoding="utf-8")
    print(f"set to {v}. Fill in CHANGELOG.md, then run scripts/build.sh")

def notes():
    return re.split(r"^## ", LOG.read_text(encoding="utf-8"), flags=re.M)[1].split("\n", 1)[1].strip()

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(current())
    elif a[0] == "check": sys.exit(check(*a[1:2]))
    elif a[0] == "set" and len(a) == 2: set_to(a[1])
    elif a[0] == "notes": print(notes())
    else: sys.exit(__doc__)
