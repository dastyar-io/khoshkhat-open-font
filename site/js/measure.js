import {$, fa} from './ui.js'; import {load, draw} from './shape.js';
const LET = [...'ابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی']; let ch = 'ا';
const unit = w => draw('ب', {wght: w, style: 'diamond'}).dots[0].h;
let id = 0;
/** n dots, corner to corner. The last one is cut where the letter ends. */
function chain(x, y, n, u, vertical) {
  const dia = i => { const cx = vertical ? x : x + (i + .5) * u, cy = vertical ? y - (i + .5) * u : y, h = u / 2; return `M${cx} ${cy - h}L${cx + h} ${cy}L${cx} ${cy + h}L${cx - h} ${cy}Z`; };
  const d = Array.from({length: Math.ceil(n)}, (_, i) => dia(i)).join(''), c = 'c' + id++, len = n * u;
  const r = vertical ? [x - u, y - len, 2 * u, len] : [x, y - u, len, 2 * u];
  return `<path d="${d}" fill="none" stroke="#d9231d" stroke-width="5"/><clipPath id="${c}"><rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}"/></clipPath><path clip-path="url(#${c})" fill="#d9231d" d="${d}"/>`;
}
const art = g => `<path fill="#14161c" d="${g.letters}"/>` + g.dots.map(d => `<path fill="#14161c" d="${d.d}"/>`).join('');
function show() {
  const w = +$('#w').value, g = draw(ch, {wght: w, style: 'diamond'}), u = unit(w), [l, t, r, b] = g.box, H = (b - t) / u, W = (r - l) / u, gap = u * 1.1;
  const pad = 90, x0 = l - pad, y0 = t - pad, x1 = r + gap + u + pad, y1 = b + gap + u + pad;
  $('#stage').setAttribute('viewBox', `${x0} ${y0} ${x1 - x0} ${y1 - y0}`);
  $('#stage').innerHTML = `<path d="M${x0 - 3000} 0H${x1 + 3000}" stroke="#14161c" stroke-width="3" opacity=".35"/>` + art(g) + chain(r + gap, b, H, u, true) + chain(l, b + gap, W, u, false);
  $('#say').innerHTML = `«${ch}» <b>${fa(H, 1)}</b> نقطه بلندی و <b>${fa(W, 1)}</b> نقطه پهنا دارد.`; $('#wo').textContent = fa(w);
}
try {
  await load();
  LET.forEach(c => { const b = document.createElement('button'); b.type = 'button'; b.textContent = c; b.setAttribute('aria-pressed', c === ch); b.onclick = () => { ch = c; [...$('#keys').children].forEach(x => x.setAttribute('aria-pressed', x === b)); show(); }; $('#keys').append(b); });
  $('#w').oninput = show; show();
  for (const w of [300, 400, 500, 600, 700, 800, 900]) { const g = draw('ا', {wght: w}), u = unit(w), [l, t, r, b] = g.box, n = (b - t) / u, f = document.createElement('figure');
    f.innerHTML = `<svg viewBox="${l - 30} -790 ${r - l + u * 2.2 + 60} 830" aria-hidden="true">${art(g)}${chain(r + u * 1.2, b, n, u, true)}</svg><figcaption>وزن ${fa(w)}<br><b>${fa(n, 1)} نقطه</b></figcaption>`; $('#row').append(f); }
} catch (e) { console.error(e); $('#say').textContent = 'قلم بارگذاری نشد. صفحه را دوباره باز کنید.'; }
