import {$, fa, bare} from './ui.js';
const GAME = [['ببر', 'جانوری راه‌راه است'], ['تیر', 'از کمان رها می‌شود'], ['پیر', 'جوان نیست'], ['چتر', 'زیر باران باز می‌شود'], ['قفس', 'پرنده در آن زندانی است'], ['پنیر', 'با نان و گردو می‌خورند'],
  ['خرچنگ', 'راه رفتنش کج است'], ['زنبور', 'هم عسل دارد هم نیش'], ['پاییز', 'فصل برگ‌ریزان'], ['نقاش', 'با رنگ کار می‌کند'], ['بنفشه', 'گل ریز آخر زمستان'], ['خوشخط', 'اسم همین قلم']];
const SETS = {ٮ: 'بپتثنی', ح: 'حجچخ', د: 'دذ', ر: 'رزژ', س: 'سش', ص: 'صض', ط: 'طظ', ع: 'عغ', ڡ: 'فق', ٯ: 'ق', ں: 'ن'};
const last = (i, a) => i === a.length - 1;
let k = 0, cur = [], base = [], sel = 0;
const goal = () => GAME[k][0], options = i => { const s = SETS[base[i]] || ''; return [...(base[i] === 'ٮ' && last(i, base) ? 'بپتث' : base[i] === 'ڡ' && last(i, base) ? 'ف' : s)]; };
function start() { base = [...bare(goal())]; cur = [...base]; $('#clue').textContent = GAME[k][1]; $('#n').textContent = `${fa(k + 1)} از ${fa(GAME.length)}`; $('#word').className = 's' + k % 6; sel = base.findIndex((_, i) => options(i).length); show(); }
// a tooth on its own needs a joiner to look the way it does inside the word
const chip = (c, i) => last(i, base) ? c : c + '\u200d';
function show() {
  const won = cur.join('') === goal(), w = $('#word'); w.classList.toggle('ok', won); w.setAttribute('aria-label', cur.join(''));
  w.replaceChildren(...cur.map((c, i) => { const s = document.createElement('span'); s.textContent = c; if (options(i).length && !won) { s.onclick = () => { sel = i; show(); }; if (i === sel) s.className = 'on'; } else s.className = 'fix'; return s; }));
  const pool = won ? [] : [...new Set([base[sel], ...options(sel)])];
  $('#opts').replaceChildren(...pool.map(c => { const b = document.createElement('button'); b.type = 'button'; b.textContent = chip(c, sel); b.setAttribute('aria-label', /[ٮڡٯں]/.test(c) ? 'بدون نقطه' : c); b.setAttribute('aria-pressed', cur[sel] === c); b.onclick = () => put(c); return b; }));
  if (won) $('#clue').textContent = `آفرین، «${goal()}» درست است.`;
  $('#hint').hidden = won; $('#next').className = won ? 'go' : ''; $('#next').textContent = k === GAME.length - 1 ? 'از اول' : 'بعدی';
}
function put(c) { cur[sel] = c; const n = [...cur.keys()].slice(sel + 1).find(i => options(i).length); if (n !== undefined) sel = n; show(); $('#opts button')?.focus({preventScroll: true}); if (!$('#opts button')) $('#next').focus({preventScroll: true}); }
$('#hint').onclick = () => { const i = cur.findIndex((c, j) => c !== [...goal()][j]); if (i >= 0) { cur[i] = [...goal()][i]; const n = cur.findIndex((c, j) => c !== [...goal()][j]); if (n >= 0) sel = n; show(); } };
$('#next').onclick = () => { k = (k + 1) % GAME.length; start(); };
start();
