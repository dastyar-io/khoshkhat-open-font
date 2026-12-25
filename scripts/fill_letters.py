"""Draw the precomposed letters (ب، پ، آ ...) into the masters.

Text engines assemble them from a base and dots, so the source leaves them empty.
Simple apps and glyph palettes need the real outline. Usage: fill_letters.py <raw variable font>
"""
import sys
from pathlib import Path
import ufoLib2
from safe_save import save
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC = Path(__file__).resolve().parent.parent / "sources"
order = TTFont(sys.argv[1]).getGlyphOrder()
face = hb.Face(hb.Blob.from_file_path(sys.argv[1]))
plan = None
for style, w in (("Regular", 400), ("Light", 300), ("Black", 900)):
    path = SRC / f"KhoshKhat-{style}.ufo"
    f = ufoLib2.Font.open(path, lazy=False)
    font = hb.Font(face); font.set_variations({"wght": w})
    cats = f.lib["public.openTypeCategories"]
    if plan is None:
        plan = {g.name: g.unicodes[0] for g in f if g.unicodes and not len(g) and not g.components and not g.width
                and cats.get(g.name) != "mark" and (0x620 <= g.unicodes[0] <= 0x8FF or 0xFB50 <= g.unicodes[0] <= 0xFEFC)}
    drawn = {}
    for name, u in plan.items():
        b = hb.Buffer(); b.add_str(chr(u)); b.direction, b.script = "rtl", "Arab"
        hb.shape(font, b)
        x, rec = 0, DecomposingRecordingPen(f)
        for i, q in zip(b.glyph_infos, b.glyph_positions):
            f[order[i.codepoint]].draw(TransformPen(rec, (1, 0, 0, 1, x + q.x_offset, q.y_offset)))
            x += q.x_advance
        drawn[name] = (rec, x)
    for name, (rec, x) in drawn.items():
        rec.replay(RoundingPen(f[name].getPen())); f[name].width = round(x)
    save(f, path)
    print(style, "filled", len(drawn))
