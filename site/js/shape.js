// Shapes text with HarfBuzz and returns real outlines, with every dot as its own shape.
import * as hb from '../vendor/index.mjs';
import {STYLES} from './ui.js';
const DOT = /^(two|three|four)?dots?(horizontal|vertical|up|down)?(above|below|center|-?ar)/;
const LTR = /[A-Za-z\u00C0-\u017F][A-Za-z\u00C0-\u017F0-9 .,'’&!-]*[A-Za-z\u00C0-\u017F0-9]|[A-Za-z\u00C0-\u017F]|[0-9۰-۹٠-٩]+(?:[.,:٫٬\/][0-9۰-۹٠-٩]+)*[٪%]?/g;
let font;
export async function load() {
  const data = await fetch('fonts/KhoshKhat.ttf').then(r => { if (!r.ok) throw new Error('font ' + r.status); return r.arrayBuffer(); });
  font = new hb.Font(new hb.Face(new hb.Blob(data)));
}
function runs(text) {
  const out = []; let at = 0;
  for (const m of text.matchAll(LTR)) { if (m.index > at) out.push([text.slice(at, m.index), true]); out.push([m[0], false]); at = m.index + m[0].length; }
  if (at < text.length) out.push([text.slice(at), true]);
  return /[\u0600-\u06ff]/.test(text.replace(/[۰-۹٠-٩]/g, '')) ? out.reverse() : [[text, false]];
}
/** Bounds of an SVG path made of absolute commands, from its points. */
function bounds(d) {
  const n = d.match(/-?\d+(?:\.\d+)?/g).map(Number); let l = 1e9, t = 1e9, r = -1e9, b = -1e9;
  for (let i = 0; i < n.length; i += 2) { l = Math.min(l, n[i]); r = Math.max(r, n[i]); t = Math.min(t, n[i + 1]); b = Math.max(b, n[i + 1]); }
  return [l, t, r, b];
}
const move = (d, x, y) => { let i = 0; return d.replace(/-?\d+(?:\.\d+)?/g, n => +((i++ % 2 ? y - n : x + +n).toFixed(1)) + ' '); };
/** {letters: path, dots: [{d,x,y,w,h}], box: [left, top, right, bottom]}, 1000 units per em, y down. */
export function draw(text, {wght = 900, style = 'pen'} = {}) {
  font.setVariations([new hb.Variation('wght', wght)]);
  const i = STYLES.indexOf(style), feats = i > 0 ? [new hb.Feature('ss0' + i, 1)] : [];
  let x = 0, letters = ''; const dots = [], box = [1e9, 1e9, -1e9, -1e9];
  const grow = b => { box[0] = Math.min(box[0], b[0]); box[1] = Math.min(box[1], b[1]); box[2] = Math.max(box[2], b[2]); box[3] = Math.max(box[3], b[3]); };
  for (const [part, rtl] of runs(text)) {
    const buf = new hb.Buffer(); buf.addText(part); buf.guessSegmentProperties(); buf.setDirection(rtl ? hb.Direction.RTL : hb.Direction.LTR); hb.shape(font, buf, feats);
    const pos = buf.getGlyphPositions();
    buf.getGlyphInfos().forEach((g, k) => {
      const p = pos[k], d = font.glyphToPath(g.codepoint);
      if (d) {
        const m = move(d, x + p.xOffset, -p.yOffset); 
        if (DOT.test(font.glyphName(g.codepoint))) for (const c of m.match(/M[^Z]*Z/g)) { const b = bounds(c); grow(b); dots.push({d: c, x: (b[0] + b[2]) / 2, y: (b[1] + b[3]) / 2, w: b[2] - b[0], h: b[3] - b[1]}); }
        else { letters += m; grow(bounds(m)); }
      }
      x += p.xAdvance;
    });
  }
  return {letters, dots, box: box[0] > box[2] ? [0, -700, 1, 0] : box};
}
