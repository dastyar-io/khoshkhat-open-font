export const STYLES = ['pen', 'bar', 'square', 'diamond', 'circle', 'circlebar'];
export const STYLE_FA = ['قلمی', 'میله‌ای', 'مربع', 'لوزی', 'دایره', 'گرد پیوسته'];
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
export const fa = (n, d = 0) => Number(n).toLocaleString('fa-IR', {useGrouping: false, maximumFractionDigits: d});

/** A row of buttons where one is on. items: [value, label, css?] */
export function pick(box, items, value, on) {
  box.classList.add('seg'); box.setAttribute('role', 'group');
  const btns = items.map(([v, label, color]) => {
    const b = document.createElement('button'); b.type = 'button';
    if (color) { b.className = 'sw'; b.style.setProperty('--c', color); b.setAttribute('aria-label', label); b.title = label; } else b.textContent = label;
    b.onclick = () => { set(v); on(v); }; b._v = v; box.append(b); return b;
  });
  const set = v => btns.forEach(b => b.setAttribute('aria-pressed', b._v === v));
  set(value); return set;
}
export const stylePick = (box, value, on) => pick(box, STYLES.map((s, i) => [s, STYLE_FA[i]]), value, on);

/** Letters without their dots. Same outlines in the font, so a word keeps its shape. */
const BARE = {ب: 'ٮ', پ: 'ٮ', ت: 'ٮ', ث: 'ٮ', ج: 'ح', چ: 'ح', خ: 'ح', ذ: 'د', ز: 'ر', ژ: 'ر', ش: 'س', ض: 'ص', ظ: 'ط', غ: 'ع', ف: 'ڡ'};
export const bare = w => [...w].map((c, i, a) => {
  const last = i === a.length - 1;
  return c === 'ن' ? (last ? 'ں' : 'ٮ') : c === 'ی' ? (last ? 'ی' : 'ٮ') : c === 'ق' ? (last ? 'ٯ' : 'ڡ') : BARE[c] || c;
}).join('');
