import {$, pick, stylePick, STYLES} from './ui.js'; import {load, draw} from './shape.js';
// background, letters, dots
const PAL = {white: ['#ffffff', '#14161c', '#d9231d', 'سفید و قرمز'], red: ['#d9231d', '#ffffff', '#14161c', 'قرمز'], night: ['#14161c', '#ffffff', '#ff4a3d', 'شب'], lapis: ['#1f3fc4', '#ffffff', '#ffb81c', 'لاجوردی'], saffron: ['#ffb81c', '#14161c', '#d9231d', 'زعفرانی'], leaf: ['#0b6b4f', '#ffb9cb', '#ffffff', 'سبز'], rose: ['#ffb9cb', '#d9231d', '#1f3fc4', 'صورتی']};
const LAY = {fit: 'ساده', zoom: 'نزدیک', stack: 'تکرار', spill: 'ریخته', dots: 'فقط نقطه'}, FMT = {tall: ['پوستر', 1400], square: ['مربع', 1000], story: ['استوری', 1778], wide: ['افقی', 563]};
const S = {lay: 'fit', style: 'pen', pal: 'white', fmt: 'tall', seed: 1}, W = 1000;
const rnd = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const n1 = v => +v.toFixed(2);
export function poster({text, lay, style, pal, fmt, wght, seed}) {
  const H = FMT[fmt][1], [bg, ink, red] = PAL[pal], M = 70, r = rnd(seed * 7919 + 1);
  const lines = text.split('\n').map(s => s.trim()).filter(Boolean).map(s => draw(s, {wght, style})); if (!lines.length) return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="${bg}"/></svg>`;
  const word = (g, x, y, k, opt = {}) => `<g transform="translate(${n1(x)} ${n1(y)}) scale(${n1(k * 100) / 100})"><path fill="${opt.ink || ink}" d="${g.letters}"/>${opt.bare ? '' : `<path fill="${opt.red || red}" d="${g.dots.map(d => d.d).join('')}"/>`}</g>`;
  const block = (top, bottom, max, opt) => { // all lines, same scale, centred in the space
    const w = Math.max(...lines.map(g => g.box[2] - g.box[0])), gap = 110, h = lines.reduce((s, g) => s + g.box[3] - g.box[1], 0) + gap * (lines.length - 1), k = Math.min(max / w, (bottom - top) / h); let y = (top + bottom - h * k) / 2;
    return lines.map(g => { const [l, t, rr, b] = g.box, o = {g, k, x: W / 2 - (l + rr) / 2 * k, y: y - t * k}; y += (b - t + gap) * k; return o; }); };
  let s = '';
  if (lay === 'fit') s = block(M, H - M, W - 2 * M).map(o => word(o.g, o.x, o.y, o.k)).join('');
  if (lay === 'zoom') { const g = lines[0], [l, t, rr, b] = g.box, k = Math.max(H / (b - t), W / (rr - l)) * 1.12, room = Math.max(0, (rr - l) * k - W * .8), x = -l * k + W * .9 - (rr - l) * k + room * r(); s = word(g, x, (H - (t + b) * k) / 2, k); }
  if (lay === 'stack') { let y = M; for (let i = 0; y < H + 200; i++) { const g = lines[i % lines.length], [l, t, rr, b] = g.box, k = (W - 2 * M) / (rr - l); s += word(g, M - l * k, y - t * k, k, i % 2 ? {ink: red, red: ink} : {}); y += (b - t) * k + 34; } }
  if (lay === 'spill') { const f = Math.min(H * .74, H - 180); for (const o of block(M, f, W - 2 * M)) { s += word(o.g, o.x, o.y, o.k, {bare: 1});
      for (const d of o.g.dots) { const x = Math.min(W - M, Math.max(M, o.x + d.x * o.k + (r() - .5) * 260)); s += `<g fill="${red}" transform="translate(${n1(x)} ${n1(H - M * .5 - Math.max(d.w, d.h) * o.k * (.5 + r() * .9))}) rotate(${n1(r() * 180)}) scale(${n1(o.k * 100) / 100}) translate(${n1(-d.x)} ${n1(-d.y)})"><path d="${d.d}"/></g>`; } } }
  if (lay === 'dots') { const ds = lines.flatMap(g => g.dots); if (!ds.length) s = block(M, H - M, W - 2 * M).map(o => word(o.g, o.x, o.y, o.k)).join('');
    else { const g = lines.find(q => q.dots.length), l = Math.min(...g.dots.map(d => d.x - d.w / 2)), rr = Math.max(...g.dots.map(d => d.x + d.w / 2)), t = Math.min(...g.dots.map(d => d.y - d.h / 2)), b = Math.max(...g.dots.map(d => d.y + d.h / 2)), k = Math.min((W - 2 * M) / (rr - l), (H - 2 * M) / (b - t)); s = word(g, W / 2 - (l + rr) / 2 * k, H / 2 - (t + b) / 2 * k, k, {ink: 'none'}); } }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="${bg}"/>${s}</svg>`;
}
const now = () => poster({...S, text: $('#txt').value, wght: +$('#w').value});
const show = () => { $('#view').innerHTML = now(); $('#view').style.setProperty('--r', W / FMT[S.fmt][1]); };
const save = (blob, ext) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'khoshkhat-poster.' + ext; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3); };
try {
  await load();
  const set = {}, opt = o => Object.entries(o).map(([k, v]) => [k, Array.isArray(v) ? v[0] : v]);
  set.lay = pick($('#lay'), opt(LAY), S.lay, v => { S.lay = v; S.seed++; show(); }); set.style = stylePick($('#sty'), S.style, v => { S.style = v; show(); });
  set.pal = pick($('#pal'), Object.entries(PAL).map(([k, v]) => [k, v[3]]), S.pal, v => { S.pal = v; show(); });
  [...$('#pal').children].forEach((b, i) => { const p = Object.values(PAL)[i]; b.style.setProperty('--a', p[0]); b.style.setProperty('--b', p[0] === '#ffffff' ? p[2] : p[1]); b.setAttribute('aria-label', p[3]); b.title = p[3]; b.textContent = ''; });
  set.fmt = pick($('#fmt'), opt(FMT), S.fmt, v => { S.fmt = v; show(); });
  $('#txt').oninput = $('#w').oninput = show; show();
  const any = a => a[Math.floor(Math.random() * a.length)];
  $('#luck').onclick = () => { S.lay = any(Object.keys(LAY)); S.style = any(STYLES); S.pal = any(Object.keys(PAL)); S.seed = 1 + Math.floor(Math.random() * 1e6); for (const k in set) set[k](S[k]); show(); };
  $('#svg').onclick = () => save(new Blob([now()], {type: 'image/svg+xml'}), 'svg');
  $('#png').onclick = async () => { const H = FMT[S.fmt][1], c = Object.assign(document.createElement('canvas'), {width: 2160, height: Math.round(2160 * H / W)}), i = new Image();
    i.src = 'data:image/svg+xml,' + encodeURIComponent(now().replace('<svg ', `<svg width="${c.width}" height="${c.height}" `)); await i.decode(); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); c.toBlob(b => save(b, 'png')); };
  window.poster = poster; // used by scripts/render.py
} catch (e) { console.error(e); $('#view').textContent = 'قلم بارگذاری نشد. صفحه را دوباره باز کنید.'; }
