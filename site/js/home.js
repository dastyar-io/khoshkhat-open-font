import hero from '../data/hero.js';
import {$, STYLES, stylePick, pick, fa, calm} from './ui.js';

/* ---------- hero: dots fall into the word, and can be dragged ---------- */
const svg = $('#hero'), NS = 'http://www.w3.org/2000/svg', [l, t, r, b] = hero.box;
svg.setAttribute('viewBox', `${l - 20} ${t - 40} ${r - l + 40} ${b - t + 70}`);
const el = (n, a, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); p?.append(e); return e; };
el('path', {d: hero.letters, fill: 'currentColor'}, svg);
let dots = [], placed = false;
const at = (x, y, a) => `translate(${x}px,${y}px) rotate(${a}deg)`;
const HOME = at(0, 0, 0);
const floor = d => ({x: (Math.random() - .5) * 420, y: b - d.y + 10 + Math.random() * 60, a: Math.random() * 220 - 110});
function build(style) {
  dots.forEach(d => d.g.remove());
  dots = hero.dots[style].map(d => {
    const g = el('g', {class: 'dot'}, svg); g.style.transformBox = 'fill-box'; g.style.transformOrigin = 'center';
    el('circle', {class: 'hit', cx: d.x, cy: d.y, r: 85}, g); el('path', {d: d.d}, g);
    const o = {...d, g, rest: {x: 0, y: 0, a: 0}}; drag(o); return o;
  });
}
function to(o, p, frames, ms, delay = 0) {
  o.rest = p; o.g.getAnimations().forEach(a => a.cancel());
  o.g.style.transform = at(p.x, p.y, p.a);
  if (!calm) o.g.animate(frames, {duration: ms, delay, fill: 'backwards'});
}
function land() {
  placed = true;
  dots.forEach((o, i) => { const {x, y, a} = o.rest, up = y ? y - 260 : -1500;
    to(o, {x: 0, y: 0, a: 0}, [{transform: at(x, y || -1500, a || -60), easing: y ? 'cubic-bezier(.2,.8,.4,1)' : 'cubic-bezier(.5,0,.9,.6)'},
      ...(y ? [{transform: at(x / 2, up - 500, a / 2), offset: .5, easing: 'cubic-bezier(.5,0,.9,.6)'}] : []),
      {transform: HOME, offset: .72, easing: 'ease-out'}, {transform: at(0, -44, 5), offset: .85, easing: 'ease-in'}, {transform: HOME}], y ? 900 : 760, i * 90); });
  say();
}
function spill() {
  placed = false;
  dots.forEach((o, i) => { const p = floor(o); to(o, p, [{transform: HOME, easing: 'cubic-bezier(.5,0,.9,.6)'}, {transform: at(p.x * .7, p.y, p.a * .7), offset: .7, easing: 'ease-out'}, {transform: at(p.x * .9, p.y - 70, p.a * .9), offset: .85, easing: 'ease-in'}, {transform: at(p.x, p.y, p.a)}], 640, i * 50); });
  say();
}
const say = () => { $('#drop').textContent = placed ? 'نقطه‌ها را بریز' : 'نقطه‌ها را بگذار'; $('#lead').textContent = placed ? 'همه‌چیز به نقطه بند است.' : 'بدون نقطه خوانده نمی‌شود.'; };
function drag(o) {
  o.g.onpointerdown = e => {
    e.preventDefault(); o.g.setPointerCapture(e.pointerId); o.g.getAnimations().forEach(a => a.cancel());
    const k = 1 / svg.getScreenCTM().a, s = {...o.rest}, x0 = e.clientX, y0 = e.clientY; let p = s;
    o.g.onpointermove = m => { p = {x: s.x + (m.clientX - x0) * k, y: s.y + (m.clientY - y0) * k, a: s.a}; o.g.style.transform = at(p.x, p.y, p.a); };
    o.g.onpointerup = o.g.onpointercancel = () => { o.g.onpointermove = o.g.onpointerup = o.g.onpointercancel = null;
      const h = placed ? {x: 0, y: 0, a: 0} : p;
      to(o, h, [{transform: at(p.x, p.y, p.a), easing: 'cubic-bezier(.3,.7,.3,1)'}, {transform: at(h.x - (p.x - h.x) * .12, h.y - (p.y - h.y) * .12, 0), offset: .55, easing: 'ease-in-out'}, {transform: at(h.x, h.y, h.a)}], 460); };
  };
}
build('pen');
if (calm) { placed = true; say(); } else { dots.forEach(d => d.g.style.transform = at(0, -3000, 0)); setTimeout(land, 1100); }
stylePick($('#hs'), 'pen', s => { const p = placed; build(s); if (p) land(); else dots.forEach(o => { const f = floor(o); to(o, f, [], 0); }); });
$('#drop').onclick = () => placed ? spill() : land();

/* ---------- weights: from a feather to a mountain ---------- */
[['پر', 300, 'Light'], ['برگ', 400, 'Regular'], ['سیب', 500, 'Medium'], ['نان', 600, 'SemiBold'], ['سنگ', 700, 'Bold'], ['آهن', 800, 'ExtraBold'], ['کوه', 900, 'Black']].forEach(([w, n, en]) => {
  const f = document.createElement('figure'); f.style.fontWeight = n; f.innerHTML = `${w}<figcaption>${en} ${n}</figcaption>`; $('#scale').append(f); });

/* ---------- type tester ---------- */
const ed = $('#edit'), pal = document.head.appendChild(document.createElement('style')); let st = 'pen', col = '#d9231d';
const COL = [['#d9231d', 'قرمز'], ['#1f3fc4', 'لاجوردی'], ['#0b6b4f', 'سبز'], ['#e08a00', 'زعفرانی'], ['#14161c', 'همرنگ متن']];
function show() {
  const w = $('#tw').value, z = $('#tz').value, i = STYLES.indexOf(st), plain = col === '#14161c';
  pal.textContent = `@font-palette-values --pick{font-family:"KhoshKhat Color";override-colors:0 ${col}}`;
  ed.className = 's' + i; ed.style.fontWeight = w; ed.style.fontSize = `min(${z}px,${Math.max(14, z / 7)}vw)`;
  $('#two').textContent = fa(w); $('#tzo').textContent = fa(z);
  $('#css').textContent = (plain ? '' : `@font-palette-values --dots {\n  font-family: "KhoshKhat Color";\n  override-colors: 0 ${col};\n}\n`) + `.title {\n  font-family: "KhoshKhat${plain ? '' : ' Color'}", sans-serif;\n  font-weight: ${w};\n  font-size: ${z}px;${i ? `\n  font-feature-settings: "ss0${i}";` : ''}${plain ? '' : '\n  font-palette: --dots;'}\n}`;
}
stylePick($('#ts'), st, s => { st = s; show(); }); pick($('#tc'), COL.map(([c, n]) => [c, n, c]), col, c => { col = c; show(); });
$('#tw').oninput = $('#tz').oninput = show; show();
ed.addEventListener('paste', e => { e.preventDefault(); document.execCommand('insertText', false, e.clipboardData.getData('text/plain')); });
$('#copy').onclick = async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText($('#css').textContent); b.textContent = 'کپی شد'; } catch { b.textContent = 'کپی نشد'; } setTimeout(() => b.textContent = 'کپی کد', 1600); };
